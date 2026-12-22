"""Comprehensive integration tests for Auralis OS Backend (Waves 1, 2, and 3)."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

SERVICE_ROOT = Path(__file__).resolve().parents[1]
if str(SERVICE_ROOT) not in sys.path:
    sys.path.insert(0, str(SERVICE_ROOT))

from app.main import create_app  # noqa: E402


@pytest.fixture()
def client(tmp_path: Path) -> TestClient:
    app = create_app(db_path=tmp_path / "test_auralis.db")
    return TestClient(app)


def test_platform_overview_and_traceability(client: TestClient) -> None:
    r = client.get("/healthz")
    assert r.status_code == 200
    assert r.json()["platform"] == "Auralis OS"

    ov = client.get("/api/v1/platform/overview").json()
    assert ov["research_counts"]["themes"] == 8
    assert ov["research_counts"]["subthemes"] == 34
    assert ov["research_counts"]["concepts"] == 72
    assert len(ov["products"]) == 5

    tr = client.get("/api/v1/research/traceability").json()
    assert len(tr["mml_packets"]) == 8
    assert len(tr["labs_by_id"]) == 8


def test_shield_consent_lifecycle_and_codec_shift(client: TestClient) -> None:
    # 1. Create active consent
    grant = client.post(
        "/api/v1/shield/consent",
        json={
            "speaker_id": "spk_001",
            "speaker_label": "Dr. Maya Patel",
            "allowed_products": ["duplex", "care", "bridge"],
            "scope": "voice_synthesis",
        },
    )
    assert grant.status_code == 200
    grant_id = grant.json()["grant_id"]
    assert grant.json()["status"] == "active"

    # 2. Session with active consent succeeds
    ok_sess = client.post(
        "/api/v1/sessions",
        json={"product_id": "duplex", "preserve_voice": True, "consent_grant_id": grant_id},
    )
    assert ok_sess.status_code == 200
    assert ok_sess.json()["consent_verified"] is True

    # 3. Revoke consent -> immediate 403 block on new voice-preserving session
    rev = client.post(f"/api/v1/shield/consent/{grant_id}/revoke")
    assert rev.status_code == 200
    assert rev.json()["status"] == "revoked"

    blocked = client.post(
        "/api/v1/sessions",
        json={"product_id": "duplex", "preserve_voice": True, "consent_grant_id": grant_id},
    )
    assert blocked.status_code == 403

    # 4. Lab 08 codec-shift verification (uncalibrated vs calibrated)
    uncal = client.post(
        "/api/v1/shield/verify",
        json={
            "channel_profile": "telephony_g711_8k",
            "calibration_mode": "uncalibrated_clean_threshold",
        },
    ).json()
    assert uncal["effective_far_pct"] == 4.6
    assert uncal["effective_frr_pct"] == 8.3
    assert uncal["decision"] == "challenge"

    cal = client.post(
        "/api/v1/shield/verify",
        json={
            "channel_profile": "telephony_g711_8k",
            "calibration_mode": "channel_calibrated",
        },
    ).json()
    assert cal["effective_far_pct"] < uncal["effective_far_pct"]
    assert cal["decision"] == "allow"

    # 5. 8-Gate Eval Runner
    ev = client.post("/api/v1/evals/run").json()
    assert ev["total_gates"] == 8
    assert ev["passed_gates"] == 8
    assert ev["overall_status"] == "PASS"


def test_duplex_websocket_turn_taking_barge_in_and_tokens(client: TestClient) -> None:
    sess = client.post(
        "/api/v1/sessions",
        json={
            "product_id": "duplex",
            "architecture_mode": "hybrid-audio-adapter",
            "codec_hz": 12.5,
            "endpointing_mode": "semantic",
        },
    ).json()
    assert sess["tokens_per_minute"] == 6000
    sid = sess["session_id"]

    with client.websocket_connect(f"/ws/v1/audio/{sid}") as ws:
        # Stream binary 20ms PCM frame
        ws.send_bytes(b"\x00\x01" * 320)
        evt = ws.receive_json()
        assert evt["state"] == "user_speaking"
        assert evt["total_latency_ms"] < 300.0
        assert evt["false_cutoff_risk_pct"] == 7.0

        # Mid-thought 320ms pause -> semantic mode holds turn (pause_evaluating)
        ws.send_json({"type": "pause", "pause_ms": 320})
        pause_evt = ws.receive_json()
        assert pause_evt["state"] == "pause_evaluating"

        # True barge-in -> < 30ms flush
        ws.send_json({"type": "barge_in", "is_backchannel": False})
        bi = ws.receive_json()
        assert bi["state"] == "barge_in_yield"
        assert bi["barge_in_flush_ms"] < 30.0

        # Switch to 75 Hz -> 6x token burn (36,000 tokens/min)
        ws.send_json({"type": "config_update", "config": {"codec_hz": 75.0, "endpointing_mode": "fixed_300ms"}})
        ack = ws.receive_json()
        assert ack["tokens_per_minute"] == 36000

        # Critical-entity guard check (Lab 03)
        ws.send_json({"type": "transcript_probe", "text": "Refill Metformin 500mg for Dr. Patel"})
        delta = ws.receive_json()
        assert len(delta["critical_entities"]) >= 2
        assert all(e["verified"] for e in delta["critical_entities"])


def test_hear_care_and_bridge_engines(client: TestClient) -> None:
    # Auralis Hear (Labs 01 & 02)
    h10 = client.post("/api/v1/hear/process-frame", json={"window_ms": 10, "input_snr_db": 0.0}).json()
    assert h10["resolves_close_tones"] is False
    h25 = client.post("/api/v1/hear/process-frame", json={"window_ms": 25, "input_snr_db": 0.0}).json()
    assert h25["resolves_close_tones"] is True
    assert h25["snr_gain_db"] > 3.0
    assert h25["within_10ms_budget"] is True

    # Auralis Care (Lab 06)
    parity = client.get("/api/v1/care/parity-report").json()
    assert parity["baseline_worst_group_ratio"] == 6.7

    grant = client.post(
        "/api/v1/shield/consent",
        json={"speaker_id": "pat_1", "speaker_label": "Patient A", "allowed_products": ["care"], "scope": "longitudinal_biomarker"},
    ).json()
    prof = client.post(
        "/api/v1/care/profiles",
        json={"speaker_id": "pat_1", "display_name": "Patient A", "speech_group": "dysarthric", "consent_grant_id": grant["grant_id"]},
    ).json()
    chk = client.post(
        f"/api/v1/care/profiles/{prof['profile_id']}/checkins",
        json={"speaking_rate_wpm": 95.0, "pause_ratio": 0.28, "harmonic_noise_ratio_db": 14.5, "recording_snr_db": 9.0},
    ).json()
    assert chk["recording_quality_ok"] is False
    assert chk["confound_warning"] is not None

    # Auralis Bridge (Lab 07)
    erased = client.post(
        "/api/v1/bridge/curation-audit",
        json={"confidence_threshold": 0.90, "stratified_quota_enabled": False},
    ).json()
    assert erased["regional_accent_share_pct"] == 2.6
    assert erased["passes_accent_floor_25pct"] is False

    protected = client.post(
        "/api/v1/bridge/curation-audit",
        json={"confidence_threshold": 0.90, "stratified_quota_enabled": True},
    ).json()
    assert protected["passes_accent_floor_25pct"] is True
