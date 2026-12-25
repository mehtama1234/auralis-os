# Why Modeling Two Audio Streams at Once Cuts Voice Delay to 200 Milliseconds

- **Source URL:** https://github.com/kyutai-labs/moshi
- **Publication Date:** 2024 (Paper arXiv:2410.00037; repository active through 2025–2026, latest commit `e6a55d2`)
- **Authors:** Alexandre Défossez, Laurent Mazaré, Manu Orsini, Amélie Royer, Patrick Pérez, Hervé Jégou, Edouard Grave, Neil Zeghidour (Kyutai)
- **inspection_scope:** `complete_source_read`
- **review_status:** `draft_awaiting_meaning_review`
- **claims_allowed:** `false`

## 1. The Everyday Problem

On a normal phone call, people do not wait for long silences before replying. You say "yeah" while the other person talks. You also jump in mid-sentence to correct a mistake.

Standard voice bots cannot do this. They wait for a silence detector to decide you finished speaking. Next, they run speech recognition, a text model, and a voice synthesizer in sequence. That waiting adds dead air and blocks natural overlap.

## 2. Five Whys to the Real Physical or System Limit

1. **Why do classic voice pipelines have high turn-taking delay?** Three separate models run one after another once a silence timer expires.
2. **Why can a text model not process raw microphone audio directly?** Raw 24 kHz audio produces 24,000 samples per second. That rate overwhelms step-by-step language model compute.
3. **Why did earlier neural audio codecs still run too fast for live dialogue?** Older codecs such as SpeechTokenizer and SemantiCodec ran at 50 frames per second (50 Hz) and were non-streaming.
4. **Why does generating audio tokens alone hurt spoken intelligence?** Without text anchors, a pure audio model drifts linguistically and loses factual focus.
5. **Why must the model track both speakers on parallel streams?** If a model tracks only one speaker at a time, it cannot listen while speaking.

**Fundamental Limit:** `feedback_or_delay`. Sequential turn-based processing and high-rate non-streaming codecs create round-trip delay that breaks live conversational feedback.

## 3. How This Work Solves It

Kyutai built **Moshi**, a 7-billion-parameter full-duplex speech-text model. It pairs with **Mimi**, a streaming **neural audio codec** (a neural network that turns sound into digital codes and back).

Mimi removes the speed bottleneck at the audio boundary:

- It compresses 24 kHz audio down to a 12.5 Hz token stream at 1.1 kbps bitrate (Reported by source).
- Each frame is 80 ms long. Encoding and decoding stream continuously with 80 ms codec latency (Reported by source).
- Because 12.5 Hz sits close to text token speed (3 to 4 Hz, Reported by source), Moshi takes far fewer steps per second.
- Mimi distills its first codebook from WavLM. One codec therefore preserves both word meaning and vocal sound quality.

Moshi models two parallel audio streams at once: one for the user and one for itself. Alongside these streams, Moshi predicts text tokens for its own speech, called **Inner Monologue**. Predicting its own words in text improves linguistic quality without breaking the live audio loop.

A 7B-parameter **Temporal Transformer** tracks dependencies across time steps. A smaller **Depth Transformer** resolves multiple codebook tokens inside each single time step.

Verified latency and runtime facts from the repository (Reported by source):

- **Theoretical latency:** 160 ms total (80 ms Mimi frame plus 80 ms acoustic delay).
- **Practical overall latency:** As low as 200 ms on an NVIDIA L4 GPU.
- **Three inference backends:** PyTorch (`moshi/`, needs ~24 GB GPU memory unquantized), MLX (`moshi_mlx/`, 4-bit, 8-bit, and bf16 for macOS and iPhone), and Rust/Candle (`rust/`, CUDA or Metal server plus `rustymimi`).
- **Released weights (CC-BY 4.0):** Moshiko (male voice), Moshika (female voice), and Mimi. Code licenses are MIT (Python, web UI) and Apache-2.0 (Rust).

## 4. Where It Still Breaks & Disproof Test

Moshi ships with only two fixed synthetic voices (Moshiko and Moshika). The base repository has no role prompting or function calling. Its barebones CLI clients lack echo cancellation and frame skipping under lag. Kyutai recommends the web UI for echo cancellation. Remote Gradio tunnels routed through the US can add up to 500 ms latency from Europe (Reported by source).

**Disproof Test:** Run Moshi's CLI client on an open laptop speaker without browser echo cancellation, or test a structured API booking flow. If Moshi reacts to its own echo or drops account rules, the base model still needs echo control and task layers.

## 5. What Comes Next (2027+)

Kyutai's multi-stream codebase already powers Hibiki (simultaneous translation) and Delayed Streams Modeling for standalone STT and TTS. The next engineering step is combining Mimi's 12.5 Hz codec with dynamic role prompting, tool calling, and quantized low-VRAM servers.
