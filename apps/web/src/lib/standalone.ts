/**
 * Zero-Backend Browser-Standalone Engine for Auralis OS Studio.
 * Mirrors services/api-bff/app/engines/* with exact Lab 01-08 math,
 * real 16-bit PCM WAV synthesis, radix-2 Cooley-Tukey FFT spectral gating,
 * and 8 kHz G.711 mu-law telephony degradation.
 */

import staticSnapshot from '../data/static-snapshot.json';
import { ApiError } from './errors';
import type {
  AcousticMetrics,
  AcousticProcessRequest,
  AnalyzeCareWavRequest,
  AnalyzeCareWavResponse,
  BridgeCurationRequest,
  BridgeCurationResponse,
  CareCheckinRequest,
  CareCheckinResponse,
  CareParityReport,
  CareProfileCreate,
  CareProfileRecord,
  ConsentGrantCreate,
  ConsentGrantRecord,
  CriticalEntity,
  DegradeWavRequest,
  DegradeWavResponse,
  EvalReport,
  PlatformOverview,
  ProcessWavRequest,
  ProcessWavResponse,
  ProvidersStatus,
  SampleWavKind,
  SessionConfig,
  SessionRecord,
  ShieldVerifyRequest,
  ShieldVerifyResponse,
  StressWavRequest,
  StressWavResponse,
  TraceabilityBundle,
  TranscribeWavRequest,
  TranscribeWavResponse,
  TranscriptDelta,
  TurnState,
  TurnStateEvent,
} from './types';

interface StaticSnapshotData {
  generated_from: string;
  overview: PlatformOverview;
  traceability: TraceabilityBundle;
  eval_report: EvalReport;
}

const SNAPSHOT = staticSnapshot as unknown as StaticSnapshotData;

// --- In-memory Browser-Standalone Store ---

let idCounter = 100;
function nextHexId(prefix: string): string {
  idCounter += 1;
  const stamp = Date.now().toString(16).slice(-6);
  const seq = idCounter.toString(16).padStart(4, '0');
  return `${prefix}_${stamp}${seq}`;
}

function deterministicSignature(payload: string): string {
  // Deterministic 64-hex pseudo-SHA256 digest for synchronous browser-standalone mode
  let h1 = 0x811c9dc5;
  let h2 = 0x9e3779b9;
  for (let i = 0; i < payload.length; i += 1) {
    const ch = payload.charCodeAt(i);
    h1 = Math.imul(h1 ^ ch, 0x01000193) >>> 0;
    h2 = Math.imul(h2 ^ (ch + i), 0x85ebca6b) >>> 0;
  }
  const parts: string[] = [];
  let a = h1;
  let b = h2;
  for (let i = 0; i < 8; i += 1) {
    a = Math.imul(a ^ (b >>> 13), 0x27d4eb2d) >>> 0;
    b = Math.imul(b ^ (a >>> 15), 0x165667b1) >>> 0;
    parts.push((a ^ b).toString(16).padStart(8, '0'));
  }
  return parts.join('');
}

const initialNow = new Date().toISOString();
const initialExpiry = new Date(Date.now() + 90 * 86400 * 1000).toISOString();

const standaloneConsents: ConsentGrantRecord[] = [
  {
    grant_id: 'grant_demo_voice01',
    speaker_id: 'spk_studio_01',
    speaker_label: 'Voice actor',
    allowed_products: ['duplex', 'care', 'bridge'],
    scope: 'voice_synthesis',
    status: 'active',
    created_at: initialNow,
    expires_at: initialExpiry,
    revoked_at: null,
    sha256_signature: deterministicSignature('grant_demo_voice01:spk_studio_01:voice_synthesis'),
  },
  {
    grant_id: 'grant_demo_care01',
    speaker_id: 'spk_care_01',
    speaker_label: 'Clinical speaker',
    allowed_products: ['care', 'duplex'],
    scope: 'atypical_adaptation',
    status: 'active',
    created_at: initialNow,
    expires_at: initialExpiry,
    revoked_at: null,
    sha256_signature: deterministicSignature('grant_demo_care01:spk_care_01:atypical_adaptation'),
  },
];

const standaloneSessions = new Map<string, SessionRecord>();
const standaloneCareProfiles: CareProfileRecord[] = [];
const standaloneCareCheckins = new Map<
  string,
  Array<{
    speaking_rate_wpm: number;
    pause_ratio: number;
    harmonic_noise_ratio_db: number;
    recording_snr_db: number;
  }>
>();

function isConsentActive(grantId?: string | null, productId?: string | null): boolean {
  if (!grantId) return false;
  const rec = standaloneConsents.find((c) => c.grant_id === grantId);
  if (!rec || rec.status !== 'active') return false;
  if (productId && !rec.allowed_products.includes(productId)) return false;
  return true;
}

// --- Pure TypeScript WAV & DSP Primitives (mirrors real_audio.py) ---

function lcgNoise(n: number, seed = 20260417): Float64Array {
  let state = seed >>> 0;
  const out = new Float64Array(n);
  for (let i = 0; i < n; i += 1) {
    state = (Math.imul(1664525, state) + 1013904223) >>> 0;
    out[i] = state / 2147483648.0 - 1.0;
  }
  return out;
}

function uint8ToBase64(bytes: Uint8Array): string {
  let binary = '';
  const chunk = 0x8000;
  for (let i = 0; i < bytes.length; i += chunk) {
    binary += String.fromCharCode(...bytes.subarray(i, i + chunk));
  }
  return btoa(binary);
}

function base64ToUint8(b64: string): Uint8Array {
  const binary = atob(b64);
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i += 1) {
    bytes[i] = binary.charCodeAt(i);
  }
  return bytes;
}

function encodeWav16BitMono(samples: Float64Array, sampleRate = 16000): Uint8Array {
  const dataSize = samples.length * 2;
  const buf = new ArrayBuffer(44 + dataSize);
  const view = new DataView(buf);

  const writeStr = (offset: number, s: string) => {
    for (let i = 0; i < s.length; i += 1) {
      view.setUint8(offset + i, s.charCodeAt(i));
    }
  };

  writeStr(0, 'RIFF');
  view.setUint32(4, 36 + dataSize, true);
  writeStr(8, 'WAVE');
  writeStr(12, 'fmt ');
  view.setUint32(16, 16, true); // PCM chunk size
  view.setUint16(20, 1, true); // PCM format
  view.setUint16(22, 1, true); // mono
  view.setUint32(24, sampleRate, true);
  view.setUint32(28, sampleRate * 2, true); // byte rate
  view.setUint16(32, 2, true); // block align
  view.setUint16(34, 16, true); // bits per sample
  writeStr(36, 'data');
  view.setUint32(40, dataSize, true);

  for (let i = 0; i < samples.length; i += 1) {
    const clamped = Math.max(-1, Math.min(1, samples[i]));
    const pcm = Math.max(-32767, Math.min(32767, Math.round(clamped * 32767)));
    view.setInt16(44 + i * 2, pcm, true);
  }
  return new Uint8Array(buf);
}

function decodeWavMono(bytes: Uint8Array): { samples: Float64Array; sampleRate: number } {
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  if (bytes.byteLength < 44) {
    throw new Error('WAV buffer too short');
  }

  let channels = 1;
  let sampleRate = 16000;
  let bitsPerSample = 16;
  let dataOffset = 44;
  let dataSize = bytes.byteLength - 44;

  let offset = 12;
  while (offset + 8 <= bytes.byteLength) {
    const chunkId = String.fromCharCode(
      bytes[offset],
      bytes[offset + 1],
      bytes[offset + 2],
      bytes[offset + 3]
    );
    const chunkSize = view.getUint32(offset + 4, true);
    if (chunkId === 'fmt ') {
      channels = view.getUint16(offset + 10, true);
      sampleRate = view.getUint32(offset + 12, true);
      bitsPerSample = view.getUint16(offset + 22, true);
    } else if (chunkId === 'data') {
      dataOffset = offset + 8;
      dataSize = Math.min(chunkSize, bytes.byteLength - dataOffset);
      break;
    }
    offset += 8 + chunkSize + (chunkSize % 2);
  }

  const sampWidth = Math.max(1, bitsPerSample >> 3);
  const frameSize = channels * sampWidth;
  const nFrames = Math.floor(dataSize / frameSize);
  const samples = new Float64Array(nFrames);

  if (sampWidth === 2) {
    for (let f = 0; f < nFrames; f += 1) {
      let sum = 0;
      for (let c = 0; c < channels; c += 1) {
        sum += view.getInt16(dataOffset + (f * channels + c) * 2, true) / 32768.0;
      }
      samples[f] = sum / channels;
    }
  } else if (sampWidth === 1) {
    for (let f = 0; f < nFrames; f += 1) {
      let sum = 0;
      for (let c = 0; c < channels; c += 1) {
        sum += (bytes[dataOffset + f * channels + c] - 128) / 128.0;
      }
      samples[f] = sum / channels;
    }
  } else {
    throw new Error(`Unsupported WAV sample width: ${sampWidth} bytes`);
  }

  return { samples, sampleRate };
}

function generateSampleSamples(
  kind: SampleWavKind,
  durationS = 1.5,
  sampleRate = 16000
): Float64Array {
  const nSamples = Math.max(160, Math.round(durationS * sampleRate));
  const noise = lcgNoise(nSamples, kind === 'dual_tone_noisy' ? 440510 : 160008);
  const samples = new Float64Array(nSamples);

  if (kind === 'dual_tone_noisy') {
    for (let i = 0; i < nSamples; i += 1) {
      const t = i / sampleRate;
      const env = 0.85 + 0.15 * Math.sin(2 * Math.PI * 2 * t);
      const toneA = 0.28 * Math.sin(2 * Math.PI * 440 * t);
      const toneB = 0.26 * Math.sin(2 * Math.PI * 510 * t);
      const broadband = 0.18 * noise[i];
      samples[i] = Math.max(-0.98, Math.min(0.98, env * (toneA + toneB) + broadband));
    }
  } else {
    const bursts: Array<[number, number, number, number, number]> = [
      [0.08, 0.44, 145.0, 520.0, 1450.0],
      [0.56, 0.96, 165.0, 680.0, 1720.0],
      [1.08, 1.42, 138.0, 460.0, 1280.0],
    ];
    for (let i = 0; i < nSamples; i += 1) {
      const t = i / sampleRate;
      let val = 0.03 * noise[i];
      for (const [startS, endS, f0, f1, f2] of bursts) {
        if (t >= startS && t <= endS) {
          const rel = (t - startS) / (endS - startS);
          const env = Math.sin(Math.PI * rel) ** 0.7;
          const pitch = f0 * (1 + 0.06 * Math.sin(2 * Math.PI * 3.5 * t));
          const voiced =
            0.32 * Math.sin(2 * Math.PI * pitch * t) +
            0.24 * Math.sin(2 * Math.PI * f1 * t) +
            0.16 * Math.sin(2 * Math.PI * f2 * t) +
            0.09 * Math.sin(2 * Math.PI * 2650 * t);
          val += env * voiced;
        }
      }
      samples[i] = Math.max(-0.98, Math.min(0.98, val));
    }
  }
  return samples;
}

function nextPow2(n: number): number {
  let p = 1;
  while (p < n) p <<= 1;
  return p;
}

function fftInPlace(re: Float64Array, im: Float64Array, inverse = false): void {
  const n = re.length;
  let j = 0;
  for (let i = 1; i < n; i += 1) {
    let bit = n >> 1;
    while (j & bit) {
      j ^= bit;
      bit >>= 1;
    }
    j ^= bit;
    if (i < j) {
      const tr = re[i];
      re[i] = re[j];
      re[j] = tr;
      const ti = im[i];
      im[i] = im[j];
      im[j] = ti;
    }
  }

  for (let size = 2; size <= n; size <<= 1) {
    const half = size >> 1;
    const angle = ((inverse ? 2 : -2) * Math.PI) / size;
    const wStepRe = Math.cos(angle);
    const wStepIm = Math.sin(angle);
    for (let start = 0; start < n; start += size) {
      let wRe = 1;
      let wIm = 0;
      for (let k = 0; k < half; k += 1) {
        const uIdx = start + k;
        const vIdx = start + k + half;
        const vRe = re[vIdx] * wRe - im[vIdx] * wIm;
        const vIm = re[vIdx] * wIm + im[vIdx] * wRe;
        re[vIdx] = re[uIdx] - vRe;
        im[vIdx] = im[uIdx] - vIm;
        re[uIdx] += vRe;
        im[uIdx] += vIm;
        const nextWRe = wRe * wStepRe - wIm * wStepIm;
        wIm = wRe * wStepIm + wIm * wStepRe;
        wRe = nextWRe;
      }
    }
  }

  if (inverse) {
    for (let i = 0; i < n; i += 1) {
      re[i] /= n;
      im[i] /= n;
    }
  }
}

function rmsDb(samples: Float64Array): number {
  if (samples.length === 0) return -96.0;
  let sumSq = 0;
  for (let i = 0; i < samples.length; i += 1) {
    sumSq += samples[i] * samples[i];
  }
  const rms = Math.sqrt(sumSq / samples.length);
  if (rms <= 1e-9) return -96.0;
  return Number((20 * Math.log10(rms)).toFixed(2));
}

function downsampleBins(avgMags: Float64Array, maxBin: number, nBins = 32): number[] {
  const total = Math.max(1, Math.min(avgMags.length, maxBin));
  const pooled = new Array<number>(nBins).fill(0);
  let peak = 0;
  for (let b = 0; b < nBins; b += 1) {
    const lo = Math.floor((b * total) / nBins);
    const hi = Math.max(lo + 1, Math.floor(((b + 1) * total) / nBins));
    let sum = 0;
    for (let i = lo; i < hi; i += 1) {
      sum += avgMags[i];
    }
    const avg = sum / (hi - lo);
    pooled[b] = avg;
    if (avg > peak) peak = avg;
  }
  if (peak <= 1e-12) return pooled.map(() => 0);
  return pooled.map((v) => Number((v / peak).toFixed(4)));
}

function detectResolvedPeaks(
  avgMags: Float64Array,
  sampleRate: number,
  nFft: number,
  windowMs: number
): number[] {
  if (avgMags.length < 5) return [];
  let maxMag = 0;
  for (let i = 0; i < avgMags.length; i += 1) {
    if (avgMags[i] > maxMag) maxMag = avgMags[i];
  }
  if (maxMag <= 1e-9) return [];

  const threshold = maxMag * 0.35;
  const binHz = sampleRate / nFft;
  const minSepHz = Math.max(35.0, 1000.0 / Math.max(windowMs, 1));
  const candidates: Array<[number, number]> = [];

  for (let k = 1; k < avgMags.length - 1; k += 1) {
    if (
      avgMags[k] >= threshold &&
      avgMags[k] >= avgMags[k - 1] &&
      avgMags[k] >= avgMags[k + 1]
    ) {
      const freq = k * binHz;
      if (freq >= 60 && freq <= sampleRate * 0.45) {
        candidates.push([avgMags[k], freq]);
      }
    }
  }

  candidates.sort((a, b) => b[0] - a[0]);
  const selected: number[] = [];
  for (const [, freq] of candidates) {
    if (selected.every((existing) => Math.abs(freq - existing) >= minSepHz)) {
      selected.push(Number(freq.toFixed(1)));
    }
    if (selected.length >= 6) break;
  }
  selected.sort((a, b) => a - b);
  return selected;
}

function muLawQuantize(x: number, mu = 255.0): number {
  const clamped = Math.max(-1, Math.min(1, x));
  const sign = clamped >= 0 ? 1 : -1;
  const compressed = Math.log1p(mu * Math.abs(clamped)) / Math.log1p(mu);
  const quantized = Math.round(compressed * 127.0) / 127.0;
  const expanded = (1.0 / mu) * (Math.pow(1.0 + mu, quantized) - 1.0);
  return sign * expanded;
}

// --- Duplex Standalone Helpers ---

const ENTITY_PATTERN =
  /\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*|\d+(?:\.\d+)?\s*(?:mg|ml|usd|dollars|%)|[A-Z]{2,}-\d+)\b/g;

export function tokensPerMinute(codecHz: number): number {
  return codecHz <= 12.5 ? 6000 : 36000;
}

export function stepStandaloneDuplexTurn(
  session: SessionRecord,
  eventKind: string,
  pauseMs = 0,
  isBackchannel = false
): TurnStateEvent {
  const cfg = session.config;
  const tpm = tokensPerMinute(cfg.codec_hz);
  const semantic = cfg.endpointing_mode === 'semantic';
  const falseCutoffRisk = semantic ? 7.0 : 48.5;

  const codecMs = cfg.codec_hz <= 12.5 ? 52 : 118;
  const policyMs = cfg.architecture_mode !== 'cascaded-voice-agent' ? 86 : 125;
  const latency = {
    capture: 20,
    ingress: 24,
    dsp: 18,
    codec: codecMs,
    policy: policyMs,
    tts: 54,
    egress: 24,
  };
  const totalLatencyMs =
    latency.capture +
    latency.ingress +
    latency.dsp +
    latency.codec +
    latency.policy +
    latency.tts +
    latency.egress;

  let state: TurnState = 'user_speaking';
  let pEot = 0.15;
  let bargeInFlushMs: number | null = null;

  if (eventKind === 'barge_in') {
    if (isBackchannel) {
      state = 'agent_speaking';
      pEot = 0.12;
    } else {
      state = 'barge_in_yield';
      pEot = 0.05;
      bargeInFlushMs = 18;
    }
  } else if (eventKind === 'pause') {
    if (semantic && pauseMs < 500) {
      state = 'pause_evaluating';
      pEot = 0.42;
    } else if (!semantic && pauseMs >= 300) {
      state = 'agent_thinking';
      pEot = 0.99;
    } else {
      state = 'agent_thinking';
      pEot = 0.86;
    }
  } else if (eventKind === 'agent_reply') {
    state = 'agent_speaking';
    pEot = 0.94;
  }

  return {
    type: 'turn_state',
    session_id: session.session_id,
    state,
    p_eot: pEot,
    is_backchannel: isBackchannel,
    barge_in_flush_ms: bargeInFlushMs,
    false_cutoff_risk_pct: falseCutoffRisk,
    tokens_per_minute: tpm,
    latency_ms: latency,
    total_latency_ms: totalLatencyMs,
  };
}

export function extractStandaloneTranscriptDelta(
  session: SessionRecord,
  text: string,
  translatedText?: string | null
): TranscriptDelta {
  const entities: CriticalEntity[] = [];
  const matches = text.matchAll(ENTITY_PATTERN);
  for (const match of matches) {
    const span = match[1];
    const hasDigit = /\d/.test(span);
    entities.push({
      span,
      category: hasDigit ? 'dosage_or_numeric' : 'named_entity',
      confidence: session.config.entity_lock ? 0.97 : 0.78,
      verified: session.config.entity_lock,
    });
  }
  return {
    type: 'transcript_delta',
    session_id: session.session_id,
    text,
    language_tags: [...session.config.source_languages],
    critical_entities: entities,
    translated_text: translatedText ?? null,
    voice_preserved: session.config.preserve_voice && session.consent_verified,
  };
}

export function analyzeStandalonePcmFrame(
  pcmBuffer: ArrayBuffer
): { dbfs: number; voice_detected: boolean; zero_crossing_rate: number } {
  const int16 = new Int16Array(pcmBuffer);
  const n = int16.length;
  if (n === 0) {
    return { dbfs: -96.0, voice_detected: false, zero_crossing_rate: 0.0 };
  }
  let sumSq = 0;
  let crossings = 0;
  let prev = int16[0] / 32768.0;
  sumSq += prev * prev;
  for (let i = 1; i < n; i += 1) {
    const cur = int16[i] / 32768.0;
    sumSq += cur * cur;
    if ((prev >= 0 && cur < 0) || (prev < 0 && cur >= 0)) {
      crossings += 1;
    }
    prev = cur;
  }
  const rms = Math.sqrt(sumSq / n);
  const dbfs = rms <= 1e-9 ? -96.0 : Number((20 * Math.log10(rms)).toFixed(2));
  const zcr = Number((crossings / Math.max(1, n - 1)).toFixed(4));
  const voiceDetected = dbfs > -42.0 && zcr <= 0.45;
  return { dbfs, voice_detected: voiceDetected, zero_crossing_rate: zcr };
}

// --- Pure TypeScript Acoustic Biomarker & Cadence DSP (mirrors neural_inference.py) ---

function autocorrPitchHnr(
  samples: Float64Array,
  start: number,
  frameLen: number,
  sampleRate: number,
  f0MinHz = 75.0,
  f0MaxHz = 350.0
): { f0Hz: number | null; hnrDb: number | null } {
  const n = Math.min(frameLen, samples.length - start);
  if (n < 32) return { f0Hz: null, hnrDb: null };

  let mean = 0;
  for (let i = 0; i < n; i += 1) {
    mean += samples[start + i];
  }
  mean /= n;

  const centered = new Float64Array(n);
  const cumSq = new Float64Array(n + 1);
  let acc = 0;
  for (let i = 0; i < n; i += 1) {
    const v = samples[start + i] - mean;
    centered[i] = v;
    acc += v * v;
    cumSq[i + 1] = acc;
  }
  if (acc <= 1e-10) return { f0Hz: null, hnrDb: null };

  const minLag = Math.max(2, Math.floor(sampleRate / f0MaxHz));
  const maxLag = Math.min(n - 3, Math.floor(sampleRate / f0MinHz));
  if (maxLag <= minLag) return { f0Hz: null, hnrDb: null };

  const numLags = maxLag - minLag + 1;
  const corrs = new Float64Array(numLags);
  let bestCorr = -1;
  let bestIdx = -1;

  for (let lag = minLag; lag <= maxLag; lag += 1) {
    const span = n - lag;
    const e1 = cumSq[span];
    const e2 = cumSq[n] - cumSq[lag];
    const denom = Math.sqrt(e1 * e2);
    let corr = 0;
    if (denom > 1e-12) {
      let dot = 0;
      for (let i = 0; i < span; i += 1) {
        dot += centered[i] * centered[i + lag];
      }
      corr = dot / denom;
    }
    const idx = lag - minLag;
    corrs[idx] = corr;
    if (corr > bestCorr) {
      bestCorr = corr;
      bestIdx = idx;
    }
  }

  if (bestIdx < 0 || bestCorr < 0.35) {
    return { f0Hz: null, hnrDb: null };
  }

  let chosenIdx = bestIdx;
  const prominenceFloor = Math.max(0.35, bestCorr * 0.85);
  for (let k = 1; k < numLags - 1; k += 1) {
    if (corrs[k] >= prominenceFloor && corrs[k] >= corrs[k - 1] && corrs[k] >= corrs[k + 1]) {
      chosenIdx = k;
      break;
    }
  }

  const chosenCorr = corrs[chosenIdx];
  let bestLag = minLag + chosenIdx;
  if (chosenIdx > 0 && chosenIdx < numLags - 1) {
    const yPrev = corrs[chosenIdx - 1];
    const yCurr = corrs[chosenIdx];
    const yNext = corrs[chosenIdx + 1];
    const denomP = yPrev - 2 * yCurr + yNext;
    if (Math.abs(denomP) > 1e-12) {
      const delta = (0.5 * (yPrev - yNext)) / denomP;
      if (delta >= -0.5 && delta <= 0.5) {
        bestLag += delta;
      }
    }
  }

  const f0Hz = sampleRate / bestLag;
  const clampedR = Math.min(0.999, Math.max(0.001, chosenCorr));
  const hnrDb = Math.max(-5.0, Math.min(35.0, 10 * Math.log10(clampedR / (1 - clampedR))));
  return { f0Hz, hnrDb };
}

function analyzeStandaloneFrameCadence(samples: Float64Array, sampleRate: number) {
  const maxSamples = sampleRate * 30;
  const capped = samples.length > maxSamples ? samples.subarray(0, maxSamples) : samples;
  const durationS = Number((capped.length / Math.max(1, sampleRate)).toFixed(3));
  const frameLen = Math.max(64, Math.round(sampleRate * 0.03));
  const hop = Math.max(32, Math.round(sampleRate * 0.01));

  const frameStarts: number[] = [];
  for (let s = 0; s <= Math.max(0, capped.length - frameLen); s += hop) {
    frameStarts.push(s);
  }
  if (frameStarts.length === 0 && capped.length > 0) {
    frameStarts.push(0);
  }

  const frameRms: number[] = [];
  for (const start of frameStarts) {
    const end = Math.min(capped.length, start + frameLen);
    const len = Math.max(1, end - start);
    let sumSq = 0;
    for (let i = start; i < end; i += 1) {
      const v = capped[i];
      sumSq += v * v;
    }
    frameRms.push(Math.sqrt(sumSq / len));
  }

  const sortedRms = [...frameRms].sort((a, b) => a - b);
  const lowCount = Math.max(1, Math.floor(sortedRms.length * 0.2));
  let lowSq = 0;
  for (let i = 0; i < lowCount; i += 1) {
    lowSq += sortedRms[i] * sortedRms[i];
  }
  const noiseRms = Math.max(1e-6, Math.sqrt(lowSq / lowCount));
  const p90Rms =
    sortedRms[Math.min(sortedRms.length - 1, Math.floor(sortedRms.length * 0.9))] ?? 0;

  const activeThresh = Math.max(
    0.012,
    Math.min(p90Rms * 0.45, Math.max(noiseRms * 1.8, p90Rms * 0.2))
  );
  const activeMask = frameRms.map((r) => r >= activeThresh);

  let activeSq = 0;
  let activeCount = 0;
  let pauseCount = 0;
  for (let i = 0; i < frameRms.length; i += 1) {
    if (activeMask[i]) {
      activeSq += frameRms[i] * frameRms[i];
      activeCount += 1;
    } else {
      pauseCount += 1;
    }
  }
  const pauseRatio = Number((pauseCount / Math.max(1, frameRms.length)).toFixed(3));
  const activeRms = activeCount > 0 ? Math.sqrt(activeSq / activeCount) : noiseRms;

  const minSegFrames = Math.max(2, Math.round(0.04 / (hop / Math.max(1, sampleRate))));
  let voicedSegments = 0;
  let runLen = 0;
  for (const isAct of activeMask) {
    if (isAct) {
      runLen += 1;
    } else {
      if (runLen >= minSegFrames) voicedSegments += 1;
      runLen = 0;
    }
  }
  if (runLen >= minSegFrames) voicedSegments += 1;

  const nFrames = frameRms.length;
  const smoothed = new Array<number>(nFrames);
  for (let i = 0; i < nFrames; i += 1) {
    const lo = Math.max(0, i - 1);
    const hi = Math.min(nFrames, i + 2);
    let sum = 0;
    for (let j = lo; j < hi; j += 1) sum += frameRms[j];
    smoothed[i] = sum / (hi - lo);
  }
  const minPeakSep = Math.max(4, Math.round(0.12 / (hop / Math.max(1, sampleRate))));
  let lastPeakIdx = -minPeakSep;
  let syllablePeaks = 0;
  for (let i = 1; i < nFrames - 1; i += 1) {
    if (
      smoothed[i] >= activeThresh &&
      smoothed[i] >= smoothed[i - 1] &&
      smoothed[i] >= smoothed[i + 1] &&
      i - lastPeakIdx >= minPeakSep
    ) {
      syllablePeaks += 1;
      lastPeakIdx = i;
    }
  }
  if (syllablePeaks === 0 && voicedSegments > 0) {
    syllablePeaks = voicedSegments;
  }

  return {
    capped,
    durationS,
    frameLen,
    frameStarts,
    activeMask,
    noiseRms,
    activeRms,
    pauseRatio,
    voicedSegments,
    estimatedSyllables: syllablePeaks,
  };
}

// --- Full Standalone API Surface (mirrors auralisApi) ---

export const standaloneApi = {
  healthz: async () => ({
    status: 'ok',
    platform: 'Auralis OS',
    mode: 'deterministic_zero_gpu',
  }),

  getPlatformOverview: async (): Promise<PlatformOverview> => SNAPSHOT.overview,

  getPlatformProviders: async (): Promise<ProvidersStatus> => ({
    requested_mode: 'deterministic_zero_gpu',
    active_mode: 'deterministic_zero_gpu',
    active_adapter: 'browser_standalone_dsp',
    active_provider_name: 'Browser Standalone Zero-GPU Engine',
    live_model_ready: false,
    faster_whisper_installed: false,
    real_biomarker_dsp: true,
    fallback_active: true,
    fallback_reason: 'Running in Browser-Standalone static mode (no local API BFF detected).',
    adapters: [
      {
        adapter_id: 'browser_standalone_dsp',
        mode: 'deterministic_zero_gpu',
        provider_name: 'Browser Standalone Zero-GPU DSP + Pinned Snapshot',
        configured: true,
        requires_gpu: false,
        capabilities: [
          'real_biomarker_dsp',
          'local_wav_transcription',
          'stft_spectral_gating',
          'g711_mulaw_telephony',
          'semantic_turn_state',
          'consent_ledger_403',
        ],
      },
    ],
  }),

  getResearchTraceability: async (): Promise<TraceabilityBundle> => SNAPSHOT.traceability,

  createSession: async (config: SessionConfig): Promise<SessionRecord> => {
    let consentOk = true;
    if (config.preserve_voice || config.consent_grant_id) {
      consentOk = isConsentActive(config.consent_grant_id, config.product_id);
      if (!consentOk) {
        throw new ApiError(
          403,
          'ConsentRevoked: active consent grant required for voice preservation or speaker profile.'
        );
      }
    }
    const rec: SessionRecord = {
      session_id: nextHexId('sess'),
      created_at: new Date().toISOString(),
      mode: 'deterministic_zero_gpu',
      config,
      tokens_per_minute: tokensPerMinute(config.codec_hz),
      consent_verified: consentOk,
    };
    standaloneSessions.set(rec.session_id, rec);
    return rec;
  },

  getSession: async (sessionId: string): Promise<SessionRecord> => {
    const rec = standaloneSessions.get(sessionId);
    if (!rec) {
      throw new ApiError(404, 'Session not found');
    }
    return rec;
  },

  transcribeDuplexWav: async (req: TranscribeWavRequest): Promise<TranscribeWavResponse> => {
    const t0 = performance.now();
    let samples: Float64Array;
    let sampleRate = 16000;
    let origWavBytes: Uint8Array;

    if (req.use_sample || !req.wav_b64) {
      samples = generateSampleSamples(req.sample_kind ?? 'speech_cadence', 1.5, 16000);
      origWavBytes = encodeWav16BitMono(samples, 16000);
    } else {
      origWavBytes = base64ToUint8(req.wav_b64);
      const decoded = decodeWavMono(origWavBytes);
      samples = decoded.samples;
      sampleRate = decoded.sampleRate;
    }

    const cadence = analyzeStandaloneFrameCadence(samples, sampleRate);
    const entityLock = req.entity_lock ?? true;
    const hintClean = (req.reference_hint ?? '').trim();
    const transcript =
      hintClean ||
      `Deterministic acoustic cadence (${cadence.durationS.toFixed(2)}s, ${cadence.voicedSegments} voiced segments, ~${cadence.estimatedSyllables} syllables). Provide a reference hint or run the local FastAPI BFF with faster_whisper for neural ASR.`;

    const entities: CriticalEntity[] = [];
    for (const match of transcript.matchAll(ENTITY_PATTERN)) {
      const span = match[1];
      entities.push({
        span,
        category: /\d/.test(span) ? 'dosage_or_numeric' : 'named_entity',
        confidence: entityLock ? 0.97 : 0.78,
        verified: entityLock,
      });
    }

    return {
      engine: 'deterministic_zero_gpu_cadence',
      duration_s: cadence.durationS,
      voiced_segments: cadence.voicedSegments,
      estimated_syllables: cadence.estimatedSyllables,
      transcript,
      critical_entities: entities,
      entity_lock: entityLock,
      latency_ms: Number((performance.now() - t0).toFixed(2)),
      original_wav_b64: uint8ToBase64(origWavBytes),
    };
  },

  processAcousticFrame: async (req: AcousticProcessRequest): Promise<AcousticMetrics> => {
    const resolvesCloseTones = req.window_ms >= 25;
    const rawDiff = ((req.beam_azimuth_deg - req.target_azimuth_deg + 180) % 360 + 360) % 360 - 180;
    const angleDiff = Math.abs(rawDiff);
    const beamFactor = Math.max(0.15, Math.cos((Math.min(angleDiff, 85) * Math.PI) / 180));
    const beamAttenuationDb = Number((-20 * Math.log10(beamFactor)).toFixed(2));
    const baseGain = req.input_snr_db <= 5 ? 4.43 : 3.88;
    const snrGain = Number((baseGain * req.spectral_gate_strength * beamFactor).toFixed(2));
    const outputSnr = Number((req.input_snr_db + snrGain).toFixed(2));
    const loopLatency =
      req.wearable_mode && req.window_ms <= 25 ? 7.4 : req.window_ms === 64 ? 14.2 : 9.2;

    return {
      mode: 'deterministic_zero_gpu',
      window_ms: req.window_ms,
      resolves_close_tones: resolvesCloseTones,
      input_snr_db: req.input_snr_db,
      output_snr_db: outputSnr,
      snr_gain_db: snrGain,
      beam_attenuation_db: beamAttenuationDb,
      loop_latency_ms: loopLatency,
      within_10ms_budget: loopLatency < 10.0,
      takeaway: `Window ${req.window_ms} ms (${resolvesCloseTones ? 'resolves' : 'merges'} close tones, Lab 01); SNR ${req.input_snr_db} dB -> ${outputSnr} dB (+${snrGain} dB, Lab 02); loop=${loopLatency} ms.`,
    };
  },

  processWav: async (req: ProcessWavRequest): Promise<ProcessWavResponse> => {
    let samples: Float64Array;
    let sampleRate = 16000;
    let origWavBytes: Uint8Array;

    if (req.use_sample || !req.wav_b64) {
      samples = generateSampleSamples(req.sample_kind ?? 'dual_tone_noisy', 1.5, 16000);
      origWavBytes = encodeWav16BitMono(samples, 16000);
    } else {
      origWavBytes = base64ToUint8(req.wav_b64);
      const decoded = decodeWavMono(origWavBytes);
      samples = decoded.samples;
      sampleRate = decoded.sampleRate;
    }

    const maxSamples = sampleRate * 4;
    if (samples.length > maxSamples) {
      samples = samples.subarray(0, maxSamples);
    }

    const gateStrength = Math.max(0, Math.min(1, req.gate_strength));
    const windowMs = req.window_ms === 10 || req.window_ms === 64 ? req.window_ms : 25;
    const winLen = Math.max(32, Math.round((sampleRate * windowMs) / 1000));
    const hop = Math.max(16, winLen >> 1);
    const nFft = nextPow2(winLen);
    const halfBins = (nFft >> 1) + 1;

    const hann = new Float64Array(winLen);
    for (let i = 0; i < winLen; i += 1) {
      hann[i] = 0.5 * (1 - Math.cos((2 * Math.PI * i) / Math.max(1, winLen - 1)));
    }

    const frameStarts: number[] = [];
    for (let s = 0; s <= Math.max(0, samples.length - winLen); s += hop) {
      frameStarts.push(s);
    }
    if (frameStarts.length === 0) frameStarts.push(0);

    const framesRe: Float64Array[] = [];
    const framesIm: Float64Array[] = [];
    const avgBefore = new Float64Array(halfBins);

    for (const start of frameStarts) {
      const re = new Float64Array(nFft);
      const im = new Float64Array(nFft);
      for (let i = 0; i < winLen; i += 1) {
        const idx = start + i;
        re[i] = (idx < samples.length ? samples[idx] : 0) * hann[i];
      }
      fftInPlace(re, im, false);
      framesRe.push(re);
      framesIm.push(im);
      for (let k = 0; k < halfBins; k += 1) {
        avgBefore[k] += Math.hypot(re[k], im[k]);
      }
    }

    const nFrames = framesRe.length;
    for (let k = 0; k < halfBins; k += 1) {
      avgBefore[k] /= nFrames;
    }

    const sortedMags = Array.from(avgBefore.subarray(1)).sort((a, b) => a - b);
    const medianBinMag = sortedMags.length > 0 ? sortedMags[sortedMags.length >> 1] : 0;
    const noiseThresh = medianBinMag * (1.35 + 1.15 * gateStrength);

    const outLen = frameStarts[frameStarts.length - 1] + winLen;
    const recon = new Float64Array(outLen);
    const winNorm = new Float64Array(outLen);
    const avgAfter = new Float64Array(halfBins);
    const minGain = Math.max(0.06, 1.0 - 0.92 * gateStrength);

    for (let fIdx = 0; fIdx < nFrames; fIdx += 1) {
      const start = frameStarts[fIdx];
      const srcRe = framesRe[fIdx];
      const srcIm = framesIm[fIdx];
      const gRe = new Float64Array(nFft);
      const gIm = new Float64Array(nFft);

      for (let k = 0; k < halfBins; k += 1) {
        const mag = Math.hypot(srcRe[k], srcIm[k]);
        let gain = 1.0;
        if (mag <= 1e-12) {
          gain = minGain;
        } else if (mag < noiseThresh) {
          const ratio = mag / Math.max(noiseThresh, 1e-12);
          gain = minGain + (1 - minGain) * ratio * ratio;
        }
        const vr = srcRe[k] * gain;
        const vi = srcIm[k] * gain;
        gRe[k] = vr;
        gIm[k] = vi;
        if (k > 0 && k < nFft >> 1) {
          gRe[nFft - k] = vr;
          gIm[nFft - k] = -vi;
        }
        avgAfter[k] += Math.hypot(vr, vi);
      }

      fftInPlace(gRe, gIm, true);
      for (let i = 0; i < winLen; i += 1) {
        const w = hann[i];
        recon[start + i] += gRe[i] * w;
        winNorm[start + i] += w * w;
      }
    }

    for (let k = 0; k < halfBins; k += 1) {
      avgAfter[k] /= nFrames;
    }

    const processed = new Float64Array(samples.length);
    for (let i = 0; i < samples.length; i += 1) {
      const denom = i < winNorm.length && winNorm[i] > 1e-6 ? winNorm[i] : 1;
      const val = i < recon.length ? recon[i] / denom : 0;
      processed[i] = Math.max(-0.98, Math.min(0.98, val));
    }

    let sigBefore = 0;
    let noiBefore = 1e-12;
    let sigAfter = 0;
    let noiAfter = 1e-12;
    for (let k = 0; k < halfBins; k += 1) {
      const mb = avgBefore[k];
      const ma = avgAfter[k];
      if (mb >= noiseThresh) {
        sigBefore += mb * mb;
        sigAfter += ma * ma;
      } else {
        noiBefore += mb * mb;
        noiAfter += ma * ma;
      }
    }
    const snrBeforeDb = 10 * Math.log10((sigBefore + 1e-12) / noiBefore);
    const snrAfterDb = 10 * Math.log10((sigAfter + 1e-12) / noiAfter);
    const estimatedSnrGainDb = Number(Math.max(0, snrAfterDb - snrBeforeDb).toFixed(2));

    const maxDisplayBin = Math.max(
      32,
      Math.min(halfBins, Math.round((2400 * nFft) / sampleRate))
    );
    const spectrumBefore = downsampleBins(avgBefore, maxDisplayBin, 32);
    const spectrumAfter = downsampleBins(avgAfter, maxDisplayBin, 32);
    const resolvedPeaks = detectResolvedPeaks(avgAfter, sampleRate, nFft, windowMs);
    const processedWav = encodeWav16BitMono(processed, sampleRate);

    return {
      sample_rate: sampleRate,
      duration_s: Number((samples.length / sampleRate).toFixed(3)),
      window_ms: windowMs,
      gate_strength: gateStrength,
      input_rms_db: rmsDb(samples),
      output_rms_db: rmsDb(processed),
      estimated_snr_gain_db: estimatedSnrGainDb,
      spectrum_before: spectrumBefore,
      spectrum_after: spectrumAfter,
      resolved_peaks: resolvedPeaks,
      resolves_close_tones: resolvedPeaks.length >= 2 && windowMs >= 25,
      processed_wav_b64: uint8ToBase64(processedWav),
      original_wav_b64: uint8ToBase64(origWavBytes),
    };
  },

  getCareParityReport: async (): Promise<CareParityReport> => ({
    mode: 'deterministic_zero_gpu',
    baseline_pooled_wer_pct: 6.5,
    baseline_worst_group_ratio: 6.7,
    adapted_worst_group_ratio: 1.6,
    groups: [
      { group: 'standard', baseline_wer_pct: 3.5, adapted_wer_pct: 3.4 },
      { group: 'elderly', baseline_wer_pct: 11.2, adapted_wer_pct: 4.9 },
      { group: 'dysarthric', baseline_wer_pct: 23.3, adapted_wer_pct: 5.5 },
      { group: 'post_stroke', baseline_wer_pct: 19.8, adapted_wer_pct: 5.2 },
    ],
    lab_anchor: 'lab06_speakers_and_clinical_health',
    takeaway:
      'Pooled 6.5% WER masks 23.3% atypical-speech error (6.7x gap); per-speaker adaptation targets <= 1.8x parity.',
  }),

  listCareProfiles: async (): Promise<CareProfileRecord[]> => [...standaloneCareProfiles],

  createCareProfile: async (req: CareProfileCreate): Promise<CareProfileRecord> => {
    if (!isConsentActive(req.consent_grant_id, 'care')) {
      throw new ApiError(
        403,
        'ConsentRevoked: active consent grant required for Auralis Care profile.'
      );
    }
    const rec: CareProfileRecord = {
      profile_id: nextHexId('care'),
      speaker_id: req.speaker_id,
      display_name: req.display_name,
      speech_group: req.speech_group,
      consent_grant_id: req.consent_grant_id,
      pause_tolerance_ms: req.pause_tolerance_ms,
      adapter_status: 'personalized_ready',
      created_at: new Date().toISOString(),
    };
    standaloneCareProfiles.unshift(rec);
    return rec;
  },

  logCareCheckin: async (
    profileId: string,
    req: CareCheckinRequest
  ): Promise<CareCheckinResponse> => {
    const exists = standaloneCareProfiles.some((p) => p.profile_id === profileId);
    if (!exists) {
      throw new ApiError(404, `Profile not found: ${profileId}`);
    }
    const history = standaloneCareCheckins.get(profileId) ?? [];
    let driftZ = 0.0;
    if (history.length >= 2) {
      const rates = history.map((h) => h.speaking_rate_wpm);
      const mean = rates.reduce((a, b) => a + b, 0) / rates.length;
      const variance =
        rates.reduce((acc, r) => acc + (r - mean) * (r - mean), 0) / (rates.length - 1);
      const stdev = Math.sqrt(variance) || 5.0;
      driftZ = Number(((req.speaking_rate_wpm - mean) / stdev).toFixed(2));
    }
    history.push({ ...req });
    standaloneCareCheckins.set(profileId, history);

    const qualityOk = req.recording_snr_db >= 12.0;
    const confound = qualityOk
      ? null
      : `Low recording SNR (${req.recording_snr_db} dB < 12 dB): channel noise may confound biomarker drift.`;

    return {
      profile_id: profileId,
      checkin_id: nextHexId('chk'),
      recorded_at: new Date().toISOString(),
      within_person_drift_z: driftZ,
      recording_quality_ok: qualityOk,
      confound_warning: confound,
      summary: `Within-person speaking-rate drift z=${driftZ} (${qualityOk ? 'quality-verified' : 'confound-flagged'}).`,
    };
  },

  analyzeCareWav: async (req: AnalyzeCareWavRequest): Promise<AnalyzeCareWavResponse> => {
    let samples: Float64Array;
    let sampleRate = 16000;
    let origWavBytes: Uint8Array;

    if (req.use_sample || !req.wav_b64) {
      samples = generateSampleSamples(req.sample_kind ?? 'speech_cadence', 1.5, 16000);
      origWavBytes = encodeWav16BitMono(samples, 16000);
    } else {
      origWavBytes = base64ToUint8(req.wav_b64);
      const decoded = decodeWavMono(origWavBytes);
      samples = decoded.samples;
      sampleRate = decoded.sampleRate;
    }

    const cadence = analyzeStandaloneFrameCadence(samples, sampleRate);
    const voicedF0s: number[] = [];
    const voicedPeriods: Array<{ frameIdx: number; period: number }> = [];
    const voicedHnrs: number[] = [];

    for (let idx = 0; idx < cadence.frameStarts.length; idx += 1) {
      if (!cadence.activeMask[idx]) continue;
      const start = cadence.frameStarts[idx];
      const { f0Hz, hnrDb } = autocorrPitchHnr(
        cadence.capped,
        start,
        cadence.frameLen,
        sampleRate
      );
      if (f0Hz !== null && hnrDb !== null) {
        voicedF0s.push(f0Hz);
        voicedPeriods.push({ frameIdx: idx, period: 1.0 / f0Hz });
        voicedHnrs.push(hnrDb);
      }
    }

    let f0Hz = 0.0;
    if (voicedF0s.length > 0) {
      const sortedF0 = [...voicedF0s].sort((a, b) => a - b);
      const mid = Math.floor(sortedF0.length / 2);
      const medianF0 =
        sortedF0.length % 2 === 1
          ? sortedF0[mid]
          : 0.5 * (sortedF0[mid - 1] + sortedF0[mid]);
      f0Hz = Number(medianF0.toFixed(1));
    }

    const hnrDb =
      voicedHnrs.length > 0
        ? Number((voicedHnrs.reduce((a, b) => a + b, 0) / voicedHnrs.length).toFixed(2))
        : 0.0;

    const periodDiffs: number[] = [];
    for (let k = 1; k < voicedPeriods.length; k += 1) {
      const prev = voicedPeriods[k - 1];
      const curr = voicedPeriods[k];
      if (curr.frameIdx - prev.frameIdx <= 2) {
        const ratio =
          Math.max(curr.period, prev.period) / Math.max(Math.min(curr.period, prev.period), 1e-9);
        if (ratio <= 1.3) {
          periodDiffs.push(Math.abs(curr.period - prev.period));
        }
      }
    }

    let jitterPct = 0.0;
    if (periodDiffs.length > 0 && voicedPeriods.length > 0) {
      const meanPeriod =
        voicedPeriods.reduce((acc, item) => acc + item.period, 0) / voicedPeriods.length;
      const meanDiff = periodDiffs.reduce((a, b) => a + b, 0) / periodDiffs.length;
      jitterPct = Number(((meanDiff / Math.max(meanPeriod, 1e-9)) * 100.0).toFixed(2));
    }

    const speakingRateWpm =
      cadence.durationS > 0 && cadence.estimatedSyllables > 0
        ? Number(((cadence.estimatedSyllables / cadence.durationS) * 40.0).toFixed(1))
        : 0.0;

    const snrRatio = cadence.activeRms / Math.max(cadence.noiseRms, 1e-6);
    const recordingSnrDb = Number(
      Math.max(-10.0, Math.min(60.0, 20 * Math.log10(Math.max(snrRatio, 1e-6)))).toFixed(2)
    );
    const recordingQualityOk = recordingSnrDb >= 12.0;
    const confoundWarning = recordingQualityOk
      ? null
      : `Low recording SNR (${recordingSnrDb} dB < 12 dB): channel noise may confound vocal biomarker measurements.`;

    let checkin: CareCheckinResponse | null = null;
    if (req.profile_id) {
      checkin = await standaloneApi.logCareCheckin(req.profile_id, {
        speaking_rate_wpm: Math.max(1.0, speakingRateWpm),
        pause_ratio: Math.max(0.0, Math.min(1.0, cadence.pauseRatio)),
        harmonic_noise_ratio_db: hnrDb,
        recording_snr_db: recordingSnrDb,
      });
    }

    return {
      engine: 'pure_ts_autocorr_biomarker_dsp',
      sample_rate: sampleRate,
      duration_s: cadence.durationS,
      f0_hz: f0Hz,
      jitter_pct: jitterPct,
      pause_ratio: cadence.pauseRatio,
      speaking_rate_wpm: speakingRateWpm,
      harmonic_noise_ratio_db: hnrDb,
      recording_snr_db: recordingSnrDb,
      recording_quality_ok: recordingQualityOk,
      confound_warning: confoundWarning,
      voiced_frames: voicedF0s.length,
      total_frames: cadence.frameStarts.length,
      voiced_segments: cadence.voicedSegments,
      estimated_syllables: cadence.estimatedSyllables,
      checkin,
      original_wav_b64: uint8ToBase64(origWavBytes),
    };
  },

  runBridgeCurationAudit: async (
    req: BridgeCurationRequest
  ): Promise<BridgeCurationResponse> => {
    const t = req.confidence_threshold;
    const frac = Math.max(0, Math.min(1, (t - 0.5) / 0.4));
    const labelAcc = Number((90.5 + frac * (98.7 - 90.5)).toFixed(1));
    const regionalShare = req.stratified_quota_enabled
      ? Number(Math.max(26.5, 28.7 - frac * 2.2).toFixed(1))
      : Number((28.7 - frac * (28.7 - 2.6)).toFixed(1));
    const passesFloor = regionalShare >= 25.0;

    return {
      mode: 'deterministic_zero_gpu',
      confidence_threshold: t,
      stratified_quota_enabled: req.stratified_quota_enabled,
      label_accuracy_pct: labelAcc,
      regional_accent_share_pct: regionalShare,
      passes_accent_floor_25pct: passesFloor,
      takeaway: `Threshold ${t.toFixed(2)} (${req.stratified_quota_enabled ? 'stratified' : 'global'}): label accuracy=${labelAcc}%, regional-accent share=${regionalShare}% (${passesFloor ? 'PASS >= 25% floor' : 'FAIL: accent erasure risk, Lab 07'}).`,
    };
  },

  listConsents: async (): Promise<ConsentGrantRecord[]> => [...standaloneConsents],

  createConsent: async (req: ConsentGrantCreate): Promise<ConsentGrantRecord> => {
    const now = new Date();
    const expires = new Date(now.getTime() + req.expires_days * 86400 * 1000);
    const grantId = nextHexId('grant');
    const rec: ConsentGrantRecord = {
      grant_id: grantId,
      speaker_id: req.speaker_id,
      speaker_label: req.speaker_label,
      allowed_products: [...req.allowed_products],
      scope: req.scope,
      status: 'active',
      created_at: now.toISOString(),
      expires_at: expires.toISOString(),
      revoked_at: null,
      sha256_signature: deterministicSignature(
        `${grantId}:${req.speaker_id}:${req.scope}:${now.toISOString()}`
      ),
    };
    standaloneConsents.unshift(rec);
    return rec;
  },

  revokeConsent: async (grantId: string): Promise<ConsentGrantRecord> => {
    const idx = standaloneConsents.findIndex((c) => c.grant_id === grantId);
    if (idx === -1) {
      throw new ApiError(404, 'Consent grant not found');
    }
    const updated: ConsentGrantRecord = {
      ...standaloneConsents[idx],
      status: 'revoked',
      revoked_at: new Date().toISOString(),
    };
    standaloneConsents[idx] = updated;
    return updated;
  },

  verifyAudio: async (req: ShieldVerifyRequest): Promise<ShieldVerifyResponse> => {
    const consentOk = req.consent_grant_id ? isConsentActive(req.consent_grant_id) : true;
    const cleanEer = 1.15;
    let far = 1.15;
    let frr = 1.15;

    if (req.channel_profile === 'telephony_g711_8k') {
      if (req.calibration_mode === 'uncalibrated_clean_threshold') {
        far = 4.6;
        frr = 8.3;
      } else {
        far = 2.1;
        frr = 2.4;
      }
    } else if (req.channel_profile === 'voip_opus_16k') {
      if (req.calibration_mode === 'uncalibrated_clean_threshold') {
        far = 3.2;
        frr = 5.1;
      } else {
        far = 1.6;
        frr = 1.9;
      }
    } else if (req.channel_profile === 'room_reverb') {
      if (req.calibration_mode === 'uncalibrated_clean_threshold') {
        far = 3.8;
        frr = 6.4;
      } else {
        far = 1.9;
        frr = 2.2;
      }
    }

    const watermarkDetected =
      req.watermark_expected &&
      (req.channel_profile !== 'telephony_g711_8k' ||
        req.calibration_mode === 'channel_calibrated');

    let decision: 'allow' | 'challenge' | 'block' = 'allow';
    if (!consentOk) decision = 'block';
    else if (far > 3.5 || !watermarkDetected) decision = 'challenge';

    return {
      mode: 'deterministic_zero_gpu',
      channel_profile: req.channel_profile,
      calibration_mode: req.calibration_mode,
      watermark_detected: watermarkDetected,
      consent_verified: consentOk,
      clean_eer_pct: cleanEer,
      effective_far_pct: far,
      effective_frr_pct: frr,
      decision,
      takeaway: `Channel=${req.channel_profile} (${req.calibration_mode}): FAR=${far}%, FRR=${frr}% vs Clean EER=${cleanEer}% (Lab 08 benchmark).`,
    };
  },

  degradeWavTelephony: async (req: DegradeWavRequest): Promise<DegradeWavResponse> => {
    let samples: Float64Array;
    let originalSr = 16000;
    let origWavBytes: Uint8Array;

    if (req.use_sample || !req.wav_b64) {
      samples = generateSampleSamples(req.sample_kind ?? 'speech_cadence', 1.5, 16000);
      origWavBytes = encodeWav16BitMono(samples, 16000);
    } else {
      origWavBytes = base64ToUint8(req.wav_b64);
      const decoded = decodeWavMono(origWavBytes);
      samples = decoded.samples;
      originalSr = decoded.sampleRate;
    }

    const codecSr = 8000;
    const n = samples.length;
    const filtered = new Float64Array(n);
    for (let i = 0; i < n; i += 1) {
      const prevS = i > 0 ? samples[i - 1] : samples[i];
      const nextS = i + 1 < n ? samples[i + 1] : samples[i];
      filtered[i] = 0.25 * prevS + 0.5 * samples[i] + 0.25 * nextS;
    }

    const ratio = originalSr / codecSr;
    const n8k = Math.max(1, Math.round(n / ratio));
    const down8k = new Float64Array(n8k);
    for (let k = 0; k < n8k; k += 1) {
      const pos = k * ratio;
      const idx = Math.min(n - 1, Math.floor(pos));
      const frac = pos - idx;
      const nxt = Math.min(n - 1, idx + 1);
      const val = filtered[idx] * (1 - frac) + filtered[nxt] * frac;
      down8k[k] = muLawQuantize(val);
    }

    const degraded = new Float64Array(n);
    for (let i = 0; i < n; i += 1) {
      const pos = i / ratio;
      const idx = Math.min(n8k - 1, Math.floor(pos));
      const frac = pos - idx;
      const nxt = Math.min(n8k - 1, idx + 1);
      const val = down8k[idx] * (1 - frac) + down8k[nxt] * frac;
      degraded[i] = Math.max(-0.98, Math.min(0.98, val));
    }

    let sigPower = 0;
    let errPower = 0;
    for (let i = 0; i < n; i += 1) {
      sigPower += samples[i] * samples[i];
      const d = samples[i] - degraded[i];
      errPower += d * d;
    }
    sigPower /= n;
    errPower /= n;
    const sdrDb =
      errPower <= 1e-12
        ? 60.0
        : Number((10 * Math.log10(Math.max(sigPower, 1e-12) / errPower)).toFixed(2));

    const degradedWav = encodeWav16BitMono(degraded, originalSr);

    return {
      original_sr: originalSr,
      codec_sr: codecSr,
      companding: 'g711_mu_law_8bit',
      duration_s: Number((n / originalSr).toFixed(3)),
      signal_distortion_db: sdrDb,
      degraded_wav_b64: uint8ToBase64(degradedWav),
      original_wav_b64: uint8ToBase64(origWavBytes),
      takeaway: `Real ${originalSr} Hz -> ${codecSr} Hz G.711 mu-law 8-bit codec shift (measured SDR ${sdrDb} dB). High frequencies > 4 kHz are stripped and quantization noise alters spectral cues used by uncalibrated detectors (Lab 08).`,
    };
  },

  stressHearWav: async (req: StressWavRequest): Promise<StressWavResponse> => {
    let samples: Float64Array;
    let sampleRate = 16000;
    let origWavBytes: Uint8Array;

    if (req.use_sample || !req.wav_b64) {
      samples = generateSampleSamples(req.sample_kind ?? 'speech_cadence', 1.5, 16000);
      origWavBytes = encodeWav16BitMono(samples, 16000);
    } else {
      origWavBytes = base64ToUint8(req.wav_b64);
      const decoded = decodeWavMono(origWavBytes);
      samples = decoded.samples;
      sampleRate = decoded.sampleRate;
    }

    const n = samples.length;
    const rt60 = Math.max(0.0, Math.min(2.0, Number(req.reverb_rt60_s)));
    const lossPct = Math.max(0.0, Math.min(50.0, Number(req.packet_loss_pct)));
    const snrDb = Math.max(-10.0, Math.min(30.0, Number(req.noise_snr_db)));
    const usePhone = Boolean(req.phone_codec);

    // 1. Parallel Schroeder comb-filter room reverb
    let sig = new Float64Array(n);
    if (rt60 > 0.01) {
      const delaysMs = [29.7, 37.1, 43.7];
      const wet = new Float64Array(n);
      for (const dMs of delaysMs) {
        const dSamp = Math.max(1, Math.round((sampleRate * dMs) / 1000.0));
        const delayS = dSamp / sampleRate;
        const gain = Math.min(0.86, Math.pow(10, (-3.0 * delayS) / Math.max(rt60, 0.05)));
        const comb = new Float64Array(n);
        for (let i = 0; i < n; i += 1) {
          const delayed = i >= dSamp ? comb[i - dSamp] : 0.0;
          comb[i] = samples[i] + gain * delayed;
          wet[i] += comb[i];
        }
      }
      const wetMix = Math.min(0.55, 0.15 + 0.3 * rt60);
      const dryMix = 1.0 - 0.5 * wetMix;
      const invDelays = wetMix / delaysMs.length;
      for (let i = 0; i < n; i += 1) {
        sig[i] = dryMix * samples[i] + invDelays * wet[i];
      }
    } else {
      sig.set(samples);
    }

    // 2. 20 ms frame packet-loss dropouts
    const frameLen = Math.max(1, Math.round(sampleRate * 0.02));
    const totalFrames = Math.max(1, Math.ceil(n / frameLen));
    const lossProb = lossPct / 100.0;
    const frameRolls = lcgNoise(totalFrames, 9021020);
    let droppedFrames = 0;
    for (let f = 0; f < totalFrames; f += 1) {
      const u = (frameRolls[f] + 1.0) * 0.5;
      if (lossProb > 0 && u < lossProb) {
        droppedFrames += 1;
        const start = f * frameLen;
        const end = Math.min(n, start + frameLen);
        for (let i = start; i < end; i += 1) {
          sig[i] = 0.0;
        }
      }
    }

    // 3. Deterministic broadband noise at target SNR
    let sigPower = 0;
    for (let i = 0; i < n; i += 1) {
      sigPower += samples[i] * samples[i];
    }
    sigPower /= Math.max(1, n);
    const cleanRms = Math.sqrt(Math.max(sigPower, 1e-12));
    const rawNoise = lcgNoise(n, 771203);
    let noisePower = 0;
    for (let i = 0; i < n; i += 1) {
      noisePower += rawNoise[i] * rawNoise[i];
    }
    const noiseRms = Math.sqrt(Math.max(noisePower / Math.max(1, n), 1e-12));
    const targetNoiseRms = cleanRms / Math.pow(10, snrDb / 20.0);
    const noiseScale = targetNoiseRms / noiseRms;
    for (let i = 0; i < n; i += 1) {
      sig[i] += rawNoise[i] * noiseScale;
    }

    // 4. Optional 8 kHz G.711 mu-law telephony codec
    if (usePhone) {
      const codecSr = 8000;
      const filtered = new Float64Array(n);
      for (let i = 0; i < n; i += 1) {
        const prevS = i > 0 ? sig[i - 1] : sig[i];
        const nextS = i + 1 < n ? sig[i + 1] : sig[i];
        filtered[i] = 0.25 * prevS + 0.5 * sig[i] + 0.25 * nextS;
      }
      const ratio = sampleRate / codecSr;
      const n8k = Math.max(1, Math.round(n / ratio));
      const down8k = new Float64Array(n8k);
      for (let k = 0; k < n8k; k += 1) {
        const pos = k * ratio;
        const idx = Math.min(n - 1, Math.floor(pos));
        const frac = pos - idx;
        const nxt = Math.min(n - 1, idx + 1);
        down8k[k] = muLawQuantize(filtered[idx] * (1 - frac) + filtered[nxt] * frac);
      }
      const up = new Float64Array(n);
      for (let i = 0; i < n; i += 1) {
        const pos = i / ratio;
        const idx = Math.min(n8k - 1, Math.floor(pos));
        const frac = pos - idx;
        const nxt = Math.min(n8k - 1, idx + 1);
        up[i] = down8k[idx] * (1 - frac) + down8k[nxt] * frac;
      }
      sig = up;
    }

    const stressed = new Float64Array(n);
    let errPower = 0;
    for (let i = 0; i < n; i += 1) {
      const clamped = Math.max(-0.98, Math.min(0.98, sig[i]));
      stressed[i] = clamped;
      const diff = samples[i] - clamped;
      errPower += diff * diff;
    }
    errPower /= Math.max(1, n);
    const sdrDb =
      errPower <= 1e-12 ? 30.0 : 10 * Math.log10(Math.max(sigPower, 1e-12) / errPower);
    const snrDropDb = Number(Math.max(0.0, 30.0 - sdrDb).toFixed(2));
    const stressedWav = encodeWav16BitMono(stressed, sampleRate);
    const codecLabel = usePhone ? ' + 8 kHz G.711 mu-law' : '';

    return {
      original_wav_b64: uint8ToBase64(origWavBytes),
      stressed_wav_b64: uint8ToBase64(stressedWav),
      reverb_rt60_s: Number(rt60.toFixed(2)),
      packet_loss_pct: Number(lossPct.toFixed(1)),
      noise_snr_db: Number(snrDb.toFixed(1)),
      phone_codec: usePhone,
      dropped_frames: droppedFrames,
      total_frames: totalFrames,
      estimated_snr_drop_db: snrDropDb,
      takeaway: `Applied RT60 ${rt60.toFixed(2)} s comb reverb, ${droppedFrames}/${totalFrames} dropped 20 ms frames (${lossPct.toFixed(1)}%), ${snrDb.toFixed(1)} dB noise${codecLabel}. Measured signal drop: ${snrDropDb.toFixed(1)} dB.`,
    };
  },

  runEvals: async (): Promise<EvalReport> => ({
    ...SNAPSHOT.eval_report,
    generated_at: new Date().toISOString(),
  }),

  getLatestEvals: async (): Promise<EvalReport> => SNAPSHOT.eval_report,
};
