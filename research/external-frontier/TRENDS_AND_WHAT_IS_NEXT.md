# Why Speech AI Shifted From Chasing Raw Speed to Controlling Knowledge, Tools, and Turn Timing

- **Synthesis Scope:** 7 verified external frontier sources (2024–2026) pinned in `SOURCES.json`
- **review_status:** `draft_awaiting_meaning_review`
- **claims_allowed:** `false`

## 1. The Big-Picture Shift in Speech AI

In 2024, speech AI headlines focused on one number: how fast a model spoke its first word. Kyutai's Moshi showed that a 7B dual-stream model using a 12.5 Hz streaming codec could listen and speak together in 200 ms.

By late 2026, first-response speed stopped being the main bottleneck. Streaming cascades now reach 755 ms end-to-end (Measured by Salesforce AI Research). AssemblyAI reports 86 ms final transcripts and ~90 ms production first-audio synthesis. The real engineering battleground moved to four harder problems:

- **Role and voice control** without losing natural interruptions (NVIDIA PersonaPlex).
- **Tool calling and external memory** without blowing up latency or context budgets (Salesforce arXiv:2603.05413v2, Sopyła 2026 review).
- **Entity accuracy and turn detection** on noisy phone lines (AssemblyAI 2026 stack).
- **Production orchestration, evaluation, and OpenTelemetry tracing** across live calls (Pipecat 1.18.0 vs. LiveKit Agents 1.9.2).

No single 2026 architecture wins on every axis. Audio-native models win on simultaneous turn-taking and interruptions. Streaming cascades still win on self-hosted function calling, long-context retrieval, compliance transcripts, and component swaps.

## 2. Trends and Subtrends Across the Frontier

| Trend | Subtrend | Concrete Evidence From Sources | Primary Limit Addressed |
| --- | --- | --- | --- |
| Full-duplex audio-native models | Low-rate streaming codecs | Kyutai Mimi compresses 24 kHz audio to 12.5 Hz at 1.1 kbps with 80 ms frame latency (Reported by source). | `feedback_or_delay` |
| Full-duplex audio-native models | Hybrid voice + text persona prompting | NVIDIA PersonaPlex blends 1,217 hrs Fisher real calls + 2,250 hrs synthetic dialogues on Moshi, reaching 205 ms latency and 4.34–4.40/5 task adherence (Reported by source). | `sample_support` |
| Thinker-Talker multimodal models | Reasoning-speech separation | Alibaba Qwen2.5-Omni-7B separates Thinker reasoning from Talker streaming speech with TMRoPE timestamp alignment (Reported by source). | `information` |
| Thinker-Talker multimodal models | Local serving gap for Talker | Salesforce measured Qwen3-Omni local vLLM Thinker at 516 ms, cloud DashScope at 702 ms, but local Transformers full pipeline at ~146 s (Measured). | `waiting_or_movement` |
| Production streaming cascades | Sentence-buffered overlap + tool calling | Salesforce achieved 755 ms measured TTFA with Deepgram Nova-3, vLLM Qwen2.5-7B, sentence buffer, ElevenLabs, and 5 hospital tools (Measured). | `waiting_or_movement` |
| Telephony accuracy and economics | Entity accuracy + transcript endpointing | AssemblyAI-STT-3.7-Realtime-Agent reports 4.53% WER, 13.2% entity error rate, 86 ms final transcript, and 128 ms balanced silence check (Reported by source). | `information` |
| Voice orchestration and ops | Frame pipelines vs. WebRTC rooms | Pipecat 1.18.0 (FrameProcessor pipelines, Smart Turn v3) vs. LiveKit Agents 1.9.2 (AgentSession rooms, audio TurnDetector, OpenTelemetry spans; Reported by source). | `feedback_or_delay` |

## 3. Head-to-Head Architecture Comparison

| Dimension | Audio-Native Full-Duplex (Moshi, PersonaPlex) | Thinker-Talker Multimodal (Qwen2.5-Omni, Qwen3-Omni) | Streaming Cascade (STT -> LLM -> TTS on Pipecat / LiveKit) | Single-Request Sync HTTP (Push-to-Talk / IVR) |
| --- | --- | --- | --- | --- |
| Simultaneous overlap & backchannels | True full-duplex (two parallel audio streams) | Near-duplex streaming | Turn-based only (interruptions via barge-in cancel) | Turn-based only |
| Typical response latency | 160–240 ms (Reported by source) | 257 ms (Qwen2.5-Omni, Reported); 702 ms cloud / ~146 s local full (Qwen3-Omni, Measured) | 755 ms measured (Salesforce); <800 ms target / 1,500 ms ceiling (AssemblyAI) | ~134 ms P50 STT per 2 s clip (Reported by source) |
| Function calling & tool chains | Not in base Moshi; untested in multi-turn PersonaPlex | Added in Qwen3-Omni (`<tool_call>` XML tags) | Mature OpenAI-style recursive tool loops | Standard LLM tool loops |
| External knowledge & RAG | Tight 12.5 Hz audio token budget; retrieval adds 50–300 ms | Clean text/hidden-state injection into Thinker | Native 128K+ text context windows and RAG | Native text context and RAG |
| Self-hosted production viability | High for 7B chat (PyTorch, Rust/Candle, MLX) | Partial: vLLM runs Thinker only; local Talker too slow | High for LLM; local STT/TTS options exist | Cloud API or local HTTP service |
| Compliance transcripts & auditability | Inner Monologue text stream (partial audit) | Text output from Thinker | Full per-turn text transcripts + OpenTelemetry spans | Full per-turn text transcripts |
| Best fit today | Natural companions, custom-voice live chat | Multimodal vision + audio + text assistants | Enterprise phone agents, banking, medical intake | Push-to-talk, dictation, beep-delimited IVR |

## 4. Open Problems and the 2027+ Horizon

Four concrete engineering problems define the 2027+ roadmap for speech AI:

1. **Fast self-hosted Talker engines:** Open Thinker-Talker models need optimized local audio-decoder serving (such as `vLLM-Omni` Talker support). Local synthesis must drop from ~146 seconds to under 700 ms. Until then, hybrid two-step stacks (local Thinker at ~516 ms plus streaming TTS at ~220 ms) remove standalone STT.
2. **Multi-turn procedural benchmarks:** Current duplex benchmarks test short single-turn prompts and interruptions. The field needs open 15-turn enterprise benchmarks covering live database tools, medical or banking checklists, and noisy telephony entity error rates.
3. **Speculative retrieval inside duplex loops:** Injecting CRM records or RAG passages into a 200 ms loop requires predicting queries from partial speech while the caller still talks.
4. **Closed-loop observability and audio CI:** Pipecat and LiveKit now standardize on OpenTelemetry GenAI traces. Production teams will automatically turn failed calls—false interruptions, misheard digits, and dropped tools—into nightly audio simulation tests.
