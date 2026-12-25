# Why Strict Data Filters Erase Regional Accents — And How Auralis Bridge Translates Mixed Languages Fairly

> **Plain takeaway:** Auralis Bridge translates live speech across mid-sentence language switches and regional accents, locks critical names, and preserves your own voice only with active consent.

---

## 1. The Everyday Problem and Plain-Language Solution

- **The everyday puzzle:** Why do voice translators break when a speaker mixes two languages in one sentence (such as Hinglish or Spanglish) or speaks with a regional accent — and why does strict automatic data filtering quietly throw regional voices out of training?
- **What changes:** Auralis Bridge pairs four concrete safeguards inside a live speech translator:
  1. **Token-level language tracking** (allowing languages to switch mid-sentence instead of locking an entire call to one language).
  2. **Accent-balanced data curation** (keeping regional-accent quotas intact instead of letting one global confidence cutoff drop rural or regional speakers).
  3. **Critical-name locking** (holding proper nouns, numbers, dates, and medical terms steady across languages).
  4. **Consent-gated voice output** (matching the speaker's rhythm and voice only when an active consent grant exists in `Auralis Shield`).
- **Where this fits:** Global enterprise meetings, multilingual support lines, medical and legal interpretation aid, creator dubbing, and bilingual family calls.

---

## 2. Grounded Research Evidence and Limits Addressed

| Dimension | Grounded Local Anchor |
| :--- | :--- |
| **Themes Covered** | Theme 3 (`03-sound-to-words`), Theme 5 (`05-creating-controllable-speech`), Theme 7 (`07-multilingual-accents-data`) |
| **Tracked Trends (`data/speech-trends.json`)** | `multilingual-asr-foundation-models`, `accent-code-switching-adaptation`, `synthetic-data-low-resource`, `expressive-speech-translation`, `zero-shot-flow-matching-tts` |
| **Reference Architectures (`data/speech-architectures.json`)** | `hybrid-audio-adapter` (expressive direct translation) and `cascaded-voice-agent` (strict entity-checked mode for medical and legal use) |
| **Fundamental Limits Addressed** | `sample_support` (regional-accent erasure and thin language data) and `information` (mistranslated names and lost speaking tone) |
| **Local Lab Measurements** | • **Lab 07:** Raising a self-training confidence cutoff from `0.50` to `0.90` lifts label accuracy to `98.7%` while slashing regional-accent share from `28.7%` down to `2.6%`.<br>• **Lab 03:** Identical `10.0%` word error hides a jump from `0.0%` to `100.0%` error on critical names and doses. |
| **Deep Surveys and MML Briefs** | `research/deep-surveys/07-multilingual-accents-data.md`, `research/deep-surveys/03-sound-to-words.md`, `mml/07-multilingual-accents-data.json` |

---

## 3. How Accent-Safe Live Translation Works

### 3.1 Four-Stage Streaming Pipeline
1. **Shared sound encoder with word-by-word language tags:**
   - Never forces an entire sentence into a single language. Tracks mid-sentence language switches (`[en]`, `[es]`, `[hi]`, and others) as words arrive.
2. **Accent-balanced training gate:**
   - Replaces one global confidence cutoff (which Lab 07 shows drops regional-accent share from `28.7%` to `2.6%`) with **per-accent quotas** and targeted training clips for thin language pairs.
3. **Entity-locked translation:**
   - Detects people's names, numbers, dates, and medical or legal terms and locks them across the language boundary with visible check badges.
4. **Consent-gated voice output:**
   - Carries over the speaker's pace, emphasis, and voice timbre only when a valid `ConsentGrant` exists in `Auralis Shield`. Otherwise it uses a clear neutral voice. Every output carries an imperceptible audio watermark.

### 3.2 API Contract
- `POST /api/v1/sessions` with `{ "product_id": "bridge", "source_languages": ["en", "hi"], "target_language": "es", "preserve_voice": true, "consent_token": "...", "entity_lock": true }`
- WebSocket streams `translation_delta`: `{ "source_tokens": [{"text": "...", "lang": "en"}], "target_text": "...", "locked_entities": [...], "voice_preserved": true, "watermark_id": "wm_..." }`.
- `POST /api/v1/bridge/curation-audit` — Tests dataset confidence cutoffs against regional-accent retention floors (wrapping Lab 07).

---

## 4. Interactive Studio View (`/bridge`)

- **Split-stream mixed-language transcript:** Live source words tagged with inline language badges (`EN` / `HI` / `ES`) beside the live translation and locked critical names.
- **Voice and consent switch:** Toggle between *Speaker's Own Voice (Consent Verified)* and *Neutral Interpreter Voice* with an instant watermark indicator.
- **Interactive accent-retention explorer (wired to Lab 07):**
  - Drag the **Confidence Cutoff Slider (`0.50 -> 0.90`)** to watch label accuracy rise while regional-accent share collapses.
  - Enable **Stratified Quota Mode** to restore regional voice share.
- **Source links:** Direct links to `mml/07-multilingual-accents-data.md`, `research/deep-surveys/07-multilingual-accents-data.md`, and `labs/lab07`.

---

## 5. Target Metrics and Disproof Condition `[DESIGN TARGETS]`

| Metric | Target | Why Aggregate Translation Scores Miss This |
| :--- | :---: | :--- |
| Mid-Sentence Language-Switch Error | `< 5.0%` | Tests real bilingual speech rather than single-language clips |
| Regional-Accent Share Kept in Curation | `>= 25%` floor (never collapsed to `2.6%` as in Lab 07) | Stops quiet erasure of non-standard accents |
| Critical-Entity Translation Fidelity | `>= 99.0%` | Protects names, numbers, and medical terms (Lab 03) |
| Live Translation Delay (Speech-to-Translated-Voice) | `< 900 ms` (clause streaming) | Keeps two-way conversation usable |

- **Disproof condition:** If direct speech-to-speech translation drops critical-entity accuracy below `98%` on mixed-language medical or financial speech compared to `hybrid-audio-adapter` with entity locking, route high-stakes calls through the entity-locked hybrid path automatically.

---

## 6. Build Stages

- **Stage 1 (Working Studio):** FastAPI `bridge` session mode, mixed-language and entity-lock stream simulator, interactive accent-curation audit endpoint (wrapping Lab 07), and `/bridge` studio page.
- **Stage 2 (Live Multilingual Models):** Connect multilingual speech recognition and streaming expressive translation models behind `CodecOrchestrator`.
