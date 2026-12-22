# Repository Map — Auralis OS (`mehtama1234/auralis-os`)

This map provides an agent-ready directory inventory and exact rebuild/verification commands for `/home/antigravity/mehtama1234/speech-conferences-2026`.

---

## Top-Level Directory Inventory

| Path | Purpose | Key Files & Artifacts |
| :--- | :--- | :--- |
| `apps/web/` | React + TypeScript + Vite Interactive Studio source | `package.json`, `src/` |
| `services/api-bff/` | Unified FastAPI BFF & WebSocket Audio Gateway | `app/main.py`, `app/config.py`, `app/container.py`, `app/db.py`, `app/observability.py`, `app/routers/`, `app/engines/`, `Dockerfile`, `tests/` |
| `packages/` | Shared schemas, Eval SDK, TS/Python SDKs, and CLI | `audio-schemas/`, `eval-sdk/`, `auralis-sdk/ts/`, `auralis-sdk/python/`, `auralis-cli/auralis_cli.py` |
| `labs/` | 8 Deterministic Zero-GPU verification labs | `lab01_sound_bodies_rooms.py` .. `lab08_evidence_safety_deployment.py`, `run_all_labs.py` |
| `publish/` | Published GitHub Pages site, Studio, and Standalone HTML editions | `index.html`, `theme-1.html`..`theme-8.html`, `studio/index.html`, `studio/html/findings-atlas.html`, `studio/html/whitepaper.html`, `studio/html/keynote-deck.html`, `studio/illustrations/25d/01.jpg`..`08.jpg` |
| `research/` | Executive PDF whitepaper, PPTX keynote deck, and 8 deep surveys | `whitepapers/AURALIS_SPEECH_SOTA_WHITEPAPER.pdf`, `decks/AURALIS_CONFERENCE_KEYNOTE_DECK.pptx`, `deep-surveys/01-*.md`..`08-*.md` |
| `reports/` | Corpus-level taxonomy, reading paths, crosswalks, and D3 paper analyses | `SPEECH_FIRST_PRINCIPLES_TAXONOMY.md`, `SPEECH_ATLAS_INDEX.md`, `INTERSPEECH_2025_DEEP_PAPER_ANALYSES.md`, `ICASSP_2026_SEMANTIC_REVIEW_QUEUE.md` |
| `mml/` | Mental-Model-Lab plain-language synthesis packets | JSON and rendered brief artifacts |
| `data/` | Pinned INTERSPEECH 2025 & ICASSP 2026 metadata and taxonomy JSON | Structured corpus indices and trend data |
| `scripts/` | Build, snapshot export, OpenAPI, Why-Ladder, smoke, and site scripts | `why_ladder.py`, `export_web_snapshot.py`, `export_openapi.py`, `smoke_production_stack.py`, `build_course_whitepaper_deck.py`, `site/build_site.py`, `site/check_site.py`, `site/clarity_audit.py` |
| `site/` | Board Kit static site source and design definitions | `design/`, `kit/` |
| `vision/` | Platform North Star, System Architecture, and 5 Product North Star specs | `PLATFORM_NORTH_STAR.md`, `SYSTEM_ARCHITECTURE.md`, `LONG_TERM_GOAL.md`, `CODEX_HANDOFF.md`, `products/01-*.md`..`05-*.md` |
| `docs/` | API specification and cloud runbooks | `openapi.json`, `CLOUD_DEPLOY.md` |
| `infra/` | Kubernetes deployment manifests | `k8s/auralis-deployment.yaml` |
| `.github/workflows/` | CI/CD, verification, radar refresh, and Pages deployment | `auralis-platform-ci.yml`, `ci.yml`, `verify.yml`, `signal-desk.yml`, `refresh-radar.yml`, `deploy-pages.yml` |

---

## Root Operational & Documentation Files

- `README.md` — Platform overview, 5 product north stars, quickstart, and corpus summary.
- `ARCHITECTURE.md` — 4-layer spine, FastAPI BFF, SDKs, static studio, and container topology.
- `CONTRIBUTING.md` — Plain-language standard, workflow, and verification commands.
- `SECURITY.md` — Authentication, rate limits, WAV upload caps, Voice Consent Ledger, and reporting.
- `AGENTS.md` — First-Principles Research + 5-Rung Why-Ladder + 3-Layer MML standard.
- `Makefile` — Standard entrypoints for local dev, builds, labs, tests, and smoke checks.
- `services/docker-compose.yml`, `fly.toml`, `render.yaml` — Container and hosted runtime configs.
- `GOAL.md`, `FIRST_PRINCIPLES_GOAL.md` — Corpus goals and plain-language depth standards.

---

## Exact Rebuild & Verification Commands

| Task | Command |
| :--- | :--- |
| Run full verification suite (labs + backend + TS/Python SDK + CLI) | `make verify-all` |
| Run production stack smoke check | `make smoke-prod` |
| Run all 8 Zero-GPU labs | `make verify-labs` |
| Run Eval SDK + API BFF pytest suite | `make test-backend` |
| Run TypeScript SDK tests | `make test-sdk` |
| Run Python SDK tests | `make test-python-sdk` |
| Run CLI tests | `make test-cli` |
| Start FastAPI BFF locally (`:8000`) | `make dev-api` |
| Start React Studio dev server | `make dev-web` |
| Rebuild & copy Studio into `publish/studio/` | `make publish-studio` |
| Export OpenAPI schema (`docs/openapi.json`) | `make export-openapi` |
| Rebuild Board Kit static site (`publish/`) | `python3 scripts/site/build_site.py` |
| Verify Board Kit links & clarity | `python3 scripts/site/check_site.py && python3 scripts/site/clarity_audit.py` |
| Validate a Why-Ladder packet | `python3 scripts/why_ladder.py validate <packet.json>` |
| Boot containerized API BFF (`:8000`) | `docker compose -f services/docker-compose.yml up` |
