# Long-Term Goal — Auralis OS × Signal Desk UI

> **Mission:** Transform this repository from a verified speech-conference research archive into **Auralis OS** — a unified, physics-aware, full-duplex, inclusive, and verifiable Speech Intelligence Platform whose **every product surface, backend engine, and evaluation gate** is directly traceable to pinned first-principles research, powered visually by **`@mehtama1234/signal-desk-ui`**.

---

## 1. The End-State North Star

When this long-term goal is complete, a single unified ecosystem connects three pillars seamlessly:

1. **Pinned Research & First-Principles Foundation (Already Complete — `speech-conferences-2026`)**
   - 8 Themes, 34 Subthemes, 72 Concepts (`data/speech-first-principles-taxonomy.json`)
   - 24 Cross-Arena SOTA Trends (`data/speech-trends.json`) & 5 Reference Architectures (`data/speech-architectures.json`)
   - 8 Enriched Deep Surveys (`research/deep-surveys/01..08.md`, 2,336–2,693 words each)
   - 8 Validated 5-Rung Why-Ladder + 3-Layer MML Briefs (`mml/01..08.json` / `.md`)
   - 8 Deterministic Zero-GPU Verification Labs (`labs/lab01..08`, `8/8 PASS`)
   - 24 NotebookLM Podcast Kit files synced in place to Google Drive (`Signal-Desk-NotebookLM/speech-conferences-2026`)

2. **Unified Backend, Real-Time Audio & Eval Spine (Completed — Waves 0–3)**
   - Shared Pydantic v2 + TypeScript contracts (`packages/audio-schemas/`)
   - Deterministic 8-Gate Eval SDK (`packages/eval-sdk/`, SHA-256 signed `EvalReport`)
   - FastAPI BFF + WebSocket Audio Gateway (`services/api-bff/`) powering all **5 Product North Stars**:
     - **Auralis Duplex** (`/duplex`) — Sub-300 ms semantic turn-taking, `< 30 ms` barge-in, `12.5 Hz` tokens, critical-entity guard
     - **Auralis Hear** (`/hear`) — `10/25/64 ms` STFT resolution, spectral gating SNR gain, 360° spatial beamforming, `< 10 ms` wearable loop
     - **Auralis Care** (`/care`) — Disaggregated atypical-speech parity (closing Lab 06's `6.7x` gap) + longitudinal biomarker drift with SNR confound checks
     - **Auralis Bridge** (`/bridge`) — Code-switch-native translation + stratified accent-fairness curation (preventing Lab 07's `28.7% → 2.6%` erasure)
     - **Auralis Shield** (`/shield`) — Cryptographic Voice Consent Ledger (`grant`/`revoke` with instant `403` enforcement), Lab 08 codec-shift deepfake verification, and 8-gate release readiness

3. **Signal Desk UI-Powered Frontend Studio & Kit Extensions (Active — Waves 4–5)**
   - Consume **`@mehtama1234/signal-desk-ui`** design tokens (`src/tokens.css`, typography, surfaces, cards, badges, tables, charts) with **zero hex hardcoding and zero inline styles** inside kit components.
   - Build **`apps/web/`** (Vite + React + TypeScript Platform Studio) exposing all **6 interactive workspaces** (`/`, `/duplex`, `/hear`, `/care`, `/bridge`, `/shield`) + a **Global Research-to-Product Traceability Drawer** wired live to `services/api-bff`.
   - Extend **`signal-desk-ui`** cleanly (on a dedicated branch following `signal-desk-ui/AGENTS.md`, `RULES.md`, `WORDS.md`, and `size-budget.json`) with reusable Signal-to-Product primitives (`TraceabilityDrawer`, `EvalGateMatrix`, `LatencyWaterfallBar`, `StateMachineStrip`, `ConsentLedgerTable`).
   - Ship end-to-end automated CI (`.github/workflows/auralis-platform-ci.yml`) verifying all 8 Zero-GPU labs, all backend pytest integration tests, and the frontend production build on every commit.

---

## 2. Teamwork Execution Tracks (End-to-End Delivery)

| Track | Role | Scope & Deliverables | Definition of Done |
| :--- | :--- | :--- | :--- |
| **Track A** | **Signal UI Kit Specialist** | Inspect & build `@mehtama1234/signal-desk-ui`, map existing components/tokens to Auralis OS needs, and write `vision/SIGNAL_DESK_UI_INTEGRATION.md` + reusable extension spec compliant with `signal-desk-ui/AGENTS.md`. | `signal-desk-ui` builds cleanly (`dist/` ready), exact component/token map documented, zero rule/lint violations. |
| **Track B** | **Auralis Web Studio Builder** | Build `apps/web/` (Vite + React + TypeScript) consuming `@mehtama1234/signal-desk-ui` tokens & components and wired live to `services/api-bff` across all 6 workspaces + Traceability Drawer + AudioWorklet/Spectrogram/Beam visualizations. | `npm run build` passes with zero TS errors; live smoke test against `services/api-bff` passes across all 6 views. |
| **Track C** | **Platform Integration & CI Lead** | Wire root `Makefile` (`make dev`, `make verify-all`), `.github/workflows/auralis-platform-ci.yml`, update `README.md`, run full end-to-end verification (`8/8` labs + `6/6` backend tests + frontend build), and push cleanly. | Single command `make verify-all` exits `0`; all work committed and pushed to `origin/master`. |

---

## 3. Non-Negotiable Quality Gates

1. **Zero Research Drift:** `labs/run_all_labs.py` must stay `8/8 PASS`; existing `research/`, `mml/`, `reports/`, `data/`, and `verify_speech_atlas.py` remain untouched.
2. **Epistemic Honesty (`AGENTS.md`):** Deterministic Zero-GPU engines are explicitly badged `Zero-GPU Verified Engine` (never mislabeled as live GPU inference); draft MML packets retain `claims_allowed: false`.
3. **Design System Fidelity (`signal-desk-ui/AGENTS.md`):** Use `@mehtama1234/signal-desk-ui` tokens and components rather than reinventing ad-hoc visual styles.
4. **Full-Stack Reproducibility:** Anyone cloning the repo can boot the backend + frontend and run the complete verification suite on CPU with zero paid API keys.
