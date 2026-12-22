#!/usr/bin/env python3
"""Verify that lab/run_speech_lab.py reproduces data/speech-lab-results.json bit-for-bit.

Run: python3 scripts/verify_lab.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lab"))
import run_speech_lab as LAB  # noqa: E402


def main() -> None:
    saved_path = ROOT / "data" / "speech-lab-results.json"
    if not saved_path.exists():
        print("FAIL: data/speech-lab-results.json does not exist")
        sys.exit(1)
    saved = json.loads(saved_path.read_text())
    fresh = LAB.run_all()
    tx = json.loads((ROOT / "data" / "speech-first-principles-taxonomy.json").read_text())
    theme_ids = {t["id"] for t in tx["themes"]}

    errors = []
    if saved.get("results_sha256") != fresh["results_sha256"]:
        errors.append(f"SHA-256 mismatch: saved={saved.get('results_sha256')} fresh={fresh['results_sha256']}")
    covered = {e["theme_id"] for e in fresh["experiments"]}
    if covered != theme_ids:
        errors.append(f"theme coverage mismatch: missing={sorted(theme_ids - covered)}")
    report = {
        "status": "pass" if not errors else "fail",
        "experiment_count": fresh["experiment_count"],
        "results_sha256": fresh["results_sha256"],
        "errors": errors,
    }
    print(json.dumps(report, indent=2))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
