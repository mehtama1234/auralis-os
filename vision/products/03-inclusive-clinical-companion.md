# Product North Star 03: Auralis Care — Inclusive & Clinical Longitudinal Voice Companion

> **Tagline:** *Speech AI that treats every speaker as a changing person — closing the `6.7x` atypical-speech error gap and tracking longitudinal vocal health with calibrated uncertainty.*

---

## 1. Executive Summary & Plain-Language Job

- **Everyday Puzzle:** Why do mainstream voice systems boast "93.5% accuracy" on average while failing nearly 1 in 4 words for people with dysarthria, Parkinson's, stroke recovery, or aging voices — and why do one-off voice health apps give noisy false alarms?
- **Core Product Bet:** Build a privacy-first **Speaker-Adaptive Inclusive Speech & Longitudinal Biomarker Companion** that replaces pooled-average optimization with **per-speaker personalization adapters**, **long-context diarization**, and **baseline-relative longitudinal health tracking**.
- **Target Markets:** Assistive communication (AAC) & accessibility platforms, remote clinical/telehealth monitoring (neurology, pulmonology, speech-language pathology), and elder-care voice interfaces.

---

## 2. Pinned Research Evidence & Fundamental Limits Removed

| Dimension | Verified Local Anchor |
| :--- | :--- |
| **Themes Covered** | Theme 6 (`06-speakers-and-clinical-health`), Theme 7 (`07-multilingual-accents-data`), Theme 8 (`08-evidence-safety-deployment`) |
| **SOTA Trends (`data/speech-trends.json`)** | `clinical-longitudinal-voice-biomarkers`, `assistive-atypical-speech`, `long-context-speaker-diarization`, `conversational-benchmarks-beyond-wer` |
| **Reference Architectures (`data/speech-architectures.json`)** | `hybrid-audio-adapter` (personalized adapter layer) + `on-device-edge-assistant` (strict local clinical privacy) |
| **Fundamental Limits Removed** | `sample_support` (under-represented atypical & changing speakers masked by pooled averages) + `incentive_or_proxy_gap` (single-snapshot diagnosis vs within-person longitudinal change) |
| **Verified Zero-GPU Lab Proofs** | • **Lab 06:** A `6.5%` pooled average error masks a `23.3%` error rate on atypical speech (`6.7x` worse than standard speech). |
| **Deep Surveys & MML Briefs** | `research/deep-surveys/06-speakers-and-clinical-health.md`, `mml/06-speakers-and-clinical-health.md` / `.json` |

---

## 3. System & Personalization Architecture

### 3.1 Privacy-First Speaker Adaptation & Longitudinal Engine
1. **Local-First Enrollment & Adapter Fine-Tuning:**
   - Captures `3–5 minutes` of consented user speech across natural phrases.
   - Fits a lightweight per-speaker LoRA / feature-adapter (`< 10 MB` encrypted blob) stored in `SpeakerProfileStore` (or strictly on-device in offline mode).
2. **Long-Context Speaker Diarization:**
   - Separates patient, caregiver, and clinician voices across multi-hour or multi-session recordings so biomarker trajectories are never contaminated by another speaker.
3. **Within-Person Longitudinal Biomarker Engine:**
   - Never diagnoses from a single recording against a population average.
   - Computes **within-person drift** (jitter, shimmer, speech rate, pause ratio, harmonic-to-noise ratio, articulation stability) relative to the user's own rolling baseline, paired with explicit confidence intervals and confound flags (e.g., mic change, room noise from Layer A).
4. **Mandatory Subgroup Parity Gate (via Auralis Shield):**
   - No model update ships if worst-group atypical-speech error regresses, even if overall pooled WER improves.

### 3.2 API & Data Model Highlights
- `POST /api/v1/care/profiles` — Creates an encrypted speaker profile bound to a `ConsentGrant` (`scope: "atypical_adaptation" | "longitudinal_biomarker"`).
- `POST /api/v1/care/profiles/{id}/checkins` — Logs acoustic biomarker features + recording-quality metadata (SNR, mic channel) and returns within-person z-score drift & clinician-ready summary.
- `GET /api/v1/care/parity-report` — Returns disaggregated error rates by speaker group (`standard`, `elderly`, `dysarthric`, `post_stroke`, `pediatric`) with worst-group ratio calculation.

---

## 4. Frontend Studio Experience (`/care`)

- **Disaggregated Parity Dashboard:** Visually exposes the "Pooled Average Illusion" (Lab 06: `6.5%` pooled vs `23.3%` atypical) alongside live before/after adapter recovery metrics.
- **Longitudinal Voice Trajectory Chart:** Multi-week trend lines for acoustic stability, speaking rate, and pause duration with shaded personal baseline bands and automatic recording-environment quality badges.
- **Accessibility-First Interaction Mode:** High-contrast typography, generous pause-tolerance slider (overrides standard endpointing timeout for speakers with slower articulation), and one-tap caregiver/clinician export.
- **Traceability Drawer:** Direct links to `mml/06-speakers-and-clinical-health.md`, `research/deep-surveys/06-speakers-and-clinical-health.md`, and `labs/lab06`.

---

## 5. North-Star KPIs & Disproof Conditions `[DESIGN TARGETS]`

| Metric | Target | Why It Beats Pooled WER |
| :--- | :---: | :--- |
| Worst-Group / Standard Error Ratio | `<= 1.8x` (down from `6.7x` baseline in Lab 06) | Forces real inclusion instead of majority-group optimization |
| Personalization Adaptation Data Needed | `<= 5 minutes` of consented speech | Practical for fatigued or clinical users |
| Biomarker False-Alarm Rate Across Mic/Room Shifts | `< 5%` | Ensures channel changes aren't misread as health decline |
| Diarization Speaker-Attribution Purity (Clinician vs Patient) | `>= 97%` | Prevents cross-speaker contamination in longitudinal logs |

- **Disproof / Kill Condition:** If acoustic biomarker drift correlates more strongly with microphone/room changes than with validated clinical assessments (even after Layer A channel normalization), restrict biomarker outputs to **recording-quality-gated research telemetry** rather than clinical alerts.

---

## 6. Phased Build Plan (For Codex)
- **MVP (Wave 4):** `care` FastAPI endpoints + encrypted profile/consent schema + disaggregated parity simulator (wrapping Lab 06) + longitudinal biomarker trend generator + `/care` inclusive workbench UI.
- **V2 (Clinical & On-Device):** Add on-device LoRA adapter training pipeline and FHIR-compatible clinician summary export.
