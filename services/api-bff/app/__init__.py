"""Auralis OS FastAPI Backend-for-Frontend & Real-Time Audio Gateway."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
for _pkg_path in (
    REPO_ROOT / "packages" / "audio-schemas" / "python",
    REPO_ROOT / "packages" / "eval-sdk",
):
    if str(_pkg_path) not in sys.path:
        sys.path.insert(0, str(_pkg_path))

