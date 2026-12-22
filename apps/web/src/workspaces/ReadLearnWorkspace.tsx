import { useEffect, useMemo, useRef, useState } from 'react';
import {
  Badge,
  Banner,
  Button,
  ButtonRow,
  CLAIM_LABELS,
  CLAIM_MEANINGS,
  Divider,
  DockedPlayer,
  ListenPill,
  StatusTag,
  TextArea,
  TextField,
  ToggleGroup,
  type ListenState,
} from '@mehtama1234/signal-desk-ui';
import { ConceptIllustration } from '../components/ConceptIllustration';
import { base64ToWavUrl } from '../hooks/useRealAudio';
import { auralisApi } from '../lib/api';
import type {
  ChapterConcept,
  ConceptDeepWhyBundle,
  ConceptDeepWhyEntry,
  CourseChapter,
  CourseChaptersData,
} from '../lib/types';

interface ReadLearnWorkspaceProps {
  activeChapterSlug: string;
  onSelectChapter: (slug: string) => void;
  onOpenTraceability: (target?: string) => void;
}

type ReadingMode = 'survey' | 'notebooklm';
type GlossaryScope = 'chapter' | 'all';
type ClaimKind = keyof typeof CLAIM_LABELS;

const CLAIM_KINDS: ClaimKind[] = ['observed', 'reported', 'reading', 'open'];

function formatReadingMinutes(words: number): string {
  const mins = Math.max(1, Math.round(words / 220));
  return `${mins} min read`;
}

export function ReadLearnWorkspace({
  activeChapterSlug,
  onSelectChapter,
  onOpenTraceability,
}: ReadLearnWorkspaceProps) {
  const [data, setData] = useState<CourseChaptersData | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [readingMode, setReadingMode] = useState<ReadingMode>('survey');

  // Listen Bar state (Web Speech API + optional sample WAV)
  const [listenState, setListenState] = useState<ListenState>('ready');
  const [listenNotice, setListenNotice] = useState<string | null>(null);
  const [listenProgress, setListenProgress] = useState<number>(0);
  const [sampleAudioUrl, setSampleAudioUrl] = useState<string | null>(null);
  const [sampleBusy, setSampleBusy] = useState<boolean>(false);
  const speechTimerRef = useRef<number | null>(null);

  // Interactive 5-Rung Deep Why Stepper state
  const [activeWhyRung, setActiveWhyRung] = useState<number>(0);
  const [showAllRungs, setShowAllRungs] = useState<boolean>(false);

  // Interactive Transfer Puzzle Quiz state
  const [quizResponse, setQuizResponse] = useState<string>('');
  const [selectedPromptChoice, setSelectedPromptChoice] = useState<string | null>(null);
  const [rubricRevealed, setRubricRevealed] = useState<boolean>(false);

  // 72 Concept Glossary state
  const [glossaryScope, setGlossaryScope] = useState<GlossaryScope>('chapter');
  const [conceptQuery, setConceptQuery] = useState<string>('');
  const [selectedConcept, setSelectedConcept] = useState<ChapterConcept | null>(null);
  const [deepWhyBundle, setDeepWhyBundle] = useState<ConceptDeepWhyBundle | null>(null);

  // Lazy dynamic import of course-chapters.json and concept-deep-whys.json
  useEffect(() => {
    let cancelled = false;
    import('../data/course-chapters.json')
      .then((mod) => {
        if (!cancelled) {
          setData((mod.default ?? mod) as CourseChaptersData);
        }
      })
      .catch((err) => {
        if (!cancelled) {
          setLoadError(
            err instanceof Error ? err.message : 'Failed to load course chapters'
          );
        }
      });
    import('../data/concept-deep-whys.json')
      .then((mod) => {
        if (!cancelled) {
          setDeepWhyBundle((mod.default ?? mod) as ConceptDeepWhyBundle);
        }
      })
      .catch(() => {
        // Non-fatal: concept definitions still render from course-chapters.json
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const deepWhyById = useMemo(() => {
    const map = new Map<string, ConceptDeepWhyEntry>();
    if (!deepWhyBundle) return map;
    for (const entry of deepWhyBundle.concepts) {
      map.set(entry.concept_id, entry);
    }
    return map;
  }, [deepWhyBundle]);

  const chapter: CourseChapter | null = useMemo(() => {
    if (!data || data.chapters.length === 0) return null;
    return (
      data.chapters.find((c) => c.slug === activeChapterSlug) ?? data.chapters[0]
    );
  }, [data, activeChapterSlug]);

  // Reset quiz & stop speech when switching chapters
  const stopSpeech = () => {
    if (speechTimerRef.current !== null) {
      window.clearInterval(speechTimerRef.current);
      speechTimerRef.current = null;
    }
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
    setListenState('ready');
    setListenProgress(0);
  };

  useEffect(() => {
    stopSpeech();
    setActiveWhyRung(0);
    setShowAllRungs(false);
    setQuizResponse('');
    setSelectedPromptChoice(null);
    setRubricRevealed(false);
    return () => {
      stopSpeech();
    };
  }, [activeChapterSlug]);

  // Default-select the first concept of the active chapter so learners immediately see Deep 5-Whys
  useEffect(() => {
    if (!chapter) return;
    setSelectedConcept(chapter.concepts[0] ?? null);
  }, [chapter]);

  useEffect(() => {
    return () => {
      if (sampleAudioUrl) URL.revokeObjectURL(sampleAudioUrl);
    };
  }, [sampleAudioUrl]);

  const startReadAloud = () => {
    if (!chapter) return;
    const summaryText = `${chapter.mml.title}. ${chapter.mml.layer_1_plain_answer} Why it matters: ${chapter.mml.why_ladder.why_that_matters ?? ''}`;

    if (typeof window === 'undefined' || !('speechSynthesis' in window)) {
      setListenNotice(
        'Browser Web Speech synthesis is unavailable in this environment; use the Sample Speech WAV player below.'
      );
      setListenState('paused');
      return;
    }

    if (listenState === 'playing') {
      window.speechSynthesis.pause();
      if (speechTimerRef.current !== null) {
        window.clearInterval(speechTimerRef.current);
        speechTimerRef.current = null;
      }
      setListenState('paused');
      return;
    }

    if (listenState === 'paused' && window.speechSynthesis.paused) {
      window.speechSynthesis.resume();
      setListenState('playing');
      return;
    }

    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(summaryText);
    utter.rate = 1.0;
    utter.onend = () => {
      if (speechTimerRef.current !== null) {
        window.clearInterval(speechTimerRef.current);
        speechTimerRef.current = null;
      }
      setListenProgress(1);
      setListenState('ended');
    };
    utter.onerror = () => {
      if (speechTimerRef.current !== null) {
        window.clearInterval(speechTimerRef.current);
        speechTimerRef.current = null;
      }
      setListenState('ready');
      setListenNotice(
        'Speech synthesis paused by browser policy. You can still play the deterministic sample WAV.'
      );
    };

    setListenNotice(null);
    setListenProgress(0.05);
    setListenState('playing');
    window.speechSynthesis.speak(utter);

    if (speechTimerRef.current !== null) {
      window.clearInterval(speechTimerRef.current);
    }
    speechTimerRef.current = window.setInterval(() => {
      setListenProgress((prev) => Math.min(0.95, prev + 0.04));
    }, 600);
  };

  const handleLoadSampleWav = async () => {
    setSampleBusy(true);
    try {
      const res = await auralisApi.processWav({
        use_sample: true,
        sample_kind: 'speech_cadence',
        window_ms: 25,
        gate_strength: 0.75,
      });
      setSampleAudioUrl((prev) => {
        if (prev) URL.revokeObjectURL(prev);
        return base64ToWavUrl(res.processed_wav_b64);
      });
    } catch {
      setListenNotice('Sample WAV could not be generated in this session.');
    } finally {
      setSampleBusy(false);
    }
  };

  const filteredConcepts = useMemo(() => {
    if (!data || !chapter) return [];
    const pool = glossaryScope === 'chapter' ? chapter.concepts : data.concepts;
    const q = conceptQuery.trim().toLowerCase();
    if (!q) return pool;
    return pool.filter(
      (c) =>
        c.name.toLowerCase().includes(q) ||
        c.definition.toLowerCase().includes(q) ||
        c.subtheme_name.toLowerCase().includes(q)
    );
  }, [data, chapter, glossaryScope, conceptQuery]);

  if (loadError) {
    return (
      <div className="auralis-workspace">
        <Banner kind="error" title="Could not load course chapters">
          {loadError}
        </Banner>
      </div>
    );
  }

  if (!data || !chapter) {
    return (
      <div className="auralis-workspace">
        <div className="auralis-panel">
          <p className="auralis-section-label">Loading Lazy Course Bundle</p>
          <p className="auralis-muted">
            Loading 8 Deep Surveys, 72 first-principles concepts, and 8 MML transfer puzzles…
          </p>
        </div>
      </div>
    );
  }

  const readDuration = formatReadingMinutes(chapter.word_count);

  const whyRungs = [
    {
      step: 1,
      shortLabel: '1. What changed?',
      question: '1. What changed?',
      answer:
        chapter.mml.why_ladder.what_changed ||
        'Method change pinned in the chapter source packet.',
      tag: 'Design change',
    },
    {
      step: 2,
      shortLabel: '2. Why does that help?',
      question: '2. Why does that help?',
      answer:
        chapter.mml.why_ladder.why_it_helps ||
        'Direct causal link pinned in the chapter source packet.',
      tag: 'Causal link',
    },
    {
      step: 3,
      shortLabel: '3. Physical limit',
      question: '3. Which physical limit moved?',
      answer:
        chapter.mml.why_ladder.why_that_matters ||
        'Fundamental physical or data limit removed by this design.',
      tag: `Limit: ${chapter.mml.fundamental_limit || 'first-principles'}`,
    },
    {
      step: 4,
      shortLabel: '4. Everyday picture',
      question: '4. Everyday picture',
      answer:
        chapter.mml.why_ladder.simple_picture ||
        'Concrete physical picture for the mechanism.',
      tag: 'Mental model',
    },
    {
      step: 5,
      shortLabel: '5. Disproof test',
      question: '5. What test would show this is wrong?',
      answer:
        chapter.mml.why_ladder.disproof_test ||
        'Observable check that would overturn this explanation.',
      tag: 'Falsification check',
    },
  ];

  const currentRung = whyRungs[activeWhyRung] ?? whyRungs[0];

  return (
    <div className="auralis-workspace">
      <div className="auralis-workspace-head">
        <div>
          <h2 className="auralis-workspace-title">Read &amp; Learn Studio</h2>
          <p className="auralis-workspace-dek">
            Read → Listen → Play → Verify. All 8 enriched INTERSPEECH 2025 deep surveys,
            72 pinned concept definitions, NotebookLM companion briefs, and MML Layer 2
            transfer puzzles.
          </p>
        </div>
        <div className="auralis-meta-row">
          <StatusTag kind="reading">
            {data.chapter_count} Chapters · {data.concept_count} Concepts
          </StatusTag>
          <Button
            variant="quiet"
            size="sm"
            onClick={() => onOpenTraceability(chapter.slug)}
          >
            ? Why &amp; Evidence
          </Button>
        </div>
      </div>

      {/* Chapter Picker Strip */}
      <div className="auralis-panel">
        <p className="auralis-section-label">Select Research Pillar Chapter (01–08)</p>
        <div
          className="auralis-chapter-pills"
          role="group"
          aria-label="Course chapter selector"
        >
          {data.chapters.map((ch) => {
            const isActive = ch.slug === chapter.slug;
            return (
              <Button
                key={ch.slug}
                variant={isActive ? 'primary' : 'quiet'}
                size="sm"
                onClick={() => onSelectChapter(ch.slug)}
              >
                0{ch.index}. {ch.theme_name}
              </Button>
            );
          })}
        </div>
      </div>

      {/* Listen Bar, Epistemic Claim Strip & Plain-Language Anchor */}
      <div className="auralis-panel">
        {/* EvidenceExplainer-style Epistemic Claim Strip */}
        <section className="auralis-claim-strip" aria-label="Epistemic claim boundaries">
          <div className="auralis-claim-badges">
            {CLAIM_KINDS.map((kind) => (
              <span
                key={kind}
                className="auralis-claim-badge"
                data-claim-kind={kind}
                title={CLAIM_MEANINGS[kind]}
              >
                <span className="auralis-claim-mark" aria-hidden="true" />
                <span>{CLAIM_LABELS[kind]}</span>
              </span>
            ))}
          </div>
          <div className="auralis-claim-review">
            <Badge kind="hold">{chapter.mml.review_status || 'draft_awaiting_meaning_review'}</Badge>
            <span className="auralis-muted">
              claims_allowed: {String(chapter.mml.claims_allowed)} · SHA-256{' '}
              <span className="auralis-mono">{chapter.source_sha256.slice(0, 12)}</span>
            </span>
          </div>
        </section>

        <div className="auralis-workspace-head">
          <div>
            <p className="auralis-section-label">
              Chapter 0{chapter.index} · {chapter.mml.fundamental_limit || 'first-principles'}
            </p>
            <h3 className="auralis-panel-title">{chapter.title}</h3>
            <p className="auralis-muted">
              {chapter.word_count.toLocaleString()} words · {readDuration} ·{' '}
              <span className="auralis-mono">{chapter.source_path}</span>
            </p>
          </div>
          <div className="auralis-meta-row">
            <ListenPill
              state={listenState}
              duration="1:15"
              onListen={startReadAloud}
              onRetry={startReadAloud}
            />
            <Button
              variant="secondary"
              size="sm"
              onClick={() => void handleLoadSampleWav()}
              disabled={sampleBusy}
            >
              {sampleBusy ? 'Synthesizing WAV…' : 'Load Sample Speech WAV'}
            </Button>
          </div>
        </div>

        <div className="auralis-panel-sand">
          <p className="auralis-section-label">Layer 1 · Everyday Plain Answer</p>
          <p className="auralis-editorial-lead">{chapter.mml.title}</p>
          <p className="auralis-editorial-copy">{chapter.mml.layer_1_plain_answer}</p>
          <div className="auralis-word-chips" aria-label="Declared everyday words">
            {chapter.mml.everyday_words.map((word) => (
              <span key={word} className="auralis-word-chip">
                {word}
              </span>
            ))}
          </div>
        </div>

        {/* 2.5D Isometric Visual Plate + Bespoke Conceptual SVG Illustration */}
        <div className="auralis-visual-duo">
          <figure className="auralis-plate-25d">
            <div className="auralis-concept-figure-head">
              <span className="auralis-section-label">
                2.5D Isometric Plate · Pillar 0{chapter.index}
              </span>
              <Badge kind="count">{chapter.theme_name}</Badge>
            </div>
            <img
              src={`./illustrations/25d/0${chapter.index}.jpg`}
              alt={`2.5D isometric editorial illustration for Pillar 0${chapter.index}: ${chapter.theme_name}`}
              loading="lazy"
              className="auralis-plate-25d-img"
              data-pillar-25d="true"
            />
            <figcaption className="auralis-concept-caption">
              Physical mental-model view of {chapter.theme_name.toLowerCase()} paired with the
              causal diagram beside it.
            </figcaption>
          </figure>
          <ConceptIllustration slug={chapter.slug} />
        </div>

        {/* Interactive 5-Rung Deep "Why?" Question Stepper */}
        <section
          className="auralis-why-stepper"
          aria-label="5-Rung Deep Why Question Stepper"
          data-why-stepper="true"
        >
          <div className="auralis-workspace-head">
            <div>
              <p className="auralis-section-label">5-Rung Deep &ldquo;Why?&rdquo; Stepper</p>
              <p className="auralis-muted">
                Climb all five causal questions before diving into the full survey writeup.
              </p>
            </div>
            <div className="auralis-meta-row">
              <Badge kind="current">
                Rung {currentRung.step} of {whyRungs.length}
              </Badge>
              <Button
                variant="quiet"
                size="sm"
                onClick={() => setShowAllRungs((prev) => !prev)}
              >
                {showAllRungs ? 'Step One by One' : 'Show All 5 Rungs'}
              </Button>
            </div>
          </div>

          <div
            className="auralis-why-pills"
            role="group"
            aria-label="Deep Why causal rungs"
          >
            {whyRungs.map((rung, idx) => {
              const isActive = !showAllRungs && idx === activeWhyRung;
              return (
                <button
                  key={rung.step}
                  type="button"
                  className="auralis-why-pill"
                  data-active={isActive ? 'true' : 'false'}
                  data-why-step={rung.step}
                  aria-pressed={isActive}
                  onClick={() => {
                    setShowAllRungs(false);
                    setActiveWhyRung(idx);
                  }}
                >
                  {rung.shortLabel}
                </button>
              );
            })}
          </div>

          {showAllRungs ? (
            <ol className="auralis-ladder-list">
              {whyRungs.map((rung) => (
                <li key={rung.step} className="auralis-ladder-item">
                  <div className="auralis-why-card-head">
                    <p className="auralis-ladder-rung">{rung.question}</p>
                    <Badge kind="count">{rung.tag}</Badge>
                  </div>
                  <p className="auralis-editorial-copy">{rung.answer}</p>
                </li>
              ))}
            </ol>
          ) : (
            <div className="auralis-why-card" data-active-rung={currentRung.step}>
              <div className="auralis-why-card-head">
                <h4 className="auralis-panel-title">{currentRung.question}</h4>
                <Badge kind="count">{currentRung.tag}</Badge>
              </div>
              <p className="auralis-editorial-copy">{currentRung.answer}</p>
              <ButtonRow>
                <Button
                  variant="quiet"
                  size="sm"
                  disabled={activeWhyRung === 0}
                  onClick={() => setActiveWhyRung((prev) => Math.max(0, prev - 1))}
                >
                  Previous Rung
                </Button>
                <Button
                  variant="primary"
                  size="sm"
                  disabled={activeWhyRung === whyRungs.length - 1}
                  onClick={() =>
                    setActiveWhyRung((prev) => Math.min(whyRungs.length - 1, prev + 1))
                  }
                >
                  Next Rung
                </Button>
              </ButtonRow>
            </div>
          )}
        </section>

        {listenNotice ? (
          <Banner kind="info" title="Listen Bar Note" onDismiss={() => setListenNotice(null)}>
            {listenNotice}
          </Banner>
        ) : null}

        {sampleAudioUrl ? (
          <div className="auralis-audio-card">
            <p className="auralis-section-label">Deterministic Sample Speech Cadence WAV</p>
            <audio className="auralis-audio-player" controls src={sampleAudioUrl} />
          </div>
        ) : null}

        <DockedPlayer
          title={`Ch 0${chapter.index}: ${chapter.theme_name}`}
          line={chapter.mml.layer_1_plain_answer}
          time={listenState === 'playing' ? '0:24' : '0:00'}
          duration="1:15"
          playing={listenState === 'playing'}
          progress={listenProgress}
          onToggle={startReadAloud}
          onBack={() => {
            stopSpeech();
            startReadAloud();
          }}
          onClose={stopSpeech}
        />
      </div>

      {/* Editorial 68ch Reader */}
      <div className="auralis-panel">
        <div className="auralis-workspace-head">
          <div>
            <p className="auralis-section-label">Editorial Reader (68ch Source Serif 4)</p>
            <p className="auralis-muted">
              SHA-256:{' '}
              <span className="auralis-mono">{chapter.source_sha256.slice(0, 16)}…</span>
            </p>
          </div>
          <ToggleGroup
            label="Reading format"
            value={readingMode}
            onChange={(v) => setReadingMode(v as ReadingMode)}
            options={[
              { value: 'survey', label: `Full Deep Survey (${chapter.sections.length} sections)` },
              { value: 'notebooklm', label: '3-Min Clean Companion Brief' },
            ]}
          />
        </div>

        <article className="auralis-editorial-reader">
          {readingMode === 'notebooklm' && chapter.notebooklm_writeup ? (
            <div className="auralis-editorial-section">
              <p className="auralis-section-label">
                NotebookLM Clean Writeup ({chapter.notebooklm_source_path})
              </p>
              {chapter.notebooklm_writeup.split('\n\n').map((para, idx) => (
                <p key={idx} className="auralis-editorial-copy">
                  {para}
                </p>
              ))}
            </div>
          ) : (
            chapter.sections.map((sec, idx) => (
              <section key={`${chapter.slug}-sec-${idx}`} className="auralis-editorial-section">
                {sec.level === 2 ? (
                  <h4 className="auralis-editorial-h2">{sec.heading}</h4>
                ) : (
                  <h5 className="auralis-editorial-h3">{sec.heading}</h5>
                )}
                {sec.body.split('\n\n').map((block, bIdx) => (
                  <p key={bIdx} className="auralis-editorial-copy">
                    {block}
                  </p>
                ))}
              </section>
            ))
          )}
        </article>

        <Divider tone="editorial" label="Layer 2 · Active Transfer Puzzle" />

        {/* Interactive Transfer Puzzle Quiz */}
        <section className="auralis-quiz-box" aria-label="Interactive Transfer Puzzle">
          <div className="auralis-meta-row">
            <Badge kind="current">MML Layer 2 Transfer Puzzle</Badge>
            <Badge kind="count">Limit: {chapter.mml.fundamental_limit}</Badge>
          </div>
          <h4 className="auralis-panel-title">
            {chapter.mml.transfer.question || 'Predict what breaks and name the missing guard.'}
          </h4>
          <p className="auralis-editorial-copy">{chapter.mml.transfer.scenario}</p>

          <div className="auralis-meta-row" role="group" aria-label="Quick diagnosis stance">
            {[
              'Scale up clean training data',
              'Fix the physical / causal bottleneck first',
              'Tune threshold on clean benchmark',
            ].map((choice) => (
              <Button
                key={choice}
                variant={selectedPromptChoice === choice ? 'primary' : 'quiet'}
                size="sm"
                onClick={() => setSelectedPromptChoice(choice)}
              >
                {choice}
              </Button>
            ))}
          </div>

          <TextArea
            label="Your First-Principles Prediction (optional)"
            value={quizResponse}
            onChange={(e) => setQuizResponse(e.target.value)}
            placeholder="Write what breaks and which fundamental limit is driving the failure…"
            rows={3}
          />

          <ButtonRow>
            <Button
              variant="primary"
              onClick={() => setRubricRevealed((prev) => !prev)}
            >
              {rubricRevealed
                ? 'Hide Rubric & Analogy Limit'
                : 'Reveal Rubric & Analogy Limit'}
            </Button>
            <Button
              variant="quiet"
              onClick={() => onOpenTraceability(chapter.slug)}
            >
              Inspect 5-Rung Why-Ladder
            </Button>
          </ButtonRow>

          {rubricRevealed ? (
            <div className="auralis-rubric-grid">
              <div className="auralis-rubric-card" data-tier="strong">
                <p className="auralis-section-label">Strong Answer</p>
                <p className="auralis-editorial-copy">{chapter.mml.rubric.strong}</p>
              </div>
              <div className="auralis-rubric-card" data-tier="partial">
                <p className="auralis-section-label">Partial Answer</p>
                <p className="auralis-editorial-copy">{chapter.mml.rubric.partial}</p>
              </div>
              <div className="auralis-rubric-card" data-tier="misconception">
                <p className="auralis-section-label">Common Misconception</p>
                <p className="auralis-editorial-copy">
                  {chapter.mml.rubric.misconception}
                </p>
              </div>
              <div className="auralis-rubric-card" data-tier="analogy">
                <p className="auralis-section-label">
                  What the Analogy Does Not Preserve
                </p>
                <p className="auralis-editorial-copy">
                  <strong>Familiar situation:</strong>{' '}
                  {chapter.mml.familiar_situation.example}
                </p>
                <p className="auralis-editorial-copy">
                  <strong>Boundary:</strong>{' '}
                  {chapter.mml.familiar_situation.what_analogy_does_not_preserve}
                </p>
              </div>
            </div>
          ) : null}
        </section>

        <Divider tone="editorial" label="72 First-Principles Concept Glossary" />

        {/* 72 Concept Glossary Filterable Chips */}
        <section className="auralis-stack" aria-label="72 Concept Glossary">
          <div className="auralis-inline-form">
            <ToggleGroup
              label="Glossary scope"
              value={glossaryScope}
              onChange={(v) => setGlossaryScope(v as GlossaryScope)}
              options={[
                { value: 'chapter', label: `This Chapter (${chapter.concept_count})` },
                { value: 'all', label: `All ${data.concept_count} Concepts` },
              ]}
            />
            <TextField
              label="Filter concepts"
              value={conceptQuery}
              onChange={(e) => setConceptQuery(e.target.value)}
              placeholder="e.g. formant, barge, watermark, prosody…"
            />
          </div>

          <div className="auralis-glossary-chips" role="list" aria-label="Concept chips">
            {filteredConcepts.map((c) => {
              const isSelected = selectedConcept?.id === c.id;
              return (
                <button
                  key={c.id}
                  type="button"
                  role="listitem"
                  className="auralis-concept-chip"
                  data-selected={isSelected ? 'true' : 'false'}
                  onClick={() => setSelectedConcept(c)}
                >
                  <span>{c.name}</span>
                  <span className="auralis-mono">0{c.chapter_index}</span>
                </button>
              );
            })}
          </div>

          {selectedConcept ? (() => {
            const deepWhyEntry = deepWhyById.get(selectedConcept.id);
            return (
              <div className="auralis-panel-sand auralis-deep-why-box" data-concept-deep-why="true">
                <div className="auralis-workspace-head">
                  <div>
                    <p className="auralis-section-label">
                      Chapter 0{selectedConcept.chapter_index} · {selectedConcept.subtheme_name}
                    </p>
                    <h4 className="auralis-panel-title">{selectedConcept.name}</h4>
                  </div>
                  <div className="auralis-meta-row">
                    {deepWhyEntry ? (
                      <Badge kind="current">
                        Limit: {deepWhyEntry.fundamental_limit}
                      </Badge>
                    ) : null}
                    {selectedConcept.chapter_slug !== chapter.slug ? (
                      <Button
                        variant="secondary"
                        size="sm"
                        onClick={() => onSelectChapter(selectedConcept.chapter_slug)}
                      >
                        Jump to Chapter 0{selectedConcept.chapter_index}
                      </Button>
                    ) : null}
                  </div>
                </div>
                <p className="auralis-editorial-copy">{selectedConcept.definition}</p>

                {deepWhyEntry ? (
                  <div className="auralis-deep-why-grid">
                    <div className="auralis-deep-why-card" data-rung="problem">
                      <p className="auralis-section-label">1. Why It Is a Problem</p>
                      <p className="auralis-editorial-copy">
                        {deepWhyEntry.deep_why.why_it_is_a_problem}
                      </p>
                    </div>
                    <div className="auralis-deep-why-card" data-rung="challenging">
                      <p className="auralis-section-label">2. Why It Is Challenging</p>
                      <p className="auralis-editorial-copy">
                        {deepWhyEntry.deep_why.why_it_is_challenging}
                      </p>
                    </div>
                    <div className="auralis-deep-why-card" data-rung="solution">
                      <p className="auralis-section-label">3. Why the Fix Works</p>
                      <p className="auralis-editorial-copy">
                        {deepWhyEntry.deep_why.why_solution_works}
                      </p>
                    </div>
                    <div className="auralis-deep-why-card" data-rung="picture">
                      <p className="auralis-section-label">4. Everyday Picture</p>
                      <p className="auralis-editorial-copy">
                        {deepWhyEntry.deep_why.everyday_picture}
                      </p>
                    </div>
                    <div className="auralis-deep-why-card auralis-deep-why-card-wide" data-rung="disproof">
                      <p className="auralis-section-label">5. Disproof Check</p>
                      <p className="auralis-editorial-copy">
                        {deepWhyEntry.deep_why.disproof_check}
                      </p>
                    </div>
                  </div>
                ) : null}

                {selectedConcept.boundary ? (
                  <p className="auralis-muted">
                    <strong>Where it stops:</strong> {selectedConcept.boundary}
                  </p>
                ) : null}
                {selectedConcept.positive_example ? (
                  <p className="auralis-muted">
                    <strong>Positive example:</strong> {selectedConcept.positive_example}
                  </p>
                ) : null}
                {selectedConcept.negative_example ? (
                  <p className="auralis-muted">
                    <strong>Negative example:</strong> {selectedConcept.negative_example}
                  </p>
                ) : null}
              </div>
            );
          })() : null}
        </section>
      </div>
    </div>
  );
}
