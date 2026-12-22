# Signal Desk UI × Auralis OS — Integration & Extension Specification

> **Package:** `@mehtama1234/signal-desk-ui` (`v0.3.0`, local repo `/home/antigravity/mehtama1234/signal-desk-ui`)  
> **Consumer:** `apps/web/` (Auralis OS Platform Studio — 6 interactive workspaces + Global Research-to-Product Traceability Drawer)  
> **Standard:** Zero hex hardcoding in component CSS, zero inline `style=` attributes, `--text-*` size tokens only, and zero banned marketing words per `signal-desk-ui/AGENTS.md`, `RULES.md`, and `tests/helpers/lint.ts`.

---

## 1. Exact CSS Imports & Cascade Order for `apps/web`

`@mehtama1234/signal-desk-ui` wraps all kit rules in explicit CSS cascade layers (`@layer sd.tokens, sd.components, sd.boards;`), so unlayered app styles win cleanly while kit tokens govern every surface, ink, border, and type floor.

### 1.1 Recommended Entry Imports (in `apps/web/src/main.tsx`)

Option A — **Granular CSS (recommended for minimal bundle size):**
```tsx
// 1. Core tokens + base + core component styles (must load first)
import '@mehtama1234/signal-desk-ui/css/core.css';

// 2. Per-entry stylesheets for the areas Auralis OS actually imports
import '@mehtama1234/signal-desk-ui/css/charts.css';
import '@mehtama1234/signal-desk-ui/css/agent.css';
import '@mehtama1234/signal-desk-ui/css/quality.css';
import '@mehtama1234/signal-desk-ui/css/media.css';
import '@mehtama1234/signal-desk-ui/css/admin.css';
import '@mehtama1234/signal-desk-ui/css/languages.css';
import '@mehtama1234/signal-desk-ui/css/devtools.css';
import '@mehtama1234/signal-desk-ui/css/time.css';

// 3. Optional bundled OFL fonts (Fraunces, Source Serif 4, IBM Plex Sans Condensed, IBM Plex Mono — zero external requests)
import '@mehtama1234/signal-desk-ui/fonts.css';
```

Option B — **Single combined stylesheet (fastest for initial studio bring-up):**
```tsx
import '@mehtama1234/signal-desk-ui/style.css'; // tokens + every component stylesheet in canonical layer order
import '@mehtama1234/signal-desk-ui/fonts.css'; // bundled OFL faces
```

Other published asset entrypoints:
- `@mehtama1234/signal-desk-ui/tokens.css` — standalone custom properties (`src/tokens.css`)
- `@mehtama1234/signal-desk-ui/tokens.json` — W3C DTCG JSON tokens (`core`, `research-light`, `research-dark`, `pitch`)
- `@mehtama1234/signal-desk-ui/words` — server-safe shared words & number formatters (zero React, zero CSS)

### 1.2 Root HTML Attributes (Theme, Contrast, Density, Script Floors)

Apply these attributes on `<html>` or any workspace root container (with class `.sd-root`):

| Attribute | Allowed Values | Behavior |
| :--- | :--- | :--- |
| `data-theme` | `"research-light"` (default), `"research-dark"`, `"pitch"`, `"auto"` | Swaps full surface, ink, border, accent, and data-ramp token sets. |
| `data-contrast` | `"more"`, `"auto"` | High-contrast override on light or dark (warm paper `#fbf7f0` / `#14100d`, 4 px focus ring). |
| `data-density` | `"compact"`, `"comfortable"` (default), `"spacious"` | Adjusts `--density-pad-y/x`, `--density-card`, `--density-gap`, `--density-row-y`; preserves `44px` `--target-min`. |
| `lang` | `"en"`, `"hi"`, `"ta"`, `"bn"`, `"ur"` | Activates script font stacks and automatic minimum `--text-*` floors (`14px`/`16px` Indic, `16px`/`18px` Urdu). |
| `dir` | `"ltr"`, `"rtl"` | Mirrors logical CSS properties (`inline-start` / `inline-end`); keeps SVG chart time-axes LTR. |

---

## 2. Exact CSS Custom Property Token Catalog (`src/tokens.css`)

`apps/web` CSS files **must** reference only these custom properties — never raw hex literals, never raw `px`/`pt` font sizes, and never inline `style={...}` attributes.

### 2.1 Surface Tokens
| Token | Role |
| :--- | :--- |
| `--page` | Outer page canvas background (warm cream in `research-light`, espresso brown in `research-dark`) |
| `--paper` | Elevated card, panel, and sheet surface |
| `--sand` | Secondary inset surface, subtle strip, and chip/tag fill |
| `--field` | Form input, select, and textarea background |
| `--espresso` / `--band` | Inverse dark editorial header/opening band surface |
| `--table-head` | Table header row fill |
| `--hover-fill` / `--active-fill` | Interactive row/control hover and active background |
| `--selected-fill` | Selected row, tab, or filter surface |
| `--disabled-fill` | Disabled control fill |
| `--peach-soft` | Soft warm highlight wash (e.g., callouts, active stage background) |
| `--hold-wash` | Destructive / blocked / failed gate wash |
| `--tooltip` | Floating tooltip background |
| `--scrim` | Modal/drawer backdrop scrim |
| `--shadow-float` | Single floating-layer shadow (popovers, drawers, dialogs only) |

### 2.2 Ink & Foreground Tokens
| Token | Role |
| :--- | :--- |
| `--ink` | Primary body and heading text |
| `--muted` | Secondary metadata, axis ticks, captions, helper copy |
| `--on-espresso` / `--on-band` | Primary text on `--espresso` / `--band` surfaces |
| `--on-espresso-muted` / `--on-band-muted` | Secondary text on dark band surfaces |
| `--on-primary` | Text/icon on `--primary` buttons |
| `--on-danger` | Text/icon on `--danger` buttons |
| `--on-peach` / `--on-rust` | Text/icon on `--peach` or `--rust` fills |
| `--on-table-head` | Text inside `--table-head` |
| `--on-tooltip` | Text inside `--tooltip` |
| `--footer-heading` | Section headings inside inverse footers |

### 2.3 Accent, Interactive & Semantic Tokens
| Token | Role |
| :--- | :--- |
| `--primary`, `--primary-hover`, `--primary-active` | Primary CTA fill states |
| `--rust`, `--rust-dark` | Editorial accent, active indicator, link color |
| `--peach`, `--band-accent` | Warm highlight on dark bands and measured data accents |
| `--hold`, `--danger`, `--danger-hover` | Blocked / revoked / failed gate / destructive action color |
| `--link`, `--link-hover`, `--link-on-sand` | Hyperlink states |
| `--selected-line` | Border/underline on selected item |
| `--focus`, `--ring` | Keyboard focus color and `3px solid var(--focus)` focus ring (`4px` in high contrast) |

### 2.4 Border & Stroke Tokens
| Token | Role |
| :--- | :--- |
| `--line`, `--line-strong` | Hairline dividers and emphasized borders |
| `--control-border` | Input, button, and checkbox borders |
| `--card-line`, `--card-line-hover` | Card outline at rest and hover |
| `--edge`, `--band-line`, `--table-edge` | Structural edges (cards, bands, tables) |
| `--hover-rule`, `--toast-edge` | Row hover indicator rule (critical in dark/pitch) and toast border |
| `--stroke-hair` (`1px`), `--stroke-tag` (`1.3px`), `--stroke-board` (`1.5px`), `--stroke-rule` (`2px`), `--stroke-edge-research` (`4px`), `--stroke-edge-pitch` (`5px`) | Standardized border/SVG stroke widths |

### 2.5 Data Visualization & Chart Tokens
| Group | Tokens |
| :--- | :--- |
| Core marks | `--mark-1`, `--mark-2`, `--mark-3`, `--mark-on`, `--unit` |
| Categorical (max 5 + Other) | `--cat-1`, `--cat-2`, `--cat-3`, `--cat-4`, `--cat-5`, `--cat-other` |
| Sequential ramp (6 steps) | `--seq-1`, `--seq-2`, `--seq-3`, `--seq-4`, `--seq-5`, `--seq-6` |
| Diverging ramp (7 steps) | `--div-1`, `--div-2`, `--div-3`, `--div-4`, `--div-5`, `--div-6`, `--div-7` |

### 2.6 Typography & Mandatory `--text-*` Size Tokens
| Group | Tokens |
| :--- | :--- |
| Font stacks | `--font-display`, `--font-body`, `--font-label`, `--font-mono`, `--font-devanagari`, `--font-devanagari-title`, `--font-tamil`, `--font-tamil-body`, `--font-bengali`, `--font-bengali-body`, `--font-urdu`, `--font-nastaliq` |
| Label / Display / Mono sizes | `--text-floor` (`13px`), `--text-13`, `--text-14`, `--text-15`, `--text-16`, `--text-17`, `--text-18`, `--text-19`, `--text-20`, `--text-21`, `--text-22`, `--text-24`, `--text-26`, `--text-28`, `--text-30`, `--text-32`, `--text-34`, `--text-36`, `--text-38`, `--text-40`, `--text-44`, `--text-48`, `--text-52`, `--text-54`, `--text-60`, `--text-64`, `--text-128` |
| Body sizes (script-floor aware) | `--text-body-14`, `--text-body-15`, `--text-body-16`, `--text-body-17` |
| Print sizes | `--text-print-10`, `--text-print-11`, `--text-print-12` |
| Fluid type scale | `--type-display-xl-{font,size,line,weight}`, `--type-display-l-*`, `--type-display-m-*`, `--type-headline-1-*`, `--type-headline-2-*`, `--type-body-l-*`, `--type-body-*`, `--type-ui-label-*`, `--type-eyebrow-{font,size,line,weight,tracking}`, `--type-caption-*`, `--display-tracking`, `--title-tracking` |

### 2.7 Spacing, Radii, Motion & Layering Tokens
| Group | Tokens |
| :--- | :--- |
| Spacing (`8px` grid) | `--space-1` (`8px`) through `--space-8` (`64px`), `--gutter-phone` (`16px`), `--wrap-research` (`72rem`), `--measure` (`68ch`), `--target-min` (`44px`) |
| Radii | `--radius`, `--radius-inner`, `--radius-research` (`6px`), `--radius-pitch` (`0px`), `--radius-mark` (`4px`), `--radius-pill` (`999px`), `--radius-disc` (`50%`) |
| Motion | `--motion-press` (`80ms`), `--motion-quick` (`120ms`), `--motion-fast` (`150ms`), `--motion-rest` (`160ms`), `--motion-base` / `--motion-standard` (`200ms`), `--motion-success` (`240ms`), `--motion-gentle` (`250ms`), `--motion-slow` (`300ms`), `--motion-emphasis` (`320ms`), `--motion-slower` (`500ms`), `--motion-spin` (`1000ms`); `--ease-standard`, `--ease-enter`, `--ease-exit`, `--ease-state`, `--state-transition` |
| Z-index | `--z-sticky` (`20`), `--z-float` (`20`), `--z-sheet` (`40`), `--z-toast` (`50`), `--z-dialog` (`60`) |

---

## 3. Component Mapping Table: `@mehtama1234/signal-desk-ui` → Auralis OS Workspaces

| Auralis OS Workspace | UI Need in `apps/web` | Existing `@mehtama1234/signal-desk-ui` Components | Import Entrypoint |
| :--- | :--- | :--- | :--- |
| **Global Shell & Chrome** | Top nav, workspace tabs, theme/density/contrast controls, toast notifications, responsive layout, epistemic badges | `Header`, `Footer`, `Tabs`, `Breadcrumb`, `Banner`, `ToastProvider`, `useToast`, `StatusTag`, `Badge`, `GapMark`, `BoundaryNote`, `ProvenanceLine`, `PlacesLayout`, `StickyBar`, `Button`, `ToggleGroup`, `CommandPalette` | `@mehtama1234/signal-desk-ui` |
| **Global Traceability Drawer** (`? Why` on every screen) | Slide-over panel showing 5-Rung Why-Ladder, pinned SHA-256 provenance, lab verification proof, and deep-survey excerpts | `Drawer`, `Disclosure`, `Accordion`, `StepChain`, `BoundaryNote`, `ProvenanceLine`, `ClaimStateMark` *(core)*; `EvidenceLadder`, `EvObject`, `ProjectLab`, `WrittenBrief` *(boards)* | `@mehtama1234/signal-desk-ui` + `/boards` |
| **`/` Platform Command Center** | Opening overview band, 4-layer Platform Spine health, 5 Product North-Star KPI cards, 3-Horizon Roadmap progress | `OpeningBand`, `BandFigure`, `Card`, `FindingCard`, `StatStrip`, `KeyFigure`, `FigureBar`, `StepChain`, `Progress` *(core)*; `ProcessLanes`, `ConnectionGraph` *(charts)*; `FreshnessList` *(quality)* | `@mehtama1234/signal-desk-ui`, `/charts`, `/quality` |
| **`/duplex` Auralis Duplex Studio** | Turn-taking state machine (`Idle → UserSpeaking → PauseEvaluating → AgentThinking → AgentSpeaking → BargeInCheck`), `< 300 ms` latency waterfall, `75 Hz` vs `12.5 Hz` token toggle, live dialogue & tool-call inspector | `StepTrack`, `ToggleGroup`, `Switch`, `ListenPill`, `DockedPlayer`, `StatStrip`, `TwoClocks` *(core)*; `StateMachine`, `Waterfall`, `Bullet`, `Sparkline` *(charts)*; `ChatThread`, `MessageBubble`, `TaskProgress`, `ApprovalCard` *(agent)*; `LogViewer`, `RecordInspector` *(devtools)* | `@mehtama1234/signal-desk-ui`, `/charts`, `/agent`, `/devtools` |
| **`/hear` Auralis Hear Acoustic Cockpit** | `10 / 25 / 64 ms` STFT selector, SNR gain meters, before/after comparison, 360° spatial polar/radar view, `< 10 ms` wearable latency gauge, audio playback | `ToggleGroup`, `Slider`, `KeyFigure`, `ScaledBars`, `InsideBars`, `Progress` *(core)*; `Bullet`, `ScoreRadar`, `HeatGrid`, `LineChart`, `Dumbbell` *(charts)*; `MediaPlayer`, `useMediaClock` *(media)*; `BeforeAfter` *(time)* | `@mehtama1234/signal-desk-ui`, `/charts`, `/media`, `/time` |
| **`/care` Auralis Care Clinical & Inclusive Workbench** | Standard vs Atypical speech parity bars (Lab 06 `6.7x` gap closure), longitudinal biomarker trend with confidence bands, SNR confound check, accessible high-contrast & density controls | `Card`, `Table`, `StatStrip`, `BoundaryNote`, `GapMark`, `Banner`, `Switch` *(core)*; `Dumbbell`, `BarChart`, `RangeChart`, `FanChart`, `LineChart`, `FalsifierGauge` *(charts)*; `AnomalyTable`, `AnomalyTag` *(quality)*; `DisplaySettings` *(workspace)* | `@mehtama1234/signal-desk-ui`, `/charts`, `/quality`, `/workspace` |
| **`/bridge` Auralis Bridge Multilingual & Code-Switch Console** | Split-stream code-switch transcript with inline language badges, critical-entity lock highlights (Lab 03), confidence-filter fairness slider (Lab 07 `28.7% → 2.6%` erasure prevention), Indic/Urdu script floors | `Slider`, `ToggleGroup`, `ChipGroup`, `Card`, `Table`, `BoundaryNote` *(core)*; `LanguagePicker`, `DraftTranslationMark`, `LANGUAGES`, `SCRIPT_FLOORS` *(languages)*; `BarChart`, `SlopeChart`, `StackedArea` *(charts)*; `SurenessStrip`, `AnswerCompare` *(agent)* | `@mehtama1234/signal-desk-ui`, `/languages`, `/charts`, `/agent` |
| **`/shield` Auralis Shield Trust & Eval Control Plane** | Codec-shift deepfake stress tester (Clean / G.711 / Opus — Lab 08), cryptographic Voice Consent Ledger (`grant`/`revoke` + `403` enforcement), 8-Gate Release Readiness Matrix (`labs/run_all_labs.py`) | `Table`, `Dialog`, `CheckGrid`, `StatusTag`, `Badge`, `Banner`, `Button`, `ProvenanceLine` *(core)*; `EvidenceKindMatrix`, `HeatGrid`, `FalsifierGauge`, `BarChart` *(charts)*; `StandingGrants`, `GuardrailMessage`, `GuardrailOverride`, `RetentionPolicy`, `RunMonitor` *(admin)*; `LineageGraph`, `SchemaDiff`, `AnomalyTable` *(quality)* | `@mehtama1234/signal-desk-ui`, `/charts`, `/admin`, `/quality` |

> **Note on AudioWorklet & Spectrogram `<canvas>`:** Browser Web Audio (`AudioWorkletNode`) capture/playout and high-FPS FFT spectrograms live in `apps/web/src/audio/` and paint onto `<canvas>` by reading computed CSS custom properties (`getComputedStyle(el).getPropertyValue('--seq-1')` .. `--seq-6`, `--paper`, `--ink`, `--rust`) — never hardcoded hex colors.

---

## 4. Extension Blueprint: Adding Signal-to-Product Primitives to `signal-desk-ui`

Before adding new components to `signal-desk-ui`, `apps/web` can immediately compose the existing kit primitives listed in Section 3. When promoting the five recurring Auralis OS Signal-to-Product patterns into reusable kit components in `signal-desk-ui`, follow every rule in `signal-desk-ui/AGENTS.md` and `RULES.md`.

### 4.1 Component Placement & Area Entrypoints (Never `src/core.ts`)

`size-budget.json` strictly caps `core` at **106 kB** gzip and `css-core` at **38 kB** gzip. None of these domain primitives may enter `src/core.ts`; each goes into its owning area entrypoint:

| New Primitive | Target Area & Entrypoint | Composes Existing Kit Parts | Current Area Budget (`size-budget.json`) | Key Props & Behavior |
| :--- | :--- | :--- | :---: | :--- |
| **`TraceabilityDrawer`** | `src/quality/` → `@mehtama1234/signal-desk-ui/quality` (or `src/research/` → `/boards`) | `Drawer`, `StepChain`, `ProvenanceLine`, `BoundaryNote`, `StatusTag`, `Disclosure` | `quality`: `45 kB` | Opens from any `? Why` trigger; renders 5-Rung Why-Ladder, pinned `source_sha256`, `inspection_scope`, lab pass/fail badge, and `claims_allowed` guard banner. |
| **`EvalGateMatrix`** | `src/quality/` → `@mehtama1234/signal-desk-ui/quality` | `CheckGrid`, `Table`, `StatusTag`, `GapMark`, `Badge` | `quality`: `45 kB` | Renders N release-blocking gates (e.g., 8 fundamental-limit labs) with pass/hold/not-checked marks, measured metric vs threshold, and signed `EvalReport` SHA-256 receipt. |
| **`LatencyWaterfallBar`** | `src/charts/` → `@mehtama1234/signal-desk-ui/charts` | `Waterfall`, `ChartFrame`, `ChartReadout`, `TextTable`, `StatusTag` | `charts`: `196 kB` | Compact horizontal stacked/waterfall latency bar for real-time pipelines (e.g., `290 ms` vs `300 ms` SLA line) with per-stage keyboard readout and text twin. |
| **`StateMachineStrip`** | `src/charts/` (`src/diagrams/`) → `@mehtama1234/signal-desk-ui/charts` | `StateMachine`, `StepTrack`, `Badge` | `charts`: `196 kB` | Compact inline strip variant of `StateMachine` for live telemetry headers (active state pill, last transition trigger, transition latency ms, accessible `aria-live="polite"`). |
| **`ConsentLedgerTable`** | `src/admin/` → `@mehtama1234/signal-desk-ui/admin` | `Table`, `StandingGrants`, `Dialog`, `StatusTag`, `MaskedKey`, `GuardrailMessage` | `admin`: `77 kB` | Displays speaker/actor consent grants (`scope`, `expires_at`, `signature` hash, `active`/`revoked` status) with safe-first confirm `Dialog` (`"Keep grant"` / `"Revoke now"`) and instant audit row update. |

### 4.2 Shared Words Pattern (`words.ts` & `src/content/<area>-words.ts`)

Per `signal-desk-ui/AGENTS.md`:
1. **Never** type shared UI labels inline inside component TSX, and **never** add area-specific words to `src/content/words.ts` (core).
2. Add new shared strings to the owning area's words module:
   - `src/content/quality-words.ts` (for `TraceabilityDrawer`, `EvalGateMatrix`)
   - `src/content/diagram-words.ts` (for `StateMachineStrip`)
   - `src/content/admin-words.ts` or `ADMIN` in `src/content/words.ts` (for `ConsentLedgerTable`)
3. Document every new shared string in `docs/words/<area>.md`.
4. Run `npm run gen` to regenerate `src/content/words-areas.ts` and `WORDS.full.md` (never edit generated files by hand).
5. Re-export the area words from the area's `index.ts` (e.g., `src/quality/index.ts`); `@mehtama1234/signal-desk-ui/words` automatically exposes them for server code.

### 4.3 Mandatory Compliance Rules (`AGENTS.md`, `RULES.md`, `tests/helpers/lint.ts`)

1. **Zero Banned Words:** `tests/lint.test.tsx` fails the build if any file in `src/`, `gallery/`, `tests/`, `docs/`, `changes/`, or root markdown contains any word in `BANNED` (`tests/helpers/lint.ts`):
   > `prove`, `proven`, `deployed`, `journey`, `transform`, `unlock`, `leverage`, `harness`, `cutting-edge`, `world-class`, `seamless`, `synergy`, `paradigm`, `robust`, `empower`
   - Use plain-language replacements: e.g., `verified` / `measured` (instead of *proven*), `in production` / `active` (instead of *deployed*), `resilient` / `reliable` (instead of *robust*), `convert` / `turn into` (instead of *transform*).
2. **Zero Hex & Zero Inline Styles:** Component CSS uses only `src/tokens.css` variables (`var(--paper)`, `var(--ink)`, `var(--line)`, etc.) and `--text-*` size tokens (never raw `px`/`pt` font sizes, so Tamil/Bengali/Hindi/Urdu script floors apply automatically). No `style={{ ... }}` attributes (CSP `style-src 'self'` rule).
3. **Logical Properties & Accessibility:** Use `margin-inline`, `padding-inline`, `border-inline-start` for RTL (`dir="rtl"`); minimum `44px` interactive targets (`--target-min`); dual-encoded status (line style/shape + text, never color alone); dialog buttons named by concrete result (`"Keep grant"` / `"Revoke now"`, never `"Cancel"` / `"OK"`).
4. **Canvas-First & Board Parity:** Design/approve the board on the Claude Design canvas first, register in `design/UNPUBLISHED.txt` and `design/coverage/<Name>.json`, add a changelog fragment in `changes/unreleased/<slug>.md` (never edit `CHANGELOG.md` directly), and work in a dedicated git worktree/branch.

### 4.4 Pre-Handoff Verification Commands in `signal-desk-ui`

```sh
npm run gen           # regenerate words-areas.ts, boards/index.ts, canvas.json
npm run typecheck     # strict TS check
npm test              # vitest: render, axe a11y, keyboard, fontsize, lint (banned words + inline styles)
npm run build         # dist/ ESM + CJS + types + css/ + tokens
npm run size          # enforce size-budget.json across all entrypoints
npm run build:gallery # gallery bundle verification
```
