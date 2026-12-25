# First-Principles MML Brief: Why does the same voice sound different in a tiled bathroom and a quiet car?

> **Review status:** `draft_awaiting_meaning_review` · **Claims allowed:** `false`  
> **Packet ID:** `domain_synthesis:01-sound-bodies-rooms` · **Kind:** `domain_synthesis`  
> **Source:** `research/deep-surveys/01-sound-bodies-rooms.md` (`sha256: 494f73a30fe042da...`) · **Inspection scope:** `complete_source_read`

---

## 5-Rung Why-Ladder

1. **What changed:** Speech front-ends split vocal source, mouth shape, room echo, and window length instead of treating raw pressure as flat numbers.
2. **Why it helps:** Separating each physical stage lets software adjust for room bounce or microphone tilt without erasing the talker's pitch and vowels.
3. **Why that matters (`information`):** A microphone receives one tangled wave where body, room, and hardware are already mixed. Without separating them, later steps confuse room echo with speech.
4. **Simple picture:** You record the same five words in a tiled bathroom and in a parked car. Hard tiles bounce each syllable back late, mixing echo into the next sound.
5. **Disproof test:** Test raw samples across tiled rooms, closets, and cheap headsets. If error rates stay unchanged without separating room from voice, this claim fails.

---

## Layer 1 — Everyday Words First

**Declared ordinary words:** `air`, `room`, `wave`, `mix`, `part`

**Question & purpose:** Why does the same voice sound different in a tiled bathroom and a quiet car?

**Plain answer:** A microphone only hears one mixed air wave. Your throat, your mouth, the room walls, and the mic all shape that wave. Good tools split the mix back into each part.

**Answer-changing condition:** If everyone spoke inside the exact same quiet studio with the same mic, splitting out the room part would not matter.

---

## Layer 2 — Familiar Analogy & Transfer Practice

**Familiar situation:** Recording a voice note on a phone in a tiled kitchen versus a carpeted bedroom: the same mouth makes both clips, yet hard walls stretch every consonant.

**What the analogy does NOT preserve:** Kitchen echo is only one linear wall bounce. Cheap microphones can also clip loud voices or drop high tones before the software sees the wave.

**Unfamiliar transfer puzzle:** A voice app works well in a studio but fails inside kitchens. The team records ten times more studio voices to fix it. Why will that fail, and what physical part is missing?

### Transfer Rubric
- **Strong:** Explains that studio data lacks room reflections and mic-path variation, so the model still cannot separate kitchen echo from speech.
- **Partial:** Notes that kitchens are noisier without distinguishing room reflections from background noise or mic response.
- **Misconception:** Assumes more clean studio recordings will teach the system to ignore tiled kitchen walls.

---

## Layer 3 — Precise Terms & Evidence Boundaries

| Technical Term | Plain-Language Anchor |
|---|---|
| `Source-filter model (Fant pp. 2-3)` | Splitting throat vibration and mouth shaping into each separate part of the air wave. |
| `Room impulse response (RIR)` | The exact way room walls bounce and stretch a sound inside the air mix. |
| `Window length vs. frequency resolution` | Short wave slices track fast speech parts; longer slices separate close pitch tones. |

**Evidence boundary:** Separating source, filter, and room breaks down when microphones clip or nonlinear phone links distort the wave before analysis.

**Deterministic verification:** `labs/lab01_sound_bodies_rooms.py`

**Pinned source records:**
- reports/blogs/01-sound-bodies-rooms-and-recording.md (Fant pp. 2-3 baseline)
- data/speech-lab-results.json (exp1-time-frequency-tradeoff: 10 ms merges 400/480 Hz; 25 ms resolves both)
