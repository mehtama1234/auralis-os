# Product North Star 04: Auralis Bridge — Accent- & Code-Switch-Native Expressive Translator

> **Tagline:** *Speak naturally across mixed languages and regional accents — translated in real time in your own consented voice, without filtering away the people it was built to serve.*

---

## 1. Executive Summary & Plain-Language Job

- **Everyday Puzzle:** Why do multilingual speech translators break the moment a speaker switches languages mid-sentence ("Hinglish", "Spanglish") or uses a regional accent — and why does "cleaning" training data with high confidence thresholds silently erase regional accents?
- **Core Product Bet:** Build a **Code-Switch-Native, Voice-Preserving Streaming Speech Translator** backed by **accent-fairness data curation**, **critical-entity locking**, and **consented expressive synthesis**.
- **Target Markets:** Global enterprise meetings & customer operations, multilingual healthcare/legal interpretation support, cross-border creator dubbing, and diaspora family communication.

---

## 2. Pinned Research Evidence & Fundamental Limits Removed

| Dimension | Verified Local Anchor |
| :--- | :--- |
| **Themes Covered** | Theme 3 (`03-sound-to-words`), Theme 5 (`05-creating-controllable-speech`), Theme 7 (`07-multilingual-accents-data`) |
| **SOTA Trends (`data/speech-trends.json`)** | `multilingual-asr-foundation-models`, `accent-code-switching-adaptation`, `synthetic-data-low-resource`, `expressive-speech-translation`, `zero-shot-flow-matching-tts` |
| **Reference Architectures (`data/speech-architectures.json`)** | `hybrid-audio-adapter` (expressive direct/semi-direct translation) + `cascaded-voice-agent` (strict entity-verified mode for medical/legal) |
| **Fundamental Limits Removed** | `sample_support` (accent erasure & sparse-language coverage) + `information` (critical-entity mistranslation & prosody loss) |
| **Verified Zero-GPU Lab Proofs** | • **Lab 07:** Raising pseudo-label confidence filter from `0.50` to `0.90` lifts label accuracy to `98.7%` but slashes regional-accent share from `28.7%` down to `2.6%`.<br>• **Lab 03:** Identical `10.0%` WER hides a jump from `0.0%` to `100.0%` critical-entity error. |
| **Deep Surveys & MML Briefs** | `research/deep-surveys/07-multilingual-accents-data.md`, `research/deep-surveys/03-sound-to-words.md`, `mml/07-multilingual-accents-data.json` |

---

## 3. System & Translation Architecture

### 3.1 Accent-Safe, Code-Switch-Aware Streaming Pipeline
1. **Language-Agnostic Acoustic Encoder + Frame-Level LID:**
   - Avoids hard single-language locks per utterance; tracks intra-sentential code-switching spans (`[en]`, `[es]`, `[hi]`, etc.) at token resolution.
2. **Stratified Confidence & Accent-Fairness Training Gate:**
   - Replaces global confidence thresholds (which Lab 07 proves erase regional accents `28.7% → 2.6%`) with **accent-stratified sampling quotas** + targeted synthetic data augmentation for low-resource pairs.
3. **Entity-Locked Semantic Translation:**
   - Detects proper nouns, numbers, dates, and technical/medical terms and locks them across the translation boundary with visual verification badges.
4. **Consent-Gated Voice-Preserving Expressive Synthesis:**
   - Transfers the speaker's rhythm, emphasis, and timbre (only when a valid `ConsentGrant` exists in `Auralis Shield`, otherwise defaults to a clear neutral studio voice) and attaches an imperceptible watermark.

### 3.2 API Contract Highlights
- `POST /api/v1/sessions` with `{ "product_id": "bridge", "source_languages": ["en", "hi"], "target_language": "es", "preserve_voice": true, "consent_token": "...", "entity_lock": true }`
- WebSocket emits `translation_delta`: `{ "source_tokens": [{"text": "...", "lang": "en"}], "target_text": "...", "locked_entities": [...], "voice_preserved": true, "watermark_id": "wm_..." }`.
- `POST /api/v1/bridge/curation-audit` — Simulates/audits dataset filtering thresholds against regional-accent retention floors (wrapping Lab 07).

---

## 4. Frontend Studio Experience (`/bridge`)

- **Split-Stream Code-Switch Transcript:** Live source audio transcript with color-coded inline language pills (`EN` / `HI` / `ES`) paired with real-time translated output and locked critical-entity highlights.
- **Voice Identity & Consent Toggle:** Switch between *Speaker's Own Voice (Consent Verified)* and *Neutral Interpreter Voice* with instant watermark badge.
- **Interactive Accent-Retention Fairness Explorer (Wired to Lab 07):**
  - Drag a **Pseudo-Label Confidence Threshold Slider (`0.50 → 0.90`)** to see label accuracy vs regional-accent retention collapse in real time — and toggle **Stratified Quota Mode** to restore regional representation.
- **Traceability Drawer:** Direct links to `mml/07-multilingual-accents-data.md`, `research/deep-surveys/07-multilingual-accents-data.md`, and `labs/lab07`.

---

## 5. North-Star KPIs & Disproof Conditions `[DESIGN TARGETS]`

| Metric | Target | Why It Beats Aggregate BLEU/WER |
| :--- | :---: | :--- |
| Code-Switch Boundary Error Rate | `< 5.0%` | Measures real multilingual speech rather than monolingual test sets |
| Regional-Accent Representation Retention in Curation | `>= 25%` floor (never collapsed to `2.6%` as in Lab 07) | Prevents silent model degradation for non-standard accents |
| Critical-Entity Translation Fidelity | `>= 99.0%` | Protects names, numbers, and domain terms (Lab 03) |
| Streaming Translation Lag (Speech-to-Translated-Voice) | `< 900 ms` (clause-streaming) | Usable for live two-way conversation |

- **Disproof / Kill Condition:** If direct speech-to-speech translation drops critical-entity fidelity below `98%` on code-switched medical/financial utterances compared to `hybrid-audio-adapter` with explicit entity locking, automatically route high-stakes sessions through the entity-locked hybrid path.

---

## 6. Phased Build Plan (For Codex)
- **MVP (Wave 4):** `bridge` session mode in `api-bff` + code-switch/entity-lock streaming mock + interactive curation-fairness audit endpoint (wrapping Lab 07) + `/bridge` UI.
- **V2 (Production Models):** Connect multilingual foundation ASR + streaming expressive S2ST / flow-matching TTS behind `CodecOrchestrator`.
