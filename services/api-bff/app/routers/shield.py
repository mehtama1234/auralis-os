"""Product 05: Auralis Shield (Consent Ledger, Codec-Shift Verification, Telephony Degradation & 8-Gate Evals)."""

from __future__ import annotations

import base64
from typing import Any

from auralis_schemas import (
    ConsentGrantCreate,
    ConsentGrantRecord,
    EvalReport,
    ShieldVerifyRequest,
    ShieldVerifyResponse,
)
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ..container import ServiceContainer, get_container
from ..engines.real_audio import SampleKind, degrade_wav_telephony, generate_sample_wav
from ..observability import decode_wav_b64_bounded

router = APIRouter(tags=["shield"])


class DegradeWavRequest(BaseModel):
    wav_b64: str | None = None
    use_sample: bool = False
    sample_kind: SampleKind = "speech_cadence"


@router.post("/api/v1/shield/consent", response_model=ConsentGrantRecord)
def create_consent(
    req: ConsentGrantCreate,
    container: ServiceContainer = Depends(get_container),
) -> ConsentGrantRecord:
    return container.shield.create_consent(req)


@router.get("/api/v1/shield/consent", response_model=list[ConsentGrantRecord])
def list_consents(
    container: ServiceContainer = Depends(get_container),
) -> list[ConsentGrantRecord]:
    return [ConsentGrantRecord(**r) for r in container.store.list_consents()]


@router.post(
    "/api/v1/shield/consent/{grant_id}/revoke", response_model=ConsentGrantRecord
)
def revoke_consent(
    grant_id: str,
    container: ServiceContainer = Depends(get_container),
) -> ConsentGrantRecord:
    updated = container.shield.revoke_consent(grant_id)
    if not updated:
        raise HTTPException(status_code=404, detail="Consent grant not found")
    return updated


@router.post("/api/v1/shield/verify", response_model=ShieldVerifyResponse)
def verify_audio(
    req: ShieldVerifyRequest,
    container: ServiceContainer = Depends(get_container),
) -> ShieldVerifyResponse:
    return container.shield.verify_audio(req)


@router.post("/api/v1/shield/degrade-wav")
def shield_degrade_wav(
    req: DegradeWavRequest,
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
        result = degrade_wav_telephony(wav_bytes)
    except Exception as exc:
        raise HTTPException(
            status_code=400, detail=f"Failed to process WAV: {exc}"
        ) from exc
    result["original_wav_b64"] = base64.b64encode(wav_bytes).decode("ascii")
    return result


@router.post("/api/v1/evals/run", response_model=EvalReport)
def run_evals(
    container: ServiceContainer = Depends(get_container),
) -> EvalReport:
    return container.shield.run_eval_gates()


@router.get("/api/v1/evals/latest", response_model=EvalReport)
def latest_evals(
    container: ServiceContainer = Depends(get_container),
) -> EvalReport:
    return container.shield.get_latest_eval()
