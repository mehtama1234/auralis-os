# speech-conferences-2026 — Why is it hard for a talking machine to change tone without garbling the words?

# Deep Survey 5/8: Creating speech while keeping the right things fixed

> **Theme ID:** `voice-generation-and-control` · **INTERSPEECH 2025 placements:** 95 (55 D3 full-paper) · **Primary local essay:** `reports/blogs/05-creating-speech-while-keeping-the-right-things-fixed.md`

## 1. First-Principles Problem & Tradeoff

- **Core question:** How can a system produce intelligible speech while controlling content, identity, timing, style, and naturalness separately?
- **Ordinary problem:** A useful synthetic voice must say the requested content, sound like the intended speaker or style, and remain understandable as it changes over time.
- **Failed shortcut:** Copying a recording or predicting samples directly entangles words with identity, pitch, rhythm, and recording conditions, making controlled change difficult.
- **Recurring move:** Represent or condition distinct factors, generate a time-consistent waveform or acoustic sequence, and evaluate each requested property separately.
- **Core tradeoff:** Factor separation is rarely perfect: changing identity can change content, style controls can sound artificial, and a plausible voice can be misused.

## 2. Subthemes, Concepts & Named INTERSPEECH 2025 Paper Case Studies

| Subtheme | IS25 Reviewed | D3 Full-Paper | D2 Abstract | Mapped Concepts |
|---|---:|---:|---:|---|
| **Turning language into a timed speech plan** (`content-planning`) | 15 | 10 | 5 | Text-to-speech planning |
| **Producing or compressing audible detail** (`waveform-and-codec-generation`) | 14 | 8 | 6 | Waveform synthesis, Intelligibility versus naturalness |
| **Changing who sounds like the speaker** (`identity-and-conversion`) | 30 | 17 | 13 | Speaker identity representation, Voice conversion, Unseen-speaker synthesis |
| **Changing style, timing, and response behavior** (`expression-and-interactive-control`) | 36 | 20 | 16 | Prosody control, Style and emotion control, Interactive generation latency |

### Subtheme: Turning language into a timed speech plan (15 IS25 papers: 10 D3, 5 D2)

**Concepts (sub-subthemes) & boundaries:**
- **Text-to-speech planning:** Choose pronunciation, durations, pitch targets, and acoustic details before or while producing the waveform so written content becomes speakable.

**Named INTERSPEECH 2025 paper case studies (verified local records):**
- **[Non-Standard Accent TTS Support via Large Multi-Accent Frontend Pronunciation Knowledge Transfer](https://www.isca-archive.org/interspeech_2025/berger25_interspeech.html)** (`D3`): Transfer pronunciation knowledge from a large multi-accent frontend and measure how much target-accent data is needed as source accents vary in similarity. *Measured/tested:* The multi-accent pronunciation frontend is tested on EDI and LDS1 accents against uni-accent baselines using word-boundary, prosodic-boundary, and word accuracy for seen and unseen tokens. The paper reports multi-accent accuracy near the uni-accent baseline, with seen-word scores above 99% and… *Where it stops:* Accuracy is reported for the studied accents, frontend labels, and datasets; transfer to other languages, voices, and synthesis backends remains unestablished.
- **[Accelerating Diffusion-based Text-to-Speech Model Trainingwith Dual Modality Alignment](https://www.isca-archive.org/interspeech_2025/choi25c_interspeech.html)** (`D3`): Align hidden states using both text-guided and speech-guided objectives so the diffusion process starts with more useful semantic structure. *Measured/tested:* The diffusion TTS model is trained on approximately 585 hours of multi-speaker LibriTTS and evaluated on the 2.2-hour LibriSpeech-PC test-clean set. WER measures intelligibility and speaker similarity is measured against the F5-TTS Small baseline; the paper reports comparisons for the… *Where it stops:* The text/speech encoders, datasets, diffusion schedule, and quality measures bound the claim; hardware cost and new languages remain open.
- **[Scheduled Interleaved Speech-Text Training for Speech-to-Speech Translation with LLMs](https://www.isca-archive.org/interspeech_2025/futami25_interspeech.html)** (`D3`): Interleave aligned text and speech units during training, then gradually reduce the text proportion so the model moves toward speech output. *Measured/tested:* We conduct experimental evaluations by fine-tuning LLaMA3.2-1B for S2ST on the CVSS dataset. *Where it stops:* CVSS, unitizer, schedule, model size, and languages bound the result; naturalness, speaker identity, and unseen domains need separate tests.
- **[Code Mix TTS: An Approach to Infer Human Like Speech for Multi-Lingual Input Texts](https://www.isca-archive.org/interspeech_2025/gourav25_interspeech.html)** (`D3`): Infer code-mixed speech from multilingual text without requiring additional training data or fine-tuning. *Measured/tested:* We have come a far way in terms of producing high quality, human like audios for given input texts using TTS or Text to Speech Systems. *Where it stops:* The paper's method and evaluation details are bounded by the selected TTS system, languages, and automated metric; human listening, pronunciation accuracy, and unseen language pairs remain open.

### Subtheme: Producing or compressing audible detail (14 IS25 papers: 8 D3, 6 D2)

**Concepts (sub-subthemes) & boundaries:**
- **Waveform synthesis:** Generate fine-grained samples conditioned on a coarser acoustic plan, reconstructing the periodic and noisy detail listeners hear as voice.
- **Intelligibility versus naturalness:** Treat ease of understanding and human-likeness as related but distinct targets that need separate tests.

**Named INTERSPEECH 2025 paper case studies (verified local records):**
- **[DS-Codec: Dual-Stage Training with Mirror-to-NonMirror Architecture Switching for Speech Codec](https://www.isca-archive.org/interspeech_2025/chen25p_interspeech.html)** (`D3`): Train in two stages: first use a mirror architecture to stabilize the codebook, then switch to a stronger non-mirror decoder while preserving the learned quantizer. *Measured/tested:* We conduct extensive experiments and ablation studies to evaluate the effectiveness of our training strategy and compare the performance of the two architectures. *Where it stops:* The speech data, bitrate/downsampling setting, discriminators, metrics, and baselines bound the result; reconstruction quality does not by itself prove usefulness for every TTS or speech-language-model task.
- **[AF-Vocoder: Artifact-Free Neural Vocoder with Global Artifact Filter](https://www.isca-archive.org/interspeech_2025/chen25q_interspeech.html)** (`D3`): Add a learnable frequency-domain artifact filter that imposes explicit control over which spectral components pass. *Measured/tested:* In this paper, we propose AF-Vocoder, a novel GAN-based vocoder that can synthesize high-fidelity speech with fewer artifacts. *Where it stops:* Datasets, speaker coverage, artifacts, and listening protocol define the claim; real-time hardware cost and unseen languages remain open.
- **[Vocoder-Projected Feature Discriminator](https://www.isca-archive.org/interspeech_2025/kaneko25b_interspeech.html)** (`D3`): Project generated acoustic features through a vocoder and discriminate in a vocoder-feature space, retaining waveform-relevant feedback with lower time-domain overhead. *Measured/tested:* Vocoder-Projected Feature Discriminator is evaluated on VCTK and LibriTTS using UTMOS, DNSMOS, Whisper-large-v3 CER, Resemblyzer SECS, training time, and peak memory. Ablations vary discriminator upsampling depth, pretraining/freezing, and alternative acceleration strategies; the main subjective… *Where it stops:* Vocoder choice, feature projection, training compute, VC data, and perceptual evaluation determine the result; a reported quality gain does not establish universal TTS or VC superiority.
- **[BitTTS: Highly Compact Text-to-Speech Using 1.58-bit Quantization and Weight Indexing](https://www.isca-archive.org/interspeech_2025/kawamura25_interspeech.html)** (`D3`): Train with quantization present and pack groups of ternary-like weights into compact integer indices so the model learns to tolerate the reduced precision and storage format. *Measured/tested:* In this case, most of 32-bit model parameters are quantized to ternary values {-1, 0, 1}. *Where it stops:* Hardware, model architecture, bitrate/precision, speech data, and quality metrics bound the result; smaller storage does not automatically mean lower latency or energy on every device.

### Subtheme: Changing who sounds like the speaker (30 IS25 papers: 17 D3, 13 D2)

**Concepts (sub-subthemes) & boundaries:**
- **Speaker identity representation:** Capture stable voice traits that let a system preserve or imitate who is speaking across different words and sessions.
- **Voice conversion:** Transform the acoustic realization toward a target voice while trying to preserve linguistic timing and content.
- **Unseen-speaker synthesis:** Use a voice description or brief enrollment to synthesize a speaker not represented by a dedicated model.

**Named INTERSPEECH 2025 paper case studies (verified local records):**
- **[VoxAging: Continuously Tracking Speaker Aging with a Large-Scale Longitudinal Dataset in English and Mandarin](https://www.isca-archive.org/interspeech_2025/ai25_interspeech.html)** (`D3`): Build a longitudinal English/Mandarin resource and measure how aging changes verification evidence. *Measured/tested:* VoxAging contains 293 speakers with longitudinal English/Mandarin recordings spanning up to about 17 years. Speaker-aging experiments compare ECAPA and ERes2Net verification systems using EER on held-out speaker-recognition conditions and embedding cosine similarity across recordings, with… *Where it stops:* Speaker coverage, language balance, recording channels, gated data, and longitudinal confounding limit causal claims about biological aging.
- **[Towards Better Disentanglement in Non-Autoregressive Zero-Shot Expressive Voice Conversion](https://www.isca-archive.org/interspeech_2025/akti25_interspeech.html)** (`D3`): Improve disentanglement in non-autoregressive zero-shot expressive voice conversion. *Measured/tested:* Evaluation uses ESD, Expresso, and LibriTTS test sets. Objective measures are Whisper-Large-3 WER, Resemblyzer speaker-embedding cosine similarity, Emotion2Vec+ emotion similarity and classification accuracy, and speaker-verification EER; subjective measures are 1–5 naturalness,… *Where it stops:* Enrollment, labels, languages, metrics, and unseen-speaker protocol bound transfer.
- **[REWIND: Speech Time Reversal for Enhancing Speaker Representations in Diffusion-based Voice Conversion](https://www.isca-archive.org/interspeech_2025/biyani25_interspeech.html)** (`D3`): Use time-reversed speech as an augmentation: it removes much of the linguistic structure while retaining speaker-related cues, then use the resulting representations in diffusion-based voice conversion. *Measured/tested:* The effectiveness of the proposed approach is evaluated in the context of state-of-the-art diffusion-based VC models. *Where it stops:* Time reversal may remove more or less information depending on language and model; the experiments do not establish universal speaker/language disentanglement or human identity judgments across populations. No independent reproduction was performed.
- **[DAFMSVC: One-Shot Singing Voice Conversion with Dual Attention Mechanism and Flow Matching](https://www.isca-archive.org/interspeech_2025/chen25d_interspeech.html)** (`D3`): Replace source features with similar target-speaker features, fuse speaker/melody/content through dual attention, and use flow matching to generate the waveform. *Measured/tested:* To address these challenges, we propose DAFMSVC, where the self-supervised learning (SSL) features from the source audio are replaced with the most similar SSL features from the target audio to prevent timbre leakage. *Where it stops:* Singer, song, target-reference duration, feature retrieval, evaluation metrics, and dataset splits bound the result; one-shot similarity does not prove perfect disentanglement or generalization to every unseen singer.

### Subtheme: Changing style, timing, and response behavior (36 IS25 papers: 20 D3, 16 D2)

**Concepts (sub-subthemes) & boundaries:**
- **Prosody control:** Set or predict pitch, duration, energy, and pauses so the same words can sound questioning, emphatic, calm, or urgent.
- **Style and emotion control:** Condition generation on a speaking style or affective target while preserving the requested content.
- **Interactive generation latency:** Produce speech quickly enough for a conversation while preserving continuity and allowing interruption or correction.

**Named INTERSPEECH 2025 paper case studies (verified local records):**
- **[Finding the Human Voice in AI: Insights on the Perception of AI-Voice Clones from Naturalness and Similarity Ratings](https://www.isca-archive.org/interspeech_2025/bakkouche25_interspeech.html)** (`D3`): Collect separate listener judgments of naturalness and similarity and examine which prosodic properties, including dynamic pitch variation, explain the gap. *Measured/tested:* To address this, we conducted two behavioural tasks, evaluating listeners’ ratings of naturalness and similarity for human speech, three AI voice clones (ElevenLabs, StyleTTS-2, XTTS-v2), and a 30% F0 variation condition. *Where it stops:* Listener population, prompts, voices, and rating protocol limit generalization; perceptual association does not establish that changing F0 alone fixes naturalness. No independent reproduction was performed.
- **[Fine-Tuning Text-to-Speech Diffusion Models Using Reinforcement Learning with Human Feedback](https://www.isca-archive.org/interspeech_2025/chen25b_interspeech.html)** (`D3`): Use the diffusion loss as a regularizer inside policy optimization so naturalness improvement remains tied to learned speech structure. *Measured/tested:* We evaluate DLPO on WaveGrad 2, a non-autoregressive diffusion-based TTS model. *Where it stops:* The evidence uses WaveGrad 2 and selected reward predictors; predicted metrics and pairwise preference do not establish broad real-time deployment.
- **[DiEmo-TTS: Disentangled Emotion Representations via Self-Supervised Distillation for Cross-Speaker Emotion Transfer in Text-to-Speech](https://www.isca-archive.org/interspeech_2025/cho25b_interspeech.html)** (`D3`): Distill speaker-independent emotion representations with cluster sampling, perturbation, and separate style/identity conditioning. *Measured/tested:* Cross-speaker emotion transfer is evaluated with five-point naturalness, speaker-similarity, and emotion-similarity MOS, Whisper-Large WER/CER, WavLM speaker cosine similarity, and Emotion2Vec emotion similarity. Twenty participants rate two random samples per emotion for each evaluation speaker;… *Where it stops:* Pretrained encoders, datasets, subjective measures, and cross-speaker coverage bound the conclusion.
- **[VibE-SVC: Vibrato Extraction with High-frequency F0 Contour for Singing Voice Conversion](https://www.isca-archive.org/interspeech_2025/choi25e_interspeech.html)** (`D3`): Separate high-frequency F0 variation with a wavelet transform, then explicitly transfer and control the vibrato component during conversion. *Measured/tested:* Both subjective and objective evaluations confirm high-quality conversion. *Where it stops:* Singers, songs, vibrato ranges, extraction errors, and evaluation conditions limit generalization; explicit control does not guarantee a preferred artistic result.

## 3. Zero-GPU Lab Verification (`labs/lab05_creating_controllable_speech.py`)

- **Experiment:** Neural audio codec frame rate vs. bitrate and context length (8 codebooks, 10-bit)
- **Fundamental limit tested:** `waiting_or_movement`
- **Measured takeaway:** Dropping frame rate from 75 Hz to 12.5 Hz cuts audio context from 36,000 to 6,000 tokens per minute (6x reduction).

| codec_class | frame_rate_hz | codebooks | bitrate_kbps | tokens_per_minute |
|---|---|---|---|---|
| Mimi-class (12.5 Hz) | 12.5 | 8 | 1.0 | 6000 |
| Low-rate RVQ (25 Hz) | 25.0 | 8 | 2.0 | 12000 |
| Mid-rate RVQ (50 Hz) | 50.0 | 8 | 4.0 | 24000 |
| EnCodec-class (75 Hz) | 75.0 | 8 | 6.0 | 36000 |

## 4. Longitudinal arXiv Preprint Velocity (`data/arxiv-speech-velocity.json`)

- **Query slice:** TTS, voice cloning, and neural codecs
- **Counts (`eess.AS` + `cs.SD`):** 2024 = **461**, 2025 = **537** (+16.5%), 2026 = **636** (+18.4%)
- **Evidence boundary:** Preprint volume measures research activity by query, not peer-reviewed acceptance or production adoption.

## 5. Cross-Arena Trends (Academia · Industrial Labs · Production)

### Low-bitrate neural audio codecs as speech tokens (`open-weights` · `accelerating`)
- **Bottleneck solved:** High-rate audio tokens make language models slow and expensive over long conversations.
- **Academia:** INTERSPEECH and ICLR papers split semantic and acoustic tokens down to 12.5–25 Hz.
- **Industrial labs (Descript, Kyutai, Meta FAIR):** Kyutai Mimi, EnCodec, and DAC anchor modern audio LLMs and streaming voice decoders.
- **Production (Alibaba FunAudioLLM, Cartesia):** Low-latency synthesis providers adopt compact tokenizers and state-space decoders for streaming.
- **Academia vs. industry gap:** Ultra-low bitrates look great on clean speech but still lose clarity on music and whispers.
- **Open limits:** Compressing both meaning and fine timbre into one stream remains a hard trade-off.

### Zero-shot and flow-matching streaming TTS (`production-standard` · `converging`)
- **Bottleneck solved:** Old TTS needed hours of studio voice data and sounded flat or slow to start.
- **Academia:** Papers replace multi-step diffusion with flow matching for fast, natural voice cloning.
- **Industrial labs (Alibaba FunAudioLLM, ByteDance Seed, Shanghai Jiao Tong University / Open Community):** CosyVoice 2, Seed-TTS, and F5-TTS clone a voice from seconds of audio with low latency.
- **Production (Cartesia, ElevenLabs, Hexgrad / Open Community):** ElevenLabs, Cartesia, and Kokoro-82M deliver sub-150 ms first-audio synthesis on cloud and CPU.
- **Academia vs. industry gap:** Short-sentence cloning is solved, yet long-form pronunciation of names and acronyms still slips.
- **Open limits:** Instant voice cloning raises direct fraud and consent risks.

### Context-aware expressive and conversational voice synthesis (`open-weights` · `accelerating`)
- **Bottleneck solved:** Sentence-by-sentence TTS sounds like a newsreader, not a person replying in context.
- **Academia:** INTERSPEECH papers condition prosody on dialogue history, emotion labels, and speaking style.
- **Industrial labs (Alibaba FunAudioLLM, Alibaba Qwen, Sesame):** Sesame CSM, CosyVoice 2, and Qwen2.5-Omni generate speech shaped by prior turns.
- **Production (ElevenLabs, OpenAI):** Voice APIs add style instructions, pacing controls, and conversational fill-ins for agents.
- **Academia vs. industry gap:** Expressive voices win short blind tests, yet uncontrolled laughs or sighs annoy callers.
- **Open limits:** Fine-grained control over emphasis and pacing without breaking naturalness stays hard.

## 6. Verified Local Source Files Cited
- `reports/blogs/05-creating-speech-while-keeping-the-right-things-fixed.md`
- `data/speech-first-principles-taxonomy.json`
- `data/speech-subtheme-syntheses.json`
- `data/speech-trends.json`
- `data/arxiv-speech-velocity.json`
- `data/exports/lab-verification-results.json`

---

# Why is it hard for a talking machine to change tone without garbling the words?

> **Status:** `draft_awaiting_meaning_review` · `claims_allowed: false` · **Everyday words:** words, voice, pace, knob, live

## Layer 1 — Everyday Puzzle & Plain Answer
**Puzzle:** Why is it hard for a talking machine to sound excited or switch voices without messing up the words?

In a raw recording, words, voice, and pace are baked into one wave. Turning one knob accidentally bends the others. Splitting speech into separate knobs and compact sound pieces lets a system change pace or voice live while keeping words clear. If a machine only needed to play back one fixed pre-recorded announcement, separate knobs would not be needed.

## 5-Rung Why-Ladder (Fundamental Limit: `waiting_or_movement`)
1. **What changed:** Voice generators separate text planning, speaker identity, style controls, and 12.5 Hz tokens. They stop copying raw waveforms directly.
2. **Why it helps:** Separate controls change style or voice without garbling words. Compact 12.5 Hz tokens also shrink sequence length sixfold for live streaming.
3. **Why that matters:** A raw audio wave tangles words, voice, and timing together, and dense audio frames overwhelm sequence models. Without factor separation and compact tokens, live controllable speech stalls.
4. **Simple picture:** Imagine a music score with separate tracks for lyrics, tempo, and singer. Editing the tempo does not rewrite the lyrics, and compact notation lets the singer sight-read live.
5. **What would disprove it:** Predict 16,000 raw samples per second directly. If that allows live independent voice and style edits, compact tokens are unnecessary.

## Layer 2 — Familiar Example, Break Point & Transfer Check
- **Familiar situation:** Editing a layered graphic file versus editing a flattened photo: with layers, you can change the background color without smudging the text on top.
- **Where the analogy breaks:** Graphic layers separate cleanly, whereas human voice identity, emotion, and pronunciation partially overlap—so pushing a style knob hard can still distort words or enable voice cloning misuse.
- **Boundary / counterexample:** Ultra-low bitrates can blur whispers, singing, or fine timbre, and instant voice cloning raises direct consent and fraud risks.
- **Transfer puzzle:** A voice team builds a live tutoring bot using a 75-frame-per-second sound tokenizer and hits slow replies after two minutes of chat. Dropping to 12.5 frames per second cuts tokens sixfold. What risk must they test after shrinking the tokens? *Predict what breaks and name the missing first-principles guard.*
  - *Strong answer:* Identifies the compression trade-off: 6x fewer tokens speed up live replies, yet fine voice timbre, whispers, or rare consonant clarity can degrade and must be tested separately.
  - *Common misconception:* Assumes shrinking tokens sixfold only speeds up the model with zero effect on voice quality.

## Layer 3 — Technical Names & Provenance
- **Technical names:** **Factor disentanglement** (Separating words, speaker voice, and pace into independent knobs.), **Low-bitrate neural audio codec (12.5 Hz)** (Packing speech into six times fewer compact pieces per minute so live models keep up.), **Zero-shot voice cloning / flow matching** (Copying a speaker's voice knob from a few seconds of audio while generating new words fast.)
- **Source:** `research/deep-surveys/05-creating-controllable-speech.md` (SHA-256: `856adb320f185de4…`)
- **What proof does not establish:** Pinned to Essay 5 (reports/blogs/05-creating-speech-while-keeping-the-right-things-fixed.md, 95 INTERSPEECH 2025 placements) and Lab Exp 5 (codec token budget).
