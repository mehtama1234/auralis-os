#!/usr/bin/env python3
"""Deterministic OpenAPI 3.1 contract exporter for Auralis OS API-BFF."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
API_BFF_ROOT = REPO_ROOT / "services" / "api-bff"
if str(API_BFF_ROOT) not in sys.path:
    sys.path.insert(0, str(API_BFF_ROOT))

from app.main import create_app  # noqa: E402

DEFAULT_OUTPUT = REPO_ROOT / "docs" / "openapi.json"
HTTP_METHODS = frozenset({"get", "post", "put", "patch", "delete", "options", "head", "trace"})


def build_openapi_schema() -> dict[str, Any]:
    """Build the canonical OpenAPI schema from the FastAPI app factory without touching repo DBs."""
    with tempfile.TemporaryDirectory(prefix="auralis_openapi_") as tmp_dir:
        app = create_app(db_path=Path(tmp_dir) / "openapi.db")
        return app.openapi()


def export_openapi(out_path: Path = DEFAULT_OUTPUT) -> tuple[int, int, str]:
    """Export canonical OpenAPI JSON and return (path_count, operation_count, sha256_hex)."""
    schema = build_openapi_schema()
    canonical_json = json.dumps(schema, sort_keys=True, indent=2) + "\n"
    payload = canonical_json.encode("utf-8")
    digest = hashlib.sha256(payload).hexdigest()

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(payload)

    paths = schema.get("paths", {})
    path_count = len(paths)
    operation_count = sum(
        1
        for path_item in paths.values()
        if isinstance(path_item, dict)
        for method in path_item
        if method.lower() in HTTP_METHODS
    )
    return path_count, operation_count, digest


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Export canonical OpenAPI 3.1 JSON schema for Auralis OS API-BFF."
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Destination path for canonical OpenAPI JSON (default: docs/openapi.json).",
    )
    args = parser.parse_args()

    path_count, operation_count, digest = export_openapi(args.out)
    print(
        f"Exported OpenAPI schema to {args.out} "
        f"(routes={path_count}, operations={operation_count}, sha256={digest})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
