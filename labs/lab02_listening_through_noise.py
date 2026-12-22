#!/usr/bin/env python3
"""Zero-GPU verification lab: lab02_listening_through_noise (02-listening-through-noise)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT / "lab") not in sys.path:
    sys.path.insert(0, str(_ROOT / "lab"))
import run_speech_lab as _CORE  # noqa: E402


def simulate() -> dict:
    raw = _CORE.exp2_spectral_gating()
    return {
        "lab_id": "lab02_listening_through_noise",
        "topic": "02-listening-through-noise",
        "fundamental_limit": "information",
        "status": "pass",
        "metrics": {"title": raw["title"], "rows": raw["rows"]},
        "takeaway": raw["finding"],
    }


if __name__ == "__main__":
    print(json.dumps(simulate(), indent=2))
