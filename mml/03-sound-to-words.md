# First-Principles MML Brief: Why can a speech tool spell normal sentences fine yet botch a rare drug name?

> **Review status:** `draft_awaiting_meaning_review` · **Claims allowed:** `false`  
> **Packet ID:** `domain_synthesis:03-sound-to-words` · **Kind:** `domain_synthesis`  
> **Source:** `research/deep-surveys/03-sound-to-words.md` (`sha256: 0215893e84ef9908...`) · **Inspection scope:** `complete_source_read`

---

## 5-Rung Why-Ladder

1. **What changed:** Recognizers infer word sequences jointly over learned sound units and context. They allow soft boundaries instead of rigid dictionary cuts.
2. **Why it helps:** Soft boundaries handle blended sounds, fast speech, and new names. They avoid snapping every mumbled clip to a wrong dictionary entry.
3. **Why that matters (`information`):** Spoken words have no spaces between them, and neighboring sounds physically reshape each other. Rigid cut-and-match rules break on everyday talk.
4. **Simple picture:** Say 'ice cream' and 'I scream' at normal talking speed. The air wave has no blank space between words, so a listener uses the whole sentence to pick the split.
5. **Disproof test:** Cut speech at fixed silence gaps and match a static dictionary. If that matches joint decoding on conversation, soft alignment is unneeded.

---

## Layer 1 — Everyday Words First

**Declared ordinary words:** `word`, `space`, `blend`, `guess`, `name`

**Question & purpose:** Why can a speech tool spell everyday sentences fine yet botch a rare person's name or drug dose?

**Plain answer:** Spoken words have no spaces and blend into each other. To untangle them, the tool leans on common word patterns. That guess helps normal sentences, yet it can overwrite a rare name with a familiar word.

**Answer-changing condition:** If speakers paused clearly after every word and only used a tiny fixed word list, context guessing would barely be needed.

---

## Layer 2 — Familiar Analogy & Transfer Practice

**Familiar situation:** Dictating a clinic note out loud: the tool types common phrases cleanly, yet when you speak a rare drug name or an unfamiliar patient surname, it substitutes a common word that sounds close.

**What the analogy does NOT preserve:** One dictation clip shows rare-word swaps, yet fast conversation also brings overlapping talkers, accents, and mid-sentence restarts that shift word boundaries even further.

**Unfamiliar transfer puzzle:** Two medical dictation tools both score 10% word error on a clinic test. Tool A drops 'um' and 'uh'; Tool B swaps drug names and doses. Why does word error fail to separate them?

### Transfer Rubric
- **Strong:** Explains that word error counts every edit equally, so harmless filler drops and dangerous drug-name swaps produce the exact same 10% score.
- **Partial:** Says Tool B is worse for patients without explaining how the equal-weight word-error formula hides entity risk.
- **Misconception:** Treats both tools as equally safe because their headline word error score is identical.

---

## Layer 3 — Precise Terms & Evidence Boundaries

| Technical Term | Plain-Language Anchor |
|---|---|
| `Coarticulation & alignment` | Neighboring sounds that blend together with no blank space between each word. |
| `Context biasing` | Giving the tool a list of rare names so its guess stops picking a common word. |
| `Word Error Rate (WER) vs. entity error` | Counting every word edit equally versus checking whether each critical name survived. |

**Evidence boundary:** Strong context biasing helps rare names yet can overwrite an unusual spoken phrase with a more common expectation.

**Deterministic verification:** `labs/lab03_sound_to_words.py`

**Pinned source records:**
- reports/blogs/03-from-sound-to-words-and-structured-speech.md (Fant pp. 6-7, 11-12 baseline)
- data/speech-lab-results.json (exp3-wer-vs-entity-error: 10.0% WER with 0.0% vs. 100.0% entity error)
