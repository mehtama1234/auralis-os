#!/usr/bin/env python3
"""Run all 8 Zero-GPU verification labs and write data/exports/lab-verification-results.json."""
from __future__ import annotations

import importlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LABS_DIR = Path(__file__).resolve().parent
if str(LABS_DIR) not in sys.path:
    sys.path.insert(0, str(LABS_DIR))

LAB_MODULES = [
    "lab01_sound_bodies_rooms",
    "lab02_listening_through_noise",
    "lab03_sound_to_words",
    "lab04_meaning_and_turn_taking",
    "lab05_creating_controllable_speech",
    "lab06_speakers_and_clinical_health",
    "lab07_multilingual_accents_data",
    "lab08_evidence_safety_deployment",
]


def main() -> int:
    results = []
    passed = 0
    for mod_name in LAB_MODULES:
        mod = importlib.import_module(mod_name)
        res = mod.simulate()
        assert res.get("lab_id") == mod_name
        assert res.get("status") == "pass"
        assert res.get("metrics") and res.get("takeaway")
        results.append(res)
        passed += 1
        print(f"[PASS] {mod_name} ({res['fundamental_limit']}): {res['takeaway']}")

    out_path = ROOT / "data" / "exports" / "lab-verification-results.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "domain_id": "speech-conferences-2026",
        "total_labs": len(results),
        "passed": passed,
        "status": "pass" if passed == len(LAB_MODULES) else "fail",
        "labs": results,
    }
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"\n{passed}/{len(LAB_MODULES)} labs PASS -> {out_path.relative_to(ROOT)}")
    return 0 if passed == len(LAB_MODULES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
