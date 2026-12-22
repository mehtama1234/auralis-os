#!/usr/bin/env python3
"""Live Production Stack Smoke Verifier for Auralis OS.

Boots a real uvicorn FastAPI server bound to an ephemeral localhost TCP port
backed by an isolated temporary SQLite database, then exercises four live
network verification phases:

  Phase 1 — Auth & Probes (/healthz, /readyz, unauthenticated 401 gate)
  Phase 2 — Python SDK (overview, 8/8 evals, WAV stress, consent grant->session->revoke->403)
  Phase 3 — TypeScript ESM SDK (Node 22 live HTTP readyz, overview, shield verify)
  Phase 4 — Auralis CLI bench (--requests 15, 0 errors) + Prometheus /metrics scrape
"""

from __future__ import annotations

import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
SERVICE_ROOT = REPO_ROOT / "services" / "api-bff"
PYTHON_SDK_ROOT = REPO_ROOT / "packages" / "auralis-sdk" / "python"
TS_SDK_CLIENT = REPO_ROOT / "packages" / "auralis-sdk" / "ts" / "src" / "client.mjs"
CLI_SCRIPT = REPO_ROOT / "packages" / "auralis-cli" / "auralis_cli.py"

SMOKE_API_KEY = "smoke-secret-key"
SMOKE_RATE_LIMIT_RPM = 600
STARTUP_TIMEOUT_S = 20.0

PROM_REQ_RE = re.compile(
    r'^auralis_http_requests_total\{method="([^"]+)",path="([^"]+)",status="(\d+)"\}\s+(\d+)$'
)

if str(PYTHON_SDK_ROOT) not in sys.path:
    sys.path.insert(0, str(PYTHON_SDK_ROOT))

from auralis_sdk import AuralisApiError, AuralisClient  # noqa: E402


def _allocate_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _wait_for_readyz(
    base_url: str,
    proc: subprocess.Popen[str],
    timeout_s: float = STARTUP_TIMEOUT_S,
) -> dict[str, Any]:
    deadline = time.monotonic() + timeout_s
    last_error = "server did not respond"
    ready_url = f"{base_url}/readyz"

    while time.monotonic() < deadline:
        exit_code = proc.poll()
        if exit_code is not None:
            stdout, stderr = proc.communicate(timeout=2)
            raise RuntimeError(
                f"uvicorn exited prematurely with code {exit_code}\n"
                f"--- stdout ---\n{stdout}\n--- stderr ---\n{stderr}"
            )
        try:
            with urllib.request.urlopen(ready_url, timeout=1.5) as resp:
                if resp.status == 200:
                    payload = json.loads(resp.read().decode("utf-8"))
                    if payload.get("status") == "ready" and payload.get("store_ok") is True:
                        return payload
                    last_error = f"unexpected /readyz payload: {payload}"
                else:
                    last_error = f"HTTP {resp.status}"
        except (urllib.error.URLError, OSError, json.JSONDecodeError) as exc:
            last_error = str(exc)
        time.sleep(0.15)

    raise TimeoutError(
        f"Timed out after {timeout_s:.1f}s waiting for {ready_url} == 200 ({last_error})"
    )


def _terminate_server(proc: subprocess.Popen[str]) -> None:
    if proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=5)
    for stream in (proc.stdout, proc.stderr):
        if stream is not None:
            try:
                stream.close()
            except OSError:
                pass


def _phase_1_auth_and_probes(base_url: str) -> dict[str, Any]:
    t0 = time.perf_counter()
    unauthed = AuralisClient(base_url=base_url)

    health = unauthed.healthz()
    assert health.get("status") == "ok", f"Expected /healthz status=ok, got {health}"
    assert health.get("platform") == "Auralis OS", f"Unexpected /healthz platform: {health}"

    ready = unauthed.readyz()
    assert ready.get("status") == "ready", f"Expected /readyz status=ready, got {ready}"
    assert ready.get("store_ok") is True, f"Expected /readyz store_ok=True, got {ready}"
    assert ready.get("research_index_ok") is True, f"Expected research_index_ok=True, got {ready}"

    got_401 = False
    try:
        unauthed.get_platform_overview()
    except AuralisApiError as exc:
        assert exc.status == 401, f"Expected 401 without API key, got {exc.status}: {exc}"
        got_401 = True
    assert got_401, "Expected /api/v1/platform/overview without API key to raise 401"

    return {
        "phase": "Phase 1 — Auth & Probes",
        "status": "PASS",
        "duration_ms": round((time.perf_counter() - t0) * 1000.0, 1),
        "details": "/healthz=200, /readyz=200 (store_ok=true), unauthenticated /api/v1/platform/overview=401",
    }


def _phase_2_python_sdk(base_url: str) -> dict[str, Any]:
    t0 = time.perf_counter()
    client = AuralisClient(base_url=base_url, api_key=SMOKE_API_KEY)

    overview = client.get_platform_overview()
    themes = overview.get("research_counts", {}).get("themes")
    assert themes == 8, f"Expected 8 research themes in overview, got {overview}"

    evals = client.run_evals()
    passed_gates = int(evals.get("passed_gates", 0))
    total_gates = int(evals.get("total_gates", 0))
    overall = str(evals.get("overall_status", "FAIL"))
    assert overall == "PASS" and passed_gates == 8 and total_gates == 8, (
        f"Expected 8/8 PASS from run_evals(), got {passed_gates}/{total_gates} {overall}"
    )

    stress = client.stress_hear_wav({"use_sample": True})
    assert int(stress.get("total_frames", 0)) > 0, f"Expected positive total_frames: {stress}"
    assert len(stress.get("stressed_wav_b64") or "") > 0, "Expected non-empty stressed_wav_b64"

    grant = client.create_consent(
        {
            "speaker_id": "spk_smoke_prod",
            "speaker_label": "Production Smoke Speaker",
            "allowed_products": ["duplex", "care", "shield"],
        }
    )
    grant_id = str(grant["grant_id"])
    assert grant.get("status") == "active", f"Expected active consent grant, got {grant}"

    session = client.create_session(
        {
            "product_id": "duplex",
            "preserve_voice": True,
            "consent_grant_id": grant_id,
        }
    )
    assert session.get("session_id"), f"Expected session_id, got {session}"
    assert session.get("consent_verified") is True, f"Expected consent_verified=True, got {session}"

    revoked = client.revoke_consent(grant_id)
    assert revoked.get("status") == "revoked", f"Expected revoked status, got {revoked}"

    got_403 = False
    try:
        client.create_session(
            {
                "product_id": "duplex",
                "preserve_voice": True,
                "consent_grant_id": grant_id,
            }
        )
    except AuralisApiError as exc:
        assert exc.status == 403, f"Expected 403 after consent revocation, got {exc.status}: {exc}"
        got_403 = True
    assert got_403, "Expected create_session(preserve_voice=True) to fail with 403 after revocation"

    return {
        "phase": "Phase 2 — Python SDK",
        "status": "PASS",
        "duration_ms": round((time.perf_counter() - t0) * 1000.0, 1),
        "details": (
            f"overview(themes={themes}), evals={passed_gates}/{total_gates} {overall}, "
            f"stress_wav(frames={stress['total_frames']}), consent(200->revoke->403)"
        ),
    }


def _phase_3_typescript_sdk(base_url: str) -> dict[str, Any]:
    t0 = time.perf_counter()
    js_script = r"""
import { pathToFileURL } from "node:url";

const clientUrl = pathToFileURL(process.env.SMOKE_TS_CLIENT_PATH).href;
const { AuralisClient } = await import(clientUrl);

const client = new AuralisClient({
  baseUrl: process.env.SMOKE_BASE_URL,
  apiKey: process.env.SMOKE_API_KEY,
});

const ready = await client.readyz();
if (ready.status !== "ready" || ready.store_ok !== true) {
  throw new Error(`Unexpected TS readyz(): ${JSON.stringify(ready)}`);
}

const overview = await client.getPlatformOverview();
if (!overview?.research_counts || overview.research_counts.themes !== 8) {
  throw new Error(`Unexpected TS getPlatformOverview(): ${JSON.stringify(overview)}`);
}

const shield = await client.verifyShieldAudio({
  channel_profile: "telephony_g711_8k",
  calibration_mode: "channel_calibrated",
});
if (shield.channel_profile !== "telephony_g711_8k") {
  throw new Error(`Unexpected TS verifyShieldAudio(): ${JSON.stringify(shield)}`);
}

console.log(JSON.stringify({
  ready_status: ready.status,
  store_ok: ready.store_ok,
  themes: overview.research_counts.themes,
  channel_profile: shield.channel_profile,
  calibration_mode: shield.calibration_mode,
}));
"""
    env = {
        **os.environ,
        "SMOKE_BASE_URL": base_url,
        "SMOKE_API_KEY": SMOKE_API_KEY,
        "SMOKE_TS_CLIENT_PATH": str(TS_SDK_CLIENT),
    }
    res = subprocess.run(
        ["node", "--input-type=module", "-e", js_script],
        cwd=str(REPO_ROOT),
        env=env,
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    if res.returncode != 0:
        raise RuntimeError(
            f"TypeScript SDK smoke failed (exit {res.returncode}):\n"
            f"stdout: {res.stdout}\nstderr: {res.stderr}"
        )
    summary = json.loads(res.stdout.strip().splitlines()[-1])
    assert summary["ready_status"] == "ready" and summary["store_ok"] is True
    assert summary["themes"] == 8
    assert summary["channel_profile"] == "telephony_g711_8k"

    return {
        "phase": "Phase 3 — TypeScript SDK",
        "status": "PASS",
        "duration_ms": round((time.perf_counter() - t0) * 1000.0, 1),
        "details": (
            f"Node ESM readyz=ready, overview(themes={summary['themes']}), "
            f"verifyShieldAudio({summary['channel_profile']}/{summary['calibration_mode']})"
        ),
    }


def _phase_4_cli_and_metrics(base_url: str) -> dict[str, Any]:
    t0 = time.perf_counter()
    cli_res = subprocess.run(
        [
            sys.executable,
            str(CLI_SCRIPT),
            "--base-url",
            base_url,
            "--api-key",
            SMOKE_API_KEY,
            "bench",
            "--requests",
            "15",
        ],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    if cli_res.returncode != 0:
        raise RuntimeError(
            f"Auralis CLI bench failed (exit {cli_res.returncode}):\n"
            f"stdout: {cli_res.stdout}\nstderr: {cli_res.stderr}"
        )
    bench = json.loads(cli_res.stdout)
    assert bench.get("errors") == 0, f"Expected 0 bench errors, got {bench}"
    assert bench.get("succeeded") == 15, f"Expected 15 succeeded requests, got {bench}"
    assert bench.get("requests") == 15, f"Expected 15 total requests, got {bench}"

    client = AuralisClient(base_url=base_url, api_key=SMOKE_API_KEY)
    metrics_text = client.metrics()
    assert "auralis_http_requests_total" in metrics_text, "Missing auralis_http_requests_total in /metrics"

    series: dict[tuple[str, str, int], int] = {}
    for line in metrics_text.splitlines():
        match = PROM_REQ_RE.match(line.strip())
        if match:
            method, path, status_str, count_str = match.groups()
            series[(method, path, int(status_str))] = int(count_str)

    total_recorded = sum(series.values())
    assert total_recorded >= 25, (
        f"Expected >=25 recorded HTTP requests in Prometheus /metrics, got {total_recorded}"
    )
    assert series.get(("GET", "/api/v1/platform/overview", 401), 0) >= 1, (
        "Expected 401 auth rejection recorded in /metrics"
    )
    assert series.get(("GET", "/api/v1/platform/overview", 200), 0) >= 2, (
        "Expected 200 overview requests (Python + TS SDKs) recorded in /metrics"
    )
    assert series.get(("POST", "/api/v1/sessions", 403), 0) >= 1, (
        "Expected 403 revoked-consent rejection recorded in /metrics"
    )
    assert series.get(("POST", "/api/v1/hear/process-frame", 200), 0) >= 5, (
        "Expected CLI bench /api/v1/hear/process-frame traffic recorded in /metrics"
    )
    assert series.get(("POST", "/api/v1/shield/verify", 200), 0) >= 5, (
        "Expected CLI bench + TS SDK /api/v1/shield/verify traffic recorded in /metrics"
    )

    return {
        "phase": "Phase 4 — CLI Bench & /metrics",
        "status": "PASS",
        "duration_ms": round((time.perf_counter() - t0) * 1000.0, 1),
        "details": (
            f"CLI bench={bench['succeeded']}/{bench['requests']} (0 errors, "
            f"{bench['rps']} rps, p95={bench['p95_ms']} ms), "
            f"Prometheus auralis_http_requests_total={total_recorded} across {len(series)} series"
        ),
    }


def main() -> int:
    total_t0 = time.perf_counter()
    port = _allocate_free_port()
    base_url = f"http://127.0.0.1:{port}"
    scorecard: list[dict[str, Any]] = []

    with tempfile.TemporaryDirectory(prefix="auralis-prod-smoke-") as tmpdir:
        db_path = Path(tmpdir) / "auralis_smoke.db"
        env = {
            **os.environ,
            "AURALIS_ENV": "production_smoke",
            "AURALIS_DB_PATH": str(db_path),
            "AURALIS_API_KEY": SMOKE_API_KEY,
            "AURALIS_RATE_LIMIT_RPM": str(SMOKE_RATE_LIMIT_RPM),
            "PYTHONUNBUFFERED": "1",
        }
        cmd = [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
            "--log-level",
            "warning",
        ]
        proc = subprocess.Popen(
            cmd,
            cwd=str(SERVICE_ROOT),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            _wait_for_readyz(base_url, proc)
            scorecard.append(_phase_1_auth_and_probes(base_url))
            scorecard.append(_phase_2_python_sdk(base_url))
            scorecard.append(_phase_3_typescript_sdk(base_url))
            scorecard.append(_phase_4_cli_and_metrics(base_url))
        finally:
            _terminate_server(proc)

    total_ms = round((time.perf_counter() - total_t0) * 1000.0, 1)
    print("=" * 78)
    print(f"AURALIS OS LIVE PRODUCTION STACK SMOKE SCORECARD  ({base_url})")
    print("=" * 78)
    for row in scorecard:
        print(f"[{row['status']}] {row['phase']:<30} ({row['duration_ms']:>6.1f} ms)")
        print(f"       {row['details']}")
    print("-" * 78)
    print(f"OVERALL: {len(scorecard)}/4 PHASES PASS | 0 ERRORS | TOTAL {total_ms:.1f} ms")
    print("=" * 78)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
