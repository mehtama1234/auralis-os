# Why a Fake-Voice Detector That Passes in the Lab Fails on a Real Phone Call

> **Domain:** `speech-conferences-2026` · **Fundamental Limit:** `incentive_or_proxy_gap` · **Status:** `draft_awaiting_meaning_review`

## 1. Plain-Language Takeaway
**Puzzle:** Why can a fake-voice detector pass a clean lab test at 1.15% error and still let fakes through on a real phone call?

A lab score only measures one quiet room and one fixed cutoff. Phone networks squeeze and distort audio, shifting real and fake scores away from that cutoff. Trusting one clean test hides real harm to callers. If real phone calls sounded identical to studio recordings and attackers never updated their tools, one clean test would predict live safety.

## 2. 5-Rung Why-Ladder
1. **What changed:** Speech teams move from one offline average to task-aligned checks, phone-compression stress tests, audio watermarks, and clear audit trails.
2. **Why it helps:** Testing under real phone compression catches cutoff drift early. Tying scores to real caller harm exposes shortcut gaming before users are locked out or defrauded.
3. **Why that matters:** A single lab score is only a proxy for real safety. When teams chase the lab number alone, live callers hit broken cutoffs, slow hardware, and voice-cloning abuse.
4. **Real situation:** A bank's fake-voice detector scores 1.15% equal error on clean studio clips at cutoff 0.01. On compressed phone calls at that same cutoff, false accepts jump to 4.6% and real callers get blocked 8.3% of the time.
5. **What would show this is wrong:** Run a clean-lab cutoff on compressed phone audio without recalibrating. If false-accept and false-reject rates stay unchanged, the lab-to-phone proxy gap does not exist.

## 3. Real Speech Case & Where It Stops
- **Real speech case:** A caller phones their bank from a noisy street using a cellular network that compresses voice audio. The voice lock flags their compressed voice as suspicious and blocks account access.
- **Where this case stops:** Recalibrating for phone lines fixes accidental channel shift, yet active attackers still adapt to beat passive detectors. High-stakes calls also need audio watermarks, speaker consent checks, and backup verification.

## 4. Active-Recall Transfer Check
- **Scenario:** A bank's fake-voice lock achieves 1.15% equal error on clean studio clips at cutoff 0.01. On compressed phone calls using the same cutoff, false accepts jump to 4.6% and false rejects jump to 8.3%. What failed, and how should the bank respond?
- **Question:** *Predict what breaks and name the missing first-principles guard.*
- **Strong answer:** Identifies score shift under phone compression (the gap between clean lab tests and live calls) and requires live-channel recalibration, compression stress tests, and backup verification rather than trusting clean equal error.
- **Common misconception:** Assumes 1.15% clean lab error guarantees 1.15% error on live phone lines.
