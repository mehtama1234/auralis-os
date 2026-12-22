#!/usr/bin/env python3
"""Zero-GPU verification lab: lab04_meaning_and_turn_taking (04-meaning-and-turn-taking)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT / "lab") not in sys.path:
    sys.path.insert(0, str(_ROOT / "lab"))
import run_speech_lab as _CORE  # noqa: E402


def simulate() -> dict:
    raw = _CORE.exp4_turn_taking()
    return {
        "lab_id": "lab04_meaning_and_turn_taking",
        "topic": "04-meaning-and-turn-taking",
        "fundamental_limit": "feedback_or_delay",
        "status": "pass",
        "metrics": {"title": raw["title"], "rows": raw["rows"]},
        "takeaway": raw["finding"],
    }


if __name__ == "__main__":
    print(json.dumps(simulate(), indent=2))
