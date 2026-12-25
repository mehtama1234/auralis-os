# Why Voice Helpers Cut You Off Mid-Thought — And How Auralis Duplex Listens While Speaking

> **Plain takeaway:** Auralis Duplex listens while it speaks, yields when you interrupt, waits through thinking pauses, and checks critical names before taking action.

---

## 1. The Everyday Problem and Plain-Language Solution

- **The everyday puzzle:** Why do voice assistants either interrupt you the moment you pause to think, or sit in two seconds of dead silence after you finish — and still misspell names, numbers, and drug doses?
- **What changes:** Auralis Duplex replaces fixed silence timers and heavy audio streams with four plain parts:
  1. **Meaning-aware turn detection** (checking your words and voice pitch so a thinking pause is not treated as the end of your turn).
  2. **Compact 12.5-frame-per-second sound tokens** (shrinking six times as much audio data into a stream a live model can keep up with).
  3. **Critical-name verification** (checking people's names, doses, prices, and account IDs before running a tool).
  4. **Streaming speech generation** (starting the spoken reply in small chunks instead of waiting for a full sentence to finish).
- **Where this fits:** Healthcare scheduling, financial phone triage, technical support lines, live coding voice helpers, and interactive tutoring.

---

## 2. Grounded Research Evidence and Limits Addressed

| Dimension | Grounded Local Anchor |
| :--- | :--- |
| **Themes Covered** | Theme 3 (`03-sound-to-words`), Theme 4 (`04-meaning-and-turn-taking`), Theme 5 (`05-creating-controllable-speech`), Theme 8 (`08-evidence-safety-deployment`) |
| **Tracked Trends (`data/speech-trends.json`)** | `native-full-duplex-s2s`, `semantic-turn-taking-barge-in`, `spoken-tool-use-multimodal`, `low-bitrate-speech-tokenization`, `zero-shot-flow-matching-tts`, `expressive-conversational-synthesis`, `voice-agent-latency-cost`, `audio-llm-transcription-context` |
| **Reference Architectures (`data/speech-architectures.json`)** | Stage 1: `hybrid-audio-adapter` (keeps tone, jargon, and modular voice output) and `cascaded-voice-agent` (strict tool-call checks). Stage 2–3: `native-full-duplex-s2s` (direct speech-to-speech). |
| **Fundamental Limits Addressed** | `feedback_or_delay` (turn-taking lag and false cutoffs), `waiting_or_movement` (audio token bloat), `information` (lost critical names and numbers). |
| **Local Lab Measurements** | • **Lab 04:** A fixed `300 ms` silence timer cuts off `48.5%` of turns. Meaning-aware turn detection drops false cutoffs to `7.0%` at `310.0 ms` lag.<br>• **Lab 05:** Dropping frame rate from `75 Hz` to `12.5 Hz` shrinks audio tokens sixfold (`36,000` down to `6,000` tokens per minute).<br>• **Lab 03:** Two transcripts with the exact same `10.0%` word error (`2/20` edits) split from `0.0%` to `100.0%` error on critical names and doses. |
| **Deep Surveys and MML Briefs** | `research/deep-surveys/03..05.md`, `mml/03..05.json` |

---

## 3. How the Streaming System Works

### 3.1 Five-Step Live Pipeline
1. **Audio capture and cleanup:** The `media-gateway` receives `20 ms` sound slices. The `acoustic-dsp` stage analyzes `25 ms` slices and trims background noise.
2. **Compact sound stream:** A `12.5 Hz` audio tokenizer packs speech into `6,000` tokens per minute instead of `36,000`. Shorter sequences keep live replies fast.
3. **Parallel turn detector:** A lightweight head reads voice pitch and partial words together. It estimates `p_eot` (the chance your turn is finished) and `is_backchannel` (short listener nods like "uh-huh" or "yeah").
   - **Rule:** Short nods never stop the assistant from speaking. A real interruption clears the browser `AudioWorklet` playback buffer in under `30 ms` `[DESIGN TARGET]`.
4. **Tool router with name check:**
   - **Critical-entity guard:** Before running any tool that uses a name, drug dose, price, or ID, the system runs a quick confirmation check (targeting the Lab 03 failure mode).
   - **Wait-time acknowledgment:** If an external tool takes longer than `200 ms`, the assistant speaks a short natural acknowledgment instead of leaving dead air.
5. **Chunked voice output and watermark:** The voice generator streams the first `40 ms` audio chunk within `55 ms` `[DESIGN TARGET]`, stamped with an `Auralis Shield` watermark.

### 3.2 API and Event Contract
- `POST /api/v1/sessions` with `{ "product_id": "duplex", "architecture_mode": "hybrid-audio-adapter", "codec_hz": 12.5, "endpointing_mode": "semantic", "tool_schema": [...] }`
- WebSocket `/ws/v1/audio/{session_id}` streams live `turn_state`, `latency_ms` breakdown, `transcript_delta` (with `critical_entities`), and `tool_execution` events.

---

## 4. Interactive Studio View (`/duplex`)

- **Live turn-state display:** Shows each stage (`Idle -> UserSpeaking -> PauseEvaluating -> AgentThinking -> AgentSpeaking -> BargeInCheck`) alongside the live `p_eot` curve.
- **Sub-300 ms latency bar:** Breaks every reply into five timed segments (`DSP | Codec | Policy | TTS | Egress`) against a `300 ms` target line.
- **Interactive lab switches:**
  - Switch between `300 ms Fixed Timer` and `Semantic Turn-Taking` to watch false cutoffs drop.
  - Switch between `75 Hz` and `12.5 Hz` tokenization to watch tokens per minute shrink sixfold.
  - Inspect side-by-side **Tool Call and Critical-Entity Checks** showing verified versus unverified spans.
- **Source links:** Direct links to `mml/04-meaning-and-turn-taking.md`, `mml/05-creating-controllable-speech.md`, and `labs/lab04` + `labs/lab05`.

---

## 5. Target Metrics and Disproof Condition `[DESIGN TARGETS]`

| Metric | Target | Why Average Word Error Misses This |
| :--- | :---: | :--- |
| Turn-to-First-Voice Delay (median / 95th percentile) | `< 300 ms` / `< 450 ms` | Sets whether a call feels natural or sluggish |
| False Cutoff Rate on Thinking Pauses | `< 8.0%` | Tracks `feedback_or_delay` directly (Lab 04) |
| Interruption Playback Clear Time | `< 30 ms` | Stops the assistant from talking over the caller |
| Critical-Entity Error Rate (names, doses, IDs) | `< 1.0%` | Catches dangerous swaps hidden inside pooled word error (Lab 03) |
| Audio Tokens per Minute | `<= 6,000 tokens/min` | Tracks `waiting_or_movement` budget (Lab 05) |

- **Disproof condition:** If direct speech-to-speech (`native-full-duplex-s2s`) cannot keep critical-entity tool-call errors below `1.0%` compared to `hybrid-audio-adapter` on domain tests, keep high-stakes tool calls on `hybrid-audio-adapter` and reserve direct speech-to-speech for open-ended coaching.

---

## 6. Build Stages

- **Stage 1 (Working Studio):** FastAPI WebSocket gateway, deterministic turn-taking simulator, `75 Hz / 12.5 Hz` token-budget engine, and `/duplex` studio page with live timing bars and `AudioWorklet` audio handling.
- **Stage 2 (Live Model Adapters):** Connect live streaming transcription, audio language models, and streaming voice generators behind the same `CodecOrchestrator` interface without changing frontend or API contracts.
