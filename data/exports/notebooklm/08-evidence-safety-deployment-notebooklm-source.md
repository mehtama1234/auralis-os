# speech-conferences-2026 — Why can a voice lock pass a clean lab test and still let fakes through on a phone call?

# Deep Survey 8/8: Evidence, practical systems, and consequences

> **Theme ID:** `evaluation-deployment-and-consequence` · **INTERSPEECH 2025 placements:** 155 (59 D3 full-paper) · **Primary local essay:** `reports/blogs/08-evidence-practical-systems-and-consequences.md`

## 1. First-Principles Problem & Tradeoff

- **Core question:** What does a result establish, under what conditions, and who is affected when the system leaves the paper?
- **Ordinary problem:** Speech systems are used through microphones, networks, interfaces, policies, and people; a benchmark number is only one observation of that whole chain.
- **Failed shortcut:** Reporting one average score on one dataset encourages the reader to treat a proxy as universal ability and ignores latency, failure recovery, privacy, and misuse.
- **Recurring move:** Align the evaluation with the real target, expose subgroup and condition variation, account for the full system boundary, and preserve an audit trail from evidence to claim.
- **Core tradeoff:** Broader evaluation costs time and data, but narrow evidence can create false confidence exactly where speech systems affect access, identity, or safety.

## 2. Subthemes, Concepts & Named INTERSPEECH 2025 Paper Case Studies

| Subtheme | IS25 Reviewed | D3 Full-Paper | D2 Abstract | Mapped Concepts |
|---|---:|---:|---:|---|
| **Connecting scores to human goals** (`metric-and-human-targets`) | 40 | 19 | 21 | Word error versus understanding, Quality and naturalness, Calibration and selective use |
| **Changing speakers, rooms, and conditions** (`robustness-and-shift`) | 15 | 7 | 8 | Distribution shift, End-to-end recovery |
| **Meeting time, memory, and hardware limits** (`deployment-cost`) | 29 | 11 | 18 | Latency and resource budget |
| **Protecting voice and resisting misuse** (`privacy-and-security`) | 60 | 19 | 41 | Voice privacy, Spoofing and synthetic voice misuse |
| **Keeping claims inspectable and contestable** (`auditability-and-accountability`) | 11 | 3 | 8 | Auditability and contestability |

### Subtheme: Connecting scores to human goals (40 IS25 papers: 19 D3, 21 D2)

**Concepts (sub-subthemes) & boundaries:**
- **Word error versus understanding:** A transcript edit distance counts substitutions, insertions, and deletions, but a small count is not automatically successful task understanding.
- **Quality and naturalness:** Listening ratings, preference tests, and signal measures estimate different aspects of whether generated or enhanced speech is acceptable.
- **Calibration and selective use:** A system should know when its uncertainty is high enough to defer, ask, or show alternatives rather than making every output look certain.

**Named INTERSPEECH 2025 paper case studies (verified local records):**
- **[Optimizing CLAP Reward with LLM Feedback for Semantically Aligned and Diverse Automated Audio Captioning](https://www.isca-archive.org/interspeech_2025/ahn25b_interspeech.html)** (`D3`): Combine CLAP similarity with repetition penalties, clipping, and LLM feedback during reward optimization. *Measured/tested:* To address this, reinforcement learning (RL) techniques have been adopted to directly optimize evaluation metrics, but these methods often suffer from word repetition and contextual distortion. *Where it stops:* The result depends on caption datasets, evaluator prompts, and reward weighting; human agreement and out-of-domain audio remain open.
- **[SMARTMOS: Modeling Subjective Audio Quality Evaluation for Real-Time Applications](https://www.isca-archive.org/interspeech_2025/balasubramanian25_interspeech.html)** (`D3`): Learn a model of subjective quality from listening-test ratings and design it for fast prediction in the intended real-time setting. *Measured/tested:* Evaluating audio quality is a crucial task, with subjective listening tests being the gold standard. *Where it stops:* Human ratings, test conditions, and audio distortions define the target; a predictor can reproduce annotator bias and fail on unseen codecs or populations. No independent reproduction was performed.
- **[Intelligibility Prediction for Time-Modified Speech Signals Using Spectro-Temporal Modulation Features](https://www.isca-archive.org/interspeech_2025/bashir25_interspeech.html)** (`D3`): Align clean and time-modified speech with selected spectro-temporal modulation features, then feed the alignment into existing reference-based intelligibility predictors. *Measured/tested:* Using these methods, we compare the output scores of the RB-SIPA with listening test scores and show better correlation results using the STM features as compared to MFCCs. *Where it stops:* The listening datasets, degradation types, chosen modulation channels, and reference availability bound the claim; correlation is not a complete model of listener experience.
- **[Benchmarking and Confidence Evaluation of LALMs For Temporal Reasoning](https://www.isca-archive.org/interspeech_2025/bhattacharya25b_interspeech.html)** (`D3`): Build the TREA temporal-reasoning dataset, benchmark audio language models against people, and measure uncertainty through invariance to semantically identical perturbations. *Measured/tested:* In this quest, large audio language models (LALMs) have to be evaluated on reasoning related tasks which are different from traditional classification or generation tasks. *Where it stops:* The dataset, perturbations, models, human comparison, and temporal tasks bound conclusions; invariance is one operational uncertainty test, not a complete account of confidence.

### Subtheme: Changing speakers, rooms, and conditions (15 IS25 papers: 7 D3, 8 D2)

**Concepts (sub-subthemes) & boundaries:**
- **Distribution shift:** Performance changes when speakers, microphones, rooms, languages, topics, or noise differ from training and test conditions.
- **End-to-end recovery:** Handle uncertainty through confirmation, correction, fallback, and logging so one recognition error does not become an irreversible action.

**Named INTERSPEECH 2025 paper case studies (verified local records):**
- **[Evaluating ASR Robustness to Spontaneous Speech Errors: A Study of WhisperX Using a Speech Error Database](https://www.isca-archive.org/interspeech_2025/alderete25_interspeech.html)** (`D3`): Use annotated SFUSED speech errors to stratify WhisperX performance by error type and word position. *Measured/tested:* The Simon Fraser University Speech Error Database (SFUSED) is a public data collection developed for linguistic and psycholinguistic research. *Where it stops:* Database, annotations, WhisperX, language, and task design limit generalization.
- **[Defending Speech-enabled LLMs Against Adversarial Jailbreak Threats](https://www.isca-archive.org/interspeech_2025/alexos25_interspeech.html)** (`D3`): Train with synthesized harmful and benign speech queries and test against strong white-box attacks across two model sizes and data configurations. *Measured/tested:* We experiment with different training data configurations, and evaluate the methods on strong white-box adversarial attacks. *Where it stops:* The two models, synthesized data, attack family, safety measure, and training recipe bound the result; robustness to unseen speakers, attacks, languages, and real-world misuse remains open.
- **[Pushing the Limits of End-to-End Diarization](https://www.isca-archive.org/interspeech_2025/broughton25_interspeech.html)** (`D3`): Use one end-to-end non-autoregressive model and scale pretraining across systematically represented eight-speaker mixtures. *Measured/tested:* In this paper, we present state-of-the-art diarization error rates (DERs) on multiple publicly available datasets, including AliMeeting-far, AliMeeting-near, AMI-Mix, AMI-SDM, DIHARD III, and MagicData RAMC. *Where it stops:* The simulations, corpora, speaker counts, and model speed define the boundary; spontaneous conditions beyond these meetings remain open.
- **[Multi-Channel Sequence-to-Sequence Neural Diarization: Experimental Results for The MISP 2025 Challenge](https://www.isca-archive.org/interspeech_2025/cheng25b_interspeech.html)** (`D3`): Generate initial predictions with sequence-to-sequence neural diarization, then refine them with multi-channel audio in MC-S2SND for the MISP challenge. *Measured/tested:* The final system achieves a diarization error rate (DER) of 8.09% on the evaluation set of the competition database, ranking first place in the speaker diarization task of the MISP 2025 Challenge. *Where it stops:* Challenge data, channel layout, scoring convention, enrollment assumptions, and test conditions bound generalization; rank and DER do not guarantee usable transcripts in every meeting.

### Subtheme: Meeting time, memory, and hardware limits (29 IS25 papers: 11 D3, 18 D2)

**Concepts (sub-subthemes) & boundaries:**
- **Latency and resource budget:** A system must meet timing, memory, energy, bandwidth, and hardware limits while preserving the property users need.

**Named INTERSPEECH 2025 paper case studies (verified local records):**
- **[NanoCodec: Towards High-Quality Ultra Fast Speech LLM Inference](https://www.isca-archive.org/interspeech_2025/casanova25_interspeech.html)** (`D3`): Ablate frame rate, bitrate, and causality, then design NanoCodec around a low-rate operating point and compare reconstruction quality. *Measured/tested:* NanoCodec outperforms related works across various bitrate ranges, establishing a new benchmark for low-latency and efficient Speech LLM training and inference. *Where it stops:* Audio domain, codec training data, perceptual metric, hardware, and causality setting bound transfer; codec quality is not end-to-end speech generation quality.
- **[Breaking Resource Barriers in Speech Emotion Recognition via Data Distillation](https://www.isca-archive.org/interspeech_2025/chang25d_interspeech.html)** (`D3`): Distill the original emotional speech into a smaller synthesized dataset and test whether models trained on it retain emotion-recognition performance. *Measured/tested:* Speech emotion recognition (SER) plays a crucial role in human-computer interaction. *Where it stops:* The distillation procedure, emotion labels, source corpora, privacy threat model, model initialization, and UAR evaluation bound the claim; smaller data is not automatically private or representative.
- **[PruneSLU: Efficient On-device Spoken Language Understanding through Vocabulary and Structural Pruning](https://www.isca-archive.org/interspeech_2025/do25_interspeech.html)** (`D3`): Prune task-irrelevant vocabulary first, prune layers structurally, then refine with distillation and contrastive losses. *Measured/tested:* Experiments on the STOP and SLURP datasets demonstrate that PruneSLU compresses a 39M model to 15M while retaining 98\% of its original performance, outperforming previous compression techniques. *Where it stops:* STOP/SLURP domains, Whisper initialization, five seeds, and author-reported comparisons bound the result; energy and open-world commands are not tested.
- **[GTA: Towards Generative Text-To-Audio Retrieval via Multi-Scale Tokenizer](https://www.isca-archive.org/interspeech_2025/fang25c_interspeech.html)** (`D3`): Use a multi-scale tokenizer and generative retrieval architecture with explicit resource tradeoffs. *Measured/tested:* Currently, mainstream approaches primarily employ a dual-tower architecture, independently encoding text and audio while performing similarity score matching. *Where it stops:* Audio, prompts, token rates, metrics, hardware, and generation budget bound transfer.

### Subtheme: Protecting voice and resisting misuse (60 IS25 papers: 19 D3, 41 D2)

**Concepts (sub-subthemes) & boundaries:**
- **Voice privacy:** Speech recordings reveal content and may reveal identity, health, location, emotion, or group membership, so collection and storage are part of the technical problem.
- **Spoofing and synthetic voice misuse:** A system must distinguish authorized speech from replayed or generated audio when identity or access depends on it.

**Named INTERSPEECH 2025 paper case studies (verified local records):**
- **[Collecting, Curating, and Annotating Good Quality Speech deepfake dataset for Famous Figures: Process and Challenges](https://www.isca-archive.org/interspeech_2025/ali25_interspeech.html)** (`D3`): Build a documented pipeline for high-quality bona-fide data, transcription-based segmentation, and several synthesis regimes, then measure naturalness and confusion. *Measured/tested:* The resulting dataset comprises bonafide and synthetic speech samples from ten public figures, demonstrating superior quality with a NISQA-TTS naturalness score of 3.69 and the highest human misclassification rate of 61.9%. *Where it stops:* The ten figures, synthesis systems, listeners, and dataset protocol bound the result; new generators and adversarially chosen public speech remain open.
- **[ATMM-SAGA: Alternating Training for Multi-Module with Score-Aware Gated Attention SASV system](https://www.isca-archive.org/interspeech_2025/asali25_interspeech.html)** (`D3`): Alternate training of speaker and anti-spoofing modules and use score-aware gated attention to combine their evidence. *Measured/tested:* The objective of automatic speaker verification (ASV) systems is to determine whether a given test speech utterance corresponds to a claimed enrolled speaker. *Where it stops:* Thresholds and spoof types determine operating behavior; benchmark attacks do not exhaust unseen synthesis or replay conditions. No independent reproduction was performed.
- **[WavShape: Information-Theoretic Speech Representation Learning for Fair and Privacy-Aware Audio Processing](https://www.isca-archive.org/interspeech_2025/baser25_interspeech.html)** (`D3`): Optimize mutual information in two directions: reduce dependence between the public embedding and sensitive labels while retaining dependence with task labels and the original speech representation. *Measured/tested:* Experimental results on three known datasets show that WavShape reduces MI between embeddings and sensitive attributes by up to 81% while retaining 97% of task-relevant information. *Where it stops:* Mutual-information estimation depends on the estimator, labels, datasets, and chosen sensitive attributes; unmeasured attributes or powerful attackers may still recover information. The figures are author-reported, and no independent privacy attack or reproduction was performed.
- **[PhonemeFake: Redefining Deepfake Realism with Language-Driven Segmental Manipulation and Adaptive Bilevel Detection](https://www.isca-archive.org/interspeech_2025/baser25b_interspeech.html)** (`D3`): Use language reasoning to choose critical phoneme segments for manipulation, then detect those regions with an adaptive two-level model. *Measured/tested:* However, our study reveals that existing DF datasets fail to deceive human perception, unlike real DF attacks that influence public discourse. *Where it stops:* These are author-reported results tied to attack construction, datasets, detector thresholds, and the chosen language reasoning; unseen generators and adversarial adaptation remain open.

### Subtheme: Keeping claims inspectable and contestable (11 IS25 papers: 3 D3, 8 D2)

**Concepts (sub-subthemes) & boundaries:**
- **Auditability and contestability:** Keep enough provenance, uncertainty, and correction path for a person to understand and challenge a consequential speech-derived decision.

**Named INTERSPEECH 2025 paper case studies (verified local records):**
- **[Hear Me Out: Interactive evaluation and bias discovery platform for speech-to-speech conversational AI](https://www.isca-archive.org/interspeech_2025/bokkahallisatish25_interspeech.html)** (`D3`): Build an interactive platform that converts the same user prompt into alternative voices, shows paired model responses, and combines direct inspection with automated speech, sentiment, quality, pitch, and semantic-consistency measures. *Measured/tested:* ‘Hear Me Out’ evaluates their ability to preserve crucial vocal cues, enabling users to explore how variations in speaker characteristics and paralinguistic features influence AI responses. *Where it stops:* The work is a platform/demo, not a powered user study or population-level fairness audit; its automated metrics and selected voice profiles constrain what can be observed. The authors explicitly call for larger studies and additional bias metrics, and no independent reproduction was performed.
- **[FaiST: A Benchmark Dataset for Fairness in Speech Technology](https://www.isca-archive.org/interspeech_2025/jahan25_interspeech.html)** (`D3`): Create a benchmark that measures fairness across speech-technology tasks and demographic or linguistic conditions with explicit group-level evidence. *Measured/tested:* To help combat this problem, we are introducing FaiST (Fairness in Speech Technology), a novel speech dataset from American English speakers of various racial, ethnic, and national origin groups. *Where it stops:* Group definitions, labels, sample balance, tasks, metrics, and consent bound the conclusions; benchmark parity is not proof of social fairness.
- **[A Comprehensive Real-World Assessment of Audio Watermarking Algorithms: Will They Survive Neural Codecs?](https://www.isca-archive.org/interspeech_2025/ozer25_interspeech.html)** (`D3`): Evaluate audio-watermarking algorithms under a broad real-world transformation suite, including neural codecs, and compare detectability and audio quality. *Measured/tested:* We present the Robust Audio Watermarking Benchmark (RAW-Bench) to foster the evaluation of deep learning-based audio watermarking algorithms, establishing a standardized benchmark and allowing systematic comparisons. *Where it stops:* Algorithms, codec versions, payloads, thresholds, and attack suite bound the result; survival in tested codecs is not universal tamper resistance.

## 3. Zero-GPU Lab Verification (`labs/lab08_evidence_safety_deployment.py`)

- **Experiment:** Spoof-detection EER and threshold drift under phone-codec shift (2,000 trials)
- **Fundamental limit tested:** `incentive_or_proxy_gap`
- **Measured takeaway:** Clean EER is 1.15% at threshold 0.01; under phone-codec shift, false-accept rate jumps to 4.6% and false-reject rate to 8.3%.

| condition | threshold | far_pct | frr_pct | eer_or_avg_pct |
|---|---|---|---|---|
| Clean calibration set | 0.01 | 1.2 | 1.1 | 1.15 |
| Phone-codec score shift (same threshold) | 0.01 | 4.6 | 8.3 | 6.45 |

## 4. Longitudinal arXiv Preprint Velocity (`data/arxiv-speech-velocity.json`)

- **Query slice:** Audio deepfake, watermarking, and safety
- **Counts (`eess.AS` + `cs.SD`):** 2024 = **62**, 2025 = **100** (+61.3%), 2026 = **157** (+57.0%)
- **Evidence boundary:** Preprint volume measures research activity by query, not peer-reviewed acceptance or production adoption.

## 5. Cross-Arena Trends (Academia · Industrial Labs · Production)

### Sub-300 ms voice-agent latency and cost engineering (`production-standard` · `accelerating`)
- **Bottleneck solved:** Slow replies make voice agents feel broken, while GPU audio models burn margin per minute.
- **Academia:** ICASSP titles heavily target pruning, quantization, and small on-device models.
- **Industrial labs (Hexgrad / Open Community, OpenAI, Useful Sensors):** Labs ship distilled checkpoints like Whisper turbo, Kokoro-82M, and Moonshine for fast inference.
- **Production (Artificial Analysis, Daily, LiveKit):** Voice stacks co-locate WebRTC, streaming STT, small LLMs, and fast TTS to cut turn lag.
- **Academia vs. industry gap:** Papers count FLOPs and model size, while teams optimize end-to-end turn latency and cost per minute.
- **Open limits:** Network jitter and LLM first-token lag often dominate total voice delay.

### Audio deepfake detection, watermarking, and voice consent (`open-weights` · `accelerating`)
- **Bottleneck solved:** Realistic voice cloning threatens phone banking, fraud checks, and performer rights.
- **Academia:** INTERSPEECH and ASVspoof 5 test detectors against unseen voice cloners and phone codecs.
- **Industrial labs (Google DeepMind, Meta FAIR):** Meta AudioSeal and Google SynthID embed localized watermarks directly into generated audio.
- **Production (ElevenLabs):** Commercial voice platforms require speaker verification and consent checks before cloning voices.
- **Academia vs. industry gap:** Passive detectors break on new generators, pushing industry toward proactive watermarks and consent.
- **Open limits:** Heavy compression, re-recording over speakers, and open-weight cloners bypass watermarks.

### Real-world conversational benchmarks beyond WER and MOS (`lab-prototype` · `emerging`)
- **Bottleneck solved:** Word error rate and MOS miss barge-in timing, entity errors, and real caller frustration.
- **Academia:** INTERSPEECH and SLT papers propose task-level, fairness, and human-preference speech evaluations.
- **Industrial labs (Alibaba Qwen, Kyutai):** Labs add dialogue-consistency and safety suites for audio LLMs alongside classic WER.
- **Production (Artificial Analysis, Hugging Face):** Open ASR Leaderboards and Artificial Analysis Arenas track quality, speed, and price together.
- **Academia vs. industry gap:** No shared public benchmark yet scores multi-turn telephony agents with tools and interruptions.
- **Open limits:** Human listening tests are costly, while LLM-as-a-judge scores drift across accents.

## 6. Verified Local Source Files Cited
- `reports/blogs/08-evidence-practical-systems-and-consequences.md`
- `data/speech-first-principles-taxonomy.json`
- `data/speech-subtheme-syntheses.json`
- `data/speech-trends.json`
- `data/arxiv-speech-velocity.json`
- `data/exports/lab-verification-results.json`

---

# Why can a voice lock pass a clean lab test and still let fakes through on a phone call?

> **Status:** `draft_awaiting_meaning_review` · `claims_allowed: false` · **Everyday words:** score, test, lock, shift, harm

## Layer 1 — Everyday Puzzle & Plain Answer
**Puzzle:** Why can a voice lock pass a clean lab test with flying colors and still let fakes through on a real phone call?

A lab score only tests one calm room and one fixed setting. Phone lines squeeze and bend the audio, shifting every score away from the lock's cutoff. Trusting one clean test hides real harm. If real phone calls sounded identical to clean studio recordings and attackers never changed tools, one clean test would predict live safety.

## 5-Rung Why-Ladder (Fundamental Limit: `incentive_or_proxy_gap`)
1. **What changed:** Evaluation shifts from one offline average to task-aligned metrics and codec-shift tests. Teams also add audio watermarks and audit trails.
2. **Why it helps:** Testing under real channel shift catches calibration breaks early. Tying scores to human harm exposes proxy gaming before callers are affected.
3. **Why that matters:** A single lab score is only a proxy for real-world usefulness. When teams optimize the proxy alone, real callers hit uncalibrated thresholds, slow hardware, and voice-cloning abuse.
4. **Simple picture:** Imagine judging a car only by its top speed on a flat track. That one number misses whether the brakes work in rain or whether the trunk fits groceries.
5. **What would disprove it:** Deploy a clean-lab threshold onto compressed phone lines. If false-accept and false-reject rates stay unchanged, the proxy gap is disproved.

## Layer 2 — Familiar Example, Break Point & Transfer Check
- **Familiar situation:** A smoke alarm tested only with a match in a still hallway: the test score looks great, yet kitchen steam and hallway drafts make it fail in daily life.
- **Where the analogy breaks:** Kitchen steam is accidental, whereas voice-cloning attackers actively adapt to beat passive detectors, pushing real systems toward watermarks and consent checks.
- **Boundary / counterexample:** Watermarks can be weakened by heavy re-recording over loudspeakers, and open-weight cloners bypass platform consent gates.
- **Transfer puzzle:** A bank's voice-spoof lock achieves 1.9% equal error on clean studio clips at threshold 0.01. Deployed on compressed phone calls with the same threshold, false accepts jump to 7.6% and false rejects to 8.4%. What failed, and how should the bank respond? *Predict what breaks and name the missing first-principles guard.*
  - *Strong answer:* Identifies score-distribution shift under phone compression (proxy gap between clean lab and live channel) and recommends in-domain recalibration, channel-shift stress tests, and multi-factor fallback rather than trusting clean EER.
  - *Common misconception:* Assumes 1.9% lab error guarantees 1.9% error on live phone lines.

## Layer 3 — Technical Names & Provenance
- **Technical names:** **Equal Error Rate (EER) & calibration drift** (The cutoff where false accepts equal false rejects, which breaks when phone lines shift the scores.), **Proxy gap** (The distance between a single clean benchmark score and real human harm or usefulness.), **Proactive audio watermarking & audit trail** (Marking synthetic speech at creation and pinning every claim to inspectable evidence.)
- **Source:** `research/deep-surveys/08-evidence-safety-deployment.md` (SHA-256: `10b261d8609de071…`)
- **What proof does not establish:** Pinned to Essay 8 (reports/blogs/08-evidence-practical-systems-and-consequences.md, 155 INTERSPEECH 2025 placements) and Lab Exp 8 (spoof EER under codec shift).
