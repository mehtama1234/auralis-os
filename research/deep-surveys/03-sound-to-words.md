# Why a 90%-Accurate Transcript Can Still Scramble a Medicine Name and Dose

> **Lecture 3 of 8** · **Theme ID:** `recognition-and-alignment` · **Fundamental Limit:** Missing physical information

## 1. The Everyday Puzzle

A clinic tests two dictation tools on the exact same 20-word doctor note. Both tools make 2 mistakes, so both earn the exact same 90% accuracy score.

Tool A drops two harmless pauses ("um" and "uh"). Tool B keeps every filler word but turns the drug name and dose into the wrong prescription. On a standard scorecard, both systems look tied. In a real hospital, one is safe and the other is dangerous.

Speech has no visible spaces between words. Your mouth blends neighboring sounds together, and your speed, accent, and hesitations change every time you repeat the exact same sentence.

**Why simple shortcuts fail:** Cutting audio at silent gaps and matching each chunk to a fixed dictionary breaks immediately on fast talk, blended endings, new names, and natural hesitations.

**The core move:** Score whole sequences of speech units together while staying flexible about where words start, how people pronounce them, and which rare words belong to the current topic.

**The hard tradeoff:** A smooth, polished transcript is easy to read, yet polishing can hide hesitations, overwrite rare names with common words, and mask real uncertainty.

---

## 2. Four Core Puzzles in Turning Sound Into Words

### Why Software Learns Sound Building Blocks Before Whole Words
*Subtheme: Learning reusable sound units*

Two foundational ideas bridge raw audio and written text:
- **Acoustic-to-token mapping:** Software never reads finished words straight off an air wave. It scores candidate sequences of small sound tokens against the audio and keeps track of plausible alternatives.
- **Learned speech units:** Grouping patterns inside huge pools of unlabeled audio builds reusable sound units before a recognizer ever learns a specific task.

**What researchers tested at INTERSPEECH 2025:**
- **[Benchmarking Speech Recognizers on Slurred Medical Speech](https://www.isca-archive.org/interspeech_2025/aboeitta25_interspeech.html):** Standard transcribers fail sharply when muscle conditions make speech slurred or slow. Researchers compared direct sound-to-text decoders, Whisper, and language-model-assisted decoders connected to acoustic features on dysarthric speech. Lower word-error scores still stay tied to those datasets and do not guarantee that meaningful pauses or speaker intent survived.
- **[HuBERT-VIC (Noise-Resilient Speech Recognition Study)](https://www.isca-archive.org/interspeech_2025/ahn25_interspeech.html):** Speech foundation models trained mostly on clean read audio drop sharply when real background noise enters. Researchers added statistical balance rules during pretraining so noisy and clean versions of the same speech stay aligned. Evidence stays bounded to LibriSpeech and synthetic noise datasets, not live street or office talk.
- **[Comparing Sound Tokens Across Speech, Music, and Everyday Audio](https://www.isca-archive.org/interspeech_2025/ashihara25_interspeech.html):** Do speech tokens behave differently from music or sound-effect tokens inside modern audio models? Testing up to 1,000 held-out clips per domain across HuBERT, EnCodec, and DAC, researchers measured how evenly and predictably each token set is used. The study maps how current tokens behave rather than picking one universal token design.
- **[Training on 5,000 Hours of Messy Classroom Transcripts](https://www.isca-archive.org/interspeech_2025/attia25_interspeech.html):** Perfectly edited transcripts are rare in noisy schools, while rough transcripts are plentiful. Researchers tested corrupted labels at 25% to 100% error rates—plus 5,235 hours of real classroom audio paired with just 17 hours of verified transcripts—showing broad messy data builds structure that tiny clean sets can correct. Systematic omissions and speaker bias from rough labels still remain a risk.

---

### Why One Word Sounds Different Across Accents, Ages, and Languages
*Subtheme: Allowing different realizations of words*

- **Pronunciation variation:** One written word can sound completely different across regions, age groups, and fast casual speech. A useful recognizer must allow multiple sound paths to reach the same word.

**What researchers tested at INTERSPEECH 2025:**
- **[Mixing Small Accent Adapters for Unknown Accents](https://www.isca-archive.org/interspeech_2025/bagat25_interspeech.html):** Retraining one giant recognizer for every accent wastes compute and breaks when the speaker's accent is unknown ahead of time. Researchers trained small accent-specific adapters inside Whisper and let a router blend them automatically on the L2-ARCTIC corpus, cutting word errors over single adapters and full retraining. Results stay tied to those read accents and leave spontaneous conversation open.
- **[CHSER: Fixing Child Speech Transcript Errors by Type](https://www.isca-archive.org/interspeech_2025/balajishankar25_interspeech.html):** Children mispronounce words and speak in shorter bursts, causing high transcription errors. Researchers built a large child-speech error-correction dataset so models can learn typical mistakes while letting teams inspect errors by category. Whether correction preserves clinically important speech patterns outside this dataset remains open.
- **[SardinianVoxes: Building a Multi-Variety Speech Dataset](https://www.isca-archive.org/interspeech_2025/carta25_interspeech.html):** Regional languages with internal dialects are often absent from mainstream speech tools. Researchers released a reproducible pipeline and roughly 170 hours of transcribed Sardinian speech labeled by local variety, benchmarking pretrained and fine-tuned recognizers. Coverage stays bounded to the collected varieties and still needs broader community testing.
- **[Modeling Hearing Loss Through Auditory-Nerve Patterns](https://www.isca-archive.org/interspeech_2025/cheema25_interspeech.html):** How does inner-ear nerve damage change which speech sounds a listener can tell apart? Researchers compared simulated auditory-nerve patterns against human phoneme recognition in listeners with hearing loss, finding a measurable link in their first study. Model assumptions keep this a research indicator rather than a validated clinical diagnosis.

---

### Why Timing, Pauses, and "Um" Carry Meaning You Cannot Delete
*Subtheme: Locating units in time*

Two timing tasks matter whenever word order alone is not enough:
- **Temporal alignment:** Pin every word or vowel to its exact start and end millisecond in the audio so researchers and tools can measure duration and pacing.
- **Disfluency and event preservation:** Keep pauses, false starts, filler words, laughter, and overlap whenever those events carry social or medical meaning.

**What researchers tested at INTERSPEECH 2025:**
- **[WhisperD: Keeping Filler Words in Dementia Speech](https://www.isca-archive.org/interspeech_2025/akinrintoyo25_interspeech.html):** Standard dictation tools erase "um" and "uh" to make text look neat, yet those exact hesitations help clinicians track memory changes. Researchers fine-tuned Whisper on 11.39 hours of dementia speech from DementiaBank and an internal set, scoring both word errors and filler-word detection. Small size, mumbled audio, and lack of clinical trials mean transcript scores alone do not establish diagnostic value.
- **[Checking Automatic Word-Boundary Tools on Young Children](https://www.isca-archive.org/interspeech_2025/cai25_interspeech.html):** Forced aligners mark vowel start and end times automatically, saving hundreds of hours on large child studies. Testing Australian-English children aged 4 to 11, researchers compared human-to-human agreement against automatic aligner marks and mapped where automatic cuts drift. The finding argues for careful human checks rather than trusting automatic cuts blindly.
- **[Controlling Syllable Counts Across Full Songs](https://www.isca-archive.org/interspeech_2025/chae25_interspeech.html):** Lyrics must match beat counts at the word, line, and verse level all at once. Training on roughly 340,000 filtered song samples (with 18,000 validation and 10,000 test songs), researchers controlled syllable counts across multiple levels of song structure. Hitting an exact syllable count still does not guarantee that a lyric sings naturally or feels musical.
- **[Semi-Automatic Transcription and Timing for Scottish Children](https://www.isca-archive.org/interspeech_2025/christodoulidou25_interspeech.html):** Field recordings of children speaking non-standard dialects break off-the-shelf alignment pipelines. Using recordings from 275 Scottish-English children, researchers fixed transcripts before alignment and adapted the acoustic model to child voices, then checked automatic vowel timings against manual marks. Transfer stays tied to this dialect, recording setup, and chosen vowel measures.

---

### Why Context Helps Recognize Rare Names — Until It Starts Guessing
*Subtheme: Using context without inventing words*

Four tools help a recognizer handle unfamiliar words without rewriting reality:
- **Long-context decoding:** Look at earlier and later words in a conversation to untangle sound-alike phrases or clipped endings.
- **Domain and context biasing:** Supply a contact list, drug formulary, or meeting glossary so rare expected words get a fair chance.
- **Speaker adaptation:** Adjust quickly to one person's speaking speed and pronunciation from a few seconds of audio.
- **Open-vocabulary recognition:** Handle brand-new names, technical terms, and mid-sentence language switches without being trapped inside a fixed word list.

**What researchers tested at INTERSPEECH 2025:**
- **[Adapting Audio-Text Models to New Acoustic Environments](https://www.isca-archive.org/interspeech_2025/acevedo25_interspeech.html):** Audio-text classifiers lose accuracy when moved into unfamiliar rooms or backgrounds. Researchers adapted the audio side using a small set of representative target-environment sounds, raising accuracy across backgrounds and noise levels. Claims stay tied to the tested sound classes and example sets.
- **[Spot and Merge: Catching Rare Words Inside Large Glossaries](https://www.isca-archive.org/interspeech_2025/agrawal25b_interspeech.html):** Passing a long list of rare names into a speech model normally slows it down and causes false triggers. Researchers added lightweight adapters plus a spot-and-merge step that spots glossary phrases inside cross-attention and blends them cleanly, cutting word error by 1.0 percentage point on LibriSpeech. Private internal datasets and multilingual transfer remain outside independent verification.
- **[Preventing Memory Loss When Updating Child Speech Models](https://www.isca-archive.org/interspeech_2025/ahadzi25_interspeech.html):** When a speech recognizer keeps learning from new batches of child audio over time, it often forgets earlier children's voices. Using a simulated online protocol on the MyST English child corpus with Whisper-small, protecting key weights cut relative word error by 5.21% and 4.36% compared with plain fine-tuning. The protocol stays simulated and does not provide a privacy guarantee.
- **[Fast Context Biasing During Greedy Speech Decoding](https://www.isca-archive.org/interspeech_2025/bataev25_interspeech.html):** Full beam search checks many word paths and catches rare terms, yet it runs slowly in live apps. Researchers ran parallel n-gram lookups on graphics hardware inside fast greedy decoding, closing more than 50% of the accuracy gap to beam search on out-of-domain audio without heavy slowdown. Real energy use and non-tested hardware remain open.

---

## 3. Hands-On Verification Lab (`labs/lab03_sound_to_words.py`)

**What we tested:** We scored two 20-word medical transcripts that each had exactly 2 word edits (10.0% word error rate) to test the **information** limit of headline accuracy scores.

**Measured takeaway:** Both transcripts score an identical 10.0% word error rate, yet critical-entity failure jumps from 0.0% on filler drops to 100.0% on drug-name and dose swaps.

| Test case | Total words | Word edits | Word error rate (%) | Critical-entity error (%) |
|---|---:|---:|---:|---:|
| Filler-only omissions | 20 | 2 | 10.0 | 0.0 |
| Drug name and dose errors | 20 | 2 | 10.0 | 100.0 |

**Why this matters:** Treating every word edit as equal hides catastrophic mistakes on names, numbers, and doses. Always measure critical-entity accuracy alongside overall word error.

---

## 4. Research Momentum (`data/arxiv-speech-velocity.json`)

- **Topic slice:** Speech recognition
- **Preprint counts (measured by query):** 2024 = **633**, 2025 = **592** (-6.5%), 2026 = **518** (-12.5%)
- **Boundary:** Preprint counts track research activity, not peer-reviewed acceptance or real-world product use.

---

## 5. Where Academia, Labs, and Products Pull Apart

### Multilingual Speech-to-Text Foundation Models
- **Problem:** Building a separate recognizer from scratch for every language and industry costs too much time and data.
- **Academia:** Papers focus on adapting large pretrained encoders to narrow domains, rare names, and under-served accents.
- **Industrial labs (Google Research, NVIDIA NeMo, OpenAI):** Labs release massive speech models trained on millions of hours of audio.
- **Products (AssemblyAI, Deepgram, Hugging Face):** Commercial speech-to-text services and open leaderboards treat standard clean English transcription as a baseline commodity.
- **The gap:** Public benchmark leaderboards look nearly finished, yet real phone calls still stumble on proper nouns, account numbers, and heavy noise.
- **Open limits:** Large encoder-decoder recognizers can still invent whole phrases during long silent pauses.

### Language-Model-Coupled Recognition and Context Biasing
- **Problem:** Pure sound recognizers regularly misspell rare product names, drug names, and company jargon.
- **Academia:** Papers connect speech encoders to text language models with prompt-based word hints.
- **Industrial labs (Alibaba Qwen):** Multimodal models such as Qwen2.5-Omni transcribe speech while following text instructions.
- **Products (AssemblyAI, Deepgram):** Enterprise speech services provide live keyword prompting and custom entity formatting.
- **The gap:** Language-model transcribers fix jargon well, yet they cost far more per hour of audio than lean streaming recognizers.
- **Open limits:** A prompted language model can quietly rewrite a speaker's messy grammar instead of keeping exact verbatim words.

### Low-Delay Streaming and On-Device Recognition
- **Problem:** Batch recognizers wait until the whole clip ends, adding seconds of awkward lag to live captions and voice agents.
- **Academia:** Papers refine streaming encoders and duration-aware decoders to cut delay.
- **Industrial labs (NVIDIA NeMo, OpenAI):** NVIDIA Parakeet-TDT and Whisper turbo models speed up decoding on short audio chunks.
- **Products (Deepgram, Silero Team, Useful Sensors):** Moonshine, Silero voice detectors, and live cloud services aim for under 300 milliseconds of delay.
- **The gap:** Research papers often report offline speed ratios, while real voice products care about how fast the first stable word appears.
- **Open limits:** Short lookahead windows still drop accuracy on fast, mumbled, or heavily accented speech.

---

## 6. Verified Local Source Files Cited
- `reports/blogs/03-from-sound-to-words-and-structured-speech.md`
- `data/speech-first-principles-taxonomy.json`
- `data/speech-subtheme-syntheses.json`
- `data/speech-trends.json`
- `data/arxiv-speech-velocity.json`
- `data/exports/lab-verification-results.json`
