import { useEffect, useMemo, useRef, useState } from 'react';
import { Badge, Button, StatusTag } from '@mehtama1234/signal-desk-ui';
import type {
  CourseChaptersData,
  PlatformOverview,
  TraceabilityBundle,
  WorkspaceId,
} from '../lib/types';

export interface CommandPaletteProps {
  open: boolean;
  onClose: () => void;
  overview: PlatformOverview | null;
  traceability: TraceabilityBundle | null;
  onSelectWorkspace: (tab: WorkspaceId) => void;
  onSelectChapter: (slug: string) => void;
  onOpenTraceability: (target?: string) => void;
}

type SearchCategory = 'workspace' | 'chapter' | 'concept' | 'lab' | 'trend';

interface SearchEntry {
  id: string;
  category: SearchCategory;
  categoryLabel: string;
  title: string;
  subtitle: string;
  searchText: string;
  badge?: string;
  onSelect: () => void;
}

const PRODUCT_KEYWORDS: Record<string, string> = {
  duplex:
    'barge-in turn-taking full-duplex backchannel latency waterfall endpointing voice agent',
  hear: 'stft beamforming cocktail party noise wearable hearing spectral gate acoustic',
  care: 'clinical dysarthric elderly biomarker parity longitudinal voice adaptation',
  bridge: 'multilingual code-switching accent fairness curation stratified translation',
  shield: 'deepfake watermark telephony 8khz consent ledger spoofing security eval gates',
};

function fuzzyScore(query: string, text: string): number {
  const q = query.trim().toLowerCase();
  if (!q) return 1;
  const target = text.toLowerCase();
  const exactIdx = target.indexOf(q);
  if (exactIdx !== -1) {
    return 1000 - Math.min(exactIdx, 40);
  }
  const tokens = q.split(/\s+/).filter(Boolean);
  if (tokens.length > 1 && tokens.every((t) => target.includes(t))) {
    return 600;
  }
  // Subsequence match
  let qi = 0;
  for (let i = 0; i < target.length && qi < q.length; i++) {
    if (target[i] === q[qi]) qi++;
  }
  return qi === q.length ? 200 : 0;
}

export function CommandPalette({
  open,
  onClose,
  overview,
  traceability,
  onSelectWorkspace,
  onSelectChapter,
  onOpenTraceability,
}: CommandPaletteProps) {
  const [query, setQuery] = useState('');
  const [activeIndex, setActiveIndex] = useState(0);
  const [chaptersData, setChaptersData] = useState<CourseChaptersData | null>(null);
  const inputRef = useRef<HTMLInputElement | null>(null);

  // Lazy-load course chapters & 72 concepts when palette is first opened
  useEffect(() => {
    if (!open || chaptersData) return;
    let cancelled = false;
    import('../data/course-chapters.json')
      .then((mod) => {
        if (!cancelled) {
          setChaptersData((mod.default ?? mod) as CourseChaptersData);
        }
      })
      .catch(() => {
        // Non-fatal: palette still searches products, labs, and trends
      });
    return () => {
      cancelled = true;
    };
  }, [open, chaptersData]);

  // Focus input and reset query on open
  useEffect(() => {
    if (!open) return;
    setQuery('');
    setActiveIndex(0);
    const timer = window.setTimeout(() => {
      inputRef.current?.focus();
    }, 10);
    return () => window.clearTimeout(timer);
  }, [open]);

  const entries = useMemo<SearchEntry[]>(() => {
    const list: SearchEntry[] = [
      {
        id: 'ws:overview',
        category: 'workspace',
        categoryLabel: 'Workspace',
        title: 'Platform Overview',
        subtitle: '5 Product North Stars, 6 Spine Layers & research corpus counts',
        searchText: 'overview platform home north stars spine layers',
        badge: 'Home',
        onSelect: () => {
          onSelectWorkspace('overview');
          onClose();
        },
      },
      {
        id: 'ws:silicon',
        category: 'workspace',
        categoryLabel: 'Workspace',
        title: 'Air-to-Silicon',
        subtitle: '7-Rung Air-to-Silicon Stack Staircase & Serving/Silicon Economics Calculator',
        searchText:
          'air-to-silicon silicon stack staircase serving economics calculator earbud dsp npu l40s h100 codec 12.5hz 75hz latency waterfall',
        badge: '7 Rungs + Calc',
        onSelect: () => {
          onSelectWorkspace('silicon');
          onClose();
        },
      },
      {
        id: 'ws:sota',
        category: 'workspace',
        categoryLabel: 'Workspace',
        title: 'SOTA Map',
        subtitle: '8 Topics, 34 Subtopics, 72 Concepts, 24 3-Lens Solution Approaches & 5 Architectures',
        searchText: 'sota map landscape topics subtopics concepts solution approaches architectures frontier',
        badge: '8 / 34 / 24',
        onSelect: () => {
          onSelectWorkspace('sota');
          onClose();
        },
      },
      {
        id: 'ws:frontier',
        category: 'workspace',
        categoryLabel: 'Workspace',
        title: 'Frontier & D3',
        subtitle: '469 Full-Read D3 Papers, Adversarial WAV Stress Lab, 3-Architecture Shootout & Ecosystem Velocity',
        searchText:
          'frontier d3 469 papers adversarial stress wav reverb packet loss shootout cascaded hybrid full-duplex github repos arxiv velocity',
        badge: '469 D3 + Lab',
        onSelect: () => {
          onSelectWorkspace('frontier');
          onClose();
        },
      },
      {
        id: 'ws:read',
        category: 'workspace',
        categoryLabel: 'Workspace',
        title: 'Read & Learn Studio',
        subtitle: '8 Deep Surveys, 2.5D Plates, Listen Bar, Transfer Puzzles & 72 Deep 5-Whys Concepts',
        searchText: 'read learn deep survey chapters glossary listen quiz transfer puzzle 2.5d deep why',
        badge: '8 Chapters',
        onSelect: () => {
          onSelectWorkspace('read');
          onClose();
        },
      },
      {
        id: 'ws:whitepaper',
        category: 'workspace',
        categoryLabel: 'Workspace',
        title: 'Whitepaper Monograph',
        subtitle: '9-Chapter First-Principles Speech Monograph, 2.5D Gallery, Print/PDF & SHA-256 Ledger',
        searchText: 'whitepaper monograph paper pdf print download 9 chapters 2.5d gallery provenance ledger',
        badge: '9 Chapters',
        onSelect: () => {
          onSelectWorkspace('whitepaper');
          onClose();
        },
      },
      {
        id: 'ws:deck',
        category: 'workspace',
        categoryLabel: 'Workspace',
        title: 'Keynote Deck',
        subtitle: '14-Slide Conference Keynote Stage, 2.5D Plates, Verified Charts, Speaker Notes & Presenter Mode',
        searchText: 'keynote deck slides presentation presenter mode speaker notes charts 2.5d download',
        badge: '14 Slides',
        onSelect: () => {
          onSelectWorkspace('deck');
          onClose();
        },
      },
      {
        id: 'ws:graph',
        category: 'workspace',
        categoryLabel: 'Workspace',
        title: 'Evidence Graph',
        subtitle: 'Interactive pan/zoom graph: 8 Themes -> 6 Limits -> 8 Labs -> 5 Products',
        searchText: 'evidence graph pan zoom dependency chain themes limits labs products',
        badge: 'Interactive SVG',
        onSelect: () => {
          onSelectWorkspace('graph');
          onClose();
        },
      },
    ];

    if (overview) {
      for (const prod of overview.products) {
        const kw = PRODUCT_KEYWORDS[prod.id] ?? '';
        list.push({
          id: `prod:${prod.id}`,
          category: 'workspace',
          categoryLabel: 'Product',
          title: prod.name,
          subtitle: prod.title,
          searchText: `${prod.name} ${prod.title} ${prod.id} ${prod.fundamental_limits.join(' ')} ${kw}`,
          badge: prod.id.toUpperCase(),
          onSelect: () => {
            onSelectWorkspace(prod.id);
            onClose();
          },
        });
      }
    }

    if (chaptersData) {
      for (const ch of chaptersData.chapters) {
        list.push({
          id: `ch:${ch.slug}`,
          category: 'chapter',
          categoryLabel: 'Chapter',
          title: `Ch ${ch.index}: ${ch.theme_name}`,
          subtitle: ch.mml.title || ch.title,
          searchText: `${ch.slug} ${ch.title} ${ch.theme_name} ${ch.mml.title} ${ch.mml.layer_1_plain_answer} ${ch.mml.everyday_words.join(' ')} ${ch.mml.fundamental_limit}`,
          badge: ch.mml.fundamental_limit || `${ch.word_count} words`,
          onSelect: () => {
            onSelectChapter(ch.slug);
            onSelectWorkspace('read');
            onClose();
          },
        });
      }

      for (const c of chaptersData.concepts) {
        list.push({
          id: `concept:${c.id}`,
          category: 'concept',
          categoryLabel: 'Concept',
          title: c.name,
          subtitle: `${c.subtheme_name} · ${c.definition.slice(0, 110)}`,
          searchText: `${c.name} ${c.id} ${c.definition} ${c.subtheme_name} ${c.chapter_slug}`,
          badge: `Ch 0${c.chapter_index}`,
          onSelect: () => {
            onSelectChapter(c.chapter_slug);
            onSelectWorkspace('read');
            onClose();
          },
        });
      }
    }

    if (traceability) {
      for (const lab of Object.values(traceability.labs_by_id)) {
        list.push({
          id: `lab:${lab.lab_id}`,
          category: 'lab',
          categoryLabel: 'Lab',
          title: `${lab.lab_id}: ${lab.topic}`,
          subtitle: lab.takeaway,
          searchText: `${lab.lab_id} ${lab.topic} ${lab.fundamental_limit} ${lab.takeaway}`,
          badge: lab.fundamental_limit,
          onSelect: () => {
            onOpenTraceability(lab.lab_id);
            onClose();
          },
        });
      }

      for (const trend of Object.values(traceability.trends_by_id)) {
        const label = trend.title || trend.name || trend.id;
        list.push({
          id: `trend:${trend.id}`,
          category: 'trend',
          categoryLabel: 'Trend',
          title: `${trend.id}: ${label}`,
          subtitle: trend.summary ?? 'Pinned 2025–2026 speech research trend',
          searchText: `${trend.id} ${label} ${trend.summary ?? ''}`,
          badge: 'Trend',
          onSelect: () => {
            onOpenTraceability(trend.id);
            onClose();
          },
        });
      }
    }

    return list;
  }, [
    overview,
    traceability,
    chaptersData,
    onSelectWorkspace,
    onSelectChapter,
    onOpenTraceability,
    onClose,
  ]);

  const filtered = useMemo(() => {
    const categoryBoost: Record<SearchCategory, number> = {
      workspace: 100,
      chapter: 60,
      concept: 40,
      lab: 25,
      trend: 10,
    };
    const scored = entries
      .map((entry) => {
        const base = fuzzyScore(query, entry.searchText);
        return { entry, score: base > 0 ? base + categoryBoost[entry.category] : 0 };
      })
      .filter((item) => item.score > 0)
      .sort((a, b) => b.score - a.score);
    return scored.slice(0, 18).map((s) => s.entry);
  }, [entries, query]);

  useEffect(() => {
    setActiveIndex(0);
  }, [query]);

  // Escape & Arrow keyboard navigation while open
  useEffect(() => {
    if (!open) return;
    const handleKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        e.preventDefault();
        onClose();
      } else if (e.key === 'ArrowDown') {
        e.preventDefault();
        setActiveIndex((prev) =>
          filtered.length === 0 ? 0 : (prev + 1) % filtered.length
        );
      } else if (e.key === 'ArrowUp') {
        e.preventDefault();
        setActiveIndex((prev) =>
          filtered.length === 0 ? 0 : (prev - 1 + filtered.length) % filtered.length
        );
      } else if (e.key === 'Enter' && filtered[activeIndex]) {
        e.preventDefault();
        filtered[activeIndex].onSelect();
      }
    };
    window.addEventListener('keydown', handleKey);
    return () => window.removeEventListener('keydown', handleKey);
  }, [open, filtered, activeIndex, onClose]);

  if (!open) return null;

  return (
    <div
      className="auralis-palette-backdrop"
      role="presentation"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div
        className="auralis-palette-modal"
        role="dialog"
        aria-modal="true"
        aria-label="Auralis OS Command Palette"
      >
        <div className="auralis-palette-head">
          <input
            ref={inputRef}
            type="search"
            className="auralis-palette-input"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search 5 products, 8 chapters, 72 concepts, 8 labs, 24 trends… (e.g. barge, STFT, parity)"
            aria-label="Search Auralis OS studio"
          />
          <Button variant="quiet" size="sm" onClick={onClose}>
            Esc
          </Button>
        </div>

        <div className="auralis-palette-meta">
          <StatusTag kind="reading">
            {filtered.length} matches · {entries.length} indexed items
          </StatusTag>
          <span className="auralis-muted">↑/↓ navigate · Enter open · Esc close</span>
        </div>

        <ul className="auralis-palette-list" role="listbox" aria-label="Search results">
          {filtered.length === 0 ? (
            <li className="auralis-palette-empty">
              No matching products, chapters, concepts, labs, or trends for &ldquo;{query}&rdquo;.
            </li>
          ) : (
            filtered.map((item, idx) => {
              const isSelected = idx === activeIndex;
              return (
                <li key={item.id} role="option" aria-selected={isSelected}>
                  <button
                    type="button"
                    className="auralis-palette-item"
                    data-active={isSelected ? 'true' : 'false'}
                    onMouseEnter={() => setActiveIndex(idx)}
                    onClick={item.onSelect}
                  >
                    <div className="auralis-palette-item-top">
                      <span className="auralis-palette-item-title">{item.title}</span>
                      <div className="auralis-meta-row">
                        <Badge kind="count">{item.categoryLabel}</Badge>
                        {item.badge ? <Badge kind="current">{item.badge}</Badge> : null}
                      </div>
                    </div>
                    <span className="auralis-palette-item-sub">{item.subtitle}</span>
                  </button>
                </li>
              );
            })
          )}
        </ul>
      </div>
    </div>
  );
}
