"""Core Pydantic v2 contracts shared across Auralis OS backend services and eval SDK."""

from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, Field

ProductId = Literal["duplex", "hear", "care", "bridge", "shield"]
ArchitectureMode = Literal[
    "cascaded-voice-agent",
    "hybrid-audio-adapter",
    "native-full-duplex-s2s",
    "on-device-edge-assistant",
    "wearable-hearing-pipeline",
]
ExecutionMode = Literal["deterministic_zero_gpu", "live_model"]
TurnState = Literal[
    "idle",
    "user_speaking",
    "pause_evaluating",
    "agent_thinking",
    "agent_speaking",
    "barge_in_yield",
]
ChannelProfile = Literal["clean_pcm", "voip_opus_16k", "telephony_g711_8k", "room_reverb"]


class LatencyBreakdownMs(BaseModel):
    capture: float = Field(ge=0)
    ingress: float = Field(ge=0)
    dsp: float = Field(ge=0)
    codec: float = Field(ge=0)
    policy: float = Field(ge=0)
    tts: float = Field(ge=0)
    egress: float = Field(ge=0)

    @property
    def total_ms(self) -> float:
        return round(
            self.capture
            + self.ingress
            + self.dsp
            + self.codec
            + self.policy
            + self.tts
            + self.egress,
            2,
        )


class SessionConfig(BaseModel):
    product_id: ProductId = "duplex"
    architecture_mode: ArchitectureMode = "hybrid-audio-adapter"
    codec_hz: Literal[75.0, 12.5] = 12.5
    endpointing_mode: Literal["fixed_300ms", "semantic"] = "semantic"
    consent_grant_id: str | None = None
    speaker_profile_id: str | None = None
    source_languages: list[str] = Field(default_factory=lambda: ["en"])
    target_language: str | None = None
    preserve_voice: bool = False
    entity_lock: bool = True


class SessionRecord(BaseModel):
    session_id: str
    created_at: str
    mode: ExecutionMode = "deterministic_zero_gpu"
    config: SessionConfig
    tokens_per_minute: int
    consent_verified: bool


class TurnStateEvent(BaseModel):
    type: Literal["turn_state"] = "turn_state"
    session_id: str
    state: TurnState
    p_eot: float = Field(ge=0.0, le=1.0)
    is_backchannel: bool = False
    barge_in_flush_ms: float | None = None
    false_cutoff_risk_pct: float
    tokens_per_minute: int
    latency_ms: LatencyBreakdownMs
    total_latency_ms: float


class CriticalEntity(BaseModel):
    span: str
    category: str
    confidence: float = Field(ge=0.0, le=1.0)
    verified: bool


class TranscriptDelta(BaseModel):
    type: Literal["transcript_delta"] = "transcript_delta"
    session_id: str
    text: str
    language_tags: list[str] = Field(default_factory=list)
    critical_entities: list[CriticalEntity] = Field(default_factory=list)
    translated_text: str | None = None
    voice_preserved: bool = False


class AcousticProcessRequest(BaseModel):
    window_ms: Literal[10, 25, 64] = 25
    input_snr_db: float = Field(default=0.0, ge=-10.0, le=30.0)
    beam_azimuth_deg: float = Field(default=0.0, ge=-180.0, le=180.0)
    target_azimuth_deg: float = Field(default=0.0, ge=-180.0, le=180.0)
    spectral_gate_strength: float = Field(default=0.8, ge=0.0, le=1.0)
    wearable_mode: bool = True


class AcousticMetrics(BaseModel):
    mode: ExecutionMode = "deterministic_zero_gpu"
    window_ms: int
    resolves_close_tones: bool
    input_snr_db: float
    output_snr_db: float
    snr_gain_db: float
    beam_attenuation_db: float
    loop_latency_ms: float
    within_10ms_budget: bool
    takeaway: str


class ConsentGrantCreate(BaseModel):
    speaker_id: str = Field(min_length=1)
    speaker_label: str = Field(min_length=1)
    allowed_products: list[ProductId] = Field(default_factory=lambda: ["duplex", "care", "bridge"])
    scope: Literal["voice_synthesis", "atypical_adaptation", "longitudinal_biomarker"] = "voice_synthesis"
    expires_days: int = Field(default=90, ge=1, le=365)


class ConsentGrantRecord(BaseModel):
    grant_id: str
    speaker_id: str
    speaker_label: str
    allowed_products: list[str]
    scope: str
    status: Literal["active", "revoked", "expired"]
    created_at: str
    expires_at: str
    revoked_at: str | None = None
    sha256_signature: str


class ShieldVerifyRequest(BaseModel):
    channel_profile: ChannelProfile = "telephony_g711_8k"
    calibration_mode: Literal["uncalibrated_clean_threshold", "channel_calibrated"] = "channel_calibrated"
    watermark_expected: bool = True
    consent_grant_id: str | None = None


class ShieldVerifyResponse(BaseModel):
    mode: ExecutionMode = "deterministic_zero_gpu"
    channel_profile: ChannelProfile
    calibration_mode: str
    watermark_detected: bool
    consent_verified: bool
    clean_eer_pct: float
    effective_far_pct: float
    effective_frr_pct: float
    decision: Literal["allow", "challenge", "block"]
    takeaway: str


class CareProfileCreate(BaseModel):
    speaker_id: str
    display_name: str
    speech_group: Literal["standard", "elderly", "dysarthric", "post_stroke", "pediatric"] = "dysarthric"
    consent_grant_id: str
    pause_tolerance_ms: int = Field(default=900, ge=300, le=3000)


class CareProfileRecord(BaseModel):
    profile_id: str
    speaker_id: str
    display_name: str
    speech_group: str
    consent_grant_id: str
    pause_tolerance_ms: int
    adapter_status: Literal["baseline", "personalized_ready"]
    created_at: str


class CareCheckinRequest(BaseModel):
    speaking_rate_wpm: float = Field(gt=0)
    pause_ratio: float = Field(ge=0.0, le=1.0)
    harmonic_noise_ratio_db: float
    recording_snr_db: float = Field(default=18.0)


class CareCheckinResponse(BaseModel):
    profile_id: str
    checkin_id: str
    recorded_at: str
    within_person_drift_z: float
    recording_quality_ok: bool
    confound_warning: str | None = None
    summary: str


class BridgeCurationRequest(BaseModel):
    confidence_threshold: float = Field(default=0.75, ge=0.5, le=0.95)
    stratified_quota_enabled: bool = False


class BridgeCurationResponse(BaseModel):
    mode: ExecutionMode = "deterministic_zero_gpu"
    confidence_threshold: float
    stratified_quota_enabled: bool
    label_accuracy_pct: float
    regional_accent_share_pct: float
    passes_accent_floor_25pct: bool
    takeaway: str


class EvalGateResult(BaseModel):
    lab_id: str
    topic: str
    fundamental_limit: str
    status: Literal["PASS", "FAIL"]
    metrics: dict[str, Any]
    takeaway: str


class EvalReport(BaseModel):
    report_id: str
    generated_at: str
    mode: ExecutionMode = "deterministic_zero_gpu"
    domain_id: str
    total_gates: int
    passed_gates: int
    overall_status: Literal["PASS", "FAIL"]
    sha256_digest: str
    gates: list[EvalGateResult]
