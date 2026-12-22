# Why can a speech tool spell normal sentences fine yet botch a rare drug name?

> **Status:** `draft_awaiting_meaning_review` · `claims_allowed: false` · **Everyday words:** word, space, blend, guess, name

## Layer 1 — Everyday Puzzle & Plain Answer
**Puzzle:** Why can a speech tool spell everyday sentences fine yet botch a rare person's name or drug dose?

Spoken words have no spaces and blend into each other. To untangle them, the tool leans on common word patterns. That smart guess helps normal sentences, yet it can overwrite a rare name with a familiar word. If speakers paused clearly after every word and only used a tiny fixed word list, context guessing would barely be needed.

## 5-Rung Why-Ladder (Fundamental Limit: `information`)
1. **What changed:** Recognizers infer word sequences jointly over learned sound units and context. They allow soft boundaries instead of rigid dictionary cuts.
2. **Why it helps:** Soft boundaries handle blended sounds, fast speech, and new names. They avoid snapping every mumbled clip to a wrong dictionary entry.
3. **Why that matters:** Spoken words have no spaces between them, and neighboring sounds physically reshape each other. Rigid cut-and-match rules break on everyday talk.
4. **Simple picture:** Imagine reading cursive handwriting with no spaces between words. You read whole strokes and sentence flow together instead of chopping each letter with scissors first.
5. **What would disprove it:** Cut speech at fixed silence gaps and match a static dictionary. If that matches joint decoding on conversation, soft alignment is unneeded.

## Layer 2 — Familiar Example, Break Point & Transfer Check
- **Familiar situation:** Autocorrect on a phone keyboard: it fixes messy typing fast, yet it constantly turns your friend's unusual last name into an ordinary dictionary word.
- **Where the analogy breaks:** Typing gives discrete keystrokes with spaces, whereas speech has no gaps between words and carries timing, hesitation, and accent inside one continuous wave.
- **Boundary / counterexample:** Strong context biasing helps rare names yet can overwrite an unusual spoken phrase with a more common expectation.
- **Transfer puzzle:** Two medical dictation tools both score 10% word error on a clinic test. Tool A drops 'um' and 'uh'; Tool B swaps drug names and doses. Why does word error fail to separate them? *Predict what breaks and name the missing first-principles guard.*
  - *Strong answer:* Explains that word error counts every edit equally, so harmless filler drops and dangerous drug-name swaps produce the exact same 10% score.
  - *Common misconception:* Treats both tools as equally safe because their headline word error score is identical.

## Layer 3 — Technical Names & Provenance
- **Technical names:** **Coarticulation & alignment** (Neighboring sounds blending together with no visible spaces between words.), **Context biasing** (Giving the tool a list of rare names so it stops overwriting them with common words.), **Word Error Rate (WER) vs. entity error** (Counting all word edits equally versus checking whether critical names and numbers survived.)
- **Source:** `research/deep-surveys/03-sound-to-words.md` (SHA-256: `8695099308db9ef5…`)
- **What proof does not establish:** Pinned to Essay 3 (reports/blogs/03-from-sound-to-words-and-structured-speech.md, 142 INTERSPEECH 2025 placements) and Lab Exp 3 (Levenshtein WER vs. entity error).
