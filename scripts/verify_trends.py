#!/usr/bin/env python3
"""Verify cross-arena speech trends and source manifest integrity.

Checks:
- Every theme_id and subtheme_id exists in data/speech-first-principles-taxonomy.json
- Every source_id referenced in data/speech-trends.json exists in data/speech-cross-arena-sources.json
- Every source has required provenance fields (arena, date, url, evidence_type, claim_boundary)
- Every trend uses valid maturity/direction enums and maps all three arenas (academia, lab, industry)
- Every taxonomy theme has at least 2 mapped trends

Run: python3 scripts/verify_trends.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

VALID_ARENAS = {"industrial-lab", "industry-production", "academia-adjacent"}
VALID_MATURITY = {"academic-frontier", "lab-prototype", "open-weights", "production-standard", "commoditized"}
VALID_DIRECTION = {"emerging", "accelerating", "converging", "maturing"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def main() -> None:
    errors: list[str] = []

    tx = json.loads((DATA / "speech-first-principles-taxonomy.json").read_text())
    theme_ids = {t["id"] for t in tx["themes"]}
    subtheme_to_theme = {s["id"]: t["id"] for t in tx["themes"] for s in t["subthemes"]}

    sources_doc = json.loads((DATA / "speech-cross-arena-sources.json").read_text())
    sources = sources_doc.get("sources", [])
    source_ids: dict[str, dict] = {}
    arena_counts: dict[str, int] = {}

    for s in sources:
        sid = s.get("id", "<missing>")
        if sid in source_ids:
            errors.append(f"duplicate source id: {sid}")
        source_ids[sid] = s
        arena = s.get("arena")
        if arena not in VALID_ARENAS:
            errors.append(f"source {sid}: invalid arena {arena!r}")
        else:
            arena_counts[arena] = arena_counts.get(arena, 0) + 1
        for req in ("title", "org", "date", "url", "evidence_type", "claim_boundary"):
            if not s.get(req):
                errors.append(f"source {sid}: missing {req}")
        if s.get("date") and not DATE_RE.match(s["date"]):
            errors.append(f"source {sid}: invalid ISO date {s['date']!r}")
        if s.get("url") and not s["url"].startswith("https://"):
            errors.append(f"source {sid}: url must start with https:// ({s['url']!r})")
        for tid in s.get("theme_ids", []):
            if tid not in theme_ids:
                errors.append(f"source {sid}: unknown theme_id {tid!r}")
        for stid in s.get("subtheme_ids", []):
            if stid not in subtheme_to_theme:
                errors.append(f"source {sid}: unknown subtheme_id {stid!r}")

    trends_doc = json.loads((DATA / "speech-trends.json").read_text())
    trends = trends_doc.get("trends", [])
    seen_trends: set[str] = set()
    theme_trend_counts: dict[str, int] = {tid: 0 for tid in theme_ids}
    maturity_counts: dict[str, int] = {}

    for tr in trends:
        trid = tr.get("id", "<missing>")
        if trid in seen_trends:
            errors.append(f"duplicate trend id: {trid}")
        seen_trends.add(trid)

        tid = tr.get("theme_id")
        if tid not in theme_ids:
            errors.append(f"trend {trid}: unknown theme_id {tid!r}")
        else:
            theme_trend_counts[tid] += 1

        stids = tr.get("subtheme_ids", [])
        if not stids:
            errors.append(f"trend {trid}: must map to at least one subtheme_id")
        for stid in stids:
            if stid not in subtheme_to_theme:
                errors.append(f"trend {trid}: unknown subtheme_id {stid!r}")
            elif tid in theme_ids and subtheme_to_theme[stid] != tid:
                errors.append(f"trend {trid}: subtheme_id {stid!r} belongs to {subtheme_to_theme[stid]!r}, not {tid!r}")

        mat = tr.get("maturity")
        if mat not in VALID_MATURITY:
            errors.append(f"trend {trid}: invalid maturity {mat!r}")
        else:
            maturity_counts[mat] = maturity_counts.get(mat, 0) + 1

        direction = tr.get("direction")
        if direction not in VALID_DIRECTION:
            errors.append(f"trend {trid}: invalid direction {direction!r}")

        for req in ("name", "bottleneck_solved", "academia_vs_industry_gap", "open_limits"):
            if not tr.get(req):
                errors.append(f"trend {trid}: missing {req}")

        for arena_key in ("academia_signal", "lab_signal", "industry_signal"):
            sig = tr.get(arena_key) or {}
            if not sig.get("summary"):
                errors.append(f"trend {trid}: missing {arena_key}.summary")
            for ref in sig.get("source_ids", []):
                if ref not in source_ids:
                    errors.append(f"trend {trid}: {arena_key} references unknown source_id {ref!r}")
            if arena_key == "academia_signal":
                for st_ref in sig.get("interspeech_subtheme_refs", []):
                    if st_ref not in subtheme_to_theme:
                        errors.append(f"trend {trid}: unknown interspeech_subtheme_ref {st_ref!r}")
            elif not sig.get("source_ids"):
                errors.append(f"trend {trid}: {arena_key} must cite at least one source_id")

    for tid, count in theme_trend_counts.items():
        if count < 2:
            errors.append(f"theme {tid}: only {count} mapped trend(s) (minimum 2)")

    for arena in VALID_ARENAS:
        if arena_counts.get(arena, 0) == 0:
            errors.append(f"no sources found for arena {arena!r}")

    report = {
        "status": "pass" if not errors else "fail",
        "source_count": len(sources),
        "arena_counts": arena_counts,
        "trend_count": len(trends),
        "theme_coverage": f"{sum(1 for c in theme_trend_counts.values() if c > 0)}/{len(theme_ids)}",
        "maturity_counts": maturity_counts,
        "errors": errors,
    }
    print(json.dumps(report, indent=2))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
