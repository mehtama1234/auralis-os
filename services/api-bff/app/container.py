"""Dependency injection container for Auralis OS API-BFF (zero global singletons)."""

from __future__ import annotations

from dataclasses import dataclass

from starlette.requests import HTTPConnection

from .config import AuralisSettings
from .db import AuralisStore
from .engines.acoustic_dsp import AcousticDspEngine
from .engines.bridge_engine import BridgeEngine
from .engines.care_engine import CareEngine
from .engines.codec_duplex import DuplexEngine
from .engines.shield_engine import ShieldEngine
from .observability import MetricsRegistry, SlidingWindowRateLimiter


@dataclass
class ServiceContainer:
    """App-scoped service graph attached to app.state.container."""

    settings: AuralisSettings
    store: AuralisStore
    shield: ShieldEngine
    duplex: DuplexEngine
    dsp: AcousticDspEngine
    care: CareEngine
    bridge: BridgeEngine
    metrics: MetricsRegistry
    rate_limiter: SlidingWindowRateLimiter


def build_container(settings: AuralisSettings) -> ServiceContainer:
    """Instantiate all stateful stores, domain engines, and telemetry registries."""
    store = AuralisStore(db_path=settings.db_path)
    shield = ShieldEngine(store=store)
    duplex = DuplexEngine(store=store, shield=shield)
    dsp = AcousticDspEngine()
    care = CareEngine(store=store, shield=shield)
    bridge = BridgeEngine()
    metrics = MetricsRegistry()
    rate_limiter = SlidingWindowRateLimiter(rpm=settings.rate_limit_rpm)

    return ServiceContainer(
        settings=settings,
        store=store,
        shield=shield,
        duplex=duplex,
        dsp=dsp,
        care=care,
        bridge=bridge,
        metrics=metrics,
        rate_limiter=rate_limiter,
    )


def get_container(conn: HTTPConnection) -> ServiceContainer:
    """FastAPI dependency helper usable from both HTTP Request and WebSocket handlers."""
    return conn.app.state.container
