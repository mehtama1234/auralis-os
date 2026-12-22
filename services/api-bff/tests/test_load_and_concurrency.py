"""Concurrency, OpenAPI contract, WebSocket observability, and CORS stress suite for Auralis OS."""

from __future__ import annotations

import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

SERVICE_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = SERVICE_ROOT.parents[1]
if str(SERVICE_ROOT) not in sys.path:
    sys.path.insert(0, str(SERVICE_ROOT))

from app.main import create_app  # noqa: E402

EXPECTED_ROUTER_TAGS = frozenset({"platform", "duplex", "hear", "care", "bridge", "shield"})
HTTP_METHODS = frozenset({"get", "post", "put", "patch", "delete", "options", "head", "trace"})


def _collect_refs(node: Any) -> set[str]:
    """Recursively collect all JSON Schema $ref targets inside an OpenAPI subtree."""
    refs: set[str] = set()
    if isinstance(node, dict):
        ref = node.get("$ref")
        if isinstance(ref, str):
            refs.add(ref)
        for value in node.values():
            refs.update(_collect_refs(value))
    elif isinstance(node, list):
        for item in node:
            refs.update(_collect_refs(item))
    return refs


def test_openapi_contract_tags_schemas_and_exported_snapshot(tmp_path: Path) -> None:
    """Verify OpenAPI 3.1 exposes all 6 modular router tags, complete operation schemas, and matches docs/openapi.json."""
    app = create_app(db_path=tmp_path / "openapi.db")
    schema = app.openapi()

    assert str(schema.get("openapi", "")).startswith("3.1.")
    paths = schema.get("paths", {})
    assert len(paths) >= 20

    component_schemas = schema.get("components", {}).get("schemas", {})
    observed_tags: set[str] = set()
    operation_count = 0

    for path, path_item in paths.items():
        assert isinstance(path_item, dict), f"Invalid path item for {path}"
        for method, operation in path_item.items():
            if method.lower() not in HTTP_METHODS:
                continue
            operation_count += 1
            assert operation.get("operationId"), f"Missing operationId on {method.upper()} {path}"
            responses = operation.get("responses", {})
            assert responses, f"Missing responses schema on {method.upper()} {path}"
            tags = operation.get("tags", [])
            assert tags, f"Missing router tag on {method.upper()} {path}"
            observed_tags.update(tags)

            # Verify every $ref in the operation resolves to components.schemas
            for ref in _collect_refs(operation):
                assert ref.startswith("#/components/schemas/"), f"Unexpected $ref {ref}"
                ref_name = ref.removeprefix("#/components/schemas/")
                assert ref_name in component_schemas, (
                    f"Missing component schema {ref_name!r} referenced by {method.upper()} {path}"
                )

    assert EXPECTED_ROUTER_TAGS.issubset(observed_tags), (
        f"Missing expected router tags: {EXPECTED_ROUTER_TAGS - observed_tags}"
    )
    assert operation_count >= 24

    # Verify exported docs/openapi.json is deterministically synchronized with live schema
    exported_path = REPO_ROOT / "docs" / "openapi.json"
    assert exported_path.exists(), "docs/openapi.json must exist (run `make export-openapi`)"
    exported_text = exported_path.read_text(encoding="utf-8")
    canonical_live = json.dumps(schema, sort_keys=True, indent=2) + "\n"
    assert exported_text == canonical_live, (
        "docs/openapi.json is out of sync with live FastAPI schema; run `make export-openapi`"
    )


def test_concurrent_http_burst_unique_request_ids_and_metrics(tmp_path: Path) -> None:
    """Verify 24 concurrent HTTP requests across 3 endpoints return 100% 200 OK with unique X-Request-IDs and accurate /metrics."""
    app = create_app(db_path=tmp_path / "burst.db")

    work_items: list[tuple[str, str, dict[str, Any] | None]] = []
    for _ in range(8):
        work_items.append(("GET", "/api/v1/platform/overview", None))
        work_items.append(
            ("POST", "/api/v1/hear/process-frame", {"window_ms": 25, "input_snr_db": 0.0})
        )
        work_items.append(
            (
                "POST",
                "/api/v1/shield/verify",
                {
                    "channel_profile": "telephony_g711_8k",
                    "calibration_mode": "channel_calibrated",
                },
            )
        )

    assert len(work_items) == 24

    with TestClient(app) as client:

        def _dispatch(item: tuple[str, str, dict[str, Any] | None]) -> tuple[int, str, str]:
            method, path, payload = item
            if method == "GET":
                res = client.get(path)
            else:
                res = client.post(path, json=payload)
            return res.status_code, res.headers.get("x-request-id", ""), path

        with ThreadPoolExecutor(max_workers=12) as pool:
            results = list(pool.map(_dispatch, work_items))

        assert len(results) == 24
        statuses = [status for status, _, _ in results]
        request_ids = [req_id for _, req_id, _ in results]

        assert all(code == 200 for code in statuses), f"Non-200 responses observed: {statuses}"
        assert all(len(rid) >= 8 for rid in request_ids)
        assert len(set(request_ids)) == len(work_items), "Duplicate X-Request-ID detected under concurrency"

        metrics_res = client.get("/metrics")
        assert metrics_res.status_code == 200
        metrics_text = metrics_res.text

        expected_counters = (
            'auralis_http_requests_total{method="GET",path="/api/v1/platform/overview",status="200"} 8',
            'auralis_http_requests_total{method="POST",path="/api/v1/hear/process-frame",status="200"} 8',
            'auralis_http_requests_total{method="POST",path="/api/v1/shield/verify",status="200"} 8',
        )
        for expected_line in expected_counters:
            assert expected_line in metrics_text, (
                f"Expected counter line missing in /metrics:\n{expected_line}\n\nActual:\n{metrics_text}"
            )


def _extract_active_ws_gauge(metrics_text: str) -> int:
    match = re.search(r"^auralis_active_ws_sessions\s+(\d+)$", metrics_text, flags=re.MULTILINE)
    assert match is not None, f"auralis_active_ws_sessions gauge missing from /metrics:\n{metrics_text}"
    return int(match.group(1))


def test_websocket_active_sessions_gauge_lifecycle(tmp_path: Path) -> None:
    """Verify active_ws_sessions gauge increments to >= 1 (and 2 concurrently) while connected and returns to 0 after disconnect."""
    app = create_app(db_path=tmp_path / "ws_gauge.db")

    with TestClient(app) as client:
        assert _extract_active_ws_gauge(client.get("/metrics").text) == 0

        s1 = client.post("/api/v1/sessions", json={"product_id": "duplex"}).json()["session_id"]
        s2 = client.post("/api/v1/sessions", json={"product_id": "duplex"}).json()["session_id"]

        with client.websocket_connect(f"/ws/v1/audio/{s1}") as ws1:
            ws1.send_bytes(b"\x00\x01" * 320)
            evt1 = ws1.receive_json()
            assert evt1["state"] == "user_speaking"
            assert _extract_active_ws_gauge(client.get("/metrics").text) >= 1
            assert _extract_active_ws_gauge(client.get("/metrics").text) == 1

            with client.websocket_connect(f"/ws/v1/audio/{s2}") as ws2:
                ws2.send_bytes(b"\x00\x01" * 320)
                evt2 = ws2.receive_json()
                assert evt2["state"] == "user_speaking"
                assert _extract_active_ws_gauge(client.get("/metrics").text) == 2

            assert _extract_active_ws_gauge(client.get("/metrics").text) == 1

        assert _extract_active_ws_gauge(client.get("/metrics").text) == 0


def test_custom_cors_origins_env_allowlist(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Verify AURALIS_CORS_ORIGINS custom origin allowlist configures CORS headers cleanly."""
    allowed_origin = "https://studio.auralis.ai"
    second_allowed = "https://ops.auralis.ai"
    disallowed_origin = "https://untrusted.example.com"

    monkeypatch.setenv("AURALIS_CORS_ORIGINS", f"{allowed_origin}, {second_allowed}")
    app = create_app(db_path=tmp_path / "cors.db")

    with TestClient(app) as client:
        # Allowed origin on standard GET
        res_ok = client.get("/healthz", headers={"Origin": allowed_origin})
        assert res_ok.status_code == 200
        assert res_ok.headers.get("access-control-allow-origin") == allowed_origin

        # Second allowed origin on CORS preflight OPTIONS
        preflight_ok = client.options(
            "/api/v1/platform/overview",
            headers={
                "Origin": second_allowed,
                "Access-Control-Request-Method": "GET",
            },
        )
        assert preflight_ok.status_code == 200
        assert preflight_ok.headers.get("access-control-allow-origin") == second_allowed

        # Disallowed origin must not receive access-control-allow-origin
        res_denied = client.get("/healthz", headers={"Origin": disallowed_origin})
        assert res_denied.status_code == 200
        assert "access-control-allow-origin" not in res_denied.headers

        preflight_denied = client.options(
            "/api/v1/platform/overview",
            headers={
                "Origin": disallowed_origin,
                "Access-Control-Request-Method": "GET",
            },
        )
        assert preflight_denied.status_code == 400
        assert "access-control-allow-origin" not in preflight_denied.headers
