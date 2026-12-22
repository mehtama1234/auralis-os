#!/usr/bin/env python3
"""Generate reports/SPEECH_ARCHITECTURES_GUIDE.md from data/speech-architectures.json.

Run: python3 scripts/build_architectures_report.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "reports" / "SPEECH_ARCHITECTURES_GUIDE.md"


def main() -> None:
    doc = json.loads((DATA / "speech-architectures.json").read_text())
    sources = {s["id"]: s for s in json.loads((DATA / "speech-cross-arena-sources.json").read_text())["sources"]}
    archs = doc["architectures"]

    lines = [
        "# End-to-End Speech System Architectures & Tradeoffs",
        "",
        f"**Updated:** {doc['updated']}  ",
        f"**Topologies covered:** {len(archs)}",
        "",
        f"> **Evidence boundary:** {doc['claim_boundary']}",
        "",
        "## Latency Budget Comparison (Time to First Audio, ms)",
        "",
        "| Architecture | Network/Capture | Turn/VAD | Encode/STT | Reasoning | Decode/TTS | Total TTFA | Cost Band | Tool Reliability |",
        "|---|---:|---:|---:|---:|---:|---:|---|---|",
    ]
    for a in archs:
        l = a["latency_ms"]
        lines.append(
            f"| **{a['name']}** | {l['capture_and_network']} | {l['vad_and_turn']} | {l['stt_or_encode']} | {l['reasoning']} | {l['tts_or_decode']} | **{l['total_ttfa']} ms** | {a['cost_band']} | {a['tool_reliability']} |"
        )

    lines.extend(["", "---", ""])
    for a in archs:
        lines.append(f"## {a['name']}")
        lines.append("")
        lines.append(f"- **Best for:** {a['best_for']}")
        lines.append(f"- **Pipeline:** `{a['pipeline']}`")
        lines.append(f"- **Total reference TTFA:** `{a['latency_ms']['total_ttfa']} ms` · **Cost band:** {a['cost_band']}")
        lines.append(f"- **Barge-in handling:** {a['barge_in']}")
        refs = "; ".join(f"[{sources[sid]['title']}]({sources[sid]['url']}) ({sources[sid]['org']})" for sid in a["reference_stacks"] if sid in sources)
        lines.append(f"- **Reference stacks:** {refs}")
        lines.append("- **Primary failure modes:**")
        for fm in a["failure_modes"]:
            lines.append(f"  - {fm}")
        lines.append("")

    OUT.write_text("\n".join(lines))
    print(f"wrote {OUT.relative_to(ROOT)} ({len(archs)} architectures)")


if __name__ == "__main__":
    main()
