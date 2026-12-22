"""Words and drawings for publish/lab.html (zero-GPU reproducible speech verification lab).

Reads measured outputs directly from data/speech-lab-results.json (produced by lab/run_speech_lab.py).
Prose follows clarity_audit.py rules: plain words, at most 20 words per sentence.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LAB = json.loads((ROOT / "data" / "speech-lab-results.json").read_text())
EXPS = {e["id"]: e for e in LAB["experiments"]}

e2 = EXPS["exp2-spectral-gating-snr"]
e4 = EXPS["exp4-turn-taking-endpointing"]
e5 = EXPS["exp5-codec-token-budget"]
e6 = EXPS["exp6-subgroup-fairness-masking"]
e7 = EXPS["exp7-pseudo-label-filter-bias"]
e8 = EXPS["exp8-spoof-eer-calibration"]

snr_bars = {
    "panel": "Measured SNR gain from spectral gating",
    "chip": "from the data",
    "chart": {
        "type": "bars",
        "title": "Output SNR gain (dB) measured by lab/run_speech_lab.py",
        "unit": " dB",
        "items": [
            {"label": f"Input {r['input_snr_db']} dB", "value": r["snr_gain_db"], "em": i == 0}
            for i, r in enumerate(e2["rows"])
        ],
    },
    "caption": (
        "Measured on a 3-formant synthetic vowel: "
        + "; ".join(f"{r['input_snr_db']} dB in -> {r['output_snr_db']} dB out (+{r['snr_gain_db']} dB)" for r in e2["rows"])
        + "."
    ),
}

turn_bars = {
    "panel": "False interruptions across 200 turns",
    "chip": "from the data",
    "chart": {
        "type": "bars",
        "title": "Share of turns cut off mid-sentence (%)",
        "unit": "%",
        "items": [
            {"label": r["policy"], "value": r["false_interrupt_pct"], "em": "Semantic" in r["policy"]}
            for r in e4["rows"]
        ],
    },
    "caption": (
        "Simulated 200 turns: "
        + "; ".join(f"{r['policy']} {r['false_interrupt_pct']}% cuts ({r['response_lag_ms']} ms lag)" for r in e4["rows"])
        + "."
    ),
}

codec_bars = {
    "panel": "Audio tokens per minute by frame rate",
    "chip": "worked out",
    "chart": {
        "type": "bars",
        "title": "Tokens per minute for 8 RVQ codebooks (10-bit)",
        "unit": " tokens",
        "items": [
            {"label": r["codec_class"], "value": r["tokens_per_minute"], "em": r["frame_rate_hz"] == 12.5}
            for r in e5["rows"]
        ],
    },
    "caption": (
        "Exact math for 8 codebooks: "
        + "; ".join(f"{r['frame_rate_hz']} Hz = {r['tokens_per_minute']:,} tokens/min ({r['bitrate_kbps']} kbps)" for r in e5["rows"])
        + "."
    ),
}

LAB_PAGE = {
    "question": "Can we verify the core speech mechanisms directly, with no GPU?",
    "answer": "Eight pure-Python experiments test every theme from first principles and check bit-for-bit in CI.",
    "lede": (
        "The conference pages report what authors claimed. This lab runs 8 small, deterministic tests "
        "in Python to measure the underlying tradeoffs directly."
    ),
    "cards": [
        {"label": "Experiments", "value": str(LAB["experiment_count"]), "note": "1 per theme across 8 themes"},
        {"label": "Dependencies", "value": "0", "note": "Python 3 standard library only"},
        {"label": "Reproducibility", "value": "100%", "note": "SHA-256 checked in CI"},
        {"label": "Hardware", "value": "CPU", "note": "runs in under 2 seconds"},
    ],
    "context": [
        {"label": "Runner", "value": "python3 lab/run_speech_lab.py"},
        {"label": "Verifier", "value": "python3 scripts/verify_lab.py"},
        {"label": "Output", "value": "data/speech-lab-results.json"},
        {"label": "Scope", "value": "first-principles mechanisms, not external paper reruns"},
    ],
    "sections": [
        {
            "eyebrow": "Themes 1 & 2 · Signal and noise",
            "heading": "Window length trades time against pitch; spectral gating lifts noisy vowels",
            "blocks": [
                {"type": "p", "text": "Experiment 1 tests two close tones, 400 Hz and 480 Hz, across 10, 25, and 64 ms windows."},
                {"type": "p", "text": "A 10 ms window merges both tones into one peak; 25 ms and 64 ms windows separate them."},
                {"type": "p", "text": "Experiment 2 mixes a synthetic vowel with noise and runs frame-wise spectral gating."},
                {"type": "p", "text": f"At {e2['rows'][0]['input_snr_db']} dB input, SNR rises by {e2['rows'][0]['snr_gain_db']} dB. At {e2['rows'][1]['input_snr_db']} dB it gains {e2['rows'][1]['snr_gain_db']} dB, and at {e2['rows'][2]['input_snr_db']} dB it gains {e2['rows'][2]['snr_gain_db']} dB."},
            ],
            "drawing": [snr_bars],
        },
        {
            "eyebrow": "Themes 3 & 4 · Words and turn-taking",
            "heading": "Ten percent WER can be harmless or fatal; silence timers cut callers off",
            "blocks": [
                {"type": "p", "text": "Experiment 3 scores two 20-word medical transcripts with exact Levenshtein distance."},
                {"type": "p", "text": "Both score 10.0% WER (2 edits in 20 words), yet critical drug-dose error jumps from 0.0% to 100.0%."},
                {"type": "p", "text": "Experiment 4 simulates 200 spoken turns where 55% include mid-sentence pauses."},
                {"type": "p", "text": f"A 300 ms timer cuts {e4['rows'][0]['false_interrupt_pct']}% of turns. A 700 ms timer cuts {e4['rows'][1]['false_interrupt_pct']}%, and 1200 ms cuts {e4['rows'][2]['false_interrupt_pct']}%."},
                {"type": "p", "text": f"Semantic turn detection drops false cuts to {e4['rows'][3]['false_interrupt_pct']}% at {e4['rows'][3]['response_lag_ms']} ms lag."},
            ],
            "drawing": [turn_bars],
        },
        {
            "eyebrow": "Theme 5 · Neural audio codecs",
            "heading": "Cutting codec frame rate from 75 Hz to 12.5 Hz shrinks context sixfold",
            "blocks": [
                {"type": "p", "text": "Experiment 5 computes exact bitrates and context lengths for 8 10-bit RVQ codebooks."},
                {"type": "p", "text": "At 75.0 Hz, one minute of speech needs 36,000 tokens (6.0 kbps). At 50.0 Hz it needs 24,000 tokens (4.0 kbps)."},
                {"type": "p", "text": "At 25.0 Hz it drops to 12,000 tokens (2.0 kbps). At 12.5 Hz it reaches 6,000 tokens (1.0 kbps)."},
                {"type": "p", "text": "That 6x context drop explains why modern audio LLMs race toward 12.5 Hz codecs."},
            ],
            "drawing": [codec_bars],
        },
        {
            "eyebrow": "Themes 6, 7 & 8 · Fairness, bias, and calibration",
            "heading": "Pooled scores hide minority failures; strict filters drop regional accents",
            "blocks": [
                {"type": "p", "text": f"Experiment 6 tests 1,000 utterances: 850 standard ({e6['rows'][0]['error_rate_pct']}% error) and 150 atypical ({e6['rows'][1]['error_rate_pct']}% error)."},
                {"type": "p", "text": f"The pooled headline average is {e6['rows'][2]['error_rate_pct']}%, hiding a 6.7x disparity on atypical speech."},
                {"type": "p", "text": f"Experiment 7 filters 1,000 unlabeled clips: raising confidence from 0.50 to 0.90 lifts accuracy to {e7['rows'][2]['label_accuracy_pct']}%."},
                {"type": "p", "text": f"That same filter cuts regional-accent share from {e7['rows'][0]['regional_accent_share_pct']}% down to {e7['rows'][2]['regional_accent_share_pct']}%."},
                {"type": "p", "text": f"Experiment 8 sweeps 2,000 spoof trials: clean EER is {e8['rows'][0]['eer_or_avg_pct']}% at threshold {e8['rows'][0]['threshold']}."},
                {"type": "p", "text": f"Under phone-codec shift, false-accept rate jumps to {e8['rows'][1]['far_pct']}% and false-reject rate to {e8['rows'][1]['frr_pct']}%."},
                {
                    "type": "compare",
                    "head": ["Experiment", "Theme", "Key measured result"],
                    "rows": [
                        ["1 · DFT windows", "Theme 1", "10 ms merges 400/480 Hz; 25 ms resolves both"],
                        ["2 · Spectral gating", "Theme 2", f"+{e2['rows'][0]['snr_gain_db']} dB SNR gain at 0 dB input"],
                        ["3 · WER vs. entity", "Theme 3", "10.0% WER can mean 0.0% or 100.0% entity error"],
                        ["4 · Turn detection", "Theme 4", f"False cuts drop from {e4['rows'][0]['false_interrupt_pct']}% to {e4['rows'][3]['false_interrupt_pct']}%"],
                        ["5 · Codec tokens", "Theme 5", "12.5 Hz cuts tokens/min 6x vs. 75.0 Hz"],
                        ["6 · Subgroup gap", "Theme 6", f"{e6['rows'][2]['error_rate_pct']}% pooled hides {e6['rows'][1]['error_rate_pct']}% minority error"],
                        ["7 · Pseudo-labels", "Theme 7", f"0.90 filter drops regional share to {e7['rows'][2]['regional_accent_share_pct']}%"],
                        ["8 · Spoof shift", "Theme 8", f"Codec shift raises FAR from {e8['rows'][0]['far_pct']}% to {e8['rows'][1]['far_pct']}%"],
                    ],
                    "caption": "All 8 experiments execute deterministically in lab/run_speech_lab.py and verify in CI.",
                },
            ],
        },
    ],
    "source": "Measured directly by `lab/run_speech_lab.py` (`data/speech-lab-results.json`, `reports/SPEECH_VERIFICATION_LAB.md`) and verified bit-for-bit by `scripts/verify_lab.py`.",
    "close": "Run `python3 lab/run_speech_lab.py` locally to reproduce every number. <i>Then compare with the trends radar.</i>",
}
