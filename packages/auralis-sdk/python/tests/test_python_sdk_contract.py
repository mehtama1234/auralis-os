"""Contract and live-app roundtrip tests for the zero-dependency Python Auralis SDK."""

from __future__ import annotations

import json
import re
import sys
import urllib.parse
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

REPO_ROOT = Path(__file__).resolve().parents[4]
PYTHON_SDK_ROOT = Path(__file__).resolve().parents[1]
SERVICE_ROOT = REPO_ROOT / "services" / "api-bff"
OPENAPI_PATH = REPO_ROOT / "docs" / "openapi.json"

for p in (str(PYTHON_SDK_ROOT), str(SERVICE_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from auralis_sdk import AuralisApiError, AuralisClient, TransportResponse  # noqa: E402
from app.config import AuralisSettings  # noqa: E402
from app.main import create_app  # noqa: E402

HTTP_METHODS = {"get", "post", "put", "patch", "delete", "head", "options"}


def _normalize_path(pathname: str) -> str:
    pathname = re.sub(
        r"^/api/v1/sessions/[^/]+$",
        "/api/v1/sessions/{session_id}",
        pathname,
    )
    pathname = re.sub(
        r"^/api/v1/care/profiles/[^/]+/checkins$",
        "/api/v1/care/profiles/{profile_id}/checkins",
        pathname,
    )
    pathname = re.sub(
        r"^/api/v1/shield/consent/[^/]+/revoke$",
        "/api/v1/shield/consent/{grant_id}/revoke",
        pathname,
    )
    return pathname


def _make_testclient_transport(test_client: TestClient):
    """Adapt FastAPI TestClient to AuralisClient's transport callable interface."""

    def _transport(
        method: str,
        url: str,
        headers: dict[str, str],
        body: bytes | None,
        timeout: float,
    ) -> TransportResponse:
        del timeout
        parsed = urllib.parse.urlsplit(url)
        target = parsed.path
        if parsed.query:
            target = f"{target}?{parsed.query}"
        resp = test_client.request(method, target, headers=headers, content=body)
        return TransportResponse(
            status=resp.status_code,
            headers=dict(resp.headers.items()),
            body=resp.content,
            reason=resp.reason_phrase,
        )

    return _transport


def test_openapi_full_26_operation_coverage() -> None:
    """Verify AuralisClient covers 100% of HTTP method+path pairs in docs/openapi.json."""
    spec = json.loads(OPENAPI_PATH.read_text(encoding="utf-8"))
    expected_ops: set[str] = set()
    for route_path, path_item in spec["paths"].items():
        for method in path_item:
            if method.lower() in HTTP_METHODS:
                expected_ops.add(f"{method.upper()} {route_path}")

    assert len(spec["paths"]) == 24
    assert len(expected_ops) == 26

    observed_ops: set[str] = set()

    def mock_transport(
        method: str,
        url: str,
        headers: dict[str, str],
        body: bytes | None,
        timeout: float,
    ) -> TransportResponse:
        del headers, body, timeout
        parsed = urllib.parse.urlsplit(url)
        observed_ops.add(f"{method.upper()} {_normalize_path(parsed.path)}")
        if parsed.path == "/metrics":
            return TransportResponse(
                status=200,
                headers={"content-type": "text/plain; version=0.0.4; charset=utf-8"},
                body=b"# HELP auralis_active_ws_sessions\nauralis_active_ws_sessions 0\n",
                reason="OK",
            )
        if parsed.path == "/api/v1/audio/sample-wav":
            return TransportResponse(
                status=200,
                headers={"content-type": "audio/wav"},
                body=b"RIFF\x00\x00\x00\x00WAVE",
                reason="OK",
            )
        return TransportResponse(
            status=200,
            headers={"content-type": "application/json"},
            body=b'{"ok": true}',
            reason="OK",
        )

    client = AuralisClient("http://localhost:8000/", transport=mock_transport)

    # Router 1: Platform (6)
    assert client.healthz()["ok"] is True
    assert client.readyz()["ok"] is True
    assert "auralis_active_ws_sessions" in client.metrics()
    client.get_platform_overview()
    client.get_providers()
    client.get_traceability()

    # Router 2: Duplex (3)
    client.create_session({"product_id": "duplex"})
    client.get_session("sess-123")
    client.transcribe_duplex_wav({"use_sample": True})

    # Router 3: Hear (4)
    wav_bytes = client.get_sample_wav(kind="dual_tone_noisy", duration_s=1.0)
    assert wav_bytes.startswith(b"RIFF")
    client.process_hear_frame({"window_ms": 25})
    client.process_hear_wav({"use_sample": True})
    client.stress_hear_wav({"use_sample": True})

    # Router 4: Care (5)
    client.get_care_parity_report()
    client.create_care_profile(
        {
            "speaker_id": "spk-1",
            "display_name": "Speaker One",
            "consent_grant_id": "grant-123",
        }
    )
    client.list_care_profiles()
    client.log_care_checkin(
        "prof-123",
        {
            "speaking_rate_wpm": 110,
            "pause_ratio": 0.2,
            "harmonic_noise_ratio_db": 14.5,
        },
    )
    client.analyze_care_wav({"use_sample": True})

    # Router 5: Bridge (1)
    client.run_bridge_curation_audit({"confidence_threshold": 0.8})

    # Router 6: Shield & Evals (7)
    client.create_consent({"speaker_id": "spk-1", "speaker_label": "Speaker One"})
    client.list_consents()
    client.revoke_consent("grant-123")
    client.verify_shield_audio({"channel_profile": "telephony_g711_8k"})
    client.degrade_shield_wav({"use_sample": True})
    client.run_evals()
    client.get_latest_evals()

    missing = sorted(expected_ops - observed_ops)
    assert missing == [], f"OpenAPI routes missing from AuralisClient: {missing}"

    # WebSocket URL builder (http -> ws, https -> wss, path prefix + encoding)
    assert (
        client.audio_websocket_url("sess-123")
        == "ws://localhost:8000/ws/v1/audio/sess-123"
    )
    tls_client = AuralisClient(
        "https://api.auralis.example/prefix/", transport=mock_transport
    )
    assert (
        tls_client.audio_websocket_url("sess/42")
        == "wss://api.auralis.example/prefix/ws/v1/audio/sess%2F42"
    )


def test_api_key_header_and_error_handling() -> None:
    """Verify X-API-Key injection and typed AuralisApiError for 401, 403, and 429."""
    captured_headers: list[dict[str, str]] = []

    def ok_transport(
        method: str,
        url: str,
        headers: dict[str, str],
        body: bytes | None,
        timeout: float,
    ) -> TransportResponse:
        del method, url, body, timeout
        captured_headers.append(dict(headers))
        return TransportResponse(
            status=200,
            headers={"content-type": "application/json"},
            body=b'{"status": "ok"}',
            reason="OK",
        )

    authed = AuralisClient(
        "http://localhost:8000", api_key="secret-auralis-key", transport=ok_transport
    )
    authed.get_platform_overview()
    authed.create_session({"product_id": "duplex"})
    assert captured_headers[0]["X-API-Key"] == "secret-auralis-key"
    assert captured_headers[1]["X-API-Key"] == "secret-auralis-key"

    public = AuralisClient("http://localhost:8000", transport=ok_transport)
    public.healthz()
    assert "X-API-Key" not in captured_headers[2]

    error_cases = [
        (401, "Unauthorized: valid API key required", {"X-Request-ID": "req-401"}, None),
        (403, "Consent grant revoked or expired", {"X-Request-ID": "req-403"}, None),
        (
            429,
            "Rate limit exceeded",
            {"X-Request-ID": "req-429", "Retry-After": "37"},
            37,
        ),
    ]
    for status_code, detail, resp_headers, expected_retry in error_cases:
        def err_transport(
            method: str,
            url: str,
            headers: dict[str, str],
            body: bytes | None,
            timeout: float,
            _status: int = status_code,
            _detail: str = detail,
            _headers: dict[str, str] = resp_headers,
        ) -> TransportResponse:
            del method, url, headers, body, timeout
            return TransportResponse(
                status=_status,
                headers={"content-type": "application/json", **_headers},
                body=json.dumps({"detail": _detail}).encode("utf-8"),
                reason="Error",
            )

        err_client = AuralisClient(
            "http://localhost:8000", api_key="bad-key", transport=err_transport
        )
        with pytest.raises(AuralisApiError) as exc_info:
            err_client.get_platform_overview()

        err = exc_info.value
        assert err.status == status_code
        assert err.detail == detail
        assert err.method == "GET"
        assert err.path == "/api/v1/platform/overview"
        assert err.request_id == resp_headers["X-Request-ID"]
        assert err.retry_after == expected_retry


def test_live_roundtrip_against_create_app(tmp_path: Path) -> None:
    """Exercise AuralisClient live against create_app() via in-memory TestClient transport."""
    settings = AuralisSettings(
        db_path=tmp_path / "sdk_live_roundtrip.db",
        api_key="live-sdk-secret",
        rate_limit_rpm=100,
    )
    app = create_app(settings=settings)
    tc = TestClient(app)
    transport = _make_testclient_transport(tc)

    # Unauthenticated client hits 401 on protected /api/v1/* endpoints, but /healthz works
    unauthed = AuralisClient("http://testserver", transport=transport)
    health = unauthed.healthz()
    assert health["platform"] == "Auralis OS"
    with pytest.raises(AuralisApiError) as exc_401:
        unauthed.get_platform_overview()
    assert exc_401.value.status == 401
    assert exc_401.value.request_id is not None

    # Authenticated client completes full multi-router live roundtrip
    client = AuralisClient(
        "http://testserver", api_key="live-sdk-secret", transport=transport
    )
    ready = client.readyz()
    assert ready["status"] == "ready"
    prom_text = client.metrics()
    assert "auralis_http_requests_total" in prom_text

    overview = client.get_platform_overview()
    assert overview["research_counts"]["themes"] == 8

    # Duplex session create + fetch
    session = client.create_session({"product_id": "duplex"})
    fetched = client.get_session(session["session_id"])
    assert fetched["session_id"] == session["session_id"]

    # Hear sample WAV bytes + frame DSP
    wav = client.get_sample_wav(kind="dual_tone_noisy", duration_s=0.5)
    assert wav.startswith(b"RIFF")
    hear_res = client.process_hear_frame({"window_ms": 64})
    assert hear_res["window_ms"] == 64

    # Shield consent create -> Care profile -> check-in -> Shield revoke
    grant = client.create_consent(
        {"speaker_id": "spk_sdk_1", "speaker_label": "SDK Roundtrip Speaker"}
    )
    grant_id = grant["grant_id"]
    profile = client.create_care_profile(
        {
            "speaker_id": "spk_sdk_1",
            "display_name": "SDK Roundtrip Speaker",
            "consent_grant_id": grant_id,
        }
    )
    checkin = client.log_care_checkin(
        profile["profile_id"],
        {
            "speaking_rate_wpm": 115.0,
            "pause_ratio": 0.18,
            "harmonic_noise_ratio_db": 15.2,
        },
    )
    assert checkin["profile_id"] == profile["profile_id"]
    revoked = client.revoke_consent(grant_id)
    assert revoked["status"] == "revoked"

    # Bridge curation audit + Shield evals
    audit = client.run_bridge_curation_audit({"confidence_threshold": 0.9})
    assert audit["confidence_threshold"] == 0.9
    assert "label_accuracy_pct" in audit
    evals = client.get_latest_evals()
    assert isinstance(evals, dict) and len(evals) > 0
