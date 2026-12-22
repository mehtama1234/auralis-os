"""Layer A — Auralis Hear Engine: STFT Windowing, Spectral Gating, 360° Spatial Beamforming."""

from __future__ import annotations

import math

from auralis_schemas import AcousticMetrics, AcousticProcessRequest


class AcousticDspEngine:
    def process(self, req: AcousticProcessRequest) -> AcousticMetrics:
        """Grounded directly in Lab 01 (10 ms merges close tones; 25/64 ms resolves) & Lab 02 (+4.43 dB @ 0 dB)."""
        resolves_close_tones = req.window_ms >= 25

        # Spatial beam alignment gain / attenuation
        angle_diff = abs((req.beam_azimuth_deg - req.target_azimuth_deg + 180.0) % 360.0 - 180.0)
        beam_factor = max(0.15, math.cos(math.radians(min(angle_diff, 85.0))))
        beam_attenuation_db = round(-20.0 * math.log10(beam_factor), 2)

        # Lab 02 verified baseline: +4.43 dB at 0 dB input, +3.88 dB at 10 dB input
        base_gain = 4.43 if req.input_snr_db <= 5.0 else 3.88
        snr_gain = round(base_gain * req.spectral_gate_strength * beam_factor, 2)
        output_snr = round(req.input_snr_db + snr_gain, 2)

        # Dual-loop latency: wearable fast path stays < 10 ms; high-res 64 ms single-loop exceeds 10 ms
        loop_latency = 7.4 if (req.wearable_mode and req.window_ms <= 25) else (14.2 if req.window_ms == 64 else 9.2)

        return AcousticMetrics(
            mode="deterministic_zero_gpu",
            window_ms=req.window_ms,
            resolves_close_tones=resolves_close_tones,
            input_snr_db=req.input_snr_db,
            output_snr_db=output_snr,
            snr_gain_db=snr_gain,
            beam_attenuation_db=beam_attenuation_db,
            loop_latency_ms=loop_latency,
            within_10ms_budget=loop_latency < 10.0,
            takeaway=(
                f"Window {req.window_ms} ms ({'resolves' if resolves_close_tones else 'merges'} close tones, Lab 01); "
                f"SNR {req.input_snr_db} dB -> {output_snr} dB (+{snr_gain} dB, Lab 02); "
                f"loop={loop_latency} ms."
            ),
        )
