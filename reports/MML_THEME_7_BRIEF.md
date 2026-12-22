# First-Principles MML Brief: Theme 7: Many Languages, Accents, and Unequal Evidence

> **Review status:** `draft_awaiting_meaning_review` · **Claims allowed:** `false`  
> **Packet ID:** `conference_topic:speech-theme-7-languages-accents-resources` · **Kind:** `conference_topic`  
> **Source:** `reports/blogs/07-many-languages-accents-and-unequal-evidence.md` (`sha256: 8cc03c7d332dd6ed...`) · **Inspection scope:** `selected_sections_read`

---

## 5-Rung Why-Ladder

1. **What changed:** Multilingual pipelines pair cross-language sharing with accent-aware data checks. They stop copying English recipes or blindly filtering unlabeled clips.
2. **Why it helps:** Checking which accents survive data filtering prevents self-training loops from throwing away regional voices and amplifying majority-accent bias.
3. **Why that matters (`sample_support`):** Labeled audio is heavily concentrated in a few prestige varieties. When sparse languages rely on self-training, strict confidence filters starve rare accents of training samples.
4. **Simple picture:** Imagine a teacher who only grades homework that looks neat and familiar. Soon the class's example binder contains only one handwriting style, and everyone else gets left behind.
5. **Disproof test:** Raise a self-training filter from 0.50 to 0.90. If regional and standard accents survive at equal rates, filtering does not shrink support.

---

## Layer 1 — Everyday Words First

**Declared ordinary words:** `accent`, `filter`, `keep`, `drop`, `fair`

**Question & purpose:** Why can automatic self-training make a speech tool worse for regional accents even while its average accuracy goes up?

**Plain answer:** To avoid bad guesses, self-training drops clips the model feels unsure about. Because the model is already less sure on regional accents, a strict filter drops those voices first. The next round trains mostly on standard voices and becomes less fair.

**Answer-changing condition:** If the starting model were equally confident and accurate on every accent, a strict filter would keep every group evenly.

---

## Layer 2 — Familiar Analogy & Transfer Practice

**Familiar situation:** A music radio station that only replays songs listeners already recognize: the skip rate drops, yet local bands get pushed off the air completely.

**What the analogy does NOT preserve:** Radio taste is subjective, whereas speech recognition needs accurate ground-truth transcripts—so lowering the filter too far genuinely lets noisy wrong labels poison training.

**Unfamiliar transfer puzzle:** A team expands a sparse-language recognizer using 1,000 unlabeled clips (70% capital-city accent, 30% rural accent). Setting a 0.90 confidence filter raises label accuracy to 95%, but rural clips drop to 12% of kept data. What should the team change?

### Transfer Rubric
- **Strong:** Identifies the precision-vs-coverage trade-off and proposes accent-stratified thresholds, targeted human labeling for rural clips, or uncertainty-aware sampling so rural sample support does not collapse.
- **Partial:** Suggests lowering the global threshold to 0.50 without addressing the noisy-label trade-off.
- **Misconception:** Keeps the 0.90 filter because 95% label accuracy looks cleaner overall.

---

## Layer 3 — Precise Terms & Evidence Boundaries

| Technical Term | Plain-Language Anchor |
|---|---|
| `Pseudo-label confidence filtering` | A strict filter that drops unfamiliar accents first and keeps standard voices. |
| `Code-switching` | Switching languages mid-sentence so single-language tools drop words and become less fair. |
| `Cross-lingual transfer` | Sharing sound patterns across languages to keep rare accents fair when data is thin. |

**Evidence boundary:** Pinned to Essay 7 (reports/blogs/07-many-languages-accents-and-unequal-evidence.md, 149 INTERSPEECH 2025 placements) and Lab Exp 7 (pseudo-label filter bias).

**Deterministic verification:** `python3 lab/run_speech_lab.py && python3 scripts/verify_lab.py`

**Pinned source records:**
- reports/blogs/07-many-languages-accents-and-unequal-evidence.md (Fant pp. 5-7 baseline)
- data/speech-lab-results.json (exp7-pseudo-label-filter-bias: 0.90 filter lifts accuracy to 96.4% while dropping regional share from 29.8% to 7.6%)
