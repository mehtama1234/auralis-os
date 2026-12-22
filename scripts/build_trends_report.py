#!/usr/bin/env python3
"""Generate reports/SPEECH_CROSS_ARENA_TRENDS.md from canonical taxonomy, syntheses, sources, and trends.

Run: python3 scripts/build_trends_report.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "reports" / "SPEECH_CROSS_ARENA_TRENDS.md"


def main() -> None:
    tx = json.loads((DATA / "speech-first-principles-taxonomy.json").read_text())
    syn = {r["subtheme_id"]: r for r in json.loads((DATA / "speech-subtheme-syntheses.json").read_text())["records"]}
    sources_doc = json.loads((DATA / "speech-cross-arena-sources.json").read_text())
    sources = {s["id"]: s for s in sources_doc["sources"]}
    trends_doc = json.loads((DATA / "speech-trends.json").read_text())
    trends = trends_doc["trends"]

    sub_names = {s["id"]: s["name"] for t in tx["themes"] for s in t["subthemes"]}
    trends_by_theme: dict[str, list[dict]] = {t["id"]: [] for t in tx["themes"]}
    for tr in trends:
        trends_by_theme[tr["theme_id"]].append(tr)

    def fmt_sources(sids: list[str]) -> str:
        parts = []
        for sid in sids:
            s = sources[sid]
            parts.append(f"[{s['title']}]({s['url']}) ({s['org']}, {s['year']}, `{s['evidence_type']}`)")
        return "; ".join(parts)

    lines: list[str] = [
        "# Speech Research & Industry Trends: Cross-Arena Map",
        "",
        f"**Updated:** {trends_doc['updated']}  ",
        f"**Coverage:** {len(tx['themes'])} themes · {len(sub_names)} subthemes · {len(trends)} named trends · {len(sources)} cross-arena sources (+ 1,179 INTERSPEECH 2025 & 3,864 ICASSP 2026 records)",
        "",
        "This report maps **Academia**, **Industrial Research Labs**, and **Production Industry** onto the atlas's 8 first-principles speech themes.",
        "Every trend preserves source boundaries: peer-reviewed conference records (`D1`/`D2`/`D3`) remain distinct from lab technical reports (`tech-report`), open-weight releases (`open-weights`), third-party benchmarks (`third-party-benchmark`), and vendor documentation (`product-doc`).",
        "",
        "## Executive Summary: 8 Themes × 3 Arenas",
        "",
        "| # | Theme | INTERSPEECH Placements | Mapped Trends | Maturity Range |",
        "|---|---|---:|---|---|",
    ]

    maturity_order = {m: i for i, m in enumerate(trends_doc["maturity_scale"])}
    for i, t in enumerate(tx["themes"], 1):
        t_trends = trends_by_theme[t["id"]]
        placements = sum(syn[s["id"]]["reviewed_paper_count"] for s in t["subthemes"])
        mats = sorted({tr["maturity"] for tr in t_trends}, key=lambda m: maturity_order[m])
        mat_span = mats[0] if len(mats) == 1 else f"`{mats[0]}` → `{mats[-1]}`"
        names = "; ".join(tr["name"] for tr in t_trends)
        lines.append(f"| {i} | **{t['name']}** | {placements} | {names} | {mat_span} |")

    lines.append("")
    lines.append("---")
    lines.append("")

    for i, t in enumerate(tx["themes"], 1):
        lines.append(f"## Theme {i}: {t['name']}")
        lines.append("")
        lines.append(f"*First-principles question:* {t['question']}")
        lines.append("")
        for tr in trends_by_theme[t["id"]]:
            mapped_subs = ", ".join(f"{sub_names[sid]} ({syn[sid]['reviewed_paper_count']} IS25)" for sid in tr["subtheme_ids"])
            lines.append(f"### {tr['name']}")
            lines.append("")
            lines.append(f"- **Maturity:** `{tr['maturity']}` · **Direction:** `{tr['direction']}`")
            lines.append(f"- **Subthemes:** {mapped_subs}")
            lines.append(f"- **Bottleneck solved:** {tr['bottleneck_solved']}")
            ac_src = fmt_sources(tr["academia_signal"].get("source_ids", []))
            lines.append(f"- **Academia signal:** {tr['academia_signal']['summary']}" + (f" Sources: {ac_src}." if ac_src else ""))
            lab_src = fmt_sources(tr["lab_signal"].get("source_ids", []))
            lines.append(f"- **Industrial lab signal:** {tr['lab_signal']['summary']} Sources: {lab_src}.")
            ind_src = fmt_sources(tr["industry_signal"].get("source_ids", []))
            lines.append(f"- **Production industry signal:** {tr['industry_signal']['summary']} Sources: {ind_src}.")
            lines.append(f"- **Academia vs. industry gap:** {tr['academia_vs_industry_gap']}")
            lines.append(f"- **Open limits:** {tr['open_limits']}")
            lines.append("")

    lines.extend([
        "---",
        "",
        "## Evidence Boundaries & Source Provenance",
        "",
        "| Evidence Type | Meaning | What It Does Not Prove |",
        "|---|---|---|",
        "| `peer-reviewed` / `D2` / `D3` | Conference or journal paper (INTERSPEECH, ICASSP, SLT, WASPAA, NeurIPS/ICLR) | Independent rerun or production latency/cost |",
        "| `tech-report` | Industrial lab paper or arXiv preprint | Peer review or unseen-domain generalization |",
        "| `open-weights` / `open-repo` | Publicly downloadable weights or production orchestration code | Independent reproduction of training claims |",
        "| `third-party-benchmark` | External leaderboard or arena (e.g., Open ASR, Artificial Analysis) | Multi-turn telephony or domain-specific reliability |",
        "| `product-doc` | Commercial API or hardware documentation | Undisclosed architecture or independent latency audit |",
        "",
    ])

    OUT.write_text("\n".join(lines))
    print(f"wrote {OUT.relative_to(ROOT)} ({len(trends)} trends, {len(sources)} sources)")


if __name__ == "__main__":
    main()
