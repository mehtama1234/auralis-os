# Listening Through Noise, Overlap, and Missing Sound (ICASSP 2026 / INTERSPEECH 2025)

> **Status:** `draft_awaiting_meaning_review` | **Claims allowed:** `false`  
> **Packet ID:** `research_topic:listening-through-noise-and-overlap` | **Kind:** `conference_theme`  
> **Source:** `reports/blogs/02-listening-through-noise-overlap-and-missing-sound.md` (`sha256: 712e0f16801940f70552ee1d19009298b90ab00aecb59ea9ac5e93b5899bb8c2`)  
> **Inspection scope:** `selected_sections_read`

---

## 5-Rung Why-Ladder

1. **What changed:** Speech recovery systems separate requested voices from overlapping speakers, echo, and device noise while explicitly tracking when acoustic evidence is missing instead of inventing clean-sounding words.
2. **Why it helps:** Once noise or a second voice masks part of a syllable, forcing a model to guess a crisp word creates confident hallucinations; separating sources and flagging uncertainty keeps downstream transcripts honest.
3. **Why that matters (Fundamental limit: `information`):** A crowded microphone recording physically mixes multiple sound waves together, destroying information that cannot be recovered without extra cues or honest uncertainty.
4. **Simple picture:** Trying to hear a friend across a noisy cafe — when a blender drowns out a word, a good listener asks them to repeat instead of pretending they heard it clearly.
5. **Disproof test:** If a denoiser recovers exact unheard words accurately even when the microphone signal is replaced by pure static, then acoustic information was not actually lost.

---

## Mental-Model-Lab (MML) 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First
- **Declared everyday words:** `mixed`, `drowned`, `guess`, `clean`, `honest`, `sound`
- **Question & purpose:** Why can a speech cleaner make noisy audio sound crisp while still getting the words wrong?
- **Plain answer:** When noise or another voice drowns out a word, that sound is gone from the recording. A cleaner can fill the gap with a smooth guess that sounds crisp but is wrong.
- **When the answer changes:** If a second microphone or lip video captures the missing clue, the system can recover the real word instead of guessing.

### Layer 2 — Analogy, Limits & Transfer
- **Familiar situation:** Reading a rain-smudged handwritten note and filling in a blurred name with your best guess — neat handwriting on your copy does not make the guess true.
- **What the analogy does not preserve:** Readers can see the smudge on paper, whereas a denoised audio clip sounds completely clean and hides where the system guessed.
- **Unfamiliar transfer puzzle:** A courtroom transcription tool cleans up a muffled witness tape so it sounds studio-clear, yet swaps 'can' for 'can't'. Why is making the audio sound smooth dangerous?
- **Rubric:**
  - **Strong:** Explains that lost acoustic information cannot be invented reliably, and smooth-sounding output hides uncertainty from human listeners.
  - **Partial:** Says the tool misheard a word without explaining why lost signal plus smooth synthesis hides the error.
  - **Misconception:** Assumes cleaner-sounding playback always means more accurate words.

### Layer 3 — Precise Terms & Evidence Boundaries
- **Speech separation & enhancement** — pulling one voice out of mixed background noise, echo, and other speakers
- **Acoustic masking** — louder overlapping sounds drowning out the target voice in the recording
- **Hallucinated intelligibility** — filling missing sound with a clean-sounding guess that hides lost evidence

- **Evidence boundaries:** Grounded in reports/blogs/02-listening-through-noise-overlap-and-missing-sound.md (Essay 2 of 8 in The Speech Atlas covering ICASSP 2026 and INTERSPEECH 2025).
- **Verification note:** Pinned to reports/blogs/02-listening-through-noise-overlap-and-missing-sound.md; awaiting human meaning review.
