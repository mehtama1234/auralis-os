# Product North Star 02: Auralis Hear — Spatial "Cocktail-Party" Hearable & Edge Acoustic Cockpit

> **Tagline:** *Lock onto the one person you want to hear in a roaring restaurant, restore missing sound fragments, and run the entire acoustic loop inside a `< 10 ms` on-device envelope.*

---

## 1. Executive Summary & Plain-Language Job

- **Everyday Puzzle:** Why can a human listener follow one friend's voice across a noisy café while microphones and hearing aids turn the whole room into muddy mush — or introduce an unbearable echo when they try to clean it?
- **Core Product Bet:** Combine **physics-aware STFT windowing**, **multi-sensor spatial beamforming**, **3-second personalized target-speaker extraction (TSE)**, and **generative gap restoration** into an ultra-low-latency edge/wearable DSP SDK + visual Acoustic Cockpit.
- **Target Markets:** Next-generation earbuds & OTC hearing aids, AR/smart glasses, in-cabin automotive voice isolation, and mission-critical field/industrial headsets.

---

## 2. Pinned Research Evidence & Fundamental Limits Removed

| Dimension | Verified Local Anchor |
| :--- | :--- |
| **Themes Covered** | Theme 1 (`01-sound-bodies-rooms`), Theme 2 (`02-listening-through-noise`) |
| **SOTA Trends (`data/speech-trends.json`)** | `neural-acoustic-frontends`, `wearable-egocentric-capture`, `differentiable-room-acoustics`, `personalized-target-speaker-extraction`, `generative-speech-restoration`, `spatial-hearable-beamforming` |
| **Reference Architectures (`data/speech-architectures.json`)** | `wearable-hearing-pipeline` (earbuds, hearing aids, smart glasses) + `on-device-edge-assistant` (offline privacy) |
| **Fundamental Limits Removed** | `information` (frequency blurring & overlapping-speaker masking) + `boundary_constraint` (strict `< 10 ms` acoustic comb-filtering & milliwatt power budget) |
| **Verified Zero-GPU Lab Proofs** | • **Lab 01:** A `10 ms` analysis window merges two nearby tones into one peak; `25 ms` and `64 ms` windows resolve both.<br>• **Lab 02:** Spectral gating improves SNR by `+4.43 dB` at `0 dB` input and `+3.88 dB` at `10 dB` input. |
| **Deep Surveys & MML Briefs** | `research/deep-surveys/01-sound-bodies-rooms.md`, `research/deep-surveys/02-listening-through-noise.md`, `mml/01..02.json` |

---

## 3. System & Edge DSP Architecture

### 3.1 Dual-Loop Acoustic Architecture
Because human ears detect comb-filtering artifacts if hearing-aid/earbud pass-through latency exceeds `~10 ms` `[DESIGN TARGET]`, Auralis Hear splits processing into two tightly synchronized loops:

1. **Fast Path (`< 10 ms` On-Device Rust/WASM/DSP Loop):**
   - Multi-mic array + optional bone-conduction/IMU head-tracking ingress.
   - Low-latency sub-band spatial beamformer steering a null toward background interferers.
   - Lightweight neural mask / spectral gate conditioned on the target speaker's embedding.
2. **Slow Context Path (`25–64 ms` Windowed Background Loop):**
   - Higher frequency-resolution STFT (`25–64 ms`, grounded in Lab 01) for accurate pitch/harmonic separation and differentiable room impulse response (RIR) estimation.
   - Updates target-speaker lock embedding and noise-floor profile asynchronously so the fast path never stalls.
   - Optional **Generative Speech Restoration** module for packet-loss concealment or heavily clipped VoIP/Bluetooth frames (used on non-pass-through streams where `30–50 ms` latency is acceptable).

### 3.2 API & SDK Contract Highlights
- `POST /api/v1/hear/enroll` — Enrolls a 3-second target-speaker reference clip (returns revocable `speaker_embed_id`).
- `POST /api/v1/hear/process-frame` (or local WASM `AcousticCockpit.process(pcm, config)`) — Configures `{ "window_ms": 10 | 25 | 64, "beam_azimuth_deg": 0, "tse_lock_id": "...", "spectral_gate_strength": 0.8, "restoration_enabled": true }`.
- Emits real-time `acoustic_metrics`: `{ "input_snr_db", "output_snr_db", "snr_gain_db", "loop_latency_ms", "resolved_peaks", "estimated_rt60_s" }`.

---

## 4. Frontend Studio Experience (`/hear`)

- **Dual Before / After Live Spectrogram Canvas:** Synchronized real-time spectrogram comparing raw noisy mixture vs extracted target speaker.
- **Interactive Physics Controls (Directly Linked to Labs 01 & 02):**
  - **STFT Window Switcher (`10 ms` / `25 ms` / `64 ms`):** Visually demonstrates the time-frequency uncertainty tradeoff (Lab 01).
  - **360° Spatial Beam Radar:** Drag to steer the acoustic beam angle toward a speaker in a simulated 3-person café scene and lock onto a target voice.
  - **Noise & Reverb Stress Slider (`0 dB` / `10 dB` / `20 dB` SNR + Room `RT60`):** Shows live SNR gain meter and edge latency/power budget gauge (`< 10 ms` green zone).
- **Traceability Drawer:** Direct links to `mml/01-sound-bodies-rooms.md`, `mml/02-listening-through-noise.md`, and `labs/lab01` + `labs/lab02`.

---

## 5. North-Star KPIs & Disproof Conditions `[DESIGN TARGETS]`

| Metric | Target | Why It Beats Clean-Studio Benchmarks |
| :--- | :---: | :--- |
| Edge Pass-Through Latency | `< 10 ms` (wearable mode) | Above `10 ms`, direct + processed sound causes comb-filtering echo |
| Target-Speaker SNR Gain at `0 dB` Mixture | `>= +8.0 dB` (neural TSE) / `>= +4.4 dB` (deterministic baseline) | Directly validates Lab 02 under severe overlap |
| Off-Target Leakage Rejection | `>= 15 dB` | Ensures competing voices stay suppressed |
| On-Device Compute Footprint | `< 15%` single mobile/edge core | Enforces `boundary_constraint` realism |

- **Disproof / Kill Condition:** If a generative restoration model hallucinates plausible-sounding but factually wrong syllables under `< 0 dB` SNR (hurting human intelligibility or downstream CEER despite higher MOS), disable generative fill by default and restrict it to short packet-loss gaps (`< 60 ms`).

---

## 6. Phased Build Plan (For Codex)
- **MVP (Wave 3):** Pure-Python + browser AudioWorklet deterministic STFT/spectral-gating/beam-simulation engine (wrapping Lab 01 & Lab 02 math) + `/hear` dual-spectrogram & 360° spatial radar UI.
- **V2 (Edge SDK):** Compile fast-path DSP + quantized ONNX TSE model into `apps/edge-demo` (WASM/WebGPU) for zero-server offline operation.
