#!/usr/bin/env python3
"""Zero-GPU verification lab: lab05_creating_controllable_speech (05-creating-controllable-speech)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT / "lab") not in sys.path:
    sys.path.insert(0, str(_ROOT / "lab"))
import run_speech_lab as _CORE  # noqa: E402


def simulate() -> dict:
    raw = _CORE.exp5_codec_budget()
    return {
        "lab_id": "lab05_creating_controllable_speech",
        "topic": "05-creating-controllable-speech",
        "fundamental_limit": "waiting_or_movement",
        "status": "pass",
        "metrics": {"title": raw["title"], "rows": raw["rows"]},
        "takeaway": raw["finding"],
    }


if __name__ == "__main__":
    print(json.dumps(simulate(), indent=2))
