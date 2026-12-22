import type { ReactNode } from 'react';

interface ConceptIllustrationProps {
  slug: string;
}

interface IllustrationSpec {
  plateLabel: string;
  title: string;
  caption: string;
  render: () => ReactNode;
}

const ILLUSTRATIONS: Record<string, IllustrationSpec> = {
  '01-sound-bodies-rooms': {
    plateLabel: 'Plate 01 · Time–Frequency Trade-Off',
    title: 'Short 10 ms window merges two close tones; 25 ms and 64 ms windows resolve both peaks',
    caption:
      'A 10 ms slice has wide 100 Hz frequency bins, blurring two close tones into one lump. Widening the slice to 25 ms or 64 ms narrows each bin so both harmonic peaks separate cleanly.',
    render: () => (
      <>
        {/* Left panel: 10 ms window */}
        <rect x="20" y="34" width="305" height="190" rx="8" className="auralis-fig-panel" />
        <text x="36" y="56" className="auralis-fig-head">
          Short Window · 10 ms
        </text>
        <text x="36" y="72" className="auralis-fig-sub">
          Wide bins (100 Hz) · Two close tones merge
        </text>
        <line x1="42" y1="186" x2="304" y2="186" className="auralis-fig-axis" />
        <line x1="42" y1="92" x2="42" y2="186" className="auralis-fig-axis" />
        {/* Merged single lump */}
        <path
          d="M 52 186 Q 112 184 140 132 Q 172 96 204 132 Q 232 184 294 186 Z"
          className="auralis-fig-fill-alert"
        />
        <path
          d="M 52 186 Q 112 184 140 132 Q 172 96 204 132 Q 232 184 294 186"
          className="auralis-fig-stroke-alert"
        />
        <line x1="158" y1="100" x2="158" y2="186" className="auralis-fig-guide" />
        <line x1="186" y1="100" x2="186" y2="186" className="auralis-fig-guide" />
        <text x="172" y="206" textAnchor="middle" className="auralis-fig-badge-alert">
          1 blurred peak · tones hidden
        </text>

        {/* Right panel: 25 / 64 ms window */}
        <rect x="355" y="34" width="305" height="190" rx="8" className="auralis-fig-panel" />
        <text x="371" y="56" className="auralis-fig-head">
          Longer Window · 25 / 64 ms
        </text>
        <text x="371" y="72" className="auralis-fig-sub">
          Narrow bins (15–40 Hz) · Both peaks resolve
        </text>
        <line x1="377" y1="186" x2="639" y2="186" className="auralis-fig-axis" />
        <line x1="377" y1="92" x2="377" y2="186" className="auralis-fig-axis" />
        {/* Two sharp resolved peaks */}
        <path
          d="M 390 186 Q 436 186 456 178 Q 474 102 486 98 Q 498 102 510 172 Q 522 102 534 98 Q 546 102 564 178 Q 584 186 628 186 Z"
          className="auralis-fig-fill-good"
        />
        <path
          d="M 390 186 Q 436 186 456 178 Q 474 102 486 98 Q 498 102 510 172 Q 522 102 534 98 Q 546 102 564 178 Q 584 186 628 186"
          className="auralis-fig-stroke-good"
        />
        <circle cx="486" cy="98" r="4" className="auralis-fig-dot-rust" />
        <circle cx="534" cy="98" r="4" className="auralis-fig-dot-rust" />
        <text x="478" y="90" textAnchor="end" className="auralis-fig-mono">
          f1
        </text>
        <text x="542" y="90" textAnchor="start" className="auralis-fig-mono">
          f2
        </text>
        <text x="510" y="206" textAnchor="middle" className="auralis-fig-badge-good">
          2 distinct peaks resolved
        </text>
      </>
    ),
  },

  '02-listening-through-noise': {
    plateLabel: 'Plate 02 · Cocktail-Party Separation',
    title: 'Noisy 0 dB room mixture passing through a spectral gate yields +4.43 dB SNR gain',
    caption:
      'At 0 dB input, speech and background noise carry equal energy. A spectral gate suppresses low-energy noise bins while keeping harmonic speech bands intact (+4.43 dB SNR gain).',
    render: () => (
      <>
        {/* Input mixture box */}
        <rect x="20" y="38" width="190" height="180" rx="8" className="auralis-fig-panel" />
        <text x="34" y="60" className="auralis-fig-head">
          Room Mixture
        </text>
        <text x="34" y="76" className="auralis-fig-sub">
          Input SNR: 0.0 dB
        </text>
        <line x1="34" y1="140" x2="196" y2="140" className="auralis-fig-axis" />
        <path
          d="M 34 140 L 44 106 L 54 166 L 64 114 L 74 172 L 84 102 L 94 164 L 104 116 L 114 168 L 124 108 L 134 170 L 144 112 L 154 166 L 164 104 L 174 162 L 184 118 L 196 140"
          className="auralis-fig-stroke-alert"
        />
        <text x="115" y="202" textAnchor="middle" className="auralis-fig-mono">
          Voice = Noise floor
        </text>

        {/* Arrow 1 */}
        <line x1="214" y1="128" x2="250" y2="128" className="auralis-fig-arrow" />
        <polygon points="248,122 258,128 248,134" className="auralis-fig-arrowhead" />

        {/* Spectral Gate stage */}
        <rect x="262" y="48" width="156" height="160" rx="8" className="auralis-fig-panel-accent" />
        <text x="340" y="72" textAnchor="middle" className="auralis-fig-head">
          Spectral Gate
        </text>
        <text x="340" y="88" textAnchor="middle" className="auralis-fig-sub">
          Frequency-bin mask
        </text>
        {/* Gate bars */}
        <rect x="282" y="148" width="14" height="34" rx="2" className="auralis-fig-bar-muted" />
        <rect x="304" y="110" width="14" height="72" rx="2" className="auralis-fig-bar-rust" />
        <rect x="326" y="152" width="14" height="30" rx="2" className="auralis-fig-bar-muted" />
        <rect x="348" y="116" width="14" height="66" rx="2" className="auralis-fig-bar-rust" />
        <rect x="370" y="156" width="14" height="26" rx="2" className="auralis-fig-bar-muted" />
        <rect x="392" y="124" width="14" height="58" rx="2" className="auralis-fig-bar-rust" />
        <line x1="276" y1="142" x2="412" y2="142" className="auralis-fig-threshold" />
        <text x="340" y="198" textAnchor="middle" className="auralis-fig-mono">
          Cut noise · Keep peaks
        </text>

        {/* Arrow 2 */}
        <line x1="422" y1="128" x2="458" y2="128" className="auralis-fig-arrow" />
        <polygon points="456,122 466,128 456,134" className="auralis-fig-arrowhead" />

        {/* Cleaned output box */}
        <rect x="470" y="38" width="190" height="180" rx="8" className="auralis-fig-panel" />
        <text x="484" y="60" className="auralis-fig-head">
          Target Speech
        </text>
        <text x="484" y="76" className="auralis-fig-badge-good">
          +4.43 dB SNR gain
        </text>
        <line x1="484" y1="140" x2="646" y2="140" className="auralis-fig-axis" />
        <path
          d="M 484 140 Q 496 106 508 140 Q 520 174 532 140 Q 544 106 556 140 Q 568 174 580 140 Q 592 106 604 140 Q 616 174 628 140 Q 637 124 646 140"
          className="auralis-fig-stroke-good"
        />
        <text x="565" y="202" textAnchor="middle" className="auralis-fig-mono">
          Harmonic voice intact
        </text>
      </>
    ),
  },

  '03-sound-to-words': {
    plateLabel: 'Plate 03 · Why Average WER Hides Critical Errors',
    title: 'Two transcripts both score 10% WER while critical-entity error jumps from 0% to 100%',
    caption:
      'Word Error Rate weights every word equally. Missing a filler word and corrupting a medicine name both count as 1 error in 10 words (10% WER), yet entity error leaps from 0% to 100%.',
    render: () => (
      <>
        {/* Top row: Benign filler miss */}
        <rect x="20" y="34" width="640" height="84" rx="8" className="auralis-fig-panel" />
        <text x="36" y="56" className="auralis-fig-head">
          Transcript A · Filler word dropped
        </text>
        <text x="36" y="80" className="auralis-fig-mono">
          "Give [the → —] patient 5 mg warfarin before evening discharge"
        </text>
        <rect x="442" y="46" width="92" height="24" rx="4" className="auralis-fig-pill" />
        <text x="488" y="62" textAnchor="middle" className="auralis-fig-mono">
          WER: 10%
        </text>
        <rect x="542" y="46" width="106" height="24" rx="4" className="auralis-fig-pill-good" />
        <text x="595" y="62" textAnchor="middle" className="auralis-fig-badge-good">
          Entity err: 0%
        </text>
        <text x="36" y="104" className="auralis-fig-sub">
          Key drug name and dosage stay intact despite 10% word error.
        </text>

        {/* Bottom row: Critical entity miss */}
        <rect x="20" y="134" width="640" height="88" rx="8" className="auralis-fig-panel-alert" />
        <text x="36" y="156" className="auralis-fig-head">
          Transcript B · Critical entity corrupted
        </text>
        <text x="36" y="180" className="auralis-fig-mono">
          "Give the patient 5 mg [warfarin → war friend] before evening discharge"
        </text>
        <rect x="442" y="146" width="92" height="24" rx="4" className="auralis-fig-pill" />
        <text x="488" y="162" textAnchor="middle" className="auralis-fig-mono">
          WER: 10%
        </text>
        <rect x="542" y="146" width="106" height="24" rx="4" className="auralis-fig-pill-alert" />
        <text x="595" y="162" textAnchor="middle" className="auralis-fig-badge-alert">
          Entity err: 100%
        </text>
        <text x="36" y="206" className="auralis-fig-sub">
          Identical 10% WER score masks a complete clinical-entity failure.
        </text>
      </>
    ),
  },

  '04-meaning-and-turn-taking': {
    plateLabel: 'Plate 04 · Fixed Silence Timer vs Semantic Turn Detection',
    title: 'A 300 ms fixed silence timer causes 48.5% false cutoffs versus 7.0% with semantic turn detection',
    caption:
      'Humans pause mid-sentence to think. A blind 300 ms silence timer interrupts 48.5% of hesitant turns, whereas reading wording and pitch together lowers false cutoffs to 7.0%.',
    render: () => (
      <>
        {/* Timeline header */}
        <rect x="20" y="30" width="640" height="62" rx="8" className="auralis-fig-panel" />
        <text x="36" y="50" className="auralis-fig-head">
          Speaker Utterance with Natural Thinking Pause
        </text>
        <rect x="36" y="58" width="200" height="22" rx="4" className="auralis-fig-bar-accent" />
        <text x="136" y="73" textAnchor="middle" className="auralis-fig-bar-text">
          "I want to move my flight to…"
        </text>
        <rect x="242" y="58" width="136" height="22" rx="4" className="auralis-fig-pill-alert" />
        <text x="310" y="73" textAnchor="middle" className="auralis-fig-badge-alert">
          420 ms thinking pause
        </text>
        <rect x="384" y="58" width="150" height="22" rx="4" className="auralis-fig-bar-accent" />
        <text x="459" y="73" textAnchor="middle" className="auralis-fig-bar-text">
          "…Thursday morning."
        </text>

        {/* Bar comparison */}
        <rect x="20" y="106" width="640" height="118" rx="8" className="auralis-fig-panel" />
        <text x="36" y="130" className="auralis-fig-head">
          False Cutoff Rate on Natural Pauses
        </text>

        {/* Row 1: Fixed 300 ms */}
        <text x="36" y="158" className="auralis-fig-mono">
          Fixed 300 ms timer
        </text>
        <rect x="210" y="144" width="360" height="20" rx="4" className="auralis-fig-track" />
        <rect x="210" y="144" width="291" height="20" rx="4" className="auralis-fig-bar-alert" />
        <text x="580" y="159" className="auralis-fig-badge-alert">
          48.5% cutoffs
        </text>

        {/* Row 2: Semantic detector */}
        <text x="36" y="196" className="auralis-fig-mono">
          Semantic turn model
        </text>
        <rect x="210" y="182" width="360" height="20" rx="4" className="auralis-fig-track" />
        <rect x="210" y="182" width="42" height="20" rx="4" className="auralis-fig-bar-good" />
        <text x="262" y="197" className="auralis-fig-badge-good">
          7.0% cutoffs (waits for grammar + pitch)
        </text>
      </>
    ),
  },

  '05-creating-controllable-speech': {
    plateLabel: 'Plate 05 · Speech Token Rate & Context Budget',
    title: '75 Hz codec emits 36,000 tokens per minute versus 6,000 at 12.5 Hz (6x shorter context)',
    caption:
      'Every extra codec frame multiplies the memory work an attention layer must carry. Dropping frame rate from 75 Hz to 12.5 Hz shrinks a one-minute sequence 6x from 36,000 to 6,000 tokens.',
    render: () => (
      <>
        <rect x="20" y="34" width="640" height="190" rx="8" className="auralis-fig-panel" />
        <text x="36" y="58" className="auralis-fig-head">
          One Minute of Audio (8 Codebooks) · Sequence Length Budget
        </text>

        {/* 75 Hz bar */}
        <text x="36" y="94" className="auralis-fig-mono">
          75 Hz Codec
        </text>
        <rect x="150" y="78" width="480" height="26" rx="4" className="auralis-fig-bar-alert" />
        <text x="390" y="95" textAnchor="middle" className="auralis-fig-bar-text">
          36,000 tokens / min · Heavy attention memory
        </text>

        {/* 12.5 Hz bar */}
        <text x="36" y="148" className="auralis-fig-mono">
          12.5 Hz Codec
        </text>
        <rect x="150" y="132" width="480" height="26" rx="4" className="auralis-fig-track" />
        <rect x="150" y="132" width="80" height="26" rx="4" className="auralis-fig-bar-good" />
        <text x="242" y="149" className="auralis-fig-badge-good">
          6,000 tokens / min · 6× shorter context
        </text>

        {/* Bracket annotation */}
        <line x1="230" y1="168" x2="630" y2="168" className="auralis-fig-guide" />
        <line x1="230" y1="162" x2="230" y2="174" className="auralis-fig-guide" />
        <line x1="630" y1="162" x2="630" y2="174" className="auralis-fig-guide" />
        <text x="430" y="192" textAnchor="middle" className="auralis-fig-sub">
          83.3% fewer tokens per minute → lower waiting time and lower compute per turn
        </text>
      </>
    ),
  },

  '06-speakers-and-clinical-health': {
    plateLabel: 'Plate 06 · Pooled Average vs Disaggregated Speaker Parity',
    title: 'A 6.5% pooled WER average hides 23.3% atypical-speech error, 6.7x worse than standard speech',
    caption:
      'Because standard adult voices dominate test sets, a 6.5% pooled headline looks calm while hiding a 23.3% error rate on atypical and clinical speech — 6.7x higher than the 3.5% standard baseline.',
    render: () => (
      <>
        <rect x="20" y="34" width="640" height="190" rx="8" className="auralis-fig-panel" />
        <text x="36" y="58" className="auralis-fig-head">
          Word Error Rate (WER) · Pooled Headline vs Speaker Subgroups
        </text>

        {/* Pooled average */}
        <text x="36" y="96" className="auralis-fig-mono">
          Pooled Average
        </text>
        <rect x="190" y="82" width="380" height="20" rx="4" className="auralis-fig-track" />
        <rect x="190" y="82" width="99" height="20" rx="4" className="auralis-fig-bar-muted" />
        <text x="300" y="97" className="auralis-fig-mono">
          6.5% (hides subgroup gap)
        </text>

        {/* Standard speech */}
        <text x="36" y="138" className="auralis-fig-mono">
          Standard Speech
        </text>
        <rect x="190" y="124" width="380" height="20" rx="4" className="auralis-fig-track" />
        <rect x="190" y="124" width="53" height="20" rx="4" className="auralis-fig-bar-good" />
        <text x="254" y="139" className="auralis-fig-badge-good">
          3.5% baseline
        </text>

        {/* Atypical speech */}
        <text x="36" y="180" className="auralis-fig-mono">
          Atypical Speech
        </text>
        <rect x="190" y="166" width="380" height="20" rx="4" className="auralis-fig-track" />
        <rect x="190" y="166" width="354" height="20" rx="4" className="auralis-fig-bar-alert" />
        <text x="580" y="181" className="auralis-fig-badge-alert">
          23.3% (6.7×)
        </text>

        <text x="36" y="210" className="auralis-fig-sub">
          Always report worst-group ratio alongside pooled accuracy before clinical use.
        </text>
      </>
    ),
  },

  '07-multilingual-accents-data': {
    plateLabel: 'Plate 07 · Confidence Filtering Erases Regional Accents',
    title: 'Raising filter threshold from 0.50 to 0.90 lifts accuracy to 98.7% while slashing regional accent share from 28.7% to 2.6%',
    caption:
      'Strict confidence filters throw away unfamiliar accents first. Moving the cutoff from 0.50 to 0.90 raises label cleanliness to 98.7%, but collapses regional accent share from 28.7% down to 2.6%.',
    render: () => (
      <>
        {/* Left: 0.50 threshold */}
        <rect x="20" y="34" width="290" height="190" rx="8" className="auralis-fig-panel" />
        <text x="36" y="56" className="auralis-fig-head">
          Filter Cutoff · 0.50
        </text>
        <text x="36" y="74" className="auralis-fig-sub">
          Broader accent coverage kept
        </text>
        <text x="36" y="112" className="auralis-fig-mono">
          Label Accuracy
        </text>
        <rect x="36" y="118" width="246" height="16" rx="4" className="auralis-fig-track" />
        <rect x="36" y="118" width="212" height="16" rx="4" className="auralis-fig-bar-muted" />
        <text x="36" y="164" className="auralis-fig-mono">
          Regional Accent Share: 28.7%
        </text>
        <rect x="36" y="170" width="246" height="16" rx="4" className="auralis-fig-track" />
        <rect x="36" y="170" width="144" height="16" rx="4" className="auralis-fig-bar-good" />

        {/* Center arrow */}
        <line x1="316" y1="128" x2="354" y2="128" className="auralis-fig-arrow" />
        <polygon points="352,122 364,128 352,134" className="auralis-fig-arrowhead" />
        <text x="340" y="112" textAnchor="middle" className="auralis-fig-mono">
          0.50 → 0.90
        </text>

        {/* Right: 0.90 threshold */}
        <rect x="370" y="34" width="290" height="190" rx="8" className="auralis-fig-panel-alert" />
        <text x="386" y="56" className="auralis-fig-head">
          Filter Cutoff · 0.90
        </text>
        <text x="386" y="74" className="auralis-fig-sub">
          High label purity, regional voices erased
        </text>
        <text x="386" y="112" className="auralis-fig-mono">
          Label Accuracy: 98.7%
        </text>
        <rect x="386" y="118" width="246" height="16" rx="4" className="auralis-fig-track" />
        <rect x="386" y="118" width="242" height="16" rx="4" className="auralis-fig-bar-good" />
        <text x="386" y="164" className="auralis-fig-badge-alert">
          Regional Accent Share: 2.6%
        </text>
        <rect x="386" y="170" width="246" height="16" rx="4" className="auralis-fig-track" />
        <rect x="386" y="170" width="14" height="16" rx="4" className="auralis-fig-bar-alert" />
      </>
    ),
  },

  '08-evidence-safety-deployment': {
    plateLabel: 'Plate 08 · Clean Benchmark vs 8 kHz Phone-Codec Shift',
    title: 'Clean 1.15% EER collapses under an 8 kHz phone-codec shift to 4.6% FAR and 8.3% FRR',
    caption:
      'A threshold tuned on studio audio breaks on narrowband 8 kHz phone calls: false accepts jump to 4.6% and false rejects climb to 8.3% unless thresholds are calibrated per channel.',
    render: () => (
      <>
        {/* Clean studio box */}
        <rect x="20" y="34" width="278" height="190" rx="8" className="auralis-fig-panel" />
        <text x="36" y="56" className="auralis-fig-head">
          Clean Studio Audio
        </text>
        <text x="36" y="74" className="auralis-fig-sub">
          16 kHz PCM · Calibrated benchmark
        </text>
        <text x="159" y="138" textAnchor="middle" className="auralis-fig-kpi-good">
          1.15% EER
        </text>
        <text x="159" y="164" textAnchor="middle" className="auralis-fig-mono">
          Balanced low error on clean speech
        </text>

        {/* Channel shift arrow */}
        <line x1="304" y1="128" x2="366" y2="128" className="auralis-fig-arrow" />
        <polygon points="364,122 376,128 364,134" className="auralis-fig-arrowhead" />
        <text x="340" y="112" textAnchor="middle" className="auralis-fig-mono">
          8 kHz codec
        </text>

        {/* Telephony shift box */}
        <rect x="382" y="34" width="278" height="190" rx="8" className="auralis-fig-panel-alert" />
        <text x="398" y="56" className="auralis-fig-head">
          8 kHz Phone-Codec Shift
        </text>
        <text x="398" y="74" className="auralis-fig-sub">
          Uncalibrated clean threshold breaks
        </text>

        <text x="398" y="114" className="auralis-fig-mono">
          False Accept Rate (FAR)
        </text>
        <rect x="398" y="122" width="236" height="18" rx="4" className="auralis-fig-track" />
        <rect x="398" y="122" width="108" height="18" rx="4" className="auralis-fig-bar-rust" />
        <text x="514" y="136" className="auralis-fig-badge-alert">
          4.6% FAR
        </text>

        <text x="398" y="168" className="auralis-fig-mono">
          False Reject Rate (FRR)
        </text>
        <rect x="398" y="176" width="236" height="18" rx="4" className="auralis-fig-track" />
        <rect x="398" y="176" width="196" height="18" rx="4" className="auralis-fig-bar-alert" />
        <text x="602" y="190" className="auralis-fig-badge-alert">
          8.3%
        </text>
      </>
    ),
  },
};

export function ConceptIllustration({ slug }: ConceptIllustrationProps) {
  const spec = ILLUSTRATIONS[slug] ?? ILLUSTRATIONS['01-sound-bodies-rooms'];
  const titleId = `concept-illustration-title-${slug}`;

  return (
    <figure className="auralis-concept-figure">
      <div className="auralis-concept-figure-head">
        <span className="auralis-section-label">{spec.plateLabel}</span>
        <span className="auralis-mono">Deterministic Zero-GPU Lab Visual</span>
      </div>
      <svg
        className="auralis-concept-svg"
        viewBox="0 0 680 242"
        role="img"
        aria-labelledby={titleId}
        data-concept-illustration={slug}
      >
        <title id={titleId}>{spec.title}</title>
        <rect x="0" y="0" width="680" height="242" rx="10" className="auralis-fig-canvas" />
        {spec.render()}
      </svg>
      <figcaption className="auralis-concept-caption">{spec.caption}</figcaption>
    </figure>
  );
}
