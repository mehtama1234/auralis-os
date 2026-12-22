#!/usr/bin/env python3
"""Zero-GPU verification lab: lab07_multilingual_accents_data (07-multilingual-accents-data)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT / "lab") not in sys.path:
    sys.path.insert(0, str(_ROOT / "lab"))
import run_speech_lab as _CORE  # noqa: E402


def simulate() -> dict:
    raw = _CORE.exp7_pseudo_label_bias()
    return {
        "lab_id": "lab07_multilingual_accents_data",
        "topic": "07-multilingual-accents-data",
        "fundamental_limit": "sample_support",
        "status": "pass",
        "metrics": {"title": raw["title"], "rows": raw["rows"]},
        "takeaway": raw["finding"],
    }


if __name__ == "__main__":
    print(json.dumps(simulate(), indent=2))
