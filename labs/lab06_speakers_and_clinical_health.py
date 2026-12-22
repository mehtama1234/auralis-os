#!/usr/bin/env python3
"""Zero-GPU verification lab: lab06_speakers_and_clinical_health (06-speakers-and-clinical-health)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT / "lab") not in sys.path:
    sys.path.insert(0, str(_ROOT / "lab"))
import run_speech_lab as _CORE  # noqa: E402


def simulate() -> dict:
    raw = _CORE.exp6_subgroup_disparity()
    return {
        "lab_id": "lab06_speakers_and_clinical_health",
        "topic": "06-speakers-and-clinical-health",
        "fundamental_limit": "sample_support",
        "status": "pass",
        "metrics": {"title": raw["title"], "rows": raw["rows"]},
        "takeaway": raw["finding"],
    }


if __name__ == "__main__":
    print(json.dumps(simulate(), indent=2))
