import { type ChangeEvent, useCallback, useEffect, useRef, useState } from 'react';
import {
  Badge,
  Banner,
  Button,
  ButtonRow,
  KeyFigure,
  StatusTag,
  Switch,
  TextField,
  ToggleGroup,
} from '@mehtama1234/signal-desk-ui';
import {
  LatencyWaterfallBar,
  StateMachineStrip,
  type LatencyStage,
  type StripState,
} from '@mehtama1234/signal-desk-ui/charts';
import {
  ReflexTelemetryHUD,
  type ReflexSample,
} from '@mehtama1234/signal-desk-ui/vision';
import {
  base64ToWavUrl,
  fileToBase64,
  makeSyntheticPcmFrame,
  useRealAudio,
} from '../hooks/useRealAudio';
import {
  auralisApi,
  buildAudioWsUrl,
  ensureBackendMode,
  getBackendMode,
  onBackendModeChange,
  type BackendMode,
} from '../lib/api';
import {
  analyzeStandalonePcmFrame,
  extractStandaloneTranscriptDelta,
  stepStandaloneDuplexTurn,
  tokensPerMinute,
} from '../lib/standalone';
import type {
  SessionRecord,
  TranscribeWavResponse,
  TranscriptDelta,
  TurnStateEvent,
} from '../lib/types';

interface DuplexWorkspaceProps {
  onOpenTraceability: () => void;
}

type TransportStatus =
  | 'disconnected'
  | 'connecting'
  | 'connected'
  | 'standalone'
  | 'error';

const DUPLEX_STATES: readonly StripState[] = [
  { id: 'idle', label: 'Idle' },
  { id: 'user_speaking', label: 'User Speaking' },
  { id: 'pause_evaluating', label: 'Pause Eval' },
  { id: 'agent_thinking', label: 'Agent Thinking' },
  { id: 'agent_speaking', label: 'Agent Speaking' },
  { id: 'barge_in_yield', label: 'Barge-In Yield' },
];

export function DuplexWorkspace({ onOpenTraceability }: DuplexWorkspaceProps) {
  const [codecHz, setCodecHz] = useState<'12.5' | '75'>('12.5');
  const [endpointingMode, setEndpointingMode] = useState<'semantic' | 'fixed_300ms'>(
    'semantic'
  );
  const [backendMode, setBackendMode] = useState<BackendMode>(() => getBackendMode());
  const [session, setSession] = useState<SessionRecord | null>(null);
  const [transportStatus, setTransportStatus] = useState<TransportStatus>('disconnected');
  const [turnEvent, setTurnEvent] = useState<TurnStateEvent | null>(null);
  const [lastTrigger, setLastTrigger] = useState<string>('Awaiting session start');
  const [transcript, setTranscript] = useState<TranscriptDelta | null>(null);
  const [probeText, setProbeText] = useState(
    'Please refill Metformin 500mg for Dr. Priya Nair under code RX-409.'
  );
  const [eventLog, setEventLog] = useState<string[]>([]);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Real WAV Transcription & Entity Lock state
  const [wavEntityLock, setWavEntityLock] = useState<boolean>(true);
  const [wavHint, setWavHint] = useState<string>(
    'Confirm Metformin 500mg prescription RX-409 for Dr. Priya Nair.'
  );
  const [uploadedWavB64, setUploadedWavB64] = useState<string | null>(null);
  const [uploadedFileName, setUploadedFileName] = useState<string | null>(null);
  const [transcribeBusy, setTranscribeBusy] = useState<boolean>(false);
  const [wavTranscript, setWavTranscript] = useState<TranscribeWavResponse | null>(null);
  const [wavAudioUrl, setWavAudioUrl] = useState<string | null>(null);

  const wsRef = useRef<WebSocket | null>(null);
  const sessionRef = useRef<SessionRecord | null>(null);
  const { micStatus, micNotice, framesSent, startMicStream, stopMicStream, flushPlayout } =
    useRealAudio();

  useEffect(() => {
    return () => {
      if (wavAudioUrl) URL.revokeObjectURL(wavAudioUrl);
    };
  }, [wavAudioUrl]);

  useEffect(() => {
    sessionRef.current = session;
  }, [session]);

  useEffect(() => {
    return onBackendModeChange((m) => setBackendMode(m));
  }, []);

  const appendLog = useCallback((line: string) => {
    const stamp = new Date().toLocaleTimeString();
    setEventLog((prev) => [`[${stamp}] ${line}`, ...prev].slice(0, 20));
  }, []);

  const applyStandalonePayload = useCallback(
    (activeSession: SessionRecord, payload: Record<string, unknown>) => {
      const kind = String(payload.type ?? 'user_speaking');
      if (kind === 'config_update') {
        const cfgUpdate = (payload.config ?? {}) as Partial<SessionRecord['config']>;
        const nextConfig = { ...activeSession.config, ...cfgUpdate };
        const updated: SessionRecord = {
          ...activeSession,
          config: nextConfig,
          tokens_per_minute: tokensPerMinute(nextConfig.codec_hz),
        };
        sessionRef.current = updated;
        setSession(updated);
        appendLog(
          `standalone config_ack: ${updated.tokens_per_minute.toLocaleString()} tok/min, mode=${updated.config.endpointing_mode}`
        );
        return updated;
      }

      if (kind === 'transcript_probe') {
        const delta = extractStandaloneTranscriptDelta(
          activeSession,
          String(payload.text ?? ''),
          payload.translated_text ? String(payload.translated_text) : null
        );
        setTranscript(delta);
        setLastTrigger(
          `Transcript probe (${delta.critical_entities.length} entities locked)`
        );
        appendLog(
          `standalone transcript_delta: ${delta.critical_entities.length} critical entities locked`
        );
        return activeSession;
      }

      if (kind === 'end_session') {
        setTransportStatus('disconnected');
        stopMicStream();
        setLastTrigger('Session ended cleanly');
        appendLog(`Standalone session ${activeSession.session_id} closed cleanly.`);
        return activeSession;
      }

      const pauseMs = Number(payload.pause_ms ?? 0);
      const isBackchannel = Boolean(payload.is_backchannel ?? false);
      const evt = stepStandaloneDuplexTurn(activeSession, kind, pauseMs, isBackchannel);
      setTurnEvent(evt);
      if (kind === 'pause') {
        setLastTrigger(
          `Pause ${pauseMs} ms (${activeSession.config.endpointing_mode}, p_eot=${evt.p_eot.toFixed(2)})`
        );
      } else if (kind === 'barge_in') {
        setLastTrigger(
          isBackchannel
            ? 'Backchannel ("uh-huh") — agent holds floor'
            : `True Barge-In — playout flush ${evt.barge_in_flush_ms ?? 18} ms`
        );
      } else if (kind === 'agent_reply') {
        setLastTrigger('Agent reply started');
      } else {
        setLastTrigger('User speaking');
      }
      appendLog(
        `standalone turn_state=${evt.state} p_eot=${evt.p_eot} total=${evt.total_latency_ms}ms`
      );
      return activeSession;
    },
    [appendLog, stopMicStream]
  );

  const connectSocket = useCallback(
    (rec: SessionRecord) => {
      if (wsRef.current) {
        wsRef.current.close();
        wsRef.current = null;
      }
      setTransportStatus('connecting');
      const ws = new WebSocket(buildAudioWsUrl(rec.session_id));
      wsRef.current = ws;

      ws.onopen = () => {
        setTransportStatus('connected');
        setLastTrigger('WebSocket connected');
        appendLog(`WebSocket connected to /ws/v1/audio/${rec.session_id}`);
        ws.send(JSON.stringify({ type: 'user_speaking' }));
      };

      ws.onmessage = (evt) => {
        try {
          const data = JSON.parse(String(evt.data)) as Record<string, unknown>;
          if (data.type === 'turn_state') {
            const tEvt = data as unknown as TurnStateEvent;
            setTurnEvent(tEvt);
            const pcmSuffix =
              typeof tEvt.frame_dbfs === 'number'
                ? ` pcm=${tEvt.frame_dbfs.toFixed(1)}dBFS vad=${tEvt.voice_detected ? 'speech' : 'silence'}`
                : '';
            if (typeof tEvt.frame_dbfs === 'number') {
              setLastTrigger(
                `PCM ${tEvt.frame_dbfs.toFixed(1)} dBFS (${tEvt.voice_detected ? 'VAD Speech' : 'Silence'})`
              );
            } else if (tEvt.barge_in_flush_ms) {
              setLastTrigger(`True Barge-In (flush ${tEvt.barge_in_flush_ms} ms)`);
            } else {
              setLastTrigger(`State ${tEvt.state} (p_eot=${tEvt.p_eot.toFixed(2)})`);
            }
            appendLog(
              `turn_state=${tEvt.state} p_eot=${tEvt.p_eot} total=${tEvt.total_latency_ms}ms${pcmSuffix}`
            );
          } else if (data.type === 'transcript_delta') {
            const delta = data as unknown as TranscriptDelta;
            setTranscript(delta);
            setLastTrigger(
              `Transcript probe (${delta.critical_entities.length} entities locked)`
            );
            appendLog(
              `transcript_delta: ${delta.critical_entities.length} critical entities locked`
            );
          } else if (data.type === 'config_ack') {
            appendLog(
              `config_ack: ${String(data.tokens_per_minute)} tok/min, mode=${String(data.endpointing_mode)}`
            );
          } else if (data.type === 'session_ended') {
            setLastTrigger('Session ended cleanly');
            appendLog(`Session ${rec.session_id} closed cleanly.`);
          }
        } catch {
          appendLog('Non-JSON WS message received');
        }
      };

      ws.onerror = () => {
        // Gracefully switch to Browser-Standalone transport if live WS fails
        ws.close();
        wsRef.current = null;
        setTransportStatus('standalone');
        appendLog('Live WebSocket unavailable — switched to Browser-Standalone engine.');
        applyStandalonePayload(rec, { type: 'user_speaking' });
      };

      ws.onclose = () => {
        if (wsRef.current === ws) {
          wsRef.current = null;
          setTransportStatus((prev) => (prev === 'standalone' ? 'standalone' : 'disconnected'));
          stopMicStream();
        }
      };
    },
    [appendLog, applyStandalonePayload, stopMicStream]
  );

  useEffect(() => {
    return () => {
      stopMicStream();
      wsRef.current?.close();
    };
  }, [stopMicStream]);

  const handleStartSession = async () => {
    setErrorMsg(null);
    try {
      const mode = await ensureBackendMode();
      setBackendMode(mode);
      const rec = await auralisApi.createSession({
        product_id: 'duplex',
        architecture_mode: 'hybrid-audio-adapter',
        codec_hz: codecHz === '12.5' ? 12.5 : 75.0,
        endpointing_mode: endpointingMode,
        source_languages: ['en'],
        preserve_voice: false,
        entity_lock: true,
      });
      setSession(rec);
      sessionRef.current = rec;
      appendLog(
        `Created ${rec.session_id} (${rec.tokens_per_minute.toLocaleString()} tok/min)`
      );
      if (mode === 'browser_standalone') {
        setTransportStatus('standalone');
        applyStandalonePayload(rec, { type: 'user_speaking' });
      } else {
        connectSocket(rec);
      }
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Failed to create session');
    }
  };

  const ensureStandaloneSession = async (): Promise<SessionRecord | null> => {
    if (sessionRef.current) return sessionRef.current;
    const mode = await ensureBackendMode();
    if (mode !== 'browser_standalone') return null;
    const rec = await auralisApi.createSession({
      product_id: 'duplex',
      architecture_mode: 'hybrid-audio-adapter',
      codec_hz: codecHz === '12.5' ? 12.5 : 75.0,
      endpointing_mode: endpointingMode,
      source_languages: ['en'],
      preserve_voice: false,
      entity_lock: true,
    });
    setSession(rec);
    sessionRef.current = rec;
    setTransportStatus('standalone');
    appendLog(`Auto-started Browser-Standalone session ${rec.session_id}`);
    return rec;
  };

  const sendPayload = async (payload: Record<string, unknown>) => {
    if (payload.type === 'barge_in' && payload.is_backchannel === false) {
      flushPlayout();
    }

    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      setErrorMsg(null);
      wsRef.current.send(JSON.stringify(payload));
      return;
    }

    if (transportStatus === 'standalone' || backendMode === 'browser_standalone') {
      const active = await ensureStandaloneSession();
      if (active) {
        setErrorMsg(null);
        applyStandalonePayload(active, payload);
        return;
      }
    }

    setErrorMsg('Start a session first.');
  };

  const handlePcmFrame = useCallback(
    (pcmBuffer: ArrayBuffer) => {
      if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
        wsRef.current.send(pcmBuffer);
        return;
      }
      const active = sessionRef.current;
      if (active && transportStatus === 'standalone') {
        const metrics = analyzeStandalonePcmFrame(pcmBuffer);
        const evt = stepStandaloneDuplexTurn(active, 'user_speaking');
        const enriched: TurnStateEvent = {
          ...evt,
          frame_dbfs: metrics.dbfs,
          voice_detected: metrics.voice_detected,
          zero_crossing_rate: metrics.zero_crossing_rate,
        };
        setTurnEvent(enriched);
        setLastTrigger(
          `PCM ${metrics.dbfs.toFixed(1)} dBFS (${metrics.voice_detected ? 'VAD Speech' : 'Silence'})`
        );
        appendLog(
          `standalone pcm=${metrics.dbfs.toFixed(1)}dBFS vad=${metrics.voice_detected ? 'speech' : 'silence'} zcr=${metrics.zero_crossing_rate}`
        );
      }
    },
    [appendLog, transportStatus]
  );

  const handleMicToggle = async (enabled: boolean) => {
    if (!enabled) {
      stopMicStream();
      appendLog('AudioWorklet mic stream stopped.');
      return;
    }
    const isLiveWs = wsRef.current && wsRef.current.readyState === WebSocket.OPEN;
    if (!isLiveWs && transportStatus !== 'standalone') {
      if (backendMode === 'browser_standalone') {
        await ensureStandaloneSession();
      } else {
        setErrorMsg('Start a session before enabling Live Mic Stream.');
        return;
      }
    }
    setErrorMsg(null);
    await startMicStream(handlePcmFrame);
  };

  const handleSendPcmBurst = async () => {
    const isLiveWs = wsRef.current && wsRef.current.readyState === WebSocket.OPEN;
    if (!isLiveWs && transportStatus !== 'standalone') {
      if (backendMode === 'browser_standalone') {
        await ensureStandaloneSession();
      } else {
        setErrorMsg('Start a session first.');
        return;
      }
    }
    setErrorMsg(null);
    handlePcmFrame(makeSyntheticPcmFrame(framesSent * 320));
    appendLog('Sent 20 ms 16-bit binary PCM frame (320 samples @ 16 kHz).');
  };

  const handleCodecChange = (val: string) => {
    const next = val === '75' ? '75' : '12.5';
    setCodecHz(next);
    const hzNum = next === '12.5' ? 12.5 : 75.0;
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(
        JSON.stringify({
          type: 'config_update',
          config: { codec_hz: hzNum },
        })
      );
      wsRef.current.send(JSON.stringify({ type: 'user_speaking' }));
    } else if (sessionRef.current && transportStatus === 'standalone') {
      const updated = applyStandalonePayload(sessionRef.current, {
        type: 'config_update',
        config: { codec_hz: hzNum },
      });
      applyStandalonePayload(updated, { type: 'user_speaking' });
    }
  };

  const handleEndpointingChange = (val: string) => {
    const next = val === 'fixed_300ms' ? 'fixed_300ms' : 'semantic';
    setEndpointingMode(next);
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(
        JSON.stringify({
          type: 'config_update',
          config: { endpointing_mode: next },
        })
      );
      wsRef.current.send(JSON.stringify({ type: 'pause', pause_ms: 350 }));
    } else if (sessionRef.current && transportStatus === 'standalone') {
      const updated = applyStandalonePayload(sessionRef.current, {
        type: 'config_update',
        config: { endpointing_mode: next },
      });
      applyStandalonePayload(updated, { type: 'pause', pause_ms: 350 });
    }
  };

  const handleWavUpload = async (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const b64 = await fileToBase64(file);
      setUploadedWavB64(b64);
      setUploadedFileName(file.name);
      setErrorMsg(null);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Could not read WAV file');
    }
  };

  const handleTranscribeWav = async (useBuiltInSample: boolean) => {
    setTranscribeBusy(true);
    setErrorMsg(null);
    try {
      const res = await auralisApi.transcribeDuplexWav({
        use_sample: useBuiltInSample || !uploadedWavB64,
        sample_kind: 'speech_cadence',
        wav_b64: useBuiltInSample ? undefined : (uploadedWavB64 ?? undefined),
        entity_lock: wavEntityLock,
        reference_hint: wavHint,
      });
      setWavTranscript(res);
      if (res.original_wav_b64) {
        setWavAudioUrl((prev) => {
          if (prev) URL.revokeObjectURL(prev);
          return base64ToWavUrl(res.original_wav_b64!);
        });
      }
      appendLog(
        `transcribe-wav (${res.engine}): ${res.duration_s}s, ${res.voiced_segments} voiced segments, ${res.critical_entities.length} entities locked`
      );
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'WAV transcription failed');
    } finally {
      setTranscribeBusy(false);
    }
  };

  const tokensPerMin =
    turnEvent?.tokens_per_minute ?? (codecHz === '12.5' ? 6000 : 36000);
  const cutoffRiskPct =
    turnEvent?.false_cutoff_risk_pct ?? (endpointingMode === 'semantic' ? 7.0 : 48.5);
  const totalLatency = turnEvent?.total_latency_ms ?? (codecHz === '12.5' ? 278 : 344);
  const latency = turnEvent?.latency_ms ?? {
    capture: 20,
    ingress: 24,
    dsp: 18,
    codec: codecHz === '12.5' ? 52 : 118,
    policy: 86,
    tts: 54,
    egress: 24,
  };

  const waterfallStages: LatencyStage[] = [
    { id: 'capture', label: 'Capture', ms: latency.capture },
    { id: 'ingress', label: 'Ingress', ms: latency.ingress },
    { id: 'dsp', label: 'DSP', ms: latency.dsp },
    {
      id: 'codec',
      label: 'Codec',
      ms: latency.codec,
      note: `${codecHz} Hz (${tokensPerMin.toLocaleString()} tok/min)`,
    },
    { id: 'policy', label: 'Policy', ms: latency.policy },
    { id: 'tts', label: 'TTS', ms: latency.tts },
    { id: 'egress', label: 'Egress', ms: latency.egress },
  ];

  const transportBadgeLabel =
    transportStatus === 'connected'
      ? 'WS: connected'
      : transportStatus === 'standalone'
        ? 'Transport: Standalone'
        : transportStatus === 'connecting'
          ? 'WS: connecting'
          : 'WS: idle';

  return (
    <div className="auralis-workspace">
      <div className="auralis-workspace-head">
        <div>
          <h2 className="auralis-workspace-title">Auralis Duplex Studio</h2>
          <p className="auralis-workspace-dek">
            Real-time turn-taking console comparing 12.5 Hz vs 75 Hz speech tokenization
            (Lab 05) and semantic endpointing vs fixed 300 ms silence timers (Lab 04).
          </p>
        </div>
        <div className="auralis-meta-row">
          <Badge
            kind={
              transportStatus === 'connected'
                ? 'current'
                : transportStatus === 'standalone' || transportStatus === 'connecting'
                  ? 'checking'
                  : 'hold'
            }
          >
            {transportBadgeLabel}
          </Badge>
          <Button variant="quiet" size="sm" onClick={onOpenTraceability}>
            ? Why & Evidence
          </Button>
        </div>
      </div>

      {errorMsg ? (
        <Banner kind="error" title="Session notice" onDismiss={() => setErrorMsg(null)}>
          {errorMsg}
        </Banner>
      ) : null}

      {micNotice ? (
        <Banner kind="info" title="AudioWorklet Mic Fallback">
          {micNotice}
        </Banner>
      ) : null}

      <div className="auralis-grid-2">
        <div className="auralis-panel">
          <p className="auralis-section-label">1. Session & Codec Controls</p>
          <ButtonRow label="Session controls">
            <Button variant="primary" onClick={() => void handleStartSession()}>
              {session ? 'Restart Session' : 'Start Live Session'}
            </Button>
            {session && transportStatus === 'disconnected' && backendMode === 'live_api' ? (
              <Button variant="secondary" onClick={() => connectSocket(session)}>
                Retry WebSocket
              </Button>
            ) : null}
            {session &&
            (transportStatus === 'connected' || transportStatus === 'standalone') ? (
              <Button
                variant="quiet"
                onClick={() => void sendPayload({ type: 'end_session' })}
              >
                End Session
              </Button>
            ) : null}
          </ButtonRow>

          <div className="auralis-panel-sand">
            <div className="auralis-meta-row">
              <Switch
                label="Live Mic Stream (AudioWorklet 20 ms PCM)"
                checked={micStatus === 'streaming'}
                onChange={(e) => void handleMicToggle(e.target.checked)}
              />
              <Badge kind={micStatus === 'streaming' ? 'current' : 'checking'}>
                Mic: {micStatus}
                {micStatus === 'streaming' ? ` (${framesSent} frames)` : ''}
              </Badge>
            </div>
            <ButtonRow label="Binary PCM frame fallback">
              <Button
                variant="secondary"
                size="sm"
                onClick={() => void handleSendPcmBurst()}
              >
                Send 20 ms PCM Test Burst
              </Button>
            </ButtonRow>
          </div>

          <ToggleGroup
            label="Speech Codec Frame Rate (Lab 05)"
            value={codecHz}
            onChange={handleCodecChange}
            options={[
              { value: '12.5', label: '12.5 Hz (6,000 tok/min)' },
              { value: '75', label: '75 Hz (36,000 tok/min)' },
            ]}
          />

          <ToggleGroup
            label="Turn-Taking Endpointing (Lab 04)"
            value={endpointingMode}
            onChange={handleEndpointingChange}
            options={[
              { value: 'semantic', label: 'Semantic (7.0% false cutoff)' },
              { value: 'fixed_300ms', label: '300 ms Fixed Timer (48.5%)' },
            ]}
          />

          <p className="auralis-section-label">2. Live Turn-Taking Triggers</p>
          <ButtonRow label="Turn-taking triggers">
            <Button
              variant="secondary"
              size="sm"
              onClick={() => void sendPayload({ type: 'pause', pause_ms: 350 })}
            >
              Pause (350 ms)
            </Button>
            <Button
              variant="secondary"
              size="sm"
              onClick={() =>
                void sendPayload({ type: 'barge_in', is_backchannel: false })
              }
            >
              True Barge-In
            </Button>
            <Button
              variant="secondary"
              size="sm"
              onClick={() =>
                void sendPayload({ type: 'barge_in', is_backchannel: true })
              }
            >
              Backchannel (&quot;uh-huh&quot;)
            </Button>
            <Button
              variant="quiet"
              size="sm"
              onClick={() => void sendPayload({ type: 'agent_reply' })}
            >
              Agent Reply
            </Button>
          </ButtonRow>
        </div>

        <div className="auralis-panel">
          <p className="auralis-section-label">Live Telemetry & State Machine</p>
          <StateMachineStrip
            label="Duplex turn-taking state machine"
            states={DUPLEX_STATES}
            activeId={turnEvent?.state ?? 'idle'}
            lastTrigger={lastTrigger}
            transitionMs={turnEvent?.barge_in_flush_ms ?? totalLatency}
          />

          <div className="auralis-grid-2">
            <KeyFigure
              size="sm"
              value={`${tokensPerMin.toLocaleString()}`}
              tag={<StatusTag kind="public">Lab 05</StatusTag>}
            >
              Audio tokens per minute ({codecHz} Hz)
            </KeyFigure>
            <KeyFigure
              size="sm"
              value={`${cutoffRiskPct.toFixed(1)}%`}
              tag={<StatusTag kind="public">Lab 04</StatusTag>}
            >
              False cutoff rate ({endpointingMode})
            </KeyFigure>
          </div>

          <LatencyWaterfallBar
            title="Sub-300 ms Latency Waterfall"
            subtitle={`Codec ${codecHz} Hz · ${endpointingMode === 'semantic' ? 'Semantic endpointing' : '300 ms fixed timer'} · ${totalLatency} ms total`}
            stages={waterfallStages}
            slaMs={300}
            maxMs={400}
            status="reading"
            source="Lab 04 & Lab 05 · Zero-GPU Deterministic"
          />
        </div>
      </div>

      <div className="auralis-grid-2">
        <div className="auralis-panel">
          <p className="auralis-section-label">3. Critical-Entity Guard Inspector (Lab 03)</p>
          <div className="auralis-inline-form">
            <TextField
              label="Transcript probe utterance"
              value={probeText}
              onChange={(e) => setProbeText(e.target.value)}
              hint="Include drug names, dosages, or alphanumeric codes to test entity lock."
            />
            <Button
              variant="secondary"
              onClick={() =>
                void sendPayload({ type: 'transcript_probe', text: probeText })
              }
            >
              Send Transcript Probe
            </Button>
          </div>
          {transcript ? (
            <div className="auralis-panel-sand">
              <p className="auralis-mono">{transcript.text}</p>
              <div className="auralis-entity-list">
                {transcript.critical_entities.length > 0 ? (
                  transcript.critical_entities.map((ent, i) => (
                    <span key={`${ent.span}-${i}`} className="auralis-entity-chip">
                      <strong>{ent.span}</strong>
                      <span>
                        ({ent.category} · {(ent.confidence * 100).toFixed(0)}%)
                      </span>
                    </span>
                  ))
                ) : (
                  <span className="auralis-muted">No critical entities detected.</span>
                )}
              </div>
            </div>
          ) : (
            <p className="auralis-muted">
              Start a session and send a transcript probe to inspect critical-entity locks.
            </p>
          )}
        </div>

        <div className="auralis-panel">
          <p className="auralis-section-label">Real-Time Telemetry Stream</p>
          <div className="auralis-log-box" aria-live="polite">
            {eventLog.length === 0 ? (
              <span className="auralis-muted">No telemetry frames received yet.</span>
            ) : (
              eventLog.map((line, i) => <div key={i}>{line}</div>)
            )}
          </div>
        </div>
      </div>

      {/* Vision-Kit Dual-System Reflex Latency Oscilloscope HUD */}
      <div className="auralis-panel">
        <ReflexTelemetryHUD
          samples={(() => {
            const sys1 = latency.capture + latency.ingress + latency.dsp + latency.codec;
            const sys2 = latency.policy + latency.tts + latency.egress;
            const safetyState: ReflexSample['safetyState'] =
              turnEvent?.state === 'barge_in_yield'
                ? 'SAFE_HOLD'
                : totalLatency > 300
                  ? 'DEGRADED'
                  : 'NOMINAL';
            const interlockReason =
              safetyState === 'SAFE_HOLD'
                ? `Barge-in yield active (flush ${turnEvent?.barge_in_flush_ms ?? 18} ms)`
                : safetyState === 'DEGRADED'
                  ? `Total latency ${totalLatency} ms exceeds 300 ms SLA (${codecHz} Hz codec)`
                  : undefined;
            const now = Date.now();
            return [
              {
                timestampMs: now - 400,
                system1LatencyMs: Math.max(40, sys1 - 12),
                system2LatencyMs: Math.max(90, sys2 - 14),
                trackingErrorMm: Number((cutoffRiskPct * 0.9).toFixed(1)),
                safetyState: 'NOMINAL',
              },
              {
                timestampMs: now - 200,
                system1LatencyMs: Math.max(40, sys1 - 5),
                system2LatencyMs: Math.max(90, sys2 - 6),
                trackingErrorMm: Number((cutoffRiskPct * 0.95).toFixed(1)),
                safetyState: totalLatency > 300 ? 'DEGRADED' : 'NOMINAL',
              },
              {
                timestampMs: now,
                system1LatencyMs: sys1,
                system2LatencyMs: sys2,
                trackingErrorMm: Number(cutoffRiskPct.toFixed(1)),
                safetyState,
                interlockReason,
              },
            ];
          })()}
          budgetSystem1Ms={120}
          budgetSystem2Ms={180}
          onTriggerSafeHold={() => {
            flushPlayout();
            void sendPayload({ type: 'barge_in', is_backchannel: false });
          }}
        />
      </div>

      <div className="auralis-panel">
        <div className="auralis-workspace-head">
          <div>
            <p className="auralis-section-label">4. Transcribe Real WAV &amp; Entity Lock</p>
            <p className="auralis-muted">
              Run local CPU transcription (faster-whisper tiny int8 when installed &amp; enabled,
              or deterministic acoustic-cadence analysis + critical-entity lock in Zero-GPU mode)
              on the built-in speech-cadence WAV or your own uploaded .wav file.
            </p>
          </div>
          <Badge
            kind={
              wavTranscript?.engine === 'faster_whisper_tiny_int8' ? 'current' : 'checking'
            }
          >
            {wavTranscript ? `Engine: ${wavTranscript.engine}` : 'Ready · Zero-GPU / Local CPU'}
          </Badge>
        </div>

        <div className="auralis-inline-form">
          <TextField
            label="Reference hint / clinical utterance (for deterministic entity-lock mode)"
            value={wavHint}
            onChange={(e) => setWavHint(e.target.value)}
            hint="Used as fallback text in offline Zero-GPU cadence mode to test critical-entity locking."
          />
          <label className="auralis-file-label">
            <span>Or upload .wav file</span>
            <input
              type="file"
              accept=".wav,audio/wav"
              className="auralis-file-input"
              onChange={handleWavUpload}
            />
          </label>
        </div>

        <div className="auralis-meta-row">
          <Switch
            label="Critical-Entity Lock (Lab 03)"
            checked={wavEntityLock}
            onChange={(e) => setWavEntityLock(e.target.checked)}
          />
          <ButtonRow label="WAV transcription actions">
            <Button
              variant="primary"
              busy={transcribeBusy}
              onClick={() => void handleTranscribeWav(true)}
            >
              Transcribe Built-in Speech WAV
            </Button>
            {uploadedWavB64 ? (
              <Button
                variant="secondary"
                busy={transcribeBusy}
                onClick={() => void handleTranscribeWav(false)}
              >
                Transcribe Uploaded ({uploadedFileName ?? 'custom.wav'})
              </Button>
            ) : null}
          </ButtonRow>
        </div>

        {wavTranscript ? (
          <div className="auralis-stack">
            <div className="auralis-grid-3">
              <KeyFigure
                size="sm"
                value={`${wavTranscript.duration_s.toFixed(2)} s`}
                tag={<StatusTag kind="public">Measured</StatusTag>}
              >
                WAV duration ({wavTranscript.latency_ms.toFixed(1)} ms latency)
              </KeyFigure>
              <KeyFigure
                size="sm"
                value={`${wavTranscript.voiced_segments}`}
                tag={<StatusTag kind="reading">~{wavTranscript.estimated_syllables} syl</StatusTag>}
              >
                Detected voiced segments
              </KeyFigure>
              <KeyFigure
                size="sm"
                value={`${wavTranscript.critical_entities.length}`}
                tag={
                  <Badge kind={wavTranscript.entity_lock ? 'current' : 'hold'}>
                    {wavTranscript.entity_lock ? 'Locked' : 'Unlocked'}
                  </Badge>
                }
              >
                Critical entities guarded
              </KeyFigure>
            </div>

            <div className="auralis-panel-sand">
              <p className="auralis-section-label">Transcript Output</p>
              <p className="auralis-mono">{wavTranscript.transcript}</p>
              <div className="auralis-entity-list">
                {wavTranscript.critical_entities.length > 0 ? (
                  wavTranscript.critical_entities.map((ent, idx) => (
                    <span key={`${ent.span}-${idx}`} className="auralis-entity-chip">
                      <strong>{ent.span}</strong>
                      <span>
                        ({ent.category} · {(ent.confidence * 100).toFixed(0)}%)
                      </span>
                    </span>
                  ))
                ) : (
                  <span className="auralis-muted">No critical entities detected.</span>
                )}
              </div>
            </div>

            {wavAudioUrl ? (
              <div className="auralis-audio-card">
                <p className="auralis-section-label">Source WAV Playback</p>
                <audio controls src={wavAudioUrl} className="auralis-audio-player" />
              </div>
            ) : null}
          </div>
        ) : null}
      </div>
    </div>
  );
}
