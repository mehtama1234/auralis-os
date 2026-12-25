# First-Principles MML Brief: How can a speech tool boast a low average error while failing atypical speakers?

> **Review status:** `draft_awaiting_meaning_review` · **Claims allowed:** `false`  
> **Packet ID:** `domain_synthesis:06-speakers-and-clinical-health` · **Kind:** `domain_synthesis`  
> **Source:** `research/deep-surveys/06-speakers-and-clinical-health.md` (`sha256: f116a7fe5572671e...`) · **Inspection scope:** `complete_source_read`

---

## 5-Rung Why-Ladder

1. **What changed:** Speech systems model speaker age, health, and atypical speech directly. They report subgroup errors instead of averaging variation away as noise.
2. **Why it helps:** Tracking subgroup errors exposes sharp failures on children, older adults, or impaired speakers that a single pooled average hides.
3. **Why that matters (`sample_support`):** Training sets mostly contain young, standard speakers. When minority voices have sparse support, one pooled score hides huge failure gaps.
4. **Simple picture:** A test set holds 850 standard adult clips at 3.5% error and 150 atypical speech clips at 23.3% error. The pooled 6.5% average hides a 6.7x error gap.
5. **Disproof test:** Test standard-trained models on dysarthric, child, and elderly speech. If errors match standard adults without adaptation, sample support is not the limit.

---

## Layer 1 — Everyday Words First

**Declared ordinary words:** `group`, `average`, `hide`, `voice`, `fit`

**Question & purpose:** How can a speech tool report a low average error while failing badly for older adults or people with speech disabilities?

**Plain answer:** Most test clips come from one big standard group. A pooled average hides a small group whose voices do not fit the usual mold. Measuring each group separately shows who the tool actually helps.

**Answer-changing condition:** If every group had equal test share and equal error rates, the pooled average and each group score would match.

---

## Layer 2 — Familiar Analogy & Transfer Practice

**Familiar situation:** Testing a phone dictation app in a clinic where 85% of volunteer clips come from healthy young staff and 15% come from stroke patients: the headline average looks strong while patient clips fail.

**What the analogy does NOT preserve:** One clinic test only shows transcription error. Collecting personal voice clips to adapt a model for health or disability also creates sensitive medical-privacy risks.

**Unfamiliar transfer puzzle:** A voice assistant reports 6.5% overall error on 1,000 test clips: 850 standard speakers at 3.5% error and 150 atypical speakers at 23.3% error. A manager approves launch based on the 6.5% headline. What is wrong with that decision?

### Transfer Rubric
- **Strong:** Shows that the 85/15 population mix masks a 6.7x higher error rate on atypical speakers, and argues for subgroup reporting and targeted adaptation before launch.
- **Partial:** Notes that 23.3% is high without explaining how the 85% majority group mathematically hides it inside the 6.5% average.
- **Misconception:** Agrees to launch because 6.5% overall error meets a 7% company threshold.

---

## Layer 3 — Precise Terms & Evidence Boundaries

| Technical Term | Plain-Language Anchor |
|---|---|
| `Subgroup disparity masking` | When a large standard group hides high error rates on a smaller group inside one average. |
| `Atypical / dysarthric speech adaptation` | Tuning a model to fit an individual speaker whose voice differs from standard training data. |
| `Clinical voice biomarkers` | Voice measurements linked to health that must be separated from age, accent, and mic effects. |

**Evidence boundary:** Speaker-specific enrollment adds fatigue for impaired users, and single-clinic voice biomarkers fail across hospitals.

**Deterministic verification:** `labs/lab06_speakers_and_clinical_health.py`

**Pinned source records:**
- reports/blogs/06-speakers-as-changing-people-not-nuisance-variables.md (Fant pp. 6-7 baseline)
- data/speech-lab-results.json (exp6-subgroup-fairness-masking: 6.5% pooled hides 23.3% atypical error, 6.7x gap)
