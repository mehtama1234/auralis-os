# Product North Star 05: Auralis Shield — Speech Trust, Consent & Real-World Eval Control Plane

> **Tagline:** *Stop shipping speech models on clean-studio vanity metrics. Verify voice authenticity across phone codecs, enforce cryptographic voice consent, and gate every release on all 8 fundamental-limit tests.*

---

## 1. Executive Summary & Plain-Language Job

- **Everyday Puzzle:** Why does a deepfake detector that scores `98.8%` in a clean lab fail dramatically the moment an attacker plays the audio over a regular phone call — and why do teams keep shipping voice AI that passes WER benchmarks while failing real users?
- **Core Product Bet:** Build the **Cross-Cutting Trust, Consent & Release-Gating Control Plane** that governs Auralis OS (and can also be sold standalone to any enterprise deploying third-party voice AI).
- **Target Markets:** Financial fraud prevention & call-center voice security, media/platform provenance & watermarking, AI safety/compliance teams, and ML platform teams running speech CI/CD.

---

## 2. Pinned Research Evidence & Fundamental Limits Removed

| Dimension | Verified Local Anchor |
| :--- | :--- |
| **Themes Covered** | Theme 8 (`08-evidence-safety-deployment`) — plus cross-cutting governance over Themes 1–7 |
| **SOTA Trends (`data/speech-trends.json`)** | `deepfake-detection-watermarking`, `conversational-benchmarks-beyond-wer`, `voice-agent-latency-cost` |
| **Reference Architectures (`data/speech-architectures.json`)** | Governs all 5 architectures (`cascaded`, `hybrid`, `native-full-duplex-s2s`, `on-device-edge`, `wearable`) |
| **Fundamental Limits Removed** | `incentive_or_proxy_gap` (clean-lab metrics failing under channel shift, entity criticality, and tail-group disparity) |
| **Verified Zero-GPU Lab Proofs** | • **Lab 08:** Clean EER is `1.15%` at threshold `0.01`; under phone-codec shift, false-accept rate jumps to `4.6%` and false-reject rate jumps to `8.3%`.<br>• **All 8 Labs (`labs/run_all_labs.py`):** Unified 8-gate deterministic regression suite covering all 6 fundamental limits. |
| **Deep Surveys & MML Briefs** | `research/deep-surveys/08-evidence-safety-deployment.md`, `mml/08-evidence-safety-deployment.md` / `.json` |

---

## 3. System & Control-Plane Architecture

### 3.1 Three Core Subsystems
1. **Codec-Resilient Provenance & Spoof Engine:**
   - **Egress Watermarking:** Embeds an imperceptible, spread-spectrum/neural watermark into every audio chunk synthesized by Auralis Duplex, Care, or Bridge.
   - **Ingress Verification & Channel-Shift Stress Testing:** Evaluates incoming audio for (a) watermark presence and (b) synthetic-speech probability **calibrated by detected channel** (`clean_pcm`, `voip_opus_16k`, `telephony_g711_8k`, `room_reverb`) — directly fixing Lab 08's fixed-threshold collapse.
2. **Cryptographic Voice Consent Ledger:**
   - Append-only signed ledger storing `ConsentGrant` records (`grant_id`, `speaker_id`, `allowed_products`, `expires_at`, `revoked_at`, `sha256_signature`).
   - Hard enforcement: `CodecOrchestrator` refuses zero-shot voice synthesis or speaker cloning if the ledger returns `revoked` or `expired`.
3. **8-Gate Fundamental-Limit Eval Engine (CI/CD & Runtime):**
   - Runs `packages/eval-sdk` (wrapping `labs/lab01..08` + live model adapters) on every candidate checkpoint.
   - Blocks release if **any** non-WER gate fails:
     1. Window/frequency resolution (Lab 01)
     2. Noise/SNR resilience (Lab 02)
     3. Critical-Entity Error Rate (Lab 03)
     4. Semantic turn-taking false-cutoff rate (Lab 04)
     5. Token-budget efficiency (Lab 05)
     6. Worst-group atypical-speech parity (Lab 06)
     7. Regional-accent retention floor (Lab 07)
     8. Codec-shift FAR/FRR stability (Lab 08)

### 3.2 API Contract Highlights
- `POST /api/v1/shield/verify` — Accepts audio blob or simulated channel preset (`clean` / `phone_codec` / `opus_low`); returns `{ "watermark_detected": bool, "spoof_score": float, "calibrated_threshold": float, "channel_profile": str, "decision": "allow" | "challenge" | "block" }`.
- `POST /api/v1/shield/consent` & `POST /api/v1/shield/consent/{grant_id}/revoke` — Issues or instantly revokes voice-cloning rights.
- `POST /api/v1/evals/run` & `GET /api/v1/evals/latest` — Executes all 8 gates and returns a signed `EvalReport` JSON (`pass` / `fail` per gate + delta vs previous run).

---

## 4. Frontend Studio Experience (`/shield`)

- **8-Gate Release Readiness Matrix:** Live pass/fail scorecard of all 8 fundamental-limit labs with one-click **"Run All 8 Verification Gates"** button and expandable metric tables.
- **Codec-Shift Deepfake Stress Tester (Wired to Lab 08):** Switch between `Clean Studio`, `Phone Codec (8 kHz)`, and `Compressed VoIP` to watch fixed-threshold FAR/FRR degrade (`1.15% EER → 4.6% FAR / 8.3% FRR`) vs channel-calibrated thresholds.
- **Voice Consent Ledger Console:** Create, inspect, and instantly revoke speaker voice grants — with a live test button proving that revoking consent immediately blocks synthesis in Auralis Duplex and Bridge.
- **Traceability Drawer:** Direct links to `mml/08-evidence-safety-deployment.md`, `research/deep-surveys/08-evidence-safety-deployment.md`, and `labs/lab08`.

---

## 5. North-Star KPIs & Disproof Conditions `[DESIGN TARGETS]`

| Metric | Target | Why It Beats Clean EER |
| :--- | :---: | :--- |
| Telephony/Codec-Shift EER | `<= 2.5%` (vs `4.6%` FAR / `8.3%` FRR uncalibrated in Lab 08) | Reflects real attack channels, not studio WAVs |
| Watermark Survival After `8 kHz` Phone Transcode | `>= 95%` bit recovery | Proves provenance survives real telecom hops |
| Consent Revocation Propagation Time | `< 1 second` globally | Guarantees real user control over their voice |
| Release-Gate Coverage | `8 / 8` fundamental limits automated in CI | Eliminates blind spots before deployment |

- **Disproof / Kill Condition:** If an imperceptible watermark cannot survive standard telephony transcoding + room re-recording at `>= 90%` recovery without audible degradation, pair watermarking with out-of-band cryptographic call-attestation headers (STIR/SHAKEN-style) rather than relying on audio watermarks alone.

---

## 6. Phased Build Plan (For Codex)
- **MVP (Wave 1 — Built First as Platform Backbone):** `trust-eval-plane` service wrapping `labs/run_all_labs.py` + `ConsentGrant` SQLite/Postgres ledger + Lab 08 codec-shift verifier + `/shield` control-plane UI.
- **V2 (Production Security):** Add real neural watermarker/detector ONNX runners, KMS-signed consent tokens, and GitHub Action PR-commenter blocking merges on eval regression.
