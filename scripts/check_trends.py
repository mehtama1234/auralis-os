#!/usr/bin/env python3
"""Validate trends-taxonomy.json and signals-{academia,labs,industry}.json."""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
tax = json.loads((DATA / "trends-taxonomy.json").read_text(encoding="utf-8"))
themes = tax["themes"]
tids = {t["id"] for t in themes}
st_map = {st["id"]: t["id"] for t in themes for st in t["subthemes"]}
fails, total = [], 0
for fn in ("signals-academia.json", "signals-labs.json", "signals-industry.json"):
    doc = json.loads((DATA / fn).read_text(encoding="utf-8"))
    cov = set()
    for s in doc["signals"]:
        total += 1
        if s["theme_id"] not in tids: fails.append(f"{fn}: unknown theme {s['theme_id']}")
        if st_map.get(s["subtheme_id"]) != s["theme_id"]: fails.append(f"{fn}: bad subtheme {s['subtheme_id']}")
        for r in ("id", "date", "evidence_label", "summary", "source_url"):
            if not str(s.get(r, "")).strip(): fails.append(f"{fn} ({s.get('id')}): missing {r}")
        cov.add(s["theme_id"])
    miss = sorted(tids - cov)
    if miss: fails.append(f"{fn}: uncovered themes {miss}")
if not (ROOT / "trends.html").exists(): fails.append("Missing trends.html")
if fails:
    print("FAIL:", len(fails), fails[:10]); sys.exit(1)
print(f"PASS: {len(themes)} themes, {len(st_map)} subthemes, {total} signals validated.")
