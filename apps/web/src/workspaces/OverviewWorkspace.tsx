import {
  Badge,
  BoundaryNote,
  Button,
  Card,
  OpeningBand,
  StatStrip,
  StatusTag,
} from '@mehtama1234/signal-desk-ui';
import { formatLimitLabel } from '../lib/plainLabels';
import type { PlatformOverview, ProductId, WorkspaceId } from '../lib/types';

interface OverviewWorkspaceProps {
  overview: PlatformOverview | null;
  onSelectProduct: (id: ProductId) => void;
  onSelectTab: (tab: WorkspaceId) => void;
  onOpenTraceability: () => void;
}

const SPINE_LAYER_PLAIN: Record<string, { title: string; summary: string; stage: string }> = {
  'layer-a-acoustic-spatial': {
    stage: 'Step 1 · Microphone',
    title: 'Clean the Room Sound',
    summary:
      'Separates the active speaker from background noise and wall echoes right at the microphone.',
  },
  'layer-b-low-bitrate-core': {
    stage: 'Step 2 · Sound to Units',
    title: 'Shrink Sound Into Words & Units',
    summary:
      'Packs raw audio into compact speech units so software recognizes words and rare names quickly.',
  },
  'layer-c-duplex-action': {
    stage: 'Step 3 · Conversation',
    title: 'Time Turns & Speak Back',
    summary:
      'Waits when a speaker pauses to think, stops speaking if interrupted, and replies clearly.',
  },
  'layer-d-trust-eval-control': {
    stage: 'Step 4 · Safety & Fairness',
    title: 'Protect People & Check Fairness',
    summary:
      'Tracks speaker consent, measures accuracy across accents and atypical voices, and blocks unverified claims.',
  },
};

const PRODUCT_PLAIN_SUMMARY: Record<string, string> = {
  duplex:
    'A fast voice assistant that waits when you pause to think and stops talking the instant you cut in.',
  hear:
    'Hearing-aid and earbud sound cleaning that focuses on the person in front of you in a noisy room.',
  care:
    'Voice tools adapted for older adults and people with speech differences, checked for equal error rates.',
  bridge:
    'Live spoken translation that keeps regional accents and mid-sentence language switches intact.',
  shield:
    'Voice permission tracking and real phone-line checks that catch fake audio and enforce consent.',
};

const TARGET_LABEL_MAP: Record<string, string> = {
  turn_to_voice_p50_ms: 'Median reply time (ms)',
  false_cutoff_rate_max_pct: 'Max accidental cutoffs (%)',
  barge_in_flush_ms: 'Stop-on-interrupt time (ms)',
  edge_pass_through_latency_ms: 'Earbud pass-through delay (ms)',
  snr_gain_at_0db_min_db: 'Noise cleanup gain (dB)',
  off_target_rejection_min_db: 'Side-noise reduction (dB)',
  worst_group_error_ratio_max: 'Max group error gap',
  adaptation_speech_minutes_max: 'Personalization audio needed (min)',
  diarization_purity_min_pct: 'Speaker separation accuracy (%)',
  code_switch_boundary_error_max_pct: 'Max language-switch error (%)',
  regional_accent_retention_floor_pct: 'Regional accent floor (%)',
  critical_entity_fidelity_min_pct: 'Key name & number accuracy (%)',
  telephony_codec_shift_eer_max_pct: 'Max phone-line error (%)',
  watermark_survival_8khz_min_pct: 'Phone-line watermark survival (%)',
  consent_revocation_propagation_max_s: 'Consent shutoff time (s)',
};

export function OverviewWorkspace({
  overview,
  onSelectProduct,
  onSelectTab,
  onOpenTraceability,
}: OverviewWorkspaceProps) {
  const counts = overview?.research_counts ?? {
    themes: 8,
    subthemes: 34,
    concepts: 72,
    trends: 24,
    architectures: 5,
    labs_passed: 8,
    labs_total: 8,
  };

  return (
    <div className="auralis-workspace">
      <OpeningBand
        kicker="Auralis OS · Plain-Language Speech Studio"
        title={
          <>
            From 8 core speech limits to <em>5 checked voice tools</em>
          </>
        }
        dek="Every noise cleaner, speech compressor, turn-taking timer, accent helper, and voice permission check in this studio traces to a local runnable test and a step-by-step cause-and-effect breakdown."
        value={`${counts.labs_passed}/${counts.labs_total}`}
        condition="Local speech tests passing without special hardware"
        tag={<StatusTag kind="reading">Repeatable Local Checks</StatusTag>}
        scale={{ value: counts.labs_passed, max: counts.labs_total, unit: ' tests' }}
        scaleNote="Research numbers are pinned to local repository files; product speed and fairness numbers are engineering design targets."
      />

      <section
        className="auralis-panel auralis-start-here"
        data-start-here="true"
        aria-labelledby="start-here-heading"
      >
        <div className="auralis-workspace-head">
          <div>
            <p className="auralis-section-label">New to Speech Technology?</p>
            <h2 id="start-here-heading" className="auralis-panel-title">
              Start Here — No Background Needed
            </h2>
          </div>
          <div className="auralis-start-here-actions">
            <Button
              variant="primary"
              size="sm"
              onClick={() => onSelectTab('whitepaper')}
              data-start-here-btn="whitepaper"
            >
              Open Whitepaper
            </Button>
            <Button
              variant="secondary"
              size="sm"
              onClick={() => onSelectTab('deck')}
              data-start-here-btn="deck"
            >
              Open Keynote Deck
            </Button>
            <Button
              variant="quiet"
              size="sm"
              onClick={() => onSelectTab('read')}
              data-start-here-btn="read"
            >
              Open Read &amp; Learn
            </Button>
          </div>
        </div>

        <div className="auralis-start-here-grid">
          <div className="auralis-start-here-item">
            <p className="auralis-section-label">1. What problem does speech technology solve?</p>
            <p className="auralis-start-here-copy">
              It turns messy air pushes in a room into accurate written words, polite spoken
              replies, and safe voice tools.
            </p>
          </div>
          <div className="auralis-start-here-item">
            <p className="auralis-section-label">2. Why is it hard?</p>
            <p className="auralis-start-here-copy">
              Room echoes blur words, short silence timers cut speakers off mid-thought, rare names
              fail, and voice recordings vary across people and accents.
            </p>
          </div>
          <div className="auralis-start-here-item">
            <p className="auralis-section-label">3. Where to start</p>
            <p className="auralis-start-here-copy">
              Read the plain-language whitepaper for the full guide, flip through the 14-slide
              keynote deck, or explore the 8 interactive chapters in Read &amp; Learn.
            </p>
          </div>
        </div>
      </section>

      <StatStrip
        label="Pinned speech research counts"
        items={[
          {
            value: String(counts.themes),
            label: 'Core speech topics',
            tag: <StatusTag kind="public">Pinned</StatusTag>,
          },
          {
            value: String(counts.subthemes),
            label: 'Focused subtopics',
            tag: <StatusTag kind="public">Topic Map</StatusTag>,
          },
          {
            value: String(counts.concepts),
            label: 'Plain-language ideas',
            tag: <StatusTag kind="public">Explained</StatusTag>,
          },
          {
            value: `${counts.trends} / ${counts.labs_total}`,
            label: 'Trends & checked tests',
            tag: <StatusTag kind="reading">Checked</StatusTag>,
          },
        ]}
      />

      <section className="auralis-stack" aria-labelledby="spine-heading">
        <div className="auralis-meta-row">
          <h2 id="spine-heading" className="auralis-panel-title">
            How Speech Moves From Microphone to Safe Reply (4 Layers)
          </h2>
          <Button variant="quiet" size="sm" onClick={onOpenTraceability}>
            ? Why &amp; Evidence
          </Button>
        </div>
        <p className="auralis-muted">
          Every voice system follows four steps in order: clean the room sound, compress audio into
          words and units, time turns politely, and check safety and fairness.
        </p>
        <div className="auralis-grid-4">
          {(overview?.spine_layers ?? []).map((layer, idx) => {
            const plain = SPINE_LAYER_PLAIN[layer.id];
            return (
              <Card
                key={layer.id}
                kicker={plain ? plain.stage : `Step ${idx + 1}`}
                title={plain ? plain.title : layer.name}
                headingLevel={3}
                chips={layer.fundamental_limits.map(formatLimitLabel)}
                note={`${layer.labs.length} local tests · ${layer.themes.length} topics`}
              >
                {plain ? <p className="auralis-muted">{plain.summary}</p> : null}
              </Card>
            );
          })}
        </div>
      </section>

      <section className="auralis-stack" aria-labelledby="north-stars-heading">
        <h2 id="north-stars-heading" className="auralis-panel-title">
          5 Everyday Voice Tools Built on These Layers
        </h2>
        <p className="auralis-muted">
          Open any workspace below to test how a real voice tool handles room noise, interruptions,
          accents, speech differences, or phone-line safety checks.
        </p>
        <div className="auralis-grid-3">
          {(overview?.products ?? []).map((prod, idx) => {
            const kpiEntries = Object.entries(prod.design_targets).slice(0, 3);
            const plainSummary = PRODUCT_PLAIN_SUMMARY[prod.id] ?? prod.title;
            return (
              <Card
                key={prod.id}
                className="auralis-product-card"
                number={idx + 1}
                kicker={`${prod.lab_ids.length} local test gates`}
                title={prod.name}
                headingLevel={3}
                chips={prod.fundamental_limits.map(formatLimitLabel)}
                onClick={() => onSelectProduct(prod.id)}
              >
                <p className="auralis-muted">{plainSummary}</p>
                <ul className="auralis-kpi-list">
                  {kpiEntries.map(([k, v]) => (
                    <li key={k}>
                      {TARGET_LABEL_MAP[k] ?? k.replace(/_/g, ' ')}: {String(v)}
                    </li>
                  ))}
                </ul>
                <div className="auralis-meta-row">
                  <Badge kind="current">Open workspace</Badge>
                </div>
              </Card>
            );
          })}
        </div>
      </section>

      <BoundaryNote variant="limit" title="Claim Boundary">
        {overview?.claim_boundary ??
          'Research numbers are pinned to verified local files in this repository. Product speed and fairness targets are forward-looking engineering design targets.'}
      </BoundaryNote>
    </div>
  );
}
