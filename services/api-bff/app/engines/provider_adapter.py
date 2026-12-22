"""Plug-and-Play Speech Provider Adapter Layer (Zero-GPU Deterministic & Live-Model Ready).

Reads `AURALIS_MODE` (`deterministic_zero_gpu` | `live_model`) and `AURALIS_LIVE_PROVIDER`
environment variables. Never crashes when live credentials or endpoints are absent;
falls back safely and transparently to `DeterministicZeroGpuAdapter`.
"""

from __future__ import annotations

import os
from typing import Any, Protocol, runtime_checkable


from .neural_inference import is_faster_whisper_installed


@runtime_checkable
class SpeechProviderAdapter(Protocol):
    """Protocol for plug-and-play speech intelligence execution providers."""

    @property
    def adapter_id(self) -> str: ...

    @property
    def mode(self) -> str: ...

    @property
    def provider_name(self) -> str: ...

    @property
    def configured(self) -> bool: ...

    def describe(self) -> dict[str, Any]: ...


class DeterministicZeroGpuAdapter:
    """Default zero-GPU offline adapter backed by deterministic labs and pure-Python PCM DSP."""

    adapter_id = "deterministic_zero_gpu"
    mode = "deterministic_zero_gpu"
    provider_name = "Auralis Zero-GPU Deterministic + Real PCM DSP"
    configured = True

    def describe(self) -> dict[str, Any]:
        return {
            "adapter_id": self.adapter_id,
            "mode": self.mode,
            "provider_name": self.provider_name,
            "configured": True,
            "requires_gpu": False,
            "capabilities": [
                "real_pcm_wav_dsp",
                "real_biomarker_dsp",
                "local_wav_transcription",
                "stft_spectral_gating",
                "g711_8khz_telephony_codec",
                "websocket_pcm_vad",
                "semantic_turn_taking",
                "consent_enforcement",
                "8_gate_eval_suite",
            ],
        }


class LiveProviderAdapter:
    """Live-model adapter for external realtime speech providers (e.g. OpenAI Realtime, Gemini Live, Deepgram).

    Checks environment configuration without failing when keys or endpoints are absent.
    """

    adapter_id = "live_model"
    mode = "live_model"

    def __init__(self, env: dict[str, str] | None = None) -> None:
        self._env = env if env is not None else dict(os.environ)
        self.provider_name = (
            self._env.get("AURALIS_LIVE_PROVIDER", "").strip() or "unconfigured_live_provider"
        )
        self._api_key = (
            self._env.get("AURALIS_LIVE_API_KEY")
            or self._env.get("OPENAI_API_KEY")
            or self._env.get("GEMINI_API_KEY")
            or ""
        ).strip()
        self._endpoint = self._env.get("AURALIS_LIVE_ENDPOINT", "").strip()

    @property
    def configured(self) -> bool:
        return bool(
            self._env.get("AURALIS_LIVE_PROVIDER", "").strip()
            and (self._api_key or self._endpoint)
        )

    def missing_requirements(self) -> list[str]:
        missing: list[str] = []
        if not self._env.get("AURALIS_LIVE_PROVIDER", "").strip():
            missing.append("AURALIS_LIVE_PROVIDER")
        if not (self._api_key or self._endpoint):
            missing.append("AURALIS_LIVE_API_KEY (or AURALIS_LIVE_ENDPOINT)")
        return missing

    def describe(self) -> dict[str, Any]:
        return {
            "adapter_id": self.adapter_id,
            "mode": self.mode,
            "provider_name": self.provider_name,
            "configured": self.configured,
            "requires_gpu": False,
            "missing_env": self.missing_requirements(),
            "endpoint_configured": bool(self._endpoint),
            "credentials_configured": bool(self._api_key),
        }


def resolve_provider_status(env: dict[str, str] | None = None) -> dict[str, Any]:
    """Inspect environment and return active execution mode, adapters, and safe fallback state."""
    source_env = env if env is not None else dict(os.environ)
    requested_mode = source_env.get("AURALIS_MODE", "deterministic_zero_gpu").strip() or "deterministic_zero_gpu"

    det_adapter = DeterministicZeroGpuAdapter()
    live_adapter = LiveProviderAdapter(env=source_env)

    fallback_active = False
    fallback_reason: str | None = None

    if requested_mode == "live_model":
        if live_adapter.configured:
            active_adapter: SpeechProviderAdapter = live_adapter
        else:
            active_adapter = det_adapter
            fallback_active = True
            missing = ", ".join(live_adapter.missing_requirements())
            fallback_reason = (
                f"AURALIS_MODE=live_model requested, but {missing} not set; "
                "safely fell back to deterministic_zero_gpu."
            )
    else:
        active_adapter = det_adapter

    return {
        "requested_mode": requested_mode,
        "active_mode": active_adapter.mode,
        "active_adapter": active_adapter.adapter_id,
        "active_provider_name": active_adapter.provider_name,
        "live_model_ready": live_adapter.configured,
        "faster_whisper_installed": is_faster_whisper_installed(),
        "real_biomarker_dsp": True,
        "fallback_active": fallback_active,
        "fallback_reason": fallback_reason,
        "adapters": [
            det_adapter.describe(),
            live_adapter.describe(),
        ],
    }
