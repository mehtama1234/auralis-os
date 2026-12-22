import type { ReactNode } from 'react';
import type { KeynoteChartKind } from '../lib/types';

interface KeynoteChartProps {
  kind: KeynoteChartKind;
}

interface ChartSpec {
  eyebrow: string;
  title: string;
  caption: string;
  render: () => ReactNode;
}

const PILLAR_BARS = [
  { code: '01 Sound & Rooms', placements: 103, d3: 56 },
  { code: '02 Noise & Cocktail', placements: 140, d3: 56 },
  { code: '03 Sound to Words', placements: 142, d3: 55 },
  { code: '04 Turns & Timing', placements: 144, d3: 60 },
  { code: '05 Synthesis & Codecs', placements: 95, d3: 55 },
  { code: '06 Clinical & Speakers', placements: 202, d3: 56 },
  { code: '07 Accents & Data', placements: 149, d3: 59 },
  { code: '08 Safety & Evidence', placements: 155, d3: 59 },
];

const LIMIT_BARS = [
  { label: 'Information', count: 26, tone: 'good' },
  { label: 'Incentive / Proxy Gap', count: 13, tone: 'alert' },
  { label: 'Sample Support', count: 12, tone: 'rust' },
  { label: 'Boundary Constraint', count: 8, tone: 'muted' },
  { label: 'Feedback / Delay', count: 7, tone: 'rust' },
  { label: 'Waiting / Movement', count: 6, tone: 'good' },
] as const;

const MATURITY_BARS = [
  { label: 'Production-Standard', count: 10, tone: 'good' },
  { label: 'Open-Weights', count: 9, tone: 'rust' },
  { label: 'Academic-Frontier', count: 2, tone: 'muted' },
  { label: 'Lab-Prototype', count: 2, tone: 'alert' },
  { label: 'Commoditized', count: 1, tone: 'muted' },
] as const;

const ARCH_BARS = [
  { label: 'Wearable Acoustic', ms: 9, tone: 'good' },
  { label: 'Native Full-Duplex S2S', ms: 430, tone: 'good' },
  { label: 'On-Device Edge', ms: 540, tone: 'rust' },
  { label: 'Hybrid Speech-Adapter', ms: 750, tone: 'rust' },
  { label: 'Cascaded (STT-LLM-TTS)', ms: 920, tone: 'alert' },
] as const;

const CHARTS: Record<KeynoteChartKind, ChartSpec> = {
  'taxonomy-overview': {
    eyebrow: 'Verified Corpus Spine',
    title: '1,130 INTERSPEECH 2025 placements distilled into 72 concepts & 8 labs',
    caption: 'Every concept maps to one fundamental limit and one deterministic Zero-GPU check.',
    render: () => {
      const stages = [
        { x: 18, value: '1,130', label: 'IS25 Placements', sub: 'Full map' },
        { x: 132, value: '456', label: 'D3 Full Papers', sub: 'Deep read' },
        { x: 246, value: '8 -> 34', label: 'Pillars & Subtopics', sub: 'Taxonomy' },
        { x: 360, value: '72', label: 'Deep Concepts', sub: '5-Whys each' },
        { x: 474, value: '8 / 8', label: 'Zero-GPU Labs', sub: 'All pass' },
      ];
      return (
        <>
          {stages.map((s, idx) => (
            <g key={s.label}>
              <rect
                x={s.x}
                y={58}
                width={102}
                height={132}
                rx={8}
                className={idx === 4 ? 'auralis-fig-panel-accent' : 'auralis-fig-panel'}
              />
              <text x={s.x + 51} y={108} textAnchor="middle" className="auralis-kchart-kpi">
                {s.value}
              </text>
              <text x={s.x + 51} y={134} textAnchor="middle" className="auralis-fig-head">
                {s.label}
              </text>
              <text x={s.x + 51} y={154} textAnchor="middle" className="auralis-fig-sub">
                {s.sub}
              </text>
              {idx < stages.length - 1 ? (
                <line
                  x1={s.x + 104}
                  y1={124}
                  x2={s.x + 112}
                  y2={124}
                  className="auralis-fig-arrow"
                />
              ) : null}
            </g>
          ))}
          <text x={300} y={224} textAnchor="middle" className="auralis-fig-mono">
            24 SOTA Approaches · 5 Reference Architectures · 20 SHA-256 Pinned Sources
          </text>
        </>
      );
    },
  },

  'pillar-distribution': {
    eyebrow: 'Corpus Coverage Across 8 Pillars',
    title: 'INTERSPEECH 2025 placements (bar) & D3 full-paper records (inner mark)',
    caption: 'Pillar 06 leads raw placements (202); D3 full-read depth stays balanced (55–60 per pillar).',
    render: () => (
      <>
        {PILLAR_BARS.map((row, idx) => {
          const y = 24 + idx * 28;
          const barW = Math.round((row.placements / 202) * 320);
          const d3W = Math.round((row.d3 / 202) * 320);
          return (
            <g key={row.code}>
              <text x={14} y={y + 15} className="auralis-fig-mono">
                {row.code}
              </text>
              <rect x={182} y={y + 3} width={320} height={16} rx={3} className="auralis-fig-track" />
              <rect x={182} y={y + 3} width={barW} height={16} rx={3} className="auralis-fig-bar-good" />
              <rect x={182} y={y + 3} width={d3W} height={16} rx={3} className="auralis-fig-bar-rust" />
              <text x={510} y={y + 15} className="auralis-fig-mono">
                {row.placements} ({row.d3} D3)
              </text>
            </g>
          );
        })}
      </>
    ),
  },

  'window-resolution': {
    eyebrow: 'Lab 01 · Time–Frequency Trade-Off',
    title: 'Window length vs. FFT bin spacing for 400 Hz & 480 Hz tones',
    caption: '10 ms and 25 ms windows merge both tones; 64 ms narrows bins to 15.6 Hz and resolves both.',
    render: () => {
      const rows = [
        { label: '10 ms (80 smp)', hz: 100.0, resolved: false, width: 320 },
        { label: '25 ms (200 smp)', hz: 40.0, resolved: false, width: 128 },
        { label: '64 ms (512 smp)', hz: 15.6, resolved: true, width: 50 },
      ];
      return (
        <>
          <text x={18} y={32} className="auralis-fig-sub">
            Shorter bin width (Hz) separates closer tones (target separation: 80 Hz)
          </text>
          {rows.map((r, idx) => {
            const y = 58 + idx * 58;
            return (
              <g key={r.label}>
                <text x={18} y={y + 18} className="auralis-fig-head">
                  {r.label}
                </text>
                <rect x={156} y={y + 4} width={320} height={24} rx={4} className="auralis-fig-track" />
                <rect
                  x={156}
                  y={y + 4}
                  width={r.width}
                  height={24}
                  rx={4}
                  className={r.resolved ? 'auralis-fig-bar-good' : 'auralis-fig-bar-alert'}
                />
                <text x={486} y={y + 20} className={r.resolved ? 'auralis-fig-badge-good' : 'auralis-fig-badge-alert'}>
                  {r.hz.toFixed(1)} Hz · {r.resolved ? '2 peaks' : 'Merged'}
                </text>
              </g>
            );
          })}
          <text x={18} y={240} className="auralis-fig-mono">
            64 ms resolved peaks: 406.2 Hz &amp; 484.4 Hz (Limit: information)
          </text>
        </>
      );
    },
  },

  'snr-gain': {
    eyebrow: 'Lab 02 · Spectral-Gating Noise Suppression',
    title: 'Input SNR vs. Output SNR across 0, 5, and 10 dB noise floors',
    caption: 'Consistent +3.60 to +4.43 dB SNR lift across all three noise conditions.',
    render: () => {
      const cases = [
        { label: '0 dB floor', inDb: 0.07, outDb: 4.5, gain: '+4.43 dB' },
        { label: '5 dB floor', inDb: 5.1, outDb: 8.7, gain: '+3.60 dB' },
        { label: '10 dB floor', inDb: 10.03, outDb: 13.91, gain: '+3.88 dB' },
      ];
      return (
        <>
          <line x1={48} y1={206} x2={560} y2={206} className="auralis-fig-axis" />
          {cases.map((c, idx) => {
            const gx = 92 + idx * 164;
            const inH = Math.max(6, Math.round((c.inDb / 15) * 145));
            const outH = Math.max(10, Math.round((c.outDb / 15) * 145));
            return (
              <g key={c.label}>
                <rect x={gx} y={206 - inH} width={44} height={inH} rx={4} className="auralis-fig-bar-muted" />
                <text x={gx + 22} y={200 - inH} textAnchor="middle" className="auralis-fig-mono">
                  {c.inDb}
                </text>
                <rect x={gx + 54} y={206 - outH} width={44} height={outH} rx={4} className="auralis-fig-bar-good" />
                <text x={gx + 76} y={200 - outH} textAnchor="middle" className="auralis-fig-badge-good">
                  {c.outDb}
                </text>
                <text x={gx + 49} y={226} textAnchor="middle" className="auralis-fig-head">
                  {c.label}
                </text>
                <text x={gx + 49} y={244} textAnchor="middle" className="auralis-fig-badge-good">
                  {c.gain}
                </text>
              </g>
            );
          })}
          <text x={48} y={28} className="auralis-fig-sub">
            Gray bar: Input SNR (dB) · Accent bar: Output SNR (dB) after spectral gate
          </text>
        </>
      );
    },
  },

  'wer-vs-entity': {
    eyebrow: 'Lab 03 · Headline WER vs. Critical-Entity Failure',
    title: 'Identical 10.0% WER (2 edits / 20 words) hides 0% vs. 100% clinical failure',
    caption: 'Word Error Rate treats filler omissions and wrong drug dosages as identical errors.',
    render: () => (
      <>
        <rect x={24} y={32} width={264} height={192} rx={8} className="auralis-fig-panel" />
        <text x={42} y={58} className="auralis-fig-head">
          Case A · Filler Omissions
        </text>
        <text x={42} y={78} className="auralis-fig-sub">
          2 word edits / 20 ref words
        </text>
        <text x={42} y={114} className="auralis-fig-mono">
          WER: 10.0%
        </text>
        <rect x={42} y={122} width={220} height={14} rx={3} className="auralis-fig-track" />
        <rect x={42} y={122} width={22} height={14} rx={3} className="auralis-fig-bar-muted" />
        <text x={42} y={166} className="auralis-fig-badge-good">
          Critical-Entity Error: 0.0%
        </text>
        <rect x={42} y={176} width={220} height={14} rx={3} className="auralis-fig-track" />
        <rect x={42} y={176} width={4} height={14} rx={3} className="auralis-fig-bar-good" />

        <rect x={312} y={32} width={264} height={192} rx={8} className="auralis-fig-panel-alert" />
        <text x={330} y={58} className="auralis-fig-head">
          Case B · Drug Name &amp; Dose
        </text>
        <text x={330} y={78} className="auralis-fig-sub">
          2 word edits / 20 ref words
        </text>
        <text x={330} y={114} className="auralis-fig-mono">
          WER: 10.0% (Identical!)
        </text>
        <rect x={330} y={122} width={220} height={14} rx={3} className="auralis-fig-track" />
        <rect x={330} y={122} width={22} height={14} rx={3} className="auralis-fig-bar-muted" />
        <text x={330} y={166} className="auralis-fig-badge-alert">
          Critical-Entity Error: 100.0%
        </text>
        <rect x={330} y={176} width={220} height={14} rx={3} className="auralis-fig-track" />
        <rect x={330} y={176} width={220} height={14} rx={3} className="auralis-fig-bar-alert" />
      </>
    ),
  },

  'turn-latency': {
    eyebrow: 'Lab 04 · Acoustic Timers vs. Semantic Turn Detection',
    title: 'False interruption rate (%) vs. response lag (ms) across 200 simulated turns',
    caption: 'Semantic detection cuts false cutoffs from 48.5% to 7.0% while holding 310 ms lag.',
    render: () => {
      const policies = [
        { name: 'Acoustic 300 ms', cut: 48.5, lag: 300, tone: 'alert' },
        { name: 'Acoustic 700 ms', cut: 16.5, lag: 700, tone: 'rust' },
        { name: 'Acoustic 1200 ms', cut: 0.0, lag: 1200, tone: 'muted' },
        { name: 'Semantic 250 ms', cut: 7.0, lag: 310, tone: 'good' },
      ] as const;
      return (
        <>
          <text x={18} y={28} className="auralis-fig-sub">
            False Cutoff % (top bar) vs. Response Lag ms (bottom label)
          </text>
          {policies.map((p, idx) => {
            const y = 46 + idx * 50;
            const cutW = Math.max(4, Math.round((p.cut / 50) * 280));
            return (
              <g key={p.name}>
                <text x={18} y={y + 16} className="auralis-fig-head">
                  {p.name}
                </text>
                <rect x={172} y={y + 4} width={280} height={16} rx={3} className="auralis-fig-track" />
                <rect
                  x={172}
                  y={y + 4}
                  width={cutW}
                  height={16}
                  rx={3}
                  className={
                    p.tone === 'good'
                      ? 'auralis-fig-bar-good'
                      : p.tone === 'alert'
                        ? 'auralis-fig-bar-alert'
                        : p.tone === 'rust'
                          ? 'auralis-fig-bar-rust'
                          : 'auralis-fig-bar-muted'
                  }
                />
                <text x={462} y={y + 16} className="auralis-fig-mono">
                  {p.cut.toFixed(1)}% · {p.lag} ms
                </text>
              </g>
            );
          })}
        </>
      );
    },
  },

  'codec-tokens': {
    eyebrow: 'Lab 05 · Neural Audio Codec Token Budget',
    title: 'Tokens per minute & bitrate across frame rates (8 codebooks, 10-bit)',
    caption: 'Dropping frame rate from 75 Hz to 12.5 Hz cuts sequence load 6x (36,000 -> 6,000 tok/min).',
    render: () => {
      const codecs = [
        { name: 'Mimi-class (12.5 Hz)', tok: 6000, kbps: '1.0 kbps', tone: 'good' },
        { name: 'Low-rate RVQ (25 Hz)', tok: 12000, kbps: '2.0 kbps', tone: 'good' },
        { name: 'Mid-rate RVQ (50 Hz)', tok: 24000, kbps: '4.0 kbps', tone: 'rust' },
        { name: 'EnCodec-class (75 Hz)', tok: 36000, kbps: '6.0 kbps', tone: 'alert' },
      ] as const;
      return (
        <>
          {codecs.map((c, idx) => {
            const y = 38 + idx * 52;
            const w = Math.round((c.tok / 36000) * 280);
            return (
              <g key={c.name}>
                <text x={18} y={y + 18} className="auralis-fig-head">
                  {c.name}
                </text>
                <rect x={196} y={y + 5} width={280} height={18} rx={4} className="auralis-fig-track" />
                <rect
                  x={196}
                  y={y + 5}
                  width={w}
                  height={18}
                  rx={4}
                  className={
                    c.tone === 'good'
                      ? 'auralis-fig-bar-good'
                      : c.tone === 'rust'
                        ? 'auralis-fig-bar-rust'
                        : 'auralis-fig-bar-alert'
                  }
                />
                <text x={484} y={y + 18} className="auralis-fig-mono">
                  {c.tok.toLocaleString()} ({c.kbps})
                </text>
              </g>
            );
          })}
        </>
      );
    },
  },

  'subgroup-disparity': {
    eyebrow: 'Lab 06 · Pooled Average vs. Subgroup Error',
    title: '6.5% pooled headline masks 23.3% error on atypical speech (1,000 utterances)',
    caption: 'Atypical speech (15% of set) suffers 6.7x higher error than standard speech (3.5%).',
    render: () => {
      const groups = [
        { name: 'Standard speech (850)', pct: 3.5, tone: 'good' },
        { name: 'Pooled headline (1,000)', pct: 6.5, tone: 'muted' },
        { name: 'Atypical speech (150)', pct: 23.3, tone: 'alert' },
      ] as const;
      return (
        <>
          {groups.map((g, idx) => {
            const y = 46 + idx * 62;
            const w = Math.round((g.pct / 25) * 320);
            return (
              <g key={g.name}>
                <text x={18} y={y + 18} className="auralis-fig-head">
                  {g.name}
                </text>
                <rect x={196} y={y + 4} width={320} height={22} rx={4} className="auralis-fig-track" />
                <rect
                  x={196}
                  y={y + 4}
                  width={w}
                  height={22}
                  rx={4}
                  className={
                    g.tone === 'good'
                      ? 'auralis-fig-bar-good'
                      : g.tone === 'muted'
                        ? 'auralis-fig-bar-muted'
                        : 'auralis-fig-bar-alert'
                  }
                />
                <text x={526} y={y + 19} className={g.tone === 'alert' ? 'auralis-fig-badge-alert' : 'auralis-fig-mono'}>
                  {g.pct.toFixed(1)}%
                </text>
              </g>
            );
          })}
        </>
      );
    },
  },

  'accent-retention': {
    eyebrow: 'Lab 07 · Confidence Filtering vs. Accent Erasure',
    title: 'Raising pseudo-label threshold from 0.50 to 0.90 erases regional accents',
    caption: 'Label accuracy climbs 85.2% -> 98.7%, while regional accent share collapses 28.7% -> 2.6%.',
    render: () => {
      const steps = [
        { thr: 'Thr 0.50 (980 clips)', acc: 85.2, accent: 28.7 },
        { thr: 'Thr 0.75 (720 clips)', acc: 91.7, accent: 12.6 },
        { thr: 'Thr 0.90 (227 clips)', acc: 98.7, accent: 2.6 },
      ];
      return (
        <>
          <text x={18} y={26} className="auralis-fig-sub">
            Top bar: Label Accuracy % · Bottom bar: Regional Accent Share %
          </text>
          {steps.map((s, idx) => {
            const y = 44 + idx * 66;
            const accW = Math.round((s.acc / 100) * 300);
            const accentW = Math.max(8, Math.round((s.accent / 100) * 300));
            return (
              <g key={s.thr}>
                <text x={18} y={y + 18} className="auralis-fig-head">
                  {s.thr}
                </text>
                <rect x={186} y={y + 2} width={300} height={13} rx={3} className="auralis-fig-track" />
                <rect x={186} y={y + 2} width={accW} height={13} rx={3} className="auralis-fig-bar-good" />
                <text x={494} y={y + 13} className="auralis-fig-mono">
                  {s.acc}% acc
                </text>

                <rect x={186} y={y + 22} width={300} height={13} rx={3} className="auralis-fig-track" />
                <rect x={186} y={y + 22} width={accentW} height={13} rx={3} className="auralis-fig-bar-alert" />
                <text x={494} y={y + 33} className="auralis-fig-badge-alert">
                  {s.accent}% accent
                </text>
              </g>
            );
          })}
        </>
      );
    },
  },

  'spoof-drift': {
    eyebrow: 'Lab 08 · Channel Shift & Threshold Drift',
    title: 'Spoof-detector error under clean vs. phone-codec shift (threshold 0.01)',
    caption: 'Same threshold fails under 8 kHz phone shift: FAR 1.2% -> 4.6%, FRR 1.1% -> 8.3%.',
    render: () => {
      const metrics = [
        { name: 'FAR %', clean: 1.2, phone: 4.6 },
        { name: 'FRR %', clean: 1.1, phone: 8.3 },
        { name: 'Avg / EER %', clean: 1.15, phone: 6.45 },
      ];
      return (
        <>
          <text x={18} y={26} className="auralis-fig-sub">
            Accent bar: Clean calibration · Alert bar: Phone-codec shift (2,000 trials)
          </text>
          {metrics.map((m, idx) => {
            const y = 48 + idx * 64;
            const cW = Math.round((m.clean / 10) * 320);
            const pW = Math.round((m.phone / 10) * 320);
            return (
              <g key={m.name}>
                <text x={18} y={y + 24} className="auralis-fig-head">
                  {m.name}
                </text>
                <rect x={132} y={y + 4} width={320} height={14} rx={3} className="auralis-fig-track" />
                <rect x={132} y={y + 4} width={cW} height={14} rx={3} className="auralis-fig-bar-good" />
                <text x={460} y={y + 15} className="auralis-fig-mono">
                  Clean: {m.clean}%
                </text>

                <rect x={132} y={y + 24} width={320} height={14} rx={3} className="auralis-fig-track" />
                <rect x={132} y={y + 24} width={pW} height={14} rx={3} className="auralis-fig-bar-alert" />
                <text x={460} y={y + 35} className="auralis-fig-badge-alert">
                  Phone: {m.phone}%
                </text>
              </g>
            );
          })}
        </>
      );
    },
  },

  'sota-maturity': {
    eyebrow: '3-Lens SOTA Maturity Breakdown',
    title: '24 verified speech approaches across 5 maturity bands',
    caption: '19 of 24 approaches are already Production-Standard (10) or Open-Weights (9).',
    render: () => (
      <>
        {MATURITY_BARS.map((m, idx) => {
          const y = 32 + idx * 42;
          const w = Math.round((m.count / 10) * 310);
          return (
            <g key={m.label}>
              <text x={18} y={y + 18} className="auralis-fig-head">
                {m.label}
              </text>
              <rect x={198} y={y + 5} width={310} height={18} rx={4} className="auralis-fig-track" />
              <rect
                x={198}
                y={y + 5}
                width={w}
                height={18}
                rx={4}
                className={
                  m.tone === 'good'
                    ? 'auralis-fig-bar-good'
                    : m.tone === 'rust'
                      ? 'auralis-fig-bar-rust'
                      : m.tone === 'alert'
                        ? 'auralis-fig-bar-alert'
                        : 'auralis-fig-bar-muted'
                }
              />
              <text x={518} y={y + 18} className="auralis-fig-mono">
                {m.count} / 24
              </text>
            </g>
          );
        })}
      </>
    ),
  },

  'architecture-latency': {
    eyebrow: '5 Reference System Architectures',
    title: 'Total Time-to-First-Audio (TTFA) latency span: 9 ms to 920 ms',
    caption: 'Wearable acoustic DSP hits 9 ms; native full-duplex S2S halves cascaded latency (430 vs 920 ms).',
    render: () => (
      <>
        {ARCH_BARS.map((a, idx) => {
          const y = 32 + idx * 42;
          const w = Math.max(8, Math.round((a.ms / 920) * 300));
          return (
            <g key={a.label}>
              <text x={18} y={y + 18} className="auralis-fig-head">
                {a.label}
              </text>
              <rect x={212} y={y + 5} width={300} height={18} rx={4} className="auralis-fig-track" />
              <rect
                x={212}
                y={y + 5}
                width={w}
                height={18}
                rx={4}
                className={
                  a.tone === 'good'
                    ? 'auralis-fig-bar-good'
                    : a.tone === 'rust'
                      ? 'auralis-fig-bar-rust'
                      : 'auralis-fig-bar-alert'
                }
              />
              <text x={520} y={y + 18} className="auralis-fig-mono">
                {a.ms} ms
              </text>
            </g>
          );
        })}
      </>
    ),
  },

  'fundamental-limits': {
    eyebrow: '6 First-Principles Limits Across 72 Concepts',
    title: 'Concept count pinned to each fundamental limit',
    caption: 'Information limits anchor 26 concepts; proxy gaps (13) and sample support (12) follow.',
    render: () => (
      <>
        {LIMIT_BARS.map((l, idx) => {
          const y = 26 + idx * 37;
          const w = Math.round((l.count / 26) * 300);
          return (
            <g key={l.label}>
              <text x={18} y={y + 16} className="auralis-fig-head">
                {l.label}
              </text>
              <rect x={206} y={y + 4} width={300} height={16} rx={3} className="auralis-fig-track" />
              <rect
                x={206}
                y={y + 4}
                width={w}
                height={16}
                rx={3}
                className={
                  l.tone === 'good'
                    ? 'auralis-fig-bar-good'
                    : l.tone === 'alert'
                      ? 'auralis-fig-bar-alert'
                      : l.tone === 'rust'
                        ? 'auralis-fig-bar-rust'
                        : 'auralis-fig-bar-muted'
                }
              />
              <text x={516} y={y + 16} className="auralis-fig-mono">
                {l.count}
              </text>
            </g>
          );
        })}
      </>
    ),
  },

  'claim-boundary': {
    eyebrow: 'Verification & Review Lock',
    title: 'Every draft packet stays gated until human Meaning Review',
    caption: 'SHA-256 hashes pin all 20 primary sources while Zero-GPU labs check all 8 causal claims.',
    render: () => (
      <>
        <rect x={24} y={32} width={262} height={92} rx={8} className="auralis-fig-panel" />
        <text x={42} y={62} className="auralis-kchart-kpi">
          8 / 8 PASS
        </text>
        <text x={42} y={86} className="auralis-fig-head">
          Zero-GPU Labs Verified
        </text>
        <text x={42} y={106} className="auralis-fig-sub">
          Deterministic Python checks
        </text>

        <rect x={314} y={32} width={262} height={92} rx={8} className="auralis-fig-panel" />
        <text x={332} y={62} className="auralis-kchart-kpi">
          20 Files
        </text>
        <text x={332} y={86} className="auralis-fig-head">
          SHA-256 Pinned Sources
        </text>
        <text x={332} y={106} className="auralis-fig-sub">
          Full provenance manifest
        </text>

        <rect x={24} y={142} width={552} height={86} rx={8} className="auralis-fig-panel-alert" />
        <text x={42} y={172} className="auralis-fig-badge-alert">
          review_status: draft_awaiting_meaning_review · claims_allowed: false
        </text>
        <text x={42} y={196} className="auralis-fig-sub">
          Human Meaning Review (Accept / Revise / Reject) required before external claim release.
        </text>
        <text x={42} y={214} className="auralis-fig-mono">
          Inspection scope: complete_source_read · Zero invented numbers
        </text>
      </>
    ),
  },
};

export function KeynoteChart({ kind }: KeynoteChartProps) {
  const spec = CHARTS[kind] ?? CHARTS['taxonomy-overview'];
  return (
    <figure className="auralis-kchart-figure" data-keynote-chart={kind}>
      <div className="auralis-concept-figure-head">
        <span className="auralis-section-label">{spec.eyebrow}</span>
        <span className="auralis-mono">{kind}</span>
      </div>
      <p className="auralis-kchart-title">{spec.title}</p>
      <svg
        viewBox="0 0 600 260"
        className="auralis-kchart-svg"
        role="img"
        aria-label={spec.title}
      >
        <rect x="0" y="0" width="600" height="260" rx="8" className="auralis-fig-canvas" />
        {spec.render()}
      </svg>
      <figcaption className="auralis-concept-caption">{spec.caption}</figcaption>
    </figure>
  );
}
