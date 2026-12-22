# End-to-End Speech System Architectures & Tradeoffs

**Updated:** 2026-11-29  
**Topologies covered:** 5

> **Evidence boundary:** Latency budgets and cost bands are engineering reference ranges synthesized from published API docs and open frameworks (2024-2026), not independent load-test measurements.

## Latency Budget Comparison (Time to First Audio, ms)

| Architecture | Network/Capture | Turn/VAD | Encode/STT | Reasoning | Decode/TTS | Total TTFA | Cost Band | Tool Reliability |
|---|---:|---:|---:|---:|---:|---:|---|---|
| **Cascaded Voice Agent (STT -> LLM -> TTS)** | 90 | 280 | 180 | 260 | 110 | **920 ms** | Low-medium ($0.03-$0.08 / min) | High |
| **Native Full-Duplex Speech-to-Speech** | 90 | 60 | 40 | 190 | 50 | **430 ms** | High ($0.15-$0.35 / min) | Medium |
| **Hybrid Speech-Adapter Agent** | 90 | 220 | 90 | 240 | 110 | **750 ms** | Medium ($0.06-$0.14 / min) | High |
| **On-Device / Edge Voice Pipeline** | 15 | 180 | 110 | 160 | 75 | **540 ms** | Near-zero marginal cost (device compute) | Medium |
| **Wearable & Hearing-Aid Acoustic Pipeline** | 2 | 0 | 3 | 0 | 4 | **9 ms** | Hardware BOM + ultra-low battery budget | Not applicable (acoustic pass-through) |

---

## Cascaded Voice Agent (STT -> LLM -> TTS)

- **Best for:** Customer support, booking, and enterprise calls needing strict tool-call accuracy.
- **Pipeline:** `WebRTC -> Silero VAD + Semantic Turn -> Streaming STT -> Text LLM -> Streaming TTS`
- **Total reference TTFA:** `920 ms` · **Cost band:** Low-medium ($0.03-$0.08 / min)
- **Barge-in handling:** Good with semantic turn detection and echo cancellation
- **Reference stacks:** [LiveKit Agents: Open-Source WebRTC Voice Agent Framework and Turn Detector](https://github.com/livekit/agents) (LiveKit); [Pipecat: Open-Source Framework for Real-Time Voice and Multimodal Agents](https://github.com/pipecat-ai/pipecat) (Daily); [Deepgram Nova-3 Real-Time Streaming Speech-to-Text API](https://developers.deepgram.com/) (Deepgram); [Cartesia Sonic: State-Space Streaming Voice Synthesis](https://docs.cartesia.ai/) (Cartesia); [ElevenLabs Flash v2.5 and Conversational AI Platform](https://elevenlabs.io/docs) (ElevenLabs)
- **Primary failure modes:**
  - Drops speaker tone, sarcasm, and laughter at the text boundary.
  - Four separate network hops compound tail latency under jitter.
  - Acoustic VAD cuts speakers off during thoughtful pauses.

## Native Full-Duplex Speech-to-Speech

- **Best for:** Natural coaching, tutoring, and expressive companions where tone and overlap matter.
- **Pipeline:** `WebRTC -> Neural Audio Codec -> Multimodal Audio LLM -> Streaming Audio Codec`
- **Total reference TTFA:** `430 ms` · **Cost band:** High ($0.15-$0.35 / min)
- **Barge-in handling:** Native simultaneous listening and speaking
- **Reference stacks:** [OpenAI Realtime API and Native Speech-to-Speech Audio Models](https://platform.openai.com/docs/guides/realtime) (OpenAI); [Gemini Multimodal Live API for Low-Latency Audio and Tool Use](https://ai.google.dev/gemini-api/docs/live) (Google DeepMind); [Moshi: A Speech-Text Foundation Model for Real-Time Full-Duplex Dialogue](https://arxiv.org/abs/2410.00037) (Kyutai); [Qwen2.5-Omni Technical Report: End-to-End Multimodal Speech and Text](https://github.com/QwenLM/Qwen2.5-Omni) (Alibaba Qwen)
- **Primary failure modes:**
  - Weaker strict function calling and schema adherence than top text LLMs.
  - Higher inference cost per audio minute limits high-volume call centers.
  - Harder to audit or redact mid-pipeline without a clean text layer.

## Hybrid Speech-Adapter Agent

- **Best for:** Voice apps needing tone awareness and jargon accuracy while keeping modular TTS.
- **Pipeline:** `WebRTC -> Speech Encoder Adapter -> Text+Audio LLM -> Streaming TTS`
- **Total reference TTFA:** `750 ms` · **Cost band:** Medium ($0.06-$0.14 / min)
- **Barge-in handling:** Good with streaming turn detector
- **Reference stacks:** [Qwen2.5-Omni Technical Report: End-to-End Multimodal Speech and Text](https://github.com/QwenLM/Qwen2.5-Omni) (Alibaba Qwen); [Sesame Conversational Speech Model (CSM-1B)](https://github.com/SesameAILabs/csm) (Sesame); [CosyVoice 2: Scalable Streaming Speech Synthesis with Large Language Models](https://github.com/FunAudioLLM/CosyVoice) (Alibaba FunAudioLLM)
- **Primary failure modes:**
  - More complex to fine-tune and deploy than off-the-shelf STT APIs.
  - Still relies on a separate TTS step for voice consistency.
  - Long audio histories expand token windows rapidly.

## On-Device / Edge Voice Pipeline

- **Best for:** Cars, smart homes, kiosks, and privacy-strict apps that must work offline.
- **Pipeline:** `Local Mic -> Silero VAD -> Quantized ASR -> Small Local LM -> Lightweight TTS`
- **Total reference TTFA:** `540 ms` · **Cost band:** Near-zero marginal cost (device compute)
- **Barge-in handling:** Fast local echo cancellation and VAD
- **Reference stacks:** [Moonshine: Speech Recognition for Live Transcription and Edge Voice Commands](https://github.com/usefulsensors/moonshine) (Useful Sensors); [Kokoro-82M: Lightweight Open-Weight Neural Text-to-Speech](https://huggingface.co/hexgrad/Kokoro-82M) (Hexgrad / Open Community); [Silero VAD: Pre-Trained Enterprise-Grade Voice Activity Detector](https://github.com/snakers4/silero-vad) (Silero Team)
- **Primary failure modes:**
  - Tight RAM and NPU budgets cap vocabulary and reasoning depth.
  - Struggles with rare accents and open-domain world knowledge.
  - Model updates require app or firmware releases.

## Wearable & Hearing-Aid Acoustic Pipeline

- **Best for:** Earbuds, hearing aids, and smart glasses operating in crowded rooms.
- **Pipeline:** `Multi-Mic Array -> On-Chip Spatial Beamformer -> Low-Delay Denoiser -> Earphone Out`
- **Total reference TTFA:** `9 ms` · **Cost band:** Hardware BOM + ultra-low battery budget
- **Barge-in handling:** Continuous real-time audio under 10 ms
- **Reference stacks:** [AirPods Pro 2 Voice Isolation and Clinical-Grade Hearing Aid Pipeline](https://www.apple.com/airpods-pro/hearing-health/) (Apple); [Project Aria and Ray-Ban Meta Multi-Microphone Egocentric Audio](https://www.projectaria.com/) (Meta Reality Labs); [Krisp On-Device Noise Cancellation and Accent Localization](https://krisp.ai/developers/) (Krisp)
- **Primary failure modes:**
  - Delays above 10 ms cause jarring comb-filtering with leaked direct sound.
  - Head movement shifts target talker direction continuously.
  - Aggressive noise cuts make voices sound metallic or hide safety cues.
