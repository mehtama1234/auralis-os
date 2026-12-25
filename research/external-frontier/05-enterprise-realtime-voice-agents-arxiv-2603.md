# Why Self-Hosted Enterprise Voice Agents Still Need a Streaming Three-Stage Pipeline

- **Source URL:** https://arxiv.org/html/2603.05413v2
- **Publication Date:** March 17, 2026 (`arXiv:2603.05413v2 [cs.SD]`)
- **Authors:** Jielin Qiu, Zixiang Chen, Liangwei Yang, Ming Zhu, Zhiwei Liu, Juntao Tan, Wenting Zhao, Rithesh Murthy, Roshan Ram, Akshara Prabhakar, Shelby Heinecke, Caiming Xiong, Silvio Savarese, Huan Wang (Salesforce AI Research)
- **inspection_scope:** `complete_source_read`
- **review_status:** `draft_awaiting_meaning_review`
- **claims_allowed:** `false`

## 1. The Everyday Problem

Many companies want a self-hosted voice agent that books visits, checks orders, or queries private databases. Open-weight speech-to-speech models promise one-step speed without external cloud APIs.

When teams run those models on their own GPUs, two things break. Most open speech-to-speech models cannot call software tools. The few that support tools lack a fast local audio engine and take minutes per reply.

## 2. Five Whys to the Real Physical or System Limit

1. **Why do self-hosted end-to-end speech models fail in enterprise voice work?** Most lack function calling. The first one with function calling (`Qwen3-Omni`) has no fast local audio-synthesis server.
2. **Why is local audio synthesis so slow for `Qwen3-Omni`?** Running both Thinker and Talker locally requires HuggingFace Transformers. That backend runs at 4.6 tokens/s and ~146 s time-to-first-audio (Measured on 1x NVIDIA H200).
3. **Why cannot `vLLM` run the full `Qwen3-Omni` audio pipeline locally?** At publication time, `vLLM` 0.13.0 serves only the Thinker (516 ms audio-to-text at 168 tokens/s, Measured). It does not run the Talker audio synthesizer.
4. **Why does a naive turn-based pipeline feel too slow instead?** Running speech recognition, text generation, and speech synthesis sequentially takes about 1,600 ms (400 + 800 + 400 ms, Reported by source).
5. **Why does overlapping work across stages cut that delay in half?** Sending each finished sentence to TTS while the LLM writes the next sentence removes idle waiting between stages.

**Fundamental Limit:** `waiting_or_movement`. Sequential handoffs and unoptimized local Mixture-of-Experts audio decoding force the caller to wait before sound begins.

## 3. How This Work Solves It

Salesforce AI Research benchmarks native speech-to-speech models against a from-scratch **streaming cascaded pipeline**. They release the full codebase as a nine-chapter tutorial.

First, they measure two native speech-to-speech generations on one NVIDIA H200 GPU (Measured):

- **Qwen2.5-Omni-7B (BF16):** Text-only takes 0.71 s. Text-plus-audio takes 26.5 s for 13.8 s of speech (1.93x real-time factor). Sentence streaming still needs 13.2 s time-to-first-audio (1.94x real-time factor) and has no function calling.
- **Qwen3-Omni-30B-A3B (30B total, 3B active MoE, `<tool_call>` XML tags):**
  - Local `vLLM` Thinker only: 48 ms time-to-first-text, 516 ms audio-to-text, 168 tokens/s. Supports function calling, no audio output.
  - Local Transformers full pipeline: 145,694 ms (~146 s) time-to-first-audio, 2.91x real-time factor, 4.6 tokens/s.
  - Cloud DashScope Realtime API: 449 ms time-to-first-text, 702 ms average time-to-first-audio (685 ms best). Partial function calling, cloud-only.

Because no self-hosted Talker runs in real time, the authors build a streaming three-stage pipeline:

- **Streaming STT:** Deepgram Nova-3 over WebSocket in 20 ms chunks (640 bytes, 16 kHz PCM). Measured P50 latency is 337 to 509 ms (184 ms minimum).
- **Streaming LLM:** `vLLM` serving `Qwen2.5-7B-Instruct` on an H200. Warm P50 time-to-first-token is 337 ms (318 ms min, 17.5 tokens/s). Cloud GPT-4.1-mini measures 457 ms P50.
- **Sentence Buffer:** Collects streamed tokens and sends each complete sentence (minimum 10 characters) to TTS. It ignores abbreviations such as "Dr." and decimal points.
- **Streaming TTS:** ElevenLabs `eleven_turbo_v2_5` via `stream()`. Measured P50 time-to-first-byte is 219 to 236 ms (0.05x to 0.10x real-time factor).
- **VAD & Web Client:** Silero VAD (2 MB, under 1 ms per 32 ms chunk on CPU) with a 700 ms silence trigger. Browser `AudioWorklet` handles capture and playback.

In an end-to-end test (Measured), LLM first token (296 ms), sentence detection (143 ms), and TTS synthesis (316 ms) give **755 ms measured time-to-first-audio** (729 ms best estimated with self-hosted `vLLM`). The hospital agent supports five live function-calling tools.

## 4. Where It Still Breaks & Disproof Test

The reference pipeline self-hosts the LLM, yet it still calls commercial APIs for Deepgram STT and ElevenLabs TTS. Cold starts on `vLLM` spiked time-to-first-token to 4,327 ms (Measured). The cascade also lacks simultaneous overlap, and its 700 ms silence wait adds turn-end delay.

**Disproof Test:** Deploy a self-hosted `vLLM-Omni` Talker for `Qwen3-Omni`, or swap in local open-weight STT and TTS models. Measure P95 time-to-first-audio during multi-step tool calls. If a local `vLLM-Omni` Talker matches 755 ms with full tool calling, cascades are no longer the only self-hosted option.

## 5. What Comes Next (2027+)

First, serving engines such as `vLLM-Omni` need optimized local execution for multi-codebook Talker decoders. Second, hybrid two-step pipelines—pairing a local `Qwen3-Omni` Thinker (516 ms) with fast streaming TTS (~220 ms, ~736 ms combined estimate, Reported by source)—can remove standalone STT.
