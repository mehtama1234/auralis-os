# Why can a voice lock pass a clean lab test and still let fakes through on a phone call?

> **Status:** `draft_awaiting_meaning_review` · `claims_allowed: false` · **Everyday words:** score, test, lock, shift, harm

## Layer 1 — Everyday Puzzle & Plain Answer
**Puzzle:** Why can a voice lock pass a clean lab test with flying colors and still let fakes through on a real phone call?

A lab score only tests one calm room and one fixed setting. Phone lines squeeze and bend the audio, shifting every score away from the lock's cutoff. Trusting one clean test hides real harm. If real phone calls sounded identical to clean studio recordings and attackers never changed tools, one clean test would predict live safety.

## 5-Rung Why-Ladder (Fundamental Limit: `incentive_or_proxy_gap`)
1. **What changed:** Evaluation shifts from one offline average to task-aligned metrics and codec-shift tests. Teams also add audio watermarks and audit trails.
2. **Why it helps:** Testing under real channel shift catches calibration breaks early. Tying scores to human harm exposes proxy gaming before callers are affected.
3. **Why that matters:** A single lab score is only a proxy for real-world usefulness. When teams optimize the proxy alone, real callers hit uncalibrated thresholds, slow hardware, and voice-cloning abuse.
4. **Simple picture:** Imagine judging a car only by its top speed on a flat track. That one number misses whether the brakes work in rain or whether the trunk fits groceries.
5. **What would disprove it:** Deploy a clean-lab threshold onto compressed phone lines. If false-accept and false-reject rates stay unchanged, the proxy gap is disproved.

## Layer 2 — Familiar Example, Break Point & Transfer Check
- **Familiar situation:** A smoke alarm tested only with a match in a still hallway: the test score looks great, yet kitchen steam and hallway drafts make it fail in daily life.
- **Where the analogy breaks:** Kitchen steam is accidental, whereas voice-cloning attackers actively adapt to beat passive detectors, pushing real systems toward watermarks and consent checks.
- **Boundary / counterexample:** Watermarks can be weakened by heavy re-recording over loudspeakers, and open-weight cloners bypass platform consent gates.
- **Transfer puzzle:** A bank's voice-spoof lock achieves 1.9% equal error on clean studio clips at threshold 0.01. Deployed on compressed phone calls with the same threshold, false accepts jump to 7.6% and false rejects to 8.4%. What failed, and how should the bank respond? *Predict what breaks and name the missing first-principles guard.*
  - *Strong answer:* Identifies score-distribution shift under phone compression (proxy gap between clean lab and live channel) and recommends in-domain recalibration, channel-shift stress tests, and multi-factor fallback rather than trusting clean EER.
  - *Common misconception:* Assumes 1.9% lab error guarantees 1.9% error on live phone lines.

## Layer 3 — Technical Names & Provenance
- **Technical names:** **Equal Error Rate (EER) & calibration drift** (The cutoff where false accepts equal false rejects, which breaks when phone lines shift the scores.), **Proxy gap** (The distance between a single clean benchmark score and real human harm or usefulness.), **Proactive audio watermarking & audit trail** (Marking synthetic speech at creation and pinning every claim to inspectable evidence.)
- **Source:** `research/deep-surveys/08-evidence-safety-deployment.md` (SHA-256: `10b261d8609de071…`)
- **What proof does not establish:** Pinned to Essay 8 (reports/blogs/08-evidence-practical-systems-and-consequences.md, 155 INTERSPEECH 2025 placements) and Lab Exp 8 (spoof EER under codec shift).
