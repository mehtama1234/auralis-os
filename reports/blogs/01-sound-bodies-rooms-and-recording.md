# Why the Same Voice Sounds Different in a Tiled Bathroom and a Quiet Car

> **Plain takeaway:** A microphone only hears one mixed air wave. Throat vibration, mouth shape, room walls, and mic electronics all bend that wave before software ever sees it.

## Start with the baseline

Gunnar Fant's speech-chain model (pages 2–3) traces speech from a speaker's intended message through throat vibration and mouth shaping into sound waves in air. At the microphone, those physical stages are already mixed together with room echo and device tilt.

The common shortcut is treating raw audio samples as flat numbers. That shortcut hides whether a change came from the speaker, the room walls, or a cheap headset.

The recurring research move is separating vocal source, mouth filter, room bounce, and time-slice length. The tradeoff is real: any physical model breaks when a microphone clips loud peaks or a phone line distorts the wave.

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

## Making a physical sound

**What sets this apart.** The source and tract shape the pressure wave before a device records it.

**Why the shortcut breaks.** Relying only on periodic vocal-fold source, but that shortcut misses the boundary: Not every speech segment is periodic: frication, stops, breath, and irregular phonation cannot be reduced to one stable pitch.

**What the reviewed papers do.** Across this subtheme, papers make periodic vocal-fold source, vocal-tract filtering explicit instead of treating audio as one flat variable. One concrete example from the reviewed papers: Build a finite-element model with dual sources and vary tract geometry to connect physical parameters to observed bandwidth and resonance.

### Key ideas in plain words

**Periodic vocal-fold source.** A speaker can repeatedly open and close the vocal folds; the repetition supplies pitch and harmonic energy while its exact timing varies.
*Boundary:* Not every speech segment is periodic: frication, stops, breath, and irregular phonation cannot be reduced to one stable pitch.

**Vocal-tract filtering.** The tongue, lips, jaw, and throat reshape source energy so some frequency regions are strengthened and others weakened; those regions carry much of vowel identity.
*Boundary:* A filter-only explanation misses changes caused directly by source irregularity, radiation, or recording conditions.

### Verified paper records

- [Analysis of Avian Biphonic Vocalization Using Computational Modelling](https://www.isca-archive.org/interspeech_2025/a25_interspeech.html) (D3): Build a finite-element model with dual sources and vary tract geometry to connect physical parameters to observed bandwidth and resonance. **Measured or tested:** COMSOL frequency-domain pressure-acoustics simulations vary tracheal length, glottis radius, and beak angle; simulated resonance peaks are compared with house-sparrow and domestic-canary vocalizations. The reported comparison is spectral/formant frequency and SPL behavior, not a human-listener… **Limit:** The model concerns avian vocalization rather than human speech; micro-CT reconstruction, source assumptions, and validation recordings constrain the result. No independent reproduction was performed.
- [Vocal-tract model with two directions: Static design for a dummy head and dynamic design for a speaking machine](https://www.isca-archive.org/interspeech_2025/arai25_interspeech.html) (D3): Show the two ends of the design space: a fixed one-vowel dummy head and a cam-driven model whose blocks change shape in real time. **Measured or tested:** Physical models of the human vocal tract have been developed for many purposes, including education in acoustics and phonetics, speech and language pathology, and speech science/technology. **Limit:** This is a two-page demonstration with no shared quantitative evaluation or claim of human-speech equivalence.
- [Evaluation of a model for sound radiation from the vocal tract wall](https://www.isca-archive.org/interspeech_2025/birkholz25_interspeech.html) (D3): Represent each tract section as a damped spring-mass system and fit wall parameters to real speaker voicebars. **Measured or tested:** This study evaluated a simulation model for sound radiation from the vocal tract wall in the context of articulatory speech synthesis. **Limit:** The six speakers, selected consonants/vowels, frequency range, and fitted parameters bound the claim; other speech sounds and independent physical validation remain open.
- [Influence of wall coverings of 3D-printed vocal tract models on measured transfer functions](https://www.isca-archive.org/interspeech_2025/birkholz25b_interspeech.html) (D3): Dampen or mechanically constrain the replica and test whether the expected resonances become cleaner and more repeatable. **Measured or tested:** In this empirical study, two methods to reduce these artifacts were compared, namely wrapping the models with sound-absorbing fabric and embedding the models in sand. **Limit:** Printed geometries, ten vowels, materials, reciprocity setup, and repeatability metric bound the claim; improved measurement does not establish the replica matches a human tract.

**Where this stops.** Not every speech segment is periodic: frication, stops, breath, and irregular phonation cannot be reduced to one stable pitch. A filter-only explanation misses changes caused directly by source irregularity, radiation, or recording conditions.

**Evidence scope.** This section reflects only the reviewed papers listed above. D2 records reflect the official abstract; D3 records reflect the full paper text. Neither is an independent reproduction.

**Open question.** What changes when these methods face new speakers, rooms, languages, or phone channels outside the reviewed studies?

## Coordinating moving speech parts

**What sets this apart.** Gesture overlap and timing are the object; a static source/filter description is not enough.

**Why the shortcut breaks.** Relying only on articulatory coordination, but that shortcut misses the boundary: A label such as a phoneme is not itself a physical movement or a complete account of coarticulation.

**What the reviewed papers do.** Across this subtheme, papers make articulatory coordination explicit instead of treating audio as one flat variable. One concrete example from the reviewed papers: Train acoustic-to-articulatory models against complete vocal-tract contours from real-time MRI and compare individual and joint articulator prediction.

### Key ideas in plain words

**Articulatory coordination.** Speech is a timed coordination of several moving constrictions, not a sequence of isolated sounds; overlap lets one gesture affect its neighbors.
*Boundary:* A label such as a phoneme is not itself a physical movement or a complete account of coarticulation.

### Verified paper records

- [Reconstruction of the Complete Vocal Tract Contour Through Acoustic to Articulatory Inversion Using Real-Time MRI Data](https://www.isca-archive.org/interspeech_2025/azzouz25_interspeech.html) (D3): Train acoustic-to-articulatory models against complete vocal-tract contours from real-time MRI and compare individual and joint articulator prediction. **Measured or tested:** The average RMSE precision on the test set is 1.65 mm to be compared with the pixel size which is 1.62 mm. **Limit:** Speakers, MRI protocol, segmentation, speech styles, and model assumptions limit generalization; contour accuracy is not a complete articulatory theory.
- [Enhancing Acoustic-to-Articulatory Inversion with Multi-Target Pretraining for Low-Resource Settings](https://www.isca-archive.org/interspeech_2025/bandekar25_interspeech.html) (D3): Pretrain the inversion model against three related targets—phoneme labels, articulatory features, and critical articulator labels—so it receives useful structure without carrying the external extractor at deployment. **Measured or tested:** We evaluate our approach against both baseline and SSL-based models across various data conditions. **Limit:** The articulatory targets, speakers, language, and feature choices define the tested boundary; predicted movement is not equivalent to direct imaging. Reported gains and speed claims are author-reported and were not independently reproduced.
- [Articulatory modeling of the S-shaped F2 trajectories observed in Öhman's spectrographic analysis of VCV syllables](https://www.isca-archive.org/interspeech_2025/berthommier25_interspeech.html) (D3): Generate the same VCV sequences with an articulatory model, separate vowel transitions from consonant influence, and compare the resulting trajectories and locus equations. **Measured or tested:** The computational articulatory model generates 75 VCV syllables over five vowels and four consonant configurations, computes F1–F3 trajectories with a transmission-line model, and compares synthetic F2/F3 transition clusters with aggregated Öhman observations. The evaluation is geometric/formant… **Limit:** Model geometry, trajectory planning, corpus, and synthetic-to-observed comparison limit claims; matching a trajectory does not identify a unique human motor plan.
- [Speech Reduction in French: The Relationship Between Vowel Space and Articulation Dynamics](https://www.isca-archive.org/interspeech_2025/bodur25_interspeech.html) (D3): Model spatial vowel distinctiveness and temporal rate together and test whether their interaction predicts non-lexicalized reductions. **Measured or tested:** The study extracts 113,296 French oral vowels from eight hours of Corpus of Interactional Data, retains 112,346 after duration filtering, and identifies 6,373 in reduced sequences. Lobanov-normalized formants support pVSA, vowel-distinctiveness, and reduction-rate analyses across speakers and… **Limit:** The French speakers, spontaneous tasks, reduction definition, and acoustic measures bound the result; other languages and conversational settings remain open.

**Where this stops.** A label such as a phoneme is not itself a physical movement or a complete account of coarticulation.

**Evidence scope.** This section reflects only the reviewed papers listed above. D2 records reflect the official abstract; D3 records reflect the full paper text. Neither is an independent reproduction.

**Open question.** What changes when these methods face new speakers, rooms, languages, or phone channels outside the reviewed studies?

## Representing a changing signal

**What sets this apart.** The question is what a digital representation keeps or loses across time, frequency, and precision.

**Why the shortcut breaks.** Relying only on local frequency content, but that shortcut misses the boundary: A window discards some exact timing and long-range phase; two signals with similar spectra may still sound different.

**What the reviewed papers do.** Across this subtheme, papers make local frequency content, multiple time scales, sampling and quantization explicit instead of treating audio as one flat variable. One concrete example from the reviewed papers: Augment in-domain data, add glottal-activity information to spectral features, and normalize features with fMLLR.

### Key ideas in plain words

**Local frequency content.** Short windows expose which frequencies are present near each moment, making pitch, resonances, and noise easier to compare than raw samples alone.
*Boundary:* A window discards some exact timing and long-range phase; two signals with similar spectra may still sound different.

**Multiple time scales.** Fast events such as consonant closures and slow changes such as intonation require measurements at different temporal resolutions.
*Boundary:* Adding resolutions is not automatically informative; it can increase computation or preserve nuisance variation.

**Sampling and quantization.** A digital recording keeps a finite set of amplitude measurements, so the sampling rate and numeric precision set what can still be recovered.
*Boundary:* A high sample rate cannot restore information lost through clipping, poor microphones, or an absent frequency range.

### Verified paper records

- [On Enhancing the Performance of Children's ASR Task in Limited Data Scenario](https://www.isca-archive.org/interspeech_2025/ankita25_interspeech.html) (D3): Augment in-domain data, add glottal-activity information to spectral features, and normalize features with fMLLR. **Measured or tested:** As a consequence of applying fMLLR and then concatenating the normalized MFCC features with glottal activity parameters, a relative reduction in character error rate by 40% over the baseline is obtained. **Limit:** The evidence is limited to the child's speech data and tested feature pipeline; languages, age ranges, and transfer to new schools or microphones are not established.
- [Influence of Proficiency and L2 Experience on Dynamic Spectral Cue Utilization in L2 Vowel Perception and Production](https://www.isca-archive.org/interspeech_2025/bakkouche25b_interspeech.html) (D3): Track vowel-inherent spectral change across the vowel and compare perception-production alignment with proficiency and immersion experience. **Measured or tested:** The acquisition of English vowels as an L2 is complex, yet most studies focus on static measures, with little attention to dynamic spectral cues like Vowel-Inherent Spectral Change (VISC). **Limit:** The learner group, contrasts, language experience, and measurements bound the result; other L1s and natural interaction need separate evidence.
- [Frequency-Domain Enhanced Extreme Bandwidth Extension Network with ICCRN for Superior Speech Quality](https://www.isca-archive.org/interspeech_2025/bao25_interspeech.html) (D3): Use frequency-domain enhancement with an ICCRN-style recurrent representation to preserve global spectral structure while reconstructing the absent band. **Measured or tested:** Evaluations on the French LibriSpeech dataset show significant improvements, including clearer spectrograms, fewer generator parameters, and lower computational costs, advancing the leading published in bandwidth extension. **Limit:** French LibriSpeech, sampling setup, listeners, and author-reported metrics bound the result; other languages remain open.
- [Introducing EMOPARKNZ: the Emotional Speech Database from New Zealand English Speakers with Parkinson’s Disease](https://www.isca-archive.org/interspeech_2025/bendom25_interspeech.html) (D3): Create a dedicated New Zealand English database with multiple emotions, speakers, and acoustic analysis, then test human recognition. **Measured or tested:** A preliminary perception test with 22 New Zealand English listeners achieved 63% classification accuracy across the five emotions, aligning with the performance reported for similar emotional speech databases. **Limit:** Thirteen speakers, New Zealand English, Parkinson's disease, and the selected emotions bound the resource; clinical severity and broader populations remain open.

**Where this stops.** A window discards some exact timing and long-range phase; two signals with similar spectra may still sound different. Adding resolutions is not automatically informative; it can increase computation or preserve nuisance variation. A high sample rate cannot restore information lost through clipping, poor microphones, or an absent frequency range.

**Evidence scope.** This section reflects only the reviewed papers listed above. D2 records reflect the official abstract; D3 records reflect the full paper text. Neither is an independent reproduction.

**Open question.** What changes when these methods face new speakers, rooms, languages, or phone channels outside the reviewed studies?

## Changing the path from source to sensor

**What sets this apart.** Room reflections, device coloration, and alternate sensors change the evidence before recognition.

**Why the shortcut breaks.** Relying only on reverberant room mixture, but that shortcut misses the boundary: Reverberation is not just additive stationary noise; its delay pattern depends on room geometry and position.

**What the reviewed papers do.** Across this subtheme, papers make reverberant room mixture, microphone and channel coloration, non-airborne speech sensing explicit instead of treating audio as one flat variable. One concrete example from the reviewed papers: Transcode millions of multilingual files through PSTN, VoIP, and neural codecs, then compare quality by language and gender.

### Key ideas in plain words

**Reverberant room mixture.** The microphone hears direct sound plus delayed reflections, so a word can overlap its own earlier energy and blur boundaries.
*Boundary:* Reverberation is not just additive stationary noise; its delay pattern depends on room geometry and position.

**Microphone and channel coloration.** A device emphasizes some frequencies, clips loud peaks, or transmits only a narrow band, changing the evidence available to a recognizer.
*Boundary:* Channel normalization can remove useful speaker or environment information along with nuisance coloration.

**Non-airborne speech sensing.** Neck vibration, ultrasound, radar, or muscle signals can observe speech when airborne audio is missing, but they observe a different projection of the act.
*Boundary:* A sensor that works in quiet laboratory placement is not automatically a replacement for ordinary audio in daily use.

### Verified paper records

- [On the Language and Gender Biases in PSTN, VoIP and Neural Audio Codecs](https://www.isca-archive.org/interspeech_2025/altwlkany25_interspeech.html) (D3): Transcode millions of multilingual files through PSTN, VoIP, and neural codecs, then compare quality by language and gender. **Measured or tested:** The study transcodes 2,061,600 VoxForge files and 75,600 DARPA-TIMIT files through PSTN, VoIP, and neural codecs at specified bitrates, then computes ViSQOL speech-mode quality. Language effects are analyzed across 17 languages and gender effects on TIMIT metadata; codec/bitrate and subgroup are… **Limit:** Codec set, languages, gender labels, quality measure, and files define the boundary; causal mechanisms and mitigation in live phone networks remain open.
- [AISHELL-5: The First Open-Source In-Car Multi-Channel Multi-Speaker Speech Dataset for Automatic Speech Diarization and Recognition](https://www.isca-archive.org/interspeech_2025/dai25c_interspeech.html) (D3): Release a multi-channel, multi-speaker in-car corpus with near-field references, far-field door microphones, real driving conditions, noise recordings, and a reproducible separation-plus-ASR baseline. **Measured or tested:** This paper delineates AISHELL-5, the first open-source in-car multi-channel multi-speaker Mandarin automatic speech recognition (ASR) dataset. **Limit:** The corpus is Mandarin and vehicle-specific, with its seating, microphones, and scenario design defining the boundary. The baseline does not establish that one separation method is best in all cars, and dataset availability is not independent reproduction of the reported scores.
- [Voxplorer: Voice data exploration and projection in an interactive dashboard](https://www.isca-archive.org/interspeech_2025/deluca25_interspeech.html) (D3): Put feature extraction, dimensionality reduction, filtering, and projection into an interactive dashboard. **Measured or tested:** Voxplorer is evaluated as an interactive voice-data exploration dashboard: feature extraction, dimensionality reduction, filtering, and projection are tested on the paper's voice datasets through the supported visual-analysis workflow. The evidence concerns exploratory usability and inspectable… **Limit:** Usability, projection choices, and feature-tool assumptions determine what researchers see; the dashboard does not establish causal voice categories.
- [Improving Low-Resource Dialect Classification Using Retrieval-based Voice Conversion](https://www.isca-archive.org/interspeech_2025/fischbach25_interspeech.html) (D3): Use retrieval-based voice conversion to put examples into a more uniform target-speaker space, then combine it with ordinary augmentations and test whether dialect classification improves. **Measured or tested:** Dialect classification uses 10-second segments with speaker-disjoint train/validation/test partitions; each validation/test split samples speakers by dialect and the experiment repeats 250 random subsets. Retrieval-based voice conversion is compared with frequency masking and segment-removal… **Limit:** Dialect data, target speaker, conversion fidelity, train/test speaker split, and classifier architecture bound the claim; a higher test score does not establish that all dialect cues survived conversion.

**Where this stops.** Reverberation is not just additive stationary noise; its delay pattern depends on room geometry and position. Channel normalization can remove useful speaker or environment information along with nuisance coloration. A sensor that works in quiet laboratory placement is not automatically a replacement for ordinary audio in daily use.

**Evidence scope.** This section reflects only the reviewed papers listed above. D2 records reflect the official abstract; D3 records reflect the full paper text. Neither is an independent reproduction.

**Open question.** What changes when these methods face new speakers, rooms, languages, or phone channels outside the reviewed studies?

## Closing note

This essay maps recurring speech problems, shortcuts, and design moves. It is not a leaderboard. Every paper link and depth tag shows what was read, without turning author-reported numbers into independent reproductions.
