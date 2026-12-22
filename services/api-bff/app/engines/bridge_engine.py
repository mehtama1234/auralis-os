"""Layers B/C — Auralis Bridge Engine: Accent-Fairness Curation Audit & Code-Switch Tagging."""

from __future__ import annotations

from auralis_schemas import BridgeCurationRequest, BridgeCurationResponse


class BridgeEngine:
    @staticmethod
    def curation_audit(req: BridgeCurationRequest) -> BridgeCurationResponse:
        """Grounded directly in Lab 07 (0.50->0.90 filter lifts accuracy to 98.7% but drops regional accent 28.7% -> 2.6%)."""
        t = req.confidence_threshold
        # Linear interpolation across verified Lab 07 anchor points [0.50, 0.90]
        frac = max(0.0, min(1.0, (t - 0.50) / 0.40))
        label_acc = round(90.5 + frac * (98.7 - 90.5), 1)
        if req.stratified_quota_enabled:
            regional_share = round(max(26.5, 28.7 - frac * 2.2), 1)
        else:
            regional_share = round(28.7 - frac * (28.7 - 2.6), 1)

        passes_floor = regional_share >= 25.0
        return BridgeCurationResponse(
            mode="deterministic_zero_gpu",
            confidence_threshold=t,
            stratified_quota_enabled=req.stratified_quota_enabled,
            label_accuracy_pct=label_acc,
            regional_accent_share_pct=regional_share,
            passes_accent_floor_25pct=passes_floor,
            takeaway=(
                f"Threshold {t:.2f} ({'stratified' if req.stratified_quota_enabled else 'global'}): "
                f"label accuracy={label_acc}%, regional-accent share={regional_share}% "
                f"({'PASS >= 25% floor' if passes_floor else 'FAIL: accent erasure risk, Lab 07'})."
            ),
        )
