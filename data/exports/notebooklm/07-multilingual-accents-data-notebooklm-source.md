# speech-conferences-2026 — Why can self-training make a speech tool worse for regional accents while average scores rise?

# Deep Survey 7/8: Many languages, accents, and unequal evidence

> **Theme ID:** `languages-accents-and-resources` · **INTERSPEECH 2025 placements:** 149 (59 D3 full-paper) · **Primary local essay:** `reports/blogs/07-many-languages-accents-and-unequal-evidence.md`

## 1. First-Principles Problem & Tradeoff

- **Core question:** How can speech technology serve people whose language or variety has little labeled data or little institutional support?
- **Ordinary problem:** Languages differ in sounds, writing systems, grammar, prosody, code-switching, and social meaning; data and tools are distributed unevenly.
- **Failed shortcut:** Scaling an English-centered recipe or translating labels assumes that all languages expose the same units, data, and errors.
- **Recurring move:** Share useful structure across languages while preserving language-specific distinctions, measuring who benefits, and making uncertainty visible where evidence is thin.
- **Core tradeoff:** Transfer can import pronunciation or cultural assumptions, and aggregate multilingual scores can hide severe failures in a small language or community.

## 2. Subthemes, Concepts & Named INTERSPEECH 2025 Paper Case Studies

| Subtheme | IS25 Reviewed | D3 Full-Paper | D2 Abstract | Mapped Concepts |
|---|---:|---:|---:|---|
| **Sharing structure across languages** (`crosslingual-structure`) | 34 | 19 | 15 | Cross-lingual transfer, Language and variety identification, Code-switching |
| **Learning from sparse labels** (`low-resource-learning`) | 28 | 10 | 18 | Self-training, Few-shot adaptation |
| **Making missing speech evidence** (`data-creation`) | 40 | 10 | 30 | Speech data collection |
| **Respecting variation and local meaning** (`accent-dialect-and-cultural-meaning`) | 47 | 20 | 27 | Accent robustness, Dialect and variety, Cultural meaning |

### Subtheme: Sharing structure across languages (34 IS25 papers: 19 D3, 15 D2)

**Concepts (sub-subthemes) & boundaries:**
- **Cross-lingual transfer:** Reuse representations or training signals from one language to improve another when their speech structure overlaps.
- **Language and variety identification:** Determine which language or variety is being spoken so the appropriate recognizer or interaction policy can be selected.
- **Code-switching:** Handle a speaker moving between languages within an utterance, including pronunciation, grammar, and word-boundary changes.

**Named INTERSPEECH 2025 paper case studies (verified local records):**
- **[SpokenNativQA: Multilingual Everyday Spoken Queries for LLMs](https://www.isca-archive.org/interspeech_2025/alam25_interspeech.html)** (`D3`): Build a culturally aligned multilingual spoken QA dataset and evaluate the ASR-plus-LLM chain on naturally spoken questions and answers. *Measured/tested:* However, benchmarking their capabilities with multilingual spoken queries remains largely unexplored. *Where it stops:* Language coverage, annotation, question domains, ASR errors, and answer scoring bound the result; a benchmark does not establish equal usefulness across all represented communities.
- **[TalTech Systems for the Interspeech 2025 ML-SUPERB 2.0 Challenge](https://www.isca-archive.org/interspeech_2025/alumae25_interspeech.html)** (`D3`): Use hybrid language identification, multilingual and language-specific models, and targeted decoding resources. *Measured/tested:* The ML-SUPERB 2.0 development and dialect-development sets evaluate language-identification accuracy and character error rate across the challenge languages, dialects, and accents. Uniform interpolation of the embedding and generative LID models is compared with each component; the reported… *Where it stops:* Challenge data, language mix, averaging, and tuning limit all-multilingual claims.
- **[A Study of Speech Embedding Similarities Between Australian Aboriginal and High-Resource Languages](https://www.isca-archive.org/interspeech_2025/ambikairajah25_interspeech.html)** (`D3`): Compare speech embeddings across Aboriginal and high-resource languages and inspect what kinds of similarity and transfer the representation actually supports. *Measured/tested:* Our results reveal that aboriginal languages are most frequently identified as Māori, suggesting phonetic or structural similarities, while showing significant differences from globally dominant languages. *Where it stops:* Similarity is not a language description or a guarantee of recognition transfer; data quantity, speaker coverage, and community context limit interpretation. No independent reproduction was performed.
- **[From Context to Code-switching: Examining the Interplay of Language Proficiency and Multilingualism in Speech](https://www.isca-archive.org/interspeech_2025/bhattacharya25_interspeech.html)** (`D3`): Model code-switching quantity, dominant language, and switching strategy together with speaker background variables such as parental language, schooling language, and self-reported ability. *Measured/tested:* To answer this question, we examine the Bangor Miami corpus of spontaneous Spanish-English speech and analyze the linguistic and demographic profiles of its speakers alongside features of their conversational language production. *Where it stops:* The analysis is observational, focused on Spanish-English Bangor Miami speakers and available self-reports; background variables may be correlated and do not establish why a speaker switched. Findings do not generalize automatically to other language pairs, communities, or tasks; no independent…

### Subtheme: Learning from sparse labels (28 IS25 papers: 10 D3, 18 D2)

**Concepts (sub-subthemes) & boundaries:**
- **Self-training:** Use a model's predictions on unlabeled speech as additional training signals, ideally filtering or weighting uncertain labels.
- **Few-shot adaptation:** Adjust a model to a language, speaker, or domain from a small number of examples rather than retraining from scratch.

**Named INTERSPEECH 2025 paper case studies (verified local records):**
- **[AfriHuBERT: A self-supervised speech representation model for African languages](https://www.isca-archive.org/interspeech_2025/alabi25_interspeech.html)** (`D3`): Continue pretraining a compact HuBERT-style model on a much wider set of African-language audio, then test whether the shared representation transfers to downstream tasks. *Measured/tested:* We evaluate AfriHuBERT on two key speech tasks, Spoken Language Identification (SLID) and Automatic Speech Recognition (ASR), using the FLEURS benchmark. *Where it stops:* Language coverage does not mean equal data quality or equal downstream performance; the languages, hours, speaker balance, and task results determine the practical reach. No independent reproduction was performed.
- **[Evaluating Large Language Models in Data Generation for Low-Resource Scenarios: A Case Study on Question Answering](https://www.isca-archive.org/interspeech_2025/arisoy25_interspeech.html)** (`D3`): Use large-language-model-generated question-answer data and test its value separately on text QA, spoken QA, and Turkish spoken QA. *Measured/tested:* Large Language Models (LLMs) are powerful tools for generating synthetic data, offering a promising solution to data scarcity in low-resource scenarios. *Where it stops:* Prompting, filtering, language, synthetic distribution, and evaluation splits limit transfer; synthetic gains do not establish factual or linguistic quality everywhere.
- **[Better Semi-supervised Learning for Multi-domain ASR Through Incremental Retraining and Data Filtering](https://www.isca-archive.org/interspeech_2025/carofilis25_interspeech.html)** (`D3`): Incrementally combine in-domain labels with related-domain data, then filter pseudo-labels using multi-model consensus or named-entity recognition. *Measured/tested:* We propose an incremental semi-supervised learning pipeline that first integrates a small in-domain labeled set and an auxiliary dataset from a closely related domain, achieving a relative improvement of 4% over no auxiliary data. *Where it stops:* The gains are bounded to the two English corpora, model ensemble, filtering thresholds, and author-reported WER; other domains and languages remain unresolved.
- **[MSDA: Combining Pseudo-labeling and Self-Supervision for Unsupervised Domain Adaptation in ASR](https://www.isca-archive.org/interspeech_2025/damianos25_interspeech.html)** (`D3`): Cascade self-supervised representation adaptation with pseudo-label training so each stage prepares the next. *Measured/tested:* MSDA is evaluated for six source-to-target Greek domain transfers using target-domain WER, comparing supervised source fine-tuning, continual pretraining, M2DS2, Meta pseudo-labeling, CASTLE, and MSDA. The corpora include 72-hour Logotypografia, 12-hour Common Voice, 99-hour HParl, and weakly… *Where it stops:* The languages, pseudo-label quality, source models, and domain shifts bound the claim; robustness to severely wrong pseudo-labels remains open.

### Subtheme: Making missing speech evidence (40 IS25 papers: 10 D3, 30 D2)

**Concepts (sub-subthemes) & boundaries:**
- **Speech data collection:** Design recording prompts, speakers, transcription, and consent so newly collected data covers the intended community and task.

**Named INTERSPEECH 2025 paper case studies (verified local records):**
- **[Nosey: Open-Source Hardware for Acoustic Nasalance](https://www.isca-archive.org/interspeech_2025/dewhurst25_interspeech.html)** (`D3`): Build open hardware whose microphone, baffle, and analog path can be changed, then compare raw scores and phonological contrasts against a commercial device. *Measured/tested:* We also review ways of customizing the hardware to facilitate testing, such as comparison of microphones and different construction materials. *Where it stops:* The tested speakers, microphones, baffle geometry, placement, and phonological materials bound the comparison; raw-score offsets and cross-signal bleed prevent treating Nosey and commercial values as directly interchangeable.
- **[Transcribing Oral History Recordings Using the Transcription Portal](https://www.isca-archive.org/interspeech_2025/draxler25_interspeech.html)** (`D3`): Put recognition, human correction, and export into one preconfigured web workflow designed around the user's task rather than the model's internals. *Measured/tested:* The Transcription Portal workflow is demonstrated on four 1976 Italian oral-history interviews with five Ravensbrück survivors and approximately 18 hours of speech digitized at 96 kHz/24-bit. Evaluation is a bounded transcription-workflow demonstration comparing ASR-generated SRT material with… *Where it stops:* The demonstration corpus, user effort, ASR model, correction time, and export format bound the result; a convenient workflow does not establish transcription accuracy without an error audit or independent user study.
- **[The NaijaVoices Dataset: Cultivating Large-Scale, High-Quality, Culturally-Rich Speech Data for African Languages](https://www.isca-archive.org/interspeech_2025/emezue25_interspeech.html)** (`D3`): Collect a large, culturally grounded speech-text corpus and test whether it improves several ASR families. *Measured/tested:* The development of high-performing, robust, and reliable speech technologies depends on large, high-quality datasets. *Where it stops:* The corpus languages, collection process, transcription policy, and model choices bound the result; coverage of other African languages and deployment conditions remains open.
- **[Speech LLMs in Low-Resource Scenarios: Data Volume Requirements and the Impact of Pretraining on High-Resource Languages](https://www.isca-archive.org/interspeech_2025/fong25_interspeech.html)** (`D3`): Pretrain the small bridge between a speech encoder and language model on high-resource languages, then reuse it and measure how much low-resource data is still needed. *Measured/tested:* Using multilingual LLMs (EuroLLM, Salamandra) with whisper-large-v3-turbo, we evaluate performance on several public benchmarks, providing insights for future research on optimizing Speech LLMs for low-resource languages and multilinguality. *Where it stops:* Language choice, data cleanliness, projector, LLM, benchmark split, and WER bound the claim; transfer from high-resource languages does not establish equal performance or cultural adequacy.

### Subtheme: Respecting variation and local meaning (47 IS25 papers: 20 D3, 27 D2)

**Concepts (sub-subthemes) & boundaries:**
- **Accent robustness:** Maintain intended-word accuracy across pronunciation patterns that differ from the training majority.
- **Dialect and variety:** Treat grammar, vocabulary, pronunciation, and discourse conventions of a variety as part of the language, not merely deviations from a standard.
- **Cultural meaning:** Interpret politeness, indirectness, emotion, and conversational norms within the community that uses them.

**Named INTERSPEECH 2025 paper case studies (verified local records):**
- **[Voice Conversion Improves Cross-Domain Robustness  for Spoken Arabic Dialect Identification](https://www.isca-archive.org/interspeech_2025/abdullah25_interspeech.html)** (`D3`): Use voice conversion as augmentation to reduce speaker bias, then evaluate on a newly collected real-world cross-domain set. *Measured/tested:* Evaluated on a newly collected real-world test set spanning four different domains, our approach yields consistent improvements of up to +34.1% in accuracy across domains. *Where it stops:* The result is specific to Arabic dialect identification and the released artifacts require separate access and execution checks.
- **[Is it all about race?: A Cross-examination of /s/ in a Multilingual (Nigerian) Context](https://www.isca-archive.org/interspeech_2025/amoniyan25_interspeech.html)** (`D3`): Cross-examine /s/ production in a multilingual Nigerian context using linguistic and social context. *Measured/tested:* The analysis uses 4,056 /s/ tokens from 42 Nigerian English speakers across Hausa, Igbo, and Yoruba groups. CoG, duration, skewness, and zero-crossing measures are analyzed with mixed-effects regressions using gender, birth year, segment duration, speaker, and phonological environment; reported… *Where it stops:* Community, language, sampling, annotation, and interpretation bound transfer.
- **[LID Models are Actually Accent Classifiers: Implications and Solutions for LID on Accented Speech](https://www.isca-archive.org/interspeech_2025/bafna25_interspeech.html)** (`D3`): Add phoneme-sequence or discretized-unit views and test the shortcut by permuting short speech chunks. *Measured/tested:* Prior research indicates that LID model performance significantly declines on accented speech; however, the specific causes, extent, and characterization of these errors remain under-explored. *Where it stops:* Datasets, accent categories, chunking, and aggregation define the result; it diagnoses a shortcut but does not prove cultural neutrality or universal transfer.
- **[Accent Normalization Using Self-Supervised Discrete Tokens with Non-Parallel Data](https://www.isca-archive.org/interspeech_2025/bai25_interspeech.html)** (`D3`): Use self-supervised discrete tokens, nonparallel conversion, flow matching, and explicit duration preservation. *Measured/tested:* Accent normalization is evaluated on seven accents from L2-ARCTIC/ARCTIC, with four speakers per accent, 50 validation and 80 held-out test sentences, and one unseen speaker per accent. WER, speaker-embedding cosine similarity, MUSHRA naturalness/accentedness, and best-worst speaker similarity are… *Where it stops:* Accent definitions, targets, subjective judgments, and nonparallel training bound the claim; native-like is not universally better.

## 3. Zero-GPU Lab Verification (`labs/lab07_multilingual_accents_data.py`)

- **Experiment:** Self-training confidence threshold vs. regional-accent retention (1,000 clips)
- **Fundamental limit tested:** `sample_support`
- **Measured takeaway:** Raising the filter from 0.50 to 0.90 lifts label accuracy to 98.7% but cuts regional-accent share from 28.7% to 2.6%.

| confidence_threshold | clips_kept | label_accuracy_pct | regional_accent_share_pct |
|---|---|---|---|
| 0.5 | 980 | 85.2 | 28.7 |
| 0.75 | 720 | 91.7 | 12.6 |
| 0.9 | 227 | 98.7 | 2.6 |

## 4. Longitudinal arXiv Preprint Velocity (`data/arxiv-speech-velocity.json`)

- **Query slice:** Multilingual, accents, and low-resource
- **Counts (`eess.AS` + `cs.SD`):** 2024 = **91**, 2025 = **96** (+5.5%), 2026 = **95** (-1.0%)
- **Evidence boundary:** Preprint volume measures research activity by query, not peer-reviewed acceptance or production adoption.

## 5. Cross-Arena Trends (Academia · Industrial Labs · Production)

### Code-switching and accented speech adaptation (`production-standard` · `accelerating`)
- **Bottleneck solved:** Bilingual speakers switch languages mid-sentence, breaking single-language recognizers.
- **Academia:** INTERSPEECH papers test language-aware adapters and accent-balanced training sets.
- **Industrial labs (Google Research, Meta FAIR, OpenAI):** Large multilingual models like Whisper, USM, and MMS improve broad coverage but lag on dialects.
- **Production (Deepgram, Krisp, Speechmatics):** Enterprise APIs and call-center tools ship code-switching ASR and live accent conversion.
- **Academia vs. industry gap:** Benchmarks split languages cleanly, while real global support calls mix languages constantly.
- **Open limits:** Regional dialects still see much higher error rates than prestige accents.

### Synthetic speech and self-training for sparse languages (`open-weights` · `accelerating`)
- **Bottleneck solved:** Thousands of languages lack labeled audio, blocking supervised model training.
- **Academia:** INTERSPEECH papers use pseudo-labeling and TTS synthesis to expand low-resource ASR sets.
- **Industrial labs (Meta FAIR):** Meta MMS scales self-supervised speech models past 1,000 languages with aligned read text.
- **Production (Mozilla Foundation):** Community corpora like Common Voice pair with synthetic audio to bootstrap regional products.
- **Academia vs. industry gap:** Synthetic speech boosts read-text scores, yet spontaneous local conversation still breaks.
- **Open limits:** Over-filtering pseudo-labels drops rare speakers and widens bias.

### Direct and voice-preserving speech translation (`open-weights` · `accelerating`)
- **Bottleneck solved:** Translating speech through text drops speaker identity, timing, and emotion.
- **Academia:** Papers build direct speech-to-speech translation models that keep prosody and voice timbre.
- **Industrial labs (Alibaba Qwen, Meta FAIR):** Meta's <code>SeamlessM4T</code> and multimodal audio LLMs unify translation across dozens of languages.
- **Production (ElevenLabs):** Dubbing and live-meeting platforms ship voice-cloned translation for media and global teams.
- **Academia vs. industry gap:** Live dubbing must trade word-order accuracy for low delay, causing awkward pauses.
- **Open limits:** Translation quality drops sharply outside top high-resource language pairs.

## 6. Verified Local Source Files Cited
- `reports/blogs/07-many-languages-accents-and-unequal-evidence.md`
- `data/speech-first-principles-taxonomy.json`
- `data/speech-subtheme-syntheses.json`
- `data/speech-trends.json`
- `data/arxiv-speech-velocity.json`
- `data/exports/lab-verification-results.json`

---

# Why can self-training make a speech tool worse for regional accents while average scores rise?

> **Status:** `draft_awaiting_meaning_review` · `claims_allowed: false` · **Everyday words:** accent, filter, keep, drop, fair

## Layer 1 — Everyday Puzzle & Plain Answer
**Puzzle:** Why can automatic self-training make a speech tool worse for regional accents even while its average accuracy goes up?

To avoid bad guesses, self-training drops clips the model feels unsure about. Because the model is already less sure on regional accents, a strict filter drops those voices first. The next round trains mostly on standard voices and becomes less fair. If the starting model were equally confident and accurate on every accent, a strict filter would keep every group evenly.

## 5-Rung Why-Ladder (Fundamental Limit: `sample_support`)
1. **What changed:** Multilingual pipelines pair cross-language sharing with accent-aware data checks. They stop copying English recipes or blindly filtering unlabeled clips.
2. **Why it helps:** Checking which accents survive data filtering prevents self-training loops from throwing away regional voices and amplifying majority-accent bias.
3. **Why that matters:** Labeled audio is heavily concentrated in a few prestige varieties. When sparse languages rely on self-training, strict confidence filters starve rare accents of training samples.
4. **Simple picture:** Imagine a teacher who only grades homework that looks neat and familiar. Soon the class's example binder contains only one handwriting style, and everyone else gets left behind.
5. **What would disprove it:** Raise a self-training filter from 0.50 to 0.90. If regional and standard accents survive at equal rates, filtering does not shrink support.

## Layer 2 — Familiar Example, Break Point & Transfer Check
- **Familiar situation:** A music radio station that only replays songs listeners already recognize: the skip rate drops, yet local bands get pushed off the air completely.
- **Where the analogy breaks:** Radio taste is subjective, whereas speech recognition needs accurate ground-truth transcripts—so lowering the filter too far genuinely lets noisy wrong labels poison training.
- **Boundary / counterexample:** Lowering confidence filters too far lets noisy wrong transcripts poison training, while high filters erase minority accents.
- **Transfer puzzle:** A team expands a sparse-language recognizer using 1,000 unlabeled clips (70% capital-city accent, 30% rural accent). Setting a 0.90 confidence filter raises label accuracy to 95%, but rural clips drop to 12% of kept data. What should the team change? *Predict what breaks and name the missing first-principles guard.*
  - *Strong answer:* Identifies the precision-vs-coverage trade-off and proposes accent-stratified thresholds, targeted human labeling for rural clips, or uncertainty-aware sampling so rural sample support does not collapse.
  - *Common misconception:* Keeps the 0.90 filter because 95% label accuracy looks cleaner overall.

## Layer 3 — Technical Names & Provenance
- **Technical names:** **Pseudo-label confidence filtering** (A strict filter that drops unfamiliar accents first and keeps standard voices.), **Code-switching** (Switching languages mid-sentence so single-language tools drop words and become less fair.), **Cross-lingual transfer** (Sharing sound patterns across languages to keep rare accents fair when data is thin.)
- **Source:** `research/deep-surveys/07-multilingual-accents-data.md` (SHA-256: `6b93d1eb854772b1…`)
- **What proof does not establish:** Pinned to Essay 7 (reports/blogs/07-many-languages-accents-and-unequal-evidence.md, 149 INTERSPEECH 2025 placements) and Lab Exp 7 (pseudo-label filter bias).
