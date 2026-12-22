"""Tests for packages/eval-sdk wrapping labs/lab01..08."""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "packages" / "eval-sdk"))

from auralis_eval import run_all_gates  # noqa: E402


def test_run_all_gates_passes_all_8_labs():
    report = run_all_gates(REPO_ROOT)
    assert report.total_gates == 8
    assert report.passed_gates == 8
    assert report.overall_status == "PASS"
    assert report.mode == "deterministic_zero_gpu"
    assert len(report.sha256_digest) == 64

    lab_ids = [g.lab_id for g in report.gates]
    assert lab_ids[0] == "lab01_sound_bodies_rooms"
    assert lab_ids[-1] == "lab08_evidence_safety_deployment"


def test_run_all_gates_is_deterministic():
    r1 = run_all_gates(REPO_ROOT)
    r2 = run_all_gates(REPO_ROOT)
    assert r1.sha256_digest == r2.sha256_digest
