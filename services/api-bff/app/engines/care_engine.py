"""Layer D — Auralis Care Engine: Disaggregated Parity & Longitudinal Biomarker Drift."""

from __future__ import annotations

import statistics
import uuid
from datetime import datetime, timezone
from typing import Any

from auralis_schemas import (
    CareCheckinRequest,
    CareCheckinResponse,
    CareProfileCreate,
    CareProfileRecord,
)

from ..db import AuralisStore
from .shield_engine import ShieldEngine


class CareEngine:
    def __init__(self, store: AuralisStore, shield: ShieldEngine) -> None:
        self.store = store
        self.shield = shield

    def create_profile(self, req: CareProfileCreate) -> CareProfileRecord:
        if not self.shield.is_consent_active(req.consent_grant_id, product_id="care"):
            raise PermissionError("ConsentRevoked: active consent grant required for Auralis Care profile.")

        rec = CareProfileRecord(
            profile_id=f"care_{uuid.uuid4().hex[:12]}",
            speaker_id=req.speaker_id,
            display_name=req.display_name,
            speech_group=req.speech_group,
            consent_grant_id=req.consent_grant_id,
            pause_tolerance_ms=req.pause_tolerance_ms,
            adapter_status="personalized_ready",
            created_at=datetime.now(timezone.utc).isoformat(),
        )
        self.store.save_care_profile(rec.model_dump())
        return rec

    def log_checkin(self, profile_id: str, req: CareCheckinRequest) -> CareCheckinResponse:
        profile = self.store.get_care_profile(profile_id)
        if not profile:
            raise KeyError(f"Profile not found: {profile_id}")

        history = self.store.list_care_checkins(profile_id)
        if len(history) >= 2:
            rates = [h["speaking_rate_wpm"] for h in history]
            mean_r = statistics.mean(rates)
            stdev_r = statistics.stdev(rates) or 5.0
            drift_z = round((req.speaking_rate_wpm - mean_r) / stdev_r, 2)
        else:
            drift_z = 0.0

        quality_ok = req.recording_snr_db >= 12.0
        confound = (
            None
            if quality_ok
            else f"Low recording SNR ({req.recording_snr_db} dB < 12 dB): channel noise may confound biomarker drift."
        )
        checkin_id = f"chk_{uuid.uuid4().hex[:10]}"
        recorded_at = datetime.now(timezone.utc).isoformat()
        self.store.save_care_checkin(
            {
                "checkin_id": checkin_id,
                "profile_id": profile_id,
                "recorded_at": recorded_at,
                "speaking_rate_wpm": req.speaking_rate_wpm,
                "pause_ratio": req.pause_ratio,
                "harmonic_noise_ratio_db": req.harmonic_noise_ratio_db,
                "recording_snr_db": req.recording_snr_db,
                "within_person_drift_z": drift_z,
            }
        )
        return CareCheckinResponse(
            profile_id=profile_id,
            checkin_id=checkin_id,
            recorded_at=recorded_at,
            within_person_drift_z=drift_z,
            recording_quality_ok=quality_ok,
            confound_warning=confound,
            summary=(
                f"Within-person speaking-rate drift z={drift_z} "
                f"({'quality-verified' if quality_ok else 'confound-flagged'})."
            ),
        )

    @staticmethod
    def parity_report() -> dict[str, Any]:
        """Grounded directly in Lab 06 (6.5% pooled hides 23.3% atypical speech — 6.7x worse than 3.5% standard)."""
        return {
            "mode": "deterministic_zero_gpu",
            "baseline_pooled_wer_pct": 6.5,
            "baseline_worst_group_ratio": 6.7,
            "adapted_worst_group_ratio": 1.6,
            "groups": [
                {"group": "standard", "baseline_wer_pct": 3.5, "adapted_wer_pct": 3.4},
                {"group": "elderly", "baseline_wer_pct": 11.2, "adapted_wer_pct": 4.9},
                {"group": "dysarthric", "baseline_wer_pct": 23.3, "adapted_wer_pct": 5.5},
                {"group": "post_stroke", "baseline_wer_pct": 19.8, "adapted_wer_pct": 5.2},
            ],
            "lab_anchor": "lab06_speakers_and_clinical_health",
            "takeaway": "Pooled 6.5% WER masks 23.3% atypical-speech error (6.7x gap); per-speaker adaptation targets <= 1.8x parity.",
        }
