# First-Principles MML Brief: End-to-End Speech System Architectures and Hardware Boundaries

> **Review status:** `draft_awaiting_meaning_review` · **Claims allowed:** `false`  
> **Packet ID:** `conference_topic:speech-architectures-2026` · **Kind:** `conference_topic`  
> **Source:** `reports/SPEECH_ARCHITECTURES_GUIDE.md` (`sha256: 8288ada6b5a003c1...`) · **Inspection scope:** `complete_source_read`

---

## 5-Rung Why-Ladder

1. **What changed:** Production speech systems split into five topologies: cascaded, hybrid, native direct, edge, and wearable DSP. Teams no longer force one universal pipeline.
2. **Why it helps:** Matching each topology to its hardest limit avoids cloud lag on hearing aids. It also keeps strict tool checks in call centers.
3. **Why that matters (`boundary_constraint`):** Physical acoustics, battery ceilings, and network hops impose hard boundary constraints. One design cannot satisfy a 9 ms ear-canal limit and a cloud CRM check.
4. **Simple picture:** Imagine choosing between a pocket flashlight, a car headlight, and a stadium floodlight. Power, size, and reach set hard walls on one design.
5. **Disproof test:** Run a 920 ms cloud voice stack inside a hearing aid. If wearers hear no jarring comb-filtering echo, hardware boundary constraints do not force separate topologies.

---

## Layer 1 — Everyday Words First

**Declared ordinary words:** `hop`, `wall`, `cost`, `ear`, `check`

**Question & purpose:** Why does the speech world need five different system designs instead of one best voice pipeline?

**Plain answer:** Every product hits a different hard wall. A hearing aid in your ear cannot wait for a cloud hop. A bank call needs a strict check at low cost, while a live tutor wants quick replies.

**Answer-changing condition:** If networks had zero delay, batteries were infinite, and every model never erred on strict checks, one design would fit all.

---

## Layer 2 — Familiar Analogy & Transfer Practice

**Familiar situation:** Picking a vehicle for mail delivery: a bicycle for tight downtown alleys, a van for suburbs, and a cargo plane for oceans.

**What the analogy does NOT preserve:** Vehicles stay separate, whereas speech teams often mix topologies in one product—running local wake-word checks on-device before handing off to a cloud stack.

**Unfamiliar transfer puzzle:** A startup builds smart glasses for noisy cafes and routes raw microphone audio to a 430 ms cloud speech model for live hearing boost. Users rip the glasses off immediately. Why?

### Transfer Rubric
- **Strong:** Identifies the sub-10 ms acoustic pass-through boundary: a 430 ms cloud hop arrives far behind direct room sound leaking into the ear, causing jarring echo.
- **Partial:** Notes that 430 ms feels slow without connecting it to direct leaked sound and the 10 ms ear-canal wall.
- **Misconception:** Assumes upgrading to a faster 250 ms cloud API will make live hearing boost comfortable.

---

## Layer 3 — Precise Terms & Evidence Boundaries

| Technical Term | Plain-Language Anchor |
|---|---|
| `Cascaded voice agent (~920 ms TTFA)` | Chaining separate cloud hops to keep strict tool checks and lower per-minute cost. |
| `Native full-duplex S2S (~430 ms TTFA)` | Cutting out text hops for faster replies at higher cost and looser checks. |
| `Wearable / hearing-aid DSP (~9 ms)` | Staying inside the hard ear-canal wall where cloud hops cannot run. |

**Evidence boundary:** Latency budgets and cost bands are engineering reference ranges from reports/SPEECH_ARCHITECTURES_GUIDE.md (5 topologies, 2024-2026), not independent vendor load tests.

**Deterministic verification:** `python3 scripts/build_architectures_report.py && python3 scripts/site/check_site.py`

**Pinned source records:**
- reports/SPEECH_ARCHITECTURES_GUIDE.md (5 topologies: Cascaded 920 ms, Hybrid 750 ms, Edge 540 ms, Native S2S 430 ms, Wearable DSP 9 ms)
- data/speech-architectures.json (latency_ms splits, cost_band, tool_reliability, failure_modes)
