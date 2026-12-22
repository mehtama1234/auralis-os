import { useEffect, useMemo, useState } from 'react';
import {
  Badge,
  BoundaryNote,
  Button,
  ProvenanceLine,
  StatStrip,
  StatusTag,
} from '@mehtama1234/signal-desk-ui';
import type { SotaApproach, SotaLandscapeData, SotaTheme } from '../lib/types';

type SotaSubView = 'topics' | 'approaches' | 'architectures';
type MaturityFilter = 'all' | 'production' | 'open-weights' | 'research';

export interface SotaLandscapeWorkspaceProps {
  selectedTopicId: string;
  onSelectTopicId: (topicId: string) => void;
  onSelectChapter: (slug: string) => void;
  onOpenTraceability: (target?: string) => void;
}

function matchesMaturityBucket(maturity: string, bucket: MaturityFilter): boolean {
  if (bucket === 'all') return true;
  if (bucket === 'production') {
    return maturity === 'production-standard' || maturity === 'commoditized';
  }
  if (bucket === 'open-weights') {
    return maturity === 'open-weights';
  }
  return maturity === 'academic-frontier' || maturity === 'lab-prototype';
}

function formatMaturityLabel(maturity: string): string {
  switch (maturity) {
    case 'production-standard':
      return 'Production Standard';
    case 'commoditized':
      return 'Commoditized';
    case 'open-weights':
      return 'Open Weights';
    case 'lab-prototype':
      return 'Lab Prototype';
    case 'academic-frontier':
      return 'Academic Frontier';
    default:
      return maturity;
  }
}

function formatLatencyKey(key: string): string {
  switch (key) {
    case 'capture_and_network':
      return 'Capture & Net';
    case 'vad_and_turn':
      return 'VAD & Turn';
    case 'stt_or_encode':
      return 'STT / Encode';
    case 'reasoning':
      return 'Reasoning';
    case 'tts_or_decode':
      return 'TTS / Decode';
    case 'total_ttfa':
      return 'Total TTFA';
    default:
      return key.replace(/_/g, ' ');
  }
}

export function SotaLandscapeWorkspace({
  selectedTopicId,
  onSelectTopicId,
  onSelectChapter,
  onOpenTraceability,
}: SotaLandscapeWorkspaceProps) {
  const [data, setData] = useState<SotaLandscapeData | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [subView, setSubView] = useState<SotaSubView>('topics');
  const [searchQuery, setSearchQuery] = useState('');
  const [maturityFilter, setMaturityFilter] = useState<MaturityFilter>('all');
  const [directionFilter, setDirectionFilter] = useState<string>('all');

  useEffect(() => {
    let cancelled = false;
    import('../data/sota-landscape.json')
      .then((mod) => {
        if (!cancelled) {
          setData((mod.default ?? mod) as SotaLandscapeData);
        }
      })
      .catch((err) => {
        if (!cancelled) {
          setLoadError(
            err instanceof Error ? err.message : 'Unable to load SOTA landscape dataset.'
          );
        }
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const approachesById = useMemo(() => {
    const map = new Map<string, SotaApproach>();
    if (data) {
      for (const a of data.approaches) {
        map.set(a.id, a);
      }
    }
    return map;
  }, [data]);

  const themeById = useMemo(() => {
    const map = new Map<string, SotaTheme>();
    if (data) {
      for (const t of data.themes) {
        map.set(t.id, t);
      }
    }
    return map;
  }, [data]);

  const directions = useMemo(() => {
    if (!data) return [];
    return Array.from(new Set(data.approaches.map((a) => a.direction))).sort();
  }, [data]);

  const normalizedQuery = searchQuery.trim().toLowerCase();

  const filteredThemes = useMemo(() => {
    if (!data) return [];
    return data.themes
      .filter((t) => selectedTopicId === 'all' || t.id === selectedTopicId)
      .map((theme) => {
        if (!normalizedQuery) {
          return { theme, subthemes: theme.subthemes };
        }
        const themeHaystack = [
          theme.name,
          theme.question,
          theme.ordinary_problem,
          theme.naive_failure,
          theme.recurring_move,
          theme.tradeoff,
          theme.baseline_anchor_text,
        ]
          .join(' ')
          .toLowerCase();
        const themeMatches = themeHaystack.includes(normalizedQuery);

        const matchingSubthemes = theme.subthemes.filter((sub) => {
          const conceptText = sub.concepts
            .map((c) => `${c.name} ${c.definition} ${c.boundary}`)
            .join(' ');
          const approachText = sub.approach_ids
            .map((id) => {
              const ap = approachesById.get(id);
              return ap ? `${ap.name} ${ap.bottleneck_solved}` : '';
            })
            .join(' ');
          const subHaystack = [
            sub.name,
            sub.question,
            sub.derivation_boundary,
            conceptText,
            approachText,
          ]
            .join(' ')
            .toLowerCase();
          return subHaystack.includes(normalizedQuery);
        });

        if (themeMatches) {
          return {
            theme,
            subthemes: matchingSubthemes.length > 0 ? matchingSubthemes : theme.subthemes,
          };
        }
        if (matchingSubthemes.length > 0) {
          return { theme, subthemes: matchingSubthemes };
        }
        return null;
      })
      .filter((entry): entry is { theme: SotaTheme; subthemes: SotaTheme['subthemes'] } =>
        entry !== null
      );
  }, [data, selectedTopicId, normalizedQuery, approachesById]);

  const filteredApproaches = useMemo(() => {
    if (!data) return [];
    return data.approaches.filter((ap) => {
      if (selectedTopicId !== 'all' && ap.theme_id !== selectedTopicId) return false;
      if (!matchesMaturityBucket(ap.maturity, maturityFilter)) return false;
      if (directionFilter !== 'all' && ap.direction !== directionFilter) return false;
      if (normalizedQuery) {
        const subtrendText = (ap.subtrends ?? [])
          .map(
            (st) =>
              `${st.name} ${st.stage} ${st.linked_subtheme_id} ${st.what_is_shifting} ${st.why_it_happens} ${st.real_speech_moment} ${st.what_still_breaks}`
          )
          .join(' ');
        const hay = [
          ap.name,
          ap.bottleneck_solved,
          ap.academia_signal.summary,
          ap.lab_signal.summary,
          ap.industry_signal.summary,
          ap.academia_vs_industry_gap,
          ap.open_limits,
          ap.maturity,
          ap.direction,
          subtrendText,
        ]
          .join(' ')
          .toLowerCase();
        if (!hay.includes(normalizedQuery)) return false;
      }
      return true;
    });
  }, [data, selectedTopicId, maturityFilter, directionFilter, normalizedQuery]);

  const visibleSubthemeCount = useMemo(
    () => filteredThemes.reduce((acc, item) => acc + item.subthemes.length, 0),
    [filteredThemes]
  );

  const handleJumpToApproach = (approach: SotaApproach) => {
    onSelectTopicId(approach.theme_id);
    setMaturityFilter('all');
    setDirectionFilter('all');
    setSearchQuery(approach.name);
    setSubView('approaches');
  };

  if (loadError) {
    return (
      <div className="auralis-workspace">
        <BoundaryNote variant="limit" title="SOTA Landscape Load Error">
          {loadError}
        </BoundaryNote>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="auralis-workspace">
        <div className="auralis-panel">
          <StatusTag kind="reading">Loading verified SOTA speech landscape…</StatusTag>
        </div>
      </div>
    );
  }

  return (
    <div className="auralis-workspace" data-sota-landscape="true">
      <header className="auralis-workspace-head">
        <div>
          <p className="auralis-section-label">
            SOTA Speech Research Landscape · Pinned Local Corpus
          </p>
          <h2 className="auralis-workspace-title">
            Full SOTA Map: Topics, Subtopics, Solution Approaches &amp; Architectures
          </h2>
          <p className="auralis-workspace-dek">
            Every research problem, naive shortcut failure, core mechanism, 3-lens solution
            approach, and reference system architecture in speech research — pinned directly
            to SHA-256 verified repository files.
          </p>
        </div>
        <div className="auralis-meta-row">
          <StatusTag kind="reading">Draft · claims_allowed: false</StatusTag>
          <Button variant="secondary" size="sm" onClick={() => onOpenTraceability()}>
            ? Why &amp; Evidence
          </Button>
        </div>
      </header>

      <StatStrip
        label="Verified SOTA speech landscape counts"
        items={[
          {
            value: String(data.counts.themes),
            label: 'Topics',
            tag: <StatusTag kind="public">Taxonomy</StatusTag>,
          },
          {
            value: String(data.counts.subthemes),
            label: 'Subtopics',
            tag: <StatusTag kind="public">Mapped</StatusTag>,
          },
          {
            value: String(data.counts.concepts),
            label: 'Concepts',
            tag: <StatusTag kind="public">Defined</StatusTag>,
          },
          {
            value: String(data.counts.approaches),
            label: 'Solution Approaches',
            tag: <StatusTag kind="reading">3-Lens</StatusTag>,
          },
          {
            value: String(data.counts.subtrends ?? data.subtrend_count ?? 72),
            label: 'Subtrends',
            tag: <StatusTag kind="public">3 / Trend</StatusTag>,
          },
          {
            value: String(data.counts.architectures),
            label: 'Architectures',
            tag: <StatusTag kind="reading">Reference</StatusTag>,
          },
        ]}
      />

      <div className="auralis-sota-subnav" role="group" aria-label="SOTA Map Sub-Views">
        <button
          type="button"
          className="auralis-why-pill"
          data-active={subView === 'topics' ? 'true' : 'false'}
          data-sota-subview="topics"
          onClick={() => setSubView('topics')}
        >
          Topics &amp; Subtopics ({data.counts.themes} / {data.counts.subthemes})
        </button>
        <button
          type="button"
          className="auralis-why-pill"
          data-active={subView === 'approaches' ? 'true' : 'false'}
          data-sota-subview="approaches"
          onClick={() => setSubView('approaches')}
        >
          {data.counts.approaches} Approaches · {data.counts.subtrends ?? data.subtrend_count ?? 72}{' '}
          Subtrends
        </button>
        <button
          type="button"
          className="auralis-why-pill"
          data-active={subView === 'architectures' ? 'true' : 'false'}
          data-sota-subview="architectures"
          onClick={() => setSubView('architectures')}
        >
          {data.counts.architectures} System Architectures
        </button>
      </div>

      {subView !== 'architectures' ? (
        <section className="auralis-panel-sand auralis-sota-controls" aria-label="Filter SOTA landscape">
          <div className="auralis-sota-search-row">
            <input
              type="search"
              className="auralis-sota-search-input"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Filter across 8 topics, 34 subtopics, 72 concepts, 24 approaches, and 72 subtrends…"
              aria-label="Filter SOTA landscape"
            />
            {searchQuery || selectedTopicId !== 'all' || maturityFilter !== 'all' || directionFilter !== 'all' ? (
              <Button
                variant="quiet"
                size="sm"
                onClick={() => {
                  setSearchQuery('');
                  onSelectTopicId('all');
                  setMaturityFilter('all');
                  setDirectionFilter('all');
                }}
              >
                Reset Filters
              </Button>
            ) : null}
          </div>

          <div className="auralis-why-pills" role="group" aria-label="Filter by topic">
            <button
              type="button"
              className="auralis-why-pill"
              data-active={selectedTopicId === 'all' ? 'true' : 'false'}
              onClick={() => onSelectTopicId('all')}
            >
              All {data.counts.themes} Topics
            </button>
            {data.themes.map((t) => (
              <button
                key={t.id}
                type="button"
                className="auralis-why-pill"
                data-active={selectedTopicId === t.id ? 'true' : 'false'}
                onClick={() => onSelectTopicId(t.id)}
              >
                0{t.index}. {t.name}
              </button>
            ))}
          </div>

          {subView === 'approaches' ? (
            <div className="auralis-sota-filter-row">
              <div className="auralis-why-pills" role="group" aria-label="Filter by maturity">
                <span className="auralis-section-label">Maturity:</span>
                {(
                  [
                    ['all', 'All'],
                    ['production', 'Production'],
                    ['open-weights', 'Open-Weights'],
                    ['research', 'Research'],
                  ] as const
                ).map(([value, label]) => (
                  <button
                    key={value}
                    type="button"
                    className="auralis-why-pill"
                    data-active={maturityFilter === value ? 'true' : 'false'}
                    onClick={() => setMaturityFilter(value)}
                  >
                    {label}
                  </button>
                ))}
              </div>

              <div className="auralis-why-pills" role="group" aria-label="Filter by direction">
                <span className="auralis-section-label">Direction:</span>
                <button
                  type="button"
                  className="auralis-why-pill"
                  data-active={directionFilter === 'all' ? 'true' : 'false'}
                  onClick={() => setDirectionFilter('all')}
                >
                  All
                </button>
                {directions.map((dir) => (
                  <button
                    key={dir}
                    type="button"
                    className="auralis-why-pill"
                    data-active={directionFilter === dir ? 'true' : 'false'}
                    onClick={() => setDirectionFilter(dir)}
                  >
                    {dir}
                  </button>
                ))}
              </div>
            </div>
          ) : null}
        </section>
      ) : null}

      {subView === 'topics' ? (
        <section className="auralis-stack" aria-label="Topics and subtopics">
          <div className="auralis-meta-row">
            <StatusTag kind="public">
              Showing {filteredThemes.length} of {data.counts.themes} topics · {visibleSubthemeCount}{' '}
              of {data.counts.subthemes} subtopics
            </StatusTag>
          </div>

          {filteredThemes.length === 0 ? (
            <div className="auralis-panel">
              <p className="auralis-muted">
                No topics, subtopics, or concepts match &ldquo;{searchQuery}&rdquo;.
              </p>
            </div>
          ) : (
            filteredThemes.map(({ theme, subthemes }) => (
              <article
                key={theme.id}
                className="auralis-panel auralis-sota-topic-card"
                data-sota-topic={theme.id}
              >
                <div className="auralis-sota-topic-head">
                  <div>
                    <p className="auralis-section-label">
                      Topic 0{theme.index} · {theme.id} · {theme.subthemes.length} Subtopics
                    </p>
                    <h3 className="auralis-panel-title">{theme.name}</h3>
                    <p className="auralis-muted">{theme.question}</p>
                  </div>
                  <div className="auralis-meta-row">
                    {theme.chapter_slug ? (
                      <Button
                        variant="primary"
                        size="sm"
                        onClick={() => onSelectChapter(theme.chapter_slug)}
                      >
                        Read Illustrated Deep Survey
                      </Button>
                    ) : null}
                    <Button
                      variant="secondary"
                      size="sm"
                      onClick={() => onOpenTraceability(theme.mml_target)}
                    >
                      Inspect Why-Ladder
                    </Button>
                  </div>
                </div>

                <div className="auralis-grid-2">
                  <div className="auralis-sota-box auralis-sota-box-problem">
                    <p className="auralis-section-label">Research Problem</p>
                    <p className="auralis-sota-text">{theme.ordinary_problem}</p>
                  </div>
                  <div className="auralis-sota-box auralis-sota-box-failure">
                    <p className="auralis-section-label">Why Naive Fixes Fail</p>
                    <p className="auralis-sota-text">{theme.naive_failure}</p>
                  </div>
                  <div className="auralis-sota-box auralis-sota-box-move">
                    <p className="auralis-section-label">Core Solution Move</p>
                    <p className="auralis-sota-text">{theme.recurring_move}</p>
                  </div>
                  <div className="auralis-sota-box auralis-sota-box-tradeoff">
                    <p className="auralis-section-label">Key Tradeoff</p>
                    <p className="auralis-sota-text">{theme.tradeoff}</p>
                  </div>
                </div>

                <p className="auralis-sota-anchor">
                  <strong>Baseline Anchor:</strong> {theme.baseline_anchor_text}
                </p>

                <div className="auralis-stack">
                  <p className="auralis-section-label">
                    Subtopics under Topic 0{theme.index} ({subthemes.length})
                  </p>
                  <div className="auralis-sota-subtheme-grid">
                    {subthemes.map((sub) => {
                      const linkedApproaches = sub.approach_ids
                        .map((id) => approachesById.get(id))
                        .filter((a): a is SotaApproach => Boolean(a));
                      return (
                        <div
                          key={sub.id}
                          className="auralis-sota-subtheme-card"
                          data-sota-subtheme={sub.id}
                        >
                          <div className="auralis-sota-subtheme-head">
                            <h4 className="auralis-sota-subtheme-title">{sub.name}</h4>
                            <Badge kind="count">{sub.concepts.length} concepts</Badge>
                          </div>
                          <p className="auralis-muted">{sub.question}</p>
                          <p className="auralis-sota-boundary">
                            <strong>Boundary:</strong> {sub.derivation_boundary}
                          </p>

                          <div className="auralis-sota-concepts">
                            <span className="auralis-section-label">Concept Definitions</span>
                            <ul className="auralis-sota-concept-list">
                              {sub.concepts.map((c) => (
                                <li key={c.id}>
                                  <strong>{c.name}:</strong> {c.definition}
                                </li>
                              ))}
                            </ul>
                          </div>

                          {linkedApproaches.length > 0 ? (
                            <div className="auralis-sota-approach-pills">
                              <span className="auralis-section-label">
                                SOTA Solution Approaches
                              </span>
                              <div className="auralis-meta-row">
                                {linkedApproaches.map((ap) => (
                                  <button
                                    key={ap.id}
                                    type="button"
                                    className="auralis-sota-link-pill"
                                    onClick={() => handleJumpToApproach(ap)}
                                  >
                                    {ap.name} · {formatMaturityLabel(ap.maturity)}
                                  </button>
                                ))}
                              </div>
                            </div>
                          ) : null}
                        </div>
                      );
                    })}
                  </div>
                </div>
              </article>
            ))
          )}
        </section>
      ) : null}

      {subView === 'approaches' ? (
        <section className="auralis-stack" aria-label="24 cross-arena solution approaches">
          <div className="auralis-meta-row">
            <StatusTag kind="public">
              Showing {filteredApproaches.length} of {data.counts.approaches} solution approaches
            </StatusTag>
          </div>

          {filteredApproaches.length === 0 ? (
            <div className="auralis-panel">
              <p className="auralis-muted">
                No solution approaches match the active filters.
              </p>
            </div>
          ) : (
            <div className="auralis-stack">
              {filteredApproaches.map((ap) => {
                const parentTheme = themeById.get(ap.theme_id);
                return (
                  <article
                    key={ap.id}
                    className="auralis-panel auralis-sota-approach-card"
                    data-sota-approach={ap.id}
                  >
                    <div className="auralis-sota-topic-head">
                      <div>
                        <p className="auralis-section-label">
                          {parentTheme ? `Topic 0${parentTheme.index} · ${parentTheme.name}` : ap.theme_id}
                        </p>
                        <h3 className="auralis-panel-title">{ap.name}</h3>
                      </div>
                      <div className="auralis-meta-row">
                        <Badge kind="current">{formatMaturityLabel(ap.maturity)}</Badge>
                        <Badge kind="count">{ap.direction}</Badge>
                        {ap.chapter_slug ? (
                          <Button
                            variant="quiet"
                            size="sm"
                            onClick={() => onSelectChapter(ap.chapter_slug)}
                          >
                            Deep Survey
                          </Button>
                        ) : null}
                      </div>
                    </div>

                    <div className="auralis-sota-box auralis-sota-box-problem">
                      <p className="auralis-section-label">Bottleneck Solved (Research Problem)</p>
                      <p className="auralis-sota-text">{ap.bottleneck_solved}</p>
                    </div>

                    <div className="auralis-grid-3">
                      <div className="auralis-sota-lens-card">
                        <p className="auralis-section-label">Academia Signal</p>
                        <p className="auralis-sota-text">{ap.academia_signal.summary}</p>
                        {ap.academia_signal.source_ids.length > 0 ? (
                          <p className="auralis-mono">
                            Sources: {ap.academia_signal.source_ids.join(', ')}
                          </p>
                        ) : null}
                      </div>
                      <div className="auralis-sota-lens-card">
                        <p className="auralis-section-label">Industrial Labs Signal</p>
                        <p className="auralis-sota-text">{ap.lab_signal.summary}</p>
                        {ap.lab_signal.source_ids.length > 0 ? (
                          <p className="auralis-mono">
                            Sources: {ap.lab_signal.source_ids.join(', ')}
                          </p>
                        ) : null}
                      </div>
                      <div className="auralis-sota-lens-card">
                        <p className="auralis-section-label">Industry Signal</p>
                        <p className="auralis-sota-text">{ap.industry_signal.summary}</p>
                        {ap.industry_signal.source_ids.length > 0 ? (
                          <p className="auralis-mono">
                            Sources: {ap.industry_signal.source_ids.join(', ')}
                          </p>
                        ) : null}
                      </div>
                    </div>

                    <div className="auralis-grid-2">
                      <div className="auralis-sota-box auralis-sota-box-tradeoff">
                        <p className="auralis-section-label">Academia vs Industry Gap</p>
                        <p className="auralis-sota-text">{ap.academia_vs_industry_gap}</p>
                      </div>
                      <div className="auralis-sota-box auralis-sota-box-failure">
                        <p className="auralis-section-label">Open Limits</p>
                        <p className="auralis-sota-text">{ap.open_limits}</p>
                      </div>
                    </div>

                    {ap.subtrends && ap.subtrends.length > 0 ? (
                      <div className="auralis-sota-subtrends-block">
                        <p className="auralis-section-label">
                          Concrete Subtrends ({ap.subtrends.length})
                        </p>
                        <div className="auralis-sota-subtrend-grid">
                          {ap.subtrends.map((st) => (
                            <div
                              key={st.id}
                              className="auralis-sota-subtrend-card"
                              data-sota-subtrend="true"
                              data-sota-subtrend-id={st.id}
                              data-stage={st.stage}
                            >
                              <div className="auralis-sota-subtrend-head">
                                <h4 className="auralis-sota-subtrend-title">{st.name}</h4>
                                <Badge kind="count">{st.stage.replace('_', ' ')}</Badge>
                              </div>
                              <p className="auralis-sota-text">
                                <strong>Shift:</strong> {st.what_is_shifting}
                              </p>
                              <p className="auralis-sota-text">
                                <strong>Why:</strong> {st.why_it_happens}
                              </p>
                              <p className="auralis-muted">
                                <strong>Real moment:</strong> {st.real_speech_moment}
                              </p>
                              <p className="auralis-muted">
                                <strong>Still breaks:</strong> {st.what_still_breaks}
                              </p>
                            </div>
                          ))}
                        </div>
                      </div>
                    ) : null}
                  </article>
                );
              })}
            </div>
          )}
        </section>
      ) : null}

      {subView === 'architectures' ? (
        <section className="auralis-stack" aria-label="5 reference system architectures">
          <div className="auralis-meta-row">
            <StatusTag kind="public">
              {data.counts.architectures} Reference Speech System Architectures
            </StatusTag>
          </div>

          <div className="auralis-grid-2">
            {data.architectures.map((arch, idx) => (
              <article
                key={arch.id}
                className="auralis-panel auralis-sota-arch-card"
                data-sota-arch={arch.id}
              >
                <div className="auralis-sota-topic-head">
                  <div>
                    <p className="auralis-section-label">
                      Architecture 0{idx + 1} · {arch.id}
                    </p>
                    <h3 className="auralis-panel-title">{arch.name}</h3>
                  </div>
                  <Badge kind="current">
                    {arch.latency_ms.total_ttfa ?? 0} ms TTFA
                  </Badge>
                </div>

                <p className="auralis-sota-text">
                  <strong>Best for:</strong> {arch.best_for}
                </p>

                <div className="auralis-panel-sand">
                  <p className="auralis-section-label">Reference Pipeline</p>
                  <p className="auralis-mono">{arch.pipeline}</p>
                </div>

                <div className="auralis-sota-arch-meta">
                  <div>
                    <span className="auralis-section-label">Cost Band</span>
                    <p className="auralis-sota-text">{arch.cost_band}</p>
                  </div>
                  <div>
                    <span className="auralis-section-label">Tool Reliability</span>
                    <p className="auralis-sota-text">{arch.tool_reliability}</p>
                  </div>
                  <div>
                    <span className="auralis-section-label">Barge-In</span>
                    <p className="auralis-sota-text">{arch.barge_in}</p>
                  </div>
                </div>

                <div className="auralis-sota-latency-grid">
                  {Object.entries(arch.latency_ms).map(([k, v]) => (
                    <div key={k} className="auralis-sota-latency-cell">
                      <span className="auralis-section-label">{formatLatencyKey(k)}</span>
                      <span className="auralis-mono">{v} ms</span>
                    </div>
                  ))}
                </div>

                <div>
                  <p className="auralis-section-label">Primary Failure Modes</p>
                  <ul className="auralis-sota-concept-list">
                    {arch.failure_modes.map((fm) => (
                      <li key={fm}>{fm}</li>
                    ))}
                  </ul>
                </div>

                <div className="auralis-meta-row">
                  <span className="auralis-section-label">Reference Stacks:</span>
                  {arch.reference_stacks.map((st) => (
                    <Badge key={st} kind="count">
                      {st}
                    </Badge>
                  ))}
                </div>
              </article>
            ))}
          </div>

          <BoundaryNote variant="limit" title="Architecture Latency & Cost Boundary">
            {data.architectures_claim_boundary}
          </BoundaryNote>
        </section>
      ) : null}

      <BoundaryNote variant="limit" title="Taxonomy & SOTA Evidence Boundary">
        {data.claim_boundary}
      </BoundaryNote>

      <div className="auralis-panel-sand">
        <p className="auralis-section-label">Pinned Source Provenance (SHA-256)</p>
        <div className="auralis-stack">
          <ProvenanceLine
            repo={data.sources.taxonomy.path}
            commit={data.sources.taxonomy.sha256.slice(0, 12)}
            date="8 Topics · 34 Subtopics · 72 Concepts"
          />
          <ProvenanceLine
            repo={data.sources.trends.path}
            commit={data.sources.trends.sha256.slice(0, 12)}
            date="24 Cross-Arena Solution Approaches"
          />
          <ProvenanceLine
            repo={data.sources.architectures.path}
            commit={data.sources.architectures.sha256.slice(0, 12)}
            date="5 Reference System Architectures"
          />
        </div>
      </div>
    </div>
  );
}
