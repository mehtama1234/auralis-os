"""End-to-end offline (--local) tests for packages/auralis-cli/auralis_cli.py."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

CLI_PATH = Path(__file__).resolve().parents[1] / "auralis_cli.py"
CLI_DIR = CLI_PATH.parent

if str(CLI_DIR) not in sys.path:
    sys.path.insert(0, str(CLI_DIR))

import auralis_cli  # noqa: E402


def _run_cli_inproc(args: list[str], capsys) -> tuple[int, dict]:
    code = auralis_cli.main(args)
    captured = capsys.readouterr()
    assert captured.err == "", f"Unexpected stderr: {captured.err}"
    payload = json.loads(captured.out)
    return code, payload


def test_cli_health_local(capsys) -> None:
    code, data = _run_cli_inproc(["--local", "health"], capsys)
    assert code == 0
    assert data["command"] == "health"
    assert data["mode"] == "local"
    assert data["ok"] is True
    assert data["healthz"]["status"] == "ok"
    assert data["healthz"]["platform"] == "Auralis OS"
    assert data["readyz"]["status"] == "ready"
    assert data["readyz"]["store_ok"] is True


def test_cli_evals_local(capsys) -> None:
    code, data = _run_cli_inproc(["evals", "--local"], capsys)
    assert code == 0
    assert data["command"] == "evals"
    assert data["summary"] == "8/8 PASS"
    assert data["passed_gates"] == 8
    assert data["total_gates"] == 8
    assert data["overall_status"] == "PASS"
    assert isinstance(data["sha256_digest"], str) and len(data["sha256_digest"]) == 64
    assert len(data["gates"]) == 8


def test_cli_hear_stress_local(capsys) -> None:
    code, data = _run_cli_inproc(
        [
            "hear-stress",
            "--local",
            "--rt60",
            "0.6",
            "--packet-loss",
            "10.0",
            "--noise-snr",
            "3.0",
            "--phone-codec",
        ],
        capsys,
    )
    assert code == 0
    assert data["command"] == "hear-stress"
    assert data["reverb_rt60_s"] == 0.6
    assert data["packet_loss_pct"] == 10.0
    assert data["noise_snr_db"] == 3.0
    assert data["phone_codec"] is True
    assert data["estimated_snr_drop_db"] > 0.0
    assert data["dropped_frames"] > 0
    assert data["total_frames"] > 0
    assert "takeaway" in data


def test_cli_shield_verify_local(capsys) -> None:
    code, data = _run_cli_inproc(
        [
            "shield-verify",
            "--local",
            "--channel",
            "telephony_g711_8k",
            "--mode",
            "channel_calibrated",
        ],
        capsys,
    )
    assert code == 0
    assert data["command"] == "shield-verify"
    assert data["channel_profile"] == "telephony_g711_8k"
    assert data["calibration_mode"] == "channel_calibrated"
    assert data["decision"] in ("allow", "challenge", "block")
    assert "effective_far_pct" in data
    assert "effective_frr_pct" in data


def test_cli_bench_local_and_receipt(tmp_path: Path, capsys) -> None:
    receipt_path = tmp_path / "bench_receipt.json"
    code, data = _run_cli_inproc(
        ["bench", "--local", "--requests", "15", "--out", str(receipt_path)],
        capsys,
    )
    assert code == 0
    assert data["command"] == "bench"
    assert data["mode"] == "local"
    assert data["requests"] == 15
    assert data["succeeded"] == 15
    assert data["errors"] == 0
    assert data["rps"] > 0
    assert 0.0 <= data["min_ms"] <= data["p50_ms"] <= data["p95_ms"] <= data["p99_ms"] <= data["max_ms"]
    assert set(data["per_endpoint"].keys()) == {
        "GET /healthz",
        "POST /api/v1/hear/process-frame",
        "POST /api/v1/shield/verify",
    }
    for ep_stats in data["per_endpoint"].values():
        assert ep_stats["count"] == 5
        assert ep_stats["errors"] == 0

    assert receipt_path.exists()
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    assert receipt["requests"] == 15
    assert receipt["errors"] == 0
    assert receipt["p95_ms"] == data["p95_ms"]


def test_cli_subprocess_entrypoint() -> None:
    proc = subprocess.run(
        [sys.executable, str(CLI_PATH), "--local", "health"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    payload = json.loads(proc.stdout)
    assert payload["ok"] is True
    assert payload["healthz"]["status"] == "ok"
