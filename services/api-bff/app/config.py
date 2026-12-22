"""Typed runtime configuration for the Auralis OS API-BFF platform."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from .db import DEFAULT_DB_PATH


def _parse_cors_origins(raw: str | None) -> tuple[str, ...]:
    if not raw or not raw.strip():
        return ("*",)
    origins = tuple(item.strip() for item in raw.split(",") if item.strip())
    return origins or ("*",)


def _parse_non_negative_int(raw: str | None, default: int) -> int:
    if raw is None or not raw.strip():
        return default
    try:
        val = int(raw.strip())
        return val if val >= 0 else default
    except ValueError:
        return default


@dataclass(frozen=True)
class AuralisSettings:
    """Immutable settings loaded from environment variables or injected in tests."""

    env: str = "development"
    db_path: Path = DEFAULT_DB_PATH
    cors_origins: tuple[str, ...] = ("*",)
    api_key: str = ""
    rate_limit_rpm: int = 600
    max_wav_bytes: int = 10_485_760  # 10 MiB


def load_settings() -> AuralisSettings:
    """Load AuralisSettings from process environment variables."""
    raw_db = os.environ.get("AURALIS_DB_PATH", "").strip()
    db_path = Path(raw_db) if raw_db else DEFAULT_DB_PATH

    return AuralisSettings(
        env=os.environ.get("AURALIS_ENV", "development").strip() or "development",
        db_path=db_path,
        cors_origins=_parse_cors_origins(os.environ.get("AURALIS_CORS_ORIGINS")),
        api_key=os.environ.get("AURALIS_API_KEY", "").strip(),
        rate_limit_rpm=_parse_non_negative_int(
            os.environ.get("AURALIS_RATE_LIMIT_RPM"), default=600
        ),
        max_wav_bytes=_parse_non_negative_int(
            os.environ.get("AURALIS_MAX_WAV_BYTES"), default=10_485_760
        ),
    )
