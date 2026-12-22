"""Production-readiness tests: readiness probes, Prometheus metrics, X-Request-ID, API key auth, rate limiting, and bounded WAV decoding."""

from __future__ import annotations

import base64
import sys
from pathlib import Path

from fastapi.testclient import TestClient

SERVICE_ROOT = Path(__file__).resolve().parents[1]
if str(SERVICE_ROOT) not in sys.path:
    sys.path.insert(0, str(SERVICE_ROOT))

from app.config import AuralisSettings  # noqa: E402
from app.main import create_app  # noqa: E402


def test_readyz_deep_checks_store_and_research_index(tmp_path: Path) -> None:
    app = create_app(db_path=tmp_path / "readyz.db")
    client = TestClient(app)

    res = client.get("/readyz")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ready"
    assert body["store_ok"] is True
    assert body["research_index_ok"] is True


def test_metrics_prometheus_exposition_and_ws_gauge(tmp_path: Path) -> None:
    app = create_app(db_path=tmp_path / "metrics.db")
    client = TestClient(app)

    # Trigger at least one API call before scraping /metrics
    assert client.get("/healthz").status_code == 200
    assert client.get("/api/v1/platform/overview").status_code == 200

    res = client.get("/metrics")
    assert res.status_code == 200
    assert "text/plain" in res.headers["content-type"]
    text = res.text
    assert "auralis_http_requests_total" in text
    assert "auralis_http_request_duration_ms_sum" in text
    assert "auralis_active_ws_sessions 0" in text
    assert "auralis_rate_limited_total 0" in text

    # Verify active_ws_sessions increments while connected and returns to 0 on disconnect
    sess = client.post("/api/v1/sessions", json={"product_id": "duplex"}).json()
    with client.websocket_connect(f"/ws/v1/audio/{sess['session_id']}"):
        mid = client.get("/metrics").text
        assert "auralis_active_ws_sessions 1" in mid
    after = client.get("/metrics").text
    assert "auralis_active_ws_sessions 0" in after


def test_request_id_generated_and_echoed(tmp_path: Path) -> None:
    app = create_app(db_path=tmp_path / "reqid.db")
    client = TestClient(app)

    r1 = client.get("/healthz")
    assert r1.status_code == 200
    assert "x-request-id" in r1.headers
    assert len(r1.headers["x-request-id"]) >= 8

    custom_id = "trace-auralis-2026-001"
    r2 = client.get("/healthz", headers={"X-Request-ID": custom_id})
    assert r2.status_code == 200
    assert r2.headers["x-request-id"] == custom_id


def test_api_key_enforcement_and_probe_exemption(tmp_path: Path) -> None:
    settings = AuralisSettings(
        db_path=tmp_path / "auth.db",
        api_key="auralis-prod-secret-key",
    )
    app = create_app(settings=settings)
    client = TestClient(app)

    # Probes remain unauthenticated
    assert client.get("/healthz").status_code == 200
    assert client.get("/readyz").status_code == 200
    assert client.get("/metrics").status_code == 200

    # Missing or wrong API key -> 401
    assert client.get("/api/v1/platform/overview").status_code == 401
    assert (
        client.get(
            "/api/v1/platform/overview", headers={"X-API-Key": "wrong-key"}
        ).status_code
        == 401
    )

    # Valid X-API-Key -> 200
    ok_header = client.get(
        "/api/v1/platform/overview",
        headers={"X-API-Key": "auralis-prod-secret-key"},
    )
    assert ok_header.status_code == 200

    # Valid Authorization: Bearer <key> -> 200
    ok_bearer = client.get(
        "/api/v1/platform/overview",
        headers={"Authorization": "Bearer auralis-prod-secret-key"},
    )
    assert ok_bearer.status_code == 200


def test_rate_limit_rpm_triggers_429_with_retry_after(tmp_path: Path) -> None:
    settings = AuralisSettings(
        db_path=tmp_path / "ratelimit.db",
        rate_limit_rpm=3,
    )
    app = create_app(settings=settings)
    client = TestClient(app)

    for _ in range(3):
        assert client.get("/api/v1/platform/overview").status_code == 200

    blocked = client.get("/api/v1/platform/overview")
    assert blocked.status_code == 429
    assert "retry-after" in blocked.headers
    assert int(blocked.headers["retry-after"]) >= 1

    # Probes are never rate-limited and metrics reflects the 429 counter
    metrics_res = client.get("/metrics")
    assert metrics_res.status_code == 200
    assert "auralis_rate_limited_total 1" in metrics_res.text


def test_max_wav_bytes_rejects_oversized_upload_with_413(tmp_path: Path) -> None:
    settings = AuralisSettings(
        db_path=tmp_path / "wavlimit.db",
        max_wav_bytes=256,
    )
    app = create_app(settings=settings)
    client = TestClient(app)

    oversized_b64 = base64.b64encode(b"\x00" * 512).decode("ascii")
    res = client.post(
        "/api/v1/hear/process-wav",
        json={"wav_b64": oversized_b64, "use_sample": False},
    )
    assert res.status_code == 413

    # Invalid base64 still returns 400
    bad_res = client.post(
        "/api/v1/hear/process-wav",
        json={"wav_b64": "!!!not-valid-base64!!!", "use_sample": False},
    )
    assert bad_res.status_code == 400
