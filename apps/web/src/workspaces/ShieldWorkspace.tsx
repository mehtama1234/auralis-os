import { useEffect, useMemo, useState } from 'react';
import {
  Badge,
  Banner,
  Button,
  ButtonRow,
  KeyFigure,
  Select,
  StatusTag,
  TextField,
  ToggleGroup,
} from '@mehtama1234/signal-desk-ui';
import {
  EvalGateMatrix,
  type EvalGateRow,
} from '@mehtama1234/signal-desk-ui/quality';
import {
  ConsentLedgerTable,
  type ConsentGrant,
} from '@mehtama1234/signal-desk-ui/admin';
import { base64ToWavUrl } from '../hooks/useRealAudio';
import { ApiError, auralisApi } from '../lib/api';
import type {
  ChannelProfile,
  ConsentGrantRecord,
  DegradeWavResponse,
  EvalGateResult,
  EvalReport,
  SampleWavKind,
  ShieldVerifyResponse,
} from '../lib/types';

interface ShieldWorkspaceProps {
  onOpenTraceability: (target?: string) => void;
}

function summarizeGateMetric(gate: EvalGateResult): {
  measured: string | null;
  threshold: string;
} {
  const entries = Object.entries(gate.metrics ?? {}).filter(
    ([, v]) => typeof v === 'number' || typeof v === 'boolean' || typeof v === 'string'
  );
  if (entries.length === 0) {
    return { measured: gate.status, threshold: 'Zero-GPU lab gate' };
  }
  const top = entries
    .slice(0, 2)
    .map(([k, v]) => `${k.replace(/_/g, ' ')}=${String(v)}`)
    .join(', ');
  return {
    measured: top,
    threshold: 'Zero-GPU lab assertion',
  };
}

export function ShieldWorkspace({ onOpenTraceability }: ShieldWorkspaceProps) {
  const [evalReport, setEvalReport] = useState<EvalReport | null>(null);
  const [runningEvals, setRunningEvals] = useState(false);

  // Codec-Shift Deepfake Stress Tester
  const [channelProfile, setChannelProfile] =
    useState<ChannelProfile>('telephony_g711_8k');
  const [calibrationMode, setCalibrationMode] = useState<
    'uncalibrated_clean_threshold' | 'channel_calibrated'
  >('uncalibrated_clean_threshold');
  const [verifyResult, setVerifyResult] = useState<ShieldVerifyResponse | null>(null);

  // Real 8 kHz Telephony Degradation (Lab 08)
  const [degradeSample, setDegradeSample] = useState<SampleWavKind>('speech_cadence');
  const [degradeBusy, setDegradeBusy] = useState(false);
  const [degradeResult, setDegradeResult] = useState<DegradeWavResponse | null>(null);
  const [cleanWavUrl, setCleanWavUrl] = useState<string | null>(null);
  const [phoneWavUrl, setPhoneWavUrl] = useState<string | null>(null);

  // Consent Ledger (role labels only, never person names)
  const [consents, setConsents] = useState<ConsentGrantRecord[]>([]);
  const [newSpeakerId, setNewSpeakerId] = useState('spk_studio_02');
  const [newSpeakerRole, setNewSpeakerRole] = useState('Voice actor');
  const [testGrantId, setTestGrantId] = useState<string>('');
  const [enforcementMsg, setEnforcementMsg] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  useEffect(() => {
    return () => {
      if (cleanWavUrl) URL.revokeObjectURL(cleanWavUrl);
      if (phoneWavUrl) URL.revokeObjectURL(phoneWavUrl);
    };
  }, [cleanWavUrl, phoneWavUrl]);

  const loadAll = async () => {
    try {
      const [latest, list] = await Promise.all([
        auralisApi.getLatestEvals(),
        auralisApi.listConsents(),
      ]);
      setEvalReport(latest);
      setConsents(list);
      if (list.length > 0) {
        setTestGrantId((prev) => prev || list[0].grant_id);
      }
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Failed to load Shield state');
    }
  };

  useEffect(() => {
    void loadAll();
  }, []);

  useEffect(() => {
    let cancelled = false;
    auralisApi
      .verifyAudio({
        channel_profile: channelProfile,
        calibration_mode: calibrationMode,
        watermark_expected: true,
        consent_grant_id: consents.find((c) => c.status === 'active')?.grant_id ?? null,
      })
      .then((res) => {
        if (!cancelled) setVerifyResult(res);
      })
      .catch((err) => {
        if (!cancelled) {
          setErrorMsg(err instanceof Error ? err.message : 'Verification failed');
        }
      });
    return () => {
      cancelled = true;
    };
  }, [channelProfile, calibrationMode, consents]);

  const handleRunEvals = async () => {
    setRunningEvals(true);
    setErrorMsg(null);
    try {
      const rep = await auralisApi.runEvals();
      setEvalReport(rep);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Eval run failed');
    } finally {
      setRunningEvals(false);
    }
  };

  const handleDegradeTelephony = async () => {
    setDegradeBusy(true);
    setErrorMsg(null);
    try {
      const res = await auralisApi.degradeWavTelephony({
        use_sample: true,
        sample_kind: degradeSample,
      });
      setDegradeResult(res);
      setCleanWavUrl((prev) => {
        if (prev) URL.revokeObjectURL(prev);
        return base64ToWavUrl(res.original_wav_b64);
      });
      setPhoneWavUrl((prev) => {
        if (prev) URL.revokeObjectURL(prev);
        return base64ToWavUrl(res.degraded_wav_b64);
      });
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Telephony degradation failed');
    } finally {
      setDegradeBusy(false);
    }
  };

  const handleCreateConsent = async () => {
    setErrorMsg(null);
    try {
      const rec = await auralisApi.createConsent({
        speaker_id: newSpeakerId,
        speaker_label: newSpeakerRole,
        allowed_products: ['duplex', 'care', 'bridge'],
        scope: 'voice_synthesis',
        expires_days: 90,
      });
      setConsents((prev) => [rec, ...prev]);
      setTestGrantId(rec.grant_id);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Could not create consent');
    }
  };

  const handleRevokeConsent = async (grantId: string) => {
    setErrorMsg(null);
    try {
      const updated = await auralisApi.revokeConsent(grantId);
      setConsents((prev) =>
        prev.map((g) => (g.grant_id === grantId ? updated : g))
      );
      setTestGrantId(grantId);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Could not revoke consent');
    }
  };

  const handleTest403Enforcement = async (grantId: string) => {
    if (!grantId) {
      setErrorMsg('Grant or select a consent record first.');
      return;
    }
    setEnforcementMsg(null);
    try {
      await auralisApi.createSession({
        product_id: 'duplex',
        architecture_mode: 'hybrid-audio-adapter',
        codec_hz: 12.5,
        endpointing_mode: 'semantic',
        consent_grant_id: grantId,
        source_languages: ['en'],
        preserve_voice: true,
        entity_lock: true,
      });
      setEnforcementMsg(
        `Session allowed because grant ${grantId} is currently ACTIVE.`
      );
    } catch (err) {
      if (err instanceof ApiError && err.status === 403) {
        setEnforcementMsg(
          `Verified HTTP 403 Enforcement for ${grantId}: ${err.detail}`
        );
      } else {
        setErrorMsg(err instanceof Error ? err.message : 'Unexpected error');
      }
    }
  };

  const evalGateRows: EvalGateRow[] = useMemo(() => {
    if (!evalReport) return [];
    return evalReport.gates.map((g) => {
      const { measured, threshold } = summarizeGateMetric(g);
      return {
        id: g.lab_id,
        name: g.topic,
        fundamentalLimit: g.fundamental_limit,
        state: g.status === 'PASS' ? 'pass' : 'fail',
        measured,
        threshold,
        takeaway: g.takeaway,
      };
    });
  }, [evalReport]);

  const kitConsentGrants: ConsentGrant[] = useMemo(
    () =>
      consents.map((c) => ({
        id: c.grant_id,
        actorRole: c.speaker_label,
        scope: `${c.scope} (${c.allowed_products.join(', ')})`,
        status: c.status,
        grantedAt: c.created_at.slice(0, 10),
        expiresAt: c.expires_at ? c.expires_at.slice(0, 10) : null,
        signaturePrefix: 'sha256',
        signatureLast4: c.sha256_signature.slice(-4),
      })),
    [consents]
  );

  return (
    <div className="auralis-workspace">
      <div className="auralis-workspace-head">
        <div>
          <h2 className="auralis-workspace-title">
            Auralis Shield Trust, Consent & Eval Control Plane
          </h2>
          <p className="auralis-workspace-dek">
            Live 8-Gate Release Readiness Matrix, Codec-Shift Deepfake Stress Tester (Lab
            08: clean vs G.711 telephony vs VoIP Opus), and cryptographic Voice Consent
            Ledger with instant HTTP 403 enforcement.
          </p>
        </div>
        <Button variant="quiet" size="sm" onClick={() => onOpenTraceability('lab08')}>
          ? Why & Evidence
        </Button>
      </div>

      {errorMsg ? (
        <Banner kind="error" title="Shield error" onDismiss={() => setErrorMsg(null)}>
          {errorMsg}
        </Banner>
      ) : null}

      <div className="auralis-panel">
        <div className="auralis-workspace-head">
          <div>
            <p className="auralis-section-label">1. Live 8-Gate Eval Matrix</p>
            <div className="auralis-meta-row">
              <Badge kind={evalReport?.overall_status === 'PASS' ? 'current' : 'hold'}>
                {evalReport
                  ? `${evalReport.overall_status} · ${evalReport.passed_gates}/${evalReport.total_gates} gates`
                  : 'Loading...'}
              </Badge>
              <StatusTag kind="public">Signed SHA-256 Receipt</StatusTag>
            </div>
          </div>
          <Button variant="primary" busy={runningEvals} onClick={() => void handleRunEvals()}>
            {runningEvals ? 'Running 8-Gate Suite…' : 'Run 8-Gate Eval Suite'}
          </Button>
        </div>

        {evalReport ? (
          <EvalGateMatrix
            title="8 Fundamental-Limit Release Gates"
            gates={evalGateRows}
            status="public"
            reportSha256={evalReport.sha256_digest}
            onInspect={(gate) => onOpenTraceability(gate.id)}
          />
        ) : null}
      </div>

      <div className="auralis-grid-2">
        <div className="auralis-panel">
          <p className="auralis-section-label">
            2. Codec-Shift Deepfake Stress Tester (Lab 08)
          </p>
          <ToggleGroup
            label="Transmission Channel Profile"
            value={channelProfile}
            onChange={(v) => setChannelProfile(v as ChannelProfile)}
            options={[
              { value: 'clean_pcm', label: 'Clean PCM' },
              { value: 'telephony_g711_8k', label: 'Phone G.711 (8k)' },
              { value: 'voip_opus_16k', label: 'VoIP Opus (16k)' },
            ]}
          />
          <ToggleGroup
            label="Detector Threshold Calibration"
            value={calibrationMode}
            onChange={(v) =>
              setCalibrationMode(
                v as 'uncalibrated_clean_threshold' | 'channel_calibrated'
              )
            }
            options={[
              {
                value: 'uncalibrated_clean_threshold',
                label: 'Uncalibrated Clean Threshold',
              },
              { value: 'channel_calibrated', label: 'Channel-Calibrated' },
            ]}
          />

          {verifyResult ? (
            <div className="auralis-stack">
              <div className="auralis-grid-2">
                <KeyFigure
                  size="sm"
                  value={`${verifyResult.effective_far_pct.toFixed(1)}%`}
                  tag={
                    <Badge
                      kind={verifyResult.effective_far_pct > 10 ? 'hold' : 'current'}
                    >
                      Decision: {verifyResult.decision}
                    </Badge>
                  }
                >
                  Effective False Accept Rate (FAR)
                </KeyFigure>
                <KeyFigure
                  size="sm"
                  value={`${verifyResult.effective_frr_pct.toFixed(1)}%`}
                  tag={
                    <StatusTag kind="public">
                      Clean EER {verifyResult.clean_eer_pct}%
                    </StatusTag>
                  }
                >
                  Effective False Reject Rate (FRR)
                </KeyFigure>
              </div>
              <p className="auralis-mono">{verifyResult.takeaway}</p>
            </div>
          ) : null}

          <div className="auralis-panel-sand">
            <p className="auralis-section-label">
              Hear Real 8 kHz Telephony Degradation (Lab 08)
            </p>
            <div className="auralis-inline-form">
              <ToggleGroup
                label="Test Audio Sample"
                value={degradeSample}
                onChange={(v) => setDegradeSample(v as SampleWavKind)}
                options={[
                  { value: 'speech_cadence', label: 'Speech Cadence' },
                  { value: 'dual_tone_noisy', label: 'Dual-Tone Noisy' },
                ]}
              />
              <Button
                variant="secondary"
                size="sm"
                busy={degradeBusy}
                onClick={() => void handleDegradeTelephony()}
              >
                Generate 8 kHz Phone Codec Comparison
              </Button>
            </div>

            {degradeResult ? (
              <div className="auralis-stack">
                <div className="auralis-grid-2">
                  <div className="auralis-audio-card">
                    <p className="auralis-section-label">
                      Clean ({degradeResult.original_sr} Hz PCM)
                    </p>
                    {cleanWavUrl ? (
                      <audio controls src={cleanWavUrl} className="auralis-audio-player" />
                    ) : null}
                  </div>
                  <div className="auralis-audio-card">
                    <p className="auralis-section-label">
                      Phone-Codec ({degradeResult.codec_sr} Hz G.711 μ-law · SDR{' '}
                      {degradeResult.signal_distortion_db.toFixed(1)} dB)
                    </p>
                    {phoneWavUrl ? (
                      <audio controls src={phoneWavUrl} className="auralis-audio-player" />
                    ) : null}
                  </div>
                </div>
                <p className="auralis-mono">{degradeResult.takeaway}</p>
              </div>
            ) : null}
          </div>
        </div>

        <div className="auralis-panel">
          <p className="auralis-section-label">
            3. Cryptographic Voice Consent Ledger
          </p>
          <div className="auralis-inline-form">
            <TextField
              label="Speaker ID"
              value={newSpeakerId}
              onChange={(e) => setNewSpeakerId(e.target.value)}
            />
            <Select
              label="Actor Role"
              value={newSpeakerRole}
              onChange={(e) => setNewSpeakerRole(e.target.value)}
              options={[
                { value: 'Voice actor', label: 'Voice actor' },
                { value: 'Clinical speaker', label: 'Clinical speaker' },
                { value: 'Studio narrator', label: 'Studio narrator' },
                { value: 'Support agent', label: 'Support agent' },
              ]}
            />
          </div>

          <ConsentLedgerTable
            title="Voice Consent Ledger"
            grants={kitConsentGrants}
            status="public"
            onGrant={() => void handleCreateConsent()}
            onRevoke={(grant) => void handleRevokeConsent(grant.id)}
          />

          <div className="auralis-panel-sand">
            <p className="auralis-section-label">
              Consent-Before-Synthesis HTTP 403 Gate Test
            </p>
            <div className="auralis-inline-form">
              {consents.length > 0 ? (
                <Select
                  label="Target Consent Grant"
                  value={testGrantId || consents[0].grant_id}
                  onChange={(e) => setTestGrantId(e.target.value)}
                  options={consents.map((c) => ({
                    value: c.grant_id,
                    label: `${c.speaker_label} · ${c.grant_id} (${c.status})`,
                  }))}
                />
              ) : null}
              <ButtonRow label="Consent gate test">
                <Button
                  variant="secondary"
                  size="sm"
                  onClick={() =>
                    void handleTest403Enforcement(
                      testGrantId || consents[0]?.grant_id || ''
                    )
                  }
                >
                  Test 403 Enforcement Gate
                </Button>
              </ButtonRow>
            </div>
            {enforcementMsg ? (
              <Banner
                kind={enforcementMsg.includes('403') ? 'success' : 'info'}
                title="Consent-Before-Synthesis Gate"
                onDismiss={() => setEnforcementMsg(null)}
              >
                {enforcementMsg}
              </Banner>
            ) : null}
          </div>
        </div>
      </div>
    </div>
  );
}
