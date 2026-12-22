"""Unit & integration tests for Real PCM/WAV DSP Engine and Live-Model Provider Adapter."""

from __future__ import annotations

import base64
import io
import math
import struct
import sys
import wave
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

SERVICE_ROOT = Path(__file__).resolve().parents[1]
if str(SERVICE_ROOT) not in sys.path:
    sys.path.insert(0, str(SERVICE_ROOT))

from app.engines.provider_adapter import (  # noqa: E402
    DeterministicZeroGpuAdapter,
    LiveProviderAdapter,
    resolve_provider_status,
)
from app.engines.real_audio import (  # noqa: E402
    analyze_pcm_frame,
    degrade_wav_telephony,
    generate_sample_wav,
    process_wav_dsp,
)
from app.main import create_app  # noqa: E402


@pytest.fixture()
def client(tmp_path: Path) -> TestClient:
    app = create_app(db_path=tmp_path / "test_real_audio.db")
    return TestClient(app)


def test_generate_sample_wav_formats() -> None:
    for kind in ("dual_tone_noisy", "speech_cadence"):
        wav_bytes = generate_sample_wav(kind=kind, duration_s=1.0, sample_rate=16000)
        assert wav_bytes[:4] == b"RIFF"
        with wave.open(io.BytesIO(wav_bytes), "rb") as wf:
            assert wf.getnchannels() == 1
            assert wf.getsampwidth() == 2
            assert wf.getframerate() == 16000
            assert wf.getnframes() == 16000


def test_process_wav_dsp_real_stft_and_gating() -> None:
    wav_bytes = generate_sample_wav(kind="dual_tone_noisy", duration_s=1.0, sample_rate=16000)

    res_25 = process_wav_dsp(wav_bytes, window_ms=25, gate_strength=0.85)
    assert len(res_25["spectrum_before"]) == 32
    assert len(res_25["spectrum_after"]) == 32
    assert res_25["estimated_snr_gain_db"] > 0.5
    assert res_25["input_rms_db"] > -40.0
    assert res_25["output_rms_db"] > -45.0
    assert len(res_25["resolved_peaks"]) >= 2

    # Decoded processed WAV is a valid 16-bit mono WAV
    processed_bytes = base64.b64decode(res_25["processed_wav_b64"])
    assert processed_bytes[:4] == b"RIFF"
    with wave.open(io.BytesIO(processed_bytes), "rb") as wf:
        assert wf.getframerate() == 16000
        assert wf.getnframes() > 0

    # 10 ms window has coarser Rayleigh resolution (~100 Hz) and merges 440 + 510 Hz
    res_10 = process_wav_dsp(wav_bytes, window_ms=10, gate_strength=0.85)
    assert res_10["resolves_close_tones"] is False


def test_degrade_wav_telephony_8khz_mulaw() -> None:
    wav_bytes = generate_sample_wav(kind="speech_cadence", duration_s=1.0, sample_rate=16000)
    res = degrade_wav_telephony(wav_bytes)
    assert res["original_sr"] == 16000
    assert res["codec_sr"] == 8000
    assert res["companding"] == "g711_mu_law_8bit"
    assert isinstance(res["signal_distortion_db"], float)
    assert res["signal_distortion_db"] < 45.0

    degraded_bytes = base64.b64decode(res["degraded_wav_b64"])
    assert degraded_bytes[:4] == b"RIFF"
    with wave.open(io.BytesIO(degraded_bytes), "rb") as wf:
        assert wf.getframerate() == 16000
        assert wf.getnframes() == 16000


def test_analyze_pcm_frame_silence_vs_voiced() -> None:
    silent = b"\x00\x00" * 320
    s_metrics = analyze_pcm_frame(silent, sample_rate=16000)
    assert s_metrics["sample_count"] == 320
    assert s_metrics["duration_ms"] == 20.0
    assert s_metrics["dbfs"] <= -90.0
    assert s_metrics["is_speech"] is False

    voiced_ints = [int(round(0.45 * 32767 * math.sin(2.0 * math.pi * 300.0 * i / 16000.0))) for i in range(320)]
    voiced_bytes = struct.pack("<320h", *voiced_ints)
    v_metrics = analyze_pcm_frame(voiced_bytes, sample_rate=16000)
    assert v_metrics["dbfs"] > -20.0
    assert v_metrics["is_speech"] is True
    assert v_metrics["zero_crossing_rate"] > 0.01


def test_provider_adapter_default_and_safe_fallback() -> None:
    default_status = resolve_provider_status(env={})
    assert default_status["active_mode"] == "deterministic_zero_gpu"
    assert default_status["fallback_active"] is False
    assert default_status["live_model_ready"] is False
    assert len(default_status["adapters"]) == 2

    # Requesting live_model without credentials must fall back safely, never crash
    fallback_status = resolve_provider_status(env={"AURALIS_MODE": "live_model"})
    assert fallback_status["active_mode"] == "deterministic_zero_gpu"
    assert fallback_status["fallback_active"] is True
    assert fallback_status["fallback_reason"] is not None

    # Configured live_model adapter reports ready
    live_status = resolve_provider_status(
        env={
            "AURALIS_MODE": "live_model",
            "AURALIS_LIVE_PROVIDER": "openai_realtime",
            "AURALIS_LIVE_API_KEY": "sk-test-placeholder",
        }
    )
    assert live_status["active_mode"] == "live_model"
    assert live_status["live_model_ready"] is True
    assert live_status["fallback_active"] is False
    assert DeterministicZeroGpuAdapter().configured is True
    assert LiveProviderAdapter(env={}).configured is False


def test_real_audio_and_provider_api_endpoints(client: TestClient) -> None:
    # 1. GET /api/v1/platform/providers
    prov = client.get("/api/v1/platform/providers")
    assert prov.status_code == 200
    prov_body = prov.json()
    assert prov_body["active_mode"] == "deterministic_zero_gpu"
    assert len(prov_body["adapters"]) == 2

    # 2. GET /api/v1/audio/sample-wav
    wav_res = client.get("/api/v1/audio/sample-wav?kind=dual_tone_noisy")
    assert wav_res.status_code == 200
    assert wav_res.headers["content-type"] == "audio/wav"
    assert wav_res.content[:4] == b"RIFF"

    # 3. POST /api/v1/hear/process-wav (both use_sample and explicit wav_b64)
    dsp_sample = client.post(
        "/api/v1/hear/process-wav",
        json={"use_sample": True, "sample_kind": "dual_tone_noisy", "window_ms": 25, "gate_strength": 0.8},
    )
    assert dsp_sample.status_code == 200
    dsp_body = dsp_sample.json()
    assert len(dsp_body["spectrum_before"]) == 32
    assert len(dsp_body["spectrum_after"]) == 32
    assert dsp_body["estimated_snr_gain_db"] > 0.0
    assert "processed_wav_b64" in dsp_body

    b64_wav = base64.b64encode(wav_res.content).decode("ascii")
    dsp_custom = client.post(
        "/api/v1/hear/process-wav",
        json={"wav_b64": b64_wav, "window_ms": 64, "gate_strength": 0.9},
    )
    assert dsp_custom.status_code == 200
    assert len(dsp_custom.json()["resolved_peaks"]) >= 2

    # 4. POST /api/v1/shield/degrade-wav
    deg_res = client.post(
        "/api/v1/shield/degrade-wav",
        json={"use_sample": True, "sample_kind": "speech_cadence"},
    )
    assert deg_res.status_code == 200
    deg_body = deg_res.json()
    assert deg_body["codec_sr"] == 8000
    assert deg_body["original_sr"] == 16000
    assert "degraded_wav_b64" in deg_body

    # 5. WebSocket binary frame returns real frame_dbfs and voice_detected
    sess = client.post("/api/v1/sessions", json={"product_id": "duplex"}).json()
    with client.websocket_connect(f"/ws/v1/audio/{sess['session_id']}") as ws:
        voiced = struct.pack(
            "<320h",
            *[int(round(0.4 * 32767 * math.sin(2.0 * math.pi * 320.0 * i / 16000.0))) for i in range(320)],
        )
        ws.send_bytes(voiced)
        evt = ws.receive_json()
        assert evt["state"] == "user_speaking"
        assert evt["frame_dbfs"] > -20.0
        assert evt["voice_detected"] is True

    # 6. POST /api/v1/hear/stress-wav
    stress_res = client.post(
        "/api/v1/hear/stress-wav",
        json={
            "use_sample": True,
            "reverb_rt60_s": 0.8,
            "packet_loss_pct": 12.0,
            "noise_snr_db": 2.0,
            "phone_codec": True,
        },
    )
    assert stress_res.status_code == 200
    stress_body = stress_res.json()
    assert stress_body["reverb_rt60_s"] == 0.8
    assert stress_body["packet_loss_pct"] == 12.0
    assert stress_body["noise_snr_db"] == 2.0
    assert stress_body["phone_codec"] is True
    assert stress_body["total_frames"] == 75
    assert stress_body["dropped_frames"] > 0
    assert stress_body["estimated_snr_drop_db"] > 0.0
    assert base64.b64decode(stress_body["stressed_wav_b64"])[:4] == b"RIFF"
    assert base64.b64decode(stress_body["original_wav_b64"])[:4] == b"RIFF"


def test_stress_wav_adversarial_engine() -> None:
    from app.engines.real_audio import stress_wav_adversarial

    wav_bytes = generate_sample_wav(kind="speech_cadence", duration_s=1.0, sample_rate=16000)
    mild = stress_wav_adversarial(
        wav_bytes,
        reverb_rt60_s=0.1,
        packet_loss_pct=0.0,
        noise_snr_db=15.0,
        phone_codec=False,
    )
    harsh = stress_wav_adversarial(
        wav_bytes,
        reverb_rt60_s=1.2,
        packet_loss_pct=18.0,
        noise_snr_db=-3.0,
        phone_codec=True,
    )
    assert mild["total_frames"] == 50
    assert mild["dropped_frames"] == 0
    assert harsh["dropped_frames"] > 0
    assert harsh["estimated_snr_drop_db"] > mild["estimated_snr_drop_db"]

    stressed_bytes = base64.b64decode(harsh["stressed_wav_b64"])
    assert stressed_bytes[:4] == b"RIFF"
    with wave.open(io.BytesIO(stressed_bytes), "rb") as wf:
        assert wf.getframerate() == 16000
        assert wf.getnframes() == 16000
