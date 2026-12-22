"""Unit & integration tests for Local Neural Inference & Pure-Python Acoustic Biomarker DSP."""

from __future__ import annotations

import base64
import math
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

SERVICE_ROOT = Path(__file__).resolve().parents[1]
if str(SERVICE_ROOT) not in sys.path:
    sys.path.insert(0, str(SERVICE_ROOT))

from app.engines.neural_inference import (  # noqa: E402
    analyze_wav_biomarkers,
    transcribe_wav_local,
)
from app.engines.real_audio import _encode_wav_16bit_mono, _lcg_noise, generate_sample_wav  # noqa: E402
from app.main import create_app  # noqa: E402


@pytest.fixture()
def client(tmp_path: Path) -> TestClient:
    app = create_app(db_path=tmp_path / "test_neural_inference.db")
    return TestClient(app)


def test_analyze_wav_biomarkers_on_speech_cadence() -> None:
    wav_bytes = generate_sample_wav(kind="speech_cadence", duration_s=1.5, sample_rate=16000)
    res = analyze_wav_biomarkers(wav_bytes)

    assert res["sample_rate"] == 16000
    assert res["duration_s"] == pytest.approx(1.5, abs=0.05)
    # speech_cadence bursts have F0 = 145, 165, 138 Hz
    assert 120.0 <= res["f0_hz"] <= 190.0
    assert 0.0 <= res["jitter_pct"] < 15.0
    assert 0.05 <= res["pause_ratio"] <= 0.65
    assert res["speaking_rate_wpm"] > 40.0
    assert res["harmonic_noise_ratio_db"] > 0.0
    assert res["recording_snr_db"] >= 12.0
    assert res["recording_quality_ok"] is True
    assert res["confound_warning"] is None
    assert res["voiced_segments"] >= 3


def test_analyze_wav_biomarkers_flags_low_snr_confound() -> None:
    # Build a noisy WAV where broadband noise dominates (~5 dB SNR -> < 12 dB)
    sr = 16000
    n = sr
    noise = _lcg_noise(n, seed=999111)
    samples: list[float] = []
    for i in range(n):
        t = i / sr
        val = 0.22 * noise[i]
        if 0.2 <= t <= 0.8:
            val += 0.25 * math.sin(2.0 * math.pi * 150.0 * t)
        samples.append(max(-0.98, min(0.98, val)))
    noisy_wav = _encode_wav_16bit_mono(samples, sample_rate=sr)

    res = analyze_wav_biomarkers(noisy_wav)
    assert res["recording_snr_db"] < 12.0
    assert res["recording_quality_ok"] is False
    assert res["confound_warning"] is not None
    assert "SNR" in res["confound_warning"]


def test_transcribe_wav_local_deterministic_cadence_and_entity_lock() -> None:
    wav_bytes = generate_sample_wav(kind="speech_cadence", duration_s=1.5, sample_rate=16000)
    hint = "Refill Metformin 500mg for Dr. Priya Nair under RX-409."

    res = transcribe_wav_local(wav_bytes, entity_lock=True, reference_hint=hint)
    assert res["engine"] == "deterministic_zero_gpu_cadence"
    assert res["duration_s"] == pytest.approx(1.5, abs=0.05)
    assert res["voiced_segments"] >= 3
    assert res["transcript"] == hint
    assert res["latency_ms"] >= 0.0

    spans = {e["span"] for e in res["critical_entities"]}
    assert "500mg" in spans
    assert "RX-409" in spans
    assert all(e["verified"] is True for e in res["critical_entities"])


def test_duplex_transcribe_and_care_analyze_wav_endpoints(client: TestClient) -> None:
    # 1. Provider status exposes faster_whisper_installed & real_biomarker_dsp
    prov = client.get("/api/v1/platform/providers")
    assert prov.status_code == 200
    prov_body = prov.json()
    assert isinstance(prov_body["faster_whisper_installed"], bool)
    assert prov_body["real_biomarker_dsp"] is True

    # 2. POST /api/v1/duplex/transcribe-wav (built-in sample + explicit wav_b64)
    hint = "Confirm Losartan 50mg order CODE-882 for Elena Vasquez."
    tr_sample = client.post(
        "/api/v1/duplex/transcribe-wav",
        json={"use_sample": True, "entity_lock": True, "reference_hint": hint},
    )
    assert tr_sample.status_code == 200
    tr_body = tr_sample.json()
    assert tr_body["engine"] in ("deterministic_zero_gpu_cadence", "faster_whisper_tiny_int8")
    assert tr_body["duration_s"] == pytest.approx(1.5, abs=0.05)
    assert tr_body["voiced_segments"] >= 3
    assert tr_body["latency_ms"] >= 0.0
    assert any(e["span"] == "50mg" for e in tr_body["critical_entities"])

    wav_bytes = generate_sample_wav(kind="speech_cadence", duration_s=1.2, sample_rate=16000)
    tr_custom = client.post(
        "/api/v1/duplex/transcribe-wav",
        json={
            "wav_b64": base64.b64encode(wav_bytes).decode("ascii"),
            "entity_lock": False,
            "reference_hint": "Dose 25ml verified.",
        },
    )
    assert tr_custom.status_code == 200
    assert tr_custom.json()["duration_s"] == pytest.approx(1.2, abs=0.05)
    assert tr_custom.json()["critical_entities"][0]["verified"] is False

    # 3. POST /api/v1/care/analyze-wav without profile_id
    bio_res = client.post(
        "/api/v1/care/analyze-wav",
        json={"use_sample": True},
    )
    assert bio_res.status_code == 200
    bio_body = bio_res.json()
    assert 120.0 <= bio_body["f0_hz"] <= 190.0
    assert bio_body["recording_quality_ok"] is True
    assert bio_body["checkin"] is None

    # 4. POST /api/v1/care/analyze-wav WITH profile_id -> auto-logs CareEngine check-in!
    grant = client.post(
        "/api/v1/shield/consent",
        json={
            "speaker_id": "spk_bio_01",
            "speaker_label": "Biomarker Test Speaker",
            "allowed_products": ["care"],
            "scope": "longitudinal_biomarker",
            "expires_days": 30,
        },
    ).json()
    profile = client.post(
        "/api/v1/care/profiles",
        json={
            "speaker_id": "spk_bio_01",
            "display_name": "Biomarker Test Speaker",
            "speech_group": "dysarthric",
            "consent_grant_id": grant["grant_id"],
            "pause_tolerance_ms": 1100,
        },
    ).json()

    bio_with_checkin = client.post(
        "/api/v1/care/analyze-wav",
        json={"use_sample": True, "profile_id": profile["profile_id"]},
    )
    assert bio_with_checkin.status_code == 200
    checked_body = bio_with_checkin.json()
    assert checked_body["checkin"] is not None
    assert checked_body["checkin"]["profile_id"] == profile["profile_id"]
    assert checked_body["checkin"]["recording_quality_ok"] is True
    assert "checkin_id" in checked_body["checkin"]


def test_websocket_streaming_pcm_transcribe_burst(client: TestClient) -> None:
    import io
    import wave

    sess_resp = client.post(
        "/api/v1/sessions",
        json={
            "product_id": "duplex",
            "architecture_mode": "hybrid-audio-adapter",
            "codec_hz": 12.5,
            "endpointing_mode": "semantic",
            "entity_lock": True,
        },
    )
    assert sess_resp.status_code == 200
    session_id = sess_resp.json()["session_id"]

    # Extract raw 16-bit mono PCM frames from a real speech_cadence WAV sample
    wav_bytes = generate_sample_wav(kind="speech_cadence", duration_s=1.0, sample_rate=16000)
    with wave.open(io.BytesIO(wav_bytes), "rb") as wf:
        raw_pcm = wf.readframes(wf.getnframes())

    frame_bytes = 640  # 20 ms at 16 kHz, 16-bit mono
    hint = "Authorize Amoxicillin 250mg prescription RX-712 for Dr. Maya Chen."

    with client.websocket_connect(f"/ws/v1/audio/{session_id}") as ws:
        for offset in range(0, len(raw_pcm), frame_bytes):
            chunk = raw_pcm[offset : offset + frame_bytes]
            ws.send_bytes(chunk)
            frame_ack = ws.receive_json()
            assert frame_ack["type"] == "turn_state"
            assert "frame_dbfs" in frame_ack

        ws.send_json({"type": "transcribe_burst", "reference_hint": hint})
        result = ws.receive_json()

        assert result["type"] == "transcription_result"
        assert result["session_id"] == session_id
        assert result["buffered_bytes"] == len(raw_pcm)
        assert result["engine"] in ("deterministic_zero_gpu_cadence", "faster_whisper_tiny_int8")
        assert result["duration_s"] == pytest.approx(1.0, abs=0.05)
        assert result["voiced_segments"] >= 2
        assert result["transcript"] == hint
        spans = {e["span"] for e in result["critical_entities"]}
        assert "250mg" in spans
        assert "RX-712" in spans
        assert all(e["verified"] is True for e in result["critical_entities"])

        # Buffer should have been cleared after transcribe_burst
        ws.send_json({"type": "transcribe_burst", "reference_hint": None})
        empty_result = ws.receive_json()
        assert empty_result["type"] == "transcription_result"
        assert empty_result["buffered_bytes"] == 0
        assert empty_result["duration_s"] == 0.0

        ws.send_json({"type": "end_session"})
        ended = ws.receive_json()
        assert ended["type"] == "session_ended"

