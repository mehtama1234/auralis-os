"""Product 03: Auralis Care (Inclusive & Clinical Companion)."""

from __future__ import annotations

import base64
from typing import Any

from auralis_schemas import (
    CareCheckinRequest,
    CareCheckinResponse,
    CareProfileCreate,
    CareProfileRecord,
)
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ..container import ServiceContainer, get_container
from ..engines.neural_inference import analyze_wav_biomarkers
from ..engines.real_audio import SampleKind, generate_sample_wav
from ..observability import decode_wav_b64_bounded

router = APIRouter(tags=["care"])


class AnalyzeCareWavRequest(BaseModel):
    wav_b64: str | None = None
    use_sample: bool = False
    sample_kind: SampleKind = "speech_cadence"
    profile_id: str | None = None


@router.post("/api/v1/care/profiles", response_model=CareProfileRecord)
def care_create_profile(
    req: CareProfileCreate,
    container: ServiceContainer = Depends(get_container),
) -> CareProfileRecord:
    try:
        return container.care.create_profile(req)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@router.get("/api/v1/care/profiles", response_model=list[CareProfileRecord])
def care_list_profiles(
    container: ServiceContainer = Depends(get_container),
) -> list[CareProfileRecord]:
    return [CareProfileRecord(**r) for r in container.store.list_care_profiles()]


@router.post(
    "/api/v1/care/profiles/{profile_id}/checkins", response_model=CareCheckinResponse
)
def care_log_checkin(
    profile_id: str,
    req: CareCheckinRequest,
    container: ServiceContainer = Depends(get_container),
) -> CareCheckinResponse:
    try:
        return container.care.log_checkin(profile_id, req)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/api/v1/care/parity-report")
def care_parity_report(
    container: ServiceContainer = Depends(get_container),
) -> dict[str, Any]:
    return container.care.parity_report()


@router.post("/api/v1/care/analyze-wav")
def care_analyze_wav(
    req: AnalyzeCareWavRequest,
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
        result = analyze_wav_biomarkers(wav_bytes)
    except Exception as exc:
        raise HTTPException(
            status_code=400, detail=f"Failed to analyze WAV biomarkers: {exc}"
        ) from exc

    checkin_payload: dict[str, Any] | None = None
    if req.profile_id:
        try:
            checkin_req = CareCheckinRequest(
                speaking_rate_wpm=max(1.0, float(result["speaking_rate_wpm"])),
                pause_ratio=max(0.0, min(1.0, float(result["pause_ratio"]))),
                harmonic_noise_ratio_db=float(result["harmonic_noise_ratio_db"]),
                recording_snr_db=float(result["recording_snr_db"]),
            )
            checkin_resp = container.care.log_checkin(req.profile_id, checkin_req)
            checkin_payload = checkin_resp.model_dump()
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    result["checkin"] = checkin_payload
    result["original_wav_b64"] = base64.b64encode(wav_bytes).decode("ascii")
    return result
