/**
 * Zero-dependency ESM client for the Auralis OS Platform API.
 * Covers all 6 modular routers in docs/openapi.json plus WebSocket audio URLs.
 */

export class AuralisApiError extends Error {
  /**
   * @param {number} status
   * @param {unknown} detail
   * @param {{ method?: string, path?: string, requestId?: string | null, retryAfter?: number | null, body?: unknown }} [meta]
   */
  constructor(status, detail, meta = {}) {
    const detailText =
      typeof detail === "string"
        ? detail
        : detail != null
          ? JSON.stringify(detail)
          : `HTTP ${status}`;
    super(`Auralis API error (${status}): ${detailText}`);
    this.name = "AuralisApiError";
    this.status = status;
    this.detail = detail;
    this.method = meta.method ?? null;
    this.path = meta.path ?? null;
    this.requestId = meta.requestId ?? null;
    this.retryAfter = meta.retryAfter ?? null;
    this.body = meta.body ?? null;
  }
}

export class AuralisClient {
  /**
   * @param {{ baseUrl: string, apiKey?: string, fetchImpl?: typeof fetch, defaultHeaders?: Record<string, string> }} options
   */
  constructor(options) {
    if (!options || typeof options.baseUrl !== "string" || !options.baseUrl.trim()) {
      throw new TypeError("AuralisClient requires a non-empty baseUrl string");
    }
    this.baseUrl = options.baseUrl.trim().replace(/\/+$/, "");
    this.apiKey = options.apiKey ? String(options.apiKey) : null;
    this.fetchImpl = options.fetchImpl ?? globalThis.fetch;
    if (typeof this.fetchImpl !== "function") {
      throw new TypeError("AuralisClient requires a fetch implementation");
    }
    this.defaultHeaders = { ...(options.defaultHeaders ?? {}) };
  }

  /**
   * Build the real-time WebSocket audio gateway URL for a session.
   * @param {string} sessionId
   * @returns {string}
   */
  audioWebSocketUrl(sessionId) {
    const url = new URL(this.baseUrl);
    if (url.protocol === "https:") {
      url.protocol = "wss:";
    } else if (url.protocol === "http:") {
      url.protocol = "ws:";
    }
    const basePath = url.pathname.replace(/\/+$/, "");
    url.pathname = `${basePath}/ws/v1/audio/${encodeURIComponent(sessionId)}`;
    return url.toString();
  }

  /**
   * Internal HTTP request helper with X-API-Key injection and typed AuralisApiError handling.
   * @param {string} method
   * @param {string} path
   * @param {{ body?: unknown, query?: Record<string, string | number | boolean | undefined | null>, responseType?: "json" | "text" | "arrayBuffer", headers?: Record<string, string> }} [options]
   */
  async #request(method, path, options = {}) {
    const { body, query, responseType = "json", headers = {} } = options;
    let url = `${this.baseUrl}${path}`;

    if (query) {
      const params = new URLSearchParams();
      for (const [key, value] of Object.entries(query)) {
        if (value !== undefined && value !== null) {
          params.set(key, String(value));
        }
      }
      const qs = params.toString();
      if (qs) {
        url += `?${qs}`;
      }
    }

    /** @type {Record<string, string>} */
    const reqHeaders = {
      ...this.defaultHeaders,
      ...headers,
    };

    if (this.apiKey) {
      reqHeaders["X-API-Key"] = this.apiKey;
    }

    if (responseType === "json" && !reqHeaders["Accept"]) {
      reqHeaders["Accept"] = "application/json";
    } else if (responseType === "text" && !reqHeaders["Accept"]) {
      reqHeaders["Accept"] = "text/plain";
    } else if (responseType === "arrayBuffer" && !reqHeaders["Accept"]) {
      reqHeaders["Accept"] = "audio/wav";
    }

    /** @type {RequestInit} */
    const init = {
      method,
      headers: reqHeaders,
    };

    if (body !== undefined) {
      reqHeaders["Content-Type"] = "application/json";
      init.body = JSON.stringify(body);
    }

    const response = await this.fetchImpl(url, init);

    if (!response.ok) {
      const contentType = response.headers?.get?.("content-type") ?? "";
      const requestId = response.headers?.get?.("x-request-id") ?? null;
      const retryAfterRaw = response.headers?.get?.("retry-after") ?? null;
      const retryAfter =
        retryAfterRaw != null && /^\d+$/.test(retryAfterRaw.trim())
          ? Number.parseInt(retryAfterRaw.trim(), 10)
          : null;

      let parsedBody = null;
      let detail = response.statusText || `HTTP ${response.status}`;

      try {
        if (contentType.includes("application/json")) {
          parsedBody = await response.json();
          if (parsedBody && typeof parsedBody === "object" && "detail" in parsedBody) {
            detail = parsedBody.detail;
          } else if (parsedBody != null) {
            detail = parsedBody;
          }
        } else {
          const text = await response.text();
          parsedBody = text;
          if (text) {
            try {
              const maybeJson = JSON.parse(text);
              parsedBody = maybeJson;
              detail =
                maybeJson && typeof maybeJson === "object" && "detail" in maybeJson
                  ? maybeJson.detail
                  : text;
            } catch {
              detail = text;
            }
          }
        }
      } catch {
        // Keep statusText fallback if reading error body fails
      }

      throw new AuralisApiError(response.status, detail, {
        method,
        path,
        requestId,
        retryAfter,
        body: parsedBody,
      });
    }

    if (responseType === "text") {
      return response.text();
    }
    if (responseType === "arrayBuffer") {
      return response.arrayBuffer();
    }
    return response.json();
  }

  // ---------------------------------------------------------------------------
  // Router 1: Platform (probes, metrics, overview, providers, traceability)
  // ---------------------------------------------------------------------------

  healthz() {
    return this.#request("GET", "/healthz");
  }

  readyz() {
    return this.#request("GET", "/readyz");
  }

  metrics() {
    return this.#request("GET", "/metrics", { responseType: "text" });
  }

  getPlatformOverview() {
    return this.#request("GET", "/api/v1/platform/overview");
  }

  getProviders() {
    return this.#request("GET", "/api/v1/platform/providers");
  }

  getTraceability() {
    return this.#request("GET", "/api/v1/research/traceability");
  }

  // ---------------------------------------------------------------------------
  // Router 2: Duplex (sessions, local WAV transcription)
  // ---------------------------------------------------------------------------

  createSession(config = {}) {
    return this.#request("POST", "/api/v1/sessions", { body: config });
  }

  getSession(sessionId) {
    return this.#request("GET", `/api/v1/sessions/${encodeURIComponent(sessionId)}`);
  }

  transcribeDuplexWav(request = {}) {
    return this.#request("POST", "/api/v1/duplex/transcribe-wav", { body: request });
  }

  // ---------------------------------------------------------------------------
  // Router 3: Hear (sample WAV, spatial/acoustic DSP, adversarial stress)
  // ---------------------------------------------------------------------------

  getSampleWav(options = {}) {
    return this.#request("GET", "/api/v1/audio/sample-wav", {
      query: {
        kind: options.kind,
        duration_s: options.duration_s,
      },
      responseType: "arrayBuffer",
    });
  }

  processHearFrame(request = {}) {
    return this.#request("POST", "/api/v1/hear/process-frame", { body: request });
  }

  processHearWav(request = {}) {
    return this.#request("POST", "/api/v1/hear/process-wav", { body: request });
  }

  stressHearWav(request = {}) {
    return this.#request("POST", "/api/v1/hear/stress-wav", { body: request });
  }

  // ---------------------------------------------------------------------------
  // Router 4: Care (parity report, speaker profiles, check-ins, WAV analysis)
  // ---------------------------------------------------------------------------

  getCareParityReport() {
    return this.#request("GET", "/api/v1/care/parity-report");
  }

  createCareProfile(request) {
    return this.#request("POST", "/api/v1/care/profiles", { body: request });
  }

  listCareProfiles() {
    return this.#request("GET", "/api/v1/care/profiles");
  }

  logCareCheckin(profileId, request) {
    return this.#request(
      "POST",
      `/api/v1/care/profiles/${encodeURIComponent(profileId)}/checkins`,
      { body: request },
    );
  }

  analyzeCareWav(request = {}) {
    return this.#request("POST", "/api/v1/care/analyze-wav", { body: request });
  }

  // ---------------------------------------------------------------------------
  // Router 5: Bridge (curation audit)
  // ---------------------------------------------------------------------------

  runBridgeCurationAudit(request = {}) {
    return this.#request("POST", "/api/v1/bridge/curation-audit", { body: request });
  }

  // ---------------------------------------------------------------------------
  // Router 6: Shield & Evals (consent ledger, verification, degradation, evals)
  // ---------------------------------------------------------------------------

  createConsent(request) {
    return this.#request("POST", "/api/v1/shield/consent", { body: request });
  }

  listConsents() {
    return this.#request("GET", "/api/v1/shield/consent");
  }

  revokeConsent(grantId) {
    return this.#request(
      "POST",
      `/api/v1/shield/consent/${encodeURIComponent(grantId)}/revoke`,
    );
  }

  verifyShieldAudio(request = {}) {
    return this.#request("POST", "/api/v1/shield/verify", { body: request });
  }

  degradeShieldWav(request = {}) {
    return this.#request("POST", "/api/v1/shield/degrade-wav", { body: request });
  }

  runEvals() {
    return this.#request("POST", "/api/v1/evals/run");
  }

  getLatestEvals() {
    return this.#request("GET", "/api/v1/evals/latest");
  }
}
