# Why a Voice Lock That Passes Clean Lab Tests Still Fails on Phone Calls

> **Plain takeaway:** A clean studio score only tests one calm setting. Phone compression, hardware limits, and active voice-cloning attacks break thresholds tuned in the lab.

## Start with the baseline

Fant's speech-chain model (pages 3–4) reminds us that every compact measurement keeps some facts and drops others. A single benchmark score is an observation under fixed rules, not a guarantee of live safety.

The common shortcut is shipping a voice system whenever one offline average improves. On compressed phone lines, a voice lock with 1.9% clean-lab error can jump to 7.6% false accepts and 8.4% false rejects at the same cutoff.

The recurring research move is tying metrics to real caller harm, recalibrating thresholds under phone compression, and adding audio watermarks with inspectable records. The tradeoff is ongoing work: attackers adapt to passive detectors, so safety requires active testing and clear consent controls.

## Plain-language dictionary

These technical terms appear in the paper records below. Each one is explained in everyday words first:

- **Fant's speech chain:** Tracing speech step by step from the speaker's throat and mouth, through the air and microphone, to a listener or software tool.
- **D2 record:** Checked against the official published abstract (covers the problem and stated method, not full-paper tables).
- **D3 record:** Checked against the official full published paper text (covers the authors' reported method and tests; not an independent reproduction).
- **ASR (Automatic Speech Recognition):** Software that turns spoken audio into written words.
- **TTS (Text-to-Speech):** Software that turns written text into spoken audio.
- **Speaker embedding:** A short list of numbers that summarizes the sound traits of one person's voice.
- **Self-supervised learning:** Training a model using patterns inside unlabeled recordings so fewer hand-written transcripts are needed.
- **Voice activity detection (VAD):** Deciding whether a short slice of audio contains speech or silence.
- **Word error rate (WER):** Word substitutions, insertions, and deletions divided by the total reference words.
- **Equal error rate (EER):** The cutoff where a voice lock's false-accept rate equals its false-reject rate.
- **Interaural:** Between the left and right ears, such as tiny timing or loudness gaps used to sense direction.
- **MRI:** Magnetic resonance imaging, used to view tongue and throat motion without surgery.
- **EEG:** Electroencephalography, measuring electrical brain signals at the scalp.
- **MFCC:** A compact numerical summary of a sound slice's broad frequency shape.
- **F0 (fundamental frequency):** The rate at which the vocal folds vibrate, heard mainly as voice pitch.

## Connecting scores to human goals

**What sets this apart.** A metric is a proxy and must be tied to the human or engineering property it represents.

**Why the shortcut breaks.** Relying only on word error versus understanding, but that shortcut misses the boundary: A word metric can miss critical entity errors and can penalize harmless orthographic or dialect differences.

**What the reviewed papers do.** Across this subtheme, papers make word error versus understanding, quality and naturalness, calibration and selective use explicit instead of treating audio as one flat variable. One concrete example from the reviewed papers: Combine CLAP similarity with repetition penalties, clipping, and LLM feedback during reward optimization.

### Key ideas in plain words

**Word error versus understanding.** A transcript edit distance counts substitutions, insertions, and deletions, but a small count is not automatically successful task understanding.
*Boundary:* A word metric can miss critical entity errors and can penalize harmless orthographic or dialect differences.

**Quality and naturalness.** Listening ratings, preference tests, and signal measures estimate different aspects of whether generated or enhanced speech is acceptable.
*Boundary:* A score without listeners, conditions, and target definition cannot support a general quality claim.

**Calibration and selective use.** A system should know when its uncertainty is high enough to defer, ask, or show alternatives rather than making every output look certain.
*Boundary:* Calibration on a held-out sample does not guarantee safety under a new population or distribution.

### Verified paper records

- [Optimizing CLAP Reward with LLM Feedback for Semantically Aligned and Diverse Automated Audio Captioning](https://www.isca-archive.org/interspeech_2025/ahn25b_interspeech.html) (D3): Combine CLAP similarity with repetition penalties, clipping, and LLM feedback during reward optimization. **Measured or tested:** To address this, reinforcement learning (RL) techniques have been adopted to directly optimize evaluation metrics, but these methods often suffer from word repetition and contextual distortion. **Limit:** The result depends on caption datasets, evaluator prompts, and reward weighting; human agreement and out-of-domain audio remain open.
- [SMARTMOS: Modeling Subjective Audio Quality Evaluation for Real-Time Applications](https://www.isca-archive.org/interspeech_2025/balasubramanian25_interspeech.html) (D3): Learn a model of subjective quality from listening-test ratings and design it for fast prediction in the intended real-time setting. **Measured or tested:** Evaluating audio quality is a crucial task, with subjective listening tests being the gold standard. **Limit:** Human ratings, test conditions, and audio distortions define the target; a predictor can reproduce annotator bias and fail on unseen codecs or populations. No independent reproduction was performed.
- [Intelligibility Prediction for Time-Modified Speech Signals Using Spectro-Temporal Modulation Features](https://www.isca-archive.org/interspeech_2025/bashir25_interspeech.html) (D3): Align clean and time-modified speech with selected spectro-temporal modulation features, then feed the alignment into existing reference-based intelligibility predictors. **Measured or tested:** Using these methods, we compare the output scores of the RB-SIPA with listening test scores and show better correlation results using the STM features as compared to MFCCs. **Limit:** The listening datasets, degradation types, chosen modulation channels, and reference availability bound the claim; correlation is not a complete model of listener experience.
- [Benchmarking and Confidence Evaluation of LALMs For Temporal Reasoning](https://www.isca-archive.org/interspeech_2025/bhattacharya25b_interspeech.html) (D3): Build the TREA temporal-reasoning dataset, benchmark audio language models against people, and measure uncertainty through invariance to semantically identical perturbations. **Measured or tested:** In this quest, large audio language models (LALMs) have to be evaluated on reasoning related tasks which are different from traditional classification or generation tasks. **Limit:** The dataset, perturbations, models, human comparison, and temporal tasks bound conclusions; invariance is one operational uncertainty test, not a complete account of confidence.

**Where this stops.** A word metric can miss critical entity errors and can penalize harmless orthographic or dialect differences. A score without listeners, conditions, and target definition cannot support a general quality claim. Calibration on a held-out sample does not guarantee safety under a new population or distribution.

**Evidence scope.** This section reflects only the reviewed papers listed above. D2 records reflect the official abstract; D3 records reflect the full paper text. Neither is an independent reproduction.

**Open question.** What changes when these methods face new speakers, rooms, languages, or phone channels outside the reviewed studies?

## Changing speakers, rooms, and conditions

**What sets this apart.** The question is whether failures are detected and recovered when conditions differ from training.

**Why the shortcut breaks.** Relying only on distribution shift, but that shortcut misses the boundary: A named shift is not evidence of coverage; the shift must be measured and tied to the failure.

**What the reviewed papers do.** Across this subtheme, papers make distribution shift, end-to-end recovery explicit instead of treating audio as one flat variable. One concrete example from the reviewed papers: Use annotated SFUSED speech errors to stratify WhisperX performance by error type and word position.

### Key ideas in plain words

**Distribution shift.** Performance changes when speakers, microphones, rooms, languages, topics, or noise differ from training and test conditions.
*Boundary:* A named shift is not evidence of coverage; the shift must be measured and tied to the failure.

**End-to-end recovery.** Handle uncertainty through confirmation, correction, fallback, and logging so one recognition error does not become an irreversible action.
*Boundary:* A steady component is not an end-to-end safe system if downstream policy ignores its uncertainty.

### Verified paper records

- [Evaluating ASR Robustness to Spontaneous Speech Errors: A Study of WhisperX Using a Speech Error Database](https://www.isca-archive.org/interspeech_2025/alderete25_interspeech.html) (D3): Use annotated SFUSED speech errors to stratify WhisperX performance by error type and word position. **Measured or tested:** The Simon Fraser University Speech Error Database (SFUSED) is a public data collection developed for linguistic and psycholinguistic research. **Limit:** Database, annotations, WhisperX, language, and task design limit generalization.
- [Defending Speech-enabled LLMs Against Adversarial Jailbreak Threats](https://www.isca-archive.org/interspeech_2025/alexos25_interspeech.html) (D3): Train with synthesized harmful and benign speech queries and test against strong white-box attacks across two model sizes and data configurations. **Measured or tested:** We experiment with different training data configurations, and evaluate the methods on strong white-box adversarial attacks. **Limit:** The two models, synthesized data, attack family, safety measure, and training recipe bound the result; steadiness to unseen speakers, attacks, languages, and real-world misuse remains open.
- [Pushing the Limits of End-to-End Diarization](https://www.isca-archive.org/interspeech_2025/broughton25_interspeech.html) (D3): Use one end-to-end non-autoregressive model and scale pretraining across systematically represented eight-speaker mixtures. **Measured or tested:** In this paper, we present leading published diarization error rates (DERs) on multiple publicly available datasets, including AliMeeting-far, AliMeeting-near, AMI-Mix, AMI-SDM, DIHARD III, and MagicData RAMC. **Limit:** The simulations, corpora, speaker counts, and model speed define the boundary; spontaneous conditions beyond these meetings remain open.
- [Multi-Channel Sequence-to-Sequence Neural Diarization: Experimental Results for The MISP 2025 Challenge](https://www.isca-archive.org/interspeech_2025/cheng25b_interspeech.html) (D3): Generate initial predictions with sequence-to-sequence neural diarization, then refine them with multi-channel audio in MC-S2SND for the MISP challenge. **Measured or tested:** The final system achieves a diarization error rate (DER) of 8.09% on the evaluation set of the competition database, ranking first place in the speaker diarization task of the MISP 2025 Challenge. **Limit:** Challenge data, channel layout, scoring convention, enrollment assumptions, and test conditions bound generalization; rank and DER do not guarantee usable transcripts in every meeting.

**Where this stops.** A named shift is not evidence of coverage; the shift must be measured and tied to the failure. A steady component is not an end-to-end safe system if downstream policy ignores its uncertainty.

**Evidence scope.** This section reflects only the reviewed papers listed above. D2 records reflect the official abstract; D3 records reflect the full paper text. Neither is an independent reproduction.

**Open question.** What changes when these methods face new speakers, rooms, languages, or phone channels outside the reviewed studies?

## Meeting time, memory, and hardware limits

**What sets this apart.** The system must operate within a device or interaction budget without hiding cost elsewhere.

**Why the shortcut breaks.** Relying only on latency and resource budget, but that shortcut misses the boundary: A faster model may emit less context, reduce quality, or move cost into an unreported service.

**What the reviewed papers do.** Across this subtheme, papers make latency and resource budget explicit instead of treating audio as one flat variable. One concrete example from the reviewed papers: Ablate frame rate, bitrate, and causality, then design NanoCodec around a low-rate operating point and compare reconstruction quality.

### Key ideas in plain words

**Latency and resource budget.** A system must meet timing, memory, energy, bandwidth, and hardware limits while preserving the property users need.
*Boundary:* A faster model may emit less context, reduce quality, or move cost into an unreported service.

### Verified paper records

- [NanoCodec: Towards High-Quality Ultra Fast Speech LLM Inference](https://www.isca-archive.org/interspeech_2025/casanova25_interspeech.html) (D3): Ablate frame rate, bitrate, and causality, then design NanoCodec around a low-rate operating point and compare reconstruction quality. **Measured or tested:** NanoCodec outperforms related works across various bitrate ranges, establishing a new benchmark for low-latency and efficient Speech LLM training and inference. **Limit:** Audio domain, codec training data, perceptual metric, hardware, and causality setting bound transfer; codec quality is not end-to-end speech generation quality.
- [Breaking Resource Barriers in Speech Emotion Recognition via Data Distillation](https://www.isca-archive.org/interspeech_2025/chang25d_interspeech.html) (D3): Distill the original emotional speech into a smaller synthesized dataset and test whether models trained on it retain emotion-recognition performance. **Measured or tested:** Speech emotion recognition (SER) plays a crucial role in human-computer interaction. **Limit:** The distillation procedure, emotion labels, source corpora, privacy threat model, model initialization, and UAR evaluation bound the claim; smaller data is not automatically private or representative.
- [PruneSLU: Efficient On-device Spoken Language Understanding through Vocabulary and Structural Pruning](https://www.isca-archive.org/interspeech_2025/do25_interspeech.html) (D3): Prune task-irrelevant vocabulary first, prune layers structurally, then refine with distillation and contrastive losses. **Measured or tested:** Experiments on the STOP and SLURP datasets demonstrate that PruneSLU compresses a 39M model to 15M while retaining 98\% of its original performance, outperforming previous compression techniques. **Limit:** STOP/SLURP domains, Whisper initialization, five seeds, and author-reported comparisons bound the result; energy and open-world commands are not tested.
- [GTA: Towards Generative Text-To-Audio Retrieval via Multi-Scale Tokenizer](https://www.isca-archive.org/interspeech_2025/fang25c_interspeech.html) (D3): Use a multi-scale tokenizer and generative retrieval architecture with explicit resource tradeoffs. **Measured or tested:** Currently, mainstream approaches primarily employ a dual-tower architecture, independently encoding text and audio while performing similarity score matching. **Limit:** Audio, prompts, token rates, metrics, hardware, and generation budget bound transfer.

**Where this stops.** A faster model may emit less context, reduce quality, or move cost into an unreported service.

**Evidence scope.** This section reflects only the reviewed papers listed above. D2 records reflect the official abstract; D3 records reflect the full paper text. Neither is an independent reproduction.

**Open question.** What changes when these methods face new speakers, rooms, languages, or phone channels outside the reviewed studies?

## Protecting voice and resisting misuse

**What sets this apart.** This boundary covers harm from exposing voice identity or accepting imitation, replay, or generated speech as genuine; it is separate from ordinary steadiness because the failure is unauthorized inference or deception, not merely a lower score in a changed condition.

**Why the shortcut breaks.** Relying only on voice privacy, but that shortcut misses the boundary: Removing words does not necessarily remove speaker identity or sensitive acoustic information.

**What the reviewed papers do.** Across this subtheme, papers make voice privacy, spoofing and synthetic voice misuse explicit instead of treating audio as one flat variable. One concrete example from the reviewed papers: Build a documented pipeline for high-quality bona-fide data, transcription-based segmentation, and several synthesis regimes, then measure naturalness and confusion.

### Key ideas in plain words

**Voice privacy.** Speech recordings reveal content and may reveal identity, health, location, emotion, or group membership, so collection and storage are part of the technical problem.
*Boundary:* Removing words does not necessarily remove speaker identity or sensitive acoustic information.

**Spoofing and synthetic voice misuse.** A system must distinguish authorized speech from replayed or generated audio when identity or access depends on it.
*Boundary:* A detector trained on known generators can fail on unseen synthesis, replay channels, or an attacker who changes the interaction.

### Verified paper records

- [Collecting, Curating, and Annotating Good Quality Speech deepfake dataset for Famous Figures: Process and Challenges](https://www.isca-archive.org/interspeech_2025/ali25_interspeech.html) (D3): Build a documented pipeline for high-quality bona-fide data, transcription-based segmentation, and several synthesis regimes, then measure naturalness and confusion. **Measured or tested:** The resulting dataset comprises bonafide and synthetic speech samples from ten public figures, demonstrating superior quality with a NISQA-TTS naturalness score of 3.69 and the highest human misclassification rate of 61.9%. **Limit:** The ten figures, synthesis systems, listeners, and dataset protocol bound the result; new generators and adversarially chosen public speech remain open.
- [ATMM-SAGA: Alternating Training for Multi-Module with Score-Aware Gated Attention SASV system](https://www.isca-archive.org/interspeech_2025/asali25_interspeech.html) (D3): Alternate training of speaker and anti-spoofing modules and use score-aware gated attention to combine their evidence. **Measured or tested:** The objective of automatic speaker verification (ASV) systems is to determine whether a given test speech utterance corresponds to a claimed enrolled speaker. **Limit:** Thresholds and spoof types determine operating behavior; benchmark attacks do not exhaust unseen synthesis or replay conditions. No independent reproduction was performed.
- [WavShape: Information-Theoretic Speech Representation Learning for Fair and Privacy-Aware Audio Processing](https://www.isca-archive.org/interspeech_2025/baser25_interspeech.html) (D3): Optimize mutual information in two directions: reduce dependence between the public embedding and sensitive labels while retaining dependence with task labels and the original speech representation. **Measured or tested:** Experimental results on three known datasets show that WavShape reduces MI between embeddings and sensitive attributes by up to 81% while retaining 97% of task-relevant information. **Limit:** Mutual-information estimation depends on the estimator, labels, datasets, and chosen sensitive attributes; unmeasured attributes or powerful attackers may still recover information. The figures are author-reported, and no independent privacy attack or reproduction was performed.
- [PhonemeFake: Redefining Deepfake Realism with Language-Driven Segmental Manipulation and Adaptive Bilevel Detection](https://www.isca-archive.org/interspeech_2025/baser25b_interspeech.html) (D3): Use language reasoning to choose critical phoneme segments for manipulation, then detect those regions with an adaptive two-level model. **Measured or tested:** However, our study reveals that existing DF datasets fail to deceive human perception, unlike real DF attacks that influence public discourse. **Limit:** These are author-reported results tied to attack construction, datasets, detector thresholds, and the chosen language reasoning; unseen generators and adversarial adaptation remain open.

**Where this stops.** Removing words does not necessarily remove speaker identity or sensitive acoustic information. A detector trained on known generators can fail on unseen synthesis, replay channels, or an attacker who changes the interaction.

**Evidence scope.** This section reflects only the reviewed papers listed above. D2 records reflect the official abstract; D3 records reflect the full paper text. Neither is an independent reproduction.

**Open question.** What changes when these methods face new speakers, rooms, languages, or phone channels outside the reviewed studies?

## Keeping claims inspectable and contestable

**What sets this apart.** A person must be able to trace evidence, uncertainty, and correction when a speech system matters.

**Why the shortcut breaks.** Relying only on auditability and contestability, but that shortcut misses the boundary: A stored confidence number is not an explanation of what evidence drove the decision.

**What the reviewed papers do.** Across this subtheme, papers make auditability and contestability explicit instead of treating audio as one flat variable. One concrete example from the reviewed papers: Build an interactive platform that converts the same user prompt into alternative voices, shows paired model responses, and combines direct inspection with automated speech, sentiment, quality, pitch, and semantic-consistency measures.

### Key ideas in plain words

**Auditability and contestability.** Keep enough provenance, uncertainty, and correction path for a person to understand and challenge a consequential speech-derived decision.
*Boundary:* A stored confidence number is not an explanation of what evidence drove the decision.

### Verified paper records

- [Hear Me Out: Interactive evaluation and bias discovery platform for speech-to-speech conversational AI](https://www.isca-archive.org/interspeech_2025/bokkahallisatish25_interspeech.html) (D3): Build an interactive platform that converts the same user prompt into alternative voices, shows paired model responses, and combines direct inspection with automated speech, sentiment, quality, pitch, and semantic-consistency measures. **Measured or tested:** ‘Hear Me Out’ evaluates their ability to preserve crucial vocal cues, enabling users to explore how variations in speaker characteristics and paralinguistic features influence AI responses. **Limit:** The work is a platform/demo, not a powered user study or population-level fairness audit; its automated metrics and selected voice profiles constrain what can be observed. The authors explicitly call for larger studies and additional bias metrics, and no independent reproduction was performed.
- [FaiST: A Benchmark Dataset for Fairness in Speech Technology](https://www.isca-archive.org/interspeech_2025/jahan25_interspeech.html) (D3): Create a benchmark that measures fairness across speech-technology tasks and demographic or linguistic conditions with explicit group-level evidence. **Measured or tested:** To help combat this problem, we are introducing FaiST (Fairness in Speech Technology), a novel speech dataset from American English speakers of various racial, ethnic, and national origin groups. **Limit:** Group definitions, labels, sample balance, tasks, metrics, and consent bound the conclusions; benchmark parity is not proof of social fairness.
- [A Comprehensive Real-World Assessment of Audio Watermarking Algorithms: Will They Survive Neural Codecs?](https://www.isca-archive.org/interspeech_2025/ozer25_interspeech.html) (D3): Evaluate audio-watermarking algorithms under a broad real-world conversion suite, including neural codecs, and compare detectability and audio quality. **Measured or tested:** We present the Steady Audio Watermarking Benchmark (RAW-Bench) to foster the evaluation of deep learning-based audio watermarking algorithms, establishing a standardized benchmark and allowing systematic comparisons. **Limit:** Algorithms, codec versions, payloads, thresholds, and attack suite bound the result; survival in tested codecs is not universal tamper resistance.

**Where this stops.** A stored confidence number is not an explanation of what evidence drove the decision.

**Evidence scope.** This section reflects only the reviewed papers listed above. D2 records reflect the official abstract; D3 records reflect the full paper text. Neither is an independent reproduction.

**Open question.** What changes when these methods face new speakers, rooms, languages, or phone channels outside the reviewed studies?

## Closing note

This essay maps recurring speech problems, shortcuts, and design moves. It is not a leaderboard. Every paper link and depth tag shows what was read, without turning author-reported numbers into independent reproductions.
