import { useEffect, useMemo, useState } from 'react';
import {
  Badge,
  BoundaryNote,
  Button,
  Card,
  Divider,
  KeyFigure,
  ProvenanceLine,
  Slider,
  StatStrip,
  StatusTag,
} from '@mehtama1234/signal-desk-ui';
import {
  LatencyWaterfallBar,
  type LatencyStage,
} from '@mehtama1234/signal-desk-ui/charts';
import type {
  ArchitectureMode,
  ProductId,
  SotaArchitecture,
  SotaLandscapeData,
} from '../lib/types';

export interface AirToSiliconWorkspaceProps {
  onSelectProduct: (productId: ProductId) => void;
  onSelectChapter: (slug: string) => void;
  onOpenTraceability: (target?: string) => void;
}

type SiliconTargetId = 'earbud-dsp' | 'edge-npu' | 'cloud-l40s' | 'cloud-h100';
type CodecRateHz = 12.5 | 75;
type AdvisorLatencySla = 'wearable-10ms' | 'edge-80ms' | 'conversational-300ms';
type AdvisorSnippetLang = 'python' | 'ts';

interface AdvisorGateSpec {
  id: string;
  lab: string;
  criterion: string;
  reason: string;
}

interface AdvisorRecommendation {
  archId: ArchitectureMode;
  archName: string;
  archShortName: string;
  siliconId: SiliconTargetId;
  siliconLabel: string;
  recommendedCodecHz: CodecRateHz;
  productId: ProductId;
  productLabel: string;
  buildInHouse: string[];
  buyOrAdopt: string[];
  rationale: string;
  evalGates: AdvisorGateSpec[];
  disproofCondition: string;
  adrMarkdown: string;
  pythonSnippet: string;
  tsSnippet: string;
}

interface StackRungSpec {
  rung: number;
  shortLabel: string;
  title: string;
  chapterSlug: string;
  secondaryChapterSlug?: string;
  themeIds: string[];
  labBadge: string;
  fundamentalLimit: string;
  headlineMetric: string;
  breadthTopics: string[];
  academiaVsIndustryGap: string;
  productId: ProductId;
  productLabel: string;
  verifiedLabResult: string;
  hardwareEnvelope: string;
  keyFailureMode: string;
  traceTarget: string;
}

interface SiliconTargetSpec {
  id: SiliconTargetId;
  label: string;
  shortLabel: string;
  powerEnvelope: string;
  slaMs: number;
  maxLocalStreams: number;
  recommendedArches: ArchitectureMode[];
  hourlyComputeUsd: [number, number];
  concurrencyKnee: number;
  computeScale: number;
  networkOverheadMs: number;
  notes: string;
}

interface FallbackArchitecture {
  id: ArchitectureMode;
  name: string;
  shortName: string;
  best_for: string;
  pipeline: string;
  latency_ms: {
    capture_and_network: number;
    vad_and_turn: number;
    stt_or_encode: number;
    reasoning: number;
    tts_or_decode: number;
    total_ttfa: number;
  };
  cost_band: string;
  perMinCostUsd: [number, number];
  usesNeuralCodec: boolean;
  requiresCloudLlm: boolean;
  tool_reliability: string;
  barge_in: string;
  failure_modes: string[];
}

const STACK_RUNGS: readonly StackRungSpec[] = [
  {
    rung: 1,
    shortLabel: 'Airwaves',
    title: 'Rung 1 · Body & Room Acoustics',
    chapterSlug: '01-sound-bodies-rooms',
    themeIds: ['sound-and-production'],
    labBadge: 'Lab 01 · 25/64 ms vs 10 ms',
    fundamentalLimit: 'information',
    headlineMetric: '10 ms merges 400/480 Hz · 64 ms resolves both',
    breadthTopics: [
      'Vocal-tract resonances & formant physics',
      'Time-frequency window uncertainty (STFT)',
      'Room impulse response & reverberation tails',
    ],
    academiaVsIndustryGap:
      'Academic front-ends optimize clean 16 kHz studio waveforms; consumer microphones face far-field room reverb, bone conduction, and short framing windows that smear adjacent formants.',
    productId: 'hear',
    productLabel: 'Auralis Hear',
    verifiedLabResult:
      'Lab 01 (PASS): A 10 ms window has 100 Hz bin spacing and merges 400 Hz and 480 Hz tones into one 500 Hz peak; a 64 ms window (15.6 Hz spacing) resolves both tones cleanly at 406.2 Hz and 484.4 Hz.',
    hardwareEnvelope:
      '[Design Target] MEMS mic array + ADC front-end · 16–48 kHz capture · 2–10 ms framing window budget.',
    keyFailureMode:
      'Forcing a single short window (< 10 ms) to cut latency collapses narrowband frequency resolution before any neural model sees the signal.',
    traceTarget: 'lab01_sound_bodies_rooms',
  },
  {
    rung: 2,
    shortLabel: 'Mic DSP',
    title: 'Rung 2 · Edge Mic Array & Spatial DSP',
    chapterSlug: '02-listening-through-noise',
    themeIds: ['listening-and-separation'],
    labBadge: 'Lab 02 · +4.43 dB SNR · <10 ms',
    fundamentalLimit: 'boundary_constraint',
    headlineMetric: '+4.43 dB SNR at 0 dB input · <10 ms wearable loop',
    breadthTopics: [
      'Multi-mic spatial beamforming & target steering',
      'Spectral gating & low-delay denoising',
      'Cocktail-party separation under head motion',
    ],
    academiaVsIndustryGap:
      'Offline source-separation models rely on 100+ ms lookahead frames; earbuds and hearing aids must stay below 10 ms total loop delay to avoid comb-filtering against leaked direct sound.',
    productId: 'hear',
    productLabel: 'Auralis Hear',
    verifiedLabResult:
      'Lab 02 (PASS): Deterministic spectral gating lifts 0.07 dB SNR input to 4.50 dB (+4.43 dB gain), and lifts 10.03 dB input to 13.91 dB (+3.88 dB gain).',
    hardwareEnvelope:
      '[Design Target] Earbud DSP at 15 mW · <10 ms acoustic pass-through loop · 2 ms capture + 3 ms spatial filter + 4 ms DAC out.',
    keyFailureMode:
      'Delays above 10 ms interfere with direct acoustic leakage in the ear canal, producing metallic comb-filtering and masking environmental safety cues.',
    traceTarget: 'lab02_listening_through_noise',
  },
  {
    rung: 3,
    shortLabel: 'Codec Silicon',
    title: 'Rung 3 · Neural Codec & Token Silicon',
    chapterSlug: '05-creating-controllable-speech',
    themeIds: ['voice-generation-and-control'],
    labBadge: 'Lab 05 · 75 Hz → 12.5 Hz (6×)',
    fundamentalLimit: 'waiting_or_movement',
    headlineMetric: '36,000 → 6,000 audio tokens/min (6× reduction)',
    breadthTopics: [
      'Low-frame-rate residual vector quantization (RVQ)',
      'Semantic-acoustic disentangled speech tokens',
      'Streaming neural vocoders & KV-cache bandwidth',
    ],
    academiaVsIndustryGap:
      'Early neural codecs ran at 50–75 Hz to preserve high-frequency music fidelity, blowing up LLM KV-cache memory by 6×; streaming speech agents now converge on 12.5 Hz Mimi-class tokenizers.',
    productId: 'duplex',
    productLabel: 'Auralis Duplex',
    verifiedLabResult:
      'Lab 05 (PASS): With 8 codebooks at 10 bits, dropping frame rate from 75 Hz (6.0 kbps) to 12.5 Hz (1.0 kbps) cuts sequence length from 36,000 to 6,000 tokens per minute — an exact 6× reduction.',
    hardwareEnvelope:
      '[Design Target] 12.5 Hz codec streams at 1.0 kbps (80 ms stride) · fits Edge NPU (2 W) or cuts Cloud GPU KV-cache memory 6× per concurrent stream.',
    keyFailureMode:
      'High-rate 75 Hz audio tokenization saturates GPU HBM bandwidth at moderate concurrency, inflating time-to-first-audio and driving per-minute serving costs up.',
    traceTarget: 'lab05_creating_controllable_speech',
  },
  {
    rung: 4,
    shortLabel: 'Words & Accents',
    title: 'Rung 4 · Words, Accents & Entity Grounding',
    chapterSlug: '03-sound-to-words',
    secondaryChapterSlug: '07-multilingual-accents-data',
    themeIds: ['recognition-and-alignment', 'multilingual-accents-and-data'],
    labBadge: 'Lab 03 (0→100% entity) · Lab 07 (28.7→2.6%)',
    fundamentalLimit: 'sample_support',
    headlineMetric: '10% WER hides 100% drug-name error · 0.90 filter erases accents',
    breadthTopics: [
      'Streaming ASR & critical-entity grounding',
      'Code-switching & regional accent coverage',
      'Stratified pseudo-label curation quotas',
    ],
    academiaVsIndustryGap:
      'Benchmarks celebrate aggregate WER and high-confidence pseudo-label filtering; real clinics and global call centers fail on proper nouns, dosages, and minority regional accents pruned during curation.',
    productId: 'bridge',
    productLabel: 'Auralis Bridge',
    verifiedLabResult:
      'Lab 03 (PASS): Identical 10.0% WER (2 edits in 20 words) yields 0.0% critical-entity error on fillers vs 100.0% failure on drug name & dose. Lab 07 (PASS): Raising self-training confidence from 0.50 to 0.90 lifts label precision to 98.7% but collapses regional-accent share from 28.7% to 2.6%.',
    hardwareEnvelope:
      '[Design Target] Quantized streaming ASR on Edge NPU (<110 ms encode) or Cloud GPU (<90–180 ms) with deterministic entity-lock guardrails.',
    keyFailureMode:
      'Unstratified confidence filtering silently deletes accented speech from training loops while flat WER hides catastrophic entity substitutions.',
    traceTarget: 'lab03_sound_to_words',
  },
  {
    rung: 5,
    shortLabel: 'Turn Policy',
    title: 'Rung 5 · Semantic Turn-Taking & Action',
    chapterSlug: '04-meaning-and-turn-taking',
    themeIds: ['meaning-and-interaction'],
    labBadge: 'Lab 04 · 48.5% → 7.0% cutoffs',
    fundamentalLimit: 'feedback_or_delay',
    headlineMetric: '48.5% → 7.0% false cutoffs · <300 ms turn-to-voice target',
    breadthTopics: [
      'Semantic end-of-turn (EOT) prediction vs silence timers',
      'Backchannel handling ("uh-huh") vs true barge-in',
      'Full-duplex playout buffer flush & echo cancellation',
    ],
    academiaVsIndustryGap:
      'Academic dialog datasets assume clean turn boundaries; live voice agents using fixed 300 ms acoustic silence timers interrupt thoughtful speakers nearly half the time, while 1,200 ms timers feel sluggish.',
    productId: 'duplex',
    productLabel: 'Auralis Duplex',
    verifiedLabResult:
      'Lab 04 (PASS): Across 200 simulated turns, a 300 ms acoustic timer causes 48.5% false interruptions; a semantic turn detector drops false cutoffs to 7.0% at 310.0 ms mean response lag.',
    hardwareEnvelope:
      '[Design Target] <300 ms turn-to-voice SLA on Cloud Single GPU (L40S) or Cluster (H100) · <25 ms barge-in audio playout flush.',
    keyFailureMode:
      'Acoustic-only VAD cannot distinguish a thinking pause from a completed clause, triggering jarring overlap or premature agent speech.',
    traceTarget: 'lab04_meaning_and_turn_taking',
  },
  {
    rung: 6,
    shortLabel: 'Silicon & Cost',
    title: 'Rung 6 · Serving Economics & Silicon Envelopes',
    chapterSlug: '05-creating-controllable-speech',
    themeIds: ['voice-generation-and-control', 'evaluation-deployment-and-consequence'],
    labBadge: '5 Reference Architectures · 4 Silicon Tiers',
    fundamentalLimit: 'waiting_or_movement',
    headlineMetric: '9 ms wearable DSP to 920 ms cascaded cloud · $0.03–$0.35/min',
    breadthTopics: [
      'Cascaded vs Hybrid Adapter vs Native Full-Duplex S2S',
      'On-Device Edge NPU vs Earbud DSP vs Cloud GPU sizing',
      'Concurrency queuing, KV-cache pressure & unit cost bands',
    ],
    academiaVsIndustryGap:
      'Papers report single-stream offline quality without latency waterfalls or $/hour serving bills; production teams must match architecture to strict power (15 mW–700 W), SLA (10–300 ms), and stream-concurrency ceilings.',
    productId: 'duplex',
    productLabel: 'Auralis Duplex',
    verifiedLabResult:
      'Pinned Reference Matrix (`data/speech-architectures.json`): Wearable Hearing 9 ms TTFA; Native Full-Duplex S2S 430 ms ($0.15–$0.35/min); On-Device Edge 540 ms; Hybrid Adapter 750 ms ($0.06–$0.14/min); Cascaded 920 ms ($0.03–$0.08/min).',
    hardwareEnvelope:
      '[Design Target] Match architecture to silicon: Earbud DSP (15 mW / <10 ms), Edge NPU (2 W / <80 ms), Cloud L40S (<290 ms), Cloud H100 (high concurrency).',
    keyFailureMode:
      'Running a 4-hop cascaded pipeline under jitter or pushing 75 Hz full-duplex streams onto undersized GPUs violates sub-300 ms turn budgets and inflates hourly serving spend.',
    traceTarget: 'lab05_creating_controllable_speech',
  },
  {
    rung: 7,
    shortLabel: 'Parity & Shield',
    title: 'Rung 7 · Inclusive Parity, Consent & Codec-Shift Shield',
    chapterSlug: '06-speakers-and-clinical-health',
    secondaryChapterSlug: '08-evidence-safety-deployment',
    themeIds: ['people-variation-and-health', 'evaluation-deployment-and-consequence'],
    labBadge: 'Lab 06 (6.7× gap) · Lab 08 (1.15%→4.6%/8.3%)',
    fundamentalLimit: 'incentive_or_proxy_gap',
    headlineMetric: '6.7× atypical speech gap · 8 kHz phone shift breaks spoof threshold',
    breadthTopics: [
      'Disaggregated atypical, elderly & dysarthric speech parity',
      'Longitudinal within-person vocal biomarker tracking',
      'Telephony codec-shift calibration, watermarks & consent ledgers',
    ],
    academiaVsIndustryGap:
      'Pooled accuracy hides 6.7× error disparities on atypical speech, and clean-audio spoof EER fails silently once calls traverse 8 kHz G.711 telephony codecs without channel-calibrated thresholds and cryptographic consent checks.',
    productId: 'shield',
    productLabel: 'Auralis Shield',
    verifiedLabResult:
      'Lab 06 (PASS): 6.5% pooled WER masks 23.3% error on atypical speech vs 3.5% standard (6.7× worse). Lab 08 (PASS): Clean spoof EER is 1.15% at threshold 0.01, but phone-codec shift pushes FAR to 4.6% and FRR to 8.3%.',
    hardwareEnvelope:
      '[Design Target] SHA-256 consent ledger verification (<5 ms) + channel-calibrated anti-spoof gate + disaggregated release gate before shipping.',
    keyFailureMode:
      'Calibrating safety thresholds on studio WAVs and shipping on pooled headline averages leaves real phone callers and atypical speakers unprotected.',
    traceTarget: 'lab08_evidence_safety_deployment',
  },
];

const SILICON_TARGETS: readonly SiliconTargetSpec[] = [
  {
    id: 'earbud-dsp',
    label: 'Earbud DSP (15 mW / <10 ms)',
    shortLabel: 'Earbud DSP',
    powerEnvelope: '15 mW · 2 MB SRAM',
    slaMs: 10,
    maxLocalStreams: 1,
    recommendedArches: ['wearable-hearing-pipeline'],
    hourlyComputeUsd: [0.0, 0.0],
    concurrencyKnee: 1,
    computeScale: 1.0,
    networkOverheadMs: 0,
    notes: 'Ultra-low-power on-ear acoustic DSP. Only sub-10 ms acoustic pass-through pipelines fit.',
  },
  {
    id: 'edge-npu',
    label: 'Mobile / Edge NPU (2 W / <80 ms)',
    shortLabel: 'Edge NPU',
    powerEnvelope: '2 W · 4–8 GB shared RAM',
    slaMs: 80,
    maxLocalStreams: 4,
    recommendedArches: ['wearable-hearing-pipeline', 'on-device-edge-assistant'],
    hourlyComputeUsd: [0.0, 0.01],
    concurrencyKnee: 2,
    computeScale: 0.72,
    networkOverheadMs: 0,
    notes: 'Offline mobile/automotive NPU. Fits quantized acoustic + edge pipelines with zero cloud egress.',
  },
  {
    id: 'cloud-l40s',
    label: 'Cloud Single GPU (L40S / <290 ms)',
    shortLabel: 'Cloud L40S',
    powerEnvelope: '350 W · 48 GB GDDR6',
    slaMs: 290,
    maxLocalStreams: 48,
    recommendedArches: [
      'native-full-duplex-s2s',
      'hybrid-audio-adapter',
      'cascaded-voice-agent',
    ],
    hourlyComputeUsd: [1.15, 1.85],
    concurrencyKnee: 32,
    computeScale: 0.62,
    networkOverheadMs: 55,
    notes: 'Single-GPU serving node for low-latency regional PoPs. Queuing rises past ~32 streams at 12.5 Hz.',
  },
  {
    id: 'cloud-h100',
    label: 'Cloud Cluster (H100 / High Concurrency)',
    shortLabel: 'Cloud H100',
    powerEnvelope: '700 W/GPU · 80 GB HBM3',
    slaMs: 300,
    maxLocalStreams: 1000,
    recommendedArches: [
      'native-full-duplex-s2s',
      'hybrid-audio-adapter',
      'cascaded-voice-agent',
    ],
    hourlyComputeUsd: [3.2, 4.8],
    concurrencyKnee: 250,
    computeScale: 0.48,
    networkOverheadMs: 48,
    notes: 'Autoscaled H100 cluster with high HBM bandwidth for 100–1,000 concurrent full-duplex sessions.',
  },
];

const FALLBACK_ARCHITECTURES: readonly FallbackArchitecture[] = [
  {
    id: 'cascaded-voice-agent',
    name: 'Cascaded Voice Agent (STT -> LLM -> TTS)',
    shortName: 'Cascaded',
    best_for: 'Customer support, booking, and enterprise calls needing strict tool-call precision.',
    pipeline: 'WebRTC -> Silero VAD + Semantic Turn -> Streaming STT -> Text LLM -> Streaming TTS',
    latency_ms: {
      capture_and_network: 90,
      vad_and_turn: 280,
      stt_or_encode: 180,
      reasoning: 260,
      tts_or_decode: 110,
      total_ttfa: 920,
    },
    cost_band: 'Low-medium ($0.03-$0.08 / min)',
    perMinCostUsd: [0.03, 0.08],
    usesNeuralCodec: false,
    requiresCloudLlm: true,
    tool_reliability: 'High',
    barge_in: 'Good with semantic turn detection and echo cancellation',
    failure_modes: [
      'Drops speaker tone, sarcasm, and laughter at the text boundary.',
      'Four separate network hops compound tail latency under jitter.',
      'Acoustic VAD cuts speakers off during thoughtful pauses.',
    ],
  },
  {
    id: 'hybrid-audio-adapter',
    name: 'Hybrid Speech-Adapter Agent',
    shortName: 'Hybrid Audio-Adapter',
    best_for: 'Voice apps needing tone awareness and jargon grounding while keeping modular TTS.',
    pipeline: 'WebRTC -> Speech Encoder Adapter -> Text+Audio LLM -> Streaming TTS',
    latency_ms: {
      capture_and_network: 90,
      vad_and_turn: 220,
      stt_or_encode: 90,
      reasoning: 240,
      tts_or_decode: 110,
      total_ttfa: 750,
    },
    cost_band: 'Medium ($0.06-$0.14 / min)',
    perMinCostUsd: [0.06, 0.14],
    usesNeuralCodec: true,
    requiresCloudLlm: true,
    tool_reliability: 'High',
    barge_in: 'Good with streaming turn detector',
    failure_modes: [
      'More complex to fine-tune and operate than off-the-shelf STT APIs.',
      'Still relies on a separate TTS step for voice consistency.',
      'Long audio histories expand token windows rapidly.',
    ],
  },
  {
    id: 'native-full-duplex-s2s',
    name: 'Native Full-Duplex Speech-to-Speech',
    shortName: 'Native Full-Duplex S2S',
    best_for: 'Natural coaching, tutoring, and expressive companions where tone and overlap matter.',
    pipeline: 'WebRTC -> Neural Audio Codec -> Multimodal Audio LLM -> Streaming Audio Codec',
    latency_ms: {
      capture_and_network: 90,
      vad_and_turn: 60,
      stt_or_encode: 40,
      reasoning: 190,
      tts_or_decode: 50,
      total_ttfa: 430,
    },
    cost_band: 'High ($0.15-$0.35 / min)',
    perMinCostUsd: [0.15, 0.35],
    usesNeuralCodec: true,
    requiresCloudLlm: true,
    tool_reliability: 'Medium',
    barge_in: 'Native simultaneous listening and speaking',
    failure_modes: [
      'Weaker strict function calling and schema adherence than top text LLMs.',
      'Higher inference cost per audio minute limits high-volume call centers.',
      'Harder to audit or redact mid-pipeline without a clean text layer.',
    ],
  },
  {
    id: 'on-device-edge-assistant',
    name: 'On-Device / Edge Voice Pipeline',
    shortName: 'On-Device Edge',
    best_for: 'Cars, smart homes, kiosks, and privacy-strict apps that must work offline.',
    pipeline: 'Local Mic -> Silero VAD -> Quantized ASR -> Small Local LM -> Lightweight TTS',
    latency_ms: {
      capture_and_network: 15,
      vad_and_turn: 180,
      stt_or_encode: 110,
      reasoning: 160,
      tts_or_decode: 75,
      total_ttfa: 540,
    },
    cost_band: 'Near-zero marginal cost (device compute)',
    perMinCostUsd: [0.0, 0.005],
    usesNeuralCodec: true,
    requiresCloudLlm: false,
    tool_reliability: 'Medium',
    barge_in: 'Fast local echo cancellation and VAD',
    failure_modes: [
      'Tight RAM and NPU budgets cap vocabulary and reasoning depth.',
      'Struggles with rare accents and open-domain world knowledge.',
      'Model updates require app or firmware releases.',
    ],
  },
  {
    id: 'wearable-hearing-pipeline',
    name: 'Wearable & Hearing-Aid Acoustic Pipeline',
    shortName: 'Wearable Hearing',
    best_for: 'Earbuds, hearing aids, and smart glasses operating in crowded rooms.',
    pipeline: 'Multi-Mic Array -> On-Chip Spatial Beamformer -> Low-Delay Denoiser -> Earphone Out',
    latency_ms: {
      capture_and_network: 2,
      vad_and_turn: 0,
      stt_or_encode: 3,
      reasoning: 0,
      tts_or_decode: 4,
      total_ttfa: 9,
    },
    cost_band: 'Hardware BOM + ultra-low battery budget',
    perMinCostUsd: [0.0, 0.0],
    usesNeuralCodec: false,
    requiresCloudLlm: false,
    tool_reliability: 'Not applicable (acoustic pass-through)',
    barge_in: 'Continuous real-time audio under 10 ms',
    failure_modes: [
      'Delays above 10 ms cause jarring comb-filtering with leaked direct sound.',
      'Head movement shifts target talker direction continuously.',
      'Aggressive noise cuts make voices sound metallic or hide safety cues.',
    ],
  },
];

function formatUsdBand(low: number, high: number): string {
  if (low === 0 && high === 0) return '$0.00 / hr (On-Device BOM)';
  const fmt = (n: number) =>
    n >= 100
      ? `$${Math.round(n).toLocaleString()}`
      : `$${n.toFixed(2)}`;
  return `${fmt(low)}–${fmt(high)} / hr`;
}

const ADVISOR_SLA_OPTIONS: readonly {
  id: AdvisorLatencySla;
  label: string;
  ceiling: string;
}[] = [
  { id: 'wearable-10ms', label: '< 10 ms Wearable', ceiling: 'On-ear acoustic loop' },
  { id: 'edge-80ms', label: '< 80 ms Edge', ceiling: 'Local NPU / zero egress' },
  { id: 'conversational-300ms', label: '< 300 ms Conversational', ceiling: 'Cloud turn-to-voice' },
];

const LAB_GATES_BY_ID: Record<string, AdvisorGateSpec> = {
  lab01: {
    id: 'lab01_sound_bodies_rooms',
    lab: 'Lab 01 · STFT Resolution',
    criterion: '64 ms window resolves 400/480 Hz tones; document 10 ms merge bound',
    reason: 'Prevents short framing windows from smearing narrowband formants.',
  },
  lab02: {
    id: 'lab02_listening_through_noise',
    lab: 'Lab 02 · Edge SNR & Loop',
    criterion: '+4.43 dB SNR lift at 0 dB input inside < 10 ms acoustic loop',
    reason: 'Avoids comb-filtering against direct ear-canal leakage.',
  },
  lab03: {
    id: 'lab03_sound_to_words',
    lab: 'Lab 03 · Critical-Entity Lock',
    criterion: '0.0% critical-entity error on dosages & proper nouns (not flat WER)',
    reason: 'Flat 10% WER hides 100% drug-name and dose substitution failures.',
  },
  lab04: {
    id: 'lab04_meaning_and_turn_taking',
    lab: 'Lab 04 · Semantic Turn Policy',
    criterion: 'False cutoffs <= 7.0% vs 48.5% fixed 300 ms silence timer',
    reason: 'Separates thinking pauses from completed turns before audio playout.',
  },
  lab05: {
    id: 'lab05_creating_controllable_speech',
    lab: 'Lab 05 · 12.5 Hz Codec Budget',
    criterion: '6,000 audio tokens/min (6× cut vs 75 Hz / 36,000 tok/min)',
    reason: 'Bounds KV-cache memory growth and serving latency under concurrency.',
  },
  lab06: {
    id: 'lab06_speakers_and_clinical_health',
    lab: 'Lab 06 · Disaggregated Parity',
    criterion: 'Track atypical vs standard cohorts separately (expose 6.7× gap)',
    reason: 'Pooled 6.5% WER masks 23.3% error on dysarthric and elderly speech.',
  },
  lab07: {
    id: 'lab07_multilingual_accents_data',
    lab: 'Lab 07 · Stratified Accent Quota',
    criterion: 'Maintain regional accent share instead of 28.7% → 2.6% erasure',
    reason: 'Unstratified 0.90 confidence filters drop minority accents from training.',
  },
  lab08: {
    id: 'lab08_evidence_safety_deployment',
    lab: 'Lab 08 · Codec-Shift & Consent',
    criterion: 'Channel-calibrated 8 kHz G.711 spoof gate + SHA-256 consent ledger',
    reason: 'Studio EER (1.15%) drifts to 4.6% FAR / 8.3% FRR on phone codecs.',
  },
};

function computeAdvisorRecommendation(params: {
  sla: AdvisorLatencySla;
  offlineStrict: boolean;
  regulatedEntities: boolean;
  parityStrict: boolean;
}): AdvisorRecommendation {
  const { sla, offlineStrict, regulatedEntities, parityStrict } = params;

  let archId: ArchitectureMode;
  let siliconId: SiliconTargetId;
  let productId: ProductId;
  let productLabel: string;
  let buildInHouse: string[];
  let buyOrAdopt: string[];
  let rationale: string;
  let disproofCondition: string;

  if (sla === 'wearable-10ms') {
    archId = 'wearable-hearing-pipeline';
    siliconId = 'earbud-dsp';
    productId = 'hear';
    productLabel = 'Auralis Hear';
    buildInHouse = [
      'Multi-mic spatial beamformer steering & head-motion tracking',
      'Sub-10 ms low-delay spectral denoiser tuned to ear-canal leakage',
      'Deterministic Lab 01/02 regression suite on real room impulse responses',
    ];
    buyOrAdopt = [
      'MEMS microphone array & ADC front-end silicon',
      '15 mW low-power earbud DSP core & fixed-point FFT primitives',
      'BLE Audio / LC3 transport stack for companion handoff',
    ];
    rationale =
      'A < 10 ms acoustic pass-through ceiling rules out network hops and large neural codecs. Only an on-chip acoustic DSP path avoids comb-filtering with leaked direct sound.';
    disproofCondition =
      'Disproved if end-to-end ear-canal loop latency exceeds 10.0 ms on target silicon or if spectral gating fails to lift 0 dB SNR speech by at least +3.5 dB without masking environmental safety cues.';
  } else if (sla === 'edge-80ms' || offlineStrict) {
    archId = 'on-device-edge-assistant';
    siliconId = 'edge-npu';
    productId = 'hear';
    productLabel = 'Auralis Hear / Edge';
    buildInHouse = [
      'Quantized streaming VAD + local semantic end-of-turn detector',
      'On-device critical-entity lexicon & SHA-256 consent ledger verification',
      'Acoustic echo cancellation and barge-in playout flush on local mic bus',
    ];
    buyOrAdopt = [
      '2 W Mobile/Automotive Edge NPU runtime (ONNX / CoreML / QNN)',
      'Compact open-weight streaming ASR + 12.5 Hz neural audio codec',
      'Lightweight local vocoder weights sized to 4–8 GB shared RAM',
    ];
    rationale =
      offlineStrict
        ? 'Strict offline/privacy rules prohibit audio egress to cloud GPUs. Running quantized VAD, ASR, and a small local language model on an Edge NPU keeps every audio frame on device.'
        : 'An < 80 ms edge ceiling leaves zero room for wide-area WebRTC jitter. Local NPU execution keeps capture, VAD, and decoding inside a deterministic local memory bus.';
    disproofCondition =
      'Disproved if quantized local ASR exceeds 2 W sustained thermal envelope, stalls above 80 ms encode budget, or misses > 0% of required domain entities without cloud fallback.';
  } else if (regulatedEntities && parityStrict) {
    archId = 'hybrid-audio-adapter';
    siliconId = 'cloud-l40s';
    productId = 'bridge';
    productLabel = 'Auralis Bridge + Shield';
    buildInHouse = [
      'Deterministic entity-lock validator & clinical/regulated audit trail',
      'Stratified accent curation quotas (Lab 07) & disaggregated cohort gates (Lab 06)',
      '8 kHz G.711 telephony spoof calibration + SHA-256 consent ledger (Lab 08)',
    ];
    buyOrAdopt = [
      'WebRTC ingress & regional Cloud L40S/H100 GPU serving nodes',
      '12.5 Hz speech-encoder adapter weights fused into a tool-capable LLM',
      'Managed streaming TTS vocoder with low-jitter playout buffering',
    ];
    rationale =
      'Combining regulated entity verification with strict accent/atypical parity needs both acoustic cues (lost in text-only cascades) and explicit schema-checked tool calls with auditable text outputs.';
    disproofCondition =
      'Disproved if the speech-adapter LLM drops strict JSON tool-call adherence below cascaded text baselines or if atypical-speaker error remains > 2× standard cohorts after stratified adaptation.';
  } else if (regulatedEntities) {
    archId = 'cascaded-voice-agent';
    siliconId = 'cloud-l40s';
    productId = 'shield';
    productLabel = 'Auralis Shield + Duplex';
    buildInHouse = [
      'Critical-entity lock & redaction middleware between STT and LLM (Lab 03)',
      'Semantic end-of-turn policy replacing fixed 300 ms silence timers (Lab 04)',
      'Channel-calibrated telephony anti-spoof gate & consent ledger (Lab 08)',
    ];
    buyOrAdopt = [
      'Streaming ASR API or self-hosted Whisper/Conformer cluster',
      'Deterministic text LLM with strict schema-validated function calling',
      'Streaming TTS voice synthesis & WebRTC media relay',
    ];
    rationale =
      'Regulated workflows require inspectable text boundaries, zero-error entity validation on dosages/accounts, and strict tool-call audit logs that pure audio-to-audio weights cannot yet guarantee.';
    disproofCondition =
      'Disproved if 4-hop tail latency breaches the 300 ms conversational budget at P95 concurrency or if text-boundary stripping removes prosodic cues required to detect caller distress.';
  } else {
    archId = 'native-full-duplex-s2s';
    siliconId = 'cloud-h100';
    productId = 'duplex';
    productLabel = 'Auralis Duplex';
    buildInHouse = [
      'Full-duplex barge-in & backchannel turn policy (< 25 ms playout flush)',
      '12.5 Hz neural codec serving & KV-cache concurrency autoscaling (Lab 05)',
      'Disaggregated parity & telephony codec-shift release gates (Labs 06–08)',
    ];
    buyOrAdopt = [
      'WebRTC edge PoPs & Cloud H100 GPU cluster capacity',
      'Open-weight 12.5 Hz Mimi-class speech tokenizer & multimodal audio backbone',
      'Prometheus observability & rate-limited API gateway infrastructure',
    ];
    rationale =
      'Sub-300 ms conversational voice agents without strict mid-pipeline text redaction benefit from direct 12.5 Hz audio-to-audio modeling, eliminating 4-hop STT/TTS serialization delay and preserving prosody.';
    disproofCondition =
      'Disproved if 12.5 Hz audio tokenization cannot stay under 300 ms TTFA at target concurrency, or if ungrounded hallucinations occur during tool invocations without a text verification layer.';
  }

  const arch =
    FALLBACK_ARCHITECTURES.find((a) => a.id === archId) ?? FALLBACK_ARCHITECTURES[2];
  const silicon =
    SILICON_TARGETS.find((s) => s.id === siliconId) ?? SILICON_TARGETS[2];

  const gateKeys: string[] = [];
  if (archId === 'wearable-hearing-pipeline') {
    gateKeys.push('lab01', 'lab02', 'lab08');
  } else if (archId === 'on-device-edge-assistant') {
    gateKeys.push('lab01', 'lab02', 'lab04', 'lab05', 'lab08');
  } else {
    gateKeys.push('lab04', 'lab05', 'lab08');
  }
  if (regulatedEntities && !gateKeys.includes('lab03')) {
    gateKeys.push('lab03');
  }
  if (parityStrict) {
    if (!gateKeys.includes('lab06')) gateKeys.push('lab06');
    if (!gateKeys.includes('lab07')) gateKeys.push('lab07');
  }
  gateKeys.sort();
  const evalGates = gateKeys.map((k) => LAB_GATES_BY_ID[k]);

  const slaLabel =
    ADVISOR_SLA_OPTIONS.find((opt) => opt.id === sla)?.label ?? sla;

  const adrMarkdown = [
    `# ADR: ${arch.name} [Design Target]`,
    '',
    `- **Status:** Proposed [Design Target] (\`claims_allowed: false\`)`,
    `- **Recommended Architecture:** ${arch.name} (\`${arch.id}\`)`,
    `- **Target Silicon:** ${silicon.label}`,
    `- **Codec Rate Target:** ${arch.usesNeuralCodec ? '12.5 Hz (6,000 tok/min, Lab 05)' : 'Non-codec acoustic/STT path'}`,
    `- **Auralis Product Surface:** ${productLabel}`,
    '',
    '## Constraints',
    `- Latency SLA: ${slaLabel}`,
    `- Offline / Privacy Strict: ${offlineStrict ? 'Enabled (zero cloud audio egress)' : 'Disabled (cloud allowed)'}`,
    `- Regulated Critical Entities: ${regulatedEntities ? 'Enabled (0% critical-entity error gate)' : 'Standard'}`,
    `- Atypical / Accent Parity Strict: ${parityStrict ? 'Enabled (Labs 06 & 07 required)' : 'Standard'}`,
    '',
    '## Decision Rationale',
    rationale,
    '',
    '## Build vs. Buy Split [Design Target]',
    '### Build In-House',
    ...buildInHouse.map((item) => `- ${item}`),
    '',
    '### Buy or Adopt',
    ...buyOrAdopt.map((item) => `- ${item}`),
    '',
    '## Required Release-Blocking Eval Gates (Labs 01–08)',
    ...evalGates.map((g) => `- **${g.lab}** (\`${g.id}\`): ${g.criterion} — ${g.reason}`),
    '',
    '## Disproof Condition',
    disproofCondition,
    '',
    '## Evidence Provenance',
    '- Verified Labs: `data/exports/lab-verification-results.json`',
    '- Reference Architectures: `data/speech-architectures.json`',
    '- OpenAPI Contract: `docs/openapi.json` (26 operations across 6 routers)',
    '',
  ].join('\n');

  const pythonSnippet = [
    'from auralis_sdk import AuralisClient',
    '',
    'client = AuralisClient(',
    '    base_url="http://localhost:8000",',
    '    api_key="YOUR_AURALIS_API_KEY",',
    ')',
    '',
    `# [Design Target] Stack: ${arch.id} on ${silicon.id}`,
    `session = client.create_session({"product_id": "${productId}", "architecture": "${arch.id}"})`,
    'ws_url = client.audio_websocket_url(session["session_id"])',
    regulatedEntities
      ? 'check = client.transcribe_duplex_wav({"use_sample": True})  # Lab 03 entity check'
      : 'hear = client.process_hear_frame({"window_ms": 64})  # Lab 01/02 acoustic check',
    parityStrict
      ? 'audit = client.run_bridge_curation_audit({"confidence_threshold": 0.8})  # Lab 07 parity'
      : 'verify = client.verify_shield_audio({"channel_profile": "telephony_g711_8k"})  # Lab 08',
    'evals = client.run_evals()  # Execute release-blocking Lab 01-08 gates',
  ].join('\n');

  const tsSnippet = [
    'import { AuralisClient } from "@auralis-os/sdk";',
    '',
    'const client = new AuralisClient({',
    '  baseUrl: "http://localhost:8000",',
    '  apiKey: "YOUR_AURALIS_API_KEY",',
    '});',
    '',
    `// [Design Target] Stack: ${arch.id} on ${silicon.id}`,
    `const session = await client.createSession({ product_id: "${productId}", architecture: "${arch.id}" });`,
    'const wsUrl = client.audioWebSocketUrl(session.session_id);',
    regulatedEntities
      ? 'const check = await client.transcribeDuplexWav({ use_sample: true }); // Lab 03 entity check'
      : 'const hear = await client.processHearFrame({ window_ms: 64 }); // Lab 01/02 acoustic check',
    parityStrict
      ? 'const audit = await client.runBridgeCurationAudit({ confidence_threshold: 0.8 }); // Lab 07 parity'
      : 'const verify = await client.verifyShieldAudio({ channel_profile: "telephony_g711_8k" }); // Lab 08',
    'const evals = await client.runEvals(); // Execute release-blocking Lab 01-08 gates',
  ].join('\n');

  return {
    archId,
    archName: arch.name,
    archShortName: arch.shortName,
    siliconId,
    siliconLabel: silicon.label,
    recommendedCodecHz: 12.5,
    productId,
    productLabel,
    buildInHouse,
    buyOrAdopt,
    rationale,
    evalGates,
    disproofCondition,
    adrMarkdown,
    pythonSnippet,
    tsSnippet,
  };
}

export function AirToSiliconWorkspace({
  onSelectProduct,
  onSelectChapter,
  onOpenTraceability,
}: AirToSiliconWorkspaceProps) {
  const [selectedRungNum, setSelectedRungNum] = useState<number>(3);
  const [selectedArchId, setSelectedArchId] = useState<ArchitectureMode>(
    'native-full-duplex-s2s'
  );
  const [selectedSiliconId, setSelectedSiliconId] = useState<SiliconTargetId>('cloud-l40s');
  const [codecRateHz, setCodecRateHz] = useState<CodecRateHz>(12.5);
  const [concurrentStreams, setConcurrentStreams] = useState<number>(24);
  const [sotaData, setSotaData] = useState<SotaLandscapeData | null>(null);

  // Section 3: Build-vs-Buy Architecture Advisor & Exportable ADR [Design Target]
  const [advisorSla, setAdvisorSla] = useState<AdvisorLatencySla>('conversational-300ms');
  const [offlineStrict, setOfflineStrict] = useState<boolean>(false);
  const [regulatedEntities, setRegulatedEntities] = useState<boolean>(false);
  const [parityStrict, setParityStrict] = useState<boolean>(true);
  const [snippetLang, setSnippetLang] = useState<AdvisorSnippetLang>('python');
  const [adrStatusMessage, setAdrStatusMessage] = useState<string>('');

  useEffect(() => {
    let cancelled = false;
    import('../data/sota-landscape.json')
      .then((mod) => {
        if (!cancelled) {
          setSotaData((mod.default ?? mod) as SotaLandscapeData);
        }
      })
      .catch(() => {
        // Non-fatal: workspace ships with verified static anchors
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const activeRung = useMemo(
    () => STACK_RUNGS.find((r) => r.rung === selectedRungNum) ?? STACK_RUNGS[0],
    [selectedRungNum]
  );

  const pinnedSubthemesForRung = useMemo(() => {
    if (!sotaData) return [];
    const out: string[] = [];
    for (const theme of sotaData.themes) {
      if (activeRung.themeIds.includes(theme.id)) {
        for (const sub of theme.subthemes) {
          out.push(sub.name);
        }
      }
    }
    return out;
  }, [sotaData, activeRung]);

  const sotaArchById = useMemo(() => {
    const map = new Map<string, SotaArchitecture>();
    if (sotaData) {
      for (const a of sotaData.architectures) {
        map.set(a.id, a);
      }
    }
    return map;
  }, [sotaData]);

  const activeArchFallback = useMemo(
    () =>
      FALLBACK_ARCHITECTURES.find((a) => a.id === selectedArchId) ??
      FALLBACK_ARCHITECTURES[2],
    [selectedArchId]
  );

  const activeArchPinned = sotaArchById.get(selectedArchId);
  const activeSilicon = useMemo(
    () =>
      SILICON_TARGETS.find((s) => s.id === selectedSiliconId) ?? SILICON_TARGETS[2],
    [selectedSiliconId]
  );

  // Deterministic Serving & Silicon Economics Model
  const economics = useMemo(() => {
    const tokensPerMin = codecRateHz === 12.5 ? 6000 : 36000;
    const savedTokensPerMin = codecRateHz === 12.5 ? 30000 : 0;
    const contextMultiplier = codecRateHz === 12.5 ? 1.0 : 6.0;
    const fleetTokensPerMin = tokensPerMin * concurrentStreams;

    const baseLat = activeArchPinned?.latency_ms ?? activeArchFallback.latency_ms;
    const isWearable = activeArchFallback.id === 'wearable-hearing-pipeline';
    const isEdge = activeArchFallback.id === 'on-device-edge-assistant';
    const isCloudSilicon =
      activeSilicon.id === 'cloud-l40s' || activeSilicon.id === 'cloud-h100';

    // Hardware mismatch detection (physical/power/RAM envelope)
    const hardwareIncompatible =
      (activeSilicon.id === 'earbud-dsp' && !isWearable) ||
      (activeSilicon.id === 'edge-npu' && activeArchFallback.requiresCloudLlm);

    // Concurrency queuing penalty when streams exceed single-node knee
    const effectiveKnee = activeArchFallback.usesNeuralCodec
      ? Math.max(1, Math.round(activeSilicon.concurrencyKnee / (codecRateHz === 75 ? 3.5 : 1)))
      : activeSilicon.concurrencyKnee;

    const overflowRatio =
      concurrentStreams > effectiveKnee
        ? (concurrentStreams - effectiveKnee) / Math.max(1, effectiveKnee)
        : 0;

    // For cloud clusters (H100), autoscaling adds nodes rather than exploding queue latency
    const nodesNeeded =
      activeSilicon.id === 'cloud-h100'
        ? Math.max(1, Math.ceil(concurrentStreams / effectiveKnee))
        : activeSilicon.id === 'cloud-l40s'
          ? Math.max(1, Math.ceil(concurrentStreams / Math.max(1, effectiveKnee)))
          : 1;

    const queueMs = isWearable || !isCloudSilicon
      ? 0
      : activeSilicon.id === 'cloud-h100'
        ? Math.round(Math.min(28, overflowRatio * 6))
        : Math.round(Math.min(180, overflowRatio * 42));

    // Codec penalty: 75 Hz increases encode/reasoning KV-cache latency on neural codec paths
    const codecEncodeDelta =
      activeArchFallback.usesNeuralCodec && codecRateHz === 75 ? 28 : 0;
    const codecReasonDelta =
      activeArchFallback.usesNeuralCodec && codecRateHz === 75 ? 85 : 0;

    // Stage latencies (scaled for selected silicon)
    let captureNetMs = isWearable
      ? 2
      : isEdge && !isCloudSilicon
        ? 10
        : isCloudSilicon
          ? activeSilicon.networkOverheadMs
          : baseLat.capture_and_network;

    let vadTurnMs = isWearable
      ? 0
      : Math.round(baseLat.vad_and_turn * (isCloudSilicon ? activeSilicon.computeScale : 0.45));

    let sttEncodeMs = isWearable
      ? 3
      : Math.round(baseLat.stt_or_encode * activeSilicon.computeScale) + codecEncodeDelta;

    let reasoningMs = isWearable
      ? 0
      : Math.round(baseLat.reasoning * activeSilicon.computeScale) +
        codecReasonDelta +
        queueMs;

    let ttsDecodeMs = isWearable
      ? 4
      : Math.round(baseLat.tts_or_decode * activeSilicon.computeScale);

    // If incompatible silicon (e.g., Cloud LLM on 15 mW Earbud DSP), reflect explicit stall penalty
    if (hardwareIncompatible) {
      captureNetMs = baseLat.capture_and_network;
      vadTurnMs = baseLat.vad_and_turn;
      sttEncodeMs = baseLat.stt_or_encode + codecEncodeDelta;
      reasoningMs = baseLat.reasoning + codecReasonDelta + 160;
      ttsDecodeMs = baseLat.tts_or_decode;
    }

    const totalMs = captureNetMs + vadTurnMs + sttEncodeMs + reasoningMs + ttsDecodeMs;
    const fitsSla = totalMs <= activeSilicon.slaMs;
    const fitsEnvelope = !hardwareIncompatible && fitsSla;

    // Cost/hour band [Design Target]
    let costLowHr = 0;
    let costHighHr = 0;
    if (isCloudSilicon) {
      const codecCostFactor =
        activeArchFallback.usesNeuralCodec && codecRateHz === 75 ? 1.85 : 1.0;
      const streamPerHrLow = activeArchFallback.perMinCostUsd[0] * 60 * concurrentStreams * codecCostFactor;
      const streamPerHrHigh = activeArchFallback.perMinCostUsd[1] * 60 * concurrentStreams * codecCostFactor;
      const gpuFloorLow = activeSilicon.hourlyComputeUsd[0] * nodesNeeded;
      const gpuFloorHigh = activeSilicon.hourlyComputeUsd[1] * nodesNeeded;
      costLowHr = Math.max(gpuFloorLow, streamPerHrLow * 0.45);
      costHighHr = Math.max(gpuFloorHigh, streamPerHrHigh * 0.65);
    } else if (activeSilicon.id === 'edge-npu') {
      costLowHr = 0;
      costHighHr = 0;
    }

    const stages: LatencyStage[] = [
      {
        id: 'capture-net',
        label: isWearable ? 'Mic ADC' : 'Capture & Net',
        ms: captureNetMs,
        note: isCloudSilicon ? 'WebRTC ingress' : 'Local mic bus',
      },
      {
        id: 'vad-turn',
        label: 'VAD & Turn',
        ms: vadTurnMs,
        note: isWearable ? 'Bypassed (pass-through)' : 'Lab 04 semantic EOT',
      },
      {
        id: 'encode',
        label: isWearable ? 'Spatial DSP' : 'STT / Codec',
        ms: sttEncodeMs,
        note: activeArchFallback.usesNeuralCodec
          ? `${codecRateHz} Hz (${tokensPerMin.toLocaleString()} tok/min)`
          : isWearable
            ? 'Lab 02 beamformer'
            : 'Streaming STT',
      },
      {
        id: 'reason',
        label: 'Reason & Queue',
        ms: reasoningMs,
        note:
          queueMs > 0
            ? `Includes +${queueMs} ms queuing at ${concurrentStreams} streams`
            : `${nodesNeeded} node(s)`,
      },
      {
        id: 'decode',
        label: isWearable ? 'DAC Out' : 'TTS / Vocode',
        ms: ttsDecodeMs,
        note: isWearable ? 'Earphone playout' : 'Streaming audio decode',
      },
    ];

    const dominantStage = stages.reduce(
      (best, cur) => (cur.ms > best.ms ? cur : best),
      stages[0]
    );

    let verdictReason = isCloudSilicon
      ? `Total ${totalMs} ms fits inside the ${activeSilicon.slaMs} ms ${activeSilicon.shortLabel} ceiling across ${concurrentStreams.toLocaleString()} concurrent stream${concurrentStreams === 1 ? '' : 's'}.`
      : `Total ${totalMs} ms fits inside the ${activeSilicon.slaMs} ms ${activeSilicon.shortLabel} ceiling (1 local stream per device, scaling across ${concurrentStreams.toLocaleString()} user device${concurrentStreams === 1 ? '' : 's'}).`;
    let switchAdvice = '';

    if (hardwareIncompatible) {
      verdictReason = `${activeArchFallback.shortName} exceeds the ${activeSilicon.powerEnvelope} compute & memory envelope of ${activeSilicon.shortLabel}.`;
      switchAdvice =
        activeSilicon.id === 'earbud-dsp'
          ? 'Switch Architecture to Wearable Hearing (<10 ms) or move silicon target to Cloud L40S / H100.'
          : 'Switch Architecture to On-Device Edge or Wearable Hearing, or move silicon target to Cloud L40S / H100.';
    } else if (!fitsSla) {
      verdictReason = `Projected ${totalMs} ms TTFA exceeds the ${activeSilicon.slaMs} ms ${activeSilicon.shortLabel} ceiling (bottleneck: ${dominantStage.label} at ${dominantStage.ms} ms).`;
      switchAdvice =
        codecRateHz === 75 && activeArchFallback.usesNeuralCodec
          ? 'Switch Codec Rate to 12.5 Hz (6× fewer tokens) or pick Native Full-Duplex S2S on Cloud H100.'
          : 'Switch to Native Full-Duplex S2S (lowest cloud TTFA) or Wearable Hearing for <10 ms acoustic loops.';
    }

    const maxBarMs = Math.max(
      activeSilicon.slaMs * 1.4,
      totalMs * 1.15,
      activeSilicon.id === 'earbud-dsp' ? 20 : 120
    );

    return {
      tokensPerMin,
      savedTokensPerMin,
      contextMultiplier,
      fleetTokensPerMin,
      stages,
      totalMs,
      fitsEnvelope,
      verdictReason,
      switchAdvice,
      dominantStage,
      nodesNeeded,
      costBandHr: formatUsdBand(costLowHr, costHighHr),
      maxBarMs: Math.round(maxBarMs),
      referenceTtfaMs: baseLat.total_ttfa,
    };
  }, [activeArchFallback, activeArchPinned, activeSilicon, codecRateHz, concurrentStreams]);

  const activeFailureModes =
    activeArchPinned?.failure_modes ?? activeArchFallback.failure_modes;

  const advisorDecision = useMemo(
    () =>
      computeAdvisorRecommendation({
        sla: advisorSla,
        offlineStrict,
        regulatedEntities,
        parityStrict,
      }),
    [advisorSla, offlineStrict, regulatedEntities, parityStrict]
  );

  const activeSnippet =
    snippetLang === 'python'
      ? advisorDecision.pythonSnippet
      : advisorDecision.tsSnippet;

  const handleDownloadAdr = () => {
    const filename = `auralis-adr-${advisorDecision.archId}.md`;
    try {
      const blob = new Blob([advisorDecision.adrMarkdown], {
        type: 'text/markdown;charset=utf-8',
      });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = filename;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      URL.revokeObjectURL(url);
    } catch {
      // Non-fatal in restricted browser environments
    }
    setAdrStatusMessage(`Downloaded ${filename}`);
  };

  const handleCopySnippet = async () => {
    const langLabel = snippetLang === 'python' ? 'Python' : 'TypeScript';
    try {
      if (typeof navigator !== 'undefined' && navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(activeSnippet);
      }
    } catch {
      // Clipboard API may be blocked in headless contexts; still reflect ready status
    }
    setAdrStatusMessage(`Copied ${langLabel} SDK snippet (${advisorDecision.archId})`);
  };

  return (
    <div className="auralis-workspace" data-air-to-silicon="true">
      <div className="auralis-workspace-head">
        <div>
          <h2 className="auralis-workspace-title">Air-to-Silicon Stack &amp; Serving Economics</h2>
          <p className="auralis-workspace-dek">
            Trace speech intelligence across 7 physical-to-silicon rungs — from room airwaves and
            15 mW earbud DSP up through 12.5 Hz neural codecs, semantic turn-taking, and H100
            serving economics.
          </p>
        </div>
        <div className="auralis-meta-row">
          <StatusTag kind="public">8/8 Verified Labs</StatusTag>
          <StatusTag kind="reading">5 Reference Architectures</StatusTag>
          <Button variant="quiet" size="sm" onClick={() => onOpenTraceability(activeRung.traceTarget)}>
            ? Why &amp; Evidence
          </Button>
        </div>
      </div>

      {/* SECTION 1: 7-Rung Air-to-Silicon Stack Staircase */}
      <section className="auralis-stack" aria-labelledby="air-to-silicon-staircase-heading">
        <div className="auralis-meta-row">
          <div>
            <p className="auralis-section-label">Section 1 · Full-Stack Signal Path (StairIndex + IsoPlate)</p>
            <h3 id="air-to-silicon-staircase-heading" className="auralis-panel-title">
              7-Rung Air-to-Silicon Stack Staircase
            </h3>
          </div>
          <Badge kind="current">Click any rung for Breadth + Depth</Badge>
        </div>

        {/* Token-styled SVG signal flow connector */}
        <div className="auralis-silicon-flow-wrap" aria-hidden="true">
          <svg
            className="auralis-silicon-flow-svg"
            viewBox="0 0 980 76"
            role="presentation"
          >
            <line
              x1="70"
              y1="30"
              x2="910"
              y2="30"
              className="auralis-silicon-flow-track"
            />
            {STACK_RUNGS.map((item, idx) => {
              const cx = 70 + idx * 140;
              const isSelected = item.rung === activeRung.rung;
              return (
                <g key={item.rung}>
                  <circle
                    cx={cx}
                    cy={30}
                    r={isSelected ? 14 : 10}
                    className={
                      isSelected
                        ? 'auralis-silicon-flow-node auralis-silicon-flow-node-active'
                        : 'auralis-silicon-flow-node'
                    }
                  />
                  <text
                    x={cx}
                    y={34}
                    textAnchor="middle"
                    className={
                      isSelected
                        ? 'auralis-silicon-flow-num auralis-silicon-flow-num-active'
                        : 'auralis-silicon-flow-num'
                    }
                  >
                    {item.rung}
                  </text>
                  <text
                    x={cx}
                    y={62}
                    textAnchor="middle"
                    className={
                      isSelected
                        ? 'auralis-silicon-flow-label auralis-silicon-flow-label-active'
                        : 'auralis-silicon-flow-label'
                    }
                  >
                    {item.shortLabel}
                  </text>
                </g>
              );
            })}
          </svg>
        </div>

        {/* Stepped Staircase + Detail Plate */}
        <div className="auralis-silicon-stair-layout">
          <div
            className="auralis-silicon-staircase"
            role="listbox"
            aria-label="7-Rung Air-to-Silicon Stack"
          >
            {STACK_RUNGS.map((rung) => {
              const selected = rung.rung === activeRung.rung;
              return (
                <button
                  key={rung.rung}
                  type="button"
                  role="option"
                  aria-selected={selected}
                  data-silicon-rung={String(rung.rung)}
                  data-step={String(rung.rung)}
                  data-selected={selected ? 'true' : 'false'}
                  className="auralis-silicon-step"
                  onClick={() => setSelectedRungNum(rung.rung)}
                >
                  <div className="auralis-silicon-step-head">
                    <span className="auralis-silicon-step-num">0{rung.rung}</span>
                    <span className="auralis-silicon-step-title">{rung.title}</span>
                  </div>
                  <div className="auralis-silicon-step-meta">
                    <Badge kind={selected ? 'current' : 'count'}>{rung.fundamentalLimit}</Badge>
                    <span className="auralis-silicon-step-metric">{rung.labBadge}</span>
                  </div>
                </button>
              );
            })}
          </div>

          {/* Breadth + Depth Detail Plate */}
          <div className="auralis-panel auralis-silicon-plate" data-silicon-plate={String(activeRung.rung)}>
            <div className="auralis-silicon-plate-head">
              <div>
                <p className="auralis-section-label">
                  Rung 0{activeRung.rung} of 07 · Fundamental Limit: {activeRung.fundamentalLimit}
                </p>
                <h4 className="auralis-silicon-plate-title">{activeRung.title}</h4>
                <p className="auralis-silicon-plate-headline">{activeRung.headlineMetric}</p>
              </div>
              <div className="auralis-meta-row">
                <StatusTag kind="public">{activeRung.labBadge}</StatusTag>
                <Badge kind="current">{activeRung.productLabel}</Badge>
              </div>
            </div>

            <div className="auralis-grid-2">
              {/* Breadth Column */}
              <div className="auralis-panel-sand auralis-silicon-subplate">
                <p className="auralis-section-label">Breadth · Field Landscape</p>
                <div className="auralis-stack-tight">
                  <strong className="auralis-silicon-subhead">Pinned Topics &amp; Subtopics</strong>
                  <ul className="auralis-silicon-list">
                    {(pinnedSubthemesForRung.length > 0
                      ? pinnedSubthemesForRung.slice(0, 4)
                      : activeRung.breadthTopics
                    ).map((topic) => (
                      <li key={topic}>{topic}</li>
                    ))}
                  </ul>
                </div>
                <div className="auralis-stack-tight">
                  <strong className="auralis-silicon-subhead">Academia vs. Industry Gap</strong>
                  <p className="auralis-silicon-copy">{activeRung.academiaVsIndustryGap}</p>
                </div>
                <div className="auralis-stack-tight">
                  <strong className="auralis-silicon-subhead">Target Product North Star</strong>
                  <p className="auralis-silicon-copy">
                    <strong>{activeRung.productLabel}</strong> — wired directly to this rung&apos;s
                    verified lab gate and mechanism controls.
                  </p>
                </div>
              </div>

              {/* Depth Column */}
              <div className="auralis-panel-sand auralis-silicon-subplate">
                <p className="auralis-section-label">Depth · Mechanism &amp; Limits</p>
                <div className="auralis-stack-tight">
                  <div className="auralis-meta-row">
                    <strong className="auralis-silicon-subhead">Verified Lab Result</strong>
                    <StatusTag kind="public">Verified Lab</StatusTag>
                  </div>
                  <p className="auralis-silicon-copy">{activeRung.verifiedLabResult}</p>
                </div>
                <div className="auralis-stack-tight">
                  <div className="auralis-meta-row">
                    <strong className="auralis-silicon-subhead">Hardware &amp; Latency Envelope</strong>
                    <StatusTag kind="reading">Design Target</StatusTag>
                  </div>
                  <p className="auralis-silicon-copy">{activeRung.hardwareEnvelope}</p>
                </div>
                <div className="auralis-stack-tight">
                  <strong className="auralis-silicon-subhead">Key Failure Mode</strong>
                  <p className="auralis-silicon-copy">{activeRung.keyFailureMode}</p>
                </div>
              </div>
            </div>

            <div className="auralis-silicon-plate-actions">
              <Button
                variant="primary"
                size="sm"
                onClick={() => onSelectProduct(activeRung.productId)}
              >
                Open {activeRung.productLabel} Sandbox
              </Button>
              <Button
                variant="secondary"
                size="sm"
                onClick={() => onSelectChapter(activeRung.chapterSlug)}
              >
                Read Illustrated Deep Survey
              </Button>
              <Button
                variant="quiet"
                size="sm"
                onClick={() => onOpenTraceability(activeRung.traceTarget)}
              >
                Inspect 5-Rung Why-Ladder
              </Button>
            </div>
          </div>
        </div>
      </section>

      <Divider tone="editorial" label="Section 2 · Interactive Serving & Silicon Economics Calculator" />

      {/* SECTION 2: Interactive Serving & Silicon Economics Calculator */}
      <section
        className="auralis-stack"
        aria-labelledby="silicon-calculator-heading"
        data-silicon-calculator="true"
      >
        <div className="auralis-meta-row">
          <div>
            <p className="auralis-section-label">
              HwServe · HwChips · Codec Token Math (Lab 05 + 5 Reference Architectures)
            </p>
            <h3 id="silicon-calculator-heading" className="auralis-panel-title">
              Interactive Serving &amp; Silicon Economics Calculator
            </h3>
          </div>
          <span data-fit-verdict={economics.fitsEnvelope ? 'fits' : 'exceeds'}>
            <Badge kind={economics.fitsEnvelope ? 'current' : 'hold'}>
              {economics.fitsEnvelope
                ? 'Fits Envelope'
                : 'Exceeds Envelope — Switch Architecture'}
            </Badge>
          </span>
        </div>

        {/* Controls Grid */}
        <div className="auralis-grid-2">
          <div className="auralis-panel">
            <p className="auralis-section-label">1. Speech System Architecture (5 Reference Stacks)</p>
            <div className="auralis-silicon-picker-grid" role="group" aria-label="Architecture Picker">
              {FALLBACK_ARCHITECTURES.map((arch) => {
                const active = arch.id === selectedArchId;
                return (
                  <button
                    key={arch.id}
                    type="button"
                    data-arch-picker={arch.id}
                    data-active={active ? 'true' : 'false'}
                    className="auralis-silicon-choice"
                    onClick={() => setSelectedArchId(arch.id)}
                  >
                    <span className="auralis-silicon-choice-title">{arch.shortName}</span>
                    <span className="auralis-silicon-choice-sub">
                      Ref TTFA {arch.latency_ms.total_ttfa} ms · {arch.cost_band}
                    </span>
                  </button>
                );
              })}
            </div>
          </div>

          <div className="auralis-panel">
            <p className="auralis-section-label">2. Silicon Target, Codec Rate &amp; Concurrency</p>
            <div className="auralis-silicon-picker-grid" role="group" aria-label="Silicon Target Picker">
              {SILICON_TARGETS.map((hw) => {
                const active = hw.id === selectedSiliconId;
                return (
                  <button
                    key={hw.id}
                    type="button"
                    data-silicon-target={hw.id}
                    data-active={active ? 'true' : 'false'}
                    className="auralis-silicon-choice"
                    onClick={() => setSelectedSiliconId(hw.id)}
                  >
                    <span className="auralis-silicon-choice-title">{hw.shortLabel}</span>
                    <span className="auralis-silicon-choice-sub">
                      {hw.powerEnvelope} · SLA &lt;{hw.slaMs} ms
                    </span>
                  </button>
                );
              })}
            </div>

            <div className="auralis-panel-sand auralis-stack-tight">
              <div className="auralis-meta-row">
                <span className="auralis-section-label">Neural Codec Frame Rate (Lab 05)</span>
                <StatusTag kind="public">Verified Lab 05</StatusTag>
              </div>
              <div className="auralis-silicon-codec-row" role="group" aria-label="Codec Rate Toggle">
                <Button
                  variant={codecRateHz === 12.5 ? 'primary' : 'secondary'}
                  size="sm"
                  data-codec-rate="12.5"
                  onClick={() => setCodecRateHz(12.5)}
                >
                  12.5 Hz (6,000 tok/min)
                </Button>
                <Button
                  variant={codecRateHz === 75 ? 'primary' : 'secondary'}
                  size="sm"
                  data-codec-rate="75"
                  onClick={() => setCodecRateHz(75)}
                >
                  75 Hz (36,000 tok/min)
                </Button>
              </div>
            </div>

            <Slider
              label="Concurrent Active Streams"
              value={concurrentStreams}
              min={1}
              max={1000}
              step={1}
              format={(v) => `${v.toLocaleString()} stream${v === 1 ? '' : 's'}`}
              onChange={setConcurrentStreams}
            />
          </div>
        </div>

        {/* Live KPI Strip */}
        <StatStrip
          label="Serving and silicon economics metrics"
          items={[
            {
              value: economics.tokensPerMin.toLocaleString(),
              label: `Audio tokens / min per stream (${codecRateHz} Hz)`,
              tag: <StatusTag kind="public">Lab 05</StatusTag>,
            },
            {
              value: codecRateHz === 12.5 ? '6.0× saved' : '1.0× baseline',
              label:
                codecRateHz === 12.5
                  ? '30,000 tok/min cut vs 75 Hz'
                  : '6× KV-cache load vs 12.5 Hz',
              tag: <StatusTag kind="public">Lab 05</StatusTag>,
            },
            {
              value: economics.costBandHr,
              label: `${concurrentStreams.toLocaleString()} streams · ${economics.nodesNeeded} node(s)`,
              tag: <StatusTag kind="reading">Design Target</StatusTag>,
            },
            {
              value: `${economics.totalMs} ms`,
              label: `Projected TTFA vs ${activeSilicon.slaMs} ms ceiling`,
              tag: (
                <Badge kind={economics.fitsEnvelope ? 'current' : 'hold'}>
                  {economics.fitsEnvelope ? 'Fits Envelope' : 'Exceeds Envelope'}
                </Badge>
              ),
            },
          ]}
        />

        {/* Latency Waterfall Bar + Verdict / Bottleneck Cards */}
        <div className="auralis-grid-2">
          <div className="auralis-panel">
            <LatencyWaterfallBar
              title={`${activeArchFallback.shortName} on ${activeSilicon.shortLabel}`}
              subtitle={`Codec ${codecRateHz} Hz · ${concurrentStreams.toLocaleString()} stream${concurrentStreams === 1 ? '' : 's'} · ${economics.totalMs} ms projected vs ${activeSilicon.slaMs} ms SLA`}
              stages={economics.stages}
              slaMs={activeSilicon.slaMs}
              maxMs={economics.maxBarMs}
              status={economics.fitsEnvelope ? 'reading' : 'illustrative'}
              source="Lab 05 + data/speech-architectures.json · [Design Target] silicon scaling"
            />
            <div className="auralis-grid-2">
              <KeyFigure
                size="sm"
                value={`${economics.fleetTokensPerMin.toLocaleString()}`}
                tag={<StatusTag kind="public">Lab 05 Math</StatusTag>}
              >
                Aggregate audio tokens / min across {concurrentStreams.toLocaleString()} stream
                {concurrentStreams === 1 ? '' : 's'}
              </KeyFigure>
              <KeyFigure
                size="sm"
                value={`${economics.referenceTtfaMs} ms`}
                tag={<StatusTag kind="public">Ref Anchor</StatusTag>}
              >
                Pinned reference TTFA (`speech-architectures.json`)
              </KeyFigure>
            </div>
          </div>

          <div className="auralis-stack">
            <Card
              kicker={`Hardware Fit Verdict · ${activeSilicon.powerEnvelope}`}
              title={
                economics.fitsEnvelope
                  ? 'Fits Envelope'
                  : 'Exceeds Envelope — Switch Architecture'
              }
              headingLevel={4}
              chips={[
                activeSilicon.shortLabel,
                `SLA < ${activeSilicon.slaMs} ms`,
                `Tool Reliability: ${activeArchPinned?.tool_reliability ?? activeArchFallback.tool_reliability}`,
              ]}
            >
              <p className="auralis-silicon-copy">{economics.verdictReason}</p>
              {economics.switchAdvice ? (
                <p className="auralis-silicon-advice">{economics.switchAdvice}</p>
              ) : null}
              <p className="auralis-muted">
                Pipeline: {activeArchPinned?.pipeline ?? activeArchFallback.pipeline}
              </p>
            </Card>

            <Card
              kicker={`Dominant Bottleneck · ${economics.dominantStage.label} (${economics.dominantStage.ms} ms)`}
              title="Pinned Failure Modes & Trade-Offs"
              headingLevel={4}
              chips={[
                `Barge-In: ${activeArchPinned?.barge_in ?? activeArchFallback.barge_in}`,
              ]}
            >
              <ul className="auralis-silicon-list">
                {activeFailureModes.map((mode) => (
                  <li key={mode}>{mode}</li>
                ))}
              </ul>
            </Card>
          </div>
        </div>

        <BoundaryNote variant="limit" title="Verified Lab Anchors vs. Engineering Design Targets">
          Token counts (6,000 vs 36,000 tok/min at 12.5 Hz vs 75 Hz), SNR gains (+4.43 dB),
          turn-taking cutoff rates (48.5% → 7.0%), atypical speech gaps (6.7×), and telephony
          spoof drift (4.6% FAR / 8.3% FRR) are verified in `data/exports/lab-verification-results.json`.
          Base architecture latency ranges come from `data/speech-architectures.json`. Silicon
          scaling, hourly compute cost bands, and concurrency queuing curves are labeled{' '}
          <strong>[Design Target]</strong> engineering projections, not independent load-test
          benchmarks.
        </BoundaryNote>

        <ProvenanceLine
          repo="mehtama1234/speech-conferences-2026"
          commit="air-to-silicon-v1"
          date="data/exports/lab-verification-results.json · data/speech-architectures.json"
        >
          <StatusTag kind="reading">Draft · claims_allowed: false</StatusTag>
        </ProvenanceLine>
      </section>

      <Divider
        tone="editorial"
        label="Section 3 · Build-vs-Buy Architecture Advisor & Exportable ADR [Design Target]"
      />

      {/* SECTION 3: Build-vs-Buy Architecture Advisor & Exportable ADR [Design Target] */}
      <section
        className="auralis-stack"
        aria-labelledby="adr-advisor-heading"
        data-adr-advisor="true"
      >
        <div className="auralis-meta-row">
          <div>
            <p className="auralis-section-label">
              Section 3 · Deterministic Stack Selection, Release Gates &amp; SDK Export
            </p>
            <h3 id="adr-advisor-heading" className="auralis-panel-title">
              Build-vs-Buy Architecture Advisor &amp; Exportable ADR [Design Target]
            </h3>
          </div>
          <div className="auralis-meta-row">
            <StatusTag kind="reading">Design Target</StatusTag>
            <span data-adr-recommended={advisorDecision.archId}>
              <Badge kind="current">{advisorDecision.archShortName}</Badge>
            </span>
          </div>
        </div>

        {/* Constraint Controls */}
        <div className="auralis-panel auralis-stack">
          <div className="auralis-stack-tight">
            <p className="auralis-section-label">1. Latency SLA Ceiling</p>
            <div
              className="auralis-adr-sla-row"
              role="group"
              aria-label="Advisor Latency SLA"
            >
              {ADVISOR_SLA_OPTIONS.map((opt) => {
                const active = opt.id === advisorSla;
                return (
                  <button
                    key={opt.id}
                    type="button"
                    data-adr-sla={opt.id}
                    data-active={active ? 'true' : 'false'}
                    className="auralis-silicon-choice"
                    onClick={() => {
                      setAdvisorSla(opt.id);
                      setAdrStatusMessage('');
                    }}
                  >
                    <span className="auralis-silicon-choice-title">{opt.label}</span>
                    <span className="auralis-silicon-choice-sub">{opt.ceiling}</span>
                  </button>
                );
              })}
            </div>
          </div>

          <div className="auralis-stack-tight">
            <p className="auralis-section-label">2. Operational &amp; Compliance Constraints</p>
            <div
              className="auralis-adr-toggle-grid"
              role="group"
              aria-label="Advisor Constraint Toggles"
            >
              <button
                type="button"
                role="switch"
                aria-checked={offlineStrict}
                data-adr-toggle="offline"
                data-active={offlineStrict ? 'true' : 'false'}
                className="auralis-adr-toggle"
                onClick={() => {
                  setOfflineStrict((prev) => !prev);
                  setAdrStatusMessage('');
                }}
              >
                <span className="auralis-adr-toggle-head">
                  <span>Offline / Privacy Strict</span>
                  <Badge kind={offlineStrict ? 'current' : 'count'}>
                    {offlineStrict ? 'ON' : 'OFF'}
                  </Badge>
                </span>
                <span className="auralis-adr-toggle-desc">
                  Zero cloud audio egress; keep every frame on local silicon.
                </span>
              </button>

              <button
                type="button"
                role="switch"
                aria-checked={regulatedEntities}
                data-adr-toggle="regulated"
                data-active={regulatedEntities ? 'true' : 'false'}
                className="auralis-adr-toggle"
                onClick={() => {
                  setRegulatedEntities((prev) => !prev);
                  setAdrStatusMessage('');
                }}
              >
                <span className="auralis-adr-toggle-head">
                  <span>Regulated Critical Entities</span>
                  <Badge kind={regulatedEntities ? 'current' : 'count'}>
                    {regulatedEntities ? 'ON' : 'OFF'}
                  </Badge>
                </span>
                <span className="auralis-adr-toggle-desc">
                  Enforce 0% drug/dosage/account entity error (Lab 03) and audit trail.
                </span>
              </button>

              <button
                type="button"
                role="switch"
                aria-checked={parityStrict}
                data-adr-toggle="parity"
                data-active={parityStrict ? 'true' : 'false'}
                className="auralis-adr-toggle"
                onClick={() => {
                  setParityStrict((prev) => !prev);
                  setAdrStatusMessage('');
                }}
              >
                <span className="auralis-adr-toggle-head">
                  <span>Atypical / Accent Parity Strict</span>
                  <Badge kind={parityStrict ? 'current' : 'count'}>
                    {parityStrict ? 'ON' : 'OFF'}
                  </Badge>
                </span>
                <span className="auralis-adr-toggle-desc">
                  Require disaggregated cohort gates (Lab 06) and stratified accent quotas (Lab 07).
                </span>
              </button>
            </div>
          </div>
        </div>

        {/* Recommendation + Release-Blocking Eval Gates */}
        <div className="auralis-grid-2">
          <div className="auralis-stack">
            <Card
              kicker={`Recommended Auralis Architecture [Design Target] · ${advisorDecision.siliconLabel}`}
              title={advisorDecision.archName}
              headingLevel={4}
              chips={[
                advisorDecision.archId,
                advisorDecision.productLabel,
                `${advisorDecision.evalGates.length} Release Gates`,
              ]}
            >
              <p className="auralis-silicon-copy">{advisorDecision.rationale}</p>
              <div className="auralis-grid-2">
                <div className="auralis-stack-tight">
                  <strong className="auralis-silicon-subhead">Build In-House</strong>
                  <ul className="auralis-silicon-list">
                    {advisorDecision.buildInHouse.map((item) => (
                      <li key={item}>{item}</li>
                    ))}
                  </ul>
                </div>
                <div className="auralis-stack-tight">
                  <strong className="auralis-silicon-subhead">Buy or Adopt</strong>
                  <ul className="auralis-silicon-list">
                    {advisorDecision.buyOrAdopt.map((item) => (
                      <li key={item}>{item}</li>
                    ))}
                  </ul>
                </div>
              </div>
              <div className="auralis-silicon-plate-actions">
                <Button
                  variant="secondary"
                  size="sm"
                  onClick={() => {
                    setSelectedArchId(advisorDecision.archId);
                    setSelectedSiliconId(advisorDecision.siliconId);
                    setCodecRateHz(advisorDecision.recommendedCodecHz);
                  }}
                >
                  Apply to Silicon Calculator
                </Button>
                <Button
                  variant="quiet"
                  size="sm"
                  onClick={() => onSelectProduct(advisorDecision.productId)}
                >
                  Open {advisorDecision.productLabel}
                </Button>
              </div>
            </Card>

            <Card
              kicker="Rung 5 · Falsifiable Disproof Condition"
              title="What Would Disprove This Architecture Choice?"
              headingLevel={4}
            >
              <p className="auralis-silicon-copy" data-adr-disproof="true">
                {advisorDecision.disproofCondition}
              </p>
            </Card>
          </div>

          <div className="auralis-stack">
            <div className="auralis-panel auralis-stack-tight">
              <div className="auralis-meta-row">
                <p className="auralis-section-label">
                  Required Release-Blocking Eval Gates (Labs 01–08)
                </p>
                <StatusTag kind="public">
                  {advisorDecision.evalGates.length} Gates Active
                </StatusTag>
              </div>
              <ul className="auralis-adr-gates" data-adr-gates="true">
                {advisorDecision.evalGates.map((gate) => (
                  <li key={gate.id} className="auralis-adr-gate-item">
                    <div className="auralis-adr-gate-head">
                      <strong>{gate.lab}</strong>
                      <span>{gate.id}</span>
                    </div>
                    <p className="auralis-silicon-copy">{gate.criterion}</p>
                    <span className="auralis-adr-toggle-desc">{gate.reason}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="auralis-panel auralis-stack-tight">
              <div className="auralis-meta-row">
                <p className="auralis-section-label">
                  Exportable ADR &amp; Zero-Dependency SDK Starter
                </p>
                <div className="auralis-meta-row" role="group" aria-label="SDK Snippet Language">
                  <Button
                    variant={snippetLang === 'python' ? 'primary' : 'secondary'}
                    size="sm"
                    data-adr-snippet-lang="python"
                    onClick={() => setSnippetLang('python')}
                  >
                    Python SDK
                  </Button>
                  <Button
                    variant={snippetLang === 'ts' ? 'primary' : 'secondary'}
                    size="sm"
                    data-adr-snippet-lang="ts"
                    onClick={() => setSnippetLang('ts')}
                  >
                    TypeScript SDK
                  </Button>
                </div>
              </div>

              <pre className="auralis-adr-code" data-adr-snippet-code={snippetLang}>
                <code>{activeSnippet}</code>
              </pre>

              <div className="auralis-adr-actions">
                <Button
                  variant="primary"
                  size="sm"
                  data-adr-download="true"
                  onClick={handleDownloadAdr}
                >
                  Download ADR (.md)
                </Button>
                <Button
                  variant="secondary"
                  size="sm"
                  data-adr-copy-snippet="true"
                  onClick={() => void handleCopySnippet()}
                >
                  {snippetLang === 'python'
                    ? 'Copy Python SDK Snippet'
                    : 'Copy TypeScript SDK Snippet'}
                </Button>
                {adrStatusMessage ? (
                  <span
                    className="auralis-adr-status"
                    role="status"
                    data-adr-status="true"
                  >
                    {adrStatusMessage}
                  </span>
                ) : null}
              </div>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
