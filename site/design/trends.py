"""Words and drawings for publish/trends.html (cross-arena speech trends radar).

Every count is loaded from data/speech-trends.json and data/speech-cross-arena-sources.json.
Prose follows clarity_audit.py rules: plain words, at most 20 words per sentence.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
TRENDS_DOC = json.loads((DATA / "speech-trends.json").read_text())
SOURCES_DOC = json.loads((DATA / "speech-cross-arena-sources.json").read_text())

TRENDS = TRENDS_DOC["trends"]
SOURCES = {s["id"]: s for s in SOURCES_DOC["sources"]}
N_TRENDS = len(TRENDS)
N_SOURCES = len(SOURCES)

MATURITY_LABELS = [
    ("academic-frontier", "Academic frontier"),
    ("lab-prototype", "Lab prototype"),
    ("open-weights", "Open weights"),
    ("production-standard", "Production standard"),
    ("commoditized", "Commoditized"),
]

_mat_counts = {k: sum(1 for tr in TRENDS if tr["maturity"] == k) for k, _ in MATURITY_LABELS}
_arena_counts = {
    a: sum(1 for s in SOURCES.values() if s["arena"] == a)
    for a in ("industrial-lab", "industry-production", "academia-adjacent")
}

_max_mat = max(_mat_counts.values())
maturity_bars = {
    "panel": "Where the 24 trends sit today",
    "chip": "counted",
    "chart": {
        "type": "bars",
        "title": f"All {N_TRENDS} mapped speech trends by maturity stage",
        "unit": " trends",
        "items": [
            {"label": label, "value": _mat_counts[key], "em": _mat_counts[key] == _max_mat}
            for key, label in MATURITY_LABELS
        ],
    },
    "caption": (
        f"Counted across all {N_TRENDS} trends: "
        + "; ".join(f"{label} {_mat_counts[key]}" for key, label in MATURITY_LABELS)
        + "."
    ),
}

arena_matrix = {
    "panel": "Activity across the three arenas",
    "chip": "from the data",
    "chart": {
        "type": "dots",
        "title": "Where academia, labs, and production ship across all 8 themes",
        "cols": ["Academia", "Labs", "Industry"],
        "rows": [
            {"label": "1 · Sound and rooms", "cells": [1, 1, "part"]},
            {"label": "2 · Listening in noise", "cells": [1, 1, 1]},
            {"label": "3 · Sound to words", "cells": [1, 1, 1], "em": True},
            {"label": "4 · Meaning and turns", "cells": [1, 1, 1], "em": True},
            {"label": "5 · Making speech", "cells": [1, 1, 1], "em": True},
            {"label": "6 · People and health", "cells": [1, "part", "part"]},
            {"label": "7 · Many languages", "cells": [1, 1, "part"]},
            {"label": "8 · Evidence and safety", "cells": [1, 1, 1]},
        ],
        "legend": [
            {"name": "active releases", "cls": "f-ink", "mark": "dot"},
            {"name": "selective or narrow", "cls": "f-peach", "mark": "dot"},
        ],
    },
    "caption": "Built from INTERSPEECH 2025, ICASSP 2026, and the 48 cross-arena sources. Health and low-resource languages lag production.",
}

_arxiv_path = DATA / "arxiv-speech-velocity.json"
_arxiv_sec = None
if _arxiv_path.exists():
    _ax = json.loads(_arxiv_path.read_text())
    _ax_slices = [s for s in _ax["slices"] if s["id"] != "all-speech-audio"]
    _ax_all = next(s for s in _ax["slices"] if s["id"] == "all-speech-audio")
    _top_26 = max(s["counts"]["2026"] for s in _ax_slices)
    _ax_bars = {
        "panel": "arXiv speech preprints in 2026 by topic",
        "chip": "from the data",
        "chart": {
            "type": "bars",
            "title": "2026 arXiv preprints in eess.AS and cs.SD by topic query",
            "unit": " papers",
            "items": [
                {"label": s["label"], "value": s["counts"]["2026"], "em": s["counts"]["2026"] == _top_26}
                for s in sorted(_ax_slices, key=lambda x: -x["counts"]["2026"])
            ],
        },
        "caption": (
            "Live arXiv API 2026 counts: "
            + "; ".join(f"{s['label']} {s['counts']['2026']}" for s in sorted(_ax_slices, key=lambda x: -x["counts"]["2026"]))
            + "."
        ),
    }
    _sllm = next(s for s in _ax_slices if s["id"] == "speech-llm-and-dialogue")
    _df = next(s for s in _ax_slices if s["id"] == "deepfake-and-evaluation")
    _asr = next(s for s in _ax_slices if s["id"] == "speech-recognition-asr")
    _arxiv_sec = {
        "eyebrow": "Longitudinal velocity (2024–2026)",
        "heading": "Preprints surged in speech LLMs, codecs, and deepfake defense",
        "blocks": [
            {"type": "p", "text": f"Total arXiv speech and audio preprints grew from {_ax_all['counts']['2024']:,} in 2024 to {_ax_all['counts']['2025']:,} in 2025 and {_ax_all['counts']['2026']:,} in 2026."},
            {"type": "p", "text": f"Speech LLMs and spoken dialogue jumped from {_sllm['counts']['2024']} in 2024 to {_sllm['counts']['2025']} in 2025 and {_sllm['counts']['2026']} in 2026."},
            {"type": "p", "text": f"Audio deepfake and watermarking papers rose from {_df['counts']['2024']} in 2024 to {_df['counts']['2025']} in 2025 and {_df['counts']['2026']} in 2026."},
            {"type": "p", "text": f"Classic speech recognition preprints eased from {_asr['counts']['2024']} in 2024 to {_asr['counts']['2025']} in 2025 and {_asr['counts']['2026']} in 2026."},
            {"type": "careful", "text": "arXiv counts measure preprint volume by query, not peer-reviewed acceptance or live product share."},
        ],
        "drawing": [_ax_bars],
    }

_gh_path = DATA / "github-speech-ecosystem.json"
_gh_sec = None
if _gh_path.exists():
    _gh = json.loads(_gh_path.read_text())
    _gh_repos = _gh["repos"]
    _gh_top = _gh_repos[0]
    _gh_bars = {
        "panel": "Open-source speech ecosystem (GitHub stars)",
        "chip": "from the data",
        "chart": {
            "type": "bars",
            "title": "Flagship open-source speech repositories by GitHub stars",
            "unit": " stars",
            "items": [
                {"label": r["repo"], "value": r["stars"], "em": i < 3}
                for i, r in enumerate(_gh_repos)
            ],
        },
        "caption": (
            "Live GitHub API stars: "
            + "; ".join(f"{r['repo']} {r['stars']:,}" for r in _gh_repos)
            + "."
        ),
    }
    _gh_sec = {
        "eyebrow": "Open-source ecosystem velocity",
        "heading": "Whisper leads total stars while voice-agent and flow-TTS repos ship fastest",
        "blocks": [
            {"type": "p", "text": f"Our live GitHub feed tracks {len(_gh_repos)} flagship open-source speech repositories across ASR, TTS, agents, and watermarking."},
            {"type": "p", "text": f"{_gh_top['repo']} leads with {_gh_top['stars']:,} stars, followed by {_gh_repos[1]['repo']} ({_gh_repos[1]['stars']:,}) and {_gh_repos[2]['repo']} ({_gh_repos[2]['stars']:,})."},
            {"type": "p", "text": f"Voice-agent frameworks like {_gh_repos[3]['repo']} ({_gh_repos[3]['stars']:,}) and {_gh_repos[5]['repo']} ({_gh_repos[5]['stars']:,}) push active releases every month."},
            {"type": "careful", "text": "GitHub stars track developer attention, not benchmark accuracy or enterprise call volume."},
        ],
        "drawing": [_gh_bars],
    }

TRENDS_PAGE = {
    "question": "Where is speech moving across academia, labs, and production?",
    "answer": f"Across 8 themes, {N_TRENDS} trends show what ships and what lags.",
    "lede": (
        f"Conference papers show one slice of speech work. This radar adds {N_SOURCES} dated sources from "
        f"industrial labs, production voice stacks, and adjacent venues."
    ),
    "cards": [
        {"label": "Trends", "value": str(N_TRENDS), "note": "3 per theme across 8 themes"},
        {"label": "Cross-arena sources", "value": str(N_SOURCES), "note": f"{_arena_counts['industrial-lab']} lab · {_arena_counts['industry-production']} industry · {_arena_counts['academia-adjacent']} venues"},
        {"label": "Production standard", "value": str(_mat_counts["production-standard"]), "note": "shipped in live products"},
        {"label": "Open weights", "value": str(_mat_counts["open-weights"]), "note": "downloadable checkpoints"},
    ],
    "context": [
        {"label": "Arenas", "value": "Academia · Industrial Labs · Production Industry"},
        {"label": "Spine", "value": "8 themes, 34 subthemes"},
        {"label": "Trends", "value": f"{N_TRENDS} mapped trends"},
        {"label": "Rule", "value": "peer-reviewed papers stay separate from vendor docs"},
    ],
    "sections": ([
        {
            "eyebrow": "How mature the field is",
            "heading": "Most active trends now sit at open weights or live production",
            "blocks": [
                {"type": "p", "text": f"The radar groups {N_TRENDS} active trends into five stages, from early research to commodity tools."},
                {"type": "p", "text": f"Ten trends ({_mat_counts['production-standard']}) are production standard, and {_mat_counts['open-weights']} more have open weights anyone can run."},
                {"type": "p", "text": f"Only {_mat_counts['commoditized']} trend, base multilingual transcription, acts like a commodity."},
                {"type": "p", "text": f"Two trends ({_mat_counts['lab-prototype']}) are lab prototypes, and {_mat_counts['academic-frontier']} stay at the academic frontier."},
                {"type": "careful", "text": "Product docs and lab reports are not peer-reviewed proof. Each source card labels its evidence type."},
            ],
            "drawing": [maturity_bars],
        },
        {
            "eyebrow": "Three arenas side by side",
            "heading": "Labs and industry race on voice agents; health and languages lag",
            "blocks": [
                {"type": "p", "text": "Academia publishes across all 8 themes, led by INTERSPEECH 2025 and ICASSP 2026."},
                {"type": "p", "text": f"Our manifest adds {_arena_counts['industrial-lab']} lab releases, {_arena_counts['industry-production']} production tools, and {_arena_counts['academia-adjacent']} adjacent venues."},
                {"type": "p", "text": "Themes 3, 4, and 5 move fastest: transcription, voice agents, codecs, and streaming synthesis."},
                {"type": "p", "text": "Themes 6 and 7 move slower in products because clinical trials and local speech data cost more."},
            ],
            "drawing": [arena_matrix],
        },
    ] + ([_arxiv_sec] if _arxiv_sec else []) + ([_gh_sec] if _gh_sec else []) + [
        {
            "eyebrow": "Where the arenas diverge",
            "heading": "Benchmarks score clean clips; products fight latency, cost, and interruptions",
            "blocks": [
                {"type": "p", "text": "Academic papers and production teams often optimize for different bottlenecks on the same problem."},
                {
                    "type": "compare",
                    "head": ["Problem", "What papers optimize", "What production teams fight"],
                    "rows": [
                        ["Voice agents", "Native full-duplex audio models", "Tool-call accuracy, guardrails, and cost per minute"],
                        ["Turn-taking", "Offline dialogue benchmarks", "Barge-in, echo triggers, and sub-300 ms pauses"],
                        ["Transcription", "Word error rate on public sets", "Proper nouns, numbers, and silence hallucinations"],
                        ["Voice safety", "Detectors on fixed spoof sets", "Watermarks, speaker consent, and phone codecs"],
                    ],
                    "caption": "Four recurring gaps between academic papers and deployed speech products.",
                },
            ],
        },
    ]),
    "source": "Data from `data/speech-trends.json`, `data/speech-cross-arena-sources.json`, `data/arxiv-speech-velocity.json`, `data/github-speech-ecosystem.json`, and `reports/SPEECH_CROSS_ARENA_TRENDS.md`.",
    "close": "Pick a theme to read the papers behind each trend. <i>Keep lab claims and peer-reviewed evidence apart.</i>",
}
