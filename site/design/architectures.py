"""Words and drawings for publish/architectures.html (end-to-end speech system architectures).

Reads topology specs directly from data/speech-architectures.json.
Prose follows clarity_audit.py rules: plain words, at most 20 words per sentence.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOC = json.loads((ROOT / "data" / "speech-architectures.json").read_text())
ARCHS = DOC["architectures"]

latency_bars = {
    "panel": "Reference time to first audio (ms)",
    "chip": "from the data",
    "chart": {
        "type": "bars",
        "title": "Typical end-to-end time to first audio across 5 speech architectures",
        "unit": " ms",
        "items": [
            {"label": a["name"].split(" (")[0], "value": a["latency_ms"]["total_ttfa"], "em": a["id"] in ("native-full-duplex-s2s", "wearable-hearing-pipeline")}
            for a in ARCHS
        ],
    },
    "caption": (
        "Reference budgets: "
        + "; ".join(f"{a['name'].split(' (')[0]} {a['latency_ms']['total_ttfa']} ms" for a in ARCHS)
        + ". Synthesized from vendor docs and open stacks, not load tests."
    ),
}

ARCH_PAGE = {
    "question": "How are real speech systems wired together, and where does the delay go?",
    "answer": "Five production topologies trade latency, tool accuracy, cost per minute, and hardware limits.",
    "lede": (
        "Papers improve one module at a time. Production teams must pick a full pipeline that fits "
        "their delay, cost, privacy, and reliability budget."
    ),
    "cards": [
        {"label": "Topologies", "value": str(len(ARCHS)), "note": "cloud, edge, and wearable"},
        {"label": "Fastest pass-through", "value": "9 ms", "note": "hearing-aid DSP budget"},
        {"label": "Native S2S TTFA", "value": "430 ms", "note": "typical reference range"},
        {"label": "Cascaded TTFA", "value": "920 ms", "note": "STT + LLM + TTS hops"},
    ],
    "context": [
        {"label": "Data", "value": "data/speech-architectures.json"},
        {"label": "Guide", "value": "reports/SPEECH_ARCHITECTURES_GUIDE.md"},
        {"label": "Scope", "value": "5 reference topologies (2024-2026)"},
        {"label": "Boundary", "value": "engineering ranges, not vendor load tests"},
    ],
    "sections": [
        {
            "eyebrow": "Where delay comes from",
            "heading": "Every extra network hop and silence timer adds hundreds of milliseconds",
            "blocks": [
                {"type": "p", "text": "A cascaded voice agent runs five stages in series, reaching about 920 ms time to first audio."},
                {"type": "p", "text": "A hybrid speech-adapter agent cuts the STT hop and lands near 750 ms."},
                {"type": "p", "text": "On-device edge pipelines skip cloud network lag and reach about 540 ms on local hardware."},
                {"type": "p", "text": "Native full-duplex speech-to-speech removes the text handoff and targets about 430 ms."},
                {"type": "p", "text": "Wearable and hearing-aid DSP pipelines must stay under 10 ms (around 9 ms) to avoid comb-filtering."},
                {"type": "careful", "text": "These are engineering reference ranges from published docs, not independent load-test benchmarks."},
            ],
            "drawing": [latency_bars],
        },
        {
            "eyebrow": "Choosing a topology",
            "heading": "Compare latency, cost per minute, and tool reliability side by side",
            "blocks": [
                {"type": "p", "text": "No single architecture wins every constraint. Pick by your hardest bottleneck first."},
                {
                    "type": "compare",
                    "head": ["Architecture", "TTFA", "Cost band", "Tool accuracy", "Best fit"],
                    "rows": [
                        [a["name"].split(" (")[0], f"{a['latency_ms']['total_ttfa']} ms", a["cost_band"], a["tool_reliability"], a["best_for"]]
                        for a in ARCHS
                    ],
                    "caption": "Five production speech topologies compared across delay, cost, and tool reliability.",
                },
            ],
        },
    ],
    "source": "Specs from `data/speech-architectures.json` and `reports/SPEECH_ARCHITECTURES_GUIDE.md`, cross-linked to `data/speech-cross-arena-sources.json`.",
    "close": "Match your topology to your hardest constraint first. <i>Then check the verification lab for each mechanism's limits.</i>",
}
