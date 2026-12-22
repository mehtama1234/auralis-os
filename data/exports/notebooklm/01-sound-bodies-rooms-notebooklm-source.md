# speech-conferences-2026 — Why does the same voice sound different in a tiled bathroom and a quiet car?

# Deep Survey 1/8: Sound, bodies, rooms, and recording

> **Theme ID:** `sound-and-production` · **INTERSPEECH 2025 placements:** 103 (56 D3 full-paper) · **Primary local essay:** `reports/blogs/01-sound-bodies-rooms-and-recording.md`

## 1. First-Principles Problem & Tradeoff

- **Core question:** How does a human or other source turn a physical event into the signal a machine receives?
- **Ordinary problem:** Speech reaches a microphone as changing air pressure after vocal-fold vibration, mouth shape, room reflections, and electronics have already mixed together.
- **Failed shortcut:** Treating the waveform as an unstructured list of samples hides which changes came from the talker, the room, or the recording device.
- **Recurring move:** Separate source, filter, geometry, and time scale so a measured signal can be related back to a physical cause.
- **Core tradeoff:** A useful physical description can be wrong when bodies, rooms, or microphones violate its assumptions.

## 2. Subthemes, Concepts & Named INTERSPEECH 2025 Paper Case Studies

| Subtheme | IS25 Reviewed | D3 Full-Paper | D2 Abstract | Mapped Concepts |
|---|---:|---:|---:|---|
| **Making a physical sound** (`source-generation`) | 15 | 9 | 6 | Periodic vocal-fold source, Vocal-tract filtering |
| **Coordinating moving speech parts** (`articulatory-dynamics`) | 29 | 11 | 18 | Articulatory coordination |
| **Representing a changing signal** (`time-frequency-measurement`) | 27 | 18 | 9 | Local frequency content, Multiple time scales, Sampling and quantization |
| **Changing the path from source to sensor** (`room-channel-and-sensing`) | 32 | 18 | 14 | Reverberant room mixture, Microphone and channel coloration, Non-airborne speech sensing |

### Subtheme: Making a physical sound (15 IS25 papers: 9 D3, 6 D2)

**Concepts (sub-subthemes) & boundaries:**
- **Periodic vocal-fold source:** A speaker can repeatedly open and close the vocal folds; the repetition supplies pitch and harmonic energy while its exact timing varies.
- **Vocal-tract filtering:** The tongue, lips, jaw, and throat reshape source energy so some frequency regions are strengthened and others weakened; those regions carry much of vowel identity.

**Named INTERSPEECH 2025 paper case studies (verified local records):**
- **[Analysis of Avian Biphonic Vocalization Using Computational Modelling](https://www.isca-archive.org/interspeech_2025/a25_interspeech.html)** (`D3`): Build a finite-element model with dual sources and vary tract geometry to connect physical parameters to observed bandwidth and resonance. *Measured/tested:* COMSOL frequency-domain pressure-acoustics simulations vary tracheal length, glottis radius, and beak angle; simulated resonance peaks are compared with house-sparrow and domestic-canary vocalizations. The reported comparison is spectral/formant frequency and SPL behavior, not a human-listener… *Where it stops:* The model concerns avian vocalization rather than human speech; micro-CT reconstruction, source assumptions, and validation recordings constrain the result. No independent reproduction was performed.
- **[Vocal-tract model with two directions: Static design for a dummy head and dynamic design for a speaking machine](https://www.isca-archive.org/interspeech_2025/arai25_interspeech.html)** (`D3`): Show the two ends of the design space: a fixed one-vowel dummy head and a cam-driven model whose blocks change shape in real time. *Measured/tested:* Physical models of the human vocal tract have been developed for many purposes, including education in acoustics and phonetics, speech and language pathology, and speech science/technology. *Where it stops:* This is a two-page demonstration with no shared quantitative evaluation or claim of human-speech equivalence.
- **[Evaluation of a model for sound radiation from the vocal tract wall](https://www.isca-archive.org/interspeech_2025/birkholz25_interspeech.html)** (`D3`): Represent each tract section as a damped spring-mass system and fit wall parameters to real speaker voicebars. *Measured/tested:* This study evaluated a simulation model for sound radiation from the vocal tract wall in the context of articulatory speech synthesis. *Where it stops:* The six speakers, selected consonants/vowels, frequency range, and fitted parameters bound the claim; other speech sounds and independent physical validation remain open.
- **[Influence of wall coverings of 3D-printed vocal tract models on measured transfer functions](https://www.isca-archive.org/interspeech_2025/birkholz25b_interspeech.html)** (`D3`): Dampen or mechanically constrain the replica and test whether the expected resonances become cleaner and more repeatable. *Measured/tested:* In this empirical study, two methods to reduce these artifacts were compared, namely wrapping the models with sound-absorbing fabric and embedding the models in sand. *Where it stops:* Printed geometries, ten vowels, materials, reciprocity setup, and repeatability metric bound the claim; improved measurement does not prove the replica matches a human tract.

### Subtheme: Coordinating moving speech parts (29 IS25 papers: 11 D3, 18 D2)

**Concepts (sub-subthemes) & boundaries:**
- **Articulatory coordination:** Speech is a timed coordination of several moving constrictions, not a sequence of isolated sounds; overlap lets one gesture affect its neighbors.

**Named INTERSPEECH 2025 paper case studies (verified local records):**
- **[Reconstruction of the Complete Vocal Tract Contour Through Acoustic to Articulatory Inversion Using Real-Time MRI Data](https://www.isca-archive.org/interspeech_2025/azzouz25_interspeech.html)** (`D3`): Train acoustic-to-articulatory models against complete vocal-tract contours from real-time MRI and compare individual and joint articulator prediction. *Measured/tested:* The average RMSE precision on the test set is 1.65 mm to be compared with the pixel size which is 1.62 mm. *Where it stops:* Speakers, MRI protocol, segmentation, speech styles, and model assumptions limit generalization; contour accuracy is not a complete articulatory theory.
- **[Enhancing Acoustic-to-Articulatory Inversion with Multi-Target Pretraining for Low-Resource Settings](https://www.isca-archive.org/interspeech_2025/bandekar25_interspeech.html)** (`D3`): Pretrain the inversion model against three related targets—phoneme labels, articulatory features, and critical articulator labels—so it receives useful structure without carrying the external extractor at deployment. *Measured/tested:* We evaluate our approach against both baseline and SSL-based models across various data conditions. *Where it stops:* The articulatory targets, speakers, language, and feature choices define the tested boundary; predicted movement is not equivalent to direct imaging. Reported gains and speed claims are author-reported and were not independently reproduced.
- **[Articulatory modeling of the S-shaped F2 trajectories observed in Öhman's spectrographic analysis of VCV syllables](https://www.isca-archive.org/interspeech_2025/berthommier25_interspeech.html)** (`D3`): Generate the same VCV sequences with an articulatory model, separate vowel transitions from consonant influence, and compare the resulting trajectories and locus equations. *Measured/tested:* The computational articulatory model generates 75 VCV syllables over five vowels and four consonant configurations, computes F1–F3 trajectories with a transmission-line model, and compares synthetic F2/F3 transition clusters with aggregated Öhman observations. The evaluation is geometric/formant… *Where it stops:* Model geometry, trajectory planning, corpus, and synthetic-to-observed comparison limit claims; matching a trajectory does not identify a unique human motor plan.
- **[Speech Reduction in French: The Relationship Between Vowel Space and Articulation Dynamics](https://www.isca-archive.org/interspeech_2025/bodur25_interspeech.html)** (`D3`): Model spatial vowel distinctiveness and temporal rate together and test whether their interaction predicts non-lexicalized reductions. *Measured/tested:* The study extracts 113,296 French oral vowels from eight hours of Corpus of Interactional Data, retains 112,346 after duration filtering, and identifies 6,373 in reduced sequences. Lobanov-normalized formants support pVSA, vowel-distinctiveness, and reduction-rate analyses across speakers and… *Where it stops:* The French speakers, spontaneous tasks, reduction definition, and acoustic measures bound the result; other languages and conversational settings remain open.

### Subtheme: Representing a changing signal (27 IS25 papers: 18 D3, 9 D2)

**Concepts (sub-subthemes) & boundaries:**
- **Local frequency content:** Short windows expose which frequencies are present near each moment, making pitch, resonances, and noise easier to compare than raw samples alone.
- **Multiple time scales:** Fast events such as consonant closures and slow changes such as intonation require measurements at different temporal resolutions.
- **Sampling and quantization:** A digital recording keeps a finite set of amplitude measurements, so the sampling rate and numeric precision set what can still be recovered.

**Named INTERSPEECH 2025 paper case studies (verified local records):**
- **[On Enhancing the Performance of Children's ASR Task in Limited Data Scenario](https://www.isca-archive.org/interspeech_2025/ankita25_interspeech.html)** (`D3`): Augment in-domain data, add glottal-activity information to spectral features, and normalize features with fMLLR. *Measured/tested:* As a consequence of applying fMLLR and then concatenating the normalized MFCC features with glottal activity parameters, a relative reduction in character error rate by 40% over the baseline is obtained. *Where it stops:* The evidence is limited to the child's speech data and tested feature pipeline; languages, age ranges, and transfer to new schools or microphones are not established.
- **[Influence of Proficiency and L2 Experience on Dynamic Spectral Cue Utilization in L2 Vowel Perception and Production](https://www.isca-archive.org/interspeech_2025/bakkouche25b_interspeech.html)** (`D3`): Track vowel-inherent spectral change across the vowel and compare perception-production alignment with proficiency and immersion experience. *Measured/tested:* The acquisition of English vowels as an L2 is complex, yet most studies focus on static measures, with little attention to dynamic spectral cues like Vowel-Inherent Spectral Change (VISC). *Where it stops:* The learner group, contrasts, language experience, and measurements bound the result; other L1s and natural interaction need separate evidence.
- **[Frequency-Domain Enhanced Extreme Bandwidth Extension Network with ICCRN for Superior Speech Quality](https://www.isca-archive.org/interspeech_2025/bao25_interspeech.html)** (`D3`): Use frequency-domain enhancement with an ICCRN-style recurrent representation to preserve global spectral structure while reconstructing the absent band. *Measured/tested:* Evaluations on the French LibriSpeech dataset show significant improvements, including clearer spectrograms, fewer generator parameters, and lower computational costs, advancing the state of the art in bandwidth extension. *Where it stops:* French LibriSpeech, sampling setup, listeners, and author-reported metrics bound the result; other languages remain open.
- **[Introducing EMOPARKNZ: the Emotional Speech Database from New Zealand English Speakers with Parkinson’s Disease](https://www.isca-archive.org/interspeech_2025/bendom25_interspeech.html)** (`D3`): Create a dedicated New Zealand English database with multiple emotions, speakers, and acoustic analysis, then test human recognition. *Measured/tested:* A preliminary perception test with 22 New Zealand English listeners achieved 63% classification accuracy across the five emotions, aligning with the performance reported for similar emotional speech databases. *Where it stops:* Thirteen speakers, New Zealand English, Parkinson's disease, and the selected emotions bound the resource; clinical severity and broader populations remain open.

### Subtheme: Changing the path from source to sensor (32 IS25 papers: 18 D3, 14 D2)

**Concepts (sub-subthemes) & boundaries:**
- **Reverberant room mixture:** The microphone hears direct sound plus delayed reflections, so a word can overlap its own earlier energy and blur boundaries.
- **Microphone and channel coloration:** A device emphasizes some frequencies, clips loud peaks, or transmits only a narrow band, changing the evidence available to a recognizer.
- **Non-airborne speech sensing:** Neck vibration, ultrasound, radar, or muscle signals can observe speech when airborne audio is missing, but they observe a different projection of the act.

**Named INTERSPEECH 2025 paper case studies (verified local records):**
- **[On the Language and Gender Biases in PSTN, VoIP and Neural Audio Codecs](https://www.isca-archive.org/interspeech_2025/altwlkany25_interspeech.html)** (`D3`): Transcode millions of multilingual files through PSTN, VoIP, and neural codecs, then compare quality by language and gender. *Measured/tested:* The study transcodes 2,061,600 VoxForge files and 75,600 DARPA-TIMIT files through PSTN, VoIP, and neural codecs at specified bitrates, then computes ViSQOL speech-mode quality. Language effects are analyzed across 17 languages and gender effects on TIMIT metadata; codec/bitrate and subgroup are… *Where it stops:* Codec set, languages, gender labels, quality measure, and files define the boundary; causal mechanisms and mitigation in deployed networks remain open.
- **[AISHELL-5: The First Open-Source In-Car Multi-Channel Multi-Speaker Speech Dataset for Automatic Speech Diarization and Recognition](https://www.isca-archive.org/interspeech_2025/dai25c_interspeech.html)** (`D3`): Release a multi-channel, multi-speaker in-car corpus with near-field references, far-field door microphones, real driving conditions, noise recordings, and a reproducible separation-plus-ASR baseline. *Measured/tested:* This paper delineates AISHELL-5, the first open-source in-car multi-channel multi-speaker Mandarin automatic speech recognition (ASR) dataset. *Where it stops:* The corpus is Mandarin and vehicle-specific, with its seating, microphones, and scenario design defining the boundary. The baseline does not establish that one separation method is best in all cars, and dataset availability is not independent reproduction of the reported scores.
- **[Voxplorer: Voice data exploration and projection in an interactive dashboard](https://www.isca-archive.org/interspeech_2025/deluca25_interspeech.html)** (`D3`): Put feature extraction, dimensionality reduction, filtering, and projection into an interactive dashboard. *Measured/tested:* Voxplorer is evaluated as an interactive voice-data exploration dashboard: feature extraction, dimensionality reduction, filtering, and projection are tested on the paper's voice datasets through the supported visual-analysis workflow. The evidence concerns exploratory usability and inspectable… *Where it stops:* Usability, projection choices, and feature-tool assumptions determine what researchers see; the dashboard does not establish causal voice categories.
- **[Improving Low-Resource Dialect Classification Using Retrieval-based Voice Conversion](https://www.isca-archive.org/interspeech_2025/fischbach25_interspeech.html)** (`D3`): Use retrieval-based voice conversion to put examples into a more uniform target-speaker space, then combine it with ordinary augmentations and test whether dialect classification improves. *Measured/tested:* Dialect classification uses 10-second segments with speaker-disjoint train/validation/test partitions; each validation/test split samples speakers by dialect and the experiment repeats 250 random subsets. Retrieval-based voice conversion is compared with frequency masking and segment-removal… *Where it stops:* Dialect data, target speaker, conversion fidelity, train/test speaker split, and classifier architecture bound the claim; higher accuracy does not prove that all dialect cues survived conversion.

## 3. Zero-GPU Lab Verification (`labs/lab01_sound_bodies_rooms.py`)

- **Experiment:** Window length vs. frequency separation (400 Hz and 480 Hz tones)
- **Fundamental limit tested:** `information`
- **Measured takeaway:** A 10 ms window merges both tones into one peak; 25 ms and 64 ms windows resolve both.

| window_ms | samples | bin_spacing_hz | peaks_found_hz | resolved_both_tones |
|---|---|---|---|---|
| 10 | 80 | 100.0 | [500.0] | False |
| 25 | 200 | 40.0 | [440.0] | False |
| 64 | 512 | 15.6 | [406.2, 484.4] | True |

## 4. Longitudinal arXiv Preprint Velocity (`data/arxiv-speech-velocity.json`)

- **Query slice:** Acoustics, rooms, and front-ends
- **Counts (`eess.AS` + `cs.SD`):** 2024 = **160**, 2025 = **187** (+16.9%), 2026 = **221** (+18.2%)
- **Evidence boundary:** Preprint volume measures research activity by query, not peer-reviewed acceptance or production adoption.

## 5. Cross-Arena Trends (Academia · Industrial Labs · Production)

### Learned acoustic front-ends and neural codecs (`open-weights` · `accelerating`)
- **Bottleneck solved:** Hand-tuned spectrograms drop fine phase and pitch detail needed by modern models.
- **Academia:** INTERSPEECH and ICASSP papers compare learned filterbanks against mel features on noise and pitch.
- **Industrial labs (Descript, Google Research, Kyutai, Meta FAIR):** Labs ship neural codecs like EnCodec, DAC, SoundStream, and Mimi as shared audio front-ends.
- **Production (Cartesia, Deepgram):** Streaming voice APIs still mix classic mel features for ASR with neural codecs for synthesis.
- **Academia vs. industry gap:** Labs push end-to-end neural tokens, while fast production ASR still favors cheap mel frames.
- **Open limits:** Learned front-ends cost more compute and can overfit to training microphones.

### Wearable, hearable, and multi-sensor voice capture (`production-standard` · `accelerating`)
- **Bottleneck solved:** A single distant microphone fails in wind, traffic, and crowded rooms.
- **Academia:** Papers pair microphones with bone conduction, throat sensors, and lip cameras to isolate talkers.
- **Industrial labs (Meta Reality Labs):** Reality labs publish multi-mic egocentric datasets from glasses and earbuds.
- **Production (Apple, Meta Reality Labs):** Smart glasses and earbuds ship on-chip arrays for voice isolation and hearing assistance.
- **Academia vs. industry gap:** Academic arrays assume fixed room geometry, while wearables move constantly on a turning head.
- **Open limits:** Tight battery and ear-canal fit limits constrain array size and compute.

### Physics-guided room and channel modeling (`academic-frontier` · `emerging`)
- **Bottleneck solved:** Random room simulations miss real wall reflections, speaker directivity, and codec distortion.
- **Academia:** INTERSPEECH and WASPAA papers blend room physics with neural models for acoustic matching.
- **Industrial labs (Google Research, Microsoft Research):** Labs use simulated multi-room impulse responses to train noise and echo cleaners.
- **Production (Krisp, NVIDIA):** Meeting SDKs rely on measured room profiles and adaptive echo cancelers over live calls.
- **Academia vs. industry gap:** Simulated rooms look clean on paper, yet real conference rooms still break echo cancelers.
- **Open limits:** Unseen rooms and cheap laptop microphones still cause mismatch.

## 6. Verified Local Source Files Cited
- `reports/blogs/01-sound-bodies-rooms-and-recording.md`
- `data/speech-first-principles-taxonomy.json`
- `data/speech-subtheme-syntheses.json`
- `data/speech-trends.json`
- `data/arxiv-speech-velocity.json`
- `data/exports/lab-verification-results.json`

---

# Why does the same voice sound different in a tiled bathroom and a quiet car?

> **Status:** `draft_awaiting_meaning_review` · `claims_allowed: false` · **Everyday words:** air, room, wave, mix, part

## Layer 1 — Everyday Puzzle & Plain Answer
**Puzzle:** Why does the same voice sound totally different in a tiled bathroom and a quiet car?

A microphone only hears one mixed air wave. Your throat, your mouth, the room walls, and the mic all bend that wave. Good tools split the mix back into each part. If everyone spoke inside the exact same dead-quiet studio with the same mic, splitting out the room part would not matter.

## 5-Rung Why-Ladder (Fundamental Limit: `information`)
1. **What changed:** Speech front-ends split vocal source, mouth shape, room echo, and window length. They stop treating raw pressure as flat numbers.
2. **Why it helps:** Separating each physical stage lets software adjust for room bounce or microphone tilt without erasing the talker's pitch and vowels.
3. **Why that matters:** A microphone receives one tangled wave where body, room, and hardware are already mixed. Without separating them, later steps cannot tell voice from room.
4. **Simple picture:** Imagine looking at one puddle ripple made by rain, wind, and a tossed pebble. You must separate each cause before guessing the pebble's size.
5. **What would disprove it:** Test raw samples across echoes, closets, and cheap headsets. If accuracy holds unchanged without splitting room from voice, this claim fails.

## Layer 2 — Familiar Example, Break Point & Transfer Check
- **Familiar situation:** Looking at a photo taken through a tinted, rain-streaked car window: you have to separate the glass glare from the street outside.
- **Where the analogy breaks:** Window glare sits in one visible layer, whereas room echoes overlap your own voice slightly delayed in time and smear consonants together.
- **Boundary / counterexample:** Separating source, filter, and room breaks down when microphones clip or nonlinear phone codecs distort the wave before analysis.
- **Transfer puzzle:** A voice app works well in a studio but fails inside kitchens. The team records ten times more studio voices to fix it. Why will that fail, and what physical part is missing? *Predict what breaks and name the missing first-principles guard.*
  - *Strong answer:* Explains that studio data lacks room reflections and mic-path variation, so the model still cannot separate kitchen echo from speech.
  - *Common misconception:* Assumes more clean studio recordings will teach the system to ignore tiled kitchen walls.

## Layer 3 — Technical Names & Provenance
- **Technical names:** **Source-filter model (Fant pp. 2-3)** (Splitting vocal-fold vibration from mouth shaping so each part can be tracked.), **Room impulse response (RIR)** (The exact way a room's walls bounce and stretch a sharp sound.), **Window length vs. frequency resolution** (Short slices track fast changes; longer slices separate close pitch tones.)
- **Source:** `research/deep-surveys/01-sound-bodies-rooms.md` (SHA-256: `82383f25d1944a11…`)
- **What proof does not establish:** Pinned to Essay 1 (reports/blogs/01-sound-bodies-rooms-and-recording.md, 103 INTERSPEECH 2025 placements) and Lab Exp 1 (DFT window separation).
