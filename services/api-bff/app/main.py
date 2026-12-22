"""Auralis OS Unified FastAPI Backend-for-Frontend & Real-Time WebSocket Audio Gateway."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import AuralisSettings, load_settings
from .container import build_container
from .observability import AuralisPlatformMiddleware
from .routers import bridge, care, duplex, hear, platform, shield


def create_app(
    db_path: str | Path | None = None,
    settings: AuralisSettings | None = None,
) -> FastAPI:
    """Application factory wiring typed settings, DI container, middleware, and domain routers."""
    cfg = settings or load_settings()
    if db_path is not None:
        cfg = replace(cfg, db_path=Path(db_path))

    app = FastAPI(
        title="Auralis OS Platform API",
        version="0.2.0",
        description=(
            "Physics-Aware, Full-Duplex, Inclusive, Verifiable Speech Intelligence "
            "Platform (Zero-GPU Deterministic & Live-Model Adapter Ready)"
        ),
    )

    app.state.container = build_container(cfg)

    # Register platform middleware first, then CORSMiddleware outermost so
    # 401/429 responses still carry CORS headers for browser clients.
    app.add_middleware(AuralisPlatformMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(cfg.cors_origins),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    for domain_router in (
        platform.router,
        duplex.router,
        hear.router,
        care.router,
        bridge.router,
        shield.router,
    ):
        app.include_router(domain_router)

    return app


app = create_app()
