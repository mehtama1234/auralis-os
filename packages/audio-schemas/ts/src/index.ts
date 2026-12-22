/**
 * Shared TypeScript contracts for Auralis OS frontend (apps/web) and Signal UI Kit extensions.
 * Mirrors packages/audio-schemas/python/auralis_schemas/models.py.
 */

export type ProductId = "duplex" | "hear" | "care" | "bridge" | "shield";

export type ArchitectureMode =
  | "cascaded-voice-agent"
  | "hybrid-audio-adapter"
  | "native-full-duplex-s2s"
  | "on-device-edge-assistant"
  | "wearable-hearing-pipeline";

export type ExecutionMode = "deterministic_zero_gpu" | "live_model";

export type TurnState =
  | "idle"
  | "user_speaking"
  | "pause_evaluating"
  | "agent_thinking"
  | "agent_speaking"
  | "barge_in_yield";

export type ChannelProfile =
  | "clean_pcm"
  | "voip_opus_16k"
  | "telephony_g711_8k"
  | "room_reverb";

export interface LatencyBreakdownMs {
  capture: number;
  ingress: number;
  dsp: number;
  codec: number;
  policy: number;
  tts: number;
  egress: number;
}

export interface SessionConfig {
  product_id: ProductId;
  architecture_mode: ArchitectureMode;
  codec_hz: 75.0 | 12.5;
  endpointing_mode: "fixed_300ms" | "semantic";
  consent_grant_id?: string | null;
  speaker_profile_id?: string | null;
  source_languages: string[];
  target_language?: string | null;
  preserve_voice: boolean;
  entity_lock: boolean;
}

export interface SessionRecord {
  session_id: string;
  created_at: string;
  mode: ExecutionMode;
  config: SessionConfig;
  tokens_per_minute: number;
  consent_verified: boolean;
}

export interface TurnStateEvent {
  type: "turn_state";
  session_id: string;
  state: TurnState;
  p_eot: number;
  is_backchannel: boolean;
  barge_in_flush_ms?: number | null;
  false_cutoff_risk_pct: number;
  tokens_per_minute: number;
  latency_ms: LatencyBreakdownMs;
  total_latency_ms: number;
}

export interface CriticalEntity {
  span: string;
  category: string;
  confidence: number;
  verified: boolean;
}

export interface TranscriptDelta {
  type: "transcript_delta";
  session_id: string;
  text: string;
  language_tags: string[];
  critical_entities: CriticalEntity[];
  translated_text?: string | null;
  voice_preserved: boolean;
}

export interface AcousticMetrics {
  mode: ExecutionMode;
  window_ms: number;
  resolves_close_tones: boolean;
  input_snr_db: number;
  output_snr_db: number;
  snr_gain_db: number;
  beam_attenuation_db: number;
  loop_latency_ms: number;
  within_10ms_budget: boolean;
  takeaway: string;
}

export interface ConsentGrantRecord {
  grant_id: string;
  speaker_id: string;
  speaker_label: string;
  allowed_products: string[];
  scope: string;
  status: "active" | "revoked" | "expired";
  created_at: string;
  expires_at: string;
  revoked_at?: string | null;
  sha256_signature: string;
}

export interface ShieldVerifyResponse {
  mode: ExecutionMode;
  channel_profile: ChannelProfile;
  calibration_mode: string;
  watermark_detected: boolean;
  consent_verified: boolean;
  clean_eer_pct: number;
  effective_far_pct: number;
  effective_frr_pct: number;
  decision: "allow" | "challenge" | "block";
  takeaway: string;
}

export interface EvalGateResult {
  lab_id: string;
  topic: string;
  fundamental_limit: string;
  status: "PASS" | "FAIL";
  metrics: Record<string, unknown>;
  takeaway: string;
}

export interface EvalReport {
  report_id: string;
  generated_at: string;
  mode: ExecutionMode;
  domain_id: string;
  total_gates: number;
  passed_gates: number;
  overall_status: "PASS" | "FAIL";
  sha256_digest: string;
  gates: EvalGateResult[];
}
