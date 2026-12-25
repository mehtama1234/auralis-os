# First-Principles MML Brief: Why can self-training make a speech tool worse for regional accents while average scores rise?

> **Review status:** `draft_awaiting_meaning_review` · **Claims allowed:** `false`  
> **Packet ID:** `domain_synthesis:07-multilingual-accents-data` · **Kind:** `domain_synthesis`  
> **Source:** `research/deep-surveys/07-multilingual-accents-data.md` (`sha256: 2440ac3c85472fea...`) · **Inspection scope:** `complete_source_read`

---

## 5-Rung Why-Ladder

1. **What changed:** Multilingual pipelines pair cross-language sharing with accent-aware data checks instead of copying English recipes or blindly filtering unlabeled clips.
2. **Why it helps:** Checking which accents survive data filtering prevents self-training loops from throwing away regional voices and amplifying majority-accent bias.
3. **Why that matters (`sample_support`):** Labeled audio is heavily concentrated in a few prestige varieties. When sparse languages rely on self-training, strict confidence filters starve rare accents of training samples.
4. **Simple picture:** A pipeline gathers unlabeled customer calls from a capital city and rural towns, then keeps only calls above 0.90 confidence. Rural callers get dropped first, shrinking their share from 29.8% to 7.6%.
5. **Disproof test:** Raise a self-training filter from 0.50 to 0.90. If regional and standard accents survive at equal rates, filtering does not shrink support.

---

## Layer 1 — Everyday Words First

**Declared ordinary words:** `accent`, `filter`, `keep`, `drop`, `fair`

**Question & purpose:** Why can automatic self-training make a speech tool worse for regional accents even while its average score goes up?

**Plain answer:** To avoid bad guesses, self-training drops clips the model feels unsure about. Because the model is already less sure on regional accents, a strict filter drops those voices first. The next round keeps mostly standard voices and becomes less fair.

**Answer-changing condition:** If the starting model were equally confident and accurate on every accent, a strict filter would keep every group evenly.

---

## Layer 2 — Familiar Analogy & Transfer Practice

**Familiar situation:** An automated speech pipeline collects unlabeled support calls from across a country and only keeps clips where the recognizer is 90% confident: label accuracy rises to 96.4%, yet regional-accent calls vanish from training.

**What the analogy does NOT preserve:** Lowering the confidence filter too far lets genuinely wrong transcripts poison training, so teams need stratified thresholds or targeted human labels rather than removing the filter.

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

**Evidence boundary:** Lowering confidence filters too far lets noisy wrong transcripts poison training, while high filters erase minority accents.

**Deterministic verification:** `labs/lab07_multilingual_accents_data.py`

**Pinned source records:**
- reports/blogs/07-many-languages-accents-and-unequal-evidence.md (Fant pp. 5-7 baseline)
- data/speech-lab-results.json (exp7-pseudo-label-filter-bias: 0.90 filter lifts accuracy to 96.4% while dropping regional share from 29.8% to 7.6%)
