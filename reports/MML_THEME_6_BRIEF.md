# First-Principles MML Brief: Theme 6: Speakers as Changing People, Not Nuisance Variables

> **Review status:** `draft_awaiting_meaning_review` · **Claims allowed:** `false`  
> **Packet ID:** `conference_topic:speech-theme-6-speakers-as-people` · **Kind:** `conference_topic`  
> **Source:** `reports/blogs/06-speakers-as-changing-people-not-nuisance-variables.md` (`sha256: 324bc5b34ee9af09...`) · **Inspection scope:** `selected_sections_read`

---

## 5-Rung Why-Ladder

1. **What changed:** Speech systems model speaker age, health, and atypical speech directly. They report subgroup errors instead of averaging variation away as noise.
2. **Why it helps:** Tracking subgroup errors exposes sharp failures on children, older adults, or impaired speakers that a single pooled average hides.
3. **Why that matters (`sample_support`):** Training sets mostly contain young, standard speakers. When minority voices have sparse support, one pooled score hides huge failure gaps.
4. **Simple picture:** Imagine testing shoes on 85 average feet and 15 wide feet. The average looks fine even though wide-footed runners get blisters.
5. **Disproof test:** Test standard-trained models on dysarthric, child, and elderly speech. If errors match standard adults without adaptation, sample support is not the limit.

---

## Layer 1 — Everyday Words First

**Declared ordinary words:** `group`, `average`, `hide`, `voice`, `fit`

**Question & purpose:** How can a speech tool boast a great average score while failing badly for older adults or people with speech disabilities?

**Plain answer:** Most test clips come from one big standard group. A pooled average hides a small group whose voices do not fit the usual mold. Measuring each group separately shows who the tool actually helps.

**Answer-changing condition:** If every group had equal test share and equal error rates, the pooled average and each group score would match.

---

## Layer 2 — Familiar Analogy & Transfer Practice

**Familiar situation:** A doorway built for average height: 85% of visitors walk through smoothly, so an average pass score looks great even though tall visitors hit their heads.

**What the analogy does NOT preserve:** Personalizing a doorway only requires height, whereas personalizing a speech tool for health or disability requires sensitive voice recordings that raise serious privacy risks.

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
| `Clinical voice biomarkers` | Voice measurements associated with health that must be separated from age, accent, and mic effects. |

**Evidence boundary:** Pinned to Essay 6 (reports/blogs/06-speakers-as-changing-people-not-nuisance-variables.md, 202 INTERSPEECH 2025 placements) and Lab Exp 6 (subgroup disparity).

**Deterministic verification:** `python3 lab/run_speech_lab.py && python3 scripts/verify_lab.py`

**Pinned source records:**
- reports/blogs/06-speakers-as-changing-people-not-nuisance-variables.md (Fant pp. 6-7 baseline)
- data/speech-lab-results.json (exp6-subgroup-fairness-masking: 6.5% pooled hides 23.3% atypical error, 6.7x gap)
