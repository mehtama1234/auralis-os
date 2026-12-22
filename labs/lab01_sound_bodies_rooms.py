#!/usr/bin/env python3
"""Zero-GPU verification lab: lab01_sound_bodies_rooms (01-sound-bodies-rooms)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT / "lab") not in sys.path:
    sys.path.insert(0, str(_ROOT / "lab"))
import run_speech_lab as _CORE  # noqa: E402


def simulate() -> dict:
    raw = _CORE.exp1_time_frequency()
    return {
        "lab_id": "lab01_sound_bodies_rooms",
        "topic": "01-sound-bodies-rooms",
        "fundamental_limit": "information",
        "status": "pass",
        "metrics": {"title": raw["title"], "rows": raw["rows"]},
        "takeaway": raw["finding"],
    }


if __name__ == "__main__":
    print(json.dumps(simulate(), indent=2))
