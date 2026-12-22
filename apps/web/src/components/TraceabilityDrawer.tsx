import { useEffect, useMemo, useState } from 'react';
import { Button, Select } from '@mehtama1234/signal-desk-ui';
import {
  TraceabilityDrawer as KitTraceabilityDrawer,
  type PinnedLabCheck,
  type WhyLadderData,
} from '@mehtama1234/signal-desk-ui/quality';
import type { TraceabilityBundle, WorkspaceId } from '../lib/types';

interface TraceabilityDrawerProps {
  open: boolean;
  onClose: () => void;
  activeWorkspace: WorkspaceId;
  requestedTarget?: string | null;
  bundle: TraceabilityBundle | null;
}

function resolvePacketKeyForTarget(
  bundle: TraceabilityBundle,
  target?: string | null
): string | null {
  if (!target) return null;
  if (bundle.mml_packets[target]) return target;
  const numMatch = target.match(/(\d{2})/);
  if (numMatch) {
    const prefix = numMatch[1];
    const matchKey = Object.keys(bundle.mml_packets).find(
      (k) => k.includes(`/${prefix}-`) || bundle.mml_packets[k].id?.startsWith(prefix)
    );
    if (matchKey) return matchKey;
  }
  return null;
}

export function TraceabilityDrawer({
  open,
  onClose,
  activeWorkspace,
  requestedTarget,
  bundle,
}: TraceabilityDrawerProps) {
  const mmlKeys = useMemo(
    () => (bundle ? Object.keys(bundle.mml_packets) : []),
    [bundle]
  );

  const defaultPacketKey = useMemo(() => {
    if (!bundle) return '';
    const targeted = resolvePacketKeyForTarget(bundle, requestedTarget);
    if (targeted) return targeted;
    if (activeWorkspace !== 'overview') {
      const prod = bundle.products.find((p) => p.id === activeWorkspace);
      if (prod && prod.mml_packets.length > 0 && bundle.mml_packets[prod.mml_packets[0]]) {
        return prod.mml_packets[0];
      }
    }
    return mmlKeys[0] ?? '';
  }, [activeWorkspace, requestedTarget, bundle, mmlKeys]);

  const [selectedKey, setSelectedKey] = useState<string>(defaultPacketKey);

  useEffect(() => {
    if (defaultPacketKey) {
      setSelectedKey(defaultPacketKey);
    }
  }, [defaultPacketKey]);

  const packet = bundle && selectedKey ? bundle.mml_packets[selectedKey] : null;

  const matchingLab = useMemo(() => {
    if (!bundle || !packet) return null;
    const prefix = packet.id?.slice(0, 2);
    return (
      Object.values(bundle.labs_by_id).find((l) =>
        l.lab_id.includes(`lab${prefix}`)
      ) ?? null
    );
  }, [bundle, packet]);

  const ladder: WhyLadderData = packet
    ? {
        whatChanged: packet.why_ladder.what_changed ?? 'Not stated in pinned packet.',
        whyItHelps: packet.why_ladder.why_it_helps ?? 'Not stated in pinned packet.',
        whyThatMatters: packet.why_ladder.why_that_matters ?? 'Not stated in pinned packet.',
        fundamentalLimit:
          packet.why_ladder.fundamental_limit ?? packet.fundamental_limit ?? 'information',
        simplePicture: packet.why_ladder.simple_picture ?? 'Not stated in pinned packet.',
        disproofTest: packet.why_ladder.disproof_test ?? 'Not stated in pinned packet.',
      }
    : {
        whatChanged: 'Loading pinned research packet.',
        whyItHelps: 'Waiting for traceability bundle.',
        whyThatMatters: 'Each workspace mechanism maps to one of six fundamental limits.',
        fundamentalLimit: 'information',
        simplePicture: 'Select any of the 8 research pillars below.',
        disproofTest: 'Run the pinned Zero-GPU verification lab.',
      };

  const labCheck: PinnedLabCheck | undefined =
    packet && matchingLab
      ? {
          id: matchingLab.lab_id,
          name: matchingLab.topic,
          passed: matchingLab.passed,
          metric: matchingLab.takeaway,
          sourceSha256: packet.source_sha256,
          inspectionScope: 'complete_source_read',
          sourcePath: packet.source_path,
          repo: 'mehtama1234/speech-conferences-2026',
        }
      : undefined;

  return (
    <KitTraceabilityDrawer
      open={open}
      onClose={onClose}
      title={packet ? packet.title : 'Why & Evidence Traceability'}
      status="reading"
      claimsAllowed={packet ? packet.claims_allowed : false}
      plainAnswer={
        packet
          ? packet.plain_answer
          : 'Select a research pillar below to inspect its plain-language answer, 5-Rung Why-Ladder, and pinned Zero-GPU verification lab.'
      }
      everydayWords={packet?.everyday_words ?? []}
      ladder={ladder}
      claimBoundary={
        bundle?.claim_boundary ??
        'Research anchors are pinned to local repository files. Product KPIs are engineering design targets.'
      }
      labCheck={labCheck}
      closeLabel="Back to workspace"
      side="right"
    >
      {bundle && mmlKeys.length > 0 ? (
        <div className="auralis-stack">
          <Select
            label="Switch Research Pillar (8 Pinned MML Packets)"
            value={selectedKey}
            onChange={(e) => setSelectedKey(e.target.value)}
            options={mmlKeys.map((key) => ({
              value: key,
              label: `${bundle.mml_packets[key].title} (${bundle.mml_packets[key].fundamental_limit})`,
            }))}
          />
          <div className="auralis-meta-row" role="group" aria-label="Quick pillar switcher">
            {mmlKeys.map((key, idx) => {
              const isSelected = key === selectedKey;
              return (
                <Button
                  key={key}
                  variant={isSelected ? 'primary' : 'quiet'}
                  size="sm"
                  onClick={() => setSelectedKey(key)}
                >
                  Pillar 0{idx + 1}
                </Button>
              );
            })}
          </div>
        </div>
      ) : null}
    </KitTraceabilityDrawer>
  );
}
