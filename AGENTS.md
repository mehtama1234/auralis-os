# AGENTS.md — Plain-Language & First-Principles Standard

Every research brief, paper note, theme synthesis, or technical explanation written in this repository must follow the **First-Principles Research + Mental-Model-Lab (MML)** standard:

## 1. Evidence Pinning First (Research-Signals Rule)
- Pin the exact source location (relative path, commit, or URL), its `source_sha256` hash, and the truthful `inspection_scope` (`complete_source_read` or `selected_sections_read`).
- Never invent numbers, titles, or claims. Keep `review_status: "draft_awaiting_meaning_review"` and `claims_allowed: false` on every draft packet until a human completes Meaning Review.

## 2. The 5-Rung Why-Ladder (No Fake "Why" Answers)
Every core mechanism explanation must climb all five rungs until it hits a concrete limit:
1. **`what_changed`** — The exact method or design change.
2. **`why_it_helps`** — The immediate causal mechanism. Never use circular result-words (*"more robust"*, *"more efficient"*, *"works better"*, *"better performance"*, *"higher accuracy"*, *"more scalable"*).
3. **`why_that_matters` + `fundamental_limit`** — Name one of the 6 fundamental limits removed: `information`, `waiting_or_movement`, `feedback_or_delay`, `sample_support`, `boundary_constraint`, or `incentive_or_proxy_gap`.
4. **`simple_picture`** — A concrete everyday physical or human picture anyone can visualize.
5. **`disproof_test`** — The exact test or condition that would prove the explanation wrong.

## 3. MML 3-Layer Plain Language (Everyday Words First)
- **Layer 1 (Plain Answer):** Open with an everyday puzzle and answer it using **4–6 declared ordinary words** (`everyday_words`). Zero technical jargon, zero marketing clichés (*revolutionary, paradigm shift, state-of-the-art, holistic, unlocks, seamless, game-changer, synergy*), and short sentences (<= 26 words average). Include the **answer-changing condition**.
- **Layer 2 (Analogy & Transfer):** Give a familiar situation, explicitly name **`what_analogy_does_not_preserve`**, and provide one unfamiliar **transfer puzzle** with `strong / partial / misconception` rubric anchors.
- **Layer 3 (Precise Terms & Evidence):** Attach technical terms only *after* everyday meaning is clear, anchored to plain words, with explicit `claim_boundary` and pinned records.

## 4. Automated Validation
Validate every draft packet before rendering or committing:
```sh
python3 /home/antigravity/mehtama1234/speech-conferences-2026/scripts/why_ladder.py validate <packet.json>
python3 /home/antigravity/mehtama1234/speech-conferences-2026/scripts/why_ladder.py render <packet.json> --out <brief.md>
```
