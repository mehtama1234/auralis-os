# First-Principles MML Brief: Theme 3: From Sound to Words and Structured Speech

> **Review status:** `draft_awaiting_meaning_review` · **Claims allowed:** `false`  
> **Packet ID:** `conference_topic:speech-theme-3-sound-to-words` · **Kind:** `conference_topic`  
> **Source:** `reports/blogs/03-from-sound-to-words-and-structured-speech.md` (`sha256: 7573dccd74455acc...`) · **Inspection scope:** `selected_sections_read`

---

## 5-Rung Why-Ladder

1. **What changed:** Recognizers infer word sequences jointly over learned sound units and context. They allow soft boundaries instead of rigid dictionary cuts.
2. **Why it helps:** Soft boundaries handle blended sounds, fast speech, and new names. They avoid snapping every mumbled clip to a wrong dictionary entry.
3. **Why that matters (`information`):** Spoken words have no spaces between them, and neighboring sounds physically reshape each other. Rigid cut-and-match rules break on everyday talk.
4. **Simple picture:** Imagine reading cursive handwriting with no spaces between words. You read whole strokes and sentence flow together instead of chopping each letter with scissors first.
5. **Disproof test:** Cut speech at fixed silence gaps and match a static dictionary. If that matches joint decoding on conversation, soft alignment is unneeded.

---

## Layer 1 — Everyday Words First

**Declared ordinary words:** `word`, `space`, `blend`, `guess`, `name`

**Question & purpose:** Why can a speech tool spell everyday sentences fine yet botch a rare person's name or drug dose?

**Plain answer:** Spoken words have no spaces and blend into each other. To untangle them, the tool leans on common word patterns. That smart guess helps normal sentences, yet it can overwrite a rare name with a familiar word.

**Answer-changing condition:** If speakers paused clearly after every word and only used a tiny fixed word list, context guessing would barely be needed.

---

## Layer 2 — Familiar Analogy & Transfer Practice

**Familiar situation:** Autocorrect on a phone keyboard: it fixes messy typing fast, yet it constantly turns your friend's unusual last name into an ordinary dictionary word.

**What the analogy does NOT preserve:** Typing gives discrete keystrokes with spaces, whereas speech has no gaps between words and carries timing, hesitation, and accent inside one continuous wave.

**Unfamiliar transfer puzzle:** Two medical dictation tools both score 10% word error on a clinic test. Tool A drops 'um' and 'uh'; Tool B swaps drug names and doses. Why does word error fail to separate them?

### Transfer Rubric
- **Strong:** Explains that word error counts every edit equally, so harmless filler drops and dangerous drug-name swaps produce the exact same 10% score.
- **Partial:** Says Tool B is worse for patients without explaining how the equal-weight word-error formula hides entity risk.
- **Misconception:** Treats both tools as equally safe because their headline word error score is identical.

---

## Layer 3 — Precise Terms & Evidence Boundaries

| Technical Term | Plain-Language Anchor |
|---|---|
| `Coarticulation & alignment` | Neighboring sounds blending together with no visible spaces between words. |
| `Context biasing` | Giving the tool a list of rare names so it stops overwriting them with common words. |
| `Word Error Rate (WER) vs. entity error` | Counting all word edits equally versus checking whether critical names and numbers survived. |

**Evidence boundary:** Pinned to Essay 3 (reports/blogs/03-from-sound-to-words-and-structured-speech.md, 142 INTERSPEECH 2025 placements) and Lab Exp 3 (Levenshtein WER vs. entity error).

**Deterministic verification:** `python3 lab/run_speech_lab.py && python3 scripts/verify_lab.py`

**Pinned source records:**
- reports/blogs/03-from-sound-to-words-and-structured-speech.md (Fant pp. 6-7, 11-12 baseline)
- data/speech-lab-results.json (exp3-wer-vs-entity-error: 10.0% WER with 0.0% vs. 100.0% entity error)
