# Product North Star 01: Auralis Duplex — Sub-300 ms Full-Duplex Voice Co-Pilot

> **Tagline:** *A voice collaborator that listens while speaking, yields when you interrupt, never cuts off mid-thought pauses, and executes verified tools without losing acoustic nuance.*

---

## 1. Executive Summary & Plain-Language Job

- **Everyday Puzzle:** Why do current voice assistants either interrupt you the instant you pause to think, or sit in awkward 2-second silence after you finish speaking — and still get names, numbers, and medications wrong?
- **Core Product Bet:** Replace fixed silence timers and bloated high-frame-rate audio pipelines with **semantic turn-taking**, **12.5 Hz low-bitrate speech tokens**, **critical-entity verification**, and **streaming flow-matching synthesis**.
- **Target Markets:** High-stakes enterprise voice agents (healthcare scheduling, financial triage, technical support), real-time executive/coding voice co-pilots, and interactive tutoring/coaching.

---

## 2. Pinned Research Evidence & Fundamental Limits Removed

| Dimension | Verified Local Anchor |
| :--- | :--- |
| **Themes Covered** | Theme 3 (`03-sound-to-words`), Theme 4 (`04-meaning-and-turn-taking`), Theme 5 (`05-creating-controllable-speech`), Theme 8 (`08-evidence-safety-deployment`) |
| **SOTA Trends (`data/speech-trends.json`)** | `native-full-duplex-s2s`, `semantic-turn-taking-barge-in`, `spoken-tool-use-multimodal`, `low-bitrate-speech-tokenization`, `zero-shot-flow-matching-tts`, `expressive-conversational-synthesis`, `voice-agent-latency-cost`, `audio-llm-transcription-context` |
| **Reference Architectures (`data/speech-architectures.json`)** | Horizon 1: `hybrid-audio-adapter` (tone + jargon + modular TTS) & `cascaded-voice-agent` (strict tool-call accuracy) → Horizon 2–3: `native-full-duplex-s2s` |
| **Fundamental Limits Removed** | `feedback_or_delay` (turn-taking lag & cutoffs), `waiting_or_movement` (token bloat), `information` (critical-entity loss) |
| **Verified Zero-GPU Lab Proofs** | • **Lab 04:** Fixed `300 ms` silence timer cuts off `48.5%` of turns; semantic turn detection drops false cutoffs to `7.0%` at `310.0 ms` lag.<br>• **Lab 05:** Dropping frame rate from `75 Hz` to `12.5 Hz` cuts audio context `6x` (`36,000 → 6,000` tokens/minute).<br>• **Lab 03:** Two transcripts with identical `10.0%` WER (`2/20` edits) diverge from `0.0%` to `100.0%` critical-entity error. |
| **Deep Surveys & MML Briefs** | `research/deep-surveys/03..05.md`, `mml/03..05.json` |

---

## 3. System & Model Architecture

### 3.1 Dual-Path Streaming Pipeline
1. **Ingress & Front-End:** `20 ms` PCM/Opus frames from `media-gateway` → `acoustic-dsp` (`25 ms` STFT + noise suppression).
2. **Low-Bitrate Token Stream:** `12.5 Hz` neural audio codec encodes speech into compact discrete/continuous tokens (`6,000` tokens/min instead of `36,000`).
3. **Parallel Semantic Endpointing Head:** Continuously predicts `p_eot` (probability of end-of-turn) and `is_backchannel` ("uh-huh", "yeah", "right") from acoustic prosody + partial lexical context.
   - **Rule:** Backchannels never flush playout; true barge-in flushes client `AudioWorklet` ring buffer in `< 30 ms` `[DESIGN TARGET]`.
4. **Hybrid Policy & Grounded Tool Router:**
   - **Critical-Entity Guard:** Any tool call containing named entities, dosages, prices, or IDs runs a lightweight entity-confirmation check before execution (directly targeting Lab 03's failure mode).
   - **Latency Filler Policy:** If an external tool exceeds `200 ms`, emit a natural prosodic acknowledgment chunk instead of dead air.
5. **Streaming Flow-Matching TTS + Egress Watermark:** Streams first `40 ms` audio chunk within `55 ms` `[DESIGN TARGET]`, signed by `Auralis Shield`.

### 3.2 API & Event Contract Highlights
- `POST /api/v1/sessions` with `{ "product_id": "duplex", "architecture_mode": "hybrid-audio-adapter", "codec_hz": 12.5, "endpointing_mode": "semantic", "tool_schema": [...] }`
- WebSocket `/ws/v1/audio/{session_id}` emits real-time `turn_state`, `latency_ms` waterfall, `transcript_delta` (with `critical_entities`), and `tool_execution` events.

---

## 4. Frontend Studio Experience (`/duplex`)

- **Live Turn-Taking State Machine Visualizer:** Animated pill (`Idle → UserSpeaking → PauseEvaluating → AgentThinking → AgentSpeaking → BargeInCheck`) showing live `p_eot` probability curve.
- **Sub-300 ms Latency Waterfall Bar:** Real-time stacked bar per turn (`DSP | Codec | Policy | TTS | Egress`) with a red `300 ms` SLA line.
- **Interactive A/B Controls (Wired to Real Lab Math in Dev Mode):**
  - Toggle `300 ms Fixed Timer` vs `Semantic Turn-Taking` (shows false-cutoff rate drop in real time).
  - Toggle `75 Hz` vs `12.5 Hz` tokenizer (shows live context-window token burn per minute).
  - Side-by-side **Tool Call & Critical-Entity Inspector** highlighting verified vs unverified spans.
- **Traceability Drawer:** One-click links to `mml/04-meaning-and-turn-taking.md`, `mml/05-creating-controllable-speech.md`, and `labs/lab04` + `labs/lab05`.

---

## 5. North-Star KPIs & Disproof Conditions `[DESIGN TARGETS]`

| Metric | Target | Why It Beats WER/MOS |
| :--- | :---: | :--- |
| Turn-to-First-Voice Latency (p50 / p95) | `< 300 ms` / `< 450 ms` | Directly governs conversational naturalness |
| False Cutoff Rate on Mid-Thought Pauses | `< 8.0%` | Measures `feedback_or_delay` (Lab 04) |
| Barge-In Playout Flush Time | `< 30 ms` | Prevents talking over the user |
| Critical-Entity Error Rate (CEER) | `< 1.0%` | Catches high-severity failures hidden by pooled WER (Lab 03) |
| Audio Token Cost per Minute | `<= 6,000 tokens/min` | Measures `waiting_or_movement` efficiency (Lab 05) |

- **Disproof / Kill Condition:** If `native-full-duplex-s2s` cannot maintain `< 1.0%` critical-entity tool-call error compared to `hybrid-audio-adapter` on domain benchmarks, keep high-stakes tool execution on `hybrid-audio-adapter` and reserve native S2S for open-ended coaching/companionship.

---

## 6. Phased Build Plan (For Codex)
- **MVP (Wave 2):** FastAPI WebSocket gateway + deterministic semantic-endpointing simulator + `75 Hz / 12.5 Hz` token-budget engine + `/duplex` interactive UI with latency waterfall & AudioWorklet capture/playout.
- **V2 (Production Adapter Swap):** Plug live streaming ASR/Audio-LLM + Flow-Matching TTS backends behind the same `CodecOrchestrator` interface without changing a single frontend or API contract.
