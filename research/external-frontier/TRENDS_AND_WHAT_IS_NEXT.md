# Why Voice Software Shifted From Chasing Raw Speed to Controlling Knowledge, Tools, and Turn Timing

- **Synthesis Scope:** 7 verified external frontier sources (2024–2026) pinned in `SOURCES.json`
- **review_status:** `draft_awaiting_meaning_review`
- **claims_allowed:** `false`

## 1. The Big-Picture Shift in Voice Software

In 2024, voice software headlines focused on one number: how fast a system spoke its first word. Kyutai's Moshi showed that a 7-billion-parameter two-way voice model using a 12.5-steps-per-second sound compressor could listen and speak at the same time in 0.20 seconds (Reported by source).

By late 2026, first-word reply speed stopped being the main roadblock. Step-by-step phone chains now reach a 0.75-second wait until the first spoken word (Measured by Salesforce AI Research). AssemblyAI reports final written transcripts in 0.09 seconds and live spoken replies starting in about 0.09 seconds (Reported by source). The real engineering battleground moved to four harder problems:

- **Role and voice control** without losing natural interruptions (NVIDIA PersonaPlex).
- **Live software tools and company records** without blowing up reply delay or memory limits (Salesforce study, Sopyła 2026 review).
- **Name and number accuracy and turn timing** on noisy phone lines (AssemblyAI 2026 voice stack).
- **Call-flow management, testing, and step-by-step call logs** across live calls (Pipecat 1.18.0 vs. LiveKit Agents 1.9.2).

No single 2026 design wins on every test. Direct voice-to-voice models win on overlapping speech and natural interruptions. Step-by-step phone chains still win on self-hosted software tools, searching long company documents, full written audit records, and swapping out individual parts.

## 2. Trends and Subtrends Across the Frontier

| Trend | Subtrend | Concrete Evidence From Sources | Primary Limit Addressed |
| --- | --- | --- | --- |
| Models that listen and speak at the same time | Low-rate live sound compressors | Kyutai Mimi shrinks 24,000 sound samples per second down to 12.5 small sound steps per second in a tiny 1.1-kilobit stream with a 0.08-second step delay (Reported by source). | `feedback_or_delay` |
| Models that listen and speak at the same time | Combined voice sample and written role instructions | NVIDIA PersonaPlex blends 1,217 hours of real Fisher phone calls with 2,250 hours of computer-generated practice calls on Moshi, reaching a 0.20-second average reply delay and 4.34–4.40 out of 5 on following the caller's rules (Reported by source). | `sample_support` |
| Split Thinker-Talker models (voice, video, and text together) | Separating reasoning from speaking | Alibaba Qwen2.5-Omni-7B separates the Thinker that plans answers from the Talker that streams speech, aligning audio and video with shared time stamps (Reported by source). | `information` |
| Split Thinker-Talker models (voice, video, and text together) | Slow local voice engine | Salesforce measured Qwen3-Omni's local Thinker on a fast text server at 0.52 seconds and its cloud service at 0.70 seconds, while running the full Thinker and Talker locally took about 146 seconds (Measured). | `waiting_or_movement` |
| Step-by-step phone chains | Sentence-by-sentence overlap with live tools | Salesforce reached a 0.75-second wait until the first spoken word using Deepgram Nova-3, a fast text server running Qwen2.5-7B, a sentence buffer, ElevenLabs, and 5 hospital booking tools (Measured). | `waiting_or_movement` |
| Phone-line accuracy and cost | Name/number accuracy and smart pause checks | AssemblyAI's live listener reports fewer than 5 wrong words per 100 overall (4.53%), 13 wrong names or medical terms per 100 (13.2%), final written words in 0.09 seconds, and a balanced turn-end check in 0.13 seconds (Reported by source). | `information` |
| Call-flow managers and live operations | Explicit step chains vs. live browser call rooms | Pipecat 1.18.0 uses explicit processing steps and Smart Turn v3, while LiveKit Agents 1.9.2 uses managed call rooms, an audio turn listener, and step-by-step call logs (Reported by source). | `feedback_or_delay` |

## 3. Head-to-Head System Design Comparison

| Dimension | Direct Voice-to-Voice (Moshi, PersonaPlex) | Split Thinker-Talker (Qwen2.5-Omni, Qwen3-Omni) | Step-by-Step Phone Chain (Hear -> Write Words -> Think -> Speak on Pipecat / LiveKit) | Single-Request Turn System (Push-to-Talk / Press-1 Phone Menus) |
| --- | --- | --- | --- | --- |
| Overlapping speech & short listening cues like "uh-huh" | True two-way listening and speaking on two parallel audio tracks | Nearly two-way streaming | One speaker at a time (cutting in mid-sentence cancels current playback) | One speaker at a time |
| Typical reply delay | 0.16 to 0.24 seconds (Reported by source) | 0.26 seconds (Qwen2.5-Omni, Reported by source); 0.70 seconds cloud / about 146 seconds local full setup (Qwen3-Omni, Measured) | 0.75 seconds measured (Salesforce); under 0.80 seconds target / 1.5 seconds caller hang-up ceiling (AssemblyAI) | About 0.13 seconds median transcription per 2-second clip (Reported by source) |
| Calling software tools | Not in base Moshi; untested across multi-turn PersonaPlex calls | Added in Qwen3-Omni via structured tool tags (`<tool_call>`) | Mature multi-step software tool loops | Standard text-model tool loops |
| Looking up live company records | Tight 12.5-steps-per-second audio memory budget; lookup adds 0.05 to 0.30 seconds | Clean text and internal-state handoff into the Thinker | Native long text windows (128,000+ words/pieces) and live record lookups | Native text windows and live record lookups |
| Running on your own servers | Strong for 7-billion-parameter chat (PyTorch, Rust/Candle, Apple MLX) | Partial: fast text server runs the Thinker only; local Talker is too slow | Strong for the text model; local listening and speaking options exist | Cloud service or local web server |
| Written audit logs & compliance | Inner Monologue text stream (partial record) | Written text output from the Thinker | Full written transcript of every turn plus step-by-step call logs | Full written transcript of every turn |
| Best fit today | Natural voice companions and custom-voice live chat | Assistants using voice, video, and text together | Business phone agents, banking, and medical intake | Push-to-talk, dictation, and beep-prompted phone menus |

## 4. Open Problems and What Comes Next (2027+)

Four concrete engineering problems define the 2027+ roadmap for voice software:

1. **Fast self-hosted Talker engines:** Open Thinker-Talker models need a much faster local voice generator so local speaking drops from about 146 seconds to under 0.70 seconds. Until then, a two-part bridge—pairing a local Thinker (about 0.52 seconds) with a live voice speaker (about 0.22 seconds)—removes the separate speech-to-text step.
2. **Multi-turn business call tests:** Current two-way voice tests check short, single-turn role instructions and interruptions. The field needs open 15-turn business call tests covering live database tools, medical or banking checklists, and wrong-name rates on noisy phone lines.
3. **Early record lookups while the caller still speaks:** Bringing customer records or policy text into a 0.20-second loop requires predicting the right search query from partial speech before the caller finishes their sentence.
4. **Live two-way monitoring and automated audio testing:** Pipecat and LiveKit now share a common format for step-by-step call logs. Operations teams will automatically turn failed calls—false interruptions, misheard numbers, and dropped tool calls—into nightly simulated phone tests.

Note: Technical identifiers pinned in `research/external-frontier/SOURCES.json` include Kyutai Mimi (`24 kHz`, `12.5 Hz`, `1.1 kbps`, `80 ms`), `TMRoPE`, `vLLM`, `vLLM-Omni`, `WebRTC`, `SIP`, `OpenTelemetry`, `WER`, and `arXiv:2603.05413v2`.
