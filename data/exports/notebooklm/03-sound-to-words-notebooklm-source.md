# speech-conferences-2026 — Why can a speech tool spell normal sentences fine yet botch a rare drug name?

# Deep Survey 3/8: From sound to words and structured speech

> **Theme ID:** `recognition-and-alignment` · **INTERSPEECH 2025 placements:** 142 (55 D3 full-paper) · **Primary local essay:** `reports/blogs/03-from-sound-to-words-and-structured-speech.md`

## 1. First-Principles Problem & Tradeoff

- **Core question:** How does a system turn a continuous acoustic stream into the words, boundaries, and disfluencies a user meant?
- **Ordinary problem:** Speech has no visible spaces between words, and pronunciation, speed, accent, noise, and hesitation vary even when the intended sentence is the same.
- **Failed shortcut:** Matching each sound to a fixed dictionary pronunciation or treating the utterance as already segmented fails on coarticulation, new words, and disfluency.
- **Recurring move:** Infer a sequence of linguistic units while allowing uncertainty about boundaries, pronunciation, context, and what should be preserved.
- **Core tradeoff:** A fluent transcript can be easier to read but less faithful to what was said, including omissions, hesitation, or uncertainty.

## 2. Subthemes, Concepts & Named INTERSPEECH 2025 Paper Case Studies

| Subtheme | IS25 Reviewed | D3 Full-Paper | D2 Abstract | Mapped Concepts |
|---|---:|---:|---:|---|
| **Learning reusable sound units** (`acoustic-unit-learning`) | 46 | 14 | 32 | Acoustic-to-token mapping, Learned speech units |
| **Allowing different realizations of words** (`pronunciation-and-variation`) | 16 | 5 | 11 | Pronunciation variation |
| **Locating units in time** (`boundaries-and-alignment`) | 37 | 13 | 24 | Temporal alignment, Disfluency and event preservation |
| **Using context without inventing words** (`context-and-open-vocabulary`) | 43 | 23 | 20 | Long-context decoding, Domain and context biasing, Speaker adaptation, Open-vocabulary recognition |

### Subtheme: Learning reusable sound units (46 IS25 papers: 14 D3, 32 D2)

**Concepts (sub-subthemes) & boundaries:**
- **Acoustic-to-token mapping:** The system scores candidate symbol sequences against the observed sound and chooses or represents alternatives rather than reading words directly from samples.
- **Learned speech units:** Predicting or grouping parts of unlabeled audio can provide reusable units before a task-specific word recognizer is trained.

**Named INTERSPEECH 2025 paper case studies (verified local records):**
- **[Bridging ASR and LLMs for Dysarthric Speech Recognition: Benchmarking Self-Supervised and Generative Approaches](https://www.isca-archive.org/interspeech_2025/aboeitta25_interspeech.html)** (`D3`): Benchmark CTC, Whisper, and LLM-enhanced decoders, including bridge networks and a Q-Former that connects Whisper acoustic features to Vicuna for context-aware decoding. *Measured/tested:* This study systematically benchmarks these models with different decoding strategies, including CTC, seq2seq, and LLM-enhanced decoding (BART, GPT-2, Vicuna). *Where it stops:* Dataset splits, severity labels, model scale, decoding prompts, and WER limit the claim; lower WER does not prove faithful preservation of disfluencies or speaker intent.
- **[HuBERT-VIC: Improving Noise-Robust Automatic Speech Recognition of Speech Foundation Model via Variance-Invariance-Covariance Regularization](https://www.isca-archive.org/interspeech_2025/ahn25_interspeech.html)** (`D3`): Add variance, invariance, and covariance constraints during HuBERT pretraining. *Measured/tested:* Noise robustness in speech foundation models (SFMs) has been a critical challenge, as most models are primarily trained on clean data and experience performance degradation when the models are exposed to noisy speech. *Where it stops:* MUSAN, SNR choices, HuBERT, and LibriSpeech bound the result; real conversational noise is not established.
- **[Analysis of Semantic and Acoustic Token Variability Across Speech, Music, and Audio Domains](https://www.isca-archive.org/interspeech_2025/ashihara25_interspeech.html)** (`D3`): Compare acoustic codec tokens and semantic speech tokens across domains using rank-frequency distributions, perplexity, and token usage patterns. *Measured/tested:* Using up to 1,000 held-out samples per speech, music, and sound domain, the study compares semantic and acoustic token distributions from HuBERT, EnCodec, and DAC. It evaluates rank-frequency/power-law behavior, N-gram language-model perplexity, normalized cross-entropy predictability, and… *Where it stops:* The analysis supports representation observations, not a universal optimal token design or downstream task improvement.
- **[From Weak Labels to Strong Results: Utilizing 5,000 Hours of Noisy Classroom Transcripts with Minimal Accurate Data](https://www.isca-archive.org/interspeech_2025/attia25_interspeech.html)** (`D3`): Pretrain on weak transcripts, then fine-tune on accurate data so broad coverage supplies structure and gold data corrects its errors. *Measured/tested:* Synthetic corruption experiments fine-tune Robust-wav2vec2 with deletion, misspelling, sound-alike, repetition, and timestamp corruption at 25/50/75/100% mixed with clean transcripts, then fine-tune with 10 minutes of precise data. A real-world NCTE classroom case uses 5,235 hours, 17 gold… *Where it stops:* Classroom domain, weak-label generation, gold-data size, transcript quality, and WER protocol bound the result; weak supervision can still reproduce systematic omissions or speaker bias.

### Subtheme: Allowing different realizations of words (16 IS25 papers: 5 D3, 11 D2)

**Concepts (sub-subthemes) & boundaries:**
- **Pronunciation variation:** The same word can have reductions, substitutions, or accent-specific realizations, so recognition must allow more than one acoustic path.

**Named INTERSPEECH 2025 paper case studies (verified local records):**
- **[Mixture of LoRA Experts for Low-Resourced Multi-Accent Automatic Speech Recognition](https://www.isca-archive.org/interspeech_2025/bagat25_interspeech.html)** (`D3`): Keep several small accent-specific adapters and let the system combine them, with or without knowing the accent. *Measured/tested:* Our experiments, conducted using Whisper on the L2-ARCTIC corpus, demonstrate significant improvements in Word Error Rate compared to regular LoRA and full fine-tuning when the accent is unknown. *Where it stops:* The result is tied to L2-ARCTIC, its accent set, Whisper, and routing assumptions; spontaneous speech and accents outside the corpus remain open.
- **[CHSER: A Dataset and Case Study on Generative Speech Error Correction for Child ASR](https://www.isca-archive.org/interspeech_2025/balajishankar25_interspeech.html)** (`D3`): Create a large hypothesis-to-reference dataset for children and learn a generative correction model whose errors can be inspected by type. *Measured/tested:* Automatic Speech Recognition (ASR) systems struggle with child speech due to its distinct acoustic and linguistic variability and limited availability of child speech datasets, leading to high transcription error rates. *Where it stops:* The corpus, languages, ASR hypotheses, and correction model bound the result; preserving clinically meaningful disfluencies outside these settings remains open.
- **[SardinianVoxes: A Speech Recognition Dataset for the Sardinian Languages](https://www.isca-archive.org/interspeech_2025/carta25_interspeech.html)** (`D3`): Build a reproducible audio-text corpus with explicit variety annotation and evaluate both pretrained and fine-tuned recognizers across varieties. *Measured/tested:* First, we present the design and implementation of a reproducible pipeline that led to the preparation of SardinianVoxes, an audio-text dataset comprising approximately 170 hours of transcribed speech, carefully annotated to reflect the internal linguistic diversity of Sardinian. *Where it stops:* The reported resource, varieties, transcription quality, and benchmark models bound the claim; future collection and independent use are still needed.
- **[Using Neurogram Similarity Index Measure (NSIM) to Model Hearing Loss and Cochlear Neural Degeneration](https://www.isca-archive.org/interspeech_2025/cheema25_interspeech.html)** (`D3`): Compare modeled auditory-nerve neurograms with a Neurogram Similarity Index and relate the measure to phoneme recognition and simulated cochlear neural degeneration. *Measured/tested:* Specifically study 1, shows that NSIM can be used to map performance of individuals with hearing loss on phoneme recognition task with reasonable accuracy. *Where it stops:* Auditory-periphery model, task, simulations, participant data, and mapping assumptions bound clinical interpretation; a candidate biomarker is not a validated diagnosis.

### Subtheme: Locating units in time (37 IS25 papers: 13 D3, 24 D2)

**Concepts (sub-subthemes) & boundaries:**
- **Temporal alignment:** Align an audio timeline with words, phones, or labels so duration and position can be measured rather than treating the utterance as an unordered bag.
- **Disfluency and event preservation:** Represent pauses, repetitions, repairs, laughter, and overlap when those events are part of the communication or the clinical signal.

**Named INTERSPEECH 2025 paper case studies (verified local records):**
- **[WhisperD: Dementia Speech Recognition and Filler Word Detection with Whisper](https://www.isca-archive.org/interspeech_2025/akinrintoyo25_interspeech.html)** (`D3`): Fine-tune Whisper on DementiaBank and an in-house dataset, explicitly evaluating filler inclusion and F1 as well as WER. *Measured/tested:* In this work, we fine-tune Whisper with the open-source dementia speech dataset (DementiaBank) and our in-house dataset to improve its word error rate (WER). *Where it stops:* The dataset is 11.39 hours, some audio is mumbled or unintelligible, and diagnostic or clinical benefit is not established by ASR scores alone.
- **[ASR-based segmentation for the analysis of larger child-speech datasets: Performance evaluation on vowels from Australian-English speaking children aged 4 to 11 years](https://www.isca-archive.org/interspeech_2025/cai25_interspeech.html)** (`D3`): Compare human-human reliability with manual-versus-Montreal-Forced-Aligner boundaries across child ages and inspect systematic discrepancies. *Measured/tested:* Annotation of segment boundaries in child speech presents a persistent challenge, particularly with large-scale datasets. *Where it stops:* The evidence is tied to the tested vowels, ages, language variety, and annotators; it supports semi-automatic caution rather than universal aligner failure.
- **[Song Form-aware Full-Song Text-to-Lyrics Generation with Multi-Level Granularity Syllable Count Control](https://www.isca-archive.org/interspeech_2025/chae25_interspeech.html)** (`D3`): Generate complete lyrics conditioned on text and song form while controlling syllable counts at word, phrase, line, and paragraph levels. *Measured/tested:* Song-form-aware lyric generation is evaluated on approximately 340K training, 18K validation, and 10K evaluation samples from Genius Song Lyrics after toxicity filtering. Perplexity, syllable-count deviation, syllable-count error rate, and BERT-S similarity are compared across full, paragraph,… *Where it stops:* Text prompts, song forms, syllable-count rules, dataset construction, and evaluation criteria bound the claim; syllable fit is not the same as singability, musicality, or authorship.
- **[A semi-automatic pipeline for transcribing and segmenting child speech](https://www.isca-archive.org/interspeech_2025/christodoulidou25_interspeech.html)** (`D3`): Correct the transcript before forced alignment and adapt the acoustic model toward child speech, then compare automatic measurements with manual annotations. *Measured/tested:* This study evaluates both automated transcription (WhisperX) and forced alignment (MFA) in developing a semi-automated pipeline for obtaining acoustic vowel measures from field recordings from 275 children speaking a non-standard, English dialect, Scottish English. *Where it stops:* The 275-child Scottish-English field corpus, manual reference quality, recording conditions, and selected vowel measures bound transfer; alignment quality is not a complete child-speech recognizer evaluation.

### Subtheme: Using context without inventing words (43 IS25 papers: 23 D3, 20 D2)

**Concepts (sub-subthemes) & boundaries:**
- **Long-context decoding:** Use words and turns before and after a sound to resolve locally ambiguous acoustics, such as homophones or clipped endings.
- **Domain and context biasing:** Use the meeting topic, contact list, or application vocabulary to raise plausible rare words without changing the audio itself.
- **Speaker adaptation:** Adjust the acoustic or decoding assumptions to a talker's voice, speaking rate, or pronunciation using a small amount of evidence.
- **Open-vocabulary recognition:** Handle names, code-switching, jargon, and newly encountered words without requiring a fixed closed list.

**Named INTERSPEECH 2025 paper case studies (verified local records):**
- **[Domain Adaptation Method and Modality Gap Impact in Audio-Text Models for Prototypical Sound Classification](https://www.isca-archive.org/interspeech_2025/acevedo25_interspeech.html)** (`D3`): Adapt the audio side using representative target-domain sound examples and test transfer across environments. *Measured/tested:* Our domain adaptation technique enhances accuracy across various backgrounds and SNR conditions. *Where it stops:* Sound set, target examples, class construction, and reported accuracy limit open-world claims.
- **[Spot and Merge: A Hybrid Context Biasing Approach for Rare Word and Out of Vocabulary Recognition](https://www.isca-archive.org/interspeech_2025/agrawal25b_interspeech.html)** (`D3`): Use LoRA adaptation and a spot-and-merge method that detects bias phrases in cross-attention and merges them with ASR output. *Measured/tested:* Unlike existing methods, our approach maintains strong performance even with larger biasing lists, achieving a 1.0% absolute word error rate (WER) reduction on LibriSpeech. *Where it stops:* The in-house data are not independently available in this atlas, and future multilingual/low-resource extension remains open.
- **[Continuous Learning for Children's ASR: Overcoming Catastrophic Forgetting with Elastic Weight Consolidation and Synaptic Intelligence](https://www.isca-archive.org/interspeech_2025/ahadzi25_interspeech.html)** (`D3`): Protect parameters important for earlier batches with EWC or SI, and compare online checkpoint-selection policies. *Measured/tested:* Using a custom protocol on the MyST corpus, tailored to the online learning setting, we achieve relative word error rate (WER) reductions of 5.21 % with EWC and 4.36 % with SI, compared to the fine-tuning baseline. *Where it stops:* The protocol is simulated from MyST, uses English child speech and Whisper-small, and treats parameter importance as a proxy rather than a privacy guarantee.
- **[NGPU-LM: GPU-Accelerated N-Gram Language Model for Context-Biasing in Greedy ASR Decoding](https://www.isca-archive.org/interspeech_2025/bataev25_interspeech.html)** (`D3`): Represent n-gram transitions for parallel GPU lookup and inject their scores into greedy decoding for CTC, transducer, and attention models. *Measured/tested:* The proposed approach can eliminate more than 50% of the accuracy gap between greedy and beam search for out-of-domain scenarios while avoiding significant slowdown caused by beam search. *Where it stops:* The results depend on tested ASR architectures, domains, GPU implementation, and author-reported measurements; deployment energy and other hardware remain open.

## 3. Zero-GPU Lab Verification (`labs/lab03_sound_to_words.py`)

- **Experiment:** Identical 10% WER with 0% vs. 100% critical-entity failure
- **Fundamental limit tested:** `information`
- **Measured takeaway:** Both transcripts score 10.0% WER (2 edits in 20 words), yet critical-entity error jumps from 0.0% to 100.0%.

| case | ref_words | word_edits | wer_pct | critical_entity_error_pct |
|---|---|---|---|---|
| Filler-only omissions | 20 | 2 | 10.0 | 0.0 |
| Drug name and dose errors | 20 | 2 | 10.0 | 100.0 |

## 4. Longitudinal arXiv Preprint Velocity (`data/arxiv-speech-velocity.json`)

- **Query slice:** Speech recognition (ASR)
- **Counts (`eess.AS` + `cs.SD`):** 2024 = **633**, 2025 = **592** (-6.5%), 2026 = **518** (-12.5%)
- **Evidence boundary:** Preprint volume measures research activity by query, not peer-reviewed acceptance or production adoption.

## 5. Cross-Arena Trends (Academia · Industrial Labs · Production)

### Multilingual ASR foundation models (`commoditized` · `maturing`)
- **Bottleneck solved:** Training a separate speech recognizer for each language and domain does not scale.
- **Academia:** INTERSPEECH papers adapt large pretrained encoders to narrow domains, names, and rare words.
- **Industrial labs (Google Research, NVIDIA NeMo, OpenAI):** OpenAI, NVIDIA, and Google ship large pretrained models trained on millions of hours.
- **Production (AssemblyAI, Deepgram, Hugging Face):** Commercial STT APIs and open leaderboards treat base English transcription as near-commodity.
- **Academia vs. industry gap:** Public WER leaderboards look solved, yet proper nouns, numbers, and noisy calls still fail.
- **Open limits:** Encoder-decoder ASR models still hallucinate text during long silences.

### LLM-coupled speech recognition and context biasing (`open-weights` · `accelerating`)
- **Bottleneck solved:** Acoustic recognizers miss rare product names, jargon, and speaker-specific vocabulary.
- **Academia:** INTERSPEECH and ICASSP papers plug speech encoders into text LLMs with prompt-based biasing.
- **Industrial labs (Alibaba Qwen):** Multimodal models like Qwen2.5-Omni transcribe speech while following text instructions.
- **Production (AssemblyAI, Deepgram):** Enterprise STT APIs offer live keyterm prompting and custom entity formatting.
- **Academia vs. industry gap:** LLM transcribers fix jargon well, yet they cost far more per hour than transducer models.
- **Open limits:** Prompted LLMs can rewrite what was said instead of transcribing verbatim.

### Low-latency streaming and on-device ASR (`production-standard` · `accelerating`)
- **Bottleneck solved:** Batch models wait for a full clip, adding seconds of lag to live captions and agents.
- **Academia:** Papers refine token-and-duration transducers and cache-aware streaming encoders for low delay.
- **Industrial labs (NVIDIA NeMo, OpenAI):** NVIDIA Parakeet-TDT and Whisper turbo variants cut decode time on short chunks.
- **Production (Deepgram, Silero Team, Useful Sensors):** Moonshine, Silero VAD, and streaming APIs target sub-300 ms live transcription on edge and cloud.
- **Academia vs. industry gap:** Papers report offline RTF, while voice agents care about time to first stable word.
- **Open limits:** Tight lookahead budgets still hurt accuracy on fast, mumbled speech.

## 6. Verified Local Source Files Cited
- `reports/blogs/03-from-sound-to-words-and-structured-speech.md`
- `data/speech-first-principles-taxonomy.json`
- `data/speech-subtheme-syntheses.json`
- `data/speech-trends.json`
- `data/arxiv-speech-velocity.json`
- `data/exports/lab-verification-results.json`

---

# Why can a speech tool spell normal sentences fine yet botch a rare drug name?

> **Status:** `draft_awaiting_meaning_review` · `claims_allowed: false` · **Everyday words:** word, space, blend, guess, name

## Layer 1 — Everyday Puzzle & Plain Answer
**Puzzle:** Why can a speech tool spell everyday sentences fine yet botch a rare person's name or drug dose?

Spoken words have no spaces and blend into each other. To untangle them, the tool leans on common word patterns. That smart guess helps normal sentences, yet it can overwrite a rare name with a familiar word. If speakers paused clearly after every word and only used a tiny fixed word list, context guessing would barely be needed.

## 5-Rung Why-Ladder (Fundamental Limit: `information`)
1. **What changed:** Recognizers infer word sequences jointly over learned sound units and context. They allow soft boundaries instead of rigid dictionary cuts.
2. **Why it helps:** Soft boundaries handle blended sounds, fast speech, and new names. They avoid snapping every mumbled clip to a wrong dictionary entry.
3. **Why that matters:** Spoken words have no spaces between them, and neighboring sounds physically reshape each other. Rigid cut-and-match rules break on everyday talk.
4. **Simple picture:** Imagine reading cursive handwriting with no spaces between words. You read whole strokes and sentence flow together instead of chopping each letter with scissors first.
5. **What would disprove it:** Cut speech at fixed silence gaps and match a static dictionary. If that matches joint decoding on conversation, soft alignment is unneeded.

## Layer 2 — Familiar Example, Break Point & Transfer Check
- **Familiar situation:** Autocorrect on a phone keyboard: it fixes messy typing fast, yet it constantly turns your friend's unusual last name into an ordinary dictionary word.
- **Where the analogy breaks:** Typing gives discrete keystrokes with spaces, whereas speech has no gaps between words and carries timing, hesitation, and accent inside one continuous wave.
- **Boundary / counterexample:** Strong context biasing helps rare names yet can overwrite an unusual spoken phrase with a more common expectation.
- **Transfer puzzle:** Two medical dictation tools both score 10% word error on a clinic test. Tool A drops 'um' and 'uh'; Tool B swaps drug names and doses. Why does word error fail to separate them? *Predict what breaks and name the missing first-principles guard.*
  - *Strong answer:* Explains that word error counts every edit equally, so harmless filler drops and dangerous drug-name swaps produce the exact same 10% score.
  - *Common misconception:* Treats both tools as equally safe because their headline word error score is identical.

## Layer 3 — Technical Names & Provenance
- **Technical names:** **Coarticulation & alignment** (Neighboring sounds blending together with no visible spaces between words.), **Context biasing** (Giving the tool a list of rare names so it stops overwriting them with common words.), **Word Error Rate (WER) vs. entity error** (Counting all word edits equally versus checking whether critical names and numbers survived.)
- **Source:** `research/deep-surveys/03-sound-to-words.md` (SHA-256: `8695099308db9ef5…`)
- **What proof does not establish:** Pinned to Essay 3 (reports/blogs/03-from-sound-to-words-and-structured-speech.md, 142 INTERSPEECH 2025 placements) and Lab Exp 3 (Levenshtein WER vs. entity error).
