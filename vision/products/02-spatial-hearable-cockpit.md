# Why Hearing Aids Turn Loud Cafes Into Mud — And How Auralis Hear Isolates One Voice Under 10 Milliseconds

> **Plain takeaway:** Auralis Hear locks onto one chosen speaker in a noisy room, trims competing voices, and keeps ear-level delay under 10 milliseconds so your own voice never echoes.

---

## 1. The Everyday Problem and Plain-Language Solution

- **The everyday puzzle:** Why can a listener follow one friend across a loud restaurant while earbuds and hearing aids turn the room into a muddy blur — or add a hollow echo when they try to clean it?
- **What changes:** Auralis Hear pairs four concrete audio steps inside an on-device signal kit and live acoustic view:
  1. **Window-length matching** (using short slices for fast sound changes and longer slices to separate close pitches).
  2. **Directional microphone steering** (using tiny arrival-time gaps across multiple microphones to favor one direction).
  3. **Three-second target-speaker lock** (using a short voice sample so the cleaner keeps one chosen talker when others overlap).
  4. **Cautious gap restoration** (filling short dropped network packets only when extra delay is safe).
- **Where this fits:** Wireless earbuds, over-the-counter hearing aids, smart glasses, car-cabin voice isolation, and noisy factory or field headsets.

---

## 2. Grounded Research Evidence and Limits Addressed

| Dimension | Grounded Local Anchor |
| :--- | :--- |
| **Themes Covered** | Theme 1 (`01-sound-bodies-rooms`), Theme 2 (`02-listening-through-noise`) |
| **Tracked Trends (`data/speech-trends.json`)** | `neural-acoustic-frontends`, `wearable-egocentric-capture`, `differentiable-room-acoustics`, `personalized-target-speaker-extraction`, `generative-speech-restoration`, `spatial-hearable-beamforming` |
| **Reference Architectures (`data/speech-architectures.json`)** | `wearable-hearing-pipeline` (earbuds, hearing aids, smart glasses) and `on-device-edge-assistant` (offline local processing) |
| **Fundamental Limits Addressed** | `information` (blurred close tones and overlapping voices) and `boundary_constraint` (strict `< 10 ms` ear-echo limit and milliwatt battery cap) |
| **Local Lab Measurements** | • **Lab 01:** A `10 ms` sound slice merges two nearby tones (`400 Hz` and `480 Hz`) into one peak; `25 ms` and `64 ms` slices separate both.<br>• **Lab 02:** Spectral gating (trimming quiet noise bands) improves signal-to-noise ratio by `+4.43 dB` at `0 dB` input and `+3.88 dB` at `10 dB` input. |
| **Deep Surveys and MML Briefs** | `research/deep-surveys/01-sound-bodies-rooms.md`, `research/deep-surveys/02-listening-through-noise.md`, `mml/01..02.json` |

---

## 3. How the Dual-Loop Acoustic System Works

### 3.1 Fast Path and Slow Context Path
Human ears hear a hollow echo (comb filtering) when processed earbud audio arrives more than `~10 ms` behind direct room sound `[DESIGN TARGET]`. Auralis Hear splits the work into two loops:

1. **Fast path (`< 10 ms` on-device loop):**
   - Reads the microphone array plus optional bone-conduction or head-movement sensors.
   - Steers a directional beam toward the chosen talker and dims competing directions.
   - Applies a lightweight voice mask guided by the target speaker's stored voice profile.
2. **Slow context path (`25–64 ms` background loop):**
   - Runs a longer frequency slice (`25–64 ms`, matching Lab 01) to separate close pitch tones and estimate room echo decay (`RT60`, the time sound takes to fade in a room).
   - Updates the target-speaker voice lock and background noise map without slowing down the fast path.
   - Runs optional **generative speech restoration** only on non-pass-through calls (such as internet voice calls or Bluetooth drops) where `30–50 ms` of delay is acceptable.

### 3.2 API and SDK Contract
- `POST /api/v1/hear/enroll` — Enrolls a 3-second target-speaker clip and returns a revocable `speaker_embed_id`.
- `POST /api/v1/hear/process-frame` (or local `AcousticCockpit.process(pcm, config)`) — Sets `{ "window_ms": 10 | 25 | 64, "beam_azimuth_deg": 0, "tse_lock_id": "...", "spectral_gate_strength": 0.8, "restoration_enabled": true }`.
- Returns live `acoustic_metrics`: `{ "input_snr_db", "output_snr_db", "snr_gain_db", "loop_latency_ms", "resolved_peaks", "estimated_rt60_s" }`.

---

## 4. Interactive Studio View (`/hear`)

- **Before-and-after sound map:** Side-by-side live frequency charts comparing the raw noisy mix against the isolated target voice.
- **Interactive lab switches:**
  - **Window length switcher (`10 ms` / `25 ms` / `64 ms`):** Shows close pitch tones merging or separating (Lab 01).
  - **360-degree beam dial:** Steer the listening angle toward one person in a simulated three-person cafe scene and lock onto that voice.
  - **Noise and room-echo sliders (`0 dB` / `10 dB` / `20 dB` noise levels plus room decay):** Shows live clarity gain and the `< 10 ms` delay gauge.
- **Source links:** Direct links to `mml/01-sound-bodies-rooms.md`, `mml/02-listening-through-noise.md`, and `labs/lab01` + `labs/lab02`.

---

## 5. Target Metrics and Disproof Condition `[DESIGN TARGETS]`

| Metric | Target | Why Clean-Studio Scores Miss This |
| :--- | :---: | :--- |
| Earbud Pass-Through Delay | `< 10 ms` (wearable mode) | Above `10 ms`, direct room sound and delayed audio clash |
| Target-Speaker Clarity Gain at `0 dB` Mix | `>= +8.0 dB` (neural lock) / `>= +4.4 dB` (baseline gate) | Matches severe voice overlap (Lab 02) |
| Competing-Voice Rejection | `>= 15 dB` | Keeps nearby talkers from bleeding back in |
| On-Device Compute Share | `< 15%` of one mobile/edge core | Respects real battery and heat limits (`boundary_constraint`) |

- **Disproof condition:** If a generative restoration model invents plausible-sounding wrong syllables under `< 0 dB` noise (hurting word or number accuracy even when the audio sounds crisp), turn generative fill off by default and limit it to short dropped-packet gaps under `60 ms`.

---

## 6. Build Stages

- **Stage 1 (Working Studio):** Pure-Python and browser `AudioWorklet` frequency-slice, spectral-gating, and beam-simulation engine (wrapping Lab 01 and Lab 02 math) plus the `/hear` live sound-map UI.
- **Stage 2 (On-Device SDK):** Compile the fast-path signal engine and compact neural speaker-lock model into `apps/edge-demo` (WebAssembly / WebGPU) for offline use.
