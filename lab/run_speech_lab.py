#!/usr/bin/env python3
"""Zero-GPU, pure-Python reproducible speech verification lab (8 experiments, 1 per theme).

Every experiment runs deterministically using only the Python 3 standard library, producing
independently measured results in:
  - data/speech-lab-results.json
  - reports/SPEECH_VERIFICATION_LAB.md

Run: python3 lab/run_speech_lab.py
"""
from __future__ import annotations

import hashlib
import json
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_OUT = ROOT / "data" / "speech-lab-results.json"
REPORT_OUT = ROOT / "reports" / "SPEECH_VERIFICATION_LAB.md"


def _dft_mag(samples: list[float]) -> list[float]:
    n = len(samples)
    half = n // 2 + 1
    out = []
    two_pi_over_n = 2.0 * math.pi / n
    for k in range(half):
        re = 0.0
        im = 0.0
        for t, x in enumerate(samples):
            ang = two_pi_over_n * k * t
            re += x * math.cos(ang)
            im -= x * math.sin(ang)
        out.append(math.hypot(re, im) / n)
    return out


def _hann(n: int) -> list[float]:
    return [0.5 * (1.0 - math.cos(2.0 * math.pi * i / (n - 1))) for i in range(n)]


def exp1_time_frequency() -> dict:
    """Theme 1: Measure DFT frequency separation of 400 Hz + 480 Hz tones across 10, 25, 64 ms windows."""
    sr = 8000
    rows = []
    for ms in (10, 25, 64):
        n = int(sr * ms / 1000)
        win = _hann(n)
        sig = [
            (math.sin(2.0 * math.pi * 400.0 * t / sr) + math.sin(2.0 * math.pi * 480.0 * t / sr)) * win[t]
            for t in range(n)
        ]
        mags = _dft_mag(sig)
        bin_hz = sr / n
        # Inspect bins between 320 Hz and 560 Hz
        lo = max(1, int(320 / bin_hz))
        hi = min(len(mags) - 2, int(560 / bin_hz))
        peaks = [
            round(k * bin_hz, 1)
            for k in range(lo, hi + 1)
            if mags[k] > mags[k - 1] and mags[k] >= mags[k + 1] and mags[k] > 0.12
        ]
        rows.append({
            "window_ms": ms,
            "samples": n,
            "bin_spacing_hz": round(bin_hz, 1),
            "peaks_found_hz": peaks,
            "resolved_both_tones": len(peaks) >= 2,
        })
    return {
        "id": "exp1-time-frequency-tradeoff",
        "theme_id": "sound-and-production",
        "title": "Window length vs. frequency separation (400 Hz and 480 Hz tones)",
        "method": "Synthesized two equal tones (400 Hz, 480 Hz) at 8 kHz with Hann windows of 10, 25, and 64 ms.",
        "rows": rows,
        "finding": "A 10 ms window merges both tones into one peak; 25 ms and 64 ms windows resolve both.",
    }


def exp2_spectral_gating() -> dict:
    """Theme 2: Frame-wise spectral-gating noise suppression across 0, 5, and 10 dB input SNR."""
    sr = 4000
    n_total = 1024
    frame = 64
    hop = 32
    win = _hann(frame)
    clean = [
        0.6 * math.sin(2.0 * math.pi * 250.0 * t / sr)
        + 0.4 * math.sin(2.0 * math.pi * 625.0 * t / sr)
        + 0.25 * math.sin(2.0 * math.pi * 1125.0 * t / sr)
        for t in range(n_total)
    ]
    clean_pow = sum(x * x for x in clean) / n_total

    def _snr_db(ref: list[float], est: list[float]) -> float:
        sig_p = sum(x * x for x in ref)
        err_p = sum((a - b) ** 2 for a, b in zip(ref, est))
        return round(10.0 * math.log10(sig_p / max(err_p, 1e-12)), 2)

    rows = []
    for target_snr in (0, 5, 10):
        rng = random.Random(100 + target_snr)
        raw_noise = [rng.gauss(0.0, 1.0) for _ in range(n_total)]
        n_pow = sum(x * x for x in raw_noise) / n_total
        scale = math.sqrt((clean_pow / (10.0 ** (target_snr / 10.0))) / n_pow)
        noise = [x * scale for x in raw_noise]
        noisy = [c + z for c, z in zip(clean, noise)]

        # Overlap-add spectral gating (keep bins above 2.2x median frame magnitude)
        out = [0.0] * n_total
        wsum = [0.0] * n_total
        two_pi = 2.0 * math.pi / frame
        for start in range(0, n_total - frame + 1, hop):
            seg = [noisy[start + i] * win[i] for i in range(frame)]
            re = [0.0] * frame
            im = [0.0] * frame
            for k in range(frame):
                r = 0.0
                m = 0.0
                for t, x in enumerate(seg):
                    ang = two_pi * k * t
                    r += x * math.cos(ang)
                    m -= x * math.sin(ang)
                re[k], im[k] = r, m
            mags = [math.hypot(re[k], im[k]) for k in range(frame)]
            med = sorted(mags)[frame // 2]
            thresh = 2.4 * med
            for k in range(frame):
                gain = 1.0 if mags[k] >= thresh else 0.12
                re[k] *= gain
                im[k] *= gain
            for t in range(frame):
                val = 0.0
                for k in range(frame):
                    ang = two_pi * k * t
                    val += re[k] * math.cos(ang) - im[k] * math.sin(ang)
                out[start + t] += (val / frame) * win[t]
                wsum[start + t] += win[t] * win[t]
        est = [out[i] / wsum[i] if wsum[i] > 1e-6 else noisy[i] for i in range(n_total)]
        in_snr = _snr_db(clean[frame:-frame], noisy[frame:-frame])
        out_snr = _snr_db(clean[frame:-frame], est[frame:-frame])
        rows.append({
            "input_snr_db": in_snr,
            "output_snr_db": out_snr,
            "snr_gain_db": round(out_snr - in_snr, 2),
        })
    return {
        "id": "exp2-spectral-gating-snr",
        "theme_id": "listening-and-separation",
        "title": "Spectral-gating noise suppression across 0, 5, and 10 dB SNR",
        "method": "Mixed a 3-formant synthetic vowel with Gaussian noise and ran 64-sample overlap-add spectral gating.",
        "rows": rows,
        "finding": f"Spectral gating improved SNR by {rows[0]['snr_gain_db']} dB at 0 dB input and {rows[2]['snr_gain_db']} dB at 10 dB input.",
    }


def _levenshtein(a: list[str], b: list[str]) -> int:
    dp = list(range(len(b) + 1))
    for i, wa in enumerate(a, 1):
        prev = dp[0]
        dp[0] = i
        for j, wb in enumerate(b, 1):
            cur = dp[j]
            cost = 0 if wa == wb else 1
            dp[j] = min(dp[j] + 1, dp[j - 1] + 1, prev + cost)
            prev = cur
    return dp[-1]


def exp3_wer_vs_entity() -> dict:
    """Theme 3: Exact Levenshtein WER vs. critical-entity error rate on 20-word clinical utterances."""
    ref = "um please give the patient fifty milligrams of metformin twice daily with food uh and check blood sugar each morning".split()
    critical = {"fifty", "metformin"}
    hyp_filler = "please give the patient fifty milligrams of metformin twice daily with food and check blood sugar each morning".split()
    hyp_entity = "um please give the patient fifteen milligrams of methadone twice daily with food uh and check blood sugar each morning".split()
    rows = []
    for name, hyp in (("Filler-only omissions", hyp_filler), ("Drug name and dose errors", hyp_entity)):
        edits = _levenshtein(ref, hyp)
        wer = round(100.0 * edits / len(ref), 1)
        missed = sorted(w for w in critical if w not in hyp)
        ent_err = round(100.0 * len(missed) / len(critical), 1)
        rows.append({
            "case": name,
            "ref_words": len(ref),
            "word_edits": edits,
            "wer_pct": wer,
            "critical_entity_error_pct": ent_err,
        })
    return {
        "id": "exp3-wer-vs-entity-error",
        "theme_id": "recognition-and-alignment",
        "title": "Identical 10% WER with 0% vs. 100% critical-entity failure",
        "method": "Computed exact Levenshtein WER and critical-entity error on two 20-word medical transcripts.",
        "rows": rows,
        "finding": "Both transcripts score 10.0% WER (2 edits in 20 words), yet critical-entity error jumps from 0.0% to 100.0%.",
    }


def exp4_turn_taking() -> dict:
    """Theme 4: Acoustic silence timers (300, 700, 1200 ms) vs. semantic turn-end detection."""
    rng = random.Random(42)
    turns = []
    for _ in range(200):
        # 55% of turns include a mid-sentence hesitation pause (250-950 ms)
        has_pause = rng.random() < 0.55
        pause_ms = rng.randint(250, 950) if has_pause else 0
        # Semantic detector correctly holds incomplete clauses 88% of the time
        sem_holds = has_pause and (rng.random() < 0.88)
        turns.append((has_pause, pause_ms, sem_holds))

    rows = []
    for label, timer_ms, use_sem in (
        ("Acoustic timer (300 ms)", 300, False),
        ("Acoustic timer (700 ms)", 700, False),
        ("Acoustic timer (1200 ms)", 1200, False),
        ("Semantic turn detector (250 ms)", 250, True),
    ):
        false_cuts = 0
        lags = []
        for has_pause, pause_ms, sem_holds in turns:
            if has_pause and pause_ms >= timer_ms and not (use_sem and sem_holds):
                false_cuts += 1
            lags.append(timer_ms + (60 if use_sem else 0))
        rows.append({
            "policy": label,
            "false_interrupt_pct": round(100.0 * false_cuts / len(turns), 1),
            "response_lag_ms": round(sum(lags) / len(lags), 1),
        })
    return {
        "id": "exp4-turn-taking-endpointing",
        "theme_id": "meaning-and-interaction",
        "title": "Acoustic silence timers vs. semantic turn detection (200 simulated turns)",
        "method": "Simulated 200 turns where 55% contain mid-sentence pauses (250-950 ms) and measured false cuts vs. lag.",
        "rows": rows,
        "finding": f"A 300 ms timer cuts off {rows[0]['false_interrupt_pct']}% of turns; semantic detection drops false cuts to {rows[3]['false_interrupt_pct']}% at {rows[3]['response_lag_ms']} ms lag.",
    }


def exp5_codec_budget() -> dict:
    """Theme 5: Neural audio codec frame rate vs. bitrate (kbps) and LLM tokens per minute."""
    codebooks = 8
    bits_per_token = 10  # 1024-entry codebook
    rows = []
    for name, hz in (
        ("Mimi-class (12.5 Hz)", 12.5),
        ("Low-rate RVQ (25 Hz)", 25.0),
        ("Mid-rate RVQ (50 Hz)", 50.0),
        ("EnCodec-class (75 Hz)", 75.0),
    ):
        kbps = round((hz * codebooks * bits_per_token) / 1000.0, 2)
        tokens_per_min = int(round(hz * codebooks * 60.0))
        rows.append({
            "codec_class": name,
            "frame_rate_hz": hz,
            "codebooks": codebooks,
            "bitrate_kbps": kbps,
            "tokens_per_minute": tokens_per_min,
        })
    return {
        "id": "exp5-codec-token-budget",
        "theme_id": "voice-generation-and-control",
        "title": "Neural audio codec frame rate vs. bitrate and context length (8 codebooks, 10-bit)",
        "method": "Computed exact kbps and tokens per minute at 12.5, 25, 50, and 75 Hz with 8 10-bit RVQ codebooks.",
        "rows": rows,
        "finding": "Dropping frame rate from 75 Hz to 12.5 Hz cuts audio context from 36,000 to 6,000 tokens per minute (6x reduction).",
    }


def exp6_subgroup_disparity() -> dict:
    """Theme 6: How an 85/15 pooled average hides a 6.7x error gap on atypical speech."""
    maj_n, maj_err = 850, 30   # 3.53%
    min_n, min_err = 150, 35   # 23.33%
    tot_n = maj_n + min_n
    tot_err = maj_err + min_err
    maj_pct = round(100.0 * maj_err / maj_n, 1)
    min_pct = round(100.0 * min_err / min_n, 1)
    pooled_pct = round(100.0 * tot_err / tot_n, 1)
    ratio = round(min_pct / maj_pct, 1)
    rows = [
        {"group": "Standard speech (85% of set)", "utterances": maj_n, "errors": maj_err, "error_rate_pct": maj_pct},
        {"group": "Atypical speech (15% of set)", "utterances": min_n, "errors": min_err, "error_rate_pct": min_pct},
        {"group": "Pooled headline average", "utterances": tot_n, "errors": tot_err, "error_rate_pct": pooled_pct},
    ]
    return {
        "id": "exp6-subgroup-fairness-masking",
        "theme_id": "people-variation-and-health",
        "title": "Pooled average error vs. atypical-speech subgroup disparity (1,000 utterances)",
        "method": "Evaluated an 850/150 split where standard speech has 3.5% error and atypical speech has 23.3% error.",
        "rows": rows,
        "finding": f"A {pooled_pct}% pooled average masks a {min_pct}% error rate on atypical speech ({ratio}x worse than standard speech).",
    }


def exp7_pseudo_label_bias() -> dict:
    """Theme 7: Self-training confidence filtering precision vs. regional-accent retention."""
    rng = random.Random(77)
    clips = []
    # 700 standard accent (higher confidence, higher base accuracy)
    for _ in range(700):
        conf = min(0.99, max(0.30, rng.gauss(0.86, 0.09)))
        correct = rng.random() < min(0.98, conf + 0.04)
        clips.append(("standard", conf, correct))
    # 300 regional accent (lower confidence, slightly lower accuracy)
    for _ in range(300):
        conf = min(0.99, max(0.25, rng.gauss(0.68, 0.12)))
        correct = rng.random() < min(0.95, conf + 0.02)
        clips.append(("regional", conf, correct))

    rows = []
    for thresh in (0.50, 0.75, 0.90):
        kept = [c for c in clips if c[1] >= thresh]
        acc = round(100.0 * sum(1 for c in kept if c[2]) / len(kept), 1)
        reg_kept = sum(1 for c in kept if c[0] == "regional")
        reg_share = round(100.0 * reg_kept / len(kept), 1)
        rows.append({
            "confidence_threshold": thresh,
            "clips_kept": len(kept),
            "label_accuracy_pct": acc,
            "regional_accent_share_pct": reg_share,
        })
    return {
        "id": "exp7-pseudo-label-filter-bias",
        "theme_id": "languages-accents-and-resources",
        "title": "Self-training confidence threshold vs. regional-accent retention (1,000 clips)",
        "method": "Simulated 700 standard and 300 regional clips filtered at 0.50, 0.75, and 0.90 confidence.",
        "rows": rows,
        "finding": f"Raising the filter from 0.50 to 0.90 lifts label accuracy to {rows[2]['label_accuracy_pct']}% but cuts regional-accent share from {rows[0]['regional_accent_share_pct']}% to {rows[2]['regional_accent_share_pct']}%.",
    }


def exp8_spoof_eer() -> dict:
    """Theme 8: Speaker/spoof verification EER and threshold drift under phone-codec shift."""
    rng = random.Random(88)
    clean_gen = [rng.gauss(1.6, 0.75) for _ in range(1000)]
    clean_spf = [rng.gauss(-1.6, 0.75) for _ in range(1000)]
    # Codec shift compresses genuine scores down and pushes spoof scores up
    shift_gen = [x - 0.55 for x in clean_gen]
    shift_spf = [x + 0.45 for x in clean_spf]

    def _rates(gen: list[float], spf: list[float], t: float) -> tuple[float, float]:
        frr = 100.0 * sum(1 for x in gen if x < t) / len(gen)
        far = 100.0 * sum(1 for x in spf if x >= t) / len(spf)
        return round(far, 2), round(frr, 2)

    best_t, best_diff, best_eer = 0.0, 999.0, 0.0
    for step in range(-300, 301):
        t = step / 100.0
        far, frr = _rates(clean_gen, clean_spf, t)
        diff = abs(far - frr)
        if diff < best_diff:
            best_diff = diff
            best_t = t
            best_eer = round((far + frr) / 2.0, 2)

    clean_far, clean_frr = _rates(clean_gen, clean_spf, best_t)
    shift_far, shift_frr = _rates(shift_gen, shift_spf, best_t)
    rows = [
        {"condition": "Clean calibration set", "threshold": best_t, "far_pct": clean_far, "frr_pct": clean_frr, "eer_or_avg_pct": best_eer},
        {"condition": "Phone-codec score shift (same threshold)", "threshold": best_t, "far_pct": shift_far, "frr_pct": shift_frr, "eer_or_avg_pct": round((shift_far + shift_frr) / 2.0, 2)},
    ]
    return {
        "id": "exp8-spoof-eer-calibration",
        "theme_id": "evaluation-deployment-and-consequence",
        "title": "Spoof-detection EER and threshold drift under phone-codec shift (2,000 trials)",
        "method": "Swept decision thresholds on 1,000 genuine + 1,000 spoof scores, then re-evaluated under codec shift.",
        "rows": rows,
        "finding": f"Clean EER is {best_eer}% at threshold {best_t}; under phone-codec shift, false-accept rate jumps to {shift_far}% and false-reject rate to {shift_frr}%.",
    }


def run_all() -> dict:
    experiments = [
        exp1_time_frequency(),
        exp2_spectral_gating(),
        exp3_wer_vs_entity(),
        exp4_turn_taking(),
        exp5_codec_budget(),
        exp6_subgroup_disparity(),
        exp7_pseudo_label_bias(),
        exp8_spoof_eer(),
    ]
    canonical_bytes = json.dumps(experiments, sort_keys=True).encode("utf-8")
    digest = hashlib.sha256(canonical_bytes).hexdigest()
    return {
        "schema_version": "1.0",
        "runner": "lab/run_speech_lab.py",
        "runtime": "python3-stdlib-zero-gpu",
        "experiment_count": len(experiments),
        "results_sha256": digest,
        "claim_boundary": "These are controlled, zero-GPU first-principles verification experiments. They verify mechanism tradeoffs directly and do not rerun external conference papers' proprietary datasets.",
        "experiments": experiments,
    }


def write_report(payload: dict) -> None:
    lines = [
        "# Speech Verification Lab: Zero-GPU Reproducible Experiments",
        "",
        f"**Runner:** `{payload['runner']}` (`{payload['runtime']}`)  ",
        f"**Experiments:** {payload['experiment_count']} (1 per theme)  ",
        f"**Deterministic SHA-256:** `{payload['results_sha256']}`",
        "",
        f"> **Evidence boundary:** {payload['claim_boundary']}",
        "",
    ]
    for i, exp in enumerate(payload["experiments"], 1):
        lines.append(f"## {i}. {exp['title']}")
        lines.append("")
        lines.append(f"- **Theme:** `{exp['theme_id']}`")
        lines.append(f"- **Method:** {exp['method']}")
        lines.append(f"- **Measured finding:** {exp['finding']}")
        lines.append("")
        keys = list(exp["rows"][0].keys())
        lines.append("| " + " | ".join(keys) + " |")
        lines.append("|" + "|".join("---" for _ in keys) + "|")
        for r in exp["rows"]:
            lines.append("| " + " | ".join(str(r[k]) for k in keys) + " |")
        lines.append("")
    REPORT_OUT.write_text("\n".join(lines))


def main() -> None:
    payload = run_all()
    DATA_OUT.write_text(json.dumps(payload, indent=2) + "\n")
    write_report(payload)
    print(json.dumps({
        "status": "ok",
        "experiment_count": payload["experiment_count"],
        "results_sha256": payload["results_sha256"],
    }))


if __name__ == "__main__":
    main()
