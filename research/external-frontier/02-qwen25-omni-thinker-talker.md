# Why Splitting Thinking From Speaking Lets One Model Handle Video, Text, and Live Audio

- **Source URL:** https://qwenlm.github.io/blog/qwen2.5-omni/
- **Publication Date:** March 27, 2025
- **Authors:** Qwen Team (Alibaba)
- **inspection_scope:** `complete_source_read`
- **review_status:** `draft_awaiting_meaning_review`
- **claims_allowed:** `false`

## 1. The Everyday Problem

When you ask a voice assistant about your camera feed, most systems juggle four separate models. One reads images, another transcribes speech, a third writes text, and a fourth speaks aloud.

Forcing one neural network to output both written words and raw audio tokens directly often degrades reasoning. Audio frames arrive much faster than written words. Video frames arrive on yet another clock. Keeping sound, sight, and text aligned in real time is hard.

## 2. Five Whys to the Real Physical or System Limit

1. **Why do single-model multimodal assistants lose accuracy when asked to speak?** Generating dense audio tokens interferes with the model's text reasoning weights.
2. **Why do separate glued-together models lose context during live chat?** Passing only plain text between modules strips out vocal tone, timing, and visual cues.
3. **Why do video and audio drift out of sync inside a neural network?** Video frames and audio slices occur at different rates. Standard sequence counters lose exact timestamps.
4. **Why does waiting for a full reply ruin live voice chat?** If the voice generator waits for the entire text answer, the user sits in silence.
5. **Why must reasoning and speech synthesis share internal states on separate tracks?** The speech module needs live semantic features right away without overwriting the reasoning text space.

**Fundamental Limit:** `information`. Compressing multimodal inputs into plain text discards timing and acoustic signals. Forcing one output head to emit both text and audio causes interference.

## 3. How This Work Solves It

Qwen2.5-Omni-7B introduces the **Thinker-Talker** architecture. It is one jointly trained model divided into two cooperating parts:

- **Thinker:** A Transformer decoder paired with audio and image encoders. It reads text, images, audio, and video inputs. It outputs high-level internal representations and text tokens.
- **Talker:** A dual-track autoregressive Transformer decoder that predicts audio tokens step by step. It reads the Thinker's internal representations and shared history directly. It then streams discrete speech tokens in real time.

Because the Talker reads the Thinker's internal states directly, speech starts while the Thinker is still writing. Both parts train end to end as one model.

To keep video and audio aligned, the team added **TMRoPE (Time-aligned Multimodal RoPE)**. Position embeddings tell a Transformer where each input sits in sequence. TMRoPE tags audio and video chunks with synchronized timestamps so every sound aligns with its video frame.

Verified claims from the blog post (Reported by source; the 496-word post names benchmark wins without raw score tables):

- **Model size:** 7B parameters (`Qwen2.5-Omni-7B`). Weights and code are open on Hugging Face, ModelScope, DashScope, and GitHub.
- **Modalities supported:** Text, image, audio, and video inputs. Outputs include streaming text and speech.
- **Benchmarks named by source:** OmniBench (multimodal integration), Common Voice (speech recognition), CoVoST2 (translation), and MMAU (audio understanding). Also MMMU and MMStar (image reasoning), MVBench (video understanding), Seed-tts-eval (speech), plus MMLU and GSM8K (speech instruction following).
- **Comparisons named by source:** Outperforms similarly sized `Qwen2-Audio` on audio tasks. Matches `Qwen2.5-VL-7B` on vision tasks.

## 4. Where It Still Breaks & Disproof Test

The blog announcement publishes no end-to-end latency numbers, real-time factor measurements, or full-duplex interruption rates. The Thinker produces states that the Talker converts to speech. The post describes chunked streaming rather than simultaneous two-way overlap. The authors also note that voice command following and audio-visual collaboration still need work.

**Disproof Test:** Run `Qwen2.5-Omni-7B` locally on a single GPU with streaming speech output. Measure time-to-first-audio and real-time factor. If the Talker needs over one second to generate one second of speech locally, self-hosted live voice chat requires a faster decoder.

## 5. What Comes Next (2027+)

The Qwen team targets stronger voice command following, tighter audio-visual collaboration, and more modalities. For production teams, the next step is pairing Thinker-Talker separation with a faster local audio decoder and native tool calling.
