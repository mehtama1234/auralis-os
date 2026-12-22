#!/usr/bin/env python3
"""Aggregate validated MML Why-Ladder packets across all 9 workspace repositories by fundamental limit.

Writes a self-contained snapshot so speech-conferences-2026 builds cleanly in CI without needing sibling repos:
  - data/cross-portfolio-limits.json
  - reports/CROSS_PORTFOLIO_FUNDAMENTAL_LIMITS.md

Run: python3 scripts/build_cross_portfolio_hub.py
"""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parent
DATA_OUT = ROOT / "data" / "cross-portfolio-limits.json"
REPORT_OUT = ROOT / "reports" / "CROSS_PORTFOLIO_FUNDAMENTAL_LIMITS.md"

REPOS = [
    ("speech-conferences-2026", "Speech (INTERSPEECH / ICASSP)"),
    ("cv-conference-analysis", "Computer Vision (CVPR 2026)"),
    ("cvpr-2026-site", "CVPR 2026 Demo Platform"),
    ("siggraph-2026-analysis", "Graphics (SIGGRAPH 2026)"),
    ("robotics-2025-site", "Robotics (ICRA / IROS 2025)"),
    ("data-mining-conferences-2026", "Data Mining (WWW / WSDM / SIGIR)"),
    ("conference-publications", "ML Acquisition (ICLR / ICML)"),
    ("conference-publications-2026", "ICML / ICLR Conceptual Guide"),
    ("conference-publications-pages", "ICML / ICLR Concept Atlas"),
]

LIMIT_LABELS = {
    "information": "Missing or tangled information",
    "waiting_or_movement": "Waiting, compute, or data movement",
    "feedback_or_delay": "Closed-loop feedback or turn delay",
    "sample_support": "Sparse sample support for minority groups",
    "boundary_constraint": "Hard physical, legal, or access boundary",
    "incentive_or_proxy_gap": "Proxy metric vs. real-world goal gap",
}


def main() -> None:
    captured_at = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    entries = []
    for repo_name, domain in REPOS:
        mml_dir = WORKSPACE / repo_name / "analysis" / "mml"
        if not mml_dir.exists():
            continue
        for pkt_path in sorted(mml_dir.glob("*.packet.json")):
            p = json.loads(pkt_path.read_text())
            wl = p.get("why_ladder") or {}
            l1 = (p.get("mml") or {}).get("layer_1") or {}
            prov = p.get("provenance") or {}
            if not (wl.get("fundamental_limit") and l1.get("question_and_purpose") and wl.get("simple_picture")):
                continue
            entries.append({
                "repo": repo_name,
                "domain": domain,
                "packet_id": p["id"],
                "title": p["title"],
                "fundamental_limit": wl["fundamental_limit"],
                "everyday_words": l1.get("everyday_words", []),
                "question": l1["question_and_purpose"],
                "simple_picture": wl["simple_picture"],
                "review_status": p.get("review_status", "draft_awaiting_meaning_review"),
                "source": prov.get("source", p.get("source", "")),
                "source_sha256": str(prov.get("source_sha256", ""))[:16],
                "url": f"https://github.com/mehtama1234/{repo_name}/blob/HEAD/analysis/mml/{pkt_path.name}",
            })

    by_limit: dict[str, list[dict]] = {k: [] for k in LIMIT_LABELS}
    for e in entries:
        by_limit.setdefault(e["fundamental_limit"], []).append(e)

    payload = {
        "schema_version": "1.0",
        "captured_at": captured_at,
        "repo_count": len({e["repo"] for e in entries}),
        "packet_count": len(entries),
        "limit_labels": LIMIT_LABELS,
        "limit_counts": {k: len(v) for k, v in by_limit.items()},
        "claim_boundary": "Cross-portfolio snapshot of draft MML Why-Ladder packets across 9 repositories; all packets remain draft_awaiting_meaning_review until human review.",
        "entries": entries,
    }
    DATA_OUT.write_text(json.dumps(payload, indent=2) + "\n")

    lines = [
        "# Cross-Portfolio Fundamental-Limits Map (9 Conference Repositories)",
        "",
        f"**Captured:** {captured_at}  ",
        f"**Coverage:** {payload['repo_count']} repositories · {payload['packet_count']} validated MML Why-Ladder packets · 6 fundamental limits",
        "",
        f"> **Evidence boundary:** {payload['claim_boundary']}",
        "",
        "## Packets by Fundamental Limit",
        "",
        "| Fundamental Limit | Plain Meaning | Packets | Domains Connected |",
        "|---|---|---:|---|",
    ]
    for lim, label in LIMIT_LABELS.items():
        doms = sorted({e["domain"] for e in by_limit[lim]})
        lines.append(f"| `{lim}` | {label} | {len(by_limit[lim])} | {', '.join(doms)} |")

    lines.append("")
    for lim, label in LIMIT_LABELS.items():
        lines.append(f"## `{lim}` — {label}")
        lines.append("")
        for e in by_limit[lim]:
            lines.append(f"- **[{e['title']}]({e['url']})** (`{e['repo']}` · {e['domain']}): {e['simple_picture']}")
        lines.append("")

    REPORT_OUT.write_text("\n".join(lines))
    print(f"wrote {DATA_OUT.relative_to(ROOT)} ({payload['repo_count']} repos, {payload['packet_count']} packets)")


if __name__ == "__main__":
    main()
