# AURALIS Speech First Principles — 14-Slide Conference Keynote Deck

> **Target Venues:** INTERSPEECH / ICASSP / Executive Briefings · **Slides:** 14 · **Review Gate:** `draft_awaiting_meaning_review` · `claims_allowed: false`

---

## Slide 01 — How Human Speech Works—and Why Voice Computers Break

**Kicker:** `AURALIS SPEECH FIRST-PRINCIPLES GUIDE & KEYNOTE`

*From throat vibration and tiled rooms to live turn-taking, speaker health, and phone-line safety.*

- **Visual Anchor:** `./illustrations/25d/01.jpg` · **Chart Component:** `taxonomy-overview`
- **Key Verified Figure:** **1,130** — Verified INTERSPEECH 2025 paper placements across 72 ideas (456 full-paper records · 8/8 repeatable computer checks passing)

### On-Slide Bullets

- Grounded in 1,130 verified INTERSPEECH 2025 paper placements (456 full-paper records) organized into 8 pillars, 34 subtopics, and 72 core ideas.
- Every single idea traces down to one of 6 hard limits: missing information, physical waiting or movement, live feedback delay, too few examples, hardware boundaries, or misleading test scores.
- Checked by 8 simple repeatable computer experiments that need no special graphics chip (8/8 passing), 24 field approaches (72 subtrends), and 5 real system layouts.
- All draft files stay locked under human review (review_status: draft_awaiting_meaning_review, claims_allowed: false) until a person signs off.

### Presenter Speaker Notes

> Open with one plain fact: speech tools break in daily life not because computers are too small, but because real air, rooms, timing, and human voices hit hard physical and counting limits. This guide maps 1,130 verified INTERSPEECH 2025 placements into 8 pillars, 34 subtopics, and 72 plain-language ideas, each backed by a repeatable computer check.

**Verified Source:** `data/speech-first-principles-taxonomy.json + research/deep-surveys/01..08.md`

---

## Slide 02 — One Continuous Chain From Air Pressure to Human Safety

**Kicker:** `THE BIG PICTURE`

*Why fixing one step alone cannot erase a hard physical or counting limit elsewhere.*

- **Visual Anchor:** `./illustrations/25d/02.jpg` · **Chart Component:** `pillar-distribution`
- **Key Verified Figure:** **8 -> 34 -> 72** — Pillars, Subtopics, and Deep-Why Ideas (Every idea linked to a hard limit and a concrete falsifying check)

### On-Slide Bullets

- Pillars 1-2 (243 placements): Air pressure mixes your voice, wall bounces, and room noise before a single word is guessed.
- Pillars 3-4 (286 placements): Typed words without timing, voice rise, or pause meaning still cause rude cutoffs and wrong actions.
- Pillars 5-7 (446 placements): Synthetic speech, changing speakers, and regional accents expose gaps that single averages hide.
- Pillar 8 (155 placements): Phone-line distortion, speed budgets, voice privacy, and clear review logs decide real-world safety.

### Presenter Speaker Notes

> Walk through how the 8 pillars connect end to end. A muffled microphone in Pillar 1 causes lost consonants in Pillar 2, wrong medicine names in Pillar 3, bad interruptions in Pillar 4, and broken voice locks in Pillar 8. Note that Pillar 6 (202 placements) is the largest single cluster.

**Verified Source:** `research/deep-surveys/01..08.md + data/speech-first-principles-taxonomy.json`

---

## Slide 03 — Why the Same Voice Sounds Different in a Bathroom and a Car

**Kicker:** `PILLAR 01 · SOUND, BODIES, ROOMS & RECORDING`

*Hard limit: Missing Info — short listening slices blur nearby tones; long slices smear quick consonants.*

- **Visual Anchor:** `./illustrations/25d/01.jpg` · **Chart Component:** `window-resolution`
- **Key Verified Figure:** **64 ms vs 10 ms** — Listening slice needed to separate 400 Hz & 480 Hz tones (Lab 1: 64 ms separates both peaks; 10 ms and 25 ms merge them into one)

### On-Slide Bullets

- A microphone feels one combined stream of air pushes shaped by your throat, mouth, room walls, and mic hardware.
- Lab 1 tests two tones vibrating 400 and 480 times per second (400 Hz and 480 Hz): a tiny 10-thousandth-of-a-second slice (10 ms) blurs both into one peak at 500.0 Hz.
- A 25-thousandth-of-a-second slice (25 ms) still merges them at 440.0 Hz; a 64-thousandth-of-a-second slice (64 ms) finally separates both peaks (406.2 Hz and 484.4 Hz).
- Practical takeaway: speech listeners must combine short slices for quick 'p' and 't' pops with longer slices for steady vowel tones.

### Presenter Speaker Notes

> Start with talking in an empty tiled bathroom versus inside a parked car: hard walls bounce delayed sound onto your next word. Then point to Lab 1: if you only look at a tiny 10-thousandth-of-a-second slice of sound, you only have enough time to count rough vibrations, so two nearby tones blur into one. Only at 64 thousandths of a second (512 measurements) do both tones separate cleanly.

**Verified Source:** `mml/01-sound-bodies-rooms.json + data/exports/lab-verification-results.json (lab01)`

---

## Slide 04 — Why Turning Down Noise Often Makes a Caller Sound Muffled

**Kicker:** `PILLAR 02 · LISTENING THROUGH NOISE`

*Hard limit: Missing Info — voice and room noise occupy the same tone bands at the same instant.*

- **Visual Anchor:** `./illustrations/25d/02.jpg` · **Chart Component:** `snr-gain`
- **Key Verified Figure:** **+3.60 to +4.43 dB** — Voice-over-noise clarity gain in Lab 2 (Tested at 0.07 dB, 5.10 dB, and 10.03 dB starting clarity)

### On-Slide Bullets

- Cutting every noisy tone band hard wipes out quiet consonants like 's', 'f', and 't' right beside the background hiss.
- Lowering quiet background hiss while keeping louder voice bands makes the voice stand out more than two-and-a-half times clearer (+4.43 dB at 0.07 dB start in Lab 2; +3.60 dB and +3.88 dB at cleaner starts).
- When two people talk at once on one mic, giving a short voice sample or lip video lets the listener pull out one chosen speaker.
- On speakerphones and live voice calls, subtracting the device's own known loudspeaker sound stops the computer from interrupting itself.

### Presenter Speaker Notes

> Explain directly why noise cleanup sounds muffled: a caller's quiet 's' and a kitchen kettle hiss share the exact same fast air vibrations. Lab 2 shows that gentle patch-by-patch dimming raises voice clarity by +4.43 dB (more than two-and-a-half times clearer), yet teams must still check human word clarity so quiet consonants are not shaved off.

**Verified Source:** `mml/02-listening-through-noise.json + data/exports/lab-verification-results.json (lab02)`

---

## Slide 05 — Same 10% Word Error: Zero Harm vs. 100% Critical Failure

**Kicker:** `PILLAR 03 · FROM SOUND TO WORDS`

*Hard limit: Missing Info — plain word-error counts treat filler slips and fatal drug-name mistakes identically.*

- **Visual Anchor:** `./illustrations/25d/03.jpg` · **Chart Component:** `wer-vs-entity`
- **Key Verified Figure:** **0% vs 100%** — Critical-word failure at identical 10.0% word error (Lab 3: 2 edits out of 20 reference words in both cases)

### On-Slide Bullets

- Spoken words have no blank spaces between them, so listeners lean on common word habits to guess word borders.
- Lab 3 compares two 20-word medical sentences with 2 mistakes each (both 10.0% word error): dropping two filler words causes 0.0% critical harm, while botching the drug name and dose causes 100.0% critical failure.
- Giving the call a focused list of expected names, drug doses, or codes catches rare words without breaking everyday sentences.
- Keeping real hesitations ('um', repeats, self-corrections) in the record protects medical and legal evidence.

### Presenter Speaker Notes

> Pause on Lab 3. Two speech tools can report the exact same 10.0% word error on a 20-word medical note: one drops two filler words and succeeds completely, while the other mishears the medicine name and dose and fails 100% on what actually matters.

**Verified Source:** `mml/03-sound-to-words.json + data/exports/lab-verification-results.json (lab03)`

---

## Slide 06 — Why a Voice Computer Hears Every Word Yet Cuts You Off

**Kicker:** `PILLAR 04 · MEANING & TURN-TAKING`

*Hard limit: Late Feedback — silence length alone cannot separate a thinking pause from a finished turn.*

- **Visual Anchor:** `./illustrations/25d/04.jpg` · **Chart Component:** `turn-latency`
- **Key Verified Figure:** **48.5% -> 7.0%** — Accidental cutoff drop using finished-thought checks (Lab 4 (200 turns): 310.0 ms reply lag vs 1,200.0 ms for zero-cutoff silence timer)

### On-Slide Bullets

- If a voice computer jumps in after every three-tenths-of-a-second pause (300 ms), it interrupts people mid-thought almost half the time (48.5% in Lab 4's 200 turns).
- Stretching the silence clock to 700 ms still leaves 16.5% accidental cutoffs; reaching 0.0% cutoffs forces a sluggish 1,200 ms wait.
- Waiting until the words form a finished thought drops accidental interruptions to 7.0% while replying in 310 ms.
- Checking voice rise, conversation memory, and 'what-if' questions stops literal words from firing wrong actions.

### Presenter Speaker Notes

> Point out the everyday frustration everyone has felt on a voice call. Short silence timers interrupt people mid-thought almost half the time (48.5% at 300 ms). Waiting until the sentence forms a finished thought breaks the silence-versus-lag trap cleanly.

**Verified Source:** `mml/04-meaning-and-turn-taking.json + data/exports/lab-verification-results.json (lab04)`

---

## Slide 07 — Keeping Words Clear Across Tone Shifts—and 6x Less Work

**Kicker:** `PILLAR 05 · CREATING SPEECH & SOUND SNAPSHOTS`

*Hard limit: Data Movement — sound snapshot speed governs both live delay and memory size.*

- **Visual Anchor:** `./illustrations/25d/05.jpg` · **Chart Component:** `codec-tokens`
- **Key Verified Figure:** **6,000 vs 36,000** — Tiny sound pieces per minute (12.5 vs 75 snapshots/sec) (Lab 5: 8 sound layers, 10-bit (1.0 kbps vs 6.0 kbps))

### On-Slide Bullets

- When words, voice identity, and emotion are mixed together, changing tone accidentally bends and slurs words; separating them keeps numbers crisp.
- Lab 5 (8 sound layers, 10-bit): saving 75 sound snapshots per second uses 6.0 kbps and 36,000 tiny sound pieces every minute.
- Saving 12.5 sound snapshots per second instead of 75 uses 1.0 kbps and cuts tiny sound pieces per minute from 36,000 down to 6,000—six times less work to remember and process.
- Word clarity and pleasantness must be scored separately so warm synthetic voices never slur digits or names.

### Presenter Speaker Notes

> Connect sound snapshot speed directly to live conversation delay. Saving 75 snapshots per second creates 36,000 tiny sound pieces per minute; dropping to 12.5 per second cuts that to 6,000 pieces per minute—six times less work to store and stream in real time.

**Verified Source:** `mml/05-creating-controllable-speech.json + data/exports/lab-verification-results.json (lab05)`

---

## Slide 08 — How a 6.5% Overall Average Hides 23.3% Atypical Failure

**Kicker:** `PILLAR 06 · SPEAKERS & CLINICAL HEALTH`

*Hard limit: Few Examples — combined averages bury smaller groups of real speakers.*

- **Visual Anchor:** `./illustrations/25d/06.jpg` · **Chart Component:** `subgroup-disparity`
- **Key Verified Figure:** **23.3% vs 3.5%** — Atypical vs standard speech error (6.5% combined) (Lab 6: 1,000 spoken clips (850 standard, 150 atypical))

### On-Slide Bullets

- Pillar 6 is the largest INTERSPEECH 2025 cluster (202 placements, 56 full-paper records): speakers are changing people, not background noise.
- Lab 6 (1,000 spoken clips): 850 standard clips average 3.5% error (30 errors), while 150 atypical clips suffer 23.3% error (35 errors).
- The combined headline average looks calm at 6.5% (65/1,000), hiding a 6.6-times higher failure rate for atypical speakers.
- Health voice checks must separate true medical change from age, microphone type, and room acoustics.

### Presenter Speaker Notes

> Walk through the simple arithmetic of Lab 6. Because standard speakers make up 85% of the test clips, their 3.5% error pulls the combined score down to 6.5%, completely hiding the 23.3% error rate on atypical speakers. Always report every speaker group separately.

**Verified Source:** `mml/06-speakers-and-clinical-health.json + data/exports/lab-verification-results.json (lab06)`

---

## Slide 09 — Why Strict Certainty Filters Erase Regional Accents

**Kicker:** `PILLAR 07 · LANGUAGES, ACCENTS & DATA`

*Hard limit: Few Examples — strict certainty cutoffs keep majority voices and discard accents.*

- **Visual Anchor:** `./illustrations/25d/07.jpg` · **Chart Component:** `accent-retention`
- **Key Verified Figure:** **28.7% -> 2.6%** — Regional accent share as certainty cutoff rises 0.50 -> 0.90 (Lab 7: label accuracy rises 85.2% -> 98.7% while regional voices vanish)

### On-Slide Bullets

- Lab 7 (1,000 unlabeled clips): at a 0.50 certainty cutoff, 980 clips stay (85.2% label accuracy, 28.7% regional accent share).
- Raising the cutoff to 0.75 lifts label accuracy to 91.7% (720 clips) while cutting regional accent share in half to 12.6%.
- At 0.90 certainty, label accuracy reaches 98.7% (227 clips)—yet regional accent share collapses to just 2.6%.
- Fix: keep balanced accent quotas, use small local adaptation layers, support mixed-language sentences, and collect recordings with local communities.

### Presenter Speaker Notes

> Highlight this quiet trap in automatic self-training. Teams raise the certainty cutoff to 0.90 and celebrate 98.7% clean labels, unaware that Lab 7 shows regional accents dropping from 28.7% down to 2.6%—making the next version even worse for regional callers.

**Verified Source:** `mml/07-multilingual-accents-data.json + data/exports/lab-verification-results.json (lab07)`

---

## Slide 10 — Why a Voice Lock Passes Studio Tests Yet Fails on Phone Calls

**Kicker:** `PILLAR 08 · EVIDENCE, SAFETY & REAL SYSTEMS`

*Hard limit: Scorecard Gap — phone-line compression shifts voice scores under a frozen cutoff.*

- **Visual Anchor:** `./illustrations/25d/08.jpg` · **Chart Component:** `spoof-drift`
- **Key Verified Figure:** **1.15% -> 6.45%** — Voice-lock error jump under phone-line shift (Lab 8 (2,000 trials, cutoff 0.01): wrong accepts 1.2% -> 4.6%, wrong rejects 1.1% -> 8.3%)

### On-Slide Bullets

- Lab 8 (2,000 trials, fixed cutoff 0.01): clean studio audio averages 1.15% error (1.2% wrong accepts, 1.1% wrong rejects).
- On compressed phone calls at the exact same 0.01 cutoff, wrong accepts nearly quadruple to 4.6% and wrong rejects jump to 8.3% (6.45% average).
- Safe voice systems tune cutoffs per phone channel, add short read-backs before big actions, and limit saved audio.
- Clear audit logs pin program versions, certainty ranges, and a direct human path to review and reverse mistakes.

### Presenter Speaker Notes

> Point straight to Lab 8's numbers. Nothing in the voice lock changed—only the phone line compressed the audio while the cutoff stayed frozen at 0.01. Wrong accepts jumped nearly fourfold and locked-out real callers jumped more than sevenfold.

**Verified Source:** `mml/08-evidence-safety-deployment.json + data/exports/lab-verification-results.json (lab08)`

---

## Slide 11 — 24 Active Approaches & 72 Subtrends: Universities vs. Labs vs. Products

**Kicker:** `THREE-LENS FIELD SCAN`

*Where research benchmarks move fast and where live products stay cautious.*

- **Visual Anchor:** `./illustrations/25d/03.jpg` · **Chart Component:** `sota-maturity`
- **Key Verified Figure:** **24 / 72** — Verified Field Approaches & Subtrends (Each mapped with University, Research Lab, Product signals & 3 concrete subtrends)

### On-Slide Bullets

- Covers 24 active approaches (3 per pillar) broken into 72 concrete subtrends spanning low-rate audio compressors, live transcription, finished-thought turn-taking, and anti-fake checks.
- Universities excel at controlled experiments and medical datasets, yet often report one combined average on clean studio audio.
- Research labs push direct voice-to-voice models and 12.5-snapshot-per-second compressors to cut live delay and memory.
- Product teams prioritize dependable action execution, strict speed budgets, per-group checks, and safe fallbacks when audio is unclear.

### Presenter Speaker Notes

> Summarize the gap across all 24 approaches and 72 subtrends in data/speech-trends.json: papers celebrate clean-room gains while product teams still wrestle with phone-line distortion, speakerphone echo, rare domain names, and safe action confirmation.

**Verified Source:** `data/speech-trends.json`

---

## Slide 12 — 5 Voice System Layouts: 9 ms Hearing Aids to 920 ms Agents

**Kicker:** `SYSTEM LAYOUTS`

*Picking a layout means trading reply speed, running cost, and action reliability.*

- **Visual Anchor:** `./illustrations/25d/05.jpg` · **Chart Component:** `architecture-latency`
- **Key Verified Figure:** **9 ms to 920 ms** — Total delay span across 5 voice system layouts (9 ms hearing aid · 430 ms direct voice · 540 ms on-device · 750 ms hybrid · 920 ms three-step)

### On-Slide Bullets

- Wearable & Hearing-Aid Loop: 9 ms total delay — hard ear-level pass-through limit under tiny battery budgets.
- Direct Voice-to-Voice: 430 ms first-sound delay (High ($0.15-$0.35 / min)) — keeps voice tone and quick interruption with Medium action reliability.
- On-Device Edge (540 ms) & Hybrid Audio-Adapter (750 ms) — balance local privacy, voice tone, and High action reliability.
- Three-Step Text Chain (Speech -> Text -> Reply -> Voice): 920 ms delay (Low-medium ($0.03-$0.08 / min)) — High action reliability, yet drops tone at the text border.

### Presenter Speaker Notes

> Compare the 5 layouts in data/speech-architectures.json. No single layout wins everywhere: regulated booking teams pick the 920 ms three-step chain or 750 ms hybrid for High action reliability, lively voice chats pay more for 430 ms direct voice, and hearing aids must stay under 10 ms.

**Verified Source:** `data/speech-architectures.json`

---

## Slide 13 — All 72 Speech Ideas Reduce to 6 Hard Limits

**Kicker:** `SYNTHESIS`

*A practical checklist for every design review, product audit, or paper critique.*

- **Visual Anchor:** `./illustrations/25d/06.jpg` · **Chart Component:** `fundamental-limits`
- **Key Verified Figure:** **6 Limits** — Unifying all 72 speech ideas and 8 computer checks (Every idea paired with a real speech moment and a concrete disproof test)

### On-Slide Bullets

- Missing Information & Hardware Boundaries: time-vs-tone slicing, room echoes, mic clipping, voice privacy, and phone-line shift.
- Waiting/Movement & Live Feedback Delay: audio snapshot rates, speakerphone echo loops, pause timing, and read-back recovery.
- Too Few Examples (Sample Support): atypical speakers, children and seniors, rare names, local dialects, and accent filtering.
- Misleading Scores (Proxy Gap): plain word error vs critical names, pleasantness vs clarity, mental strain, and audit logs.

### Presenter Speaker Notes

> Leave the audience with a checklist they can use tomorrow. Before picking a tool or writing a paper, name which of the 6 hard limits actually blocks the user, and write down the exact test that would show your fix missed the real cause.

**Verified Source:** `apps/web/src/data/concept-deep-whys.json + mml/01..08.json`

---

## Slide 14 — File Fingerprints, Simple Computer Checks & Human Review

**Kicker:** `VERIFICATION & REVIEW LOCK`

*Turning conference papers into inspectable, challengeable engineering guides.*

- **Visual Anchor:** `./illustrations/25d/08.jpg` · **Chart Component:** `claim-boundary`
- **Key Verified Figure:** **8/8 Pass** — Simple repeatable computer checks (no special chip) (SHA-256 pinned · draft_awaiting_meaning_review · claims_allowed: false)

### On-Slide Bullets

- Every chapter, slide, and idea cites pinned local files with SHA-256 fingerprints and truthful complete_source_read scope.
- All 8 simple repeatable computer checks run in seconds on any ordinary CPU with no special graphics chip.
- Draft lock stays active (review_status: draft_awaiting_meaning_review, claims_allowed: false) until human Meaning Review completes.
- Next step: explore the AURALIS web workbench, audit subgroup slices, and sign off each pillar's claim boundary.

### Presenter Speaker Notes

> Close with clear discipline: a guide is only as trustworthy as its evidence boundary. Point reviewers to the SHA-256 file fingerprint table, the 8 simple repeatable computer checks, and the human Meaning Review lock before any draft claim is approved.

**Verified Source:** `data/exports/lab-verification-results.json + mml/01..08.json`

---
