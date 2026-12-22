# First-Principles MML Brief: Theme 1: Sound, Bodies, Rooms, and Recording

> **Review status:** `draft_awaiting_meaning_review` · **Claims allowed:** `false`  
> **Packet ID:** `conference_topic:speech-theme-1-sound-bodies-rooms` · **Kind:** `conference_topic`  
> **Source:** `reports/blogs/01-sound-bodies-rooms-and-recording.md` (`sha256: 5190d355226314ac...`) · **Inspection scope:** `selected_sections_read`

---

## 5-Rung Why-Ladder

1. **What changed:** Speech front-ends split vocal source, mouth shape, room echo, and window length. They stop treating raw pressure as flat numbers.
2. **Why it helps:** Separating each physical stage lets software adjust for room bounce or microphone tilt without erasing the talker's pitch and vowels.
3. **Why that matters (`information`):** A microphone receives one tangled wave where body, room, and hardware are already mixed. Without separating them, later steps cannot tell voice from room.
4. **Simple picture:** Imagine looking at one puddle ripple made by rain, wind, and a tossed pebble. You must separate each cause before guessing the pebble's size.
5. **Disproof test:** Test raw samples across echoes, closets, and cheap headsets. If accuracy holds unchanged without splitting room from voice, this claim fails.

---

## Layer 1 — Everyday Words First

**Declared ordinary words:** `air`, `room`, `wave`, `mix`, `part`

**Question & purpose:** Why does the same voice sound totally different in a tiled bathroom and a quiet car?

**Plain answer:** A microphone only hears one mixed air wave. Your throat, your mouth, the room walls, and the mic all bend that wave. Good tools split the mix back into each part.

**Answer-changing condition:** If everyone spoke inside the exact same dead-quiet studio with the same mic, splitting out the room part would not matter.

---

## Layer 2 — Familiar Analogy & Transfer Practice

**Familiar situation:** Looking at a photo taken through a tinted, rain-streaked car window: you have to separate the glass glare from the street outside.

**What the analogy does NOT preserve:** Window glare sits in one visible layer, whereas room echoes overlap your own voice slightly delayed in time and smear consonants together.

**Unfamiliar transfer puzzle:** A voice app works well in a studio but fails inside kitchens. The team records ten times more studio voices to fix it. Why will that fail, and what physical part is missing?

### Transfer Rubric
- **Strong:** Explains that studio data lacks room reflections and mic-path variation, so the model still cannot separate kitchen echo from speech.
- **Partial:** Notes that kitchens are noisier without distinguishing room reflections from background noise or mic response.
- **Misconception:** Assumes more clean studio recordings will teach the system to ignore tiled kitchen walls.

---

## Layer 3 — Precise Terms & Evidence Boundaries

| Technical Term | Plain-Language Anchor |
|---|---|
| `Source-filter model (Fant pp. 2-3)` | Splitting vocal-fold vibration from mouth shaping so each part can be tracked. |
| `Room impulse response (RIR)` | The exact way a room's walls bounce and stretch a sharp sound. |
| `Window length vs. frequency resolution` | Short slices track fast changes; longer slices separate close pitch tones. |

**Evidence boundary:** Pinned to Essay 1 (reports/blogs/01-sound-bodies-rooms-and-recording.md, 103 INTERSPEECH 2025 placements) and Lab Exp 1 (DFT window separation).

**Deterministic verification:** `python3 lab/run_speech_lab.py && python3 scripts/verify_lab.py`

**Pinned source records:**
- reports/blogs/01-sound-bodies-rooms-and-recording.md (Fant pp. 2-3 baseline)
- data/speech-lab-results.json (exp1-time-frequency-tradeoff: 10 ms merges 400/480 Hz; 25 ms resolves both)
