"""Zero-dependency Python client for the Auralis OS Platform API.

Uses only the Python standard library (urllib.request, urllib.parse, json) and
covers all 26 HTTP operations across the 6 modular routers in docs/openapi.json,
plus real-time WebSocket audio gateway URL construction.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Any, Callable, Literal, Mapping


@dataclass(frozen=True)
class TransportResponse:
    """Normalized HTTP response returned by a transport callable."""

    status: int
    headers: Mapping[str, str]
    body: bytes
    reason: str = ""


TransportFn = Callable[
    [str, str, dict[str, str], bytes | None, float],
    TransportResponse,
]


class AuralisApiError(Exception):
    """Typed HTTP error raised when the Auralis OS API returns a non-2xx status."""

    def __init__(
        self,
        status: int,
        detail: Any,
        *,
        method: str | None = None,
        path: str | None = None,
        request_id: str | None = None,
        retry_after: int | None = None,
        body: Any = None,
    ) -> None:
        if isinstance(detail, str):
            detail_text = detail
        elif detail is not None:
            detail_text = json.dumps(detail, sort_keys=True)
        else:
            detail_text = f"HTTP {status}"
        super().__init__(f"Auralis API error ({status}): {detail_text}")
        self.status: int = status
        self.detail: Any = detail
        self.method: str | None = method
        self.path: str | None = path
        self.request_id: str | None = request_id
        self.retry_after: int | None = retry_after
        self.body: Any = body


def _default_urllib_transport(
    method: str,
    url: str,
    headers: dict[str, str],
    body: bytes | None,
    timeout: float,
) -> TransportResponse:
    """Standard-library HTTP transport backed by urllib.request."""
    req = urllib.request.Request(url=url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return TransportResponse(
                status=resp.status,
                headers=dict(resp.headers.items()),
                body=resp.read(),
                reason=getattr(resp, "reason", "") or "",
            )
    except urllib.error.HTTPError as exc:
        err_body = exc.read() if exc.fp is not None else b""
        err_headers = dict(exc.headers.items()) if exc.headers is not None else {}
        return TransportResponse(
            status=exc.code,
            headers=err_headers,
            body=err_body,
            reason=str(exc.reason or ""),
        )


def _header_get(headers: Mapping[str, str], name: str) -> str | None:
    target = name.lower()
    for key, value in headers.items():
        if key.lower() == target:
            return value
    return None


class AuralisClient:
    """Zero-dependency HTTP client covering all 26 operations in docs/openapi.json."""

    def __init__(
        self,
        base_url: str,
        api_key: str | None = None,
        timeout: float = 30.0,
        transport: TransportFn | None = None,
        default_headers: Mapping[str, str] | None = None,
    ) -> None:
        if not isinstance(base_url, str) or not base_url.strip():
            raise ValueError("AuralisClient requires a non-empty base_url string")
        if timeout <= 0:
            raise ValueError("AuralisClient timeout must be positive")
        self.base_url: str = base_url.strip().rstrip("/")
        self.api_key: str | None = str(api_key) if api_key else None
        self.timeout: float = float(timeout)
        self._transport: TransportFn = transport or _default_urllib_transport
        self.default_headers: dict[str, str] = dict(default_headers or {})

    def audio_websocket_url(self, session_id: str) -> str:
        """Build the real-time WebSocket audio gateway URL for a session."""
        parsed = urllib.parse.urlsplit(self.base_url)
        scheme = parsed.scheme.lower()
        if scheme == "https":
            ws_scheme = "wss"
        elif scheme == "http":
            ws_scheme = "ws"
        else:
            ws_scheme = scheme
        base_path = parsed.path.rstrip("/")
        encoded_session = urllib.parse.quote(session_id, safe="")
        ws_path = f"{base_path}/ws/v1/audio/{encoded_session}"
        return urllib.parse.urlunsplit(
            (ws_scheme, parsed.netloc, ws_path, parsed.query, parsed.fragment)
        )

    def _request(
        self,
        method: str,
        path: str,
        *,
        body: Mapping[str, Any] | None = None,
        query: Mapping[str, Any] | None = None,
        response_type: Literal["json", "text", "bytes"] = "json",
        headers: Mapping[str, str] | None = None,
    ) -> Any:
        url = f"{self.base_url}{path}"
        if query:
            filtered = {
                k: str(v) for k, v in query.items() if v is not None
            }
            if filtered:
                url = f"{url}?{urllib.parse.urlencode(filtered)}"

        req_headers: dict[str, str] = {**self.default_headers, **(headers or {})}
        if self.api_key:
            req_headers["X-API-Key"] = self.api_key

        if _header_get(req_headers, "accept") is None:
            if response_type == "json":
                req_headers["Accept"] = "application/json"
            elif response_type == "text":
                req_headers["Accept"] = "text/plain"
            elif response_type == "bytes":
                req_headers["Accept"] = "audio/wav"

        payload_bytes: bytes | None = None
        if body is not None:
            req_headers["Content-Type"] = "application/json"
            payload_bytes = json.dumps(body).encode("utf-8")

        resp = self._transport(method, url, req_headers, payload_bytes, self.timeout)

        if resp.status < 200 or resp.status >= 300:
            content_type = _header_get(resp.headers, "content-type") or ""
            request_id = _header_get(resp.headers, "x-request-id")
            retry_after_raw = _header_get(resp.headers, "retry-after")
            retry_after: int | None = None
            if retry_after_raw is not None and retry_after_raw.strip().isdigit():
                retry_after = int(retry_after_raw.strip())

            parsed_body: Any = None
            detail: Any = resp.reason or f"HTTP {resp.status}"
            raw_text = resp.body.decode("utf-8", errors="replace") if resp.body else ""

            if raw_text:
                parsed_body = raw_text
                if "application/json" in content_type.lower() or raw_text.lstrip().startswith("{"):
                    try:
                        maybe_json = json.loads(raw_text)
                        parsed_body = maybe_json
                        if isinstance(maybe_json, dict) and "detail" in maybe_json:
                            detail = maybe_json["detail"]
                        elif maybe_json is not None:
                            detail = maybe_json
                    except json.JSONDecodeError:
                        detail = raw_text
                else:
                    detail = raw_text

            raise AuralisApiError(
                resp.status,
                detail,
                method=method,
                path=path,
                request_id=request_id,
                retry_after=retry_after,
                body=parsed_body,
            )

        if response_type == "bytes":
            return resp.body
        if response_type == "text":
            return resp.body.decode("utf-8")
        if not resp.body:
            return None
        return json.loads(resp.body.decode("utf-8"))

    # -------------------------------------------------------------------------
    # Router 1: Platform (probes, metrics, overview, providers, traceability)
    # -------------------------------------------------------------------------

    def healthz(self) -> dict[str, Any]:
        """GET /healthz — Liveness probe."""
        return self._request("GET", "/healthz")

    def readyz(self) -> dict[str, Any]:
        """GET /readyz — Readiness probe with SQLite + provider health."""
        return self._request("GET", "/readyz")

    def metrics(self) -> str:
        """GET /metrics — Prometheus text exposition metrics."""
        return self._request("GET", "/metrics", response_type="text")

    def get_platform_overview(self) -> dict[str, Any]:
        """GET /api/v1/platform/overview — Platform summary and research counts."""
        return self._request("GET", "/api/v1/platform/overview")

    def get_providers(self) -> dict[str, Any]:
        """GET /api/v1/platform/providers — Configured audio/speech provider status."""
        return self._request("GET", "/api/v1/platform/providers")

    def get_traceability(self) -> dict[str, Any]:
        """GET /api/v1/research/traceability — Verified labs and MML traceability map."""
        return self._request("GET", "/api/v1/research/traceability")

    # -------------------------------------------------------------------------
    # Router 2: Duplex (sessions, local WAV transcription)
    # -------------------------------------------------------------------------

    def create_session(
        self, config: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        """POST /api/v1/sessions — Create a real-time duplex session."""
        return self._request("POST", "/api/v1/sessions", body=dict(config or {}))

    def get_session(self, session_id: str) -> dict[str, Any]:
        """GET /api/v1/sessions/{session_id} — Fetch session state and turn log."""
        encoded = urllib.parse.quote(session_id, safe="")
        return self._request("GET", f"/api/v1/sessions/{encoded}")

    def transcribe_duplex_wav(
        self, request: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        """POST /api/v1/duplex/transcribe-wav — Transcribe WAV and check entities."""
        return self._request(
            "POST", "/api/v1/duplex/transcribe-wav", body=dict(request or {})
        )

    # -------------------------------------------------------------------------
    # Router 3: Hear (sample WAV, spatial/acoustic DSP, adversarial stress)
    # -------------------------------------------------------------------------

    def get_sample_wav(
        self,
        *,
        kind: str | None = None,
        duration_s: float | None = None,
    ) -> bytes:
        """GET /api/v1/audio/sample-wav — Download deterministic WAV test fixture."""
        return self._request(
            "GET",
            "/api/v1/audio/sample-wav",
            query={"kind": kind, "duration_s": duration_s},
            response_type="bytes",
        )

    def process_hear_frame(
        self, request: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        """POST /api/v1/hear/process-frame — Run STFT windowing and SNR frame check."""
        return self._request(
            "POST", "/api/v1/hear/process-frame", body=dict(request or {})
        )

    def process_hear_wav(
        self, request: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        """POST /api/v1/hear/process-wav — Run deterministic spectral gating on WAV."""
        return self._request(
            "POST", "/api/v1/hear/process-wav", body=dict(request or {})
        )

    def stress_hear_wav(
        self, request: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        """POST /api/v1/hear/stress-wav — Run adversarial acoustic stress on WAV."""
        return self._request(
            "POST", "/api/v1/hear/stress-wav", body=dict(request or {})
        )

    # -------------------------------------------------------------------------
    # Router 4: Care (parity report, speaker profiles, check-ins, WAV analysis)
    # -------------------------------------------------------------------------

    def get_care_parity_report(self) -> dict[str, Any]:
        """GET /api/v1/care/parity-report — Disaggregated speech parity metrics."""
        return self._request("GET", "/api/v1/care/parity-report")

    def create_care_profile(self, request: Mapping[str, Any]) -> dict[str, Any]:
        """POST /api/v1/care/profiles — Create longitudinal speaker care profile."""
        return self._request("POST", "/api/v1/care/profiles", body=dict(request))

    def list_care_profiles(self) -> dict[str, Any]:
        """GET /api/v1/care/profiles — List registered speaker care profiles."""
        return self._request("GET", "/api/v1/care/profiles")

    def log_care_checkin(
        self, profile_id: str, request: Mapping[str, Any]
    ) -> dict[str, Any]:
        """POST /api/v1/care/profiles/{profile_id}/checkins — Log vocal check-in."""
        encoded = urllib.parse.quote(profile_id, safe="")
        return self._request(
            "POST",
            f"/api/v1/care/profiles/{encoded}/checkins",
            body=dict(request),
        )

    def analyze_care_wav(
        self, request: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        """POST /api/v1/care/analyze-wav — Extract acoustic biomarker metrics from WAV."""
        return self._request(
            "POST", "/api/v1/care/analyze-wav", body=dict(request or {})
        )

    # -------------------------------------------------------------------------
    # Router 5: Bridge (curation audit)
    # -------------------------------------------------------------------------

    def run_bridge_curation_audit(
        self, request: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        """POST /api/v1/bridge/curation-audit — Audit accent share under filtering."""
        return self._request(
            "POST", "/api/v1/bridge/curation-audit", body=dict(request or {})
        )

    # -------------------------------------------------------------------------
    # Router 6: Shield & Evals (consent ledger, verification, degradation, evals)
    # -------------------------------------------------------------------------

    def create_consent(self, request: Mapping[str, Any]) -> dict[str, Any]:
        """POST /api/v1/shield/consent — Record SHA-256 voice consent grant."""
        return self._request("POST", "/api/v1/shield/consent", body=dict(request))

    def list_consents(self) -> dict[str, Any]:
        """GET /api/v1/shield/consent — List voice consent ledger entries."""
        return self._request("GET", "/api/v1/shield/consent")

    def revoke_consent(self, grant_id: str) -> dict[str, Any]:
        """POST /api/v1/shield/consent/{grant_id}/revoke — Revoke a consent grant."""
        encoded = urllib.parse.quote(grant_id, safe="")
        return self._request("POST", f"/api/v1/shield/consent/{encoded}/revoke")

    def verify_shield_audio(
        self, request: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        """POST /api/v1/shield/verify — Channel-calibrated anti-spoof verification."""
        return self._request(
            "POST", "/api/v1/shield/verify", body=dict(request or {})
        )

    def degrade_shield_wav(
        self, request: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        """POST /api/v1/shield/degrade-wav — Apply 8 kHz telephony codec shift."""
        return self._request(
            "POST", "/api/v1/shield/degrade-wav", body=dict(request or {})
        )

    def run_evals(self) -> dict[str, Any]:
        """POST /api/v1/evals/run — Execute all 8 release-blocking eval gates."""
        return self._request("POST", "/api/v1/evals/run")

    def get_latest_evals(self) -> dict[str, Any]:
        """GET /api/v1/evals/latest — Fetch most recent eval gate verification run."""
        return self._request("GET", "/api/v1/evals/latest")
