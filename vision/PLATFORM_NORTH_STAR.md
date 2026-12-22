# Auralis OS — Unified Speech Intelligence Platform North Star

> **Claim Boundary & Epistemic Rule (per `AGENTS.md`):**  
> This document strictly separates **Verified Research Evidence** (pinned to local INTERSPEECH 2025 D3 studies, ICASSP 2026 crosswalks, `data/speech-first-principles-taxonomy.json`, `data/speech-trends.json`, `data/speech-architectures.json`, and `data/exports/lab-verification-results.json`) from **Engineering Design Targets** (forward-looking latency budgets, product KPIs, and architectural blueprints proposed for implementation). All MML synthesis packets remain `draft_awaiting_meaning_review` (`claims_allowed: false`) until human sign-off.

---

## 1. Executive Summary & Visionary Thesis

For the past decade, commercial voice software treated speech as a **lossy text-entry pipe**: record sound, run speech-to-text (STT), hand plain text to a language model (LLM), and read the reply aloud with text-to-speech (TTS). That cascaded pipeline threw away timing, room physics, speaker identity, emotional nuance, overlapping voices, regional accents, and acoustic authenticity before reasoning ever began.

Our verified research corpus across **8 First-Principles Themes, 34 Subthemes, 72 Concepts, 24 Cross-Arena SOTA Trends, 5 Reference System Architectures, and 8 Zero-GPU Verification Labs** proves that the next decade of speech products will not be won by shaving 0.3% off clean-studio Word Error Rate (WER). It will be won by building a **Physics-Aware, Full-Duplex, Inclusive, Verifiable Speech Intelligence Platform** — proposed name: **`Auralis OS`** — that systematically removes the **6 Fundamental Limits** exposed by our labs:

1. **Information Limit (`information`)** — Short analysis windows blur frequencies (Lab 01), noise/reverb bury target speech (Lab 02), and pooled WER hides 100% critical-entity failure (Lab 03).
2. **Feedback & Delay Limit (`feedback_or_delay`)** — Fixed silence timers cut off `48.5%` of human pauses; semantic turn-taking drops false cutoffs to `7.0%` at `310.0 ms` lag (Lab 04).
3. **Waiting & Movement Limit (`waiting_or_movement`)** — High-frame-rate audio overwhelms context windows; dropping frame rate from `75 Hz` to `12.5 Hz` cuts audio context `6x` (`36,000 → 6,000` tokens/minute) (Lab 05).
4. **Sample Support Limit (`sample_support`)** — A `6.5%` pooled error rate hides a `23.3%` error rate (`6.7x` worse) on atypical speech (Lab 06), while aggressive confidence filtering (`0.50 → 0.90`) wipes out regional-accent representation from `28.7%` down to `2.6%` (Lab 07).
5. **Boundary Constraint Limit (`boundary_constraint`)** — Edge devices, earbuds, and hearing aids must execute spatial extraction inside strict `<10 ms` acoustic and milliwatt power envelopes.
6. **Incentive & Proxy Gap Limit (`incentive_or_proxy_gap`)** — Clean benchmarks (`1.15%` EER) collapse under real-world phone-codec shift (`4.6%` FAR, `8.3%` FRR) (Lab 08), proving that WER/MOS/clean-EER optimize the wrong proxy.

### The Core Strategic Bet
Instead of building five disconnected point solutions, **Auralis OS** builds **one Shared 4-Layer Speech Platform Spine** and exposes **5 Flagship Product North Stars** on top of it — with **live research-to-product traceability** linking every product capability, model toggle, and evaluation gate back to the exact conference papers, first-principles limits, and reproducible Zero-GPU labs in this repository.

---

## 2. Repository Naming & Structural Transformation

When you are ready to promote this repository from a conference-analysis archive into the **Auralis OS** flagship product + research monorepo:

- **Primary Proposed Repo Name:** `auralis-speech-platform` *(Runner-up options: `voxcore-os`, `sonara-speech-os`, `clearwave-platform`)*
- **Core Design Principle:** **Research is a first-class, immutable foundation layer — not deleted or buried.** Every product spec, frontend dashboard, and backend evaluation gate links directly to the pinned research corpus (`research/`, `reports/`, `mml/`, `labs/`, `data/`).
- **Zero-Breakage Rule:** All existing root D3 verification assets and `verify_speech_atlas.py` remain green until a deliberate, manifest-updating archive step is chosen (see `vision/CODEX_HANDOFF.md`).

### Target 4-Layer Monorepo Architecture

```text
auralis-speech-platform/
├── apps/                          # [NEW — Codex Build] User-facing frontend & control plane
│   ├── web/                       # Unified Next.js + TypeScript Platform Studio (5 Product Workspaces + Research Traceability)
│   └── edge-demo/                 # Lightweight WebGPU/WASM + AudioWorklet on-device acoustic sandbox
├── services/                      # [NEW — Codex Build] Backend real-time & control-plane services
│   ├── media-gateway/             # WebRTC / WebSocket real-time audio ingress & egress + jitter buffer
│   ├── acoustic-dsp/              # Front-end STFT, spectral gating, beamforming, target-speaker extraction
│   ├── codec-orchestrator/        # 12.5 Hz low-bitrate speech tokenizer + Hybrid/Full-Duplex turn-taking engine
│   ├── trust-eval-plane/          # Deepfake/watermark verifier, consent ledger, non-WER eval gates
│   └── api-bff/                   # FastAPI Backend-for-Frontend (REST + SSE + WebSocket + capability-matrix API)
├── packages/                      # [NEW — Codex Build] Shared contracts & SDKs
│   ├── audio-schemas/             # Shared Pydantic + TypeScript schemas (audio frames, turn events, eval reports)
│   └── eval-sdk/                  # Deterministic Zero-GPU eval harness wrapping labs/lab01..08
├── vision/                        # [CREATED NOW] Platform North Star, System Design, 5 Product Specs, Codex Handoff
│   ├── PLATFORM_NORTH_STAR.md
│   ├── SYSTEM_ARCHITECTURE.md
│   ├── CODEX_HANDOFF.md
│   ├── capability-matrix.json
│   └── products/
│       ├── 01-duplex-voice-copilot.md
│       ├── 02-spatial-hearable-cockpit.md
│       ├── 03-inclusive-clinical-companion.md
│       ├── 04-borderless-voice-translator.md
│       └── 05-trust-eval-control-plane.md
├── research/                      # [EXISTING — Pinned Research Foundation] 8 Deep Surveys (2,336–2,693w each)
├── mml/                           # [EXISTING — Pinned Plain-Language Foundation] 8 Validated Why-Ladder + MML Briefs
├── labs/                          # [EXISTING — Pinned Verification Foundation] 8 Zero-GPU Labs (8/8 PASS)
├── reports/                       # [EXISTING — Pinned Primary Corpus] INTERSPEECH 2025 D3 Notes, ICASSP 2026 Crosswalk, Audits
├── data/                          # [EXISTING — Canonical Data] Taxonomy (8/34/72), Trends (24), Architectures (5), Exports
└── publish/ & site/               # [EXISTING — Static Atlas & Active Learning Workbench]
```

---

## 3. The Shared 4-Layer Platform Spine

All five Product North Stars run on the same modular spine so engineering investment compounds instead of fragmenting:

| Spine Layer | Responsibility | Grounded Themes & SOTA Trends | Verified Lab Anchor |
| :--- | :--- | :--- | :--- |
| **Layer A: Acoustic & Spatial Front-End** | Multi-mic capture, STFT windowing, spatial beamforming, target-speaker extraction, generative gap restoration | **Themes 1–2** · `neural-acoustic-frontends`, `wearable-egocentric-capture`, `differentiable-room-acoustics`, `personalized-target-speaker-extraction`, `generative-speech-restoration`, `spatial-hearable-beamforming` | **Lab 01** (`25–64 ms` resolves tones merged at `10 ms`) & **Lab 02** (`+4.43 dB` SNR at `0 dB` input) |
| **Layer B: Low-Bitrate Token & Representation Core** | `12.5 Hz` neural audio codecs, multilingual/accent-resilient speech encoders, LLM-coupled context biasing | **Themes 3, 5, 7** · `low-bitrate-speech-tokenization`, `multilingual-asr-foundation-models`, `audio-llm-transcription-context`, `streaming-edge-asr`, `accent-code-switching-adaptation` | **Lab 03** (`10%` WER hides `100%` entity error) & **Lab 05** (`6x` token reduction `75 Hz → 12.5 Hz`) |
| **Layer C: Full-Duplex & Expressive Action Engine** | Semantic turn-taking, interruptible barge-in, spoken tool-calling, zero-shot flow-matching streaming TTS, expressive voice-preserving translation | **Themes 4, 5, 7** · `native-full-duplex-s2s`, `semantic-turn-taking-barge-in`, `spoken-tool-use-multimodal`, `zero-shot-flow-matching-tts`, `expressive-conversational-synthesis`, `expressive-speech-translation` | **Lab 04** (Semantic turn detection cuts false cutoffs `48.5% → 7.0%` at `310 ms` lag) |
| **Layer D: Trust, Personalization & Eval Control Plane** | Longitudinal speaker/clinical profiles, atypical-speech adaptation, deepfake detection, imperceptible watermarking, voice-consent ledger, non-WER release gates | **Themes 6, 7, 8** · `clinical-longitudinal-voice-biomarkers`, `assistive-atypical-speech`, `long-context-speaker-diarization`, `synthetic-data-low-resource`, `voice-agent-latency-cost`, `deepfake-detection-watermarking`, `conversational-benchmarks-beyond-wer` | **Lab 06** (`6.7x` atypical-speech gap), **Lab 07** (`28.7% → 2.6%` accent erasure), **Lab 08** (codec shift `1.15% EER → 4.6% FAR / 8.3% FRR`) |

---

## 4. The 5 Flagship Product North Stars

Each product is a complete vertical experience built by composing layers of the Auralis OS Spine:

1. **[Auralis Duplex](products/01-duplex-voice-copilot.md)** — *Sub-300 ms Full-Duplex Voice Co-Pilot*
   - **Reference Architecture:** `hybrid-audio-adapter` (Horizon 1) → `native-full-duplex-s2s` (Horizon 2–3)
   - **Core Breakthrough:** Semantic turn-taking + `12.5 Hz` speech tokens + streaming flow-matching TTS + verified tool-call grounding.
2. **[Auralis Hear](products/02-spatial-hearable-cockpit.md)** — *Spatial "Cocktail-Party" Hearable & Edge Acoustic Cockpit*
   - **Reference Architecture:** `wearable-hearing-pipeline` + `on-device-edge-assistant`
   - **Core Breakthrough:** Personalized target-speaker extraction + spatial beamforming + physics-aware room/channel modeling + generative gap restoration under `<10 ms` on-device loops.
3. **[Auralis Care](products/03-inclusive-clinical-companion.md)** — *Inclusive & Clinical Longitudinal Voice Companion*
   - **Reference Architecture:** `hybrid-audio-adapter` + `on-device-edge-assistant` (privacy-strict local personalization)
   - **Core Breakthrough:** Speaker-specific adaptation for atypical/aging speech + long-context diarization + calibrated longitudinal voice biomarkers with mandatory worst-group parity gates.
4. **[Auralis Bridge](products/04-borderless-voice-translator.md)** — *Accent- & Code-Switch-Native Expressive Translator*
   - **Reference Architecture:** `hybrid-audio-adapter` + `cascaded-voice-agent` (critical-entity verification)
   - **Core Breakthrough:** Accent-preserving, code-switch-aware translation that keeps the speaker's own voice identity and protects regional accents from confidence-filter erasure.
5. **[Auralis Shield](products/05-trust-eval-control-plane.md)** — *Speech Trust, Consent & Real-World Eval Control Plane*
   - **Reference Architecture:** Cross-cutting Control Plane governing all 5 architectures
   - **Core Breakthrough:** Codec-resilient watermarking + deepfake detection + cryptographic voice-consent ledger + release-blocking non-WER benchmarks (critical-entity error, worst-group parity, codec-shift EER).

---

## 5. Three-Horizon Platform Roadmap

| Horizon | Timeframe (Target) | Architecture Center of Gravity | Platform Milestones |
| :--- | :--- | :--- | :--- |
| **Horizon 1: Modular & Verifiable Foundation** | Months 0–4 | `cascaded-voice-agent` + `hybrid-audio-adapter` + `Auralis Shield` | Ship unified Web Studio + FastAPI BFF + WebSocket audio gateway; wire all 8 Zero-GPU labs as automated eval gates; ship **Auralis Duplex** (hybrid) & **Auralis Shield** MVP with full research traceability. |
| **Horizon 2: Spatial, Inclusive & Multilingual Expansion** | Months 4–12 | `wearable-hearing-pipeline` + `on-device-edge-assistant` + `12.5 Hz` streaming codecs | Ship **Auralis Hear** edge DSP/WebGPU pipeline, **Auralis Care** personalized atypical-speech adapter + longitudinal tracking, and **Auralis Bridge** code-switch + voice-preserving streaming translation. |
| **Horizon 3: Native Full-Duplex & Certified Ecosystem** | Months 12–24 | `native-full-duplex-s2s` across cloud & edge | Unified native full-duplex speech-to-speech backbone with `<300 ms` turn-to-voice latency, cryptographic voice-consent verification at every audio egress, and open benchmark certification across all 8 fundamental-limit gates. |

---

## 6. How Executive Strategy & Principal Engineering Align

- **For Executive / Product Leaders:** Every product bet has a clear moat rooted in a physical or statistical limit (not a transient prompt wrapper), a non-WER North-Star KPI, a 3-horizon build-vs-buy path, and an explicit **Disproof / Kill Condition** so capital isn't wasted on dead ends.
- **For Principal Engineers & Architects:** See [`vision/SYSTEM_ARCHITECTURE.md`](SYSTEM_ARCHITECTURE.md) for the exact streaming data plane, `<300 ms` latency budget, microservices topology, API schemas, frontend AudioWorklet state machine, and deployment profiles.
- **For Codex / Implementation Teams:** See [`vision/CODEX_HANDOFF.md`](CODEX_HANDOFF.md) for the exact 6-wave build order, file manifests, deterministic zero-GPU adapters, and acceptance tests.
