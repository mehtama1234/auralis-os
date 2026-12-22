"""Product 02: Auralis Hear (Sample Audio, Spatial & Acoustic DSP, Adversarial Stress)."""

from __future__ import annotations

import base64
from typing import Any, Literal

from auralis_schemas import AcousticMetrics, AcousticProcessRequest
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import BaseModel, Field

from ..container import ServiceContainer, get_container
from ..engines.real_audio import (
    SampleKind,
    generate_sample_wav,
    process_wav_dsp,
    stress_wav_adversarial,
)
from ..observability import decode_wav_b64_bounded

router = APIRouter(tags=["hear"])


class ProcessWavRequest(BaseModel):
    wav_b64: str | None = None
    use_sample: bool = False
    sample_kind: SampleKind = "dual_tone_noisy"
    window_ms: Literal[10, 25, 64] = 25
    gate_strength: float = Field(default=0.8, ge=0.0, le=1.0)


class StressWavRequest(BaseModel):
    wav_b64: str | None = None
    use_sample: bool = True
    sample_kind: SampleKind = "speech_cadence"
    reverb_rt60_s: float = Field(default=0.6, ge=0.0, le=2.0)
    packet_loss_pct: float = Field(default=10.0, ge=0.0, le=50.0)
    noise_snr_db: float = Field(default=3.0, ge=-10.0, le=30.0)
    phone_codec: bool = False


@router.get("/api/v1/audio/sample-wav")
def audio_sample_wav(
    kind: SampleKind = Query(default="dual_tone_noisy"),
    duration_s: float = Query(default=1.5, ge=0.2, le=4.0),
) -> Response:
    wav_bytes = generate_sample_wav(kind=kind, duration_s=duration_s, sample_rate=16000)
    return Response(
        content=wav_bytes,
        media_type="audio/wav",
        headers={"Content-Disposition": f'inline; filename="auralis_{kind}.wav"'},
    )


@router.post("/api/v1/hear/process-frame", response_model=AcousticMetrics)
def hear_process_frame(
    req: AcousticProcessRequest,
    container: ServiceContainer = Depends(get_container),
) -> AcousticMetrics:
    return container.dsp.process(req)


@router.post("/api/v1/hear/process-wav")
def hear_process_wav(
    req: ProcessWavRequest,
    container: ServiceContainer = Depends(get_container),
) -> dict[str, Any]:
    if req.use_sample or not req.wav_b64:
        wav_bytes = generate_sample_wav(
            kind=req.sample_kind, duration_s=1.5, sample_rate=16000
        )
    else:
        wav_bytes = decode_wav_b64_bounded(
            req.wav_b64, container.settings.max_wav_bytes
        )
    try:
        result = process_wav_dsp(
            wav_bytes=wav_bytes,
            window_ms=req.window_ms,
            gate_strength=req.gate_strength,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=400, detail=f"Failed to process WAV: {exc}"
        ) from exc
    result["original_wav_b64"] = base64.b64encode(wav_bytes).decode("ascii")
    return result


@router.post("/api/v1/hear/stress-wav")
def hear_stress_wav(
    req: StressWavRequest,
    container: ServiceContainer = Depends(get_container),
) -> dict[str, Any]:
    if req.use_sample or not req.wav_b64:
        wav_bytes = generate_sample_wav(
            kind=req.sample_kind, duration_s=1.5, sample_rate=16000
        )
    else:
        wav_bytes = decode_wav_b64_bounded(
            req.wav_b64, container.settings.max_wav_bytes
        )
    try:
        return stress_wav_adversarial(
            wav_bytes=wav_bytes,
            reverb_rt60_s=req.reverb_rt60_s,
            packet_loss_pct=req.packet_loss_pct,
            noise_snr_db=req.noise_snr_db,
            phone_codec=req.phone_codec,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=400, detail=f"Failed to stress WAV: {exc}"
        ) from exc
