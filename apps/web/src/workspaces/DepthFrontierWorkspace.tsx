import { useEffect, useMemo, useState } from 'react';
import {
  Badge,
  BoundaryNote,
  Button,
  ProvenanceLine,
  StatStrip,
  StatusTag,
} from '@mehtama1234/signal-desk-ui';
import { auralisApi } from '../lib/api';
import type {
  D3PaperItem,
  D3PapersData,
  EcosystemFrontierData,
  StressWavResponse,
} from '../lib/types';

type FrontierSubView = 'papers' | 'stress' | 'ecosystem';
type ShootoutScenarioId = 'pause-bargein' | 'drug-8khz' | 'accent-cafe';

export interface DepthFrontierWorkspaceProps {
  onSelectChapter: (slug: string) => void;
  onOpenTraceability: (target?: string) => void;
}

interface ArchVerdict {
  archId: string;
  archName: string;
  pipeline: string;
  verdict: 'wins' | 'mixed' | 'fails';
  verdictLabel: string;
  mechanism: string;
  labAnchor: string;
  labTarget: string;
}

interface ShootoutScenario {
  id: ShootoutScenarioId;
  title: string;
  promptPicture: string;
  stressProfile: {
    reverb_rt60_s: number;
    packet_loss_pct: number;
    noise_snr_db: number;
    phone_codec: boolean;
  };
  verdicts: ArchVerdict[];
}

const SHOOTOUT_SCENARIOS: readonly ShootoutScenario[] = [
  {
    id: 'pause-bargein',
    title: 'Mid-Thought Pause + Barge-In',
    promptPicture:
      'Caller pauses 450 ms mid-sentence to recall a confirmation code, then cuts in while the assistant starts speaking.',
    stressProfile: {
      reverb_rt60_s: 0.4,
      packet_loss_pct: 6,
      noise_snr_db: 9,
      phone_codec: false,
    },
    verdicts: [
      {
        archId: 'cascaded-voice-agent',
        archName: 'Cascaded (STT → LLM → TTS)',
        pipeline: 'VAD → ASR → Text LLM → Streaming TTS',
        verdict: 'fails',
        verdictLabel: 'Fails Turn Timing',
        mechanism:
          'A fixed 300 ms silence timer cuts off 48.5% of mid-thought pauses (Lab 04), and queued TTS buffers lag behind barge-in interrupts.',
        labAnchor: 'Lab 04 · 48.5% vs 7.0% false cutoffs',
        labTarget: 'mml/04-meaning-and-turn-taking.json',
      },
      {
        archId: 'hybrid-audio-adapter',
        archName: 'Hybrid Audio-Adapter',
        pipeline: 'Audio Encoder → Adapter → LLM + Semantic EOT → TTS',
        verdict: 'mixed',
        verdictLabel: 'Holds Pause, Slower Barge-In',
        mechanism:
          'Semantic turn detection cuts false interruptions from 48.5% to 7.0% at 310 ms lag (Lab 04), though separate TTS playback still requires explicit buffer flush.',
        labAnchor: 'Lab 04 · 7.0% false cuts at 310 ms lag',
        labTarget: 'mml/04-meaning-and-turn-taking.json',
      },
      {
        archId: 'native-full-duplex-s2s',
        archName: 'Native Full-Duplex S2S',
        pipeline: '12.5 Hz Dual-Stream Codec → Joint Speech LM → Codec Out',
        verdict: 'wins',
        verdictLabel: 'Wins Duplex Yield',
        mechanism:
          'Joint listen/speak streams at 12.5 Hz (6,000 vs 36,000 tokens/min at 75 Hz, Lab 05) hear backchannels and yield immediately without waiting for ASR finalization.',
        labAnchor: 'Lab 04 + Lab 05 · 6× token cut at 12.5 Hz',
        labTarget: 'mml/05-creating-controllable-speech.json',
      },
    ],
  },
  {
    id: 'drug-8khz',
    title: 'Rare Drug Name on 8 kHz Phone Line',
    promptPicture:
      'Patient reads a rare prescription name and dosage over a narrowband 8 kHz G.711 phone call while verification checks run.',
    stressProfile: {
      reverb_rt60_s: 0.3,
      packet_loss_pct: 8,
      noise_snr_db: 6,
      phone_codec: true,
    },
    verdicts: [
      {
        archId: 'cascaded-voice-agent',
        archName: 'Cascaded (STT → LLM → TTS)',
        pipeline: 'Telephony ASR + Entity Lock → Text LLM → TTS',
        verdict: 'wins',
        verdictLabel: 'Wins Entity Control',
        mechanism:
          'Explicit lexicon biasing and entity-lock verification guard drug names and doses where 10.0% WER can hide 100.0% critical-entity error (Lab 03); channel-calibrated thresholds counter 8 kHz drift (Lab 08).',
        labAnchor: 'Lab 03 (0% vs 100% entity error) + Lab 08',
        labTarget: 'mml/03-sound-to-words.json',
      },
      {
        archId: 'hybrid-audio-adapter',
        archName: 'Hybrid Audio-Adapter',
        pipeline: 'Audio Encoder → Adapter → Text-Grounded LLM',
        verdict: 'mixed',
        verdictLabel: 'Needs Channel Calibration',
        mechanism:
          'Retains text tool-calling for dosage checks, but 8 kHz codec shift strips frequencies above 4 kHz and pushes uncalibrated spoof/verification detectors from 1.15% clean EER to 4.6% FAR / 8.3% FRR (Lab 08).',
        labAnchor: 'Lab 08 · 1.15% EER → 4.6% FAR / 8.3% FRR',
        labTarget: 'mml/08-evidence-safety-deployment.json',
      },
      {
        archId: 'native-full-duplex-s2s',
        archName: 'Native Full-Duplex S2S',
        pipeline: 'Neural Audio Codec → End-to-End Speech LM',
        verdict: 'fails',
        verdictLabel: 'High Hallucination Risk',
        mechanism:
          'End-to-end audio tokens lack deterministic lexicon biasing for rare drug spellings, and 8 kHz narrowband input degrades fine consonant cues needed for exact dosage recall (Lab 03 + Lab 08).',
        labAnchor: 'Lab 03 + Lab 08 · narrowband entity risk',
        labTarget: 'mml/08-evidence-safety-deployment.json',
      },
    ],
  },
  {
    id: 'accent-cafe',
    title: 'Accented Code-Switching + Background Café',
    promptPicture:
      'Bilingual speaker switches languages mid-utterance in a 3 dB café with 0.9 s room reflections and regional accent.',
    stressProfile: {
      reverb_rt60_s: 0.9,
      packet_loss_pct: 10,
      noise_snr_db: 3,
      phone_codec: false,
    },
    verdicts: [
      {
        archId: 'cascaded-voice-agent',
        archName: 'Cascaded (STT → LLM → TTS)',
        pipeline: 'Single-Lang ASR → Text LLM → TTS',
        verdict: 'fails',
        verdictLabel: 'Drops Accent & Switches',
        mechanism:
          'Confidence-filtered self-training at 0.90 cuts regional-accent share from 28.7% to 2.6% (Lab 07), and noisy ASR errors lock in before the LLM ever sees the audio.',
        labAnchor: 'Lab 07 · 28.7% → 2.6% accent share',
        labTarget: 'mml/07-multilingual-accents-data.json',
      },
      {
        archId: 'hybrid-audio-adapter',
        archName: 'Hybrid Audio-Adapter',
        pipeline: 'Front-End DSP + Multilingual Encoder → Adapter → LLM',
        verdict: 'wins',
        verdictLabel: 'Wins Multilingual Context',
        mechanism:
          'Continuous acoustic representations pass accent and code-switch cues directly to the multilingual LLM, while stratified data quotas keep regional-accent coverage intact (Lab 07).',
        labAnchor: 'Lab 07 · Stratified quota parity',
        labTarget: 'mml/07-multilingual-accents-data.json',
      },
      {
        archId: 'native-full-duplex-s2s',
        archName: 'Native Full-Duplex S2S',
        pipeline: 'Low-Rate Codec → Speech LM → Audio Out',
        verdict: 'mixed',
        verdictLabel: 'Sensitive to Reverb & Noise',
        mechanism:
          'Preserves prosody and quick turns, but heavy café reverb and 3 dB noise corrupt low-bitrate 12.5 Hz codec tokens unless paired with front-end denoising (Lab 02 + Lab 05).',
        labAnchor: 'Lab 02 + Lab 05 · Front-end noise limit',
        labTarget: 'mml/02-listening-through-noise.json',
      },
    ],
  },
];

const PAGE_SIZE = 24;

export function DepthFrontierWorkspace({
  onSelectChapter,
  onOpenTraceability,
}: DepthFrontierWorkspaceProps) {
  const [subView, setSubView] = useState<FrontierSubView>('papers');
  const [d3Data, setD3Data] = useState<D3PapersData | null>(null);
  const [ecoData, setEcoData] = useState<EcosystemFrontierData | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);

  // Sub-view 1: 469 D3 Paper Explorer state
  const [paperSearch, setPaperSearch] = useState('');
  const [selectedTheme, setSelectedTheme] = useState<string>('all');
  const [pageIndex, setPageIndex] = useState(0);
  const [expandedPaperId, setExpandedPaperId] = useState<string | null>(null);

  // Sub-view 2: Adversarial Stress Lab & Shootout state
  const [reverbRt60, setReverbRt60] = useState(0.6);
  const [packetLossPct, setPacketLossPct] = useState(10);
  const [noiseSnrDb, setNoiseSnrDb] = useState(3);
  const [phoneCodec, setPhoneCodec] = useState(false);
  const [stressBusy, setStressBusy] = useState(false);
  const [stressError, setStressError] = useState<string | null>(null);
  const [stressResult, setStressResult] = useState<StressWavResponse | null>(null);
  const [selectedScenarioId, setSelectedScenarioId] =
    useState<ShootoutScenarioId>('pause-bargein');

  // Sub-view 3: Ecosystem & arXiv state
  const [repoSearch, setRepoSearch] = useState('');
  const [repoTheme, setRepoTheme] = useState<string>('all');
  const [selectedArxivId, setSelectedArxivId] = useState<string>('speech-llm-and-dialogue');

  useEffect(() => {
    let cancelled = false;
    Promise.all([
      import('../data/d3-papers.json'),
      import('../data/ecosystem-frontier.json'),
    ])
      .then(([d3Mod, ecoMod]) => {
        if (!cancelled) {
          setD3Data((d3Mod.default ?? d3Mod) as D3PapersData);
          setEcoData((ecoMod.default ?? ecoMod) as EcosystemFrontierData);
        }
      })
      .catch((err) => {
        if (!cancelled) {
          setLoadError(
            err instanceof Error ? err.message : 'Unable to load Frontier & D3 datasets.'
          );
        }
      });
    return () => {
      cancelled = true;
    };
  }, []);

  // Filtered D3 papers
  const filteredPapers = useMemo<D3PaperItem[]>(() => {
    if (!d3Data) return [];
    const q = paperSearch.trim().toLowerCase();
    return d3Data.papers.filter((p) => {
      if (selectedTheme !== 'all' && p.theme_id !== selectedTheme) return false;
      if (!q) return true;
      return (
        p.title.toLowerCase().includes(q) ||
        p.paper_id.toLowerCase().includes(q) ||
        p.theme_name.toLowerCase().includes(q) ||
        p.subtheme_name.toLowerCase().includes(q) ||
        p.problem.toLowerCase().includes(q) ||
        p.method.toLowerCase().includes(q) ||
        p.findings.toLowerCase().includes(q)
      );
    });
  }, [d3Data, paperSearch, selectedTheme]);

  const totalPages = Math.max(1, Math.ceil(filteredPapers.length / PAGE_SIZE));
  const safePage = Math.min(pageIndex, totalPages - 1);
  const pagePapers = useMemo(
    () => filteredPapers.slice(safePage * PAGE_SIZE, (safePage + 1) * PAGE_SIZE),
    [filteredPapers, safePage]
  );

  useEffect(() => {
    setPageIndex(0);
  }, [paperSearch, selectedTheme]);

  // Filtered GitHub repos
  const filteredRepos = useMemo(() => {
    if (!ecoData) return [];
    const q = repoSearch.trim().toLowerCase();
    return ecoData.github.repos.filter((r) => {
      if (repoTheme !== 'all' && r.theme_id !== repoTheme) return false;
      if (!q) return true;
      return (
        r.repo.toLowerCase().includes(q) ||
        r.role.toLowerCase().includes(q) ||
        r.theme_name.toLowerCase().includes(q) ||
        r.license.toLowerCase().includes(q)
      );
    });
  }, [ecoData, repoSearch, repoTheme]);

  const repoThemes = useMemo(() => {
    if (!ecoData) return [];
    const map = new Map<string, string>();
    for (const r of ecoData.github.repos) {
      if (r.theme_id) map.set(r.theme_id, r.theme_name);
    }
    return Array.from(map.entries());
  }, [ecoData]);

  const arxivTopicSlices = useMemo(() => {
    if (!ecoData) return [];
    return ecoData.arxiv.slices.filter((s) => s.id !== 'all-speech-audio');
  }, [ecoData]);

  const arxivAllSlice = useMemo(() => {
    if (!ecoData) return null;
    return ecoData.arxiv.slices.find((s) => s.id === 'all-speech-audio') ?? null;
  }, [ecoData]);

  const activeArxivSlice = useMemo(() => {
    return (
      arxivTopicSlices.find((s) => s.id === selectedArxivId) ??
      arxivTopicSlices[0] ??
      null
    );
  }, [arxivTopicSlices, selectedArxivId]);

  const activeScenario = useMemo(
    () =>
      SHOOTOUT_SCENARIOS.find((s) => s.id === selectedScenarioId) ??
      SHOOTOUT_SCENARIOS[0],
    [selectedScenarioId]
  );

  const handleRunStress = async (override?: {
    reverb_rt60_s: number;
    packet_loss_pct: number;
    noise_snr_db: number;
    phone_codec: boolean;
  }) => {
    setStressBusy(true);
    setStressError(null);
    const params = override ?? {
      reverb_rt60_s: reverbRt60,
      packet_loss_pct: packetLossPct,
      noise_snr_db: noiseSnrDb,
      phone_codec: phoneCodec,
    };
    try {
      const res = await auralisApi.stressHearWav({
        use_sample: true,
        sample_kind: 'speech_cadence',
        ...params,
      });
      setStressResult(res);
    } catch (err) {
      setStressError(
        err instanceof Error ? err.message : 'Unable to run adversarial audio stress.'
      );
    } finally {
      setStressBusy(false);
    }
  };

  if (loadError) {
    return (
      <div className="auralis-workspace" data-frontier-workspace="true">
        <BoundaryNote>
          <strong>Unable to load Frontier &amp; D3 datasets:</strong> {loadError}
        </BoundaryNote>
      </div>
    );
  }

  if (!d3Data || !ecoData) {
    return (
      <div className="auralis-workspace" data-frontier-workspace="true">
        <div className="auralis-panel">
          <p className="auralis-muted">
            Loading 469 full-read D3 paper records and pinned ecosystem frontier data…
          </p>
        </div>
      </div>
    );
  }

  const maxArxivCount = Math.max(
    1,
    ...arxivTopicSlices.flatMap((s) => [
      s.counts['2024'] ?? 0,
      s.counts['2025'] ?? 0,
      s.counts['2026'] ?? 0,
    ])
  );

  return (
    <div className="auralis-workspace" data-frontier-workspace="true">
      <div className="auralis-workspace-header">
        <div>
          <h2 className="auralis-workspace-title">
            Frontier &amp; {d3Data.d3_count} D3 Corpus
          </h2>
          <p className="auralis-workspace-desc">
            Inspect all {d3Data.d3_count} full-read Interspeech 2025 D3 papers, break real
            16-bit WAV audio under room reverb, packet loss, and 8 kHz phone codecs, and
            track open-weight GitHub repositories alongside 2024–2026 arXiv velocity.
          </p>
        </div>
        <div className="auralis-button-row">
          <Button variant="secondary" size="sm" onClick={() => onOpenTraceability()}>
            ? Why-Ladders &amp; Evidence
          </Button>
        </div>
      </div>

      <StatStrip
        label="Verified Frontier and D3 corpus counts"
        items={[
          {
            label: 'Full-Read D3 Papers',
            value: String(d3Data.d3_count),
            tag: (
              <StatusTag kind="public">
                of {d3Data.total_corpus_records.toLocaleString()} total
              </StatusTag>
            ),
          },
          {
            label: 'Open-Weight Repos',
            value: String(ecoData.github.repo_count),
            tag: (
              <StatusTag kind="public">
                {ecoData.github.total_stars.toLocaleString()} stars
              </StatusTag>
            ),
          },
          {
            label: 'arXiv Velocity Tracks',
            value: String(ecoData.arxiv.slice_count),
            tag: <StatusTag kind="reading">2024–2026</StatusTag>,
          },
          {
            label: 'Architecture Shootout',
            value: '3',
            tag: <StatusTag kind="reading">Cascaded · Hybrid · S2S</StatusTag>,
          },
        ]}
      />

      <BoundaryNote>
        <strong>Evidence Boundary:</strong> {d3Data.claim_boundary}{' '}
        {ecoData.claim_boundaries.github}
      </BoundaryNote>

      <div className="auralis-frontier-provenance-stack">
        <ProvenanceLine
          repo={d3Data.source_path}
          commit={`sha256:${d3Data.source_sha256.slice(0, 12)}`}
          date={`${d3Data.d3_count} D3 full-read papers`}
        />
        <ProvenanceLine
          repo={ecoData.sources.github.path}
          commit={`sha256:${ecoData.sources.github.sha256.slice(0, 12)}`}
          date={`${ecoData.github.repo_count} open-weight repos · ${ecoData.github.captured_at.slice(0, 10)}`}
        />
        <ProvenanceLine
          repo={ecoData.sources.arxiv.path}
          commit={`sha256:${ecoData.sources.arxiv.sha256.slice(0, 12)}`}
          date={`${ecoData.arxiv.slice_count} arXiv tracks · ${ecoData.arxiv.captured_at.slice(0, 10)}`}
        />
      </div>

      {/* 3 Sub-View Switcher */}
      <div
        className="auralis-sota-subview-bar"
        role="tablist"
        aria-label="Frontier and D3 sub-views"
      >
        <button
          type="button"
          role="tab"
          aria-selected={subView === 'papers'}
          data-frontier-subview="papers"
          className={`auralis-sota-subview-btn${subView === 'papers' ? ' is-active' : ''}`}
          onClick={() => setSubView('papers')}
        >
          1. {d3Data.d3_count} D3 Paper Explorer
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={subView === 'stress'}
          data-frontier-subview="stress"
          className={`auralis-sota-subview-btn${subView === 'stress' ? ' is-active' : ''}`}
          onClick={() => setSubView('stress')}
        >
          2. Adversarial Stress Lab &amp; 3-Architecture Shootout
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={subView === 'ecosystem'}
          data-frontier-subview="ecosystem"
          className={`auralis-sota-subview-btn${subView === 'ecosystem' ? ' is-active' : ''}`}
          onClick={() => setSubView('ecosystem')}
        >
          3. Open-Weight Ecosystem &amp; arXiv Velocity
        </button>
      </div>

      {/* ================================================================ */}
      {/* SUB-VIEW 1: 469 D3 PAPER EXPLORER                                */}
      {/* ================================================================ */}
      {subView === 'papers' ? (
        <section className="auralis-frontier-section" data-frontier-view="papers">
          <div className="auralis-panel">
            <div className="auralis-frontier-filter-row">
              <input
                type="search"
                role="searchbox"
                aria-label="Search 469 D3 papers"
                className="auralis-input auralis-frontier-search"
                placeholder="Search title, paper ID, method, dataset, or finding across 469 D3 papers…"
                value={paperSearch}
                onChange={(e) => setPaperSearch(e.target.value)}
              />
              <Badge kind="count">
                {filteredPapers.length} / {d3Data.d3_count} papers
              </Badge>
              {paperSearch || selectedTheme !== 'all' ? (
                <Button
                  variant="quiet"
                  size="sm"
                  onClick={() => {
                    setPaperSearch('');
                    setSelectedTheme('all');
                  }}
                >
                  Reset Filters
                </Button>
              ) : null}
            </div>

            <div className="auralis-frontier-pill-row" role="group" aria-label="Filter D3 papers by theme">
              <button
                type="button"
                className={`auralis-frontier-pill${selectedTheme === 'all' ? ' is-active' : ''}`}
                onClick={() => setSelectedTheme('all')}
              >
                All Themes ({d3Data.d3_count})
              </button>
              {d3Data.themes_summary.map((t) => (
                <button
                  key={t.theme_id}
                  type="button"
                  data-d3-theme-pill={t.theme_id}
                  className={`auralis-frontier-pill${selectedTheme === t.theme_id ? ' is-active' : ''}`}
                  onClick={() => setSelectedTheme(t.theme_id)}
                >
                  {t.theme_name} ({t.count})
                </button>
              ))}
            </div>
          </div>

          <div className="auralis-frontier-paper-list">
            {pagePapers.length === 0 ? (
              <div className="auralis-panel">
                <p className="auralis-muted">No D3 papers match the current filter.</p>
              </div>
            ) : (
              pagePapers.map((p) => {
                const isExpanded = expandedPaperId === p.paper_id;
                return (
                  <article
                    key={p.paper_id}
                    className={`auralis-frontier-paper-card${isExpanded ? ' is-expanded' : ''}`}
                    data-d3-paper={p.paper_id}
                  >
                    <button
                      type="button"
                      className="auralis-frontier-paper-head"
                      aria-expanded={isExpanded}
                      onClick={() =>
                        setExpandedPaperId(isExpanded ? null : p.paper_id)
                      }
                    >
                      <div className="auralis-frontier-paper-meta">
                        <span className="auralis-mono auralis-frontier-paper-id">
                          {p.paper_id}
                        </span>
                        <Badge kind="count">{p.theme_name}</Badge>
                        {p.subtheme_name ? (
                          <span className="auralis-frontier-subtheme">{p.subtheme_name}</span>
                        ) : null}
                        {p.page_count ? (
                          <span className="auralis-frontier-pages">{p.page_count} pp</span>
                        ) : null}
                      </div>
                      <h3 className="auralis-frontier-paper-title">{p.title}</h3>
                      {!isExpanded && p.problem ? (
                        <p className="auralis-frontier-paper-preview">{p.problem}</p>
                      ) : null}
                    </button>

                    {isExpanded ? (
                      <div className="auralis-frontier-paper-body">
                        <div className="auralis-frontier-detail-grid">
                          <div className="auralis-frontier-detail-box">
                            <span className="auralis-frontier-detail-label">Problem</span>
                            <p>{p.problem || 'Not stated in record.'}</p>
                          </div>
                          <div className="auralis-frontier-detail-box">
                            <span className="auralis-frontier-detail-label">Why It Is Hard</span>
                            <p>{p.why_hard || 'Not stated in record.'}</p>
                          </div>
                          <div className="auralis-frontier-detail-box">
                            <span className="auralis-frontier-detail-label">Method &amp; Mechanism</span>
                            <p>{p.method || 'Not stated in record.'}</p>
                          </div>
                          <div className="auralis-frontier-detail-box">
                            <span className="auralis-frontier-detail-label">Reported Findings</span>
                            <p>{p.findings || 'Not stated in record.'}</p>
                          </div>
                        </div>

                        {p.limitations ? (
                          <div className="auralis-frontier-limit-box">
                            <span className="auralis-frontier-detail-label">
                              Limitations &amp; Boundary
                            </span>
                            <p>{p.limitations}</p>
                          </div>
                        ) : null}

                        <div className="auralis-frontier-paper-actions">
                          {p.chapter_slug ? (
                            <Button
                              variant="secondary"
                              size="sm"
                              onClick={() => onSelectChapter(p.chapter_slug)}
                            >
                              Open Theme Deep Survey
                            </Button>
                          ) : null}
                          <Button
                            variant="quiet"
                            size="sm"
                            onClick={() =>
                              onOpenTraceability(
                                p.chapter_slug ? `mml/${p.chapter_slug}.json` : undefined
                              )
                            }
                          >
                            Traceability Drawer
                          </Button>
                          {p.paper_url ? (
                            <a
                              className="auralis-frontier-ext-link"
                              href={p.paper_url}
                              target="_blank"
                              rel="noreferrer"
                            >
                              ISCA Archive ↗
                            </a>
                          ) : null}
                          {p.pdf_url ? (
                            <a
                              className="auralis-frontier-ext-link"
                              href={p.pdf_url}
                              target="_blank"
                              rel="noreferrer"
                            >
                              PDF ↗
                            </a>
                          ) : null}
                          {p.pdf_sha256 ? (
                            <span className="auralis-mono auralis-frontier-sha">
                              pdf_sha256:{p.pdf_sha256}
                            </span>
                          ) : null}
                        </div>
                      </div>
                    ) : null}
                  </article>
                );
              })
            )}
          </div>

          <div className="auralis-frontier-pagination">
            <Button
              variant="quiet"
              size="sm"
              disabled={safePage === 0}
              onClick={() => setPageIndex((i) => Math.max(0, i - 1))}
            >
              Previous
            </Button>
            <span className="auralis-mono auralis-frontier-page-label">
              Page {safePage + 1} of {totalPages} ({filteredPapers.length} papers)
            </span>
            <Button
              variant="quiet"
              size="sm"
              disabled={safePage + 1 >= totalPages}
              onClick={() => setPageIndex((i) => Math.min(totalPages - 1, i + 1))}
            >
              Next
            </Button>
          </div>
        </section>
      ) : null}

      {/* ================================================================ */}
      {/* SUB-VIEW 2: ADVERSARIAL STRESS LAB & 3-ARCHITECTURE SHOOTOUT     */}
      {/* ================================================================ */}
      {subView === 'stress' ? (
        <section className="auralis-frontier-section" data-frontier-view="stress">
          <div className="auralis-panel">
            <div className="auralis-panel-head">
              <div>
                <h3 className="auralis-panel-title">
                  Break-It-Yourself Real WAV Stress Lab
                </h3>
                <p className="auralis-muted">
                  Runs real 16-bit PCM comb-filter room reverb, 20 ms frame packet-loss
                  dropouts, broadband noise, and optional 8 kHz G.711 μ-law telephony
                  compression. Listen to clean vs stressed WAV side by side.
                </p>
              </div>
              <StatusTag kind="reading">Pure-DSP Real WAV</StatusTag>
            </div>

            <div className="auralis-frontier-stress-controls">
              <label className="auralis-frontier-slider">
                <span>
                  Room Reverb (RT60):{' '}
                  <strong className="auralis-mono">{reverbRt60.toFixed(1)} s</strong>
                </span>
                <input
                  type="range"
                  min={0.1}
                  max={1.5}
                  step={0.1}
                  value={reverbRt60}
                  onChange={(e) => setReverbRt60(Number(e.target.value))}
                />
              </label>

              <label className="auralis-frontier-slider">
                <span>
                  20 ms Packet Loss:{' '}
                  <strong className="auralis-mono">{packetLossPct}%</strong>
                </span>
                <input
                  type="range"
                  min={0}
                  max={20}
                  step={1}
                  value={packetLossPct}
                  onChange={(e) => setPacketLossPct(Number(e.target.value))}
                />
              </label>

              <label className="auralis-frontier-slider">
                <span>
                  Competing Noise SNR:{' '}
                  <strong className="auralis-mono">
                    {noiseSnrDb >= 0 ? `+${noiseSnrDb}` : noiseSnrDb} dB
                  </strong>
                </span>
                <input
                  type="range"
                  min={-6}
                  max={15}
                  step={1}
                  value={noiseSnrDb}
                  onChange={(e) => setNoiseSnrDb(Number(e.target.value))}
                />
              </label>

              <label className="auralis-frontier-switch">
                <input
                  type="checkbox"
                  checked={phoneCodec}
                  onChange={(e) => setPhoneCodec(e.target.checked)}
                />
                <span>Apply 8 kHz G.711 μ-law Phone Codec</span>
              </label>
            </div>

            <div className="auralis-button-row">
              <Button
                variant="primary"
                size="sm"
                disabled={stressBusy}
                onClick={() => void handleRunStress()}
              >
                {stressBusy ? 'Processing WAV…' : 'Run Adversarial Audio Stress'}
              </Button>
            </div>

            {stressError ? (
              <BoundaryNote>
                <strong>Stress Engine Error:</strong> {stressError}
              </BoundaryNote>
            ) : null}

            {stressResult ? (
              <div className="auralis-frontier-stress-result" data-stress-result="true">
                <div className="auralis-frontier-telemetry-strip">
                  <div className="auralis-frontier-telemetry-cell">
                    <span className="auralis-frontier-detail-label">Dropped 20 ms Frames</span>
                    <strong className="auralis-mono">
                      {stressResult.dropped_frames} / {stressResult.total_frames} (
                      {stressResult.packet_loss_pct}%)
                    </strong>
                  </div>
                  <div className="auralis-frontier-telemetry-cell">
                    <span className="auralis-frontier-detail-label">Measured Signal Drop</span>
                    <strong className="auralis-mono">
                      {stressResult.estimated_snr_drop_db.toFixed(1)} dB
                    </strong>
                  </div>
                  <div className="auralis-frontier-telemetry-cell">
                    <span className="auralis-frontier-detail-label">Room RT60</span>
                    <strong className="auralis-mono">
                      {stressResult.reverb_rt60_s.toFixed(2)} s
                    </strong>
                  </div>
                  <div className="auralis-frontier-telemetry-cell">
                    <span className="auralis-frontier-detail-label">Phone Codec</span>
                    <strong className="auralis-mono">
                      {stressResult.phone_codec ? '8 kHz G.711 μ-law' : '16 kHz PCM'}
                    </strong>
                  </div>
                </div>

                <div className="auralis-frontier-audio-grid">
                  <div className="auralis-frontier-audio-box">
                    <span className="auralis-frontier-detail-label">
                      Clean Reference (16 kHz PCM)
                    </span>
                    <audio
                      controls
                      src={`data:audio/wav;base64,${stressResult.original_wav_b64}`}
                    />
                  </div>
                  <div className="auralis-frontier-audio-box">
                    <span className="auralis-frontier-detail-label">
                      Adversarial Stressed Output
                    </span>
                    <audio
                      controls
                      src={`data:audio/wav;base64,${stressResult.stressed_wav_b64}`}
                    />
                  </div>
                </div>

                <p className="auralis-frontier-takeaway">{stressResult.takeaway}</p>
              </div>
            ) : null}
          </div>

          {/* 3-Architecture Shootout */}
          <div className="auralis-panel">
            <div className="auralis-panel-head">
              <div>
                <h3 className="auralis-panel-title">
                  Side-by-Side 3-Architecture Shootout
                </h3>
                <p className="auralis-muted">
                  Pick a hard field stress scenario to compare Cascaded (STT→LLM→TTS),
                  Hybrid Audio-Adapter, and Native Full-Duplex S2S grounded in Labs 03,
                  04, 05, 07, and 08.
                </p>
              </div>
              <Button
                variant="quiet"
                size="sm"
                onClick={() => {
                  const p = activeScenario.stressProfile;
                  setReverbRt60(p.reverb_rt60_s);
                  setPacketLossPct(p.packet_loss_pct);
                  setNoiseSnrDb(p.noise_snr_db);
                  setPhoneCodec(p.phone_codec);
                  void handleRunStress(p);
                }}
              >
                Load Scenario into WAV Lab
              </Button>
            </div>

            <div className="auralis-frontier-pill-row" role="group" aria-label="Shootout stress scenarios">
              {SHOOTOUT_SCENARIOS.map((sc) => (
                <button
                  key={sc.id}
                  type="button"
                  data-shootout-scenario={sc.id}
                  className={`auralis-frontier-pill${selectedScenarioId === sc.id ? ' is-active' : ''}`}
                  onClick={() => setSelectedScenarioId(sc.id)}
                >
                  {sc.title}
                </button>
              ))}
            </div>

            <p className="auralis-frontier-scenario-desc">{activeScenario.promptPicture}</p>

            <div className="auralis-frontier-shootout-grid">
              {activeScenario.verdicts.map((v) => (
                <article
                  key={v.archId}
                  className="auralis-frontier-verdict-card"
                  data-verdict-state={v.verdict}
                >
                  <div className="auralis-frontier-verdict-head">
                    <h4>{v.archName}</h4>
                    <Badge
                      kind={
                        v.verdict === 'wins'
                          ? 'current'
                          : v.verdict === 'mixed'
                            ? 'checking'
                            : 'count'
                      }
                    >
                      {v.verdictLabel}
                    </Badge>
                  </div>
                  <p className="auralis-mono auralis-frontier-pipeline">{v.pipeline}</p>
                  <p className="auralis-frontier-verdict-body">{v.mechanism}</p>
                  <div className="auralis-frontier-verdict-foot">
                    <span className="auralis-mono auralis-frontier-lab-tag">
                      {v.labAnchor}
                    </span>
                    <Button
                      variant="quiet"
                      size="sm"
                      onClick={() => onOpenTraceability(v.labTarget)}
                    >
                      Verify Lab
                    </Button>
                  </div>
                </article>
              ))}
            </div>
          </div>
        </section>
      ) : null}

      {/* ================================================================ */}
      {/* SUB-VIEW 3: OPEN-WEIGHT ECOSYSTEM & ARXIV VELOCITY               */}
      {/* ================================================================ */}
      {subView === 'ecosystem' ? (
        <section className="auralis-frontier-section" data-frontier-view="ecosystem">
          {/* arXiv 2024-2026 Velocity SVG Chart */}
          <div className="auralis-panel">
            <div className="auralis-panel-head">
              <div>
                <h3 className="auralis-panel-title">
                  2024–2026 arXiv Speech Paper Velocity ({ecoData.arxiv.base_category})
                </h3>
                <p className="auralis-muted">
                  {arxivAllSlice
                    ? `All speech/audio preprints grew from ${arxivAllSlice.counts['2024']?.toLocaleString()} (2024) to ${arxivAllSlice.counts['2025']?.toLocaleString()} (2025, +${arxivAllSlice.yoy_2024_2025_pct}%) and ${arxivAllSlice.counts['2026']?.toLocaleString()} (2026, +${arxivAllSlice.yoy_2025_2026_pct}%). Click any track to inspect recent preprints.`
                    : ecoData.claim_boundaries.arxiv}
                </p>
              </div>
              <div className="auralis-frontier-legend">
                <span className="auralis-frontier-legend-item">
                  <span className="auralis-frontier-swatch auralis-swatch-2024" /> 2024
                </span>
                <span className="auralis-frontier-legend-item">
                  <span className="auralis-frontier-swatch auralis-swatch-2025" /> 2025
                </span>
                <span className="auralis-frontier-legend-item">
                  <span className="auralis-frontier-swatch auralis-swatch-2026" /> 2026
                </span>
              </div>
            </div>

            <div className="auralis-frontier-chart-wrap">
              <svg
                className="auralis-frontier-svg"
                viewBox="0 0 840 300"
                role="img"
                aria-label="Grouped bar chart of 2024, 2025, and 2026 arXiv speech paper counts across 8 research tracks"
                data-arxiv-chart="true"
              >
                {[0, 0.25, 0.5, 0.75, 1].map((frac) => {
                  const y = 230 - frac * 195;
                  const val = Math.round(maxArxivCount * frac);
                  return (
                    <g key={frac}>
                      <line
                        x1={46}
                        y1={y}
                        x2={824}
                        y2={y}
                        className="auralis-svg-gridline"
                      />
                      <text x={40} y={y + 4} textAnchor="end" className="auralis-svg-axis">
                        {val}
                      </text>
                    </g>
                  );
                })}

                {arxivTopicSlices.map((sl, idx) => {
                  const groupX = 58 + idx * 95;
                  const c24 = sl.counts['2024'] ?? 0;
                  const c25 = sl.counts['2025'] ?? 0;
                  const c26 = sl.counts['2026'] ?? 0;
                  const h24 = (c24 / maxArxivCount) * 195;
                  const h25 = (c25 / maxArxivCount) * 195;
                  const h26 = (c26 / maxArxivCount) * 195;
                  const isSelected = activeArxivSlice?.id === sl.id;
                  const shortLabel = sl.label.split(' ')[0];
                  const yoy = sl.yoy_2025_2026_pct;

                  return (
                    <g
                      key={sl.id}
                      className={`auralis-svg-bar-group${isSelected ? ' is-selected' : ''}`}
                      onClick={() => setSelectedArxivId(sl.id)}
                    >
                      <rect
                        x={groupX}
                        y={230 - h24}
                        width={20}
                        height={Math.max(2, h24)}
                        rx={2}
                        className="auralis-svg-bar-2024"
                      />
                      <rect
                        x={groupX + 23}
                        y={230 - h25}
                        width={20}
                        height={Math.max(2, h25)}
                        rx={2}
                        className="auralis-svg-bar-2025"
                      />
                      <rect
                        x={groupX + 46}
                        y={230 - h26}
                        width={20}
                        height={Math.max(2, h26)}
                        rx={2}
                        className="auralis-svg-bar-2026"
                      />
                      <text
                        x={groupX + 33}
                        y={248}
                        textAnchor="middle"
                        className="auralis-svg-label"
                      >
                        {shortLabel}
                      </text>
                      <text
                        x={groupX + 33}
                        y={264}
                        textAnchor="middle"
                        className="auralis-svg-yoy"
                      >
                        {yoy !== null && yoy !== undefined
                          ? `${yoy >= 0 ? '+' : ''}${yoy}%`
                          : ''}
                      </text>
                    </g>
                  );
                })}
              </svg>
            </div>

            {activeArxivSlice ? (
              <div className="auralis-frontier-arxiv-detail">
                <div className="auralis-frontier-verdict-head">
                  <div>
                    <h4>{activeArxivSlice.label}</h4>
                    <span className="auralis-mono auralis-frontier-lab-tag">
                      2024: {activeArxivSlice.counts['2024']} → 2025:{' '}
                      {activeArxivSlice.counts['2025']} ({activeArxivSlice.yoy_2024_2025_pct}%
                      YoY) → 2026: {activeArxivSlice.counts['2026']} (
                      {activeArxivSlice.yoy_2025_2026_pct}% YoY)
                    </span>
                  </div>
                  {activeArxivSlice.chapter_slug ? (
                    <Button
                      variant="secondary"
                      size="sm"
                      onClick={() => onSelectChapter(activeArxivSlice.chapter_slug)}
                    >
                      Read Theme Chapter
                    </Button>
                  ) : null}
                </div>
                {activeArxivSlice.recent_examples.length > 0 ? (
                  <ul className="auralis-frontier-example-list">
                    {activeArxivSlice.recent_examples.map((ex) => (
                      <li key={ex.id}>
                        <a href={ex.url} target="_blank" rel="noreferrer">
                          {ex.title}
                        </a>
                        <span className="auralis-mono auralis-frontier-sha">
                          {' '}
                          ({ex.id} · {ex.published})
                        </span>
                      </li>
                    ))}
                  </ul>
                ) : null}
              </div>
            ) : null}
          </div>

          {/* Open-Weight GitHub Repos Table */}
          <div className="auralis-panel">
            <div className="auralis-panel-head">
              <div>
                <h3 className="auralis-panel-title">
                  Tracked Open-Weight Speech Repositories ({ecoData.github.repo_count})
                </h3>
                <p className="auralis-muted">
                  Snapshot captured {ecoData.github.captured_at.slice(0, 10)} via GitHub REST
                  API.
                </p>
              </div>
              <Badge kind="count">
                {filteredRepos.length} / {ecoData.github.repo_count} repos
              </Badge>
            </div>

            <div className="auralis-frontier-filter-row">
              <input
                type="search"
                role="searchbox"
                aria-label="Filter open-weight speech repositories"
                className="auralis-input auralis-frontier-search"
                placeholder="Filter by repo name, role, license, or theme…"
                value={repoSearch}
                onChange={(e) => setRepoSearch(e.target.value)}
              />
              <div className="auralis-frontier-pill-row">
                <button
                  type="button"
                  className={`auralis-frontier-pill${repoTheme === 'all' ? ' is-active' : ''}`}
                  onClick={() => setRepoTheme('all')}
                >
                  All
                </button>
                {repoThemes.map(([tid, tname]) => (
                  <button
                    key={tid}
                    type="button"
                    className={`auralis-frontier-pill${repoTheme === tid ? ' is-active' : ''}`}
                    onClick={() => setRepoTheme(tid)}
                  >
                    {tname}
                  </button>
                ))}
              </div>
            </div>

            <div className="auralis-table-wrap">
              <table className="auralis-table" data-ecosystem-table="true">
                <thead>
                  <tr>
                    <th>Repository</th>
                    <th>Role</th>
                    <th>Theme</th>
                    <th>Stars</th>
                    <th>Forks</th>
                    <th>License</th>
                    <th>Latest Release</th>
                    <th>Last Push</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredRepos.map((r) => (
                    <tr key={r.repo} data-ecosystem-repo={r.repo}>
                      <td>
                        <a
                          href={r.url}
                          target="_blank"
                          rel="noreferrer"
                          className="auralis-mono auralis-frontier-repo-link"
                        >
                          {r.repo} ↗
                        </a>
                      </td>
                      <td>{r.role}</td>
                      <td>
                        {r.chapter_slug ? (
                          <button
                            type="button"
                            className="auralis-frontier-inline-btn"
                            onClick={() => onSelectChapter(r.chapter_slug)}
                          >
                            {r.theme_name}
                          </button>
                        ) : (
                          r.theme_name
                        )}
                      </td>
                      <td className="auralis-mono">{r.stars.toLocaleString()}</td>
                      <td className="auralis-mono">{r.forks.toLocaleString()}</td>
                      <td className="auralis-mono">{r.license}</td>
                      <td className="auralis-mono">{r.latest_release}</td>
                      <td className="auralis-mono">{r.pushed_at}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </section>
      ) : null}
    </div>
  );
}
