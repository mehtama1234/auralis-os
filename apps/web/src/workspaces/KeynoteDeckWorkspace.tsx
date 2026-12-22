import { useCallback, useEffect, useState } from 'react';
import {
  Badge,
  Banner,
  Button,
  StatusTag,
} from '@mehtama1234/signal-desk-ui';
import { KeynoteChart } from '../components/KeynoteChart';
import type { ConceptDeepWhyBundle } from '../lib/types';

interface KeynoteDeckWorkspaceProps {
  onOpenTraceability: (target?: string) => void;
}

export function KeynoteDeckWorkspace({
  onOpenTraceability,
}: KeynoteDeckWorkspaceProps) {
  const [bundle, setBundle] = useState<ConceptDeepWhyBundle | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [slideIdx, setSlideIdx] = useState<number>(0);
  const [showSpeakerNotes, setShowSpeakerNotes] = useState<boolean>(true);
  const [presenterMode, setPresenterMode] = useState<boolean>(false);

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
            err instanceof Error ? err.message : 'Could not load conference keynote deck'
          );
        }
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const totalSlides = bundle?.keynote_slides.length ?? 0;

  const goPrev = useCallback(() => {
    setSlideIdx((prev) => Math.max(0, prev - 1));
  }, []);

  const goNext = useCallback(() => {
    setSlideIdx((prev) => (totalSlides > 0 ? Math.min(totalSlides - 1, prev + 1) : 0));
  }, [totalSlides]);

  // Global keyboard handler: ArrowRight/Space next, ArrowLeft prev, Escape exits presenter mode
  useEffect(() => {
    if (totalSlides === 0) return;
    const onKeyDown = (e: KeyboardEvent) => {
      const target = e.target as HTMLElement | null;
      if (
        target &&
        (target.tagName === 'INPUT' ||
          target.tagName === 'TEXTAREA' ||
          target.tagName === 'SELECT' ||
          target.isContentEditable ||
          Boolean(target.closest('[role="tablist"]')))
      ) {
        return;
      }
      if (e.metaKey || e.ctrlKey || e.altKey) return;

      if (e.key === 'ArrowRight' || e.key === ' ') {
        e.preventDefault();
        goNext();
      } else if (e.key === 'ArrowLeft') {
        e.preventDefault();
        goPrev();
      } else if (e.key === 'Escape' && presenterMode) {
        e.preventDefault();
        setPresenterMode(false);
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [totalSlides, goNext, goPrev, presenterMode]);

  if (loadError) {
    return (
      <div className="auralis-workspace" data-keynote-deck="true">
        <Banner kind="error" title="Could not load Conference Keynote Deck">
          {loadError}
        </Banner>
      </div>
    );
  }

  if (!bundle || bundle.keynote_slides.length === 0) {
    return (
      <div className="auralis-workspace" data-keynote-deck="true">
        <div className="auralis-panel">
          <p className="auralis-section-label">Loading Keynote Deck</p>
          <p className="auralis-muted">
            Loading 14 talk slides, visual diagrams, checked charts, and speaker notes…
          </p>
        </div>
      </div>
    );
  }

  const slides = bundle.keynote_slides;
  const slide = slides[slideIdx] ?? slides[0];
  const { metadata } = bundle;

  return (
    <div
      className={
        presenterMode
          ? 'auralis-workspace auralis-deck-root auralis-deck-presenter'
          : 'auralis-workspace auralis-deck-root'
      }
      data-keynote-deck="true"
      data-presenter={presenterMode ? 'true' : 'false'}
    >
      {/* Controls & Review Lock Bar */}
      <header className="auralis-panel auralis-deck-controls">
        <div className="auralis-claim-strip" aria-label="Keynote review lock">
          <div className="auralis-meta-row">
            <Badge kind="hold">{metadata.review_status}</Badge>
            <StatusTag kind="reading">claims_allowed: {String(metadata.claims_allowed)}</StatusTag>
            <Badge kind="current">
              Slide {slide.slide_no} / {slides.length}
            </Badge>
          </div>
          <div className="auralis-meta-row">
            <a
              className="auralis-wp-download-btn"
              href="./downloads/AURALIS_CONFERENCE_KEYNOTE_DECK.pptx"
              download="AURALIS_CONFERENCE_KEYNOTE_DECK.pptx"
              data-deck-pptx="true"
            >
              Download PowerPoint (.pptx)
            </a>
            <a
              className="auralis-wp-download-btn"
              href="./downloads/AURALIS_CONFERENCE_KEYNOTE_DECK.md"
              download="AURALIS_CONFERENCE_KEYNOTE_DECK.md"
              data-deck-download="true"
            >
              Download Deck (.md)
            </a>
            <Button
              variant="quiet"
              size="sm"
              onClick={() => onOpenTraceability()}
            >
              ? Why &amp; Evidence
            </Button>
          </div>
        </div>

        <div className="auralis-deck-bar">
          <div className="auralis-meta-row">
            <Button
              variant="secondary"
              size="sm"
              disabled={slideIdx === 0}
              onClick={goPrev}
              data-slide-prev="true"
            >
              ← Previous
            </Button>
            <Button
              variant="primary"
              size="sm"
              disabled={slideIdx >= slides.length - 1}
              onClick={goNext}
              data-slide-next="true"
            >
              Next →
            </Button>
            <span className="auralis-mono" aria-live="polite">
              Slide {slide.slide_no} / {slides.length}
            </span>
          </div>

          <div className="auralis-meta-row">
            <Button
              variant={showSpeakerNotes ? 'secondary' : 'quiet'}
              size="sm"
              onClick={() => setShowSpeakerNotes((prev) => !prev)}
              data-speaker-notes-toggle="true"
            >
              {showSpeakerNotes ? 'Hide Speaker Notes' : 'Show Speaker Notes'}
            </Button>
            <Button
              variant={presenterMode ? 'primary' : 'quiet'}
              size="sm"
              onClick={() => setPresenterMode((prev) => !prev)}
              data-presenter-toggle="true"
            >
              {presenterMode ? 'Exit Presenter Mode (Esc)' : 'Presenter Mode'}
            </Button>
          </div>
        </div>
      </header>

      {/* Main Keynote Stage */}
      <section
        className="auralis-panel auralis-deck-stage"
        data-active-slide={slide.slide_no}
        aria-label={`Slide ${slide.slide_no}: ${slide.title}`}
      >
        <div className="auralis-deck-grid">
          {/* Left Column: Editorial Thesis, Bullets, Key Figure & Provenance */}
          <div className="auralis-deck-left">
            <p className="auralis-section-label">{slide.kicker}</p>
            <h2 className="auralis-deck-title">{slide.title}</h2>
            <p className="auralis-deck-subtitle">{slide.subtitle}</p>

            <ul className="auralis-deck-bullets">
              {slide.bullets.map((bullet, idx) => (
                <li key={idx} className="auralis-deck-bullet">
                  {bullet}
                </li>
              ))}
            </ul>

            <div className="auralis-deck-figure-card">
              <span className="auralis-deck-figure-val">{slide.key_figure.value}</span>
              <div className="auralis-deck-figure-meta">
                <p className="auralis-deck-figure-label">{slide.key_figure.label}</p>
                <p className="auralis-muted">{slide.key_figure.context}</p>
              </div>
            </div>

            <footer className="auralis-deck-source">
              <span className="auralis-section-label">Verified Source</span>
              <span className="auralis-mono">{slide.verified_source}</span>
            </footer>
          </div>

          {/* Right Column: 2.5D Isometric Plate + Token-Styled SVG Data Chart */}
          <div className="auralis-deck-right">
            <figure className="auralis-plate-25d">
              <img
                src={slide.illustration_path}
                alt={`2.5D isometric editorial illustration for Slide ${slide.slide_no}: ${slide.title}`}
                loading="lazy"
                className="auralis-plate-25d-img"
                data-slide-25d="true"
              />
            </figure>
            <KeynoteChart kind={slide.chart_kind} />
          </div>
        </div>
      </section>

      {/* Speaker Notes Panel */}
      {showSpeakerNotes ? (
        <section
          className="auralis-panel auralis-panel-sand auralis-deck-notes"
          data-speaker-notes="true"
          aria-label="Speaker notes"
        >
          <div className="auralis-workspace-head">
            <p className="auralis-section-label">
              Plain-Language Talk Track · Slide {slide.slide_no} Speaker Notes
            </p>
            <span className="auralis-mono">
              Keyboard: ← / → / Space · Esc exits presenter mode
            </span>
          </div>
          <p className="auralis-editorial-copy">{slide.speaker_notes}</p>
        </section>
      ) : null}

      {/* 14-Slide Filmstrip Navigator */}
      <nav className="auralis-panel auralis-deck-filmstrip-wrap" aria-label="14-slide filmstrip">
        <p className="auralis-section-label">
          Slide Filmstrip ({slides.length} Slides) · {metadata.review_status} · claims_allowed:{' '}
          {String(metadata.claims_allowed)}
        </p>
        <div className="auralis-deck-filmstrip">
          {slides.map((s, idx) => {
            const isActive = idx === slideIdx;
            return (
              <button
                key={s.slide_no}
                type="button"
                className="auralis-deck-thumb"
                data-slide-thumb={s.slide_no}
                data-active={isActive ? 'true' : 'false'}
                aria-current={isActive ? 'step' : undefined}
                onClick={() => setSlideIdx(idx)}
              >
                <span className="auralis-mono">
                  {String(s.slide_no).padStart(2, '0')}
                </span>
                <span className="auralis-deck-thumb-title">{s.title}</span>
              </button>
            );
          })}
        </div>
      </nav>
    </div>
  );
}
