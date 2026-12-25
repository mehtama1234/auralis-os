# First-Principles MML Brief: Why can a voice lock pass a clean lab test and still let fakes through on a phone call?

> **Review status:** `draft_awaiting_meaning_review` · **Claims allowed:** `false`  
> **Packet ID:** `domain_synthesis:08-evidence-safety-deployment` · **Kind:** `domain_synthesis`  
> **Source:** `research/deep-surveys/08-evidence-safety-deployment.md` (`sha256: 3d94ebb862414145...`) · **Inspection scope:** `complete_source_read`

---

## 5-Rung Why-Ladder

1. **What changed:** Evaluation shifts from one offline average to task-aligned metrics and phone-compression tests. Teams also add audio watermarks and audit trails.
2. **Why it helps:** Testing under real channel shift catches calibration breaks early. Tying scores to human harm exposes proxy gaming before callers are affected.
3. **Why that matters (`incentive_or_proxy_gap`):** A single lab score is only a proxy for real-world usefulness. When teams optimize the proxy alone, real callers hit uncalibrated thresholds, slow hardware, and voice-cloning abuse.
4. **Simple picture:** A bank tests a voice lock on studio clips and hits 1.9% error. On compressed phone calls with the same cutoff, false accepts jump to 7.6% and false rejects to 8.4%.
5. **Disproof test:** Compare a clean-lab cutoff on studio clips versus compressed phone lines. If false-accept and false-reject rates stay unchanged, the proxy gap is falsified.

---

## Layer 1 — Everyday Words First

**Declared ordinary words:** `score`, `test`, `lock`, `shift`, `harm`

**Question & purpose:** Why can a voice lock pass a clean lab test easily and still let fakes through on a real phone call?

**Plain answer:** A lab score only tests one calm room and one fixed setting. Phone lines squeeze and bend the audio, shifting every score away from the lock's cutoff. Trusting one clean test hides real harm.

**Answer-changing condition:** If real phone calls sounded identical to clean studio recordings and attackers never changed tools, one clean test would predict live safety.

---

## Layer 2 — Familiar Analogy & Transfer Practice

**Familiar situation:** A bank voice-verification lock passes clean office recordings at 1.9% equal error, yet when callers dial in over compressed cellular networks the score distribution shifts and lets spoofed voices through.

**What the analogy does NOT preserve:** Channel compression is accidental, whereas voice-cloning attackers actively adapt to beat passive detectors, pushing real systems toward watermarks and consent checks.

**Unfamiliar transfer puzzle:** A bank's voice-spoof lock achieves 1.9% equal error on clean studio clips at threshold 0.01. Used on compressed phone calls with the same threshold, false accepts jump to 7.6% and false rejects to 8.4%. What failed, and how should the bank respond?

### Transfer Rubric
- **Strong:** Identifies score-distribution shift under phone compression (proxy gap between clean lab and live channel) and recommends in-domain recalibration, channel-shift stress tests, and multi-factor fallback rather than trusting clean EER.
- **Partial:** Notes the threshold is wrong for phone calls without naming the clean-lab proxy gap or recommending channel-specific evaluation.
- **Misconception:** Assumes 1.9% lab error guarantees 1.9% error on live phone lines.

---

## Layer 3 — Precise Terms & Evidence Boundaries

| Technical Term | Plain-Language Anchor |
|---|---|
| `Equal Error Rate (EER) & calibration drift` | The lock cutoff where false accepts equal false rejects, which breaks when phone lines shift each score. |
| `Proxy gap` | The distance between a single clean test score and real human harm. |
| `Proactive audio watermarking & audit trail` | Marking synthetic speech at creation and pinning every test claim to inspectable evidence. |

**Evidence boundary:** Watermarks can be weakened by heavy re-recording over loudspeakers, and open-weight cloners bypass platform consent gates.

**Deterministic verification:** `labs/lab08_evidence_safety_deployment.py`

**Pinned source records:**
- reports/blogs/08-evidence-practical-systems-and-consequences.md (Fant pp. 3-4 baseline)
- data/speech-lab-results.json (exp8-spoof-eer-calibration: clean EER 1.9% vs. codec-shift FAR 7.6% / FRR 8.4%)
