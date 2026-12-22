"""Layer D — Auralis Shield Engine: Consent Ledger, Codec-Shift Verification, 8-Gate Eval."""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime, timedelta, timezone

from auralis_eval import run_all_gates
from auralis_schemas import (
    ConsentGrantCreate,
    ConsentGrantRecord,
    EvalReport,
    ShieldVerifyRequest,
    ShieldVerifyResponse,
)

from ..db import AuralisStore


class ShieldEngine:
    def __init__(self, store: AuralisStore) -> None:
        self.store = store

    def create_consent(self, req: ConsentGrantCreate) -> ConsentGrantRecord:
        now = datetime.now(timezone.utc)
        expires = now + timedelta(days=req.expires_days)
        grant_id = f"grant_{uuid.uuid4().hex[:12]}"
        sig_payload = f"{grant_id}:{req.speaker_id}:{req.scope}:{now.isoformat()}".encode("utf-8")
        rec = ConsentGrantRecord(
            grant_id=grant_id,
            speaker_id=req.speaker_id,
            speaker_label=req.speaker_label,
            allowed_products=list(req.allowed_products),
            scope=req.scope,
            status="active",
            created_at=now.isoformat(),
            expires_at=expires.isoformat(),
            revoked_at=None,
            sha256_signature=hashlib.sha256(sig_payload).hexdigest(),
        )
        self.store.insert_consent(rec.model_dump())
        return rec

    def revoke_consent(self, grant_id: str) -> ConsentGrantRecord | None:
        now = datetime.now(timezone.utc).isoformat()
        updated = self.store.revoke_consent(grant_id, now)
        return ConsentGrantRecord(**updated) if updated else None

    def is_consent_active(self, grant_id: str | None, product_id: str | None = None) -> bool:
        if not grant_id:
            return False
        rec = self.store.get_consent(grant_id)
        if not rec or rec["status"] != "active":
            return False
        if product_id and product_id not in rec["allowed_products"]:
            return False
        return True

    def verify_audio(self, req: ShieldVerifyRequest) -> ShieldVerifyResponse:
        """Grounded directly in Lab 08 (clean EER 1.15%, phone-codec uncalibrated 4.6% FAR / 8.3% FRR)."""
        consent_ok = (
            self.is_consent_active(req.consent_grant_id)
            if req.consent_grant_id
            else True
        )
        clean_eer = 1.15
        if req.channel_profile == "clean_pcm":
            far, frr = 1.15, 1.15
        elif req.channel_profile == "telephony_g711_8k":
            if req.calibration_mode == "uncalibrated_clean_threshold":
                far, frr = 4.6, 8.3
            else:
                far, frr = 2.1, 2.4
        elif req.channel_profile == "voip_opus_16k":
            if req.calibration_mode == "uncalibrated_clean_threshold":
                far, frr = 3.2, 5.1
            else:
                far, frr = 1.6, 1.9
        else:  # room_reverb
            if req.calibration_mode == "uncalibrated_clean_threshold":
                far, frr = 3.8, 6.4
            else:
                far, frr = 1.9, 2.2

        watermark_detected = req.watermark_expected and (
            req.channel_profile != "telephony_g711_8k"
            or req.calibration_mode == "channel_calibrated"
        )
        if not consent_ok:
            decision = "block"
        elif far > 3.5 or not watermark_detected:
            decision = "challenge"
        else:
            decision = "allow"

        return ShieldVerifyResponse(
            mode="deterministic_zero_gpu",
            channel_profile=req.channel_profile,
            calibration_mode=req.calibration_mode,
            watermark_detected=watermark_detected,
            consent_verified=consent_ok,
            clean_eer_pct=clean_eer,
            effective_far_pct=far,
            effective_frr_pct=frr,
            decision=decision,
            takeaway=(
                f"Channel={req.channel_profile} ({req.calibration_mode}): "
                f"FAR={far}%, FRR={frr}% vs Clean EER={clean_eer}% (Lab 08 benchmark)."
            ),
        )

    def run_eval_gates(self) -> EvalReport:
        report = run_all_gates()
        self.store.save_eval_report(report.model_dump())
        return report

    def get_latest_eval(self) -> EvalReport:
        latest = self.store.get_latest_eval_report()
        if latest:
            return EvalReport(**latest)
        return self.run_eval_gates()
