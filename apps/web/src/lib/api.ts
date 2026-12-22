import { ApiError } from './errors';
import { standaloneApi } from './standalone';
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
} from './types';

export { ApiError };

export const API_BASE =
  (import.meta.env.VITE_API_BASE as string | undefined)?.replace(/\/$/, '') ||
  'http://localhost:8000';

export type BackendMode = 'checking' | 'live_api' | 'browser_standalone';

let cachedMode: BackendMode = 'checking';
let probePromise: Promise<'live_api' | 'browser_standalone'> | null = null;
const modeListeners = new Set<(mode: BackendMode) => void>();

function setBackendMode(next: BackendMode): void {
  if (cachedMode !== next) {
    cachedMode = next;
    for (const listener of modeListeners) {
      listener(next);
    }
  }
}

export function getBackendMode(): BackendMode {
  return cachedMode;
}

export function onBackendModeChange(listener: (mode: BackendMode) => void): () => void {
  modeListeners.add(listener);
  return () => {
    modeListeners.delete(listener);
  };
}

async function probeBackend(): Promise<'live_api' | 'browser_standalone'> {
  const controller = new AbortController();
  const timeout = window.setTimeout(() => controller.abort(), 1200);
  try {
    const res = await fetch(`${API_BASE}/healthz`, {
      method: 'GET',
      signal: controller.signal,
    });
    if (res.ok) {
      setBackendMode('live_api');
      return 'live_api';
    }
  } catch {
    // unreachable or timed out -> Browser-Standalone fallback
  } finally {
    window.clearTimeout(timeout);
  }
  setBackendMode('browser_standalone');
  return 'browser_standalone';
}

export async function ensureBackendMode(): Promise<'live_api' | 'browser_standalone'> {
  if (cachedMode === 'live_api' || cachedMode === 'browser_standalone') {
    return cachedMode;
  }
  if (!probePromise) {
    probePromise = probeBackend().finally(() => {
      probePromise = null;
    });
  }
  return probePromise;
}

export async function recheckBackend(): Promise<'live_api' | 'browser_standalone'> {
  setBackendMode('checking');
  probePromise = probeBackend().finally(() => {
    probePromise = null;
  });
  return probePromise;
}

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...(init?.headers ?? {}),
    },
    ...init,
  });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const errBody = (await res.json()) as { detail?: string };
      if (errBody?.detail) detail = errBody.detail;
    } catch {
      // keep statusText
    }
    throw new ApiError(res.status, detail);
  }
  return (await res.json()) as T;
}

async function withFallback<T>(
  liveCall: () => Promise<T>,
  standaloneCall: () => Promise<T>
): Promise<T> {
  const mode = await ensureBackendMode();
  if (mode === 'browser_standalone') {
    return standaloneCall();
  }
  try {
    return await liveCall();
  } catch (err) {
    // Preserve intentional HTTP API errors (e.g. 403 ConsentRevoked, 404, 400)
    if (err instanceof ApiError) {
      throw err;
    }
    setBackendMode('browser_standalone');
    return standaloneCall();
  }
}

export function buildAudioWsUrl(sessionId: string): string {
  const wsBase = API_BASE.replace(/^http:/, 'ws:').replace(/^https:/, 'wss:');
  return `${wsBase}/ws/v1/audio/${encodeURIComponent(sessionId)}`;
}

export function buildSampleWavUrl(kind: SampleWavKind): string {
  return `${API_BASE}/api/v1/audio/sample-wav?kind=${encodeURIComponent(kind)}`;
}

export const auralisApi = {
  healthz: () =>
    withFallback(
      () => requestJson<{ status: string; platform: string; mode: string }>('/healthz'),
      () => standaloneApi.healthz()
    ),

  getPlatformOverview: () =>
    withFallback(
      () => requestJson<PlatformOverview>('/api/v1/platform/overview'),
      () => standaloneApi.getPlatformOverview()
    ),

  getPlatformProviders: () =>
    withFallback(
      () => requestJson<ProvidersStatus>('/api/v1/platform/providers'),
      () => standaloneApi.getPlatformProviders()
    ),

  getResearchTraceability: () =>
    withFallback(
      () => requestJson<TraceabilityBundle>('/api/v1/research/traceability'),
      () => standaloneApi.getResearchTraceability()
    ),

  // Duplex Sessions
  createSession: (config: SessionConfig) =>
    withFallback(
      () =>
        requestJson<SessionRecord>('/api/v1/sessions', {
          method: 'POST',
          body: JSON.stringify(config),
        }),
      () => standaloneApi.createSession(config)
    ),

  getSession: (sessionId: string) =>
    withFallback(
      () =>
        requestJson<SessionRecord>(`/api/v1/sessions/${encodeURIComponent(sessionId)}`),
      () => standaloneApi.getSession(sessionId)
    ),

  transcribeDuplexWav: (req: TranscribeWavRequest) =>
    withFallback(
      () =>
        requestJson<TranscribeWavResponse>('/api/v1/duplex/transcribe-wav', {
          method: 'POST',
          body: JSON.stringify(req),
        }),
      () => standaloneApi.transcribeDuplexWav(req)
    ),

  // Hear Acoustic DSP (Deterministic + Real PCM/WAV)
  processAcousticFrame: (req: AcousticProcessRequest) =>
    withFallback(
      () =>
        requestJson<AcousticMetrics>('/api/v1/hear/process-frame', {
          method: 'POST',
          body: JSON.stringify(req),
        }),
      () => standaloneApi.processAcousticFrame(req)
    ),

  processWav: (req: ProcessWavRequest) =>
    withFallback(
      () =>
        requestJson<ProcessWavResponse>('/api/v1/hear/process-wav', {
          method: 'POST',
          body: JSON.stringify(req),
        }),
      () => standaloneApi.processWav(req)
    ),

  stressHearWav: (req: StressWavRequest) =>
    withFallback(
      () =>
        requestJson<StressWavResponse>('/api/v1/hear/stress-wav', {
          method: 'POST',
          body: JSON.stringify(req),
        }),
      () => standaloneApi.stressHearWav(req)
    ),

  // Care Clinical & Inclusive
  getCareParityReport: () =>
    withFallback(
      () => requestJson<CareParityReport>('/api/v1/care/parity-report'),
      () => standaloneApi.getCareParityReport()
    ),

  listCareProfiles: () =>
    withFallback(
      () => requestJson<CareProfileRecord[]>('/api/v1/care/profiles'),
      () => standaloneApi.listCareProfiles()
    ),

  createCareProfile: (req: CareProfileCreate) =>
    withFallback(
      () =>
        requestJson<CareProfileRecord>('/api/v1/care/profiles', {
          method: 'POST',
          body: JSON.stringify(req),
        }),
      () => standaloneApi.createCareProfile(req)
    ),

  logCareCheckin: (profileId: string, req: CareCheckinRequest) =>
    withFallback(
      () =>
        requestJson<CareCheckinResponse>(
          `/api/v1/care/profiles/${encodeURIComponent(profileId)}/checkins`,
          {
            method: 'POST',
            body: JSON.stringify(req),
          }
        ),
      () => standaloneApi.logCareCheckin(profileId, req)
    ),

  analyzeCareWav: (req: AnalyzeCareWavRequest) =>
    withFallback(
      () =>
        requestJson<AnalyzeCareWavResponse>('/api/v1/care/analyze-wav', {
          method: 'POST',
          body: JSON.stringify(req),
        }),
      () => standaloneApi.analyzeCareWav(req)
    ),

  // Bridge Multilingual & Fairness
  runBridgeCurationAudit: (req: BridgeCurationRequest) =>
    withFallback(
      () =>
        requestJson<BridgeCurationResponse>('/api/v1/bridge/curation-audit', {
          method: 'POST',
          body: JSON.stringify(req),
        }),
      () => standaloneApi.runBridgeCurationAudit(req)
    ),

  // Shield Trust, Consent, Real Telephony Codec & Evals
  listConsents: () =>
    withFallback(
      () => requestJson<ConsentGrantRecord[]>('/api/v1/shield/consent'),
      () => standaloneApi.listConsents()
    ),

  createConsent: (req: ConsentGrantCreate) =>
    withFallback(
      () =>
        requestJson<ConsentGrantRecord>('/api/v1/shield/consent', {
          method: 'POST',
          body: JSON.stringify(req),
        }),
      () => standaloneApi.createConsent(req)
    ),

  revokeConsent: (grantId: string) =>
    withFallback(
      () =>
        requestJson<ConsentGrantRecord>(
          `/api/v1/shield/consent/${encodeURIComponent(grantId)}/revoke`,
          { method: 'POST' }
        ),
      () => standaloneApi.revokeConsent(grantId)
    ),

  verifyAudio: (req: ShieldVerifyRequest) =>
    withFallback(
      () =>
        requestJson<ShieldVerifyResponse>('/api/v1/shield/verify', {
          method: 'POST',
          body: JSON.stringify(req),
        }),
      () => standaloneApi.verifyAudio(req)
    ),

  degradeWavTelephony: (req: DegradeWavRequest) =>
    withFallback(
      () =>
        requestJson<DegradeWavResponse>('/api/v1/shield/degrade-wav', {
          method: 'POST',
          body: JSON.stringify(req),
        }),
      () => standaloneApi.degradeWavTelephony(req)
    ),

  runEvals: () =>
    withFallback(
      () => requestJson<EvalReport>('/api/v1/evals/run', { method: 'POST' }),
      () => standaloneApi.runEvals()
    ),

  getLatestEvals: () =>
    withFallback(
      () => requestJson<EvalReport>('/api/v1/evals/latest'),
      () => standaloneApi.getLatestEvals()
    ),
};
