"""Layers B & C — Auralis Duplex Engine: Semantic Turn-Taking, 12.5 Hz Tokenization, Entity Guard."""

from __future__ import annotations

import re
import uuid
from datetime import datetime, timezone

from auralis_schemas import (
    LatencyBreakdownMs,
    SessionConfig,
    SessionRecord,
    TranscriptDelta,
    TurnStateEvent,
)
from auralis_schemas.models import CriticalEntity

from ..db import AuralisStore
from .shield_engine import ShieldEngine

ENTITY_PATTERN = re.compile(
    r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*|\d+(?:\.\d+)?\s*(?:mg|ml|usd|dollars|%)|[A-Z]{2,}-\d+)\b"
)


class DuplexEngine:
    def __init__(self, store: AuralisStore, shield: ShieldEngine) -> None:
        self.store = store
        self.shield = shield

    @staticmethod
    def tokens_per_minute(codec_hz: float) -> int:
        # Directly grounded in Lab 05: 75 Hz -> 36,000 tokens/min; 12.5 Hz -> 6,000 tokens/min (6x reduction).
        return 6000 if codec_hz <= 12.5 else 36000

    def create_session(self, config: SessionConfig) -> SessionRecord:
        consent_ok = True
        if config.preserve_voice or config.consent_grant_id:
            consent_ok = self.shield.is_consent_active(
                config.consent_grant_id, product_id=config.product_id
            )
            if not consent_ok:
                raise PermissionError("ConsentRevoked: active consent grant required for voice preservation or speaker profile.")

        rec = SessionRecord(
            session_id=f"sess_{uuid.uuid4().hex[:12]}",
            created_at=datetime.now(timezone.utc).isoformat(),
            mode="deterministic_zero_gpu",
            config=config,
            tokens_per_minute=self.tokens_per_minute(config.codec_hz),
            consent_verified=consent_ok,
        )
        self.store.save_session(rec.model_dump())
        return rec

    def step_turn_state(
        self,
        session: SessionRecord,
        event_kind: str,
        pause_ms: int = 0,
        is_backchannel: bool = False,
    ) -> TurnStateEvent:
        """Deterministic turn-taking state machine grounded in Lab 04 & Lab 05."""
        cfg = session.config
        tpm = self.tokens_per_minute(cfg.codec_hz)
        semantic = cfg.endpointing_mode == "semantic"

        # Lab 04: 300ms fixed timer cuts off 48.5% of turns; semantic drops false cuts to 7.0%.
        false_cutoff_risk = 7.0 if semantic else 48.5

        # Latency budget grounded in SYSTEM_ARCHITECTURE.md (<300 ms target for 12.5 Hz semantic)
        codec_ms = 52.0 if cfg.codec_hz <= 12.5 else 118.0
        policy_ms = 86.0 if cfg.architecture_mode != "cascaded-voice-agent" else 125.0
        latency = LatencyBreakdownMs(
            capture=20.0,
            ingress=24.0,
            dsp=18.0,
            codec=codec_ms,
            policy=policy_ms,
            tts=54.0,
            egress=24.0,
        )

        barge_in_flush: float | None = None
        if event_kind == "barge_in":
            if is_backchannel:
                state = "agent_speaking"
                p_eot = 0.12
            else:
                state = "barge_in_yield"
                p_eot = 0.05
                barge_in_flush = 18.0  # < 30 ms playout flush target
        elif event_kind == "pause":
            if semantic and pause_ms < 500:
                state = "pause_evaluating"
                p_eot = 0.42
            elif not semantic and pause_ms >= 300:
                state = "agent_thinking"
                p_eot = 0.99  # fixed timer fires prematurely
            else:
                state = "agent_thinking"
                p_eot = 0.86
        elif event_kind == "agent_reply":
            state = "agent_speaking"
            p_eot = 0.94
        else:
            state = "user_speaking"
            p_eot = 0.15

        return TurnStateEvent(
            session_id=session.session_id,
            state=state,
            p_eot=p_eot,
            is_backchannel=is_backchannel,
            barge_in_flush_ms=barge_in_flush,
            false_cutoff_risk_pct=false_cutoff_risk,
            tokens_per_minute=tpm,
            latency_ms=latency,
            total_latency_ms=latency.total_ms,
        )

    def extract_transcript_delta(
        self, session: SessionRecord, text: str, translated_text: str | None = None
    ) -> TranscriptDelta:
        entities: list[CriticalEntity] = []
        for match in ENTITY_PATTERN.finditer(text):
            span = match.group(1)
            cat = "dosage_or_numeric" if any(c.isdigit() for c in span) else "named_entity"
            entities.append(
                CriticalEntity(
                    span=span,
                    category=cat,
                    confidence=0.97 if session.config.entity_lock else 0.78,
                    verified=session.config.entity_lock,
                )
            )
        return TranscriptDelta(
            session_id=session.session_id,
            text=text,
            language_tags=list(session.config.source_languages),
            critical_entities=entities,
            translated_text=translated_text,
            voice_preserved=session.config.preserve_voice and session.consent_verified,
        )
