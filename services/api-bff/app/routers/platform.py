"""Platform probes, Prometheus metrics, overview, provider status, and research traceability."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Response
from fastapi.responses import JSONResponse

from ..container import ServiceContainer, get_container
from ..engines.provider_adapter import resolve_provider_status
from ..engines.research_index import load_platform_overview, load_traceability_bundle
from ..observability import PROMETHEUS_CONTENT_TYPE

router = APIRouter(tags=["platform"])


@router.get("/healthz")
def healthz() -> dict[str, Any]:
    return {
        "status": "ok",
        "platform": "Auralis OS",
        "mode": "deterministic_zero_gpu",
    }


@router.get("/readyz")
def readyz(container: ServiceContainer = Depends(get_container)) -> Response:
    store_ok = False
    research_index_ok = False

    try:
        store_ok = container.store.ping()
    except Exception:
        store_ok = False

    try:
        overview = load_platform_overview()
        research_index_ok = bool(
            isinstance(overview, dict)
            and overview.get("products")
            and overview.get("research_counts")
        )
    except Exception:
        research_index_ok = False

    ready = store_ok and research_index_ok
    payload = {
        "status": "ready" if ready else "not_ready",
        "store_ok": store_ok,
        "research_index_ok": research_index_ok,
        "env": container.settings.env,
    }
    return JSONResponse(status_code=200 if ready else 503, content=payload)


@router.get("/metrics")
def metrics(container: ServiceContainer = Depends(get_container)) -> Response:
    return Response(
        content=container.metrics.render_prometheus(),
        media_type=PROMETHEUS_CONTENT_TYPE,
    )


@router.get("/api/v1/platform/overview")
def platform_overview() -> dict[str, Any]:
    return load_platform_overview()


@router.get("/api/v1/platform/providers")
def platform_providers() -> dict[str, Any]:
    return resolve_provider_status()


@router.get("/api/v1/research/traceability")
def research_traceability() -> dict[str, Any]:
    return load_traceability_bundle()
