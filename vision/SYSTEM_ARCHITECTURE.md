# Auralis OS — Full-Stack System Architecture (Backend, Real-Time Audio & Frontend)

> **Scope:** Complete end-to-end engineering blueprint for **Auralis OS** covering the real-time audio data plane, control-plane microservices, edge/wearable deployment profiles, frontend studio & AudioWorklet architecture, API contracts, observability, and security/consent boundaries.  
> **Note:** Verified numbers from `data/exports/lab-verification-results.json` are labeled `[VERIFIED LAB]`. Engineering budgets and SLA numbers are labeled `[DESIGN TARGET]`.

---

## 1. High-Level System Architecture Diagram

```mermaid
flowchart TB
    subgraph Clients["Frontend & Edge Surfaces"]
        WEB["Auralis Studio Web App<br/>(Next.js + React + WebRTC + AudioWorklet)"]
        EDGE["Edge / Wearable SDK<br/>(Rust/WASM/ONNX < 10ms DSP Loop)"]
        CLI["Eval & Research CLI<br/>(labs/run_all_labs.py + Eval SDK)"]
    end

    subgraph Ingress["Real-Time Media & API Edge"]
        GW["Media Gateway<br/>(WebRTC SFU / WebSocket Binary PCM-Opus)"]
        BFF["API BFF<br/>(FastAPI REST + SSE + Auth + Rate Limits)"]
    end

    subgraph DataPlane["Real-Time Speech Data Plane (< 300 ms Target)"]
        DSP["1. Acoustic & Spatial DSP<br/>(Windowing, Beamforming, TSE, Restoration)"]
        TOK["2. Low-Bitrate Codec & Encoder<br/>(12.5 Hz Speech Tokens + Multilingual/Accent Encoder)"]
        TURN["3. Semantic Turn-Taking & Policy<br/>(Endpointing, Barge-In State Machine, Tool Router)"]
        SYN["4. Expressive Streaming Synthesis<br/>(Zero-Shot Flow-Matching TTS / S2S Decoder)"]
        WM["5. Trust & Watermark Egress Gate<br/>(Imperceptible Watermark + Consent Verification)"]
    end

    subgraph ControlPlane["Control Plane, Eval & Knowledge Stores"]
        SHIELD["Auralis Shield Service<br/>(Deepfake Detector, Codec-Shift Eval, Consent Ledger)"]
        CARE["Speaker & Clinical Profile Store<br/>(Encrypted Voice Prints, Atypical-Speech Adapters)"]
        RES["Research Traceability Index<br/>(capability-matrix.json, Taxonomy 8/34/72, MML, Labs)"]
        DB[("Postgres + pgvector<br/>Redis Streams<br/>ClickHouse/DuckDB Telemetry")]
    end

    WEB <-->|"WebRTC / WS Audio"| GW
    WEB <-->|"HTTPS REST / SSE"| BFF
    EDGE <-->|"gRPC / WS"| GW
    CLI -->|"Eval Reports"| SHIELD

    GW --> DSP --> TOK --> TURN --> SYN --> WM --> GW
    TURN <-->|"Profile / Adapter"| CARE
    WM <-->|"Consent & Sign"| SHIELD
    BFF <--> SHIELD
    BFF <--> CARE
    BFF <--> RES
    SHIELD <--> DB
    CARE <--> DB
```

---

## 2. Real-Time Audio Data Plane & Latency Budget

### 2.1 End-to-End `< 300 ms` Turn-to-Voice Budget `[DESIGN TARGET]`

To deliver natural conversational turn-taking (removing the `feedback_or_delay` limit proved in **Lab 04** `[VERIFIED LAB]` where fixed `300 ms` timers caused `48.5%` false cutoffs vs `7.0%` for semantic turn detection):

| Pipeline Stage | Target Budget | Mechanism & Failure Fallback |
| :--- | :---: | :--- |
| 1. Client Mic Capture + AudioWorklet Frame | `20 ms` | `16 kHz` / `24 kHz` mono PCM, `20 ms` frames (`320`–`480` samples); echo cancellation (AEC) enabled |
| 2. Network Ingress + Adaptive Jitter Buffer | `25 ms` | WebRTC Opus UDP preferred; WebSocket binary PCM fallback |
| 3. Acoustic Front-End (DSP + TSE) | `20 ms` | `25 ms` STFT analysis window (`[VERIFIED LAB 01]` resolves dual tones merged at `10 ms`) + spectral gating/beamforming (`[VERIFIED LAB 02]`) |
| 4. Streaming Codec / Encoder + Semantic Endpoint | `55 ms` | `12.5 Hz` neural codec frames (`80 ms` stride, overlapped) (`[VERIFIED LAB 05]` `6x` token reduction) + incremental semantic end-of-turn score |
| 5. Policy / LLM / Tool Router (Time-to-First-Token) | `90 ms` | Hybrid audio-adapter or full-duplex backbone; speculative tool prefetch; immediate backchannel ("mm-hmm") if tool > `200 ms` |
| 6. Streaming TTS / Audio Decoder (First Audio Chunk) | `55 ms` | Zero-shot flow-matching streaming TTS emitting first `40 ms` audio chunk before full sentence completes |
| 7. Watermark Egress + Network Return | `25 ms` | Real-time imperceptible audio watermark + WebRTC playout |
| **Total Turn-to-First-Voice Latency** | **`290 ms`** | **Hard SLA ceiling: `300 ms` p50 / `450 ms` p95** |

### 2.2 Semantic Turn-Taking & Barge-In State Machine

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> UserSpeaking: VAD + Target-Speaker Match
    UserSpeaking --> PauseEvaluating: Acoustic Silence > 120ms
    PauseEvaluating --> UserSpeaking: Semantic Incomplete (p_eot < 0.72)
    PauseEvaluating --> AgentThinking: Semantic Complete (p_eot >= 0.72)
    AgentThinking --> AgentSpeaking: First TTS/S2S Chunk Ready
    AgentThinking --> UserSpeaking: User Resumes (Cancel Speculative Gen)
    AgentSpeaking --> BargeInCheck: Mic Energy + Target Speaker Detected
    BargeInCheck --> AgentSpeaking: Backchannel Only ("yeah", "uh-huh")
    BargeInCheck --> UserSpeaking: True Interruption (Flush Playout < 30ms)
    AgentSpeaking --> Idle: Utterance Complete
```

---

## 3. Backend Microservices Specification

All services expose `/healthz`, `/readyz`, OpenTelemetry traces, and Prometheus metrics. In **Local / Zero-GPU Development Mode** (used by Codex for fast end-to-end verification), every ML stage has a **deterministic pure-Python adapter** backed by `labs/lab01..08` math so the entire stack runs on CPU with zero external API keys required.

### 3.1 `services/api-bff` (FastAPI Control Plane & BFF)
- **Responsibilities:** Auth/RBAC, session management, product workspace APIs, capability-matrix & research traceability endpoints, eval run orchestration, consent ledger CRUD.
- **Core REST Endpoints:**
  - `GET /api/v1/platform/overview` — Returns platform spine, 5 product north stars, and live health of all services.
  - `GET /api/v1/research/traceability` — Serves `vision/capability-matrix.json` joined with live `data/exports/lab-verification-results.json`, `data/speech-first-principles-taxonomy.json`, and `data/speech-trends.json`.
  - `POST /api/v1/sessions` — Creates a real-time speech session (`product_id`, `architecture_mode`, `consent_token`, `speaker_profile_id`, `eval_hooks`).
  - `GET /api/v1/sessions/{id}/telemetry` — Streams per-turn latency breakdown, semantic EOT scores, SNR gain, critical-entity checks, and watermark status.
  - `POST /api/v1/evals/run` — Triggers deterministic Zero-GPU eval suite (or live model eval) across all 8 fundamental-limit gates and persists a signed `EvalReport`.
  - `POST /api/v1/shield/verify` — Verifies audio watermark, runs codec-shift deepfake score, and checks consent ledger status.
  - `POST /api/v1/care/profiles` — Manages encrypted speaker profiles, atypical-speech personalization adapters, and longitudinal biomarker check-ins.

### 3.2 `services/media-gateway` (Real-Time Audio Gateway)
- **Responsibilities:** WebRTC / WebSocket session termination, binary frame framing (`seq_id`, `timestamp_ms`, `sample_rate`, `channels`, `pcm_i16_bytes`), barge-in playout flush (`< 30 ms`), and backpressure control.
- **WebSocket Protocol (`/ws/v1/audio/{session_id}`):**
  - **Client → Server (Binary):** Raw `16 kHz` 16-bit PCM frames (`20 ms` = `640 bytes`).
  - **Client → Server (JSON Control):** `{ "type": "config_update" | "target_speaker_lock" | "barge_in_hint" | "end_session", ... }`
  - **Server → Client (JSON Events):**
    - `turn_state`: `{ "state": "listening" | "pause_evaluating" | "thinking" | "speaking" | "barge_in_yield", "p_eot": 0.84, "latency_ms": { "dsp": 18, "codec": 52, "policy": 88, "tts": 51 } }`
    - `acoustic_metrics`: `{ "input_snr_db": 4.2, "output_snr_db": 8.6, "window_ms": 25, "target_locked": true }`
    - `transcript_delta`: `{ "text": "...", "critical_entities": [{"span": "metformin 500mg", "confidence": 0.98}], "language_tags": ["en", "hi"] }`
    - `trust_badge`: `{ "watermark_id": "wm_...", "consent_verified": true, "codec_shift_risk": "low", "eer_proxy": 0.014 }`
  - **Server → Client (Binary):** Synthesized streaming audio chunks (`24 kHz` PCM or Opus).

### 3.3 `services/acoustic-dsp` (Layer A Worker)
- **Responsibilities:** Configurable STFT windowing (`10 ms` / `25 ms` / `64 ms`), spectral gating, multi-mic delay-and-sum / neural beamforming, target-speaker extraction (TSE) conditioned on a 3-second enrollment embedding, and generative packet-loss/gap restoration.
- **Deployment Targets:** Cloud GPU/CPU microservice AND compiled Rust/WASM module for `apps/edge-demo` and wearable SDK (`< 10 ms` loop `[DESIGN TARGET]`).

### 3.4 `services/codec-orchestrator` (Layers B & C Worker)
- **Responsibilities:** Plug-and-play architecture router supporting all 5 verified architectures from `data/speech-architectures.json`:
  - `cascaded-voice-agent` (strict tool-call accuracy)
  - `hybrid-audio-adapter` (tone + jargon + modular TTS)
  - `native-full-duplex-s2s` (overlap + prosody)
  - `on-device-edge-assistant` (offline privacy)
  - `wearable-hearing-pipeline` (ultra-low-latency spatial)
- Includes configurable speech tokenizer frame rate (`75 Hz` baseline vs `12.5 Hz` low-bitrate mode) and semantic endpointing engine.

### 3.5 `services/trust-eval-plane` (Layer D — Auralis Shield)
- **Responsibilities:**
  1. **Watermarking & Deepfake Verification:** Embeds/verifies codec-resilient watermarks and runs anti-spoofing calibrated across clean, telephony (`8 kHz` G.711/AMR), and VoIP (`Opus 16 kbps`) channel shifts (`[VERIFIED LAB 08]`).
  2. **Voice Consent Ledger:** Cryptographically binds every voice-cloning or speaker-adaptation request to a revocable `ConsentGrant` (`speaker_id`, `scope`, `expires_at`, `revoked_at`, `signature`).
  3. **Release-Blocking Eval Engine:** Runs all 8 fundamental-limit gates (including critical-entity error, worst-group atypical-speech parity, regional-accent retention, and codec-shift FAR/FRR) before any model checkpoint can promote to production.

---

## 4. Data Models & Storage Architecture

| Store | Engine | Primary Entities | Retention & Privacy Policy |
| :--- | :--- | :--- | :--- |
| **Relational & Vector** | PostgreSQL 16 + `pgvector` | `users`, `sessions`, `speaker_profiles` (embedding vectors), `consent_grants`, `eval_runs`, `model_checkpoints` | Raw audio never stored by default; opt-in clinical/speaker audio encrypted with per-user KMS keys |
| **Real-Time Event Bus** | Redis Streams (NATS JetStream option) | `audio.metrics`, `turn.events`, `shield.alerts`, `eval.triggers` | Short TTL (`24h`) for live dashboards |
| **Analytics & Eval Telemetry** | DuckDB (local/dev) / ClickHouse (prod) | Per-turn latency histograms, worst-group parity slices, accent-retention curves, codec-shift ROC tables | Anonymized aggregate metrics retained `365d` |
| **Artifact & Model Registry** | S3-compatible / Local FS | Consented voice embeddings, ONNX/WASM edge bundles, signed `EvalReport` JSONs | Immutable content-addressed SHA-256 blobs |

---

## 5. Frontend & Multi-Surface Experience Architecture (`apps/web`)

### 5.1 Tech Stack
- **Framework:** Next.js (App Router) + React 19 + TypeScript + Tailwind CSS (strict dark/editorial design system aligned with `publish/` typography: Fraunces + IBM Plex Sans + JetBrains Mono).
- **Audio Engine:** Custom browser `AudioWorkletNode` (`pcm-capture-processor.js` + `pcm-playout-processor.js`) for glitch-free `20 ms` frame capture, instant `< 30 ms` barge-in buffer flush, and real-time FFT spectrogram rendering on `<canvas>`.
- **State & Streaming:** TanStack Query for control-plane REST + dedicated `useAuralisSession()` hook managing WebSocket audio & JSON telemetry streams.

### 5.2 Information Architecture (6 Primary Workspaces + Global Traceability Drawer)

1. **`/` — Platform Command Center (Executive + Architect View):**
   - Live Platform Spine diagram (Layers A–D) with health indicators.
   - 5 Product North-Star launch cards showing live North-Star KPI vs Lab Proof baseline.
   - 3-Horizon Roadmap progress tracker.
2. **`/duplex` — Auralis Duplex Studio (Product 1):**
   - Live interactive voice/simulated-audio console with real-time **Turn-Taking State Pill** (`Listening → Pause Eval → Thinking → Speaking → Barge-In`), **Sub-300 ms Latency Waterfall Bar**, `75 Hz` vs `12.5 Hz` token-budget toggle, and live tool-call inspector.
3. **`/hear` — Auralis Hear Acoustic Cockpit (Product 2):**
   - Dual before/after spectrogram canvas, STFT window selector (`10 ms` / `25 ms` / `64 ms` directly reproducing Lab 01), 360° spatial speaker-lock radar, SNR gain meter, and simulated edge power/latency gauge (`< 10 ms`).
4. **`/care` — Auralis Care Clinical & Inclusive Workbench (Product 3):**
   - Subgroup parity dashboard (Standard vs Atypical speech error bars reproducing Lab 06's `6.7x` gap and tracking adapter closure), longitudinal voice-biomarker trend chart with calibrated confidence bands, and accessible high-contrast controls.
5. **`/bridge` — Auralis Bridge Multilingual & Code-Switch Console (Product 4):**
   - Split-stream code-switching transcript with inline language badges, critical-entity lock highlights (Lab 03), voice-preservation toggle, and a **Confidence-Filter Fairness Slider** showing real-time accent-retention impact (reproducing Lab 07).
6. **`/shield` — Auralis Shield Trust & Eval Control Plane (Product 5):**
   - Audio watermark verifier + codec-shift stress tester (`Clean` vs `Phone G.711` vs `Low-Bitrate Opus` reproducing Lab 08), cryptographic Voice Consent Ledger table (grant/revoke), and **8-Gate Release Readiness Matrix** powered live by `labs/run_all_labs.py`.
7. **Global "Why & Evidence" Traceability Drawer (Available on Every Screen):**
   - Clicking any `? Why` badge opens a slide-over panel showing the exact **5-Rung Why-Ladder** (`mml/01..08.json`), **Deep Survey excerpt** (`research/deep-surveys/`), **INTERSPEECH 2025 paper citations**, and **Zero-GPU Lab proof**.

---

## 6. Security, Privacy & Deployment Topologies

- **Zero-Retention Default:** Audio frames live in volatile memory during session streaming unless an explicit, signed `ConsentGrant` enables personalization or clinical longitudinal storage.
- **Consent-Before-Synthesis Gate:** `services/codec-orchestrator` cannot invoke zero-shot voice cloning without a non-revoked cryptographic token from `services/trust-eval-plane`.
- **Three Supported Deployment Profiles:**
  1. **Local Zero-GPU Developer Mode (`docker compose up` or `make dev`):** Pure-Python deterministic DSP/ML adapters + DuckDB + Next.js web app. Runs 100% offline in `< 60s`.
  2. **Cloud Hybrid Production (Kubernetes + GPU Inference Pool):** Separate CPU media-gateway pods (autoscaled on concurrent WebRTC streams) and GPU inference pods (vLLM/TensorRT-LLM + Flow-Matching TTS) connected over internal gRPC.
  3. **Edge / On-Device Offline Mode:** Quantized INT8 ONNX/CoreML/WebGPU acoustic front-end + streaming ASR + local speaker adapter; zero cloud dependency for `Auralis Hear` and privacy-strict `Auralis Care`.
