"""Local SQLite persistence for Auralis OS control plane (consent, evals, care, sessions)."""

from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path
from typing import Any

DEFAULT_DB_PATH = Path(__file__).resolve().parents[1] / "auralis_local.db"


class AuralisStore:
    def __init__(self, db_path: str | Path | None = None) -> None:
        resolved = db_path or os.environ.get("AURALIS_DB_PATH") or DEFAULT_DB_PATH
        self.db_path = str(resolved)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def ping(self) -> bool:
        with self._connect() as conn:
            row = conn.execute("SELECT 1 AS ok").fetchone()
        return bool(row and row["ok"] == 1)


    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS consent_grants (
                    grant_id TEXT PRIMARY KEY,
                    speaker_id TEXT NOT NULL,
                    speaker_label TEXT NOT NULL,
                    allowed_products_json TEXT NOT NULL,
                    scope TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    expires_at TEXT NOT NULL,
                    revoked_at TEXT,
                    sha256_signature TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS eval_runs (
                    report_id TEXT PRIMARY KEY,
                    generated_at TEXT NOT NULL,
                    overall_status TEXT NOT NULL,
                    passed_gates INTEGER NOT NULL,
                    total_gates INTEGER NOT NULL,
                    sha256_digest TEXT NOT NULL,
                    payload_json TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS care_profiles (
                    profile_id TEXT PRIMARY KEY,
                    speaker_id TEXT NOT NULL,
                    display_name TEXT NOT NULL,
                    speech_group TEXT NOT NULL,
                    consent_grant_id TEXT NOT NULL,
                    pause_tolerance_ms INTEGER NOT NULL,
                    adapter_status TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS care_checkins (
                    checkin_id TEXT PRIMARY KEY,
                    profile_id TEXT NOT NULL,
                    recorded_at TEXT NOT NULL,
                    speaking_rate_wpm REAL NOT NULL,
                    pause_ratio REAL NOT NULL,
                    harmonic_noise_ratio_db REAL NOT NULL,
                    recording_snr_db REAL NOT NULL,
                    within_person_drift_z REAL NOT NULL
                );

                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    product_id TEXT NOT NULL,
                    config_json TEXT NOT NULL,
                    tokens_per_minute INTEGER NOT NULL,
                    consent_verified INTEGER NOT NULL
                );
                """
            )

    def insert_consent(self, rec: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO consent_grants
                (grant_id, speaker_id, speaker_label, allowed_products_json, scope, status,
                 created_at, expires_at, revoked_at, sha256_signature)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rec["grant_id"],
                    rec["speaker_id"],
                    rec["speaker_label"],
                    json.dumps(rec["allowed_products"]),
                    rec["scope"],
                    rec["status"],
                    rec["created_at"],
                    rec["expires_at"],
                    rec.get("revoked_at"),
                    rec["sha256_signature"],
                ),
            )

    def list_consents(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM consent_grants ORDER BY created_at DESC"
            ).fetchall()
        return [self._row_to_consent(r) for r in rows]

    def get_consent(self, grant_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM consent_grants WHERE grant_id = ?", (grant_id,)
            ).fetchone()
        return self._row_to_consent(row) if row else None

    def revoke_consent(self, grant_id: str, revoked_at: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE consent_grants SET status = 'revoked', revoked_at = ? WHERE grant_id = ?",
                (revoked_at, grant_id),
            )
        return self.get_consent(grant_id)

    @staticmethod
    def _row_to_consent(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "grant_id": row["grant_id"],
            "speaker_id": row["speaker_id"],
            "speaker_label": row["speaker_label"],
            "allowed_products": json.loads(row["allowed_products_json"]),
            "scope": row["scope"],
            "status": row["status"],
            "created_at": row["created_at"],
            "expires_at": row["expires_at"],
            "revoked_at": row["revoked_at"],
            "sha256_signature": row["sha256_signature"],
        }

    def save_eval_report(self, report: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO eval_runs
                (report_id, generated_at, overall_status, passed_gates, total_gates, sha256_digest, payload_json)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    report["report_id"],
                    report["generated_at"],
                    report["overall_status"],
                    report["passed_gates"],
                    report["total_gates"],
                    report["sha256_digest"],
                    json.dumps(report),
                ),
            )

    def get_latest_eval_report(self) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT payload_json FROM eval_runs ORDER BY generated_at DESC LIMIT 1"
            ).fetchone()
        return json.loads(row["payload_json"]) if row else None

    def save_session(self, rec: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sessions
                (session_id, created_at, product_id, config_json, tokens_per_minute, consent_verified)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    rec["session_id"],
                    rec["created_at"],
                    rec["config"]["product_id"],
                    json.dumps(rec["config"]),
                    rec["tokens_per_minute"],
                    1 if rec["consent_verified"] else 0,
                ),
            )

    def get_session(self, session_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sessions WHERE session_id = ?", (session_id,)
            ).fetchone()
        if not row:
            return None
        return {
            "session_id": row["session_id"],
            "created_at": row["created_at"],
            "mode": "deterministic_zero_gpu",
            "config": json.loads(row["config_json"]),
            "tokens_per_minute": row["tokens_per_minute"],
            "consent_verified": bool(row["consent_verified"]),
        }

    def save_care_profile(self, rec: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO care_profiles
                (profile_id, speaker_id, display_name, speech_group, consent_grant_id,
                 pause_tolerance_ms, adapter_status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rec["profile_id"],
                    rec["speaker_id"],
                    rec["display_name"],
                    rec["speech_group"],
                    rec["consent_grant_id"],
                    rec["pause_tolerance_ms"],
                    rec["adapter_status"],
                    rec["created_at"],
                ),
            )

    def get_care_profile(self, profile_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM care_profiles WHERE profile_id = ?", (profile_id,)
            ).fetchone()
        return dict(row) if row else None

    def list_care_profiles(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM care_profiles ORDER BY created_at DESC"
            ).fetchall()
        return [dict(r) for r in rows]

    def save_care_checkin(self, rec: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO care_checkins
                (checkin_id, profile_id, recorded_at, speaking_rate_wpm, pause_ratio,
                 harmonic_noise_ratio_db, recording_snr_db, within_person_drift_z)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rec["checkin_id"],
                    rec["profile_id"],
                    rec["recorded_at"],
                    rec["speaking_rate_wpm"],
                    rec["pause_ratio"],
                    rec["harmonic_noise_ratio_db"],
                    rec["recording_snr_db"],
                    rec["within_person_drift_z"],
                ),
            )

    def list_care_checkins(self, profile_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM care_checkins WHERE profile_id = ? ORDER BY recorded_at ASC",
                (profile_id,),
            ).fetchall()
        return [dict(r) for r in rows]
