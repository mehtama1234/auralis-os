#!/usr/bin/env python3
"""Zero-GPU verification lab: lab08_evidence_safety_deployment (08-evidence-safety-deployment)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT / "lab") not in sys.path:
    sys.path.insert(0, str(_ROOT / "lab"))
import run_speech_lab as _CORE  # noqa: E402


def simulate() -> dict:
    raw = _CORE.exp8_spoof_eer()
    return {
        "lab_id": "lab08_evidence_safety_deployment",
        "topic": "08-evidence-safety-deployment",
        "fundamental_limit": "incentive_or_proxy_gap",
        "status": "pass",
        "metrics": {"title": raw["title"], "rows": raw["rows"]},
        "takeaway": raw["finding"],
    }


if __name__ == "__main__":
    print(json.dumps(simulate(), indent=2))
