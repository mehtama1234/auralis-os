# Why Listening and Speaking Together Still Needed a Way to Choose Who Is Talking

- **Source URL:** https://research.nvidia.com/labs/adlr/personaplex/
- **Publication Date:** January 15, 2026
- **Authors:** Rajarshi Roy, Jonathan Raiman, Sang-gil Lee, Teodor-Dumitru Ene, Robert Kirby, Sungwon Kim, Jaehyeon Kim, Bryan Catanzaro (NVIDIA ADLR)
- **inspection_scope:** `complete_source_read`
- **review_status:** `draft_awaiting_meaning_review`
- **claims_allowed:** `false`

## 1. The Everyday Problem

Most phone bots force a frustrating trade-off. You can give a classic voice bot a custom job and a custom voice. Yet that bot pauses awkwardly after every sentence and cannot handle interruptions.

Newer real-time speech models fix the timing problem. They listen and speak at the same time. However, early versions locked every caller into one fixed voice and one fixed personality. A bank, a clinic, or a restaurant could not tell the model what role to play.

## 2. Five Whys to the Real Physical or System Limit

1. **Why do classic voice agents feel stiff on live calls?** They run three separate programs in sequence. One transcribes speech, one writes text, and one reads text aloud.
2. **Why does running three programs in sequence break natural turn-taking?** Each stage waits for the earlier stage to pause. The system cannot hear an interruption while it speaks.
3. **Why could early simultaneous speech models not take custom roles?** They trained on fixed-persona audio streams. They had no prompt channel for text rules or target voices.
4. **Why is it hard to add custom roles to a simultaneous speech model?** Unscripted human calls have real interruptions, yet they lack task instructions. Synthetic calls follow task instructions, yet synthetic voices lack human timing.
5. **Why does that split block a single-dataset fix?** Neither dataset alone covers both natural timing and strict role instructions.

**Fundamental Limit:** `sample_support`. No single existing speech dataset contains both unscripted two-way timing and wide task instructions across separated speaker channels.

## 3. How This Work Solves It

NVIDIA PersonaPlex starts from the pretrained 7-billion-parameter Moshi model. It adds a **hybrid system prompt** that feeds two setup signals before the call begins:

- **Voice prompt:** A short audio encoding that sets vocal tone, accent, and speaking rhythm.
- **Text prompt:** Plain written instructions that define the agent's name, job, rules, and facts.

PersonaPlex uses **full-duplex** audio streams. It processes incoming caller audio and outgoing agent audio at the same time. Its **Mimi** neural audio codec turns raw sound waves into digital tokens and back at 24 kHz. A Temporal Transformer tracks the conversation over time. A Depth Transformer models audio detail at each step. The underlying Helium language model supplies general language knowledge.

To overcome the `sample_support` gap, NVIDIA blended two training sources in one stage using one shared prompt format:

- **Real calls:** 7,303 real conversations (1,217 hours, Reported by source) from the Fisher English corpus. GPT-OSS-120B added text role descriptions after the fact.
- **Synthetic role calls:** 39,322 synthetic assistant conversations (410 hours, Reported by source) and 105,410 synthetic customer service conversations (1,840 hours, Reported by source). Qwen3-32B and GPT-OSS-120B wrote the scripts. Chatterbox TTS generated the audio.

Because both sources share one prompt format, the model keeps natural listener cues ("uh-huh", "oh okay") from real calls. At the same time, it follows facts from synthetic calls. NVIDIA reports that under 5,000 hours of directed fine-tuning on Moshi weights was enough (Reported by source).

Key benchmark numbers from the source (Reported by source, FullDuplexBench and NVIDIA's ServiceDuplexBench):

- **Smooth turn-taking success:** 90.8% for PersonaPlex. Moshi scores 94.1%, and Gemini Live (`gemini-2.0-flash-live-001`, Sep 2025) scores 65.5%.
- **User interruption and pause handling:** PersonaPlex scores 95.0% on user interruption and 60.6% on pause handling (82.1% overall average).
- **Average latency:** 0.205 seconds for PersonaPlex (0.170 s smooth turn-taking, 0.240 s interruption). Moshi averages 0.261 seconds, and Gemini Live averages 1.242 seconds.
- **Task adherence (GPT-4o judge, 0 to 5 scale):** PersonaPlex averages 4.34 (4.29 FullDuplexBench, 4.40 ServiceDuplexBench). Moshi scores 1.26, Freeze-Omni scores 3.82, Gemini Live scores 4.05, and Qwen 2.5 Omni scores 3.68.

## 4. Where It Still Breaks & Disproof Test

NVIDIA self-reported these benchmarks. ServiceDuplexBench had not yet been released at publication time. The source evaluates assistant and customer service prompts, not live database lookups or multi-step tool calls. Audio tokens also consume context space quickly over long calls.

**Disproof Test:** Give PersonaPlex an unseen 15-turn support workflow with live database lookups and strict field collection. Compare its completion rate against a text-prompted streaming cascade. If PersonaPlex forgets earlier facts once call length grows, hybrid prompting alone cannot carry long enterprise workflows.

## 5. What Comes Next (2027+)

The next step is adding reliable mid-call tool calling and external memory retrieval without losing sub-250 ms interruption speed. Releasing ServiceDuplexBench will also let independent labs verify whether blended training holds up outside NVIDIA's tests.
