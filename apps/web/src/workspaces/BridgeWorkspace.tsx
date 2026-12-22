import { useEffect, useState } from 'react';
import {
  Badge,
  Banner,
  BoundaryNote,
  Button,
  KeyFigure,
  Slider,
  StatusTag,
  Switch,
} from '@mehtama1234/signal-desk-ui';
import { auralisApi } from '../lib/api';
import type { BridgeCurationResponse } from '../lib/types';

interface BridgeWorkspaceProps {
  onOpenTraceability: () => void;
}

const CODE_SWITCH_SAMPLE = {
  utterance:
    'Kal subah patient ko Metformin 500mg dena hai aur BP 128/82 log karna hai under ID RX-409.',
  translation:
    'Tomorrow morning give the patient Metformin 500mg and log BP 128/82 under ID RX-409.',
  languages: ['hi', 'en'],
  lockedEntities: [
    { span: 'Metformin 500mg', category: 'dosage_or_numeric' },
    { span: '128/82', category: 'vital_reading' },
    { span: 'RX-409', category: 'record_code' },
  ],
};

export function BridgeWorkspace({ onOpenTraceability }: BridgeWorkspaceProps) {
  const [threshold, setThreshold] = useState<number>(0.9);
  const [stratifiedQuota, setStratifiedQuota] = useState<boolean>(false);
  const [audit, setAudit] = useState<BridgeCurationResponse | null>(null);
  const [entityLock, setEntityLock] = useState<boolean>(true);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    auralisApi
      .runBridgeCurationAudit({
        confidence_threshold: threshold,
        stratified_quota_enabled: stratifiedQuota,
      })
      .then((res) => {
        if (!cancelled) {
          setAudit(res);
          setErrorMsg(null);
        }
      })
      .catch((err) => {
        if (!cancelled) {
          setErrorMsg(err instanceof Error ? err.message : 'Curation audit failed');
        }
      });
    return () => {
      cancelled = true;
    };
  }, [threshold, stratifiedQuota]);

  const regionalShare = audit?.regional_accent_share_pct ?? 2.6;
  const labelAcc = audit?.label_accuracy_pct ?? 98.7;
  const passesFloor = audit?.passes_accent_floor_25pct ?? false;

  return (
    <div className="auralis-workspace">
      <div className="auralis-workspace-head">
        <div>
          <h2 className="auralis-workspace-title">
            Auralis Bridge Multilingual & Accent-Fairness Console
          </h2>
          <p className="auralis-workspace-dek">
            Interactive curation-filter fairness audit (Lab 07: raising confidence filtering
            from 0.50 to 0.90 lifts label accuracy to 98.7% while collapsing regional-accent
            representation from 28.7% down to 2.6% unless stratified quotas hold a 25% floor).
          </p>
        </div>
        <Button variant="quiet" size="sm" onClick={onOpenTraceability}>
          ? Why & Evidence
        </Button>
      </div>

      {errorMsg ? (
        <Banner kind="error" title="Bridge audit error" onDismiss={() => setErrorMsg(null)}>
          {errorMsg}
        </Banner>
      ) : null}

      <div className="auralis-grid-2">
        <div className="auralis-panel">
          <p className="auralis-section-label">
            1. Confidence-Filter Fairness Controls (Lab 07)
          </p>
          <Slider
            label="Pseudo-label confidence threshold"
            value={threshold}
            min={0.5}
            max={0.9}
            step={0.05}
            format={(v) => v.toFixed(2)}
            onChange={setThreshold}
            hint="Slide from 0.50 to 0.90 to observe regional-accent erasure without stratified quotas."
          />

          <Switch
            label="Enable Stratified Accent Quota (>= 25% floor protection)"
            checked={stratifiedQuota}
            onChange={(e) => setStratifiedQuota(e.target.checked)}
          />

          <div className="auralis-grid-2">
            <KeyFigure
              size="sm"
              value={`${labelAcc.toFixed(1)}%`}
              tag={<StatusTag kind="public">Lab 07</StatusTag>}
            >
              Kept pseudo-label accuracy
            </KeyFigure>
            <KeyFigure
              size="sm"
              value={`${regionalShare.toFixed(1)}%`}
              tag={
                <Badge kind={passesFloor ? 'current' : 'hold'}>
                  {passesFloor ? 'PASS >= 25% floor' : 'FAIL: Accent erasure'}
                </Badge>
              }
            >
              Regional-accent share retained
            </KeyFigure>
          </div>

          <div className="auralis-stack">
            <div className="auralis-bar-head">
              <strong>Regional Accent Share vs 25% Fairness Floor</strong>
              <span>{regionalShare.toFixed(1)}%</span>
            </div>
            <svg
              viewBox="0 0 300 28"
              width="100%"
              height="28"
              role="img"
              aria-label={`Regional accent share ${regionalShare.toFixed(1)} percent against 25 percent fairness floor`}
            >
              <rect x="0" y="4" width="300" height="20" fill="var(--sand)" />
              <rect
                x="0"
                y="4"
                width={Math.min(300, (regionalShare / 40) * 300)}
                height="20"
                fill={passesFloor ? 'var(--cat-1)' : 'var(--hold)'}
              />
              <line
                x1={(25 / 40) * 300}
                y1="0"
                x2={(25 / 40) * 300}
                y2="28"
                stroke="var(--ink)"
                strokeWidth="2"
                strokeDasharray="4 2"
              />
            </svg>
            <p className="auralis-mono">{audit?.takeaway}</p>
          </div>
        </div>

        <div className="auralis-panel">
          <div className="auralis-meta-row">
            <p className="auralis-section-label">
              2. Code-Switch & Critical-Entity Lock Preview (Lab 03)
            </p>
            <StatusTag kind="illustrative">Split-stream preview</StatusTag>
          </div>

          <Switch
            label="Lock critical entities across translation boundary"
            checked={entityLock}
            onChange={(e) => setEntityLock(e.target.checked)}
          />

          <div className="auralis-panel-sand">
            <div className="auralis-meta-row">
              <p className="auralis-section-label">Source Utterance</p>
              {CODE_SWITCH_SAMPLE.languages.map((lang) => (
                <Badge key={lang} kind="count" label={`Language ${lang}`}>
                  {lang.toUpperCase()}
                </Badge>
              ))}
            </div>
            <p className="auralis-ladder-text">{CODE_SWITCH_SAMPLE.utterance}</p>
          </div>

          <div className="auralis-panel-sand">
            <p className="auralis-section-label">Target Stream (EN)</p>
            <p className="auralis-ladder-text">{CODE_SWITCH_SAMPLE.translation}</p>
            <div className="auralis-entity-list">
              {CODE_SWITCH_SAMPLE.lockedEntities.map((ent) => (
                <span key={ent.span} className="auralis-entity-chip">
                  <strong>{ent.span}</strong>
                  <span>{entityLock ? 'LOCKED' : 'UNVERIFIED'}</span>
                </span>
              ))}
            </div>
          </div>
        </div>
      </div>

      <BoundaryNote variant="read" title="Why Sample Support Fails Silently">
        Global confidence filters remove the exact regional-accented speakers where the base
        teacher model is least calibrated. Stratified quotas preserve sample support across
        accent slices before retraining.
      </BoundaryNote>
    </div>
  );
}
