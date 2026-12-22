"""Deterministic 8-gate fundamental-limit runner wrapping labs/lab01..08."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[3]
SCHEMAS_PATH = REPO_ROOT / "packages" / "audio-schemas" / "python"
if str(SCHEMAS_PATH) not in sys.path:
    sys.path.insert(0, str(SCHEMAS_PATH))

from auralis_schemas import EvalGateResult, EvalReport  # noqa: E402


def _load_lab_module(path: Path) -> Any:
    spec = importlib.util.spec_from_file_location(path.stem, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load lab module: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_all_gates(repo_root: Path | None = None) -> EvalReport:
    """Execute all 8 Zero-GPU labs in labs/lab01..08 and return a signed EvalReport."""
    root = repo_root or REPO_ROOT
    labs_dir = root / "labs"
    lab_files = sorted(labs_dir.glob("lab0[1-8]_*.py"))
    if len(lab_files) != 8:
        raise RuntimeError(f"Expected 8 lab files in {labs_dir}, found {len(lab_files)}")

    gates: list[EvalGateResult] = []
    for lf in lab_files:
        mod = _load_lab_module(lf)
        res = mod.simulate()
        passed = bool(
            res.get("lab_id")
            and res.get("fundamental_limit")
            and isinstance(res.get("metrics"), dict)
            and res.get("takeaway")
        )
        gates.append(
            EvalGateResult(
                lab_id=str(res["lab_id"]),
                topic=str(res["topic"]),
                fundamental_limit=str(res["fundamental_limit"]),
                status="PASS" if passed else "FAIL",
                metrics=dict(res["metrics"]),
                takeaway=str(res["takeaway"]),
            )
        )

    passed_count = sum(1 for g in gates if g.status == "PASS")
    canonical_payload = json.dumps(
        [g.model_dump() for g in gates], sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    digest = hashlib.sha256(canonical_payload).hexdigest()

    return EvalReport(
        report_id=f"eval_{uuid.uuid4().hex[:12]}",
        generated_at=datetime.now(timezone.utc).isoformat(),
        mode="deterministic_zero_gpu",
        domain_id="speech-conferences-2026",
        total_gates=len(gates),
        passed_gates=passed_count,
        overall_status="PASS" if passed_count == len(gates) else "FAIL",
        sha256_digest=digest,
        gates=gates,
    )
