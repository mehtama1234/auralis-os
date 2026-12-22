# Auralis OS — Unified Speech Intelligence Platform & Research Atlas

**Live Research Atlas:** https://mehtama1234.github.io/speech-conferences-2026/

**Auralis OS** is a physics-aware, full-duplex, inclusive, and verifiable Speech Intelligence Platform built directly on top of a pinned, evidence-bounded research corpus of **INTERSPEECH 2025** and **ICASSP 2026**. Every product surface, backend engine, and evaluation gate traces back to verified first-principles limits and deterministic Zero-GPU labs in this repository.

> **Epistemic Boundary (`AGENTS.md`):** Local backend engines run in explicit `deterministic_zero_gpu` verification mode (never mislabeled as live GPU model inference). All MML plain-language synthesis packets remain `draft_awaiting_meaning_review` (`claims_allowed: false`) until human Meaning Review.

---

## Architecture & Vision Docs

- **[Long-Term Goal (`vision/LONG_TERM_GOAL.md`)](vision/LONG_TERM_GOAL.md)** — End-state roadmap connecting pinned research, the FastAPI/Eval spine, and `@mehtama1234/signal-desk-ui`
- **[Platform North Star (`vision/PLATFORM_NORTH_STAR.md`)](vision/PLATFORM_NORTH_STAR.md)** — Strategic thesis, 6 fundamental limits, Shared 4-Layer Spine, and 5 Product North Stars
- **[System Architecture (`vision/SYSTEM_ARCHITECTURE.md`)](vision/SYSTEM_ARCHITECTURE.md)** — Service topology, WebSocket audio contracts, SQLite control plane, and latency budgets
- **[Codex Handoff (`vision/CODEX_HANDOFF.md`)](vision/CODEX_HANDOFF.md)** — Phased implementation plan, file contracts, and zero-breakage rules

---

## The 5 Product North Stars

All five products compose the same modular spine with live research-to-product traceability:

| Product | Route | Core Capability | Lab Anchor |
| :--- | :--- | :--- | :--- |
| **[Auralis Duplex](vision/products/01-duplex-voice-copilot.md)** | `/duplex` | Sub-300 ms semantic turn-taking, `< 30 ms` barge-in, `12.5 Hz` speech tokens, critical-entity guard | Labs 03, 04, 05 |
| **[Auralis Hear](vision/products/02-spatial-hearable-cockpit.md)** | `/hear` | `10/25/64 ms` STFT resolution, spectral gating SNR gain, 360° spatial beamforming, `< 10 ms` wearable loop | Labs 01, 02 |
| **[Auralis Care](vision/products/03-inclusive-clinical-companion.md)** | `/care` | Disaggregated atypical-speech parity (closing the `6.7x` gap) and longitudinal biomarker drift with SNR confound checks | Lab 06 |
| **[Auralis Bridge](vision/products/04-borderless-voice-translator.md)** | `/bridge` | Code-switch-native translation and stratified accent-fairness curation (preventing `28.7% → 2.6%` erasure) | Lab 07 |
| **[Auralis Shield](vision/products/05-trust-eval-control-plane.md)** | `/shield` | Cryptographic Voice Consent Ledger (`grant`/`revoke` with instant `403` enforcement), codec-shift deepfake verification, and 8-gate release readiness | Lab 08 |

---

## Shared 4-Layer Platform Spine

| Spine Layer | Responsibility | Verified Lab Anchors |
| :--- | :--- | :--- |
| **Layer A: Acoustic & Spatial Front-End** | Multi-mic capture, STFT windowing, spectral gating, spatial beamforming, target-speaker extraction | **Lab 01** (`25–64 ms` resolves tones merged at `10 ms`) · **Lab 02** (`+4.43 dB` SNR at `0 dB` input) |
| **Layer B: Low-Bitrate Token & Representation Core** | `12.5 Hz` speech tokenization, multilingual/accent-resilient encoders, context biasing | **Lab 03** (`10%` WER hides `100%` critical-entity error) · **Lab 05** (`6x` token reduction `75 Hz → 12.5 Hz`) |
| **Layer C: Full-Duplex & Expressive Action Engine** | Semantic turn-taking, interruptible barge-in, spoken tool-calling, expressive streaming synthesis | **Lab 04** (Semantic turn detection cuts false cutoffs `48.5% → 7.0%` at `310.0 ms` lag) |
| **Layer D: Trust, Personalization & Eval Control Plane** | Atypical-speech parity, longitudinal biomarkers, voice-consent ledger, codec-shift deepfake checks, 8-gate eval harness | **Lab 06** (`6.7x` atypical-speech gap) · **Lab 07** (`28.7% → 2.6%` accent erasure) · **Lab 08** (`1.15%` clean EER → `4.6%` FAR / `8.3%` FRR under codec shift) |

---

## Quickstart

Run the full Zero-GPU verification suite (all **8/8 labs** + **Eval SDK & API BFF pytest suite**):

```bash
make verify-all
```

Start the local FastAPI BFF & WebSocket Audio Gateway on port `8000`:

```bash
make dev-api
```

Or boot `api-bff` in one command via Docker Compose (mounts the repo root read-only for pinned research data and persists SQLite state in a named volume):

```bash
docker compose -f services/docker-compose.yml up
```

Key endpoints once running:
- `GET http://localhost:8000/healthz` — Service status & deterministic mode indicator
- `GET http://localhost:8000/api/v1/platform/overview` — Platform capabilities & 8-lab verification summary
- `GET http://localhost:8000/api/v1/research/traceability` — Live taxonomy, trends, architectures, and MML links

---

## Pinned Research Foundation (INTERSPEECH 2025 & ICASSP 2026)

This repository preserves an evidence-bounded conceptual atlas of **ICASSP 2026** and **INTERSPEECH 2025** alongside **8 Themes, 34 Subthemes, 72 Concepts, 24 Cross-Arena SOTA Trends, 5 Reference Architectures, 8 Deep Surveys, 8 Validated Why-Ladder + MML Briefs, and 8 Deterministic Zero-GPU Labs (`8/8 PASS`)**.

ICASSP publishes through IEEE Xplore, so most preserved ICASSP records are still D1 title-only; the atlas labels that boundary rather than presenting title matches as paper analysis.

The repository also contains the official ISCA **INTERSPEECH 2025** corpus: 1,179 paper pages, 1,179 abstracts, and zero source failures. It has 1,179 structured first-principles records, 1,179 analyst-reviewed semantic dispositions (1,075 confirmed speech assignments and 104 explicit scope rejections), and 469 captured full-paper D3 analyses. ICASSP has 3,864 D1/D2 paper records, 3,864 analyst-reviewed semantic dispositions (434 confirmed speech assignments, 3,429 explicit rejections, and one unresolved metadata-only case).

Key finding: ICASSP is "Acoustics, **Speech**, and Signal Processing" — a *broad* conference. Speech is only ~15% of it (image & video is larger). Within the speech slice, ASR leads, then music/sound-events, enhancement, self-supervised, speaker-verification/anti-spoofing.

### Research Pipelines

- ICASSP: `ingest_icassp.py -> mine_themes.py -> build_page.py`
- INTERSPEECH: `ingest_interspeech.py -> mine_interspeech.py -> build_interspeech_report.py`
- Validation: `verify_speech_atlas.py`
- Rebuild from preserved inputs: `rebuild_speech_atlas.py`

The full end-to-end target is in [`GOAL.md`](GOAL.md); the plain-language depth standard is in [`FIRST_PRINCIPLES_GOAL.md`](FIRST_PRINCIPLES_GOAL.md).

### Verified Corpus Reports & Boundaries

The current release includes 469 D3 full-paper records, a 710-paper D2 analysis queue, an artifact-link ledger, a point-in-time reachability audit, and an ICASSP/INTERSPEECH crosswalk. It also contains claim ledgers whose claims are linked to captured PDF/text hashes and marked as paper-reported rather than independently verified. Link reachability is recorded separately from code execution or scientific reproduction.

The deep-analysis layer is built explicitly rather than inferred from the broad keyword map. The first-principles taxonomy has 8 themes, 34 subthemes, and 72 concepts with ordinary-problem definitions and boundaries ([taxonomy report](reports/SPEECH_FIRST_PRINCIPLES_TAXONOMY.md)). Every INTERSPEECH paper has canonical `bp`/`wh`/`naive`/`ap`/`mech`/`math`/`eval`/`limits` fields in the evidence JSONL at its actual D2 or D3 depth ([paper analysis report](reports/INTERSPEECH_2025_DEEP_PAPER_ANALYSES.md)). All 1,179 INTERSPEECH papers have analyst-reviewed semantic dispositions: 1,075 confirmed speech assignments and 104 explicit scope rejections. There are no provisional or unresolved INTERSPEECH rows; the bounded release is complete with explicit source, artifact, and independent-reproduction boundaries preserved. The corpus-wide assignment files make that boundary explicit for every record: each paper is analyst-confirmed, a provisional title/abstract candidate, or unresolved with preserved evidence and a reason for further adjudication.

- **[First-Principles Reading Paths](reports/SPEECH_FIRST_PRINCIPLES_READING_PATHS.md)** — Walks from ordinary speech problems through failed shortcuts, conceptual moves, paper families, and evidence limits.
- **[Normalized D3 Notes](reports/INTERSPEECH_2025_NORMALIZED_D3_NOTES.md)** — Single reader-facing report with taxonomy paths, mechanisms, reported results, and limitations for the taxonomy-valid full-paper seed.
- **[Atlas Index](reports/SPEECH_ATLAS_INDEX.md)** — Compact index linking the taxonomy, subtheme syntheses, paper analyses, unresolved cases, and cross-venue comparison.
- **[Concept-Family Crosswalk](reports/SPEECH_CONCEPT_FAMILY_CROSSWALK.md)** — Compares all 72 concepts across both venues while keeping reviewed evidence separate from open candidates.
- **[ICASSP Semantic Queue](reports/ICASSP_2026_SEMANTIC_REVIEW_QUEUE.md)** — Explicit boundary queue across all 3,864 captured records: 683 are D2 abstract records, the rest are D1 title-only records, and non-speech papers remain visible as unsupported rows rather than being removed from the denominator.

`FIRST_PRINCIPLES_GOAL.md` defines the no-jargon, first-principles standard for paper, theme, subtheme, mathematical-concept, and paper-family explanations. The current reports preserve the distinction between title, abstract, full-paper, artifact, and independent-execution evidence; optional future readings do not change the bounded-release status.

---

## The Static Site (Board Kit)

The reader-facing site is `publish/` (one flat folder), built by `python3 scripts/site/build_site.py` on the board kit vendored in `site/kit/` (course-concept-library `9fcb0c2`, see `site/kit/KIT_COMMIT`). Words and drawings written for the site live in `site/design/` (`pages.py`, `themeN.py`); drawings and scenes in `scripts/site/art.py`. Checks: `scripts/site/check_site.py` (every number on a drawing must appear in the page's words; local links; no external assets; file count), `scripts/site/clarity_audit.py` (sentence length, vague words), and `scripts/site/check_pages.py OUT 1280[:dark] page.html ...` (script errors, external requests, sideways scroll, screenshots). The old root `index.html` and `course.html` now forward to `publish/`; `build_page.py` and `build_course.py` still write the earlier pages if run.

To build the presentation and narrated video, run `python3 scripts/course_story.py` and then `python3 scripts/course_story.py video /tmp/recsys-tts` with the local Kokoro model. Run the site build afterward to copy the PDF, PowerPoint, presenter view, MP4, and captions into `publish/`.
