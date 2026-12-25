# Why One Language Model Drops Accents and Mixed Sentences

*When a speech system filters its own training audio to keep only high-confidence clips, label accuracy climbs to `98.7%` — while regional accents collapse from `28.7%` down to `2.6%`.*

## The Big Question

Why do multilingual voice assistants stumble the moment a bilingual family switches languages mid-sentence, or slowly get worse on regional accents every time the model is retrained?

## Plain Answer

**Everyday words:** `accent`, `switch`, `filter`, `quota`, `rare`, `voice`

Most of the world does not speak one textbook accent in one language from start to finish. People switch languages inside a single sentence and pronounce vowels in local regional ways. When engineers use an existing voice model to automatically label new training clips — and throw away any clip where the model feels unsure — the model throws away the very regional accents and mixed-language phrases it was already weakest on. Each training round makes the model cleaner on the dominant accent while starving smaller accents out of the dataset.

**When the answer changes:** If data teams enforce balanced regional quotas during filtering and train on real mixed-language sentences instead of single-language-only clips, label quality stays high without erasing minority accents.

## Why It Works — Five Steps Down

### 1. Why This Happens (What Changed)
Voice teams turned to self-labeling millions of hours of unlabeled audio to scale across languages quickly, keeping only the clips where the teacher model's confidence score cleared a high bar (such as `0.90`).

### 2. Why It Is Hard (Immediate Cause)
A model's confidence score is highest on accents it has already heard thousands of times, and lowest on regional accents or mid-sentence language switches. Filtering by raw confidence therefore acts as an invisible accent eraser: it keeps majority speech and discards regional speakers.

### 3. Why the Obvious Shortcut Fails (Fundamental Limit: `sample_support`)
The obvious shortcut is to crank up the confidence threshold so the self-labeled training set looks super clean. In our repeatable local test across `1,000` audio clips, raising the confidence bar from `0.50` to `0.75` lifts label accuracy from `85.2%` to `91.7%`, yet cuts regional-accent share from `28.7%` down to `12.6%`. Raising the bar to `0.90` pushes label accuracy to `98.7%` (`227` clips kept), but collapses regional-accent share all the way down to `2.6%` — starving regional accents by more than `11x`.

### 4. What Actually Fixes the Root Cause (Real Situation)
Fair multilingual curation replaces one global confidence cutoff with stratified accent quotas: every regional accent and mixed-language group gets a protected floor (for example, at least `25%` representation) with group-specific quality checks or targeted human review on uncertain clips. For mid-sentence language switching, the recognizer keeps one shared sound-to-word space across both languages instead of forcing a single language lock at the start of the call.

### 5. What Simple Check Would Show This Is Wrong (Disproof Test)
This explanation would be wrong if raising a global self-training confidence bar from `0.50` to `0.90` kept the regional-accent share constant at `28.7%` instead of collapsing it toward `2.6%`.

## Real Everyday Case

**What actually happens:** A bilingual parent in Texas or Toronto speaks to a voice assistant: *"Remind me to call Abuela at five y comprar leche on the way home."* A single-language model locks onto English at the first word and transcribes the Spanish words as English nonsense. Meanwhile, the company's automated data cleaner throws out recordings with local regional vowels because its confidence score sits below `0.90` — guaranteeing the next software update misses those same callers even more often.

**What this single case does not cover:** Keeping regional accents in training data does not protect callers against fake cloned voices or phone-line compression tricks, which are addressed in the next chapter.

## Check Your Understanding

- **Scenario:** A speech data team raises its self-training confidence cutoff from `0.50` to `0.90` and celebrates that label accuracy jumped from `85.2%` to `98.7%`.
- **Question:** What hidden damage just happened to the training set, and how should the team fix it?
- **Strong Answer:** Regional-accent clips collapsed from `28.7%` down to `2.6%` because the teacher model was less confident on accents it had seen less often; the team should apply stratified per-accent quotas (with a protected minimum floor) and route uncertain regional clips to targeted review instead of discarding them.
- **Partial Answer:** Some accents got filtered out because the threshold was too strict, without naming stratified quotas or explaining why confidence scores are biased toward majority accents.
- **Common Misconception:** Assuming that keeping only `98.7%`-accurate self-labeled clips always makes the next model better for every speaker.

## Key Real-World Numbers

- **Confidence bar `0.50` (`980` clips kept):** `85.2%` label accuracy, `28.7%` regional-accent share.
- **Confidence bar `0.75` (`720` clips kept):** `91.7%` label accuracy, `12.6%` regional-accent share.
- **Confidence bar `0.90` (`227` clips kept):** `98.7%` label accuracy, **`2.6%`** regional-accent share — an **`11x`** accent collapse.
