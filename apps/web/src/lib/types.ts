/**
 * Shared TypeScript contracts for Auralis OS Studio (apps/web).
 * Mirrors packages/audio-schemas/ts/src/index.ts and services/api-bff/app/main.py.
 */

export type ProductId = 'duplex' | 'hear' | 'care' | 'bridge' | 'shield';

export type WorkspaceId =
  | 'overview'
  | 'silicon'
  | 'sota'
  | 'frontier'
  | 'read'
  | 'whitepaper'
  | 'deck'
  | 'graph'
  | ProductId;

export type ThemeMode = 'research-light' | 'research-dark' | 'pitch';

export type ArchitectureMode =
  | 'cascaded-voice-agent'
  | 'hybrid-audio-adapter'
  | 'native-full-duplex-s2s'
  | 'on-device-edge-assistant'
  | 'wearable-hearing-pipeline';

export type ExecutionMode = 'deterministic_zero_gpu' | 'live_model';

export type TurnState =
  | 'idle'
  | 'user_speaking'
  | 'pause_evaluating'
  | 'agent_thinking'
  | 'agent_speaking'
  | 'barge_in_yield';

export type ChannelProfile =
  | 'clean_pcm'
  | 'voip_opus_16k'
  | 'telephony_g711_8k'
  | 'room_reverb';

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
  endpointing_mode: 'fixed_300ms' | 'semantic';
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
  type: 'turn_state';
  session_id: string;
  state: TurnState;
  p_eot: number;
  is_backchannel: boolean;
  barge_in_flush_ms?: number | null;
  false_cutoff_risk_pct: number;
  tokens_per_minute: number;
  latency_ms: LatencyBreakdownMs;
  total_latency_ms: number;
  frame_dbfs?: number;
  voice_detected?: boolean;
  zero_crossing_rate?: number;
}

export interface CriticalEntity {
  span: string;
  category: string;
  confidence: number;
  verified: boolean;
}

export interface TranscriptDelta {
  type: 'transcript_delta';
  session_id: string;
  text: string;
  language_tags: string[];
  critical_entities: CriticalEntity[];
  translated_text?: string | null;
  voice_preserved: boolean;
}

export interface AcousticProcessRequest {
  window_ms: 10 | 25 | 64;
  input_snr_db: number;
  beam_azimuth_deg: number;
  target_azimuth_deg: number;
  spectral_gate_strength: number;
  wearable_mode: boolean;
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

export interface ConsentGrantCreate {
  speaker_id: string;
  speaker_label: string;
  allowed_products: ProductId[];
  scope: 'voice_synthesis' | 'atypical_adaptation' | 'longitudinal_biomarker';
  expires_days: number;
}

export interface ConsentGrantRecord {
  grant_id: string;
  speaker_id: string;
  speaker_label: string;
  allowed_products: string[];
  scope: string;
  status: 'active' | 'revoked' | 'expired';
  created_at: string;
  expires_at: string;
  revoked_at?: string | null;
  sha256_signature: string;
}

export interface ShieldVerifyRequest {
  channel_profile: ChannelProfile;
  calibration_mode: 'uncalibrated_clean_threshold' | 'channel_calibrated';
  watermark_expected: boolean;
  consent_grant_id?: string | null;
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
  decision: 'allow' | 'challenge' | 'block';
  takeaway: string;
}

export interface CareProfileCreate {
  speaker_id: string;
  display_name: string;
  speech_group: 'standard' | 'elderly' | 'dysarthric' | 'post_stroke' | 'pediatric';
  consent_grant_id: string;
  pause_tolerance_ms: number;
}

export interface CareProfileRecord {
  profile_id: string;
  speaker_id: string;
  display_name: string;
  speech_group: string;
  consent_grant_id: string;
  pause_tolerance_ms: number;
  adapter_status: 'baseline' | 'personalized_ready';
  created_at: string;
}

export interface CareCheckinRequest {
  speaking_rate_wpm: number;
  pause_ratio: number;
  harmonic_noise_ratio_db: number;
  recording_snr_db: number;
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

export interface CareParityGroup {
  group: string;
  baseline_wer_pct: number;
  adapted_wer_pct: number;
}

export interface CareParityReport {
  mode: ExecutionMode;
  baseline_pooled_wer_pct: number;
  baseline_worst_group_ratio: number;
  adapted_worst_group_ratio: number;
  groups: CareParityGroup[];
  lab_anchor: string;
  takeaway: string;
}

export interface BridgeCurationRequest {
  confidence_threshold: number;
  stratified_quota_enabled: boolean;
}

export interface BridgeCurationResponse {
  mode: ExecutionMode;
  confidence_threshold: number;
  stratified_quota_enabled: boolean;
  label_accuracy_pct: number;
  regional_accent_share_pct: number;
  passes_accent_floor_25pct: boolean;
  takeaway: string;
}

export interface EvalGateResult {
  lab_id: string;
  topic: string;
  fundamental_limit: string;
  status: 'PASS' | 'FAIL';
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
  overall_status: 'PASS' | 'FAIL';
  sha256_digest: string;
  gates: EvalGateResult[];
}

export interface SpineLayer {
  id: string;
  name: string;
  service: string;
  themes: string[];
  labs: string[];
  fundamental_limits: string[];
}

export interface ProductSpecSummary {
  id: ProductId;
  name: string;
  title: string;
  route: string;
  spec_path: string;
  spine_layers: string[];
  themes: string[];
  trend_ids: string[];
  architecture_ids: string[];
  lab_ids: string[];
  mml_packets: string[];
  deep_surveys: string[];
  fundamental_limits: string[];
  design_targets: Record<string, number | string>;
}

export interface PlatformOverview {
  platform_name: string;
  proposed_repo_name: string;
  mode: ExecutionMode;
  claim_boundary: string;
  research_counts: {
    themes: number;
    subthemes: number;
    concepts: number;
    trends: number;
    architectures: number;
    labs_passed: number;
    labs_total: number;
  };
  spine_layers: SpineLayer[];
  products: ProductSpecSummary[];
}

export interface WhyLadder {
  what_changed?: string;
  why_it_helps?: string;
  why_that_matters?: string;
  fundamental_limit?: string;
  simple_picture?: string;
  disproof_test?: string;
}

export interface MmlPacketSummary {
  id: string;
  title: string;
  review_status: string;
  claims_allowed: boolean;
  source_path: string;
  source_sha256: string;
  fundamental_limit: string;
  why_ladder: WhyLadder;
  everyday_words: string[];
  plain_answer: string;
}

export interface LabRecord {
  lab_id: string;
  topic: string;
  fundamental_limit: string;
  passed: boolean;
  metrics: Record<string, unknown>;
  takeaway: string;
}

export interface TraceabilityBundle {
  platform_name: string;
  claim_boundary: string;
  products: ProductSpecSummary[];
  labs_by_id: Record<string, LabRecord>;
  trends_by_id: Record<string, { id: string; title?: string; name?: string; summary?: string }>;
  architectures_by_id: Record<string, { id: string; name?: string; summary?: string }>;
  mml_packets: Record<string, MmlPacketSummary>;
}

export type SampleWavKind = 'dual_tone_noisy' | 'speech_cadence';

export interface ProcessWavRequest {
  wav_b64?: string;
  use_sample?: boolean;
  sample_kind?: SampleWavKind;
  window_ms: 10 | 25 | 64;
  gate_strength: number;
}

export interface ProcessWavResponse {
  sample_rate: number;
  duration_s: number;
  window_ms: number;
  gate_strength: number;
  input_rms_db: number;
  output_rms_db: number;
  estimated_snr_gain_db: number;
  spectrum_before: number[];
  spectrum_after: number[];
  resolved_peaks: number[];
  resolves_close_tones: boolean;
  processed_wav_b64: string;
  original_wav_b64: string;
}

export interface DegradeWavRequest {
  wav_b64?: string;
  use_sample?: boolean;
  sample_kind?: SampleWavKind;
}

export interface DegradeWavResponse {
  original_sr: number;
  codec_sr: number;
  companding: string;
  duration_s: number;
  signal_distortion_db: number;
  degraded_wav_b64: string;
  original_wav_b64: string;
  takeaway: string;
}

export interface ProviderAdapterInfo {
  adapter_id: string;
  mode: string;
  provider_name: string;
  configured: boolean;
  requires_gpu: boolean;
  capabilities?: string[];
  missing_env?: string[];
}

export interface ProvidersStatus {
  requested_mode: string;
  active_mode: string;
  active_adapter: string;
  active_provider_name: string;
  live_model_ready: boolean;
  faster_whisper_installed?: boolean;
  real_biomarker_dsp?: boolean;
  fallback_active: boolean;
  fallback_reason?: string | null;
  adapters: ProviderAdapterInfo[];
}

export interface TranscribeWavRequest {
  wav_b64?: string;
  use_sample?: boolean;
  sample_kind?: SampleWavKind;
  entity_lock?: boolean;
  reference_hint?: string | null;
}

export interface TranscribeWavResponse {
  engine: string;
  duration_s: number;
  voiced_segments: number;
  estimated_syllables: number;
  transcript: string;
  critical_entities: CriticalEntity[];
  entity_lock: boolean;
  latency_ms: number;
  original_wav_b64?: string;
}

export interface AnalyzeCareWavRequest {
  wav_b64?: string;
  use_sample?: boolean;
  sample_kind?: SampleWavKind;
  profile_id?: string | null;
}

export interface AnalyzeCareWavResponse {
  engine: string;
  sample_rate: number;
  duration_s: number;
  f0_hz: number;
  jitter_pct: number;
  pause_ratio: number;
  speaking_rate_wpm: number;
  harmonic_noise_ratio_db: number;
  recording_snr_db: number;
  recording_quality_ok: boolean;
  confound_warning?: string | null;
  voiced_frames: number;
  total_frames: number;
  voiced_segments: number;
  estimated_syllables: number;
  checkin?: CareCheckinResponse | null;
  original_wav_b64?: string;
}

export interface ChapterSection {
  heading: string;
  level: number;
  body: string;
}

export interface ChapterConcept {
  id: string;
  name: string;
  definition: string;
  boundary: string;
  positive_example: string;
  negative_example: string;
  subtheme_id: string;
  subtheme_name: string;
  theme_id: string;
  chapter_slug: string;
  chapter_index: number;
}

export interface ChapterMml {
  id: string;
  title: string;
  question_and_purpose: string;
  everyday_words: string[];
  layer_1_plain_answer: string;
  fundamental_limit: string;
  why_ladder: WhyLadder;
  familiar_situation: {
    example?: string;
    what_analogy_does_not_preserve?: string;
  };
  transfer: {
    scenario?: string;
    question?: string;
  };
  rubric: {
    strong?: string;
    partial?: string;
    misconception?: string;
  };
  precise_terms: Array<{ term: string; plain_anchor: string }>;
  verification_lab: string;
  source_sha256: string;
  review_status: string;
  claims_allowed: boolean;
}

export interface CourseChapter {
  slug: string;
  index: number;
  title: string;
  theme_id: string;
  theme_name: string;
  meta_line: string;
  word_count: number;
  source_path: string;
  source_sha256: string;
  sections: ChapterSection[];
  concept_count: number;
  concepts: ChapterConcept[];
  notebooklm_writeup: string;
  notebooklm_source_path?: string | null;
  mml: ChapterMml;
}

export interface CourseChaptersData {
  generated_from: string;
  claim_boundary: string;
  chapter_count: number;
  concept_count: number;
  chapters: CourseChapter[];
  concepts: ChapterConcept[];
}

export interface SotaSourcePin {
  path: string;
  sha256: string;
}

export interface SotaConcept {
  id: string;
  name: string;
  definition: string;
  boundary: string;
}

export interface SotaSubtheme {
  id: string;
  name: string;
  question: string;
  derivation_boundary: string;
  derivation_evidence: string;
  concepts: SotaConcept[];
  approach_ids: string[];
}

export interface SotaTheme {
  index: number;
  id: string;
  name: string;
  question: string;
  ordinary_problem: string;
  naive_failure: string;
  recurring_move: string;
  tradeoff: string;
  baseline_anchor_text: string;
  chapter_slug: string;
  mml_target: string;
  subthemes: SotaSubtheme[];
}

export interface SotaSignalLens {
  summary: string;
  source_ids: string[];
}

export interface SotaSubtrend {
  id: string;
  name: string;
  stage: 'research' | 'lab_prototype' | 'shipping' | string;
  linked_subtheme_id: string;
  what_is_shifting: string;
  why_it_happens: string;
  real_speech_moment: string;
  what_still_breaks: string;
}

export interface SotaApproach {
  id: string;
  name: string;
  theme_id: string;
  chapter_slug: string;
  subtheme_ids: string[];
  maturity: string;
  direction: string;
  bottleneck_solved: string;
  academia_signal: SotaSignalLens;
  lab_signal: SotaSignalLens;
  industry_signal: SotaSignalLens;
  academia_vs_industry_gap: string;
  open_limits: string;
  subtrends?: SotaSubtrend[];
}

export interface SotaArchitecture {
  id: string;
  name: string;
  best_for: string;
  pipeline: string;
  latency_ms: Record<string, number>;
  cost_band: string;
  tool_reliability: string;
  barge_in: string;
  failure_modes: string[];
  reference_stacks: string[];
  theme_ids: string[];
}

export interface SotaLandscapeData {
  generated_from: string;
  claim_boundary: string;
  architectures_claim_boundary: string;
  subtrend_count?: number;
  sources: {
    taxonomy: SotaSourcePin;
    trends: SotaSourcePin;
    architectures: SotaSourcePin;
  };
  counts: {
    themes: number;
    subthemes: number;
    concepts: number;
    approaches: number;
    subtrends?: number;
    architectures: number;
  };
  maturity_scale: string[];
  themes: SotaTheme[];
  approaches: SotaApproach[];
  architectures: SotaArchitecture[];
}

export interface StressWavRequest {
  wav_b64?: string | null;
  use_sample?: boolean;
  sample_kind?: SampleWavKind;
  reverb_rt60_s: number;
  packet_loss_pct: number;
  noise_snr_db: number;
  phone_codec: boolean;
}

export interface StressWavResponse {
  original_wav_b64: string;
  stressed_wav_b64: string;
  reverb_rt60_s: number;
  packet_loss_pct: number;
  noise_snr_db: number;
  phone_codec: boolean;
  dropped_frames: number;
  total_frames: number;
  estimated_snr_drop_db: number;
  takeaway: string;
}

export interface D3ThemeSummary {
  theme_id: string;
  theme_name: string;
  chapter_slug: string;
  count: number;
}

export interface D3PaperItem {
  paper_id: string;
  title: string;
  paper_url: string;
  pdf_url: string;
  theme_id: string;
  theme_name: string;
  chapter_slug: string;
  subtheme_id: string;
  subtheme_name: string;
  concept_id: string;
  problem: string;
  why_hard: string;
  method: string;
  findings: string;
  limitations: string;
  pdf_sha256: string;
  page_count: number | null;
}

export interface D3PapersData {
  generated_from: string;
  source_path: string;
  source_sha256: string;
  claim_boundary: string;
  total_corpus_records: number;
  d3_count: number;
  d2_count: number;
  themes_summary: D3ThemeSummary[];
  papers: D3PaperItem[];
}

export interface EcosystemRepoItem {
  repo: string;
  role: string;
  theme_id: string;
  theme_name: string;
  chapter_slug: string;
  url: string;
  stars: number;
  forks: number;
  open_issues: number;
  license: string;
  pushed_at: string;
  latest_release: string;
  latest_release_date: string;
}

export interface ArxivExamplePaper {
  id: string;
  title: string;
  published: string;
  url: string;
}

export interface ArxivSliceItem {
  id: string;
  theme_id: string | null;
  theme_name: string;
  chapter_slug: string;
  label: string;
  counts: Record<string, number>;
  yoy_2024_2025_pct: number | null;
  yoy_2025_2026_pct: number | null;
  recent_examples: ArxivExamplePaper[];
}

export interface EcosystemFrontierData {
  generated_from: string;
  sources: {
    github: { path: string; sha256: string; captured_at: string };
    arxiv: { path: string; sha256: string; captured_at: string };
  };
  claim_boundaries: {
    github: string;
    arxiv: string;
  };
  github: {
    source: string;
    captured_at: string;
    repo_count: number;
    total_stars: number;
    repos: EcosystemRepoItem[];
  };
  arxiv: {
    source: string;
    captured_at: string;
    base_category: string;
    years: number[];
    slice_count: number;
    slices: ArxivSliceItem[];
  };
}

export type KeynoteChartKind =
  | 'taxonomy-overview'
  | 'pillar-distribution'
  | 'window-resolution'
  | 'snr-gain'
  | 'wer-vs-entity'
  | 'turn-latency'
  | 'codec-tokens'
  | 'subgroup-disparity'
  | 'accent-retention'
  | 'spoof-drift'
  | 'sota-maturity'
  | 'architecture-latency'
  | 'fundamental-limits'
  | 'claim-boundary';

export interface ConceptDeepWhyDetail {
  why_it_is_a_problem: string;
  why_it_is_challenging: string;
  why_solution_works: string;
  everyday_picture: string;
  disproof_check: string;
}

export interface ConceptDeepWhyEntry {
  concept_id: string;
  name: string;
  definition: string;
  pillar_slug: string;
  pillar_topic: string;
  theme_id: string;
  theme_name: string;
  subtheme_id: string;
  subtheme_name: string;
  fundamental_limit: string;
  deep_why: ConceptDeepWhyDetail;
}

export interface WhitepaperSourceManifestItem {
  path: string;
  sha256: string;
  inspection_scope: string;
}

export interface WhitepaperSubtheme {
  subtheme_id: string;
  subtheme_name: string;
  concept_ids: string[];
}

export interface WhitepaperLabProof {
  lab_id: string;
  topic: string;
  fundamental_limit: string;
  status: string;
  metrics: {
    title?: string;
    rows?: Array<Record<string, unknown>>;
    [key: string]: unknown;
  };
  takeaway: string;
}

export interface WhitepaperSotaTrend {
  id: string;
  name: string;
  theme_id: string;
  subtheme_ids: string[];
  maturity: string;
  direction: string;
  bottleneck_solved: string;
  academia_summary: string;
  lab_summary: string;
  industry_summary: string;
  academia_vs_industry_gap: string;
  open_limits: string[] | string;
  subtrends?: SotaSubtrend[];
}

export interface WhitepaperSurveySummary {
  interspeech_2025_placements: number;
  interspeech_2025_d3_full_papers: number;
  core_question: string;
  ordinary_problem: string;
  failed_shortcut: string;
  recurring_move: string;
  core_tradeoff: string;
}

export interface WhitepaperAnalogy {
  example: string;
  what_analogy_does_not_preserve: string;
}

export interface WhitepaperTransferPuzzle {
  scenario: string;
  question: string;
  rubric: {
    strong: string;
    partial: string;
    misconception: string;
  };
}

export interface WhitepaperChapter {
  chapter_no: number;
  slug: string;
  pillar_slug: string;
  theme_id: string;
  title: string;
  subtitle: string;
  illustration_path: string;
  gallery_illustrations?: string[];
  fundamental_limit: string;
  interspeech_2025_placements: number;
  interspeech_2025_d3_full_papers: number;
  concept_count: number;
  big_question: string;
  plain_answer: string;
  everyday_words: string[];
  why_ladder: WhyLadder;
  analogy: WhitepaperAnalogy;
  transfer_puzzle: WhitepaperTransferPuzzle;
  survey_summary?: WhitepaperSurveySummary;
  subthemes: WhitepaperSubtheme[];
  lab_proof?: WhitepaperLabProof | null;
  sota_trends: WhitepaperSotaTrend[];
  source_sha256: string;
  claim_boundary: string;
  review_status: string;
  claims_allowed: boolean;
}

export interface KeynoteSlideKeyFigure {
  value: string;
  label: string;
  context: string;
}

export interface KeynoteSlide {
  slide_no: number;
  kicker: string;
  title: string;
  subtitle: string;
  bullets: string[];
  key_figure: KeynoteSlideKeyFigure;
  illustration_path: string;
  chart_kind: KeynoteChartKind;
  speaker_notes: string;
  verified_source: string;
}

export interface ConceptDeepWhyBundle {
  schema_version: string;
  metadata: {
    domain_id: string;
    title: string;
    review_status: string;
    claims_allowed: boolean;
    inspection_scope: string;
    claim_boundary: string;
    source_manifest: WhitepaperSourceManifestItem[];
  };
  counts: {
    pillars: number;
    subthemes: number;
    concepts: number;
    whitepaper_chapters: number;
    keynote_slides: number;
    trends: number;
    subtrends?: number;
    architectures: number;
    labs: number;
    labs_passed: number;
    interspeech_2025_placements: number;
    interspeech_2025_d3_full_papers: number;
  };
  concepts: ConceptDeepWhyEntry[];
  whitepaper_chapters: WhitepaperChapter[];
  keynote_slides: KeynoteSlide[];
  trends: WhitepaperSotaTrend[];
  architectures: SotaArchitecture[];
  labs: WhitepaperLabProof[];
}
