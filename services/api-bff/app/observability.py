"""Observability (Prometheus metrics, structured JSON logs), auth, rate-limiting, and bounded WAV decoding."""

from __future__ import annotations

import base64
import binascii
import hmac
import json
import logging
import math
import threading
import time
import uuid
from collections import defaultdict, deque
from typing import Any

from fastapi import HTTPException, Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint

logger = logging.getLogger("auralis.http")

PROBE_PATHS = frozenset({"/healthz", "/readyz", "/metrics"})
PROMETHEUS_CONTENT_TYPE = "text/plain; version=0.0.4; charset=utf-8"


def _escape_prom_label(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


class MetricsRegistry:
    """Thread-safe in-memory Prometheus metrics registry for Auralis OS."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._http_requests: dict[tuple[str, str, int], int] = defaultdict(int)
        self._http_duration_ms_sum: dict[tuple[str, str], float] = defaultdict(float)
        self._active_ws_sessions: int = 0
        self._rate_limited_total: int = 0

    def record_http_request(
        self, method: str, path: str, status: int, duration_ms: float
    ) -> None:
        with self._lock:
            self._http_requests[(method, path, status)] += 1
            self._http_duration_ms_sum[(method, path)] += max(0.0, duration_ms)

    def inc_ws(self) -> None:
        with self._lock:
            self._active_ws_sessions += 1

    def dec_ws(self) -> None:
        with self._lock:
            self._active_ws_sessions = max(0, self._active_ws_sessions - 1)

    def inc_rate_limited(self) -> None:
        with self._lock:
            self._rate_limited_total += 1

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            return {
                "http_requests_total": dict(self._http_requests),
                "http_request_duration_ms_sum": dict(self._http_duration_ms_sum),
                "active_ws_sessions": self._active_ws_sessions,
                "rate_limited_total": self._rate_limited_total,
            }

    def render_prometheus(self) -> str:
        snap = self.snapshot()
        lines: list[str] = [
            "# HELP auralis_http_requests_total Total HTTP requests handled by Auralis API-BFF.",
            "# TYPE auralis_http_requests_total counter",
        ]
        for (method, path, status), count in sorted(snap["http_requests_total"].items()):
            m = _escape_prom_label(method)
            p = _escape_prom_label(path)
            lines.append(
                f'auralis_http_requests_total{{method="{m}",path="{p}",status="{status}"}} {count}'
            )

        lines.extend(
            [
                "# HELP auralis_http_request_duration_ms_sum Cumulative HTTP request latency in milliseconds.",
                "# TYPE auralis_http_request_duration_ms_sum counter",
            ]
        )
        for (method, path), total_ms in sorted(
            snap["http_request_duration_ms_sum"].items()
        ):
            m = _escape_prom_label(method)
            p = _escape_prom_label(path)
            lines.append(
                f'auralis_http_request_duration_ms_sum{{method="{m}",path="{p}"}} {total_ms:.3f}'
            )

        lines.extend(
            [
                "# HELP auralis_active_ws_sessions Current number of active real-time WebSocket audio sessions.",
                "# TYPE auralis_active_ws_sessions gauge",
                f'auralis_active_ws_sessions {snap["active_ws_sessions"]}',
                "# HELP auralis_rate_limited_total Total HTTP requests rejected with 429 Too Many Requests.",
                "# TYPE auralis_rate_limited_total counter",
                f'auralis_rate_limited_total {snap["rate_limited_total"]}',
            ]
        )
        return "\n".join(lines) + "\n"


class SlidingWindowRateLimiter:
    """Thread-safe per-client-IP sliding 60-second window rate limiter."""

    def __init__(self, rpm: int, window_seconds: float = 60.0) -> None:
        self.rpm = rpm
        self.window_seconds = window_seconds
        self._lock = threading.Lock()
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def check(self, client_ip: str) -> tuple[bool, int]:
        if self.rpm <= 0:
            return True, 0
        now = time.monotonic()
        cutoff = now - self.window_seconds
        with self._lock:
            dq = self._hits[client_ip]
            while dq and dq[0] <= cutoff:
                dq.popleft()
            if len(dq) >= self.rpm:
                retry_after = max(1, math.ceil(self.window_seconds - (now - dq[0])))
                return False, retry_after
            dq.append(now)
            return True, 0


def decode_wav_b64_bounded(wav_b64: str, max_bytes: int) -> bytes:
    """Decode base64 WAV payload while enforcing strict decoded size bounds."""
    cleaned = "".join(wav_b64.split())
    # Quick upper-bound check before allocating memory for oversized inputs.
    max_b64_chars = ((max_bytes + 2) // 3) * 4
    if len(cleaned) > max_b64_chars + 4:
        raise HTTPException(
            status_code=413,
            detail=f"WAV payload exceeds maximum allowed size of {max_bytes} bytes",
        )
    try:
        raw = base64.b64decode(cleaned, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise HTTPException(
            status_code=400, detail=f"Invalid base64 WAV payload: {exc}"
        ) from exc

    if len(raw) > max_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"WAV payload exceeds maximum allowed size of {max_bytes} bytes",
        )
    return raw


def _extract_client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        first = forwarded.split(",")[0].strip()
        if first:
            return first
    if request.client and request.client.host:
        return request.client.host
    return "unknown"


def _extract_api_key(request: Request) -> str:
    header_key = request.headers.get("x-api-key", "").strip()
    if header_key:
        return header_key
    auth = request.headers.get("authorization", "").strip()
    if auth.lower().startswith("bearer "):
        return auth[7:].strip()
    return ""


class AuralisPlatformMiddleware(BaseHTTPMiddleware):
    """Unified request-ID, structured telemetry, API-key auth, and rate-limit middleware."""

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        request_id = request.headers.get("x-request-id", "").strip() or str(uuid.uuid4())
        request.state.request_id = request_id
        t0 = time.perf_counter()

        container = request.app.state.container
        settings = container.settings
        metrics: MetricsRegistry = container.metrics
        rate_limiter: SlidingWindowRateLimiter = container.rate_limiter

        path = request.url.path
        client_ip = _extract_client_ip(request)
        is_probe = path in PROBE_PATHS
        is_preflight = request.method.upper() == "OPTIONS"

        response: Response
        if (
            settings.api_key
            and path.startswith("/api/v1/")
            and not is_probe
            and not is_preflight
        ):
            provided = _extract_api_key(request)
            if not provided or not hmac.compare_digest(provided, settings.api_key):
                response = JSONResponse(
                    status_code=401,
                    content={"detail": "Unauthorized: valid API key required"},
                )
                return self._finalize(
                    request, response, request_id, client_ip, t0, metrics
                )

        if settings.rate_limit_rpm > 0 and not is_probe and not is_preflight:
            allowed, retry_after_s = rate_limiter.check(client_ip)
            if not allowed:
                metrics.inc_rate_limited()
                response = JSONResponse(
                    status_code=429,
                    content={"detail": "Rate limit exceeded"},
                    headers={"Retry-After": str(retry_after_s)},
                )
                return self._finalize(
                    request, response, request_id, client_ip, t0, metrics
                )

        response = await call_next(request)
        return self._finalize(request, response, request_id, client_ip, t0, metrics)

    @staticmethod
    def _finalize(
        request: Request,
        response: Response,
        request_id: str,
        client_ip: str,
        t0: float,
        metrics: MetricsRegistry,
    ) -> Response:
        duration_ms = (time.perf_counter() - t0) * 1000.0
        response.headers["X-Request-ID"] = request_id

        route = request.scope.get("route")
        metric_path = getattr(route, "path", None) or request.url.path
        metrics.record_http_request(
            request.method.upper(), metric_path, response.status_code, duration_ms
        )

        logger.info(
            json.dumps(
                {
                    "event": "http_request",
                    "request_id": request_id,
                    "method": request.method.upper(),
                    "path": request.url.path,
                    "route": metric_path,
                    "status": response.status_code,
                    "duration_ms": round(duration_ms, 3),
                    "client_ip": client_ip,
                },
                sort_keys=True,
            )
        )
        return response
