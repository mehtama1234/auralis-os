# Codex Engineering Build & Handoff Playbook — Auralis OS

> **Purpose:** This document is a complete, self-contained engineering handoff for **Codex** (or any autonomous coding agent/team) to build **Auralis OS** — both backend and frontend — directly inside this repository while keeping 100% of the pinned speech research foundation intact.

---

## 1. Mandatory Guardrails (Read Before Writing a Single Line of Code)

1. **DO NOT Break Existing Research Verification Assets:**
   - Do **not** delete, move, or modify root `build_*_d3_*.py` scripts, `verify_speech_atlas.py`, `data/interspeech-2025-pdfs/`, or existing `research/deep-surveys/`, `mml/`, `labs/`, or `reports/` files unless an explicit manifest-update task is authorized.
   - After every wave, run `python3 labs/run_all_labs.py` and confirm **8/8 PASS**.
2. **Follow `AGENTS.md` Epistemic Discipline:**
   - Never fabricate benchmark numbers or claim a mock/deterministic adapter is a live GPU model. Label deterministic adapters clearly as `mode: "deterministic_zero_gpu"` and live model backends as `mode: "live_model"`.
   - Keep `review_status: "draft_awaiting_meaning_review"` and `claims_allowed: false` on all draft MML JSON packets.
3. **Zero-GPU Local-First Rule:**
   - The entire platform (`services/` + `apps/web/`) MUST boot and pass all integration tests locally on CPU with **zero paid API keys** by using deterministic adapters grounded in `labs/lab01..08` math, while exposing clean plugin interfaces (`AcousticBackend`, `CodecOrchestratorBackend`, `ShieldVerifierBackend`) so real GPU/cloud models can be swapped in via environment variables.

---

## 2. Safe Repository Rename Checklist (Optional — Execute When Promoting Repo)

When renaming GitHub repo `mehtama1234/speech-conferences-2026` → `mehtama1234/auralis-speech-platform`:
1. Rename the repo in GitHub Settings (GitHub automatically redirects old clone/web URLs).
2. Update local git remote: `git remote set-url origin https://github.com/mehtama1234/auralis-speech-platform.git`.
3. Update `domain_id` or add `"product_platform": "auralis-speech-platform"` in `signal-desk.json` (keep `drive_subfolder` aligned if you want Drive sync to stay in the existing folder without duplicating).
4. Update top-level `README.md` so **Auralis OS** is the front door, with a clear **"Research Foundation (`research/`, `mml/`, `labs/`, `reports/`)"** section linking directly to the INTERSPEECH 2025 / ICASSP 2026 corpus.
5. Verify `.github/workflows/verify.yml` and `.github/workflows/signal-desk.yml` still pass cleanly.

---

## 3. Target Implementation Directory Tree (New Folders Only)

Codex should create **only** these new top-level directories (leaving existing research folders untouched):

```text
packages/
├── audio-schemas/                 # Shared Pydantic v2 + TypeScript types (generated or mirrored)
│   ├── python/auralis_schemas/    # SessionConfig, TurnStateEvent, AcousticMetrics, EvalReport, ConsentGrant
│   └── ts/src/index.ts            # Matching TypeScript interfaces for apps/web
└── eval-sdk/                      # Wraps labs/lab01..08 + live model eval adapters
    ├── auralis_eval/runner.py     # Runs 8 gates -> signed EvalReport JSON
    └── tests/test_eval_sdk.py

services/
├── api-bff/                       # FastAPI main app (REST + WebSocket + SSE)
│   ├── app/
│   │   ├── main.py                # FastAPI entrypoint, CORS, /healthz, routers
│   │   ├── routers/
│   │   │   ├── platform.py        # /api/v1/platform/overview, /api/v1/research/traceability
│   │   │   ├── sessions.py        # /api/v1/sessions + /ws/v1/audio/{session_id}
│   │   │   ├── hear.py            # /api/v1/hear/enroll, /api/v1/hear/process-frame
│   │   │   ├── care.py            # /api/v1/care/profiles, /checkins, /parity-report
│   │   │   ├── bridge.py          # /api/v1/bridge/curation-audit
│   │   │   └── shield.py          # /api/v1/shield/verify, /consent, /evals/run
│   │   ├── engines/
│   │   │   ├── acoustic_dsp.py    # Layer A: STFT (10/25/64ms), spectral gating, beam sim (Lab 01 & 02)
│   │   │   ├── codec_duplex.py    # Layers B & C: 75Hz/12.5Hz tokenizer, semantic EOT, entity guard (Lab 03-05)
│   │   │   ├── care_engine.py     # Layer D: Subgroup parity + longitudinal drift (Lab 06)
│   │   │   ├── bridge_engine.py   # Layer B/C: Code-switch span parser + accent curation audit (Lab 07)
│   │   │   └── shield_engine.py   # Layer D: Codec-shift verifier + SQLite ConsentGrant ledger (Lab 08)
│   │   └── db.py                  # SQLite/DuckDB local store (Postgres-compatible SQLAlchemy models)
│   ├── tests/                     # pytest suite covering every REST + WS endpoint
│   └── pyproject.toml
└── docker-compose.yml             # One-command dev boot (api-bff + web)

apps/
└── web/                           # Next.js (App Router) + React + TypeScript + Tailwind
    ├── src/
    │   ├── app/
    │   │   ├── layout.tsx         # Editorial shell + sidebar nav + Global Traceability Drawer
    │   │   ├── page.tsx           # / — Platform Command Center (Executive + Architect View)
    │   │   ├── duplex/page.tsx    # /duplex — Product 01 Studio
    │   │   ├── hear/page.tsx      # /hear — Product 02 Acoustic Cockpit
    │   │   ├── care/page.tsx      # /care — Product 03 Inclusive & Clinical Workbench
    │   │   ├── bridge/page.tsx    # /bridge — Product 04 Multilingual & Code-Switch Console
    │   │   └── shield/page.tsx    # /shield — Product 05 Trust, Consent & Eval Control Plane
    │   ├── components/
    │   │   ├── TraceabilityDrawer.tsx   # Live MML Why-Ladder + Lab Proof + Survey link drawer
    │   │   ├── LatencyWaterfall.tsx     # Sub-300 ms stacked bar chart
    │   │   ├── SpectrogramCanvas.tsx    # Real-time WebAudio / simulated before-after spectrogram
    │   │   ├── SpatialBeamRadar.tsx     # 360-degree interactive target-speaker radar
    │   │   └── EvalGateMatrix.tsx       # 8-Gate release readiness scorecard
    │   ├── hooks/
    │   │   └── useAuralisSession.ts     # WebSocket + AudioWorklet capture/playout hook
    │   └── lib/api.ts                   # Typed fetch client for services/api-bff
    ├── public/worklets/
    │   ├── pcm-capture-processor.js     # 20ms PCM capture AudioWorklet
    │   └── pcm-playout-processor.js     # <30ms barge-in flushable ring-buffer playout
    └── package.json
```

---

## 4. Ordered 6-Wave Implementation Plan for Codex

Execute strictly in wave order. Do not advance to the next wave until the current wave's **Acceptance Tests** pass 100%.

### Wave 0: Shared Contracts & Eval SDK (`packages/`)
- **Build:**
  1. `packages/audio-schemas` (Pydantic v2 models + matching TypeScript types for `SessionConfig`, `TurnStateEvent`, `AcousticMetrics`, `TranscriptDelta`, `ConsentGrant`, `EvalReport`, `CapabilityMatrix`).
  2. `packages/eval-sdk` wrapping `labs/lab01..08` so `run_all_gates()` returns a typed `EvalReport` with SHA-256 hash, timestamp, per-gate pass/fail, and exact verified lab takeaways.
- **Acceptance Tests:**
  - `pytest packages/eval-sdk/tests` passes `8/8` gates and matches `data/exports/lab-verification-results.json`.
  - `python3 labs/run_all_labs.py` remains `8/8 PASS`.

### Wave 1: Backend Core + Auralis Shield Control Plane (`services/api-bff`)
- **Build:**
  1. FastAPI `services/api-bff` reading `vision/capability-matrix.json`, `data/speech-first-principles-taxonomy.json`, `data/speech-trends.json`, `data/speech-architectures.json`, and `mml/01..08.json`.
  2. Implement `GET /api/v1/platform/overview` and `GET /api/v1/research/traceability`.
  3. Implement **Auralis Shield** (`/api/v1/shield/verify`, `/api/v1/shield/consent`, `/api/v1/shield/consent/{id}/revoke`, `/api/v1/evals/run`, `/api/v1/evals/latest`) backed by SQLite `consent_grants` & `eval_runs` tables and Lab 08's codec-shift math.
- **Acceptance Tests:**
  - `pytest services/api-bff/tests/test_shield.py` proves:
    - Granting consent allows synthesis; revoking consent immediately returns `403 ConsentRevoked`.
    - Phone-codec shift test reproduces uncalibrated FAR/FRR degradation vs calibrated recovery.
    - `/api/v1/evals/run` returns `8/8 PASS`.

### Wave 2: Real-Time Audio Gateway & Auralis Duplex Engine
- **Build:**
  1. WebSocket `/ws/v1/audio/{session_id}` handling binary PCM frames + JSON control events (`config_update`, `barge_in_hint`).
  2. `codec_duplex.py` implementing the **Turn-Taking State Machine** (`Idle → UserSpeaking → PauseEvaluating → AgentThinking → AgentSpeaking → BargeInCheck`), `300 ms` fixed timer vs semantic endpointing comparison (Lab 04), `75 Hz` vs `12.5 Hz` token-budget counter (Lab 05), and critical-entity guard (Lab 03).
- **Acceptance Tests:**
  - `pytest services/api-bff/tests/test_duplex_ws.py` opens a WebSocket session, streams synthetic audio frames, triggers a mid-thought pause and a barge-in interrupt, verifies `< 30 ms` playout-flush event, and verifies `12.5 Hz` mode reports `6x` lower token burn than `75 Hz`.

### Wave 3: Auralis Hear, Care & Bridge Backend Engines
- **Build:**
  1. `acoustic_dsp.py` + `/api/v1/hear/*` (STFT `10/25/64 ms` peak resolution from Lab 01, spectral gating SNR gain from Lab 02, 360° beam angle attenuation model).
  2. `care_engine.py` + `/api/v1/care/*` (encrypted profile creation requiring valid `ConsentGrant`, disaggregated parity report reproducing Lab 06's `6.7x` atypical-speech gap + simulated adapter recovery, longitudinal within-person drift check-ins).
  3. `bridge_engine.py` + `/api/v1/bridge/*` (code-switch span tagger, critical-entity lock, and confidence-threshold curation audit reproducing Lab 07's `28.7% → 2.6%` accent erasure vs stratified quota recovery).
- **Acceptance Tests:**
  - `pytest services/api-bff/tests/` passes all backend unit + integration tests with `>= 85%` route coverage.

### Wave 4: Frontend Platform Studio (`apps/web`)
- **Build:**
  1. Scaffold Next.js (App Router) + TypeScript + Tailwind in `apps/web` with the editorial dark-mode visual system (`Fraunces` display, `IBM Plex Sans` body, `JetBrains Mono` metrics).
  2. Build **Global Traceability Drawer (`TraceabilityDrawer.tsx`)** connected to `/api/v1/research/traceability` so every product page has `? Why` triggers showing the 5-Rung Why-Ladder, MML everyday words, and Lab Proof.
  3. Build all 6 routes:
     - `/` (Platform Command Center)
     - `/duplex` (Turn-Taking Visualizer + Latency Waterfall + AudioWorklet capture/playout + Token/Timer toggles)
     - `/hear` (Dual Spectrogram Canvas + `10/25/64 ms` selector + 360° Spatial Beam Radar)
     - `/care` (Disaggregated Parity Chart + Longitudinal Drift Trajectory + Pause-Tolerance accessibility slider)
     - `/bridge` (Code-Switch Transcript + Entity Lock + Accent-Fairness Threshold Slider)
     - `/shield` (8-Gate Eval Matrix + Codec-Shift Stress Tester + Live Consent Grant/Revoke Ledger)
- **Acceptance Tests:**
  - `npm run build` and `npm run lint` pass with zero TypeScript errors.
  - Playwright/smoke test confirms all 6 routes render with live data from `services/api-bff` and zero console errors.

### Wave 5: Integration, Documentation & CI Gate
- **Build:**
  1. Root `Makefile` (`make dev`, `make test`, `make verify-all`) and `services/docker-compose.yml`.
  2. Add GitHub Actions workflow `.github/workflows/auralis-platform-ci.yml` running: `labs/run_all_labs.py` + `pytest` (eval-sdk & api-bff) + `npm run build` (apps/web).
  3. Update `README.md` with clear quickstart instructions for both the **Auralis OS Platform** and the **Pinned Speech Research Foundation**.
- **Acceptance Tests:**
  - Single command `make verify-all` exits `0` cleanly.

---

## 5. Exact Handoff Prompt to Give Codex

You can paste the following prompt directly to Codex to kick off the build:

> **Prompt for Codex:**  
> "Read `AGENTS.md`, `vision/PLATFORM_NORTH_STAR.md`, `vision/SYSTEM_ARCHITECTURE.md`, `vision/capability-matrix.json`, all 5 specs in `vision/products/`, and `vision/CODEX_HANDOFF.md`. Execute `vision/CODEX_HANDOFF.md` strictly wave by wave (Wave 0 through Wave 5). Keep all existing research files (`research/`, `mml/`, `labs/`, `reports/`, `data/`, and root `verify_speech_atlas.py`) intact and passing. Use deterministic Zero-GPU adapters grounded in `labs/lab01..08` so the entire backend (`services/api-bff`) and frontend (`apps/web`) run locally with zero external API keys, while preserving clean interfaces for swapping live GPU models. Run every wave's acceptance tests before moving to the next wave, and report test outputs at the end."
