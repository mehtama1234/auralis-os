# Why can a voice lock pass a clean lab test and still let fakes through on a phone call? — Clean Companion Writeup

> **Domain:** `speech-conferences-2026` · **Fundamental Limit:** `incentive_or_proxy_gap` · **Status:** `draft_awaiting_meaning_review`

## 1. Plain-Language Takeaway
**Puzzle:** Why can a voice lock pass a clean lab test with flying colors and still let fakes through on a real phone call?

A lab score only tests one calm room and one fixed setting. Phone lines squeeze and bend the audio, shifting every score away from the lock's cutoff. Trusting one clean test hides real harm. If real phone calls sounded identical to clean studio recordings and attackers never changed tools, one clean test would predict live safety.

## 2. 5-Rung Why-Ladder
1. **What changed:** Evaluation shifts from one offline average to task-aligned metrics and codec-shift tests. Teams also add audio watermarks and audit trails.
2. **Why it helps:** Testing under real channel shift catches calibration breaks early. Tying scores to human harm exposes proxy gaming before callers are affected.
3. **Why that matters:** A single lab score is only a proxy for real-world usefulness. When teams optimize the proxy alone, real callers hit uncalibrated thresholds, slow hardware, and voice-cloning abuse.
4. **Simple picture:** Imagine judging a car only by its top speed on a flat track. That one number misses whether the brakes work in rain or whether the trunk fits groceries.
5. **What would disprove it:** Deploy a clean-lab threshold onto compressed phone lines. If false-accept and false-reject rates stay unchanged, the proxy gap is disproved.

## 3. Analogy & Where It Breaks
- **Familiar example:** A smoke alarm tested only with a match in a still hallway: the test score looks great, yet kitchen steam and hallway drafts make it fail in daily life.
- **Where it breaks:** Kitchen steam is accidental, whereas voice-cloning attackers actively adapt to beat passive detectors, pushing real systems toward watermarks and consent checks.

## 4. Active-Recall Transfer Check
- **Scenario:** A bank's voice-spoof lock achieves 1.9% equal error on clean studio clips at threshold 0.01. Deployed on compressed phone calls with the same threshold, false accepts jump to 7.6% and false rejects to 8.4%. What failed, and how should the bank respond?
- **Question:** *Predict what breaks and name the missing first-principles guard.*
- **Strong answer:** Identifies score-distribution shift under phone compression (proxy gap between clean lab and live channel) and recommends in-domain recalibration, channel-shift stress tests, and multi-factor fallback rather than trusting clean EER.
- **Common misconception:** Assumes 1.9% lab error guarantees 1.9% error on live phone lines.
