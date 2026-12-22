import { useEffect, useMemo, useState } from 'react';
import {
  Badge,
  Banner,
  Button,
  Divider,
  StatusTag,
} from '@mehtama1234/signal-desk-ui';
import { ConceptIllustration } from '../components/ConceptIllustration';
import { formatLimitLabel, formatScopeLabel } from '../lib/plainLabels';
import type {
  ConceptDeepWhyBundle,
  ConceptDeepWhyEntry,
  WhitepaperChapter,
} from '../lib/types';

interface WhitepaperWorkspaceProps {
  onOpenTraceability: (target?: string) => void;
  onJumpToChapter: (slug: string) => void;
}

const PILLAR_SHORT_LABELS: Record<number, string> = {
  0: '00 · Executive Big Picture',
  1: '01 · Sound & Rooms',
  2: '02 · Listening in Noise',
  3: '03 · Sound to Words',
  4: '04 · Meaning & Turns',
  5: '05 · Controllable Speech',
  6: '06 · Clinical & Speakers',
  7: '07 · Accents & Data',
  8: '08 · Evidence & Safety',
};

function formatLabRows(rows: Array<Record<string, unknown>> | undefined): string[] {
  if (!rows || rows.length === 0) return [];
  return rows.map((row) =>
    Object.entries(row)
      .map(([k, v]) => `${k.replace(/_/g, ' ')}: ${Array.isArray(v) ? v.join(', ') : String(v)}`)
      .join(' · ')
  );
}

export function WhitepaperWorkspace({
  onOpenTraceability,
  onJumpToChapter,
}: WhitepaperWorkspaceProps) {
  const [bundle, setBundle] = useState<ConceptDeepWhyBundle | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [activeChapterNo, setActiveChapterNo] = useState<number>(0);
  const [viewAllChapters, setViewAllChapters] = useState<boolean>(false);
  const [expandedSubthemes, setExpandedSubthemes] = useState<Record<string, boolean>>({});

  useEffect(() => {
    let cancelled = false;
    import('../data/concept-deep-whys.json')
      .then((mod) => {
        if (!cancelled) {
          setBundle((mod.default ?? mod) as ConceptDeepWhyBundle);
        }
      })
      .catch((err) => {
        if (!cancelled) {
          setLoadError(
            err instanceof Error ? err.message : 'Could not load the whitepaper guide'
          );
        }
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const conceptById = useMemo(() => {
    const map = new Map<string, ConceptDeepWhyEntry>();
    if (!bundle) return map;
    for (const entry of bundle.concepts) {
      map.set(entry.concept_id, entry);
    }
    return map;
  }, [bundle]);

  const visibleChapters = useMemo<WhitepaperChapter[]>(() => {
    if (!bundle) return [];
    if (viewAllChapters) return bundle.whitepaper_chapters;
    const found = bundle.whitepaper_chapters.find((c) => c.chapter_no === activeChapterNo);
    return found ? [found] : bundle.whitepaper_chapters.slice(0, 1);
  }, [bundle, viewAllChapters, activeChapterNo]);

  const toggleSubtheme = (key: string) => {
    setExpandedSubthemes((prev) => ({ ...prev, [key]: !prev[key] }));
  };

  if (loadError) {
    return (
      <div className="auralis-workspace" data-whitepaper-workspace="true">
        <Banner kind="error" title="Could not load Whitepaper guide">
          {loadError}
        </Banner>
      </div>
    );
  }

  if (!bundle) {
    return (
      <div className="auralis-workspace" data-whitepaper-workspace="true">
        <div className="auralis-panel">
          <p className="auralis-section-label">Loading Plain-Language Speech Guide</p>
          <p className="auralis-muted">
            Loading 9 chapters, 72 step-by-step concept breakdowns, 8 local tests, and 20 verified
            source files…
          </p>
        </div>
      </div>
    );
  }

  const { counts, metadata } = bundle;

  return (
    <div className="auralis-workspace auralis-wp-root" data-whitepaper-workspace="true">
      {/* Masthead */}
      <header className="auralis-panel auralis-wp-masthead">
        <div className="auralis-claim-strip" aria-label="Whitepaper review lock">
          <div className="auralis-meta-row">
            <Badge kind="hold">{metadata.review_status}</Badge>
            <StatusTag kind="reading">claims_allowed: {String(metadata.claims_allowed)}</StatusTag>
            <Badge kind="count">Scope: {formatScopeLabel(metadata.inspection_scope)}</Badge>
          </div>
          <div className="auralis-meta-row auralis-print-hide">
            <a
              className="auralis-wp-download-btn"
              href="./downloads/AURALIS_SPEECH_SOTA_WHITEPAPER.pdf"
              download="AURALIS_SPEECH_SOTA_WHITEPAPER.pdf"
              data-whitepaper-pdf="true"
            >
              Download PDF (.pdf)
            </a>
            <a
              className="auralis-wp-download-btn"
              href="./downloads/AURALIS_SPEECH_SOTA_WHITEPAPER.md"
              download="AURALIS_SPEECH_SOTA_WHITEPAPER.md"
              data-whitepaper-download="true"
            >
              Download Whitepaper (.md)
            </a>
            <Button
              variant="secondary"
              size="sm"
              onClick={() => window.print()}
            >
              Print / Save PDF
            </Button>
            <Button
              variant="quiet"
              size="sm"
              onClick={() => onOpenTraceability()}
            >
              ? Why &amp; Evidence
            </Button>
          </div>
        </div>

        <div className="auralis-wp-title-block">
          <p className="auralis-section-label">
            Auralis OS Research Guide · Plain-Language Speech Engineering
          </p>
          <h2 className="auralis-workspace-title">{metadata.title}</h2>
          <p className="auralis-workspace-dek">{metadata.claim_boundary}</p>
        </div>

        <div className="auralis-wp-kpi-strip" aria-label="Verified corpus counts">
          <div className="auralis-wp-kpi">
            <span className="auralis-wp-kpi-val">
              {counts.interspeech_2025_placements.toLocaleString()}
            </span>
            <span className="auralis-wp-kpi-label">Interspeech 2025 Papers</span>
          </div>
          <div className="auralis-wp-kpi">
            <span className="auralis-wp-kpi-val">{counts.interspeech_2025_d3_full_papers}</span>
            <span className="auralis-wp-kpi-label">Deep-Read Full Papers</span>
          </div>
          <div className="auralis-wp-kpi">
            <span className="auralis-wp-kpi-val">{counts.pillars}</span>
            <span className="auralis-wp-kpi-label">Core Topics</span>
          </div>
          <div className="auralis-wp-kpi">
            <span className="auralis-wp-kpi-val">{counts.subthemes}</span>
            <span className="auralis-wp-kpi-label">Subtopics</span>
          </div>
          <div className="auralis-wp-kpi">
            <span className="auralis-wp-kpi-val">{counts.concepts}</span>
            <span className="auralis-wp-kpi-label">Explained Concepts</span>
          </div>
          <div className="auralis-wp-kpi">
            <span className="auralis-wp-kpi-val">
              {counts.labs_passed}/{counts.labs}
            </span>
            <span className="auralis-wp-kpi-label">Local Tests Passing</span>
          </div>
        </div>
      </header>

      {/* Interactive 9-Chapter TOC Strip */}
      <nav
        className="auralis-panel auralis-print-hide"
        aria-label="Whitepaper table of contents"
      >
        <div className="auralis-workspace-head">
          <div>
            <p className="auralis-section-label">Guide Table of Contents (9 Chapters)</p>
            <p className="auralis-muted">
              Read one chapter at a time or view all 9 chapters together for full reading and PDF
              export.
            </p>
          </div>
          <Button
            variant={viewAllChapters ? 'primary' : 'secondary'}
            size="sm"
            onClick={() => setViewAllChapters((prev) => !prev)}
            data-whitepaper-view-all="true"
          >
            {viewAllChapters ? 'Single-Chapter Focus' : 'View All 9 Chapters'}
          </Button>
        </div>

        <div className="auralis-chapter-pills" role="group" aria-label="Whitepaper chapters">
          {bundle.whitepaper_chapters.map((ch) => {
            const isActive = !viewAllChapters && ch.chapter_no === activeChapterNo;
            return (
              <Button
                key={ch.slug}
                variant={isActive ? 'primary' : 'quiet'}
                size="sm"
                onClick={() => {
                  setViewAllChapters(false);
                  setActiveChapterNo(ch.chapter_no);
                }}
              >
                {PILLAR_SHORT_LABELS[ch.chapter_no] ?? `0${ch.chapter_no} · ${ch.title}`}
              </Button>
            );
          })}
        </div>
      </nav>

      {/* Chapters */}
      {visibleChapters.map((ch) => {
        const isExec = ch.chapter_no === 0;
        const labRows = formatLabRows(ch.lab_proof?.metrics?.rows);
        return (
          <article key={ch.slug} className="auralis-panel auralis-wp-chapter">
            <div className="auralis-workspace-head">
              <div>
                <p className="auralis-section-label">
                  Chapter 0{ch.chapter_no} · Limit: {formatLimitLabel(ch.fundamental_limit)}
                </p>
                <h3 className="auralis-wp-chapter-title">{ch.title}</h3>
                <p className="auralis-muted">{ch.subtitle}</p>
              </div>
              <div className="auralis-meta-row">
                <Badge kind="count">
                  {ch.interspeech_2025_placements} papers · {ch.interspeech_2025_d3_full_papers}{' '}
                  deep reads
                </Badge>
                <Badge kind="current">{ch.concept_count} concepts</Badge>
                {!isExec ? (
                  <Button
                    variant="quiet"
                    size="sm"
                    onClick={() => onJumpToChapter(ch.slug)}
                  >
                    Open in Read &amp; Learn
                  </Button>
                ) : null}
              </div>
            </div>

            {/* Visual Plate(s) + Conceptual Diagram */}
            {isExec && ch.gallery_illustrations && ch.gallery_illustrations.length > 0 ? (
              <section className="auralis-stack" aria-label="8-Topic Visual Gallery">
                <p className="auralis-section-label">
                  8-Topic Visual Map (Chapters 01–08)
                </p>
                <div className="auralis-wp-gallery">
                  {ch.gallery_illustrations.map((imgPath, idx) => (
                    <figure key={imgPath} className="auralis-wp-gallery-card">
                      <img
                        src={imgPath}
                        alt={`Visual editorial plate for Chapter 0${idx + 1}`}
                        loading="lazy"
                        className="auralis-plate-25d-img"
                        data-whitepaper-25d="true"
                      />
                      <figcaption className="auralis-wp-gallery-cap">
                        {PILLAR_SHORT_LABELS[idx + 1] ?? `Chapter 0${idx + 1}`}
                      </figcaption>
                    </figure>
                  ))}
                </div>
              </section>
            ) : (
              <div className="auralis-visual-duo">
                <figure className="auralis-plate-25d">
                  <div className="auralis-concept-figure-head">
                    <span className="auralis-section-label">
                      Visual Plate · Chapter 0{ch.chapter_no}
                    </span>
                    <Badge kind="count">{formatLimitLabel(ch.fundamental_limit)}</Badge>
                  </div>
                  <img
                    src={ch.illustration_path}
                    alt={`Visual editorial illustration for Chapter 0${ch.chapter_no}: ${ch.title}`}
                    loading="lazy"
                    className="auralis-plate-25d-img"
                    data-whitepaper-25d="true"
                  />
                  <figcaption className="auralis-concept-caption">{ch.subtitle}</figcaption>
                </figure>
                <ConceptIllustration slug={ch.slug} />
              </div>
            )}

            <Divider tone="editorial" label="Layer 1 · Everyday Question & Plain Answer" />

            <div className="auralis-editorial-reader">
              <div className="auralis-panel-sand">
                <p className="auralis-section-label">Big Question</p>
                <p className="auralis-editorial-lead">{ch.big_question}</p>
                <p className="auralis-section-label">Plain Everyday Answer</p>
                <p className="auralis-editorial-copy">{ch.plain_answer}</p>
                <div className="auralis-word-chips" aria-label="Declared everyday words">
                  {ch.everyday_words.map((word) => (
                    <span key={word} className="auralis-word-chip">
                      {word}
                    </span>
                  ))}
                </div>
              </div>

              {ch.survey_summary ? (
                <div className="auralis-grid-2 auralis-wp-summary-grid">
                  <div className="auralis-sota-box auralis-sota-box-problem">
                    <p className="auralis-section-label">Ordinary Problem</p>
                    <p className="auralis-sota-text">{ch.survey_summary.ordinary_problem}</p>
                  </div>
                  <div className="auralis-sota-box auralis-sota-box-failure">
                    <p className="auralis-section-label">Failed Shortcut</p>
                    <p className="auralis-sota-text">{ch.survey_summary.failed_shortcut}</p>
                  </div>
                  <div className="auralis-sota-box auralis-sota-box-move">
                    <p className="auralis-section-label">Recurring Fix</p>
                    <p className="auralis-sota-text">{ch.survey_summary.recurring_move}</p>
                  </div>
                  <div className="auralis-sota-box auralis-sota-box-tradeoff">
                    <p className="auralis-section-label">Core Trade-Off</p>
                    <p className="auralis-sota-text">{ch.survey_summary.core_tradeoff}</p>
                  </div>
                </div>
              ) : null}
            </div>

            <Divider tone="editorial" label="5-Step Cause-and-Effect Breakdown" />

            <div className="auralis-deep-why-grid">
              <div className="auralis-deep-why-card" data-rung="problem">
                <p className="auralis-section-label">1. What Changed</p>
                <p className="auralis-editorial-copy">{ch.why_ladder.what_changed}</p>
              </div>
              <div className="auralis-deep-why-card" data-rung="challenging">
                <p className="auralis-section-label">2. Why That Helps</p>
                <p className="auralis-editorial-copy">{ch.why_ladder.why_it_helps}</p>
              </div>
              <div className="auralis-deep-why-card" data-rung="solution">
                <p className="auralis-section-label">
                  3. Core Limit ({formatLimitLabel(ch.fundamental_limit)})
                </p>
                <p className="auralis-editorial-copy">{ch.why_ladder.why_that_matters}</p>
              </div>
              <div className="auralis-deep-why-card" data-rung="picture">
                <p className="auralis-section-label">4. Simple Everyday Picture</p>
                <p className="auralis-editorial-copy">{ch.why_ladder.simple_picture}</p>
              </div>
              <div className="auralis-deep-why-card auralis-deep-why-card-wide" data-rung="disproof">
                <p className="auralis-section-label">5. Disproof Test</p>
                <p className="auralis-editorial-copy">{ch.why_ladder.disproof_test}</p>
              </div>
            </div>

            <Divider tone="editorial" label="Layer 2 · Real-World Case & Practice Check" />

            <div className="auralis-grid-2">
              <div className="auralis-panel-sand">
                <p className="auralis-section-label">Real-World Situation</p>
                <p className="auralis-editorial-copy">{ch.analogy.example}</p>
                <p className="auralis-section-label">Where This Simple Case Falls Short</p>
                <p className="auralis-editorial-copy">
                  {ch.analogy.what_analogy_does_not_preserve}
                </p>
              </div>
              <div className="auralis-panel-sand">
                <p className="auralis-section-label">Practice Check</p>
                <p className="auralis-editorial-copy">
                  <strong>{ch.transfer_puzzle.question}</strong>
                </p>
                <p className="auralis-editorial-copy">{ch.transfer_puzzle.scenario}</p>
                <p className="auralis-muted">
                  <strong>Strong:</strong> {ch.transfer_puzzle.rubric.strong}
                </p>
                <p className="auralis-muted">
                  <strong>Partial:</strong> {ch.transfer_puzzle.rubric.partial}
                </p>
                <p className="auralis-muted">
                  <strong>Misconception:</strong> {ch.transfer_puzzle.rubric.misconception}
                </p>
              </div>
            </div>

            {/* Local Test Verification Card */}
            {ch.lab_proof ? (
              <>
                <Divider tone="editorial" label="Repeatable Local Test Verification" />
                <div className="auralis-panel-sand auralis-wp-lab-card">
                  <div className="auralis-workspace-head">
                    <div>
                      <p className="auralis-section-label">
                        {ch.lab_proof.lab_id} · Limit:{' '}
                        {formatLimitLabel(ch.lab_proof.fundamental_limit)}
                      </p>
                      <h4 className="auralis-panel-title">
                        {ch.lab_proof.metrics?.title ?? ch.lab_proof.topic}
                      </h4>
                    </div>
                    <Badge kind="current">Status: {ch.lab_proof.status.toUpperCase()}</Badge>
                  </div>
                  <p className="auralis-editorial-copy">{ch.lab_proof.takeaway}</p>
                  {labRows.length > 0 ? (
                    <ul className="auralis-wp-lab-rows">
                      {labRows.map((line, i) => (
                        <li key={i} className="auralis-mono">
                          {line}
                        </li>
                      ))}
                    </ul>
                  ) : null}
                </div>
              </>
            ) : null}

            {/* Current Research & Industry Shifts */}
            {ch.sota_trends.length > 0 ? (
              <>
                <Divider tone="editorial" label="Current Research & Industry Shifts" />
                <div className="auralis-grid-3">
                  {ch.sota_trends.map((trend) => (
                    <div key={trend.id} className="auralis-sota-lens-card">
                      <div className="auralis-meta-row">
                        <Badge kind="current">{trend.maturity}</Badge>
                        <Badge kind="count">{trend.direction}</Badge>
                      </div>
                      <h4 className="auralis-panel-title">{trend.name}</h4>
                      <p className="auralis-sota-text">
                        <strong>Bottleneck:</strong> {trend.bottleneck_solved}
                      </p>
                      <p className="auralis-muted">
                        <strong>Academia:</strong> {trend.academia_summary}
                      </p>
                      <p className="auralis-muted">
                        <strong>Lab:</strong> {trend.lab_summary}
                      </p>
                      <p className="auralis-muted">
                        <strong>Industry:</strong> {trend.industry_summary}
                      </p>
                      <p className="auralis-sota-text">
                        <strong>Gap:</strong> {trend.academia_vs_industry_gap}
                      </p>
                      {trend.subtrends && trend.subtrends.length > 0 ? (
                        <div className="auralis-wp-subtrend-list">
                          <p className="auralis-section-label">
                            Concrete Subtrends ({trend.subtrends.length})
                          </p>
                          {trend.subtrends.map((st) => (
                            <div
                              key={st.id}
                              className="auralis-wp-subtrend-item"
                              data-wp-subtrend="true"
                            >
                              <div className="auralis-sota-subtrend-head">
                                <strong className="auralis-sota-subtrend-title">{st.name}</strong>
                                <Badge kind="count">{st.stage.replace('_', ' ')}</Badge>
                              </div>
                              <p className="auralis-sota-text">{st.what_is_shifting}</p>
                              <p className="auralis-muted">
                                <strong>Why:</strong> {st.why_it_happens}
                              </p>
                              <p className="auralis-muted">
                                <strong>Moment:</strong> {st.real_speech_moment}
                              </p>
                              <p className="auralis-muted">
                                <strong>Still breaks:</strong> {st.what_still_breaks}
                              </p>
                            </div>
                          ))}
                        </div>
                      ) : null}
                    </div>
                  ))}
                </div>
              </>
            ) : null}

            {/* Expandable Subtopics & Step-by-Step Explanations */}
            {ch.subthemes.length > 0 ? (
              <>
                <Divider tone="editorial" label="Subtopics & Step-by-Step Explanations" />
                <div className="auralis-stack">
                  {ch.subthemes.map((sub) => {
                    const key = `${ch.slug}:${sub.subtheme_id}`;
                    const isOpen = Boolean(expandedSubthemes[key]);
                    const subConcepts = sub.concept_ids
                      .map((id) => conceptById.get(id))
                      .filter((c): c is ConceptDeepWhyEntry => Boolean(c));
                    return (
                      <div key={key} className="auralis-wp-subtheme">
                        <button
                          type="button"
                          className="auralis-wp-subtheme-btn"
                          aria-expanded={isOpen}
                          onClick={() => toggleSubtheme(key)}
                        >
                          <span className="auralis-wp-subtheme-name">{sub.subtheme_name}</span>
                          <span className="auralis-meta-row">
                            <Badge kind="count">{subConcepts.length} concepts</Badge>
                            <span className="auralis-mono">{isOpen ? 'Hide' : 'Expand'}</span>
                          </span>
                        </button>
                        {isOpen ? (
                          <div className="auralis-wp-subtheme-body">
                            {subConcepts.map((c) => (
                              <div key={c.concept_id} className="auralis-panel-sand">
                                <div className="auralis-workspace-head">
                                  <h5 className="auralis-panel-title">{c.name}</h5>
                                  <Badge kind="current">
                                    Limit: {formatLimitLabel(c.fundamental_limit)}
                                  </Badge>
                                </div>
                                <p className="auralis-editorial-copy">{c.definition}</p>
                                <div className="auralis-deep-why-grid">
                                  <div className="auralis-deep-why-card" data-rung="problem">
                                    <p className="auralis-section-label">1. Why Problem</p>
                                    <p className="auralis-sota-text">
                                      {c.deep_why.why_it_is_a_problem}
                                    </p>
                                  </div>
                                  <div className="auralis-deep-why-card" data-rung="challenging">
                                    <p className="auralis-section-label">2. Why Challenging</p>
                                    <p className="auralis-sota-text">
                                      {c.deep_why.why_it_is_challenging}
                                    </p>
                                  </div>
                                  <div className="auralis-deep-why-card" data-rung="solution">
                                    <p className="auralis-section-label">3. Why Fix Works</p>
                                    <p className="auralis-sota-text">
                                      {c.deep_why.why_solution_works}
                                    </p>
                                  </div>
                                  <div className="auralis-deep-why-card" data-rung="picture">
                                    <p className="auralis-section-label">4. Everyday Picture</p>
                                    <p className="auralis-sota-text">
                                      {c.deep_why.everyday_picture}
                                    </p>
                                  </div>
                                  <div
                                    className="auralis-deep-why-card auralis-deep-why-card-wide"
                                    data-rung="disproof"
                                  >
                                    <p className="auralis-section-label">5. Disproof Check</p>
                                    <p className="auralis-sota-text">
                                      {c.deep_why.disproof_check}
                                    </p>
                                  </div>
                                </div>
                              </div>
                            ))}
                          </div>
                        ) : null}
                      </div>
                    );
                  })}
                </div>
              </>
            ) : null}

            <footer className="auralis-wp-chapter-foot">
              <span className="auralis-mono">
                SHA-256: {ch.source_sha256.slice(0, 16)}… · {ch.review_status} · claims_allowed:{' '}
                {String(ch.claims_allowed)}
              </span>
            </footer>
          </article>
        );
      })}

      {/* Pinned SHA-256 Provenance Ledger */}
      <section className="auralis-panel" aria-label="Pinned SHA-256 Provenance Ledger">
        <div className="auralis-workspace-head">
          <div>
            <p className="auralis-section-label">
              Pinned SHA-256 Provenance Ledger ({metadata.source_manifest.length} Sources)
            </p>
            <h3 className="auralis-panel-title">Primary Evidence Manifest</h3>
          </div>
          <div className="auralis-meta-row">
            <Badge kind="hold">{metadata.review_status}</Badge>
            <StatusTag kind="reading">claims_allowed: {String(metadata.claims_allowed)}</StatusTag>
          </div>
        </div>
        <div className="auralis-wp-ledger-wrap">
          <table className="auralis-wp-ledger-table">
            <thead>
              <tr>
                <th>#</th>
                <th>Pinned Source Path</th>
                <th>Inspection Scope</th>
                <th>SHA-256 Digest</th>
              </tr>
            </thead>
            <tbody>
              {metadata.source_manifest.map((item, idx) => (
                <tr key={item.path}>
                  <td className="auralis-mono">{String(idx + 1).padStart(2, '0')}</td>
                  <td className="auralis-mono">{item.path}</td>
                  <td>{formatScopeLabel(item.inspection_scope)}</td>
                  <td className="auralis-mono">{item.sha256.slice(0, 16)}…</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
