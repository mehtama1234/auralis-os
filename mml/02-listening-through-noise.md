# First-Principles MML Brief: Why does turning down noise often make a caller's voice sound muffled?

> **Review status:** `draft_awaiting_meaning_review` · **Claims allowed:** `false`  
> **Packet ID:** `domain_synthesis:02-listening-through-noise` · **Kind:** `domain_synthesis`  
> **Source:** `research/deep-surveys/02-listening-through-noise.md` (`sha256: 302cec60af147d01...`) · **Inspection scope:** `complete_source_read`

---

## 5-Rung Why-Ladder

1. **What changed:** Modern cleaners use mic direction, target-speaker cues, and learned speech patterns instead of subtracting one fixed average noise profile.
2. **Why it helps:** Target cues tell the cleaner which voice to keep when another person talks nearby. They also avoid erasing quiet consonants.
3. **Why that matters (`information`):** Real interference changes every millisecond and overlaps the same frequencies as speech. Once noise buries a quiet sound, no blind filter can tell target from intruder.
4. **Simple picture:** Two people speak at the same time in a loud cafe during a phone call. Raising volume boosts both; you need direction or a short voice sample to follow one.
5. **Disproof test:** Subtract one fixed noise profile on overlapping talkers. If quiet consonants stay clear and voices separate, target cues add nothing.

---

## Layer 1 — Everyday Words First

**Declared ordinary words:** `voice`, `crowd`, `clean`, `cue`, `guess`

**Question & purpose:** Why does turning down background noise often make a caller's voice sound muffled or robotic?

**Plain answer:** In a loud crowd, noise and quiet speech share the same sound bands. A blind filter cuts both together, leaving a clean track that loses crisp words. A voice cue lets the tool keep the right talker without wild guesses.

**Answer-changing condition:** If the noise were a steady low hum far away from human pitch, a simple fixed filter would clean the voice cleanly.

---

## Layer 2 — Familiar Analogy & Transfer Practice

**Familiar situation:** Taking a phone call in a busy coffee shop while a stranger talks at the next table: turning up the volume makes both voices louder, so your ear locks onto your friend's voice tone.

**What the analogy does NOT preserve:** In a live call, a nearby talker can move, pause, and match your caller's pitch. When a cleaner guesses buried syllables back in, it can invent a wrong word that still sounds crisp.

**Unfamiliar transfer puzzle:** A hospital call center enables a generative audio cleaner that makes noisy voices sound studio-crisp. Nurses notice it occasionally turns 'fifteen' into 'fifty'. Why does a cleaner-sounding track cause worse errors?

### Transfer Rubric
- **Strong:** Explains that generative cleaners fill buried sound with plausible guesses, trading strict faithfulness for crisp sound, which is dangerous on numbers and drug names.
- **Partial:** Notes that the cleaner made a mistake without connecting it to missing acoustic evidence being guessed back in.
- **Misconception:** Assumes a recording that sounds cleaner to human ears must always be more faithful to the spoken words.

---

## Layer 3 — Precise Terms & Evidence Boundaries

| Technical Term | Plain-Language Anchor |
|---|---|
| `Target-speaker extraction (TSE)` | Using a short voice cue to pull one person out of a crowd. |
| `Spatial beamforming` | Using tiny mic timing gaps to clean one voice from a crowd. |
| `Spectral gating / restoration` | Cutting quiet noise bands or filling buried sound with a learned guess. |

**Evidence boundary:** Target extraction fails when two overlapping speakers share nearly identical pitch, volume, and direction.

**Deterministic verification:** `labs/lab02_listening_through_noise.py`

**Pinned source records:**
- reports/blogs/02-listening-through-noise-overlap-and-missing-sound.md (Fant pp. 2-4 baseline)
- data/speech-lab-results.json (exp2-spectral-gating-snr: +5.49 dB gain at 0 dB input)
