export type ExecutionMode = "deterministic_zero_gpu" | "live_model";
export type ProductId = "duplex" | "hear" | "care" | "bridge" | "shield";
export type SampleKind = "dual_tone_noisy" | "speech_cadence";
export type ArchitectureMode =
  | "cascaded-voice-agent"
  | "hybrid-audio-adapter"
  | "native-full-duplex-s2s"
  | "on-device-edge-assistant"
  | "wearable-hearing-pipeline";
export type EndpointingMode = "fixed_300ms" | "semantic";
export type SpeechGroup =
  | "standard"
  | "elderly"
  | "dysarthric"
  | "post_stroke"
  | "pediatric";
export type AdapterStatus = "baseline" | "personalized_ready";
export type ConsentScope =
  | "voice_synthesis"
  | "atypical_adaptation"
  | "longitudinal_biomarker";
export type ConsentStatus = "active" | "revoked" | "expired";
export type ChannelProfile =
  | "clean_pcm"
  | "voip_opus_16k"
  | "telephony_g711_8k"
  | "room_reverb";
export type CalibrationMode =
  | "uncalibrated_clean_threshold"
  | "channel_calibrated";
export type ShieldDecision = "allow" | "challenge" | "block";
export type EvalStatus = "PASS" | "FAIL";

export interface AuralisClientOptions {
  baseUrl: string;
  apiKey?: string;
  fetchImpl?: typeof fetch;
  defaultHeaders?: Record<string, string>;
}

export interface AuralisApiErrorMeta {
  method?: string;
  path?: string;
  requestId?: string | null;
  retryAfter?: number | null;
  body?: unknown;
}

export declare class AuralisApiError extends Error {
  readonly status: number;
  readonly detail: unknown;
  readonly method: string | null;
  readonly path: string | null;
  readonly requestId: string | null;
  readonly retryAfter: number | null;
  readonly body: unknown;
  constructor(status: number, detail: unknown, meta?: AuralisApiErrorMeta);
}

export interface HealthzResponse {
  status: string;
  platform: string;
  mode: string;
  [key: string]: unknown;
}

export interface ReadyzResponse {
  status: string;
  store_ok: boolean;
  research_index_ok: boolean;
  env: string;
  [key: string]: unknown;
}

export interface SessionConfig {
  product_id?: ProductId;
  architecture_mode?: ArchitectureMode;
  endpointing_mode?: EndpointingMode;
  codec_hz?: 75.0 | 12.5;
  source_languages?: string[];
  target_language?: string | null;
  entity_lock?: boolean;
  preserve_voice?: boolean;
  speaker_profile_id?: string | null;
  consent_grant_id?: string | null;
}

export interface SessionRecord {
  session_id: string;
  created_at: string;
  mode?: ExecutionMode;
  config: SessionConfig;
  tokens_per_minute: number;
  consent_verified: boolean;
}

export interface TranscribeWavRequest {
  wav_b64?: string | null;
  use_sample?: boolean;
  sample_kind?: SampleKind;
  entity_lock?: boolean;
  reference_hint?: string | null;
}

export interface SampleWavOptions {
  kind?: SampleKind;
  duration_s?: number;
}

export interface AcousticProcessRequest {
  window_ms?: 10 | 25 | 64;
  target_azimuth_deg?: number;
  beam_azimuth_deg?: number;
  input_snr_db?: number;
  spectral_gate_strength?: number;
  wearable_mode?: boolean;
}

export interface AcousticMetrics {
  mode?: ExecutionMode;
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

export interface ProcessWavRequest {
  wav_b64?: string | null;
  use_sample?: boolean;
  sample_kind?: SampleKind;
  window_ms?: 10 | 25 | 64;
  gate_strength?: number;
}

export interface StressWavRequest {
  wav_b64?: string | null;
  use_sample?: boolean;
  sample_kind?: SampleKind;
  reverb_rt60_s?: number;
  packet_loss_pct?: number;
  noise_snr_db?: number;
  phone_codec?: boolean;
}

export interface CareProfileCreate {
  speaker_id: string;
  display_name: string;
  speech_group?: SpeechGroup;
  consent_grant_id: string;
  pause_tolerance_ms?: number;
}

export interface CareProfileRecord {
  profile_id: string;
  speaker_id: string;
  display_name: string;
  speech_group: string;
  consent_grant_id: string;
  pause_tolerance_ms: number;
  adapter_status: AdapterStatus;
  created_at: string;
}

export interface CareCheckinRequest {
  speaking_rate_wpm: number;
  pause_ratio: number;
  harmonic_noise_ratio_db: number;
  recording_snr_db?: number;
}

export interface CareCheckinResponse {
  profile_id: string;
  checkin_id: string;
  recorded_at: string;
  within_person_drift_z: number;
  recording_quality_ok: boolean;
  confound_warning?: string | null;
  summary: string;
}

export interface AnalyzeCareWavRequest {
  wav_b64?: string | null;
  use_sample?: boolean;
  sample_kind?: SampleKind;
  profile_id?: string | null;
}

export interface BridgeCurationRequest {
  confidence_threshold?: number;
  stratified_quota_enabled?: boolean;
}

export interface BridgeCurationResponse {
  mode?: ExecutionMode;
  confidence_threshold: number;
  stratified_quota_enabled: boolean;
  label_accuracy_pct: number;
  regional_accent_share_pct: number;
  passes_accent_floor_25pct: boolean;
  takeaway: string;
}

export interface ConsentGrantCreate {
  speaker_id: string;
  speaker_label: string;
  allowed_products?: ProductId[];
  scope?: ConsentScope;
  expires_days?: number;
}

export interface ConsentGrantRecord {
  grant_id: string;
  speaker_id: string;
  speaker_label: string;
  allowed_products: string[];
  scope: string;
  status: ConsentStatus;
  created_at: string;
  expires_at: string;
  revoked_at?: string | null;
  sha256_signature: string;
}

export interface ShieldVerifyRequest {
  channel_profile?: ChannelProfile;
  calibration_mode?: CalibrationMode;
  watermark_expected?: boolean;
  consent_grant_id?: string | null;
}

export interface ShieldVerifyResponse {
  mode?: ExecutionMode;
  channel_profile: ChannelProfile;
  calibration_mode: string;
  watermark_detected: boolean;
  consent_verified: boolean;
  clean_eer_pct: number;
  effective_far_pct: number;
  effective_frr_pct: number;
  decision: ShieldDecision;
  takeaway: string;
}

export interface DegradeWavRequest {
  wav_b64?: string | null;
  use_sample?: boolean;
  sample_kind?: SampleKind;
}

export interface EvalGateResult {
  lab_id: string;
  topic: string;
  fundamental_limit: string;
  status: EvalStatus;
  metrics: Record<string, unknown>;
  takeaway: string;
}

export interface EvalReport {
  report_id: string;
  generated_at: string;
  domain_id: string;
  mode?: ExecutionMode;
  total_gates: number;
  passed_gates: number;
  overall_status: EvalStatus;
  sha256_digest: string;
  gates: EvalGateResult[];
}

export declare class AuralisClient {
  readonly baseUrl: string;
  readonly apiKey: string | null;
  readonly fetchImpl: typeof fetch;
  readonly defaultHeaders: Record<string, string>;

  constructor(options: AuralisClientOptions);

  /** Build the real-time WebSocket audio URL for a session. */
  audioWebSocketUrl(sessionId: string): string;

  // Platform router
  healthz(): Promise<HealthzResponse>;
  readyz(): Promise<ReadyzResponse>;
  metrics(): Promise<string>;
  getPlatformOverview(): Promise<Record<string, unknown>>;
  getProviders(): Promise<Record<string, unknown>>;
  getTraceability(): Promise<Record<string, unknown>>;

  // Duplex router
  createSession(config?: SessionConfig): Promise<SessionRecord>;
  getSession(sessionId: string): Promise<SessionRecord>;
  transcribeDuplexWav(request?: TranscribeWavRequest): Promise<Record<string, unknown>>;

  // Hear router
  getSampleWav(options?: SampleWavOptions): Promise<ArrayBuffer>;
  processHearFrame(request?: AcousticProcessRequest): Promise<AcousticMetrics>;
  processHearWav(request?: ProcessWavRequest): Promise<Record<string, unknown>>;
  stressHearWav(request?: StressWavRequest): Promise<Record<string, unknown>>;

  // Care router
  getCareParityReport(): Promise<Record<string, unknown>>;
  createCareProfile(request: CareProfileCreate): Promise<CareProfileRecord>;
  listCareProfiles(): Promise<CareProfileRecord[]>;
  logCareCheckin(
    profileId: string,
    request: CareCheckinRequest,
  ): Promise<CareCheckinResponse>;
  analyzeCareWav(request?: AnalyzeCareWavRequest): Promise<Record<string, unknown>>;

  // Bridge router
  runBridgeCurationAudit(
    request?: BridgeCurationRequest,
  ): Promise<BridgeCurationResponse>;

  // Shield & Evals router
  createConsent(request: ConsentGrantCreate): Promise<ConsentGrantRecord>;
  listConsents(): Promise<ConsentGrantRecord[]>;
  revokeConsent(grantId: string): Promise<ConsentGrantRecord>;
  verifyShieldAudio(request?: ShieldVerifyRequest): Promise<ShieldVerifyResponse>;
  degradeShieldWav(request?: DegradeWavRequest): Promise<Record<string, unknown>>;
  runEvals(): Promise<EvalReport>;
  getLatestEvals(): Promise<EvalReport>;
}
