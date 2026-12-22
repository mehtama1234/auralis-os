# Auralis OS (`mehtama1234/auralis-os`) — Speech Intelligence Platform & Research Atlas

**Live Research Atlas:** https://mehtama1234.github.io/speech-conferences-2026/  
**Live Interactive Studio:** [`publish/studio/index.html`](publish/studio/index.html)

**Auralis OS** (`mehtama1234/auralis-os`, hosted in `speech-conferences-2026`) is a physics-aware, full-duplex, inclusive, and verifiable speech intelligence platform built on top of a pinned research corpus of **INTERSPEECH 2025** and **ICASSP 2026**. Every product route, FastAPI endpoint, SDK client, and evaluation gate traces back to **8 Themes, 34 Subthemes, 72 Concepts with Deep 5-Whys, 24 Trends -> 72 Subtrends, 8 Custom 2.5D Plates**, and **8 Deterministic Zero-GPU Labs (`8/8 PASS`)**.

> **Epistemic Boundary (`AGENTS.md`):** Local backend engines run in explicit `deterministic_zero_gpu` verification mode and are never mislabeled as live GPU model inference. All MML plain-language synthesis packets retain `review_status: "draft_awaiting_meaning_review"` and `claims_allowed: false` until human Meaning Review.

---

## Executive Reading Room & Publication Kit

- **Standalone Coffee & Cream HTML Editions ([`publish/studio/html/`](publish/studio/html/)):**
  - Findings Atlas: [`publish/studio/html/findings-atlas.html`](publish/studio/html/findings-atlas.html)
  - Speech Whitepaper (HTML): [`publish/studio/html/whitepaper.html`](publish/studio/html/whitepaper.html)
  - Conference Keynote Deck (HTML): [`publish/studio/html/keynote-deck.html`](publish/studio/html/keynote-deck.html)
- **PDF Whitepaper:** [`research/whitepapers/AURALIS_SPEECH_SOTA_WHITEPAPER.pdf`](research/whitepapers/AURALIS_SPEECH_SOTA_WHITEPAPER.pdf)
- **PPTX Keynote Deck:** [`research/decks/AURALIS_CONFERENCE_KEYNOTE_DECK.pptx`](research/decks/AURALIS_CONFERENCE_KEYNOTE_DECK.pptx)
- **8 Custom 2.5D Editorial Plates:** [`publish/studio/illustrations/25d/`](publish/studio/illustrations/25d/) (`01.jpg` through `08.jpg`)
- **8 Deep Surveys:** [`research/deep-surveys/`](research/deep-surveys/) (`01-sound-bodies-rooms.md` through `08-evidence-safety-deployment.md`)
- **OpenAPI Specification:** [`docs/openapi.json`](docs/openapi.json)

---

## The 5 Product North Stars & Shared 4-Layer Spine

All five products share the same FastAPI BFF (`services/api-bff/`), typed schemas (`packages/audio-schemas/`), evaluation suite (`packages/eval-sdk/`), TypeScript & Python SDKs (`packages/auralis-sdk/`), and CLI (`packages/auralis-cli/`):

| Product | Route | Core Capability | Lab Anchor |
| :--- | :--- | :--- | :--- |
| **[Auralis Duplex](vision/products/01-duplex-voice-copilot.md)** | `/duplex` | Sub-300 ms semantic turn-taking, `< 30 ms` barge-in, `12.5 Hz` speech tokens, critical-entity guard | Labs 03, 04, 05 |
| **[Auralis Hear](vision/products/02-spatial-hearable-cockpit.md)** | `/hear` | `10/25/64 ms` STFT resolution, spectral gating SNR gain, 360° spatial beamforming, `< 10 ms` wearable loop | Labs 01, 02 |
| **[Auralis Care](vision/products/03-inclusive-clinical-companion.md)** | `/care` | Disaggregated atypical-speech parity (closing the `6.7x` gap) and longitudinal biomarker drift with SNR confound checks | Lab 06 |
| **[Auralis Bridge](vision/products/04-borderless-voice-translator.md)** | `/bridge` | Code-switch-native translation and stratified accent-fairness curation (preventing `28.7% -> 2.6%` erasure) | Lab 07 |
| **[Auralis Shield](vision/products/05-trust-eval-control-plane.md)** | `/shield` | Cryptographic Voice Consent Ledger (`grant`/`revoke` with instant `403` enforcement), codec-shift deepfake verification, and 8-gate release readiness | Lab 08 |

---

## Quickstart & One-Command Verification

Run the full Zero-GPU verification suite (all **8/8 labs**, **Eval SDK**, **API BFF**, **TypeScript SDK**, **Python SDK**, and **CLI** tests):

```bash
make verify-all
```

Run the end-to-end production stack smoke check:

```bash
make smoke-prod
```

Start the FastAPI BFF & WebSocket Audio Gateway locally on port `8000`:

```bash
make dev-api
```

Or start the containerized API BFF via Docker Compose:

```bash
docker compose -f services/docker-compose.yml up
```

Key endpoints once running:
- `GET http://localhost:8000/healthz` — Liveness probe and deterministic mode status
- `GET http://localhost:8000/readyz` — Readiness probe and SQLite control-plane status
- `GET http://localhost:8000/api/v1/platform/overview` — Platform capabilities and 8-lab verification summary
- `GET http://localhost:8000/api/v1/research/traceability` — Live taxonomy, trends, architectures, and MML links

---

## Pinned Research Foundation (INTERSPEECH 2025 & ICASSP 2026)

- **INTERSPEECH 2025:** 1,179 paper pages, 1,179 abstracts, zero source failures, 1,179 analyst-reviewed semantic dispositions (1,075 confirmed speech assignments and 104 explicit scope rejections), and 469 full-paper D3 analyses.
- **ICASSP 2026:** 3,864 D1/D2 paper records with 3,864 analyst-reviewed semantic dispositions (434 confirmed speech assignments, 3,429 explicit rejections, and 1 unresolved metadata-only record). Speech is ~15% of ICASSP; title-only D1 records are labeled explicitly rather than treated as full-paper analysis.
- **Key Reports:**
  - [First-Principles Taxonomy (`reports/SPEECH_FIRST_PRINCIPLES_TAXONOMY.md`)](reports/SPEECH_FIRST_PRINCIPLES_TAXONOMY.md)
  - [First-Principles Reading Paths (`reports/SPEECH_FIRST_PRINCIPLES_READING_PATHS.md`)](reports/SPEECH_FIRST_PRINCIPLES_READING_PATHS.md)
  - [Atlas Index (`reports/SPEECH_ATLAS_INDEX.md`)](reports/SPEECH_ATLAS_INDEX.md)
  - [Concept-Family Crosswalk (`reports/SPEECH_CONCEPT_FAMILY_CROSSWALK.md`)](reports/SPEECH_CONCEPT_FAMILY_CROSSWALK.md)
  - [Deep Paper Analyses (`reports/INTERSPEECH_2025_DEEP_PAPER_ANALYSES.md`)](reports/INTERSPEECH_2025_DEEP_PAPER_ANALYSES.md)

---

## Repository Documentation

- **[System Architecture (`ARCHITECTURE.md`)](ARCHITECTURE.md)** — 4-layer platform spine, FastAPI BFF, SDK/CLI packages, static studio, Docker & Kubernetes manifests.
- **[Repository Map (`REPO_MAP.md`)](REPO_MAP.md)** — Agent-ready folder inventory and exact `Makefile` / script rebuild commands.
- **[Contributing Guide (`CONTRIBUTING.md`)](CONTRIBUTING.md)** — Plain-language rules, development workflow, and verification commands.
- **[Security Policy (`SECURITY.md`)](SECURITY.md)** — `X-API-Key` authentication, rate limiting, WAV upload size limits, Voice Consent Ledger, non-root container posture, and vulnerability reporting.
- **[Plain-Language & First-Principles Standard (`AGENTS.md`)](AGENTS.md)** — Evidence pinning, 5-Rung Why-Ladder, and 3-Layer MML standards.
- **[Vision & North Star Docs (`vision/`)](vision/PLATFORM_NORTH_STAR.md)** — [`LONG_TERM_GOAL.md`](vision/LONG_TERM_GOAL.md), [`PLATFORM_NORTH_STAR.md`](vision/PLATFORM_NORTH_STAR.md), [`SYSTEM_ARCHITECTURE.md`](vision/SYSTEM_ARCHITECTURE.md), and [`CODEX_HANDOFF.md`](vision/CODEX_HANDOFF.md).
