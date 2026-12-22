#!/usr/bin/env python3
"""Zero-dependency CLI & latency benchmark runner for the Auralis OS Platform API.

Built directly on packages/auralis-sdk/python/auralis_sdk/client.py using only
the Python standard library (argparse, contextlib, json, math, statistics, time,
tempfile, urllib.parse). Supports both remote HTTP targets (--base-url) and an
offline in-memory --local mode backed by FastAPI TestClient + temp SQLite DB.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import math
import os
import statistics
import sys
import tempfile
import time
import urllib.parse
from collections.abc import Iterator, Sequence
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
PYTHON_SDK_ROOT = REPO_ROOT / "packages" / "auralis-sdk" / "python"

if str(PYTHON_SDK_ROOT) not in sys.path:
    sys.path.insert(0, str(PYTHON_SDK_ROOT))

from auralis_sdk.client import AuralisApiError, AuralisClient, TransportResponse  # noqa: E402

DEFAULT_BASE_URL = "http://127.0.0.1:8000"


def _percentile(sorted_values: list[float], pct: float) -> float:
    """Compute an interpolated percentile (0..100) from a pre-sorted list."""
    if not sorted_values:
        return 0.0
    if len(sorted_values) == 1:
        return round(sorted_values[0], 3)
    rank = (pct / 100.0) * (len(sorted_values) - 1)
    lo = int(math.floor(rank))
    hi = int(math.ceil(rank))
    frac = rank - lo
    val = sorted_values[lo] * (1.0 - frac) + sorted_values[hi] * frac
    return round(val, 3)


def _summarize_latencies(latencies_ms: list[float]) -> dict[str, float]:
    """Return min/mean/p50/p95/p99/max latency summary in milliseconds."""
    if not latencies_ms:
        return {
            "min_ms": 0.0,
            "mean_ms": 0.0,
            "p50_ms": 0.0,
            "p95_ms": 0.0,
            "p99_ms": 0.0,
            "max_ms": 0.0,
        }
    ordered = sorted(latencies_ms)
    return {
        "min_ms": round(ordered[0], 3),
        "mean_ms": round(statistics.fmean(ordered), 3),
        "p50_ms": _percentile(ordered, 50.0),
        "p95_ms": _percentile(ordered, 95.0),
        "p99_ms": _percentile(ordered, 99.0),
        "max_ms": round(ordered[-1], 3),
    }


def _make_testclient_transport(test_client: Any):
    """Adapt FastAPI TestClient to AuralisClient's transport callable interface."""

    def _transport(
        method: str,
        url: str,
        headers: dict[str, str],
        body: bytes | None,
        timeout: float,
    ) -> TransportResponse:
        del timeout
        parsed = urllib.parse.urlsplit(url)
        target = parsed.path or "/"
        if parsed.query:
            target = f"{target}?{parsed.query}"
        resp = test_client.request(method, target, headers=headers, content=body)
        return TransportResponse(
            status=resp.status_code,
            headers=dict(resp.headers.items()),
            body=resp.content,
            reason=resp.reason_phrase,
        )

    return _transport


@contextlib.contextmanager
def open_client(
    *,
    base_url: str = DEFAULT_BASE_URL,
    api_key: str | None = None,
    local: bool = False,
    timeout: float = 30.0,
) -> Iterator[AuralisClient]:
    """Yield an AuralisClient configured for either remote HTTP or offline --local mode."""
    if not local:
        yield AuralisClient(base_url=base_url, api_key=api_key, timeout=timeout)
        return

    extra_paths = (
        REPO_ROOT / "services" / "api-bff",
        REPO_ROOT / "packages" / "audio-schemas" / "python",
        REPO_ROOT / "packages" / "eval-sdk" / "python",
    )
    for path in extra_paths:
        path_str = str(path)
        if path_str not in sys.path:
            sys.path.insert(0, path_str)

    from fastapi.testclient import TestClient

    from app.config import AuralisSettings
    from app.main import create_app

    with tempfile.TemporaryDirectory(prefix="auralis-cli-local-") as tmpdir:
        db_path = Path(tmpdir) / "auralis_local.db"
        settings = AuralisSettings(
            env="local_cli",
            db_path=db_path,
            api_key=api_key or "",
            rate_limit_rpm=0,
        )
        app = create_app(settings=settings)
        with TestClient(app) as test_client:
            transport = _make_testclient_transport(test_client)
            yield AuralisClient(
                base_url="http://local.auralis",
                api_key=api_key,
                timeout=timeout,
                transport=transport,
            )


def _cmd_health(client: AuralisClient, args: argparse.Namespace) -> tuple[int, dict[str, Any]]:
    health = client.healthz()
    ready = client.readyz()
    ok = health.get("status") == "ok" and ready.get("status") == "ready"
    payload = {
        "command": "health",
        "mode": "local" if args.local else "remote",
        "base_url": client.base_url,
        "ok": ok,
        "healthz": health,
        "readyz": ready,
    }
    return (0 if ok else 1), payload


def _cmd_evals(client: AuralisClient, args: argparse.Namespace) -> tuple[int, dict[str, Any]]:
    report = client.run_evals()
    passed = int(report.get("passed_gates", 0))
    total = int(report.get("total_gates", 0))
    overall = str(report.get("overall_status", "FAIL"))
    summary = f"{passed}/{total} {overall}"
    payload = {
        "command": "evals",
        "mode": "local" if args.local else "remote",
        "summary": summary,
        "overall_status": overall,
        "passed_gates": passed,
        "total_gates": total,
        "sha256_digest": report.get("sha256_digest"),
        "report_id": report.get("report_id"),
        "generated_at": report.get("generated_at"),
        "gates": report.get("gates", []),
    }
    return (0 if overall == "PASS" and passed == total and total > 0 else 1), payload


def _cmd_hear_stress(client: AuralisClient, args: argparse.Namespace) -> tuple[int, dict[str, Any]]:
    result = client.stress_hear_wav(
        {
            "use_sample": True,
            "reverb_rt60_s": args.rt60,
            "packet_loss_pct": args.packet_loss,
            "noise_snr_db": args.noise_snr,
            "phone_codec": args.phone_codec,
        }
    )
    payload = {
        "command": "hear-stress",
        "mode": "local" if args.local else "remote",
        "reverb_rt60_s": result.get("reverb_rt60_s"),
        "packet_loss_pct": result.get("packet_loss_pct"),
        "noise_snr_db": result.get("noise_snr_db"),
        "phone_codec": result.get("phone_codec"),
        "estimated_snr_drop_db": result.get("estimated_snr_drop_db"),
        "dropped_frames": result.get("dropped_frames"),
        "total_frames": result.get("total_frames"),
        "takeaway": result.get("takeaway"),
        "original_wav_b64_len": len(result.get("original_wav_b64") or ""),
        "stressed_wav_b64_len": len(result.get("stressed_wav_b64") or ""),
    }
    return 0, payload


def _cmd_shield_verify(client: AuralisClient, args: argparse.Namespace) -> tuple[int, dict[str, Any]]:
    result = client.verify_shield_audio(
        {
            "channel_profile": args.channel,
            "calibration_mode": args.mode,
        }
    )
    payload = {
        "command": "shield-verify",
        "mode": "local" if args.local else "remote",
        **result,
    }
    return 0, payload


def _cmd_bench(client: AuralisClient, args: argparse.Namespace) -> tuple[int, dict[str, Any]]:
    total_requests = int(args.requests)
    if total_requests <= 0:
        raise ValueError("--requests must be a positive integer")

    operations: list[tuple[str, Any]] = [
        ("GET /healthz", lambda: client.healthz()),
        (
            "POST /api/v1/hear/process-frame",
            lambda: client.process_hear_frame(
                {
                    "window_ms": 25,
                    "input_snr_db": 3.0,
                    "beam_azimuth_deg": 0.0,
                    "target_azimuth_deg": 0.0,
                    "spectral_gate_strength": 0.8,
                    "wearable_mode": True,
                }
            ),
        ),
        (
            "POST /api/v1/shield/verify",
            lambda: client.verify_shield_audio(
                {
                    "channel_profile": "telephony_g711_8k",
                    "calibration_mode": "channel_calibrated",
                }
            ),
        ),
    ]

    all_latencies_ms: list[float] = []
    per_endpoint_latencies: dict[str, list[float]] = {name: [] for name, _ in operations}
    per_endpoint_errors: dict[str, int] = {name: 0 for name, _ in operations}
    error_details: list[dict[str, Any]] = []

    wall_start = time.perf_counter()
    for idx in range(total_requests):
        op_name, fn = operations[idx % len(operations)]
        t0 = time.perf_counter()
        try:
            fn()
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            all_latencies_ms.append(elapsed_ms)
            per_endpoint_latencies[op_name].append(elapsed_ms)
        except Exception as exc:  # noqa: BLE001
            per_endpoint_errors[op_name] += 1
            error_details.append({"index": idx, "endpoint": op_name, "error": str(exc)})
    wall_elapsed_s = max(time.perf_counter() - wall_start, 1e-9)

    total_errors = len(error_details)
    overall_stats = _summarize_latencies(all_latencies_ms)
    rps = round(total_requests / wall_elapsed_s, 2)

    per_endpoint = {
        name: {
            "count": len(lat_list) + per_endpoint_errors[name],
            "errors": per_endpoint_errors[name],
            **_summarize_latencies(lat_list),
        }
        for name, lat_list in per_endpoint_latencies.items()
    }

    payload: dict[str, Any] = {
        "command": "bench",
        "mode": "local" if args.local else "remote",
        "base_url": client.base_url,
        "requests": total_requests,
        "succeeded": len(all_latencies_ms),
        "errors": total_errors,
        "elapsed_s": round(wall_elapsed_s, 4),
        "rps": rps,
        **overall_stats,
        "per_endpoint": per_endpoint,
    }
    if error_details:
        payload["error_samples"] = error_details[:5]

    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        payload["receipt_path"] = str(out_path)

    return (0 if total_errors == 0 else 1), payload


def _build_common_parser(*, suppress_defaults: bool = False) -> argparse.ArgumentParser:
    """Shared connection flags accepted both before and after the subcommand."""
    parent = argparse.ArgumentParser(add_help=False)
    default_url = argparse.SUPPRESS if suppress_defaults else os.environ.get("AURALIS_BASE_URL", DEFAULT_BASE_URL)
    default_key = argparse.SUPPRESS if suppress_defaults else os.environ.get("AURALIS_API_KEY")
    default_local = argparse.SUPPRESS if suppress_defaults else False
    default_timeout = argparse.SUPPRESS if suppress_defaults else 30.0

    parent.add_argument(
        "--base-url",
        default=default_url,
        help=f"Base URL of the Auralis OS API (default: {DEFAULT_BASE_URL})",
    )
    parent.add_argument(
        "--api-key",
        default=default_key,
        help="Optional X-API-Key header value (or set AURALIS_API_KEY)",
    )
    parent.add_argument(
        "--local",
        action="store_true",
        default=default_local,
        help="Run offline against an in-memory FastAPI TestClient + temp SQLite DB",
    )
    parent.add_argument(
        "--timeout",
        type=float,
        default=default_timeout,
        help="HTTP request timeout in seconds (default: 30.0)",
    )
    return parent


def build_parser() -> argparse.ArgumentParser:
    top_common = _build_common_parser(suppress_defaults=False)
    sub_common = _build_common_parser(suppress_defaults=True)

    parser = argparse.ArgumentParser(
        prog="auralis_cli",
        description="Zero-dependency CLI & latency benchmark runner for Auralis OS.",
        parents=[top_common],
    )
    subparsers = parser.add_subparsers(dest="subcommand", required=True)

    p_health = subparsers.add_parser(
        "health",
        parents=[sub_common],
        help="Check /healthz and /readyz and print JSON summary.",
    )
    p_health.set_defaults(handler=_cmd_health)

    p_evals = subparsers.add_parser(
        "evals",
        parents=[sub_common],
        help="Run all 8 release-blocking eval gates and print pass summary + SHA-256 receipt.",
    )
    p_evals.set_defaults(handler=_cmd_evals)

    p_hear = subparsers.add_parser(
        "hear-stress",
        parents=[sub_common],
        help="Run adversarial acoustic stress on the built-in sample WAV.",
    )
    p_hear.add_argument("--rt60", type=float, default=0.6, help="Room reverb RT60 in seconds (default: 0.6)")
    p_hear.add_argument(
        "--packet-loss",
        type=float,
        default=10.0,
        help="20 ms frame packet-loss percentage (default: 10.0)",
    )
    p_hear.add_argument(
        "--noise-snr",
        type=float,
        default=3.0,
        help="Broadband noise target SNR in dB (default: 3.0)",
    )
    p_hear.add_argument(
        "--phone-codec",
        action="store_true",
        default=False,
        help="Apply 8 kHz G.711 mu-law telephony codec degradation",
    )
    p_hear.set_defaults(handler=_cmd_hear_stress)

    p_shield = subparsers.add_parser(
        "shield-verify",
        parents=[sub_common],
        help="Run channel-calibrated anti-spoof verification.",
    )
    p_shield.add_argument(
        "--channel",
        default="telephony_g711_8k",
        choices=("clean_pcm", "voip_opus_16k", "telephony_g711_8k", "room_reverb"),
        help="Channel profile (default: telephony_g711_8k)",
    )
    p_shield.add_argument(
        "--mode",
        default="channel_calibrated",
        choices=("uncalibrated_clean_threshold", "channel_calibrated"),
        help="Calibration mode (default: channel_calibrated)",
    )
    p_shield.set_defaults(handler=_cmd_shield_verify)

    p_bench = subparsers.add_parser(
        "bench",
        parents=[sub_common],
        help="Run N requests across /healthz, /api/v1/hear/process-frame, and /api/v1/shield/verify.",
    )
    p_bench.add_argument(
        "--requests",
        type=int,
        default=40,
        help="Total number of requests to execute across the 3 endpoints (default: 40)",
    )
    p_bench.add_argument(
        "--out",
        default=None,
        help="Optional file path to write the benchmark JSON receipt",
    )
    p_bench.set_defaults(handler=_cmd_bench)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        with open_client(
            base_url=args.base_url,
            api_key=args.api_key,
            local=bool(args.local),
            timeout=float(args.timeout),
        ) as client:
            exit_code, payload = args.handler(client, args)
    except AuralisApiError as exc:
        err_payload = {
            "command": args.subcommand,
            "error": str(exc),
            "status": exc.status,
            "detail": exc.detail,
            "path": exc.path,
            "request_id": exc.request_id,
        }
        print(json.dumps(err_payload, indent=2), file=sys.stderr)
        return 1
    except Exception as exc:  # noqa: BLE001
        err_payload = {
            "command": getattr(args, "subcommand", None),
            "error": str(exc),
        }
        print(json.dumps(err_payload, indent=2), file=sys.stderr)
        return 1

    print(json.dumps(payload, indent=2))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
