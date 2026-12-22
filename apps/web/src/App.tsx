import { useCallback, useEffect, useState } from 'react';
import {
  Badge,
  Button,
  ProvenanceLine,
  StatusTag,
  Tabs,
  ToggleGroup,
} from '@mehtama1234/signal-desk-ui';
import {
  auralisApi,
  ensureBackendMode,
  onBackendModeChange,
  recheckBackend,
  type BackendMode,
} from './lib/api';
import type {
  PlatformOverview,
  ThemeMode,
  TraceabilityBundle,
  WorkspaceId,
} from './lib/types';
import { CommandPalette } from './components/CommandPalette';
import { TraceabilityDrawer } from './components/TraceabilityDrawer';
import { OverviewWorkspace } from './workspaces/OverviewWorkspace';
import { AirToSiliconWorkspace } from './workspaces/AirToSiliconWorkspace';
import { SotaLandscapeWorkspace } from './workspaces/SotaLandscapeWorkspace';
import { DepthFrontierWorkspace } from './workspaces/DepthFrontierWorkspace';
import { ReadLearnWorkspace } from './workspaces/ReadLearnWorkspace';
import { WhitepaperWorkspace } from './workspaces/WhitepaperWorkspace';
import { KeynoteDeckWorkspace } from './workspaces/KeynoteDeckWorkspace';
import { EvidenceGraphWorkspace } from './workspaces/EvidenceGraphWorkspace';
import { DuplexWorkspace } from './workspaces/DuplexWorkspace';
import { HearWorkspace } from './workspaces/HearWorkspace';
import { CareWorkspace } from './workspaces/CareWorkspace';
import { BridgeWorkspace } from './workspaces/BridgeWorkspace';
import { ShieldWorkspace } from './workspaces/ShieldWorkspace';

const VALID_TABS: readonly WorkspaceId[] = [
  'overview',
  'silicon',
  'sota',
  'frontier',
  'read',
  'whitepaper',
  'deck',
  'graph',
  'duplex',
  'hear',
  'care',
  'bridge',
  'shield',
];

const VALID_THEMES: readonly ThemeMode[] = [
  'research-light',
  'research-dark',
  'pitch',
];

const DEFAULT_CHAPTER = '01-sound-bodies-rooms';

function parseInitialParams(): {
  tab: WorkspaceId;
  chapter: string;
  topic: string;
  theme: ThemeMode;
} {
  if (typeof window === 'undefined') {
    return {
      tab: 'overview',
      chapter: DEFAULT_CHAPTER,
      topic: 'all',
      theme: 'research-light',
    };
  }
  const params = new URLSearchParams(window.location.search);
  const rawTab = params.get('tab') as WorkspaceId | null;
  const rawTheme = params.get('theme') as ThemeMode | null;
  const rawChapter = params.get('chapter');
  const rawTopic = params.get('topic');

  const tab: WorkspaceId =
    rawTab && VALID_TABS.includes(rawTab) ? rawTab : 'overview';
  const theme: ThemeMode =
    rawTheme && VALID_THEMES.includes(rawTheme) ? rawTheme : 'research-light';
  const chapter =
    rawChapter && /^0[1-8]-[a-z0-9-]+$/.test(rawChapter)
      ? rawChapter
      : DEFAULT_CHAPTER;
  const topic =
    rawTopic && /^[a-z0-9-]+$/.test(rawTopic) ? rawTopic : 'all';

  return { tab, chapter, topic, theme };
}

export function App() {
  const initial = parseInitialParams();
  const [activeTab, setActiveTab] = useState<WorkspaceId>(initial.tab);
  const [activeChapter, setActiveChapter] = useState<string>(initial.chapter);
  const [activeTopic, setActiveTopic] = useState<string>(initial.topic);
  const [theme, setTheme] = useState<ThemeMode>(initial.theme);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [paletteOpen, setPaletteOpen] = useState(false);
  const [requestedTraceTarget, setRequestedTraceTarget] = useState<string | null>(null);
  const [backendMode, setBackendMode] = useState<BackendMode>('checking');
  const [overview, setOverview] = useState<PlatformOverview | null>(null);
  const [traceability, setTraceability] = useState<TraceabilityBundle | null>(null);

  // Sync data-theme attribute
  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
  }, [theme]);

  // Sync URL deep link params via window.history.replaceState
  useEffect(() => {
    if (typeof window === 'undefined') return;
    const params = new URLSearchParams(window.location.search);
    params.set('tab', activeTab);
    if (activeTab === 'read' || activeChapter !== DEFAULT_CHAPTER) {
      params.set('chapter', activeChapter);
    } else {
      params.delete('chapter');
    }
    if (activeTab === 'sota' && activeTopic !== 'all') {
      params.set('topic', activeTopic);
    } else {
      params.delete('topic');
    }
    params.set('theme', theme);
    const nextUrl = `${window.location.pathname}?${params.toString()}${window.location.hash}`;
    window.history.replaceState(null, '', nextUrl);
  }, [activeTab, activeChapter, activeTopic, theme]);

  // Global Cmd+K / Ctrl+K shortcut for Command Palette
  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        setPaletteOpen((prev) => !prev);
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, []);

  useEffect(() => {
    return onBackendModeChange((mode) => {
      setBackendMode(mode);
    });
  }, []);

  const loadBootstrap = async (forceRecheck = false) => {
    const mode = forceRecheck ? await recheckBackend() : await ensureBackendMode();
    setBackendMode(mode);
    const [ov, tr] = await Promise.all([
      auralisApi.getPlatformOverview(),
      auralisApi.getResearchTraceability(),
    ]);
    setOverview(ov);
    setTraceability(tr);
  };

  useEffect(() => {
    void loadBootstrap(false);
  }, []);

  const openTraceability = useCallback((target?: string) => {
    setRequestedTraceTarget(target ?? null);
    setDrawerOpen(true);
  }, []);

  const handleJumpToChapter = useCallback((slug: string) => {
    setActiveChapter(slug);
    setActiveTab('read');
  }, []);

  return (
    <div className="auralis-shell sd-root">
      <header className="auralis-topbar">
        <div className="auralis-topbar-inner">
          <div className="auralis-brand-block">
            <h1 className="auralis-wordmark">Auralis OS</h1>
            <span className="auralis-subtitle">Plain-Language Speech Studio</span>
            <StatusTag kind="reading">Repeatable Local Checks</StatusTag>
            <Badge
              kind={
                backendMode === 'live_api'
                  ? 'current'
                  : backendMode === 'checking'
                    ? 'checking'
                    : 'count'
              }
            >
              {backendMode === 'live_api'
                ? 'Live API'
                : backendMode === 'checking'
                  ? 'Checking API…'
                  : 'Browser Standalone'}
            </Badge>
          </div>

          <div className="auralis-toolbar">
            {backendMode === 'browser_standalone' ? (
              <Button
                variant="quiet"
                size="sm"
                onClick={() => void loadBootstrap(true)}
              >
                Retry Live API
              </Button>
            ) : null}
            <Button
              variant="quiet"
              size="sm"
              onClick={() => setPaletteOpen(true)}
              aria-label="Open Command Palette"
            >
              ⌘K Search
            </Button>
            <ToggleGroup
              label="Color theme"
              value={theme}
              onChange={(v) => {
                if (v === 'research-dark' || v === 'pitch' || v === 'research-light') {
                  setTheme(v);
                }
              }}
              options={[
                { value: 'research-light', label: 'Light' },
                { value: 'research-dark', label: 'Dark' },
                { value: 'pitch', label: 'Pitch' },
              ]}
            />
            <Button variant="secondary" size="sm" onClick={() => openTraceability()}>
              ? Why &amp; Evidence
            </Button>
          </div>
        </div>
      </header>

      <main className="auralis-main">
        <Tabs
          label="Auralis OS workspaces"
          value={activeTab}
          onChange={(id) => setActiveTab(id as WorkspaceId)}
          tabs={[
            {
              id: 'overview',
              label: 'Overview',
              content: (
                <OverviewWorkspace
                  overview={overview}
                  onSelectProduct={(prodId) => setActiveTab(prodId)}
                  onSelectTab={(tabId) => setActiveTab(tabId)}
                  onOpenTraceability={() => openTraceability()}
                />
              ),
            },
            {
              id: 'silicon',
              label: 'Air-to-Silicon',
              content: (
                <AirToSiliconWorkspace
                  onSelectProduct={(prodId) => setActiveTab(prodId)}
                  onSelectChapter={handleJumpToChapter}
                  onOpenTraceability={openTraceability}
                />
              ),
            },
            {
              id: 'sota',
              label: 'SOTA Map',
              content: (
                <SotaLandscapeWorkspace
                  selectedTopicId={activeTopic}
                  onSelectTopicId={setActiveTopic}
                  onSelectChapter={handleJumpToChapter}
                  onOpenTraceability={openTraceability}
                />
              ),
            },
            {
              id: 'frontier',
              label: 'Frontier & D3',
              content: (
                <DepthFrontierWorkspace
                  onSelectChapter={handleJumpToChapter}
                  onOpenTraceability={openTraceability}
                />
              ),
            },
            {
              id: 'read',
              label: 'Read & Learn',
              content: (
                <ReadLearnWorkspace
                  activeChapterSlug={activeChapter}
                  onSelectChapter={setActiveChapter}
                  onOpenTraceability={openTraceability}
                />
              ),
            },
            {
              id: 'whitepaper',
              label: 'Whitepaper',
              content: (
                <WhitepaperWorkspace
                  onOpenTraceability={openTraceability}
                  onJumpToChapter={handleJumpToChapter}
                />
              ),
            },
            {
              id: 'deck',
              label: 'Keynote Deck',
              content: (
                <KeynoteDeckWorkspace onOpenTraceability={openTraceability} />
              ),
            },
            {
              id: 'graph',
              label: 'Evidence Graph',
              content: (
                <EvidenceGraphWorkspace
                  overview={overview}
                  traceability={traceability}
                  onSelectProduct={(prodId) => setActiveTab(prodId)}
                  onSelectChapter={handleJumpToChapter}
                  onOpenTraceability={openTraceability}
                />
              ),
            },
            {
              id: 'duplex',
              label: 'Auralis Duplex',
              content: (
                <DuplexWorkspace onOpenTraceability={() => openTraceability()} />
              ),
            },
            {
              id: 'hear',
              label: 'Auralis Hear',
              content: <HearWorkspace onOpenTraceability={() => openTraceability()} />,
            },
            {
              id: 'care',
              label: 'Auralis Care',
              content: <CareWorkspace onOpenTraceability={() => openTraceability()} />,
            },
            {
              id: 'bridge',
              label: 'Auralis Bridge',
              content: (
                <BridgeWorkspace onOpenTraceability={() => openTraceability()} />
              ),
            },
            {
              id: 'shield',
              label: 'Auralis Shield',
              content: <ShieldWorkspace onOpenTraceability={openTraceability} />,
            },
          ]}
        />
      </main>

      <footer className="auralis-footer">
        <div className="auralis-footer-inner">
          <ProvenanceLine
            repo="mehtama1234/speech-conferences-2026"
            commit="auralis-os-v3"
            date="Signal Desk UI v0.4.0"
          >
            <StatusTag kind="reading">Draft · claims_allowed: false</StatusTag>
          </ProvenanceLine>
        </div>
      </footer>

      <CommandPalette
        open={paletteOpen}
        onClose={() => setPaletteOpen(false)}
        overview={overview}
        traceability={traceability}
        onSelectWorkspace={setActiveTab}
        onSelectChapter={setActiveChapter}
        onOpenTraceability={openTraceability}
      />

      <TraceabilityDrawer
        open={drawerOpen}
        onClose={() => setDrawerOpen(false)}
        activeWorkspace={activeTab}
        requestedTarget={requestedTraceTarget}
        bundle={traceability}
      />
    </div>
  );
}
