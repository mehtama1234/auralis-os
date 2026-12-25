# Why a 6.5% Average Error Hides 1-in-4 Failures for Atypical Voices — And How Auralis Care Adapts Safely

> **Plain takeaway:** Auralis Care adapts to each person's voice with a few consented minutes of speech, reports errors by speaker group, and tracks vocal health against each user's own baseline.

---

## 1. The Everyday Problem and Plain-Language Solution

- **The everyday puzzle:** Mainstream voice tools report 93.5% average accuracy, yet they miss nearly one in four words for people with dysarthria (slurred or effortful speech), Parkinson's, stroke recovery, or aging voices. One-shot voice health apps also trigger frequent false alarms.
- **What changes:** Auralis Care replaces pooled averages with three privacy-first building blocks:
  1. **Per-speaker voice adaptation:** Tunes a small encrypted adapter on three to five minutes of consented speech.
  2. **Multi-speaker separation:** Keeps patient, caregiver, and clinician voices cleanly split across long visits.
  3. **Personal baseline tracking:** Measures change against each person's own earlier recordings, not a crowd average.
- **Where this fits:** Assistive communication tools, remote telehealth monitoring (neurology, pulmonology, speech therapy), and elder-care voice interfaces.

---

## 2. Grounded Research Evidence and Limits Addressed

| Dimension | Grounded Local Anchor |
| :--- | :--- |
| **Themes Covered** | Theme 6 (`06-speakers-and-clinical-health`), Theme 7 (`07-multilingual-accents-data`), Theme 8 (`08-evidence-safety-deployment`) |
| **Tracked Trends (`data/speech-trends.json`)** | `clinical-longitudinal-voice-biomarkers`, `assistive-atypical-speech`, `long-context-speaker-diarization`, `conversational-benchmarks-beyond-wer` |
| **Reference Architectures (`data/speech-architectures.json`)** | `hybrid-audio-adapter` (per-speaker adapter layer) and `on-device-edge-assistant` (strict local clinical privacy) |
| **Fundamental Limits Addressed** | `sample_support` (small speaker groups hidden inside pooled averages) and `incentive_or_proxy_gap` (one-shot snapshot scores versus within-person change over time) |
| **Local Lab Measurements** | • **Lab 06:** A `6.5%` pooled average error masks a `23.3%` error rate on atypical speech (`6.7x` worse than standard adult speech). |
| **Deep Surveys and MML Briefs** | `research/deep-surveys/06-speakers-and-clinical-health.md`, `mml/06-speakers-and-clinical-health.md` / `.json` |

---

## 3. How Speaker Adaptation and Baseline Tracking Work

### 3.1 Four-Part Privacy-First Engine
1. **Local-first enrollment and small adapter:**
   - Records `3–5 minutes` of consented speech across natural everyday phrases.
   - Fits a compact per-speaker adapter (`< 10 MB` encrypted file) stored in `SpeakerProfileStore`, or kept strictly on the user's device in offline mode.
2. **Long-context speaker separation (diarization):**
   - Separates patient, caregiver, and clinician turns across multi-hour visits so one person's voice never contaminates another person's health log.
3. **Within-person vocal health tracking:**
   - Never flags a health change from one recording compared to a crowd average.
   - Tracks **within-person drift** (pitch steadiness, volume steadiness, speaking speed, pause ratio, and voice clarity) against the user's own rolling baseline. Every chart attaches recording-quality flags (room noise and microphone changes) so a new phone mic is not misread as health decline.
4. **Mandatory group-fairness gate (via Auralis Shield):**
   - No model update ships if worst-group atypical-speech error gets worse, even when the overall average improves.

### 3.2 API and Data Contract
- `POST /api/v1/care/profiles` — Creates an encrypted speaker profile tied to a `ConsentGrant` (`scope: "atypical_adaptation" | "longitudinal_biomarker"`).
- `POST /api/v1/care/profiles/{id}/checkins` — Logs vocal measurements plus recording-quality metadata (noise level, microphone channel) and returns within-person drift with a clinician summary.
- `GET /api/v1/care/parity-report` — Returns error rates split by group (`standard`, `elderly`, `dysarthric`, `post_stroke`, `pediatric`) with the worst-group error ratio.

---

## 4. Interactive Studio View (`/care`)

- **Group-by-group error panel:** Exposes how a `6.5%` pooled average hides `23.3%` atypical error (Lab 06), side by side with before-and-after adapter recovery.
- **Multi-week voice trend chart:** Tracks speaking speed, pause length, and voice steadiness against a shaded personal baseline band with automatic room-quality badges.
- **Accessible interaction controls:** High-contrast layout, a generous pause-tolerance slider for speakers with slower pacing, and one-tap caregiver or clinician export.
- **Source links:** Direct links to `mml/06-speakers-and-clinical-health.md`, `research/deep-surveys/06-speakers-and-clinical-health.md`, and `labs/lab06`.

---

## 5. Target Metrics and Disproof Condition `[DESIGN TARGETS]`

| Metric | Target | Why Pooled Word Error Misses This |
| :--- | :---: | :--- |
| Worst-Group to Standard Error Ratio | `<= 1.8x` (down from `6.7x` baseline in Lab 06) | Forces real access for minority speaker groups |
| Adaptation Audio Needed | `<= 5 minutes` of consented speech | Keeps enrollment practical for fatigued speakers |
| False-Alarm Rate Across Mic or Room Shifts | `< 5%` | Stops hardware changes from looking like health decline |
| Speaker Separation Purity (Clinician vs. Patient) | `>= 97%` | Prevents mixed-speaker errors in health logs |

- **Disproof condition:** If vocal-measurement drift correlates more strongly with microphone or room changes than with validated clinical assessments (even after channel checks), restrict outputs to **recording-quality-gated research telemetry** rather than clinical alerts.

---

## 6. Build Stages

- **Stage 1 (Working Studio):** FastAPI `care` endpoints, encrypted profile and consent schema, group-parity simulator (wrapping Lab 06), multi-week trend generator, and `/care` studio page.
- **Stage 2 (On-Device and Clinical Export):** Add on-device adapter fine-tuning and standard clinical summary export (FHIR format).
