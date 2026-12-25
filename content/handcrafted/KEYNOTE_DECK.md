# Why Computers Still Mishear Us — Conference Keynote Deck

*Fourteen plain-language slides tracing how real human speech moves from air pushes in a room to safe, polite, fair voice systems.*

---

## Slide 1: Why Computers Still Mishear Us

- **Kicker:** OPENING · THE SIX PHYSICAL AND HUMAN WALLS
- **Subtitle:** Every voice failure — an interrupted sentence, a scrambled medicine name, a lost accent, or a fooled phone check — traces to a concrete physical or human limit.
- **Key Figure Value:** 6 Walls
- **Key Figure Label:** Physical and human limits behind every real-world voice failure
- **Key Figure Context:** Missing information · movement and memory · live feedback delay · sparse examples · hardware limits · misleading test scores
- **Verified Source:** Local speech physics and evaluation suite (draft awaiting human meaning review)

### Teaching Bullets
- In a quiet room with one standard speaker reading common words, modern voice software looks effortless — until real rooms, real pauses, and real phones arrive.
- One air wave mixes throat vibration, wall echoes, kitchen noise, thinking pauses, speaker health, and phone-line compression at the same instant.
- Chasing a slightly smaller average word-error score on clean studio recordings never fixes the root wall causing real-world failures.
- This talk walks through each wall in everyday words, shows the exact physical number behind it, and names what actually fixes it.

### Speaker Notes
Welcome everyone. If you have ever yelled a simple confirmation at an automated phone line, watched dictation mangle a medicine name, or been cut off mid-sentence while pausing to remember your zip code, you have already met the subject of this talk. Voice software looks great in quiet demos, yet breaks in everyday life for six concrete physical and human reasons. Over the next fourteen slides, we will trace each failure down to its root cause — using everyday speech moments and repeatable local measurements, with zero jargon.

---

## Slide 2: One Chain From Air Push to Safe Reply

- **Kicker:** THE BIG PICTURE · FOUR STEPS IN ORDER
- **Subtitle:** Every voice system succeeds or breaks along one unbroken four-step path from the microphone to the final spoken reply.
- **Key Figure Value:** 4 Steps
- **Key Figure Label:** Microphone cleanup, compact sound units, polite turn timing, and fairness checks
- **Key Figure Context:** A mistake at step one carries forward into every later step
- **Verified Source:** Four-layer speech architecture notes and local verification suite

### Teaching Bullets
- Step 1 cleans the room sound: separating the active speaker from wall bounces, kitchen clatter, and nearby talkers right at the microphone.
- Step 2 turns messy air waves into compact sound units and written words while protecting rare names and numbers from common-word guessing.
- Step 3 times live conversation: waiting quietly during a thinking pause, stopping immediately when interrupted, and speaking back with steady tone.
- Step 4 protects real people: testing every speaker group separately, preserving regional accents, and checking fake voices on real phone lines.

### Speaker Notes
Before diving into individual failures, keep this four-step chain in mind. Sound enters a microphone, gets cleaned of room noise, gets packed into compact units and words, gets timed inside a live back-and-forth conversation, and finally faces fairness and phone-safety checks. Whenever a voice product frustrates a user, ask which of these four steps broke first.

---

## Slide 3: Why a Tiny Listening Slice Blurs Close Tones

- **Kicker:** ROOMS & PHYSICS · TIME VERSUS PITCH
- **Subtitle:** A `10`-thousandth-of-a-second slice catches sharp consonants fast, yet physically cannot hold enough wave cycles to separate two close voice tones.
- **Key Figure Value:** 10 ms
- **Key Figure Label:** Shortest slice blurs two close tones (`400` and `480` vibrations per second) into one peak
- **Key Figure Context:** Takes `64` thousandths of a second (`512` samples) to separate both tones cleanly
- **Verified Source:** Local time-versus-tone experiment (`lab01_sound_bodies_rooms`)

### Teaching Bullets
- Your voice sounds booming in a tiled bathroom because hard walls bounce sound `20` to `80` thousandths of a second late right on top of your next syllable.
- To measure pitch, a computer slices sound into short time windows — but a tone only reveals its pitch after completing enough full wave cycles.
- In our repeatable local test with two close tones (`400` and `480` vibrations per second), a `10`-thousandth-of-a-second slice blurs them into one peak (`500`), and a `25`-thousandth-of-a-second slice still blends them into one peak (`440`).
- Extending the slice to `64` thousandths of a second cleanly separates both tones (`406.2` and `484.4`), while room-echo subtraction strips late wall bounces first.

### Speaker Notes
Here is our first physical wall. People often ask why an engineer cannot just make a voice system listen in tiny ten-thousandth-of-a-second slices so it reacts instantly. Physics says no. Inside ten thousandths of a second, a low voice tone only completes four cycles. Our repeatable test shows that both `10` and `25` thousandths of a second merge two close tones into one smeared peak; you need `64` thousandths of a second to see both peaks clearly. That is why good front-ends strip wall echoes first and combine short slices for fast consonants with longer slices for steady pitch.

---

## Slide 4: Why Turning Up the Volume Never Beats Noise

- **Kicker:** NOISY ROOMS · SEPARATING TANGLED WAVES
- **Subtitle:** A single microphone adds every sound in a cafe into one wave — raising volume boosts the espresso steamer by the exact same amount as your friend.
- **Key Figure Value:** +4.43
- **Key Figure Label:** Loudness steps gained by gating noisy pitch bands when noise matches speech
- **Key Figure Context:** Input ratio `0.07` lifted to `4.50` · turning up overall volume gives `0` gain
- **Verified Source:** Local pitch-band noise cleanup experiment (`lab02_listening_through_noise`)

### Teaching Bullets
- Every sound in a room pushes the same microphone diaphragm at once, summing into one single jagged air wave.
- Turning up the microphone slider multiplies both voice and clatter equally, leaving the speech-to-noise gap at zero improvement.
- Measuring background noise during brief word gaps and quieting only noisy pitch bands lifted clarity by `4.43` loudness steps at equal noise (`0.07` to `4.50`) and `3.60` to `3.88` steps in moderate noise.
- Adding a second microphone a few centimeters away adds arrival-time direction clues that keep the person in front of you while quieting side talkers.

### Speaker Notes
Think about a crowded coffee shop. When someone on a call says they cannot hear you, dragging your microphone volume slider up does nothing to separate you from the espresso machine — both sounds were already added together in the air. What actually works is splitting the wave into narrow pitch bands, quieting only the bands filled with steady noise, and using a second microphone's tiny arrival-time gap to focus straight ahead.

---

## Slide 5: Why `90%` Accuracy Still Scrambles Medicine Names

- **Kicker:** SOUND TO WORDS · THE AVERAGE-SCORE TRAP
- **Subtitle:** Two transcripts can earn the exact same `10%` word-error score — one drops two harmless filler words while the other gets the drug name and dose completely wrong.
- **Key Figure Value:** 100%
- **Key Figure Label:** Critical-fact failure hidden inside a `10.0%` overall word-error score
- **Key Figure Context:** `2` edits in `20` words: filler omissions (`0%` critical error) vs. drug and dose errors (`100%` critical error)
- **Verified Source:** Local critical-entity grading experiment (`lab03_sound_to_words`)

### Teaching Bullets
- Overall word-error scores weight "um" and "the" identically to "metformin five hundred milligrams."
- Because common English words appear millions of times in training audio while rare drug names appear rarely, recognizers often "autocorrect" unfamiliar names into common phrases.
- In our repeatable test on a `20`-word medical instruction, both transcripts score `10.0%` word error (`2` edits): one has `0.0%` critical-fact error, the other has `100.0%` critical-fact failure.
- Safe clinic and call-center systems score critical names and numbers on a separate board and pass the active medicine or customer list into decoding.

### Speaker Notes
This slide is the single biggest surprise for hospital and enterprise buyers. A vendor walks in showing a `10%` overall word-error score — ninety percent accuracy! Sounds great until you see that two mistakes out of twenty words can either be two dropped filler words, or the drug name and its dosage. Both score ten percent. Never buy a voice system on an overall word-error average alone; always measure critical names and numbers separately.

---

## Slide 6: Why Voice Assistants Interrupt You Mid-Thought

- **Kicker:** LIVE CONVERSATION · SILENCE IS NOT FINISHED
- **Subtitle:** A fixed `300`-thousandth-of-a-second silence timer cuts off `48.5%` of real speakers while they are only pausing to think.
- **Key Figure Value:** 48.5%
- **Key Figure Label:** Spoken turns falsely interrupted by a fixed `300`-thousandth-of-a-second silence timer
- **Key Figure Context:** Meaning-aware turn detection drops false cutoffs to `7.0%` at `310` thousandths of a second reply lag
- **Verified Source:** Local turn-taking timing experiment (`lab04_meaning_and_turn_taking`)

### Teaching Bullets
- A thinking pause after *"My flight leaves on..."* looks identical on a volume meter to a finished sentence.
- Across `200` simulated spoken turns, a brisk `300`-thousandth-of-a-second silence timer interrupts `48.5%` of speakers mid-thought.
- Stretching the timer to `1,200` thousandths of a second (`1.2` seconds) stops false cutoffs (`0.0%`), but forces an awkward dead-air gap after every single sentence.
- Reading whether the spoken words and ending pitch form a completed thought cuts false interruptions from `48.5%` down to `7.0%` while answering in `310` thousandths of a second.

### Speaker Notes
Everyone in this room has been interrupted by a phone bot while pausing to read a confirmation number. Why does that happen? Because a volume-only silence clock has an impossible tradeoff: at `300` thousandths of a second it cuts off nearly half of real turns; at `1.2` seconds it feels broken and slow. When the system instead checks whether your words and pitch actually finished a thought, false cutoffs plunge from `48.5%` to `7.0%` while staying snappy.

---

## Slide 7: Why Voice Models Run Out of Memory Mid-Call

- **Kicker:** COMPACT AUDIO · SNAPSHOT SPEED AND MEMORY
- **Subtitle:** Taking `75` sound snapshots per second burns `36,000` working-memory units every minute — slowing to `12.5` per second cuts that load `6x`.
- **Key Figure Value:** 6x
- **Key Figure Label:** Less working memory needed per minute (`36,000` down to `6,000` sound units)
- **Key Figure Context:** `12.5` snapshots per second (`1.0` kilobit per second) vs. `75` snapshots per second (`6.0` kilobits per second)
- **Verified Source:** Local audio compression rate experiment (`lab05_creating_controllable_speech`)

### Teaching Bullets
- Native voice models compress raw sound into numbered snapshots so one model can hear tone, emphasis, and sighing directly without losing feeling through text.
- At `75` snapshots per second across `8` detail layers, just one minute of talk generates `36,000` units (`180,000` units in a five-minute call), choking working memory and slowing replies.
- Slowing to `12.5` snapshots per second drops that load `6x` to `6,000` units per minute at `1.0` kilobit per second — `4x` fewer than `50` per second and `2x` fewer than `25` per second.
- Separating speaker identity from pacing and word content lets a voice slow down or sound calmer without drifting into a different person's voice.

### Speaker Notes
If you want a live voice assistant to remember a ten-minute phone call without lagging or forgetting the start of the conversation, snapshot rate is the silent lever. Seventy-five snapshots per second produces thirty-six thousand units every single minute. Dropping to twelve-and-a-half snapshots per second cuts working memory sixfold — down to six thousand units per minute — while keeping spoken words and tone natural.

---

## Slide 8: Why Average Scores Hide a Sixfold Gap for Real Speakers

- **Kicker:** PEOPLE & FAIRNESS · THE POOLED-AVERAGE ILLUSION
- **Subtitle:** A `6.5%` overall error score can still mean `23.3%` error for people with atypical voices — a `6.7x` gap masked by the majority group.
- **Key Figure Value:** 6.7x
- **Key Figure Label:** Higher error rate for atypical voices (`23.3%`) than standard voices (`3.5%`)
- **Key Figure Context:** Pooled headline average reads just `6.5%` across `1,000` clips (`85%` standard, `15%` atypical)
- **Verified Source:** Local subgroup error parity experiment (`lab06_speakers_and_clinical_health`)

### Teaching Bullets
- Older adults, stroke survivors, and people with speech differences rely on voice control the most, yet represent a small slice of typical training recordings.
- In our repeatable test of `1,000` clips (`850` standard, `150` atypical), standard voices show `3.5%` error (`30` mistakes) while atypical voices show `23.3%` error (`35` mistakes).
- Pooling both groups together prints a reassuring `6.5%` headline average — completely hiding that one group fails nearly seven times more often.
- Real clinical and accessible tools publish group-by-group error tables, personalize a lightweight speaker adapter in a few consented minutes, and compare health check-ins against each person's own baseline.

### Speaker Notes
This is where averages stop being an inconvenience and become a fairness failure. When eighty-five percent of a test set is standard adult speech at three-point-five percent error, the pooled average reads as a clean six-point-five percent — even while atypical speakers fail twenty-three-point-three percent of the time. That is a six-point-seven-times gap. Never accept one pooled average; inspect every speaker group on its own row.

---

## Slide 9: Why Self-Filtering Quietly Erases Regional Accents

- **Kicker:** MULTILINGUAL & ACCENTS · THE CONFIDENCE TRAP
- **Subtitle:** Raising a self-training confidence bar to `0.90` boosts label accuracy to `98.7%` — while collapsing regional accents from `28.7%` down to `2.6%`.
- **Key Figure Value:** 11x
- **Key Figure Label:** Drop in regional-accent share (`28.7%` down to `2.6%`) under strict confidence filtering
- **Key Figure Context:** `1,000` clips filtered from `0.50` (`980` kept) to `0.90` (`227` kept, `98.7%` label accuracy)
- **Verified Source:** Local accent curation experiment (`lab07_multilingual_accents_data`)

### Teaching Bullets
- Multilingual families switch languages mid-sentence and speak regional vowel patterns that single-language models routinely misread.
- To scale training cheaply, teams often let an existing model label new audio and throw away every clip below a high confidence bar.
- In our repeatable test of `1,000` clips, raising the bar from `0.50` to `0.90` lifts label accuracy from `85.2%` to `98.7%`, yet collapses regional accents from `28.7%` down to `2.6%` — over an `11x` wipeout.
- Enforcing stratified per-accent quotas (with a protected minimum floor) and routing uncertain regional clips to targeted review keeps quality high without starving smaller accents.

### Speaker Notes
Here is a trap that catches even experienced data teams. You have a model automatically labeling new recordings, and you want clean training labels, so you raise the confidence cutoff to zero-point-nine-zero. Label accuracy jumps to ninety-eight-point-seven percent — everyone celebrates! Except the model was least confident on regional accents, so it just threw away almost every regional speaker, collapsing their share from twenty-eight-point-seven percent to two-point-six percent. Stratified accent quotas stop that feedback loop cold.

---

## Slide 10: Why Lab-Passing Fake-Voice Detectors Fail on Real Phones

- **Kicker:** SAFETY & TELEPHONY · CHANNEL DRIFT
- **Subtitle:** Telephone lines strip away high-pitched clues above `3,400` vibrations per second — multiplying a detector's error more than `5x` overnight.
- **Key Figure Value:** 5.6x
- **Key Figure Label:** Jump in average fake-voice error (`1.15%` clean studio to `6.45%` phone line)
- **Key Figure Context:** Same threshold (`0.01`): fakes accepted `1.2%` to `4.6%` · real callers blocked `1.1%` to `8.3%`
- **Verified Source:** Local phone-line calibration experiment (`lab08_evidence_safety_deployment`)

### Teaching Bullets
- Studio microphones record rich high-pitched air detail; standard phone lines chop off high frequencies and compress the rest aggressively.
- Across `2,000` trials at a fixed studio threshold (`0.01`), clean audio shows `1.15%` average error (`1.2%` fakes accepted, `1.1%` real callers blocked).
- Put that exact same detector and threshold on phone-compressed audio, and average error jumps `5.6x` to `6.45%` — letting `4.6%` of fakes through while locking out `8.3%` of real callers.
- Reliable phone safety recalibrates thresholds per channel, embeds watermarks in mid-frequencies that survive narrowband lines, and ties every voice clone to revocable speaker consent.

### Speaker Notes
Consider a bank turning on a fraud detector for a customer hotline because it scored one-point-one-five percent error in the lab. On day one, mobile callers start getting locked out of their accounts — real rejections jump seven-and-a-half-fold to eight-point-three percent — while cloned voices slip past at four-point-six percent. Phone lines strip away the high-pitched clues the lab model leaned on. Always calibrate on real phone audio and enforce revocable consent.

---

## Slide 11: What Works Today vs. What Is Still Fragile

- **Kicker:** FIELD MATURITY · HONEST STATUS MAP
- **Subtitle:** Clean dictation and steady noise cleanup are ready for everyday use; live polite turn-taking, low-rate audio, and phone-line safety still require strict engineering gates.
- **Key Figure Value:** 3 Tiers
- **Key Figure Label:** Mature everyday tools, fast-moving live voice cores, and open safety boundaries
- **Key Figure Context:** Clean dictation (mature) · low-rate polite voice (rapid rollout) · clinical parity & phone spoofing (strict gates needed)
- **Verified Source:** Cross-domain maturity assessment grounded in local verification suite

### Teaching Bullets
- **Ready Today:** Quiet-room dictation, steady pitch-band noise cleanup (`+3.6` to `+4.43` loudness steps), and offline transcript search with active word lists.
- **Maturing Fast:** Low-rate `12.5`-snapshot-per-second conversational audio (`6x` memory savings) and meaning-aware turn detection (`7.0%` false cutoffs at `310` thousandths of a second).
- **Requires Strict Gates:** Critical medicine-name accuracy, closing the `6.7x` atypical-speaker gap, protecting regional accents during self-training, and narrowband phone-line fraud calibration.
- Never assume maturity in one tier transfers automatically to another tier without running that tier's specific stress test.

### Speaker Notes
When leaders ask whether speech technology is "ready," the only honest answer is: ready for *which* wall? Quiet dictation and steady background noise cleanup are solid today. Low-rate live conversation is maturing rapidly. Clinical parity, regional accent retention, and narrowband phone fraud still demand strict per-channel and per-group testing before any real-world launch.

---

## Slide 12: Matching the Architecture to the Real Physical Budget

- **Kicker:** SYSTEM DESIGN · NO ONE-SIZE-FITS-ALL VOICE STACK
- **Subtitle:** A wearable earbud (`<10` thousandths of a second), a hospital dictation desk, and a live support agent each require a different system layout.
- **Key Figure Value:** <10 ms
- **Key Figure Label:** Earbud pass-through delay ceiling before wearers hear a double-voice echo
- **Key Figure Context:** Engineering target · forces on-device multi-microphone cleanup rather than cloud round-trips
- **Verified Source:** Five reference voice architectures and latency budget tables

### Teaching Bullets
- **Wearable Hearing & Earbuds:** Must run on-device under `10` thousandths of a second using multi-microphone direction cleanup — cloud round-trips break ear physics immediately.
- **Live Two-Way Voice Agents:** Pair `12.5`-snapshot-per-second audio cores with meaning-aware turn-taking and instant stop-on-interrupt flushing for sub-third-of-a-second replies.
- **Regulated Clinical & Pharmacy Lines:** Use hybrid audio-plus-text decoding with active medicine lists, separate critical-entity scoring, and few-minute consented speaker adapters.
- **Global & Bank Hotlines:** Combine stratified accent curation with narrowband-calibrated spoof checks and signed revocable speaker consent records.

### Speaker Notes
There is no single voice architecture that wins every job. If you put a cloud voice model inside a hearing aid, the network delay creates an unbearable double-voice echo against your own speech. If you put a pure end-to-end audio chatbot on a pharmacy prescription line without active drug-list control, rare medicine names suffer. Pick the layout that respects the hardest physical wall of your product.

---

## Slide 13: Where Speech Goes Next — Next Three to Five Years

- **Kicker:** FORWARD OUTLOOK · MARKET THESIS (`2026–2030`)
- **Subtitle:** Real budgets over the next five years move away from generic clean-room dictation toward polite live agents, wearable hearing, accessible care, and trusted telephony.
- **Key Figure Value:** 3–5 Yrs
- **Key Figure Label:** Forward outlook window where physical and fairness walls decide real-world adoption
- **Key Figure Context:** Explicitly marked Forward Outlook / Market Thesis — not a guaranteed forecast
- **Verified Source:** Forward technical and market thesis (`content/handcrafted/09-next-five-years-and-real-world-value.md`)

### Teaching Bullets
- Generic quiet-room transcription is rapidly becoming a low-margin commodity; buyers now pay for solving the exact failure modes that break daily operations.
- **Live Voice Agents:** Replacing rigid phone trees with sub-third-of-a-second meaning-aware turn-taking that handles ten-minute calls inside `6x` smaller memory budgets.
- **Everyday Hearing & Care:** Smart earbuds that isolate one restaurant talker in under `10` thousandths of a second, plus clinical tools that eliminate the `6.7x` atypical-voice gap.
- **Trusted Voice Infrastructure:** Real-time narrowband phone verification paired with signed, revocable speaker consent as standard enterprise plumbing.

### Speaker Notes
Looking ahead three to five years — and let me flag clearly that this slide is a forward-looking thesis, not a lab measurement — the value in speech technology is shifting sharply. Clean dictation is already solved and cheap. Real buyers are paying for the hard walls: polite live phone agents that never cut callers off, smart earbuds under ten thousandths of a second, clinical voice tools that work for every speaker, and phone-line consent checks that survive real telephone compression.

---

## Slide 14: Five Questions to Ask Before Trusting Any Voice System

- **Kicker:** PRACTICAL CHECKLIST · TEST THE WALLS, NOT THE AVERAGE
- **Subtitle:** Before shipping or buying any voice tool, demand five plain numbers — never settle for one clean-studio average.
- **Key Figure Value:** 5 Checks
- **Key Figure Label:** Critical names, false cutoffs, worst-group gap, accent floor, and phone-line drift
- **Key Figure Context:** All local experiments repeatable without special hardware · draft awaiting human meaning review
- **Verified Source:** Auralis OS evaluation checklist and Source Notes Appendix

### Teaching Bullets
- **Check 1 (Critical Words):** What is the error rate on rare medicine names, surnames, and numbers — separate from filler words?
- **Check 2 (Polite Timing):** What share of mid-sentence thinking pauses trigger false cutoffs, and how fast does the voice stop when interrupted?
- **Check 3 (Memory & Delay):** How many sound units per minute does a ten-minute call burn, and does ear or call delay stay inside its physical budget?
- **Check 4 (Fairness & Accents):** What is the worst-group error gap for older and atypical voices, and does data filtering keep a protected floor for regional accents?
- **Check 5 (Phone Safety & Consent):** What happens to fake-voice and real-caller error rates on a real compressed phone line, and can a speaker revoke voice consent in seconds?

### Speaker Notes
If you remember only one slide from today, take this five-question checklist back to your team. Next time someone shows you a voice demo with a shiny ninety-five percent accuracy headline, ask for these five numbers: critical-name error, mid-thought false cutoffs, per-minute memory load, worst-group speaker gap, and real phone-line drift. Those five questions turn voice engineering from guesswork into clear, verifiable physics. Thank you!
