#!/usr/bin/env python3
"""Apply a human-exported meaning-review-decisions.json log to analysis/mml/*.packet.json.

Only packets explicitly marked "accept" by a human reviewer are promoted from
draft_awaiting_meaning_review (claims_allowed: false) to meaning_reviewed (claims_allowed: true).

Run: python3 scripts/apply_meaning_review.py path/to/meaning-review-decisions.json --reviewer "<Name>"
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("decisions_json", help="Exported JSON from publish/review.html")
    ap.add_argument("--reviewer", required=True, help="Human reviewer name or handle")
    args = ap.parse_args()

    doc = json.loads(Path(args.decisions_json).read_text())
    by_id = {d["packet_id"]: d for d in doc.get("decisions", [])}

    updated = 0
    for pkt_path in sorted((ROOT / "analysis" / "mml").glob("*.packet.json")):
        pkt = json.loads(pkt_path.read_text())
        dec = by_id.get(pkt["id"])
        if not dec or dec.get("decision") == "pending":
            continue
        decision = dec["decision"]
        pkt["meaning_review"] = {
            "reviewer": args.reviewer,
            "reviewed_at": doc.get("exported_at", ""),
            "decision": decision,
            "note": dec.get("reviewer_note", ""),
        }
        if decision == "accept":
            pkt["review_status"] = "meaning_reviewed"
            pkt["claims_allowed"] = True
        elif decision == "revise":
            pkt["review_status"] = "needs_revision"
            pkt["claims_allowed"] = False
        elif decision == "reject":
            pkt["review_status"] = "rejected"
            pkt["claims_allowed"] = False
        pkt_path.write_text(json.dumps(pkt, indent=2) + "\n")
        updated += 1
        print(f"updated {pkt_path.name}: {decision}")
    print(f"applied {updated} human review decision(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
