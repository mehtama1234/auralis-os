# First-Principles MML Brief: Cross-Arena Speech Trends: Academia, Industrial Labs, and Production (2024-2026)

> **Review status:** `draft_awaiting_meaning_review` · **Claims allowed:** `false`  
> **Packet ID:** `conference_topic:speech-cross-arena-trends-2026` · **Kind:** `conference_topic`  
> **Source:** `reports/SPEECH_CROSS_ARENA_TRENDS.md` (`sha256: 78f9851ec862cd90...`) · **Inspection scope:** `complete_source_read`

---

## 5-Rung Why-Ladder

1. **What changed:** Modern speech systems replace multi-hop text chains and dense 75 Hz frames with 12.5 Hz tokens and meaning-aware turn detectors.
2. **Why it helps:** Six times fewer sound units let models reply live. Checking finished sentences stops fixed timers from cutting people off.
3. **Why that matters (`feedback_or_delay`):** Live talk breaks when waiting crosses a few hundred milliseconds. Every extra handoff adds wait and drops tone and overlap.
4. **Simple picture:** Imagine talking through three clerks in a line who wait for full silence. One bilingual listener removes the wait between notes.
5. **Disproof test:** Add three serial hops and a 1,200 ms silence timer. If caller satisfaction matches a 250 ms semantic detector, this limit fails.

---

## Layer 1 — Everyday Words First

**Declared ordinary words:** `pause`, `wait`, `turn`, `handoff`, `tone`

**Question & purpose:** Why do voice tools still feel stiff or interrupt you, even when they hear your words right?

**Plain answer:** Old voice tools pass your speech through helpers in a line. Each handoff adds a wait and drops your tone. Blind pause timers either cut your turn short or wait too long.

**Answer-changing condition:** If you only need notes typed up later, waiting does not hurt. When two sides trade turns live, extra handoffs break flow.

---

## Layer 2 — Familiar Analogy & Transfer Practice

**Familiar situation:** Passing a message through a relay of three clerks who only pass their notepad forward after the speaker stops talking for two full seconds.

**What the analogy does NOT preserve:** Human clerks do not forget how to fill out a strict booking form just because they hear your voice directly. In real software today, direct audio models cut waiting time but still make more mistakes on strict lookups and tool calls than text-based chains.

**Unfamiliar transfer puzzle:** A hospital deploys a live voice helper for nurses logging medicine doses in a noisy ward. The team can pick either a 430 ms direct voice model that occasionally mis-enters rare drug spellings, or a 920 ms three-step chain with strict form checks and a meaning-aware pause detector. Which constraint should decide the design, and why?

### Transfer Rubric
- **Strong:** Identifies that the answer depends on which failure hurts more: the direct model lowers waiting and keeps tone, while the three-step chain protects exact drug names and structured entries, and explains how a meaning-aware pause check reduces mid-sentence cutoffs without sacrificing form checks.
- **Partial:** Picks one option based solely on speed (430 ms) or solely on accuracy without naming the tradeoff between turn-taking delay and structured-action reliability.
- **Misconception:** Assumes the faster direct voice model is strictly better at every step, or assumes word-count accuracy alone guarantees safe live turn-taking and correct drug entries.

---

## Layer 3 — Precise Terms & Evidence Boundaries

| Technical Term | Plain-Language Anchor |
|---|---|
| `Full-duplex speech-to-speech (S2S)` | One model listening and speaking at the same time without a text handoff in the middle. |
| `Semantic turn-taking / endpointing` | Checking both the words so far and the voice tone to tell a thinking pause from the end of a turn. |
| `Low-bitrate neural audio codec (12.5 Hz RVQ)` | Compressing sound into six times fewer compact pieces per minute so a model can keep up live. |
| `Cascaded pipeline (VAD -> STT -> LLM -> TTS)` | Passing speech through separate listening, thinking, and speaking helpers in a line, which adds handoff wait but keeps strict tool checks. |
| `Time to first audio (TTFA)` | The total wait from when you finish your turn until you hear the first sound of the reply. |

**Evidence boundary:** Synthesized from 24 cross-arena trends across 48 dated industrial-lab, production, and adjacent-venue sources plus 1,179 INTERSPEECH 2025 and 3,864 ICASSP 2026 records. Vendor latency numbers are author- or vendor-reported; mechanism tradeoffs (turn-taking cuts, codec token budgets, and WER vs. entity failure) are independently verified in the zero-GPU lab.

**Deterministic verification:** `python3 lab/run_speech_lab.py && python3 scripts/verify_lab.py`

**Pinned source records:**
- reports/SPEECH_CROSS_ARENA_TRENDS.md (8 themes, 34 subthemes, 24 trends, 48 sources)
- data/arxiv-speech-velocity.json (Speech LLMs & dialogue: 107 in 2024 -> 268 in 2025 -> 507 in 2026)
- data/speech-architectures.json (Cascaded ~920 ms TTFA vs. Native S2S ~430 ms TTFA vs. Hearing-aid DSP ~9 ms)
- data/speech-lab-results.json (Exp 4: 300 ms timer 51.0% false cuts vs. semantic detector 6.0%; Exp 5: 12.5 Hz = 6,000 tokens/min vs. 75 Hz = 36,000 tokens/min)
