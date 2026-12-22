import { type ChangeEvent, useEffect, useState } from 'react';
import {
  Badge,
  Banner,
  BoundaryNote,
  Button,
  ButtonRow,
  KeyFigure,
  Select,
  Slider,
  StatusTag,
  Table,
  TextField,
} from '@mehtama1234/signal-desk-ui';
import { base64ToWavUrl, fileToBase64 } from '../hooks/useRealAudio';
import { auralisApi } from '../lib/api';
import type {
  AnalyzeCareWavResponse,
  CareCheckinResponse,
  CareParityReport,
  CareProfileRecord,
  ConsentGrantRecord,
} from '../lib/types';

interface CareWorkspaceProps {
  onOpenTraceability: () => void;
}

export function CareWorkspace({ onOpenTraceability }: CareWorkspaceProps) {
  const [parity, setParity] = useState<CareParityReport | null>(null);
  const [profiles, setProfiles] = useState<CareProfileRecord[]>([]);
  const [consents, setConsents] = useState<ConsentGrantRecord[]>([]);

  // Profile form
  const [speakerId, setSpeakerId] = useState('spk_care_01');
  const [displayName, setDisplayName] = useState('A. Sharma (Dysarthric Adapter)');
  const [speechGroup, setSpeechGroup] = useState<
    'standard' | 'elderly' | 'dysarthric' | 'post_stroke' | 'pediatric'
  >('dysarthric');
  const [selectedGrantId, setSelectedGrantId] = useState('');
  const [pauseToleranceMs, setPauseToleranceMs] = useState(1100);

  // Check-in form
  const [selectedProfileId, setSelectedProfileId] = useState('');
  const [speakingRateWpm, setSpeakingRateWpm] = useState(108);
  const [pauseRatio, setPauseRatio] = useState(0.28);
  const [hnrDb, setHnrDb] = useState(14.5);
  const [recordingSnrDb, setRecordingSnrDb] = useState(16);
  const [lastCheckin, setLastCheckin] = useState<CareCheckinResponse | null>(null);

  // Real Voice WAV Biomarker state
  const [uploadedWavB64, setUploadedWavB64] = useState<string | null>(null);
  const [uploadedFileName, setUploadedFileName] = useState<string | null>(null);
  const [bioBusy, setBioBusy] = useState<boolean>(false);
  const [bioResult, setBioResult] = useState<AnalyzeCareWavResponse | null>(null);
  const [bioAudioUrl, setBioAudioUrl] = useState<string | null>(null);

  const [statusMsg, setStatusMsg] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  useEffect(() => {
    return () => {
      if (bioAudioUrl) URL.revokeObjectURL(bioAudioUrl);
    };
  }, [bioAudioUrl]);

  const refreshData = async () => {
    try {
      const [pRep, pList, cList] = await Promise.all([
        auralisApi.getCareParityReport(),
        auralisApi.listCareProfiles(),
        auralisApi.listConsents(),
      ]);
      setParity(pRep);
      setProfiles(pList);
      setConsents(cList);
      if (pList.length > 0 && !selectedProfileId) {
        setSelectedProfileId(pList[0].profile_id);
      }
      const activeCareGrant = cList.find(
        (g) => g.status === 'active' && g.allowed_products.includes('care')
      );
      if (activeCareGrant && !selectedGrantId) {
        setSelectedGrantId(activeCareGrant.grant_id);
      }
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Failed to load Care data');
    }
  };

  useEffect(() => {
    void refreshData();
  }, []);

  const handleMintQuickConsent = async () => {
    setErrorMsg(null);
    try {
      const grant = await auralisApi.createConsent({
        speaker_id: speakerId,
        speaker_label: displayName,
        allowed_products: ['care', 'duplex'],
        scope: 'atypical_adaptation',
        expires_days: 90,
      });
      setConsents((prev) => [grant, ...prev]);
      setSelectedGrantId(grant.grant_id);
      setStatusMsg(`Created active consent grant ${grant.grant_id}`);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Failed to mint consent');
    }
  };

  const handleCreateProfile = async () => {
    setErrorMsg(null);
    setStatusMsg(null);
    try {
      const rec = await auralisApi.createCareProfile({
        speaker_id: speakerId,
        display_name: displayName,
        speech_group: speechGroup,
        consent_grant_id: selectedGrantId || 'missing_grant',
        pause_tolerance_ms: pauseToleranceMs,
      });
      setProfiles((prev) => [rec, ...prev]);
      setSelectedProfileId(rec.profile_id);
      setStatusMsg(`Created personalized Care profile ${rec.profile_id}`);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Profile creation blocked');
    }
  };

  const handleLogCheckin = async () => {
    if (!selectedProfileId) {
      setErrorMsg('Create or select a Care profile before logging a check-in.');
      return;
    }
    setErrorMsg(null);
    try {
      const res = await auralisApi.logCareCheckin(selectedProfileId, {
        speaking_rate_wpm: speakingRateWpm,
        pause_ratio: pauseRatio,
        harmonic_noise_ratio_db: hnrDb,
        recording_snr_db: recordingSnrDb,
      });
      setLastCheckin(res);
      setStatusMsg(res.summary);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Check-in failed');
    }
  };

  const handleCareWavUpload = async (e: ChangeEvent<HTMLInputElement>) => {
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

  const handleAnalyzeCareWav = async (useBuiltInSample: boolean) => {
    setBioBusy(true);
    setErrorMsg(null);
    try {
      const res = await auralisApi.analyzeCareWav({
        use_sample: useBuiltInSample || !uploadedWavB64,
        sample_kind: 'speech_cadence',
        wav_b64: useBuiltInSample ? undefined : (uploadedWavB64 ?? undefined),
        profile_id: selectedProfileId || null,
      });
      setBioResult(res);
      if (res.checkin) {
        setLastCheckin(res.checkin);
        setStatusMsg(`Auto-logged check-in from WAV: ${res.checkin.summary}`);
      }
      if (res.original_wav_b64) {
        setBioAudioUrl((prev) => {
          if (prev) URL.revokeObjectURL(prev);
          return base64ToWavUrl(res.original_wav_b64!);
        });
      }
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'WAV biomarker analysis failed');
    } finally {
      setBioBusy(false);
    }
  };

  return (
    <div className="auralis-workspace">
      <div className="auralis-workspace-head">
        <div>
          <h2 className="auralis-workspace-title">
            Auralis Care Inclusive & Clinical Workbench
          </h2>
          <p className="auralis-workspace-dek">
            Disaggregated subgroup parity tracking (Lab 06: 6.5% pooled WER hides 23.3%
            dysarthric error — a 6.7x gap), consent-gated speaker adaptation, and
            SNR-checked longitudinal biomarker drift.
          </p>
        </div>
        <Button variant="quiet" size="sm" onClick={onOpenTraceability}>
          ? Why & Evidence
        </Button>
      </div>

      {errorMsg ? (
        <Banner kind="error" title="Care control plane notice" onDismiss={() => setErrorMsg(null)}>
          {errorMsg}
        </Banner>
      ) : null}

      {statusMsg ? (
        <Banner kind="info" title="Care update" onDismiss={() => setStatusMsg(null)}>
          {statusMsg}
        </Banner>
      ) : null}

      <div className="auralis-panel">
        <div className="auralis-meta-row">
          <p className="auralis-section-label">
            Disaggregated Subgroup Parity Report (Lab 06)
          </p>
          <StatusTag kind="public">Verified Lab 06</StatusTag>
        </div>
        <div className="auralis-grid-3">
          <KeyFigure
            size="sm"
            value={`${parity?.baseline_pooled_wer_pct ?? 6.5}%`}
            tag={<StatusTag kind="reading">Misleading average</StatusTag>}
          >
            Pooled baseline WER (hides atypical speech)
          </KeyFigure>
          <KeyFigure
            size="sm"
            value={`${parity?.baseline_worst_group_ratio ?? 6.7}x`}
            tag={<Badge kind="hold">23.3% dysarthric</Badge>}
          >
            Worst-group gap vs standard speech (3.5%)
          </KeyFigure>
          <KeyFigure
            size="sm"
            value={`${parity?.adapted_worst_group_ratio ?? 1.6}x`}
            tag={<Badge kind="current">Target &lt;= 1.8x</Badge>}
          >
            Personalized adapter worst-group ratio
          </KeyFigure>
        </div>

        <div className="auralis-bar-group">
          {(parity?.groups ?? []).map((g) => (
            <div key={g.group} className="auralis-bar-row">
              <div className="auralis-bar-head">
                <strong>{g.group}</strong>
                <span>
                  Baseline: {g.baseline_wer_pct}% WER · Adapted: {g.adapted_wer_pct}% WER
                </span>
              </div>
              <svg
                viewBox="0 0 300 22"
                width="100%"
                height="22"
                role="img"
                aria-label={`${g.group}: baseline ${g.baseline_wer_pct} percent, adapted ${g.adapted_wer_pct} percent`}
              >
                <rect x="0" y="0" width="300" height="9" fill="var(--sand)" />
                <rect
                  x="0"
                  y="0"
                  width={Math.min(300, (g.baseline_wer_pct / 25) * 300)}
                  height="9"
                  fill="var(--hold)"
                />
                <rect x="0" y="12" width="300" height="9" fill="var(--sand)" />
                <rect
                  x="0"
                  y="12"
                  width={Math.min(300, (g.adapted_wer_pct / 25) * 300)}
                  height="9"
                  fill="var(--cat-1)"
                />
              </svg>
            </div>
          ))}
        </div>
        <p className="auralis-muted">{parity?.takeaway}</p>
      </div>

      <div className="auralis-grid-2">
        <div className="auralis-panel">
          <p className="auralis-section-label">1. Consent-Gated Speaker Profile</p>
          <TextField
            label="Speaker ID"
            value={speakerId}
            onChange={(e) => setSpeakerId(e.target.value)}
          />
          <TextField
            label="Display name"
            value={displayName}
            onChange={(e) => setDisplayName(e.target.value)}
          />
          <Select
            label="Speech group"
            value={speechGroup}
            onChange={(e) =>
              setSpeechGroup(
                e.target.value as
                  | 'standard'
                  | 'elderly'
                  | 'dysarthric'
                  | 'post_stroke'
                  | 'pediatric'
              )
            }
            options={[
              { value: 'dysarthric', label: 'Dysarthric' },
              { value: 'post_stroke', label: 'Post-stroke' },
              { value: 'elderly', label: 'Elderly' },
              { value: 'pediatric', label: 'Pediatric' },
              { value: 'standard', label: 'Standard' },
            ]}
          />
          <Select
            label="Active Consent Grant"
            value={selectedGrantId}
            onChange={(e) => setSelectedGrantId(e.target.value)}
            options={[
              { value: '', label: '-- No grant selected (triggers 403) --' },
              ...consents.map((c) => ({
                value: c.grant_id,
                label: `${c.grant_id} (${c.speaker_label} · ${c.status})`,
              })),
            ]}
          />
          <Slider
            label="Pause tolerance window"
            value={pauseToleranceMs}
            min={300}
            max={2500}
            step={100}
            format={(v) => `${v} ms`}
            onChange={setPauseToleranceMs}
          />
          <ButtonRow label="Profile creation actions">
            <Button variant="primary" onClick={handleCreateProfile}>
              Create Care Profile
            </Button>
            <Button variant="secondary" onClick={handleMintQuickConsent}>
              Mint Active Care Consent
            </Button>
          </ButtonRow>
        </div>

        <div className="auralis-panel">
          <p className="auralis-section-label">
            2. Longitudinal Check-In & SNR Confound Guard
          </p>
          <Select
            label="Target profile"
            value={selectedProfileId}
            onChange={(e) => setSelectedProfileId(e.target.value)}
            options={
              profiles.length > 0
                ? profiles.map((p) => ({
                    value: p.profile_id,
                    label: `${p.display_name} (${p.speech_group})`,
                  }))
                : [{ value: '', label: 'Create a profile first' }]
            }
          />
          <Slider
            label="Speaking rate"
            value={speakingRateWpm}
            min={50}
            max={180}
            step={2}
            format={(v) => `${v} wpm`}
            onChange={setSpeakingRateWpm}
          />
          <Slider
            label="Pause ratio"
            value={pauseRatio}
            min={0.05}
            max={0.6}
            step={0.05}
            format={(v) => `${Math.round(v * 100)}%`}
            onChange={setPauseRatio}
          />
          <Slider
            label="Harmonic-to-Noise Ratio (HNR)"
            value={hnrDb}
            min={5}
            max={25}
            step={0.5}
            format={(v) => `${v.toFixed(1)} dB`}
            onChange={setHnrDb}
          />
          <Slider
            label="Recording SNR (drop below 12 dB to trigger confound alert)"
            value={recordingSnrDb}
            min={4}
            max={24}
            step={1}
            format={(v) => `${v} dB`}
            onChange={setRecordingSnrDb}
          />
          <Button variant="primary" onClick={handleLogCheckin}>
            Log Biomarker Check-In
          </Button>

          {lastCheckin ? (
            <div className="auralis-stack">
              {lastCheckin.confound_warning ? (
                <Banner kind="warning" title="Acoustic Confound Flagged">
                  {lastCheckin.confound_warning}
                </Banner>
              ) : (
                <Banner kind="success" title="Recording Quality Verified">
                  {lastCheckin.summary}
                </Banner>
              )}
            </div>
          ) : null}
        </div>
      </div>

      <div className="auralis-panel">
        <div className="auralis-workspace-head">
          <div>
            <p className="auralis-section-label">3. Analyze Real Voice WAV Biomarkers</p>
            <p className="auralis-muted">
              Extract real autocorrelation F0 fundamental frequency, local pitch jitter, pause
              ratio, syllable cadence (WPM), Harmonic-to-Noise Ratio (HNR), and recording SNR
              directly from 16-bit PCM WAV audio. If a Care profile is selected, automatically
              logs a longitudinal check-in.
            </p>
          </div>
          <StatusTag kind="public">Real Biomarker DSP</StatusTag>
        </div>

        <div className="auralis-inline-form">
          <label className="auralis-file-label">
            <span>Upload voice .wav file (16-bit PCM)</span>
            <input
              type="file"
              accept=".wav,audio/wav"
              className="auralis-file-input"
              onChange={handleCareWavUpload}
            />
          </label>
          <ButtonRow label="WAV biomarker actions">
            <Button
              variant="primary"
              busy={bioBusy}
              onClick={() => void handleAnalyzeCareWav(true)}
            >
              Analyze Built-in Speech WAV
            </Button>
            {uploadedWavB64 ? (
              <Button
                variant="secondary"
                busy={bioBusy}
                onClick={() => void handleAnalyzeCareWav(false)}
              >
                Analyze Uploaded ({uploadedFileName ?? 'voice.wav'})
              </Button>
            ) : null}
          </ButtonRow>
        </div>

        {bioResult ? (
          <div className="auralis-stack">
            {bioResult.confound_warning ? (
              <Banner kind="warning" title="Acoustic Confound Warning (SNR < 12 dB)">
                {bioResult.confound_warning}
              </Banner>
            ) : (
              <Banner kind="success" title="Recording Quality Verified (SNR >= 12 dB)">
                Measured {bioResult.duration_s.toFixed(2)} s across {bioResult.voiced_frames}{' '}
                voiced frames ({bioResult.voiced_segments} voiced segments) via {bioResult.engine}.
                {bioResult.checkin
                  ? ` Auto-logged check-in ${bioResult.checkin.checkin_id} (drift z=${bioResult.checkin.within_person_drift_z}).`
                  : ''}
              </Banner>
            )}

            <div className="auralis-grid-3">
              <KeyFigure
                size="sm"
                value={`${bioResult.f0_hz.toFixed(1)} Hz`}
                tag={<StatusTag kind="public">Autocorr F0</StatusTag>}
              >
                Median fundamental frequency (75–350 Hz)
              </KeyFigure>
              <KeyFigure
                size="sm"
                value={`${bioResult.jitter_pct.toFixed(2)}%`}
                tag={<StatusTag kind="reading">Local Jitter</StatusTag>}
              >
                Frame-to-frame pitch period perturbation
              </KeyFigure>
              <KeyFigure
                size="sm"
                value={`${Math.round(bioResult.pause_ratio * 100)}%`}
                tag={<StatusTag kind="reading">{bioResult.speaking_rate_wpm.toFixed(0)} WPM</StatusTag>}
              >
                Pause ratio &amp; estimated speaking cadence
              </KeyFigure>
              <KeyFigure
                size="sm"
                value={`${bioResult.harmonic_noise_ratio_db.toFixed(2)} dB`}
                tag={<StatusTag kind="public">HNR</StatusTag>}
              >
                Harmonic-to-Noise Ratio (voicing clarity)
              </KeyFigure>
              <KeyFigure
                size="sm"
                value={`${bioResult.recording_snr_db.toFixed(2)} dB`}
                tag={
                  <Badge kind={bioResult.recording_quality_ok ? 'current' : 'hold'}>
                    {bioResult.recording_quality_ok ? 'SNR OK (>=12 dB)' : 'Confound (<12 dB)'}
                  </Badge>
                }
              >
                Measured active-speech vs noise-floor SNR
              </KeyFigure>
              <KeyFigure
                size="sm"
                value={`${bioResult.voiced_segments} seg`}
                tag={<StatusTag kind="reading">~{bioResult.estimated_syllables} syl</StatusTag>}
              >
                Voiced bursts ({bioResult.sample_rate} Hz PCM)
              </KeyFigure>
            </div>

            {bioAudioUrl ? (
              <div className="auralis-audio-card">
                <p className="auralis-section-label">Analyzed Voice WAV Playback</p>
                <audio controls src={bioAudioUrl} className="auralis-audio-player" />
              </div>
            ) : null}
          </div>
        ) : null}
      </div>

      {profiles.length > 0 ? (
        <div className="auralis-panel">
          <Table
            caption="Active Auralis Care speaker profiles"
            showCaption
            rows={profiles}
            rowKey={(r) => r.profile_id}
            columns={[
              { key: 'display_name', header: 'Speaker', primary: true },
              { key: 'speech_group', header: 'Group', tone: 'label' },
              {
                key: 'pause_tolerance_ms',
                header: 'Pause Window',
                render: (r) => `${r.pause_tolerance_ms} ms`,
              },
              {
                key: 'adapter_status',
                header: 'Adapter',
                render: (r) => <Badge kind="current">{r.adapter_status}</Badge>,
              },
              { key: 'consent_grant_id', header: 'Consent Grant', tone: 'label' },
            ]}
          />
        </div>
      ) : null}

      <BoundaryNote variant="limit" title="Clinical Decision Boundary">
        Longitudinal voice-biomarker drift outputs are research wellness indicators, not
        standalone clinical diagnoses. Recording SNR below 12 dB is flagged as a channel
        confound.
      </BoundaryNote>
    </div>
  );
}
