import { type ChangeEvent, useEffect, useRef, useState } from 'react';
import {
  Badge,
  Banner,
  Button,
  ButtonRow,
  KeyFigure,
  Slider,
  StatusTag,
  Switch,
  ToggleGroup,
} from '@mehtama1234/signal-desk-ui';
import {
  SensorSpectrumViewer,
  type SensorChannel,
} from '@mehtama1234/signal-desk-ui/vision';
import { base64ToWavUrl, fileToBase64 } from '../hooks/useRealAudio';
import { auralisApi } from '../lib/api';
import type {
  AcousticMetrics,
  ProcessWavResponse,
  SampleWavKind,
} from '../lib/types';

interface HearWorkspaceProps {
  onOpenTraceability: () => void;
}

export function HearWorkspace({ onOpenTraceability }: HearWorkspaceProps) {
  const [windowMs, setWindowMs] = useState<'10' | '25' | '64'>('25');
  const [inputSnrDb, setInputSnrDb] = useState<number>(0);
  const [beamAzimuth, setBeamAzimuth] = useState<number>(15);
  const [targetAzimuth, setTargetAzimuth] = useState<number>(15);
  const [gateStrength, setGateStrength] = useState<number>(0.8);
  const [wearableMode, setWearableMode] = useState<boolean>(true);
  const [metrics, setMetrics] = useState<AcousticMetrics | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Real PCM/WAV DSP Test state
  const [sampleKind, setSampleKind] = useState<SampleWavKind>('dual_tone_noisy');
  const [uploadedWavB64, setUploadedWavB64] = useState<string | null>(null);
  const [uploadedFileName, setUploadedFileName] = useState<string | null>(null);
  const [wavBusy, setWavBusy] = useState<boolean>(false);
  const [wavResult, setWavResult] = useState<ProcessWavResponse | null>(null);
  const [origAudioUrl, setOrigAudioUrl] = useState<string | null>(null);
  const [cleanAudioUrl, setCleanAudioUrl] = useState<string | null>(null);

  const beforeCanvasRef = useRef<HTMLCanvasElement | null>(null);
  const afterCanvasRef = useRef<HTMLCanvasElement | null>(null);

  useEffect(() => {
    return () => {
      if (origAudioUrl) URL.revokeObjectURL(origAudioUrl);
      if (cleanAudioUrl) URL.revokeObjectURL(cleanAudioUrl);
    };
  }, [origAudioUrl, cleanAudioUrl]);

  useEffect(() => {
    let cancelled = false;
    auralisApi
      .processAcousticFrame({
        window_ms: Number(windowMs) as 10 | 25 | 64,
        input_snr_db: inputSnrDb,
        beam_azimuth_deg: beamAzimuth,
        target_azimuth_deg: targetAzimuth,
        spectral_gate_strength: gateStrength,
        wearable_mode: wearableMode,
      })
      .then((res) => {
        if (!cancelled) {
          setMetrics(res);
          setErrorMsg(null);
        }
      })
      .catch((err) => {
        if (!cancelled) {
          setErrorMsg(err instanceof Error ? err.message : 'DSP request failed');
        }
      });
    return () => {
      cancelled = true;
    };
  }, [windowMs, inputSnrDb, beamAzimuth, targetAzimuth, gateStrength, wearableMode]);

  const handleWavFileUpload = async (e: ChangeEvent<HTMLInputElement>) => {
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

  const handleRunRealWavDsp = async (useBuiltInSample: boolean) => {
    setWavBusy(true);
    setErrorMsg(null);
    try {
      const res = await auralisApi.processWav({
        use_sample: useBuiltInSample || !uploadedWavB64,
        sample_kind: sampleKind,
        wav_b64: useBuiltInSample ? undefined : (uploadedWavB64 ?? undefined),
        window_ms: Number(windowMs) as 10 | 25 | 64,
        gate_strength: gateStrength,
      });
      setWavResult(res);
      setOrigAudioUrl((prev) => {
        if (prev) URL.revokeObjectURL(prev);
        return base64ToWavUrl(res.original_wav_b64);
      });
      setCleanAudioUrl((prev) => {
        if (prev) URL.revokeObjectURL(prev);
        return base64ToWavUrl(res.processed_wav_b64);
      });
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Real WAV DSP request failed');
    } finally {
      setWavBusy(false);
    }
  };

  // Draw deterministic before/after spectrograms reading computed CSS tokens (zero hardcoded hex)
  useEffect(() => {
    const drawSpectrogram = (
      canvas: HTMLCanvasElement | null,
      snrDb: number,
      resolvesTones: boolean
    ) => {
      if (!canvas) return;
      const ctx = canvas.getContext('2d');
      if (!ctx) return;
      const styles = getComputedStyle(document.documentElement);
      const ramp = [
        styles.getPropertyValue('--seq-1').trim() || 'rgb(244,238,225)',
        styles.getPropertyValue('--seq-2').trim() || 'rgb(228,200,170)',
        styles.getPropertyValue('--seq-3').trim() || 'rgb(208,150,114)',
        styles.getPropertyValue('--seq-4').trim() || 'rgb(180,98,64)',
        styles.getPropertyValue('--seq-5').trim() || 'rgb(138,58,36)',
        styles.getPropertyValue('--seq-6').trim() || 'rgb(74,34,24)',
      ];
      const cols = 48;
      const rows = 24;
      const cellW = canvas.width / cols;
      const cellH = canvas.height / rows;
      const noiseFloor = Math.max(0.05, Math.min(0.85, (20 - snrDb) / 28));

      for (let c = 0; c < cols; c++) {
        for (let r = 0; r < rows; r++) {
          // Deterministic pseudo-noise + two close harmonic tones (Lab 01)
          const hash = Math.abs(Math.sin((c + 1) * 12.9898 + (r + 1) * 78.233)) % 1;
          let energy = hash * noiseFloor;
          const t1 = Math.exp(-Math.pow((r - 9) / (resolvesTones ? 0.9 : 2.3), 2));
          const t2 = Math.exp(-Math.pow((r - 13) / (resolvesTones ? 0.9 : 2.3), 2));
          const pulse = 0.65 + 0.35 * Math.sin((c / cols) * Math.PI * 4);
          energy = Math.min(1, energy + (t1 + t2) * pulse * 0.85);
          const idx = Math.min(ramp.length - 1, Math.floor(energy * ramp.length));
          ctx.fillStyle = ramp[idx];
          ctx.fillRect(c * cellW, r * cellH, Math.ceil(cellW), Math.ceil(cellH));
        }
      }
    };

    const resolves = metrics?.resolves_close_tones ?? Number(windowMs) >= 25;
    drawSpectrogram(beforeCanvasRef.current, inputSnrDb, resolves);
    drawSpectrogram(
      afterCanvasRef.current,
      metrics?.output_snr_db ?? inputSnrDb + 4.4,
      resolves
    );
  }, [inputSnrDb, metrics, windowMs]);

  // 360° SpatialBeamRadar geometry
  const cx = 110;
  const cy = 110;
  const radius = 84;
  const toRad = (deg: number) => ((deg - 90) * Math.PI) / 180;
  const beamRad = toRad(beamAzimuth);
  const targetRad = toRad(targetAzimuth);
  const bx = cx + Math.cos(beamRad) * radius;
  const by = cy + Math.sin(beamRad) * radius;
  const tx = cx + Math.cos(targetRad) * (radius * 0.78);
  const ty = cy + Math.sin(targetRad) * (radius * 0.78);

  const lobeLeft = toRad(beamAzimuth - 22);
  const lobeRight = toRad(beamAzimuth + 22);
  const lx1 = cx + Math.cos(lobeLeft) * (radius * 0.9);
  const ly1 = cy + Math.sin(lobeLeft) * (radius * 0.9);
  const lx2 = cx + Math.cos(lobeRight) * (radius * 0.9);
  const ly2 = cy + Math.sin(lobeRight) * (radius * 0.9);

  return (
    <div className="auralis-workspace">
      <div className="auralis-workspace-head">
        <div>
          <h2 className="auralis-workspace-title">Auralis Hear Acoustic Cockpit</h2>
          <p className="auralis-workspace-dek">
            Interactive STFT windowing (Lab 01), spectral gating SNR recovery (Lab 02),
            and 360° spatial speaker-lock beamforming under a 10 ms wearable budget.
          </p>
        </div>
        <div className="auralis-meta-row">
          <Badge kind={metrics?.within_10ms_budget ?? true ? 'current' : 'hold'}>
            Loop: {(metrics?.loop_latency_ms ?? 7.4).toFixed(1)} ms (
            {metrics?.within_10ms_budget ?? true ? '< 10 ms OK' : '> 10 ms'})
          </Badge>
          <Button variant="quiet" size="sm" onClick={onOpenTraceability}>
            ? Why & Evidence
          </Button>
        </div>
      </div>

      {errorMsg ? (
        <Banner kind="error" title="Acoustic DSP error" onDismiss={() => setErrorMsg(null)}>
          {errorMsg}
        </Banner>
      ) : null}

      <div className="auralis-grid-2">
        <div className="auralis-panel">
          <p className="auralis-section-label">Acoustic Front-End Controls</p>
          <ToggleGroup
            label="STFT Analysis Window (Lab 01)"
            value={windowMs}
            onChange={(v) => setWindowMs(v as '10' | '25' | '64')}
            options={[
              { value: '10', label: '10 ms (merges close tones)' },
              { value: '25', label: '25 ms (resolves + fast)' },
              { value: '64', label: '64 ms (high res, >10 ms)' },
            ]}
          />

          <Slider
            label="Input Noise SNR (Lab 02)"
            value={inputSnrDb}
            min={0}
            max={20}
            step={1}
            format={(v) => `${v} dB`}
            onChange={setInputSnrDb}
          />

          <Slider
            label="Beam Steering Azimuth"
            value={beamAzimuth}
            min={-180}
            max={180}
            step={5}
            format={(v) => `${v}°`}
            onChange={setBeamAzimuth}
          />

          <Slider
            label="Target Speaker Azimuth"
            value={targetAzimuth}
            min={-180}
            max={180}
            step={5}
            format={(v) => `${v}°`}
            onChange={setTargetAzimuth}
          />

          <Slider
            label="Spectral Gate Strength"
            value={gateStrength}
            min={0}
            max={1}
            step={0.1}
            format={(v) => `${Math.round(v * 100)}%`}
            onChange={setGateStrength}
          />

          <Switch
            label="Wearable dual-loop fast path (< 10 ms target)"
            checked={wearableMode}
            onChange={(e) => setWearableMode(e.target.checked)}
          />
        </div>

        <div className="auralis-panel">
          <p className="auralis-section-label">360° SpatialBeamRadar</p>
          <div className="auralis-radar-frame">
            <svg
              className="auralis-radar-svg"
              viewBox="0 0 220 220"
              role="img"
              aria-label={`Spatial radar with beam at ${beamAzimuth} degrees and target speaker at ${targetAzimuth} degrees`}
            >
              <circle cx={cx} cy={cy} r={radius} className="auralis-radar-ring" />
              <circle cx={cx} cy={cy} r={radius * 0.6} className="auralis-radar-ring" />
              <circle cx={cx} cy={cy} r={radius * 0.3} className="auralis-radar-ring" />
              <line x1={cx} y1={cy - radius} x2={cx} y2={cy + radius} className="auralis-radar-axis" />
              <line x1={cx - radius} y1={cy} x2={cx + radius} y2={cy} className="auralis-radar-axis" />
              <path
                d={`M ${cx} ${cy} L ${lx1} ${ly1} Q ${bx} ${by} ${lx2} ${ly2} Z`}
                className="auralis-radar-lobe"
              />
              <line x1={cx} y1={cy} x2={bx} y2={by} className="auralis-radar-beam-line" />
              <circle cx={tx} cy={ty} r="7" className="auralis-radar-target" />
              <text x={cx - 8} y="18" className="auralis-radar-text">0°</text>
              <text x="200" y={cy + 4} className="auralis-radar-text">90°</text>
              <text x={cx - 12} y="212" className="auralis-radar-text">180°</text>
              <text x="6" y={cy + 4} className="auralis-radar-text">-90°</text>
            </svg>
            <p className="auralis-mono">
              Beam attenuation: {(metrics?.beam_attenuation_db ?? 0).toFixed(2)} dB ·
              Close tones: {metrics?.resolves_close_tones ? 'Resolved' : 'Merged'}
            </p>
          </div>

          <div className="auralis-grid-2">
            <KeyFigure
              size="sm"
              value={`+${(metrics?.snr_gain_db ?? 4.43).toFixed(2)} dB`}
              tag={<StatusTag kind="public">Lab 02</StatusTag>}
            >
              SNR gain ({inputSnrDb} dB → {(metrics?.output_snr_db ?? 4.43).toFixed(2)} dB)
            </KeyFigure>
            <KeyFigure
              size="sm"
              value={`${(metrics?.loop_latency_ms ?? 7.4).toFixed(1)} ms`}
              tag={<StatusTag kind="reading">Wearable</StatusTag>}
            >
              DSP loop latency budget
            </KeyFigure>
          </div>
        </div>
      </div>

      {/* Vision-Kit Acoustic Telemetry HUD */}
      <div className="auralis-panel">
        <SensorSpectrumViewer
          modality="event_camera"
          eyebrowPrefix="ACOUSTIC FRONT-END · LAB 01–02"
          title="Multi-Channel Acoustic & Window Telemetry"
          channels={[
            { id: 'direct_mic', label: 'Direct Mic PCM', active: true },
            {
              id: 'beam_lock',
              label: `Spatial Beam (${beamAzimuth}°)`,
              active: Math.abs(beamAzimuth - targetAzimuth) <= 25,
            },
            {
              id: 'spectral_gate',
              label: `Spectral Gate (${Math.round(gateStrength * 100)}%)`,
              active: gateStrength > 0,
            },
            {
              id: 'wearable_fast',
              label: 'Wearable <10 ms Path',
              active: wearableMode,
            },
          ] as SensorChannel[]}
          onToggleChannel={(channelId) => {
            if (channelId === 'wearable_fast') {
              setWearableMode((prev) => !prev);
            } else if (channelId === 'spectral_gate') {
              setGateStrength((prev) => (prev > 0 ? 0 : 0.8));
            } else if (channelId === 'beam_lock') {
              setBeamAzimuth(targetAzimuth);
            }
          }}
          ttaDriftScore={Math.min(
            1,
            Number(
              (
                Math.abs(beamAzimuth - targetAzimuth) / 180 +
                Math.max(0, 12 - inputSnrDb) / 30
              ).toFixed(2)
            )
          )}
          ttaRollbackTriggered={
            !(metrics?.within_10ms_budget ?? true) ||
            Math.abs(beamAzimuth - targetAzimuth) > 45
          }
          quantization={{
            precision: wearableMode ? 'INT4' : 'FP16',
            accuracyDeltaPct: Number(((metrics?.snr_gain_db ?? 4.43) * 0.4).toFixed(2)),
            latencyMs: Number((metrics?.loop_latency_ms ?? 7.4).toFixed(1)),
          }}
          driftGaugeLabel="Beam & Noise Drift"
          statusPassLabel="10 ms Wearable OK"
          statusBlockedLabel="Budget Exceeded"
          rollbackBannerText="Wearable 10 ms budget or beam lock exceeded — align beam azimuth or select 25 ms window."
        />
      </div>

      {/* Real Audio DSP Test Card */}
      <div className="auralis-panel">
        <div className="auralis-workspace-head">
          <div>
            <p className="auralis-section-label">Real Audio DSP Test (16-bit PCM WAV)</p>
            <p className="auralis-muted">
              Run real STFT spectral-gating noise reduction on built-in 16 kHz PCM samples
              or your own uploaded .wav file using the active {windowMs} ms window and{' '}
              {Math.round(gateStrength * 100)}% gate strength.
            </p>
          </div>
          <StatusTag kind="public">Real PCM · Zero-GPU</StatusTag>
        </div>

        <div className="auralis-inline-form">
          <ToggleGroup
            label="Built-in Sample WAV"
            value={sampleKind}
            onChange={(v) => setSampleKind(v as SampleWavKind)}
            options={[
              { value: 'dual_tone_noisy', label: 'Dual-Tone Noisy (440 + 510 Hz)' },
              { value: 'speech_cadence', label: 'Speech Cadence Formants' },
            ]}
          />
          <label className="auralis-file-label">
            <span>Or upload .wav file</span>
            <input
              type="file"
              accept=".wav,audio/wav"
              className="auralis-file-input"
              onChange={handleWavFileUpload}
            />
          </label>
        </div>

        <ButtonRow label="Real WAV DSP actions">
          <Button
            variant="primary"
            busy={wavBusy}
            onClick={() => void handleRunRealWavDsp(true)}
          >
            Process Built-in Sample WAV
          </Button>
          {uploadedWavB64 ? (
            <Button
              variant="secondary"
              busy={wavBusy}
              onClick={() => void handleRunRealWavDsp(false)}
            >
              Process Uploaded ({uploadedFileName ?? 'custom.wav'})
            </Button>
          ) : null}
        </ButtonRow>

        {wavResult ? (
          <div className="auralis-stack">
            <div className="auralis-grid-3">
              <KeyFigure
                size="sm"
                value={`+${wavResult.estimated_snr_gain_db.toFixed(2)} dB`}
                tag={<StatusTag kind="public">Measured</StatusTag>}
              >
                Real spectral-gate SNR gain
              </KeyFigure>
              <KeyFigure
                size="sm"
                value={`${wavResult.input_rms_db.toFixed(1)} → ${wavResult.output_rms_db.toFixed(1)} dBFS`}
                tag={<StatusTag kind="reading">{wavResult.window_ms} ms FFT</StatusTag>}
              >
                Input vs cleaned RMS energy
              </KeyFigure>
              <KeyFigure
                size="sm"
                value={
                  wavResult.resolved_peaks.length > 0
                    ? wavResult.resolved_peaks.slice(0, 3).map((p) => `${Math.round(p)} Hz`).join(', ')
                    : 'Merged'
                }
                tag={
                  <Badge kind={wavResult.resolves_close_tones ? 'current' : 'hold'}>
                    {wavResult.resolves_close_tones ? 'Peaks Resolved' : 'Coarse Window'}
                  </Badge>
                }
              >
                Detected spectral peaks
              </KeyFigure>
            </div>

            <div className="auralis-stack">
              <p className="auralis-section-label">
                Real 32-Bin Magnitude Spectrum (Before vs After Spectral Gating)
              </p>
              <svg
                viewBox="0 0 320 100"
                className="auralis-spectrum-svg"
                role="img"
                aria-label="32-bin real FFT spectrum comparing before and after spectral gating"
              >
                {wavResult.spectrum_before.map((mag, idx) => {
                  const afterMag = wavResult.spectrum_after[idx] ?? 0;
                  const hBefore = Math.max(2, Math.round(mag * 90));
                  const hAfter = Math.max(2, Math.round(afterMag * 90));
                  const x = idx * 10 + 1;
                  return (
                    <g key={idx}>
                      <rect
                        x={x}
                        y={96 - hBefore}
                        width="4"
                        height={hBefore}
                        className="auralis-spec-bar-before"
                      />
                      <rect
                        x={x + 4}
                        y={96 - hAfter}
                        width="4"
                        height={hAfter}
                        className="auralis-spec-bar-after"
                      />
                    </g>
                  );
                })}
              </svg>
              <div className="auralis-waterfall-legend">
                <span className="auralis-legend-item">
                  <span className="auralis-legend-swatch auralis-bar-fill-baseline" />
                  Before (Noisy Input)
                </span>
                <span className="auralis-legend-item">
                  <span className="auralis-legend-swatch auralis-bar-fill-adapted" />
                  After (Spectral Gated)
                </span>
              </div>
            </div>

            <div className="auralis-grid-2">
              <div className="auralis-audio-card">
                <p className="auralis-section-label">Original Audio ({wavResult.sample_rate} Hz PCM)</p>
                {origAudioUrl ? (
                  <audio controls src={origAudioUrl} className="auralis-audio-player" />
                ) : null}
              </div>
              <div className="auralis-audio-card">
                <p className="auralis-section-label">
                  Cleaned Audio (+{wavResult.estimated_snr_gain_db.toFixed(2)} dB SNR gain)
                </p>
                {cleanAudioUrl ? (
                  <audio controls src={cleanAudioUrl} className="auralis-audio-player" />
                ) : null}
              </div>
            </div>
          </div>
        ) : null}
      </div>

      <div className="auralis-grid-2">
        <div className="auralis-panel">
          <p className="auralis-section-label">Before · Raw Noisy Input Spectrogram ({inputSnrDb} dB SNR)</p>
          <canvas
            ref={beforeCanvasRef}
            width={480}
            height={160}
            className="auralis-canvas"
          />
        </div>
        <div className="auralis-panel">
          <p className="auralis-section-label">
            After · Beamformed + Gated Spectrogram ({(metrics?.output_snr_db ?? inputSnrDb + 4.4).toFixed(1)} dB SNR)
          </p>
          <canvas
            ref={afterCanvasRef}
            width={480}
            height={160}
            className="auralis-canvas"
          />
        </div>
      </div>

      {metrics ? (
        <div className="auralis-panel-sand">
          <p className="auralis-mono">{metrics.takeaway}</p>
        </div>
      ) : null}
    </div>
  );
}
