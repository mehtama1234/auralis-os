import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { describe, it } from "node:test";
import { fileURLToPath } from "node:url";

import { AuralisApiError, AuralisClient } from "../src/client.mjs";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const OPENAPI_PATH = path.resolve(__dirname, "../../../../docs/openapi.json");
const OPENAPI_SPEC = JSON.parse(fs.readFileSync(OPENAPI_PATH, "utf8"));

const HTTP_METHODS = new Set(["get", "post", "put", "patch", "delete", "head", "options"]);

/**
 * Normalize concrete test path parameters back to OpenAPI template segments.
 * @param {string} pathname
 */
function normalizePath(pathname) {
  return pathname
    .replace(/^\/api\/v1\/sessions\/[^/]+$/, "/api/v1/sessions/{session_id}")
    .replace(
      /^\/api\/v1\/care\/profiles\/[^/]+\/checkins$/,
      "/api/v1/care/profiles/{profile_id}/checkins",
    )
    .replace(
      /^\/api\/v1\/shield\/consent\/[^/]+\/revoke$/,
      "/api/v1/shield/consent/{grant_id}/revoke",
    );
}

/**
 * Build a lightweight mock fetch response.
 */
function mockResponse({ status = 200, body = {}, contentType = "application/json", headers = {} } = {}) {
  const headerMap = new Map(
    Object.entries({ "content-type": contentType, ...headers }).map(([k, v]) => [
      k.toLowerCase(),
      String(v),
    ]),
  );

  return {
    ok: status >= 200 && status < 300,
    status,
    statusText: status === 200 ? "OK" : "Error",
    headers: {
      get(name) {
        return headerMap.get(String(name).toLowerCase()) ?? null;
      },
    },
    async json() {
      return body;
    },
    async text() {
      return typeof body === "string" ? body : JSON.stringify(body);
    },
    async arrayBuffer() {
      return new Uint8Array([82, 73, 70, 70]).buffer; // "RIFF"
    },
  };
}

describe("@auralis-os/sdk OpenAPI & HTTP contract", () => {
  it("covers every HTTP method and path declared in docs/openapi.json", async () => {
    const expectedOperations = new Set();
    for (const [routePath, pathItem] of Object.entries(OPENAPI_SPEC.paths)) {
      for (const method of Object.keys(pathItem)) {
        if (HTTP_METHODS.has(method.toLowerCase())) {
          expectedOperations.add(`${method.toUpperCase()} ${routePath}`);
        }
      }
    }

    assert.ok(expectedOperations.size > 0, "Expected OpenAPI spec to declare HTTP paths");

    const observedOperations = new Set();
    const client = new AuralisClient({
      baseUrl: "http://localhost:8000/",
      fetchImpl: async (url, init = {}) => {
        const parsed = new URL(url);
        const method = (init.method ?? "GET").toUpperCase();
        const templatePath = normalizePath(parsed.pathname);
        observedOperations.add(`${method} ${templatePath}`);

        if (parsed.pathname === "/metrics") {
          return mockResponse({
            contentType: "text/plain; version=0.0.4; charset=utf-8",
            body: "# HELP auralis_active_ws_sessions\nauralis_active_ws_sessions 0\n",
          });
        }
        if (parsed.pathname === "/api/v1/audio/sample-wav") {
          return mockResponse({ contentType: "audio/wav" });
        }
        return mockResponse({ body: { ok: true } });
      },
    });

    // Exercise all 6 modular routers
    await client.healthz();
    await client.readyz();
    const promText = await client.metrics();
    assert.match(promText, /auralis_active_ws_sessions/);
    await client.getPlatformOverview();
    await client.getProviders();
    await client.getTraceability();

    await client.createSession({ product_id: "duplex" });
    await client.getSession("sess-123");
    await client.transcribeDuplexWav({ use_sample: true });

    const wavBuf = await client.getSampleWav({ kind: "dual_tone_noisy", duration_s: 1.0 });
    assert.ok(wavBuf instanceof ArrayBuffer);
    await client.processHearFrame({ window_ms: 25 });
    await client.processHearWav({ use_sample: true });
    await client.stressHearWav({ use_sample: true });

    await client.getCareParityReport();
    await client.createCareProfile({
      speaker_id: "spk-1",
      display_name: "Speaker One",
      consent_grant_id: "grant-123",
    });
    await client.listCareProfiles();
    await client.logCareCheckin("prof-123", {
      speaking_rate_wpm: 110,
      pause_ratio: 0.2,
      harmonic_noise_ratio_db: 14.5,
    });
    await client.analyzeCareWav({ use_sample: true });

    await client.runBridgeCurationAudit({ confidence_threshold: 0.8 });

    await client.createConsent({
      speaker_id: "spk-1",
      speaker_label: "Speaker One",
    });
    await client.listConsents();
    await client.revokeConsent("grant-123");
    await client.verifyShieldAudio({ channel_profile: "telephony_g711_8k" });
    await client.degradeShieldWav({ use_sample: true });
    await client.runEvals();
    await client.getLatestEvals();

    // Assert 100% OpenAPI parity (every spec path+method covered)
    const missing = [...expectedOperations].filter((op) => !observedOperations.has(op));
    assert.deepEqual(
      missing,
      [],
      `OpenAPI routes missing from AuralisClient: ${missing.join(", ")}`,
    );

    // Verify WebSocket helper for both http:// and https://
    assert.equal(
      client.audioWebSocketUrl("sess-123"),
      "ws://localhost:8000/ws/v1/audio/sess-123",
    );
    const tlsClient = new AuralisClient({
      baseUrl: "https://api.auralis.example/prefix/",
      fetchImpl: async () => mockResponse(),
    });
    assert.equal(
      tlsClient.audioWebSocketUrl("sess/42"),
      "wss://api.auralis.example/prefix/ws/v1/audio/sess%2F42",
    );
  });

  it("attaches X-API-Key header when configured and omits it otherwise", async () => {
    const capturedHeaders = [];

    const authedClient = new AuralisClient({
      baseUrl: "http://localhost:8000",
      apiKey: "secret-auralis-key",
      fetchImpl: async (_url, init) => {
        capturedHeaders.push(init.headers);
        return mockResponse({ body: { status: "ok" } });
      },
    });

    await authedClient.getPlatformOverview();
    await authedClient.createSession({ product_id: "duplex" });
    assert.equal(capturedHeaders[0]["X-API-Key"], "secret-auralis-key");
    assert.equal(capturedHeaders[1]["X-API-Key"], "secret-auralis-key");

    const publicClient = new AuralisClient({
      baseUrl: "http://localhost:8000",
      fetchImpl: async (_url, init) => {
        capturedHeaders.push(init.headers);
        return mockResponse({ body: { status: "ok" } });
      },
    });

    await publicClient.healthz();
    assert.equal("X-API-Key" in capturedHeaders[2], false);
  });

  it("throws typed AuralisApiError with .status and .detail on 401, 403, and 429", async () => {
    const cases = [
      {
        status: 401,
        detail: "Unauthorized: valid API key required",
        headers: { "x-request-id": "req-401" },
        expectedRetryAfter: null,
      },
      {
        status: 403,
        detail: "Consent grant revoked or expired",
        headers: { "x-request-id": "req-403" },
        expectedRetryAfter: null,
      },
      {
        status: 429,
        detail: "Rate limit exceeded",
        headers: { "x-request-id": "req-429", "retry-after": "37" },
        expectedRetryAfter: 37,
      },
    ];

    for (const tc of cases) {
      const client = new AuralisClient({
        baseUrl: "http://localhost:8000",
        apiKey: "bad-key",
        fetchImpl: async () =>
          mockResponse({
            status: tc.status,
            body: { detail: tc.detail },
            headers: tc.headers,
          }),
      });

      await assert.rejects(
        () => client.getPlatformOverview(),
        (err) => {
          assert.ok(err instanceof AuralisApiError, "Expected AuralisApiError instance");
          assert.equal(err.status, tc.status);
          assert.equal(err.detail, tc.detail);
          assert.equal(err.requestId, tc.headers["x-request-id"]);
          assert.equal(err.retryAfter, tc.expectedRetryAfter);
          return true;
        },
      );
    }
  });
});
