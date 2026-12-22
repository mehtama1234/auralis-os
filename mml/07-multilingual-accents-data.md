# Why can self-training make a speech tool worse for regional accents while average scores rise?

> **Status:** `draft_awaiting_meaning_review` · `claims_allowed: false` · **Everyday words:** accent, filter, keep, drop, fair

## Layer 1 — Everyday Puzzle & Plain Answer
**Puzzle:** Why can automatic self-training make a speech tool worse for regional accents even while its average accuracy goes up?

To avoid bad guesses, self-training drops clips the model feels unsure about. Because the model is already less sure on regional accents, a strict filter drops those voices first. The next round trains mostly on standard voices and becomes less fair. If the starting model were equally confident and accurate on every accent, a strict filter would keep every group evenly.

## 5-Rung Why-Ladder (Fundamental Limit: `sample_support`)
1. **What changed:** Multilingual pipelines pair cross-language sharing with accent-aware data checks. They stop copying English recipes or blindly filtering unlabeled clips.
2. **Why it helps:** Checking which accents survive data filtering prevents self-training loops from throwing away regional voices and amplifying majority-accent bias.
3. **Why that matters:** Labeled audio is heavily concentrated in a few prestige varieties. When sparse languages rely on self-training, strict confidence filters starve rare accents of training samples.
4. **Simple picture:** Imagine a teacher who only grades homework that looks neat and familiar. Soon the class's example binder contains only one handwriting style, and everyone else gets left behind.
5. **What would disprove it:** Raise a self-training filter from 0.50 to 0.90. If regional and standard accents survive at equal rates, filtering does not shrink support.

## Layer 2 — Familiar Example, Break Point & Transfer Check
- **Familiar situation:** A music radio station that only replays songs listeners already recognize: the skip rate drops, yet local bands get pushed off the air completely.
- **Where the analogy breaks:** Radio taste is subjective, whereas speech recognition needs accurate ground-truth transcripts—so lowering the filter too far genuinely lets noisy wrong labels poison training.
- **Boundary / counterexample:** Lowering confidence filters too far lets noisy wrong transcripts poison training, while high filters erase minority accents.
- **Transfer puzzle:** A team expands a sparse-language recognizer using 1,000 unlabeled clips (70% capital-city accent, 30% rural accent). Setting a 0.90 confidence filter raises label accuracy to 95%, but rural clips drop to 12% of kept data. What should the team change? *Predict what breaks and name the missing first-principles guard.*
  - *Strong answer:* Identifies the precision-vs-coverage trade-off and proposes accent-stratified thresholds, targeted human labeling for rural clips, or uncertainty-aware sampling so rural sample support does not collapse.
  - *Common misconception:* Keeps the 0.90 filter because 95% label accuracy looks cleaner overall.

## Layer 3 — Technical Names & Provenance
- **Technical names:** **Pseudo-label confidence filtering** (A strict filter that drops unfamiliar accents first and keeps standard voices.), **Code-switching** (Switching languages mid-sentence so single-language tools drop words and become less fair.), **Cross-lingual transfer** (Sharing sound patterns across languages to keep rare accents fair when data is thin.)
- **Source:** `research/deep-surveys/07-multilingual-accents-data.md` (SHA-256: `6b93d1eb854772b1…`)
- **What proof does not establish:** Pinned to Essay 7 (reports/blogs/07-many-languages-accents-and-unequal-evidence.md, 149 INTERSPEECH 2025 placements) and Lab Exp 7 (pseudo-label filter bias).
