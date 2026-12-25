# Why Your Own Voice Sounds Like a Stranger in a Tiled Bathroom

> **Lecture 1 of 8** · **Theme ID:** `sound-and-production` · **Fundamental Limit:** Missing physical information

## 1. The Everyday Puzzle

Record yourself reading one sentence in a quiet bedroom. Then read the exact same sentence in a tiled bathroom on a cheap phone. Play both clips back. Your voice sounds bright and clear in the bedroom, yet hollow and blurry in the bathroom.

Nothing changed inside your throat. What changed is the physical path between your vocal folds and the tiny sensor inside your phone.

A microphone never hears your voice by itself. It only measures one single stream of air pressure moving back and forth. By the time air hits the microphone, four separate physical events have already blended into one wave:
- Your throat creates the raw buzz.
- Your tongue, lips, and jaw shape that buzz into vowels and consonants.
- Hard walls bounce delayed copies of your voice back into the room.
- The microphone and phone wire boost some tones and cut off others.

**Why simple shortcuts fail:** If software treats a recording as a flat list of numbers, it cannot tell which change came from your mouth and which change came from the tile wall.

**The core move:** Split the recording back into its physical causes—voice buzz, mouth shape, time window, and room path.

**The hard tradeoff:** Every physical model makes assumptions about bodies, rooms, and sensors. When a real room or speaker breaks those assumptions, the model can guess wrong.

---

## 2. Four Physical Questions That Shape Every Recording

### Why Your Throat Makes a Buzz While Your Mouth Writes the Vowels
*Subtheme: Making a physical sound*

Two physical parts work together every time you speak:
- **Periodic vocal-fold source:** Your vocal folds open and close rapidly as air leaves your lungs. That steady beat sets your voice pitch, though its exact timing shifts slightly from moment to moment.
- **Vocal-tract filtering:** Your tongue, lips, jaw, and throat change the shape of the air tube above your vocal folds. That shape strengthens some tones and weakens others, which is how listeners tell an "ee" from an "oo."

**What researchers tested at INTERSPEECH 2025:**
- **[Avian Biphonic Vocalization Modeling](https://www.isca-archive.org/interspeech_2025/a25_interspeech.html):** Can a computer model of two sound sources and a shifting airway explain how songbirds produce two tones at once? Researchers varied windpipe length, opening width, and beak angle in pressure simulations and compared peak tones against house-sparrow and domestic-canary calls. The result stays bound to bird anatomy and the specific recordings used, not human speech.
- **[Static and Dynamic Physical Vocal-Tract Models](https://www.isca-archive.org/interspeech_2025/arai25_interspeech.html):** How can students feel and hear how mouth shape creates vowels? The author built two physical models: a fixed dummy head for one vowel and a moving block model driven by cams that changes shape live. This is a two-page teaching demonstration rather than a measured match to real human speech.
- **[Sound Radiation from the Vocal-Tract Wall](https://www.isca-archive.org/interspeech_2025/birkholz25_interspeech.html):** Some sound leaks straight through your neck and cheek walls during closed consonants. Researchers modeled each airway section as a damped spring and fitted wall stiffness to voice recordings from six speakers. The claim stays limited to those six speakers, selected vowels and consonants, and one tested tone range.
- **[Wall Coverings on 3D-Printed Vocal-Tract Models](https://www.isca-archive.org/interspeech_2025/birkholz25b_interspeech.html):** Hard 3D-printed airway replicas vibrate on their own and add fake tones to lab measurements. Researchers wrapped printed ten-vowel models in sound-absorbing fabric or buried them in sand to quiet the plastic walls. Both covers made lab readings cleaner and more repeatable, though a quieter plastic tube still does not equal living human tissue.

---

### Why Your Tongue Starts the Next Sound Before Finishing the Last One
*Subtheme: Coordinating moving speech parts*

- **Articulatory coordination:** Speech is not a row of separate, isolated sounds. Your tongue, lips, and jaw overlap their movements, so each sound physically bends the sound before and after it.

**What researchers tested at INTERSPEECH 2025:**
- **[Reconstructing the Full Vocal-Tract Outline from Real-Time MRI](https://www.isca-archive.org/interspeech_2025/azzouz25_interspeech.html):** Can software guess the exact shape of a speaker's entire mouth and throat from audio alone? Using real-time magnetic scans of speaking throats, the model tracked the full airway outline within 1.65 millimeters on average, nearly matching the 1.62-millimeter scan pixel size. The accuracy stays limited to the tested speakers, scan setup, and speaking styles.
- **[Predicting Mouth Motion in Low-Data Settings](https://www.isca-archive.org/interspeech_2025/bandekar25_interspeech.html):** Direct throat scans are rare and costly, so small speech datasets struggle to learn mouth movement. Researchers trained a model first on three simpler clues—speech sounds, mouth-position tags, and key moving parts—so it needed no extra helper tool later. Gains were author-reported on one language and speaker set, and predicted motion is not direct imaging.
- **[Modeling S-Shaped Tongue Transitions in Syllables](https://www.isca-archive.org/interspeech_2025/berthommier25_interspeech.html):** Why do vowel tones trace smooth S-shaped curves across a middle consonant? Researchers generated 75 vowel-consonant-vowel syllables across five vowels and four consonant shapes, separating smooth vowel motion from consonant closure. The synthetic curves matched classic human measurements, yet matching a curve does not show that human brains use the exact same motor plan.
- **[Fast Speech and Dropped Sounds in French](https://www.isca-archive.org/interspeech_2025/bodur25_interspeech.html):** When people talk fast in casual chat, why do whole syllables shrink or vanish? Analyzing 112,346 oral vowels from eight hours of casual French conversation, researchers found 6,373 vowels inside reduced sequences tied to both speaking speed and mouth-space size. The finding holds for those French speakers and casual tasks, leaving other languages open.

---

### Why You Cannot Measure Fast Consonants and Fine Pitch at the Exact Same Moment
*Subtheme: Representing a changing signal*

Before software can understand a voice, it must chop the air wave into short snapshots and store them as numbers. Three rules govern that step:
- **Local frequency content:** Cutting audio into short windows reveals which tones are active at each moment, separating voice pitch from room hiss.
- **Multiple time scales:** A sharp "p" or "t" burst lasts a few thousandths of a second, while a rising question tone lasts half a second. One single window size cannot capture both cleanly.
- **Sampling and quantization:** Digital audio keeps only a fixed number of snapshots per second at fixed loudness steps. Any detail finer than those steps is gone forever.

**What researchers tested at INTERSPEECH 2025:**
- **[Helping Speech Recognition on Small Children's Datasets](https://www.isca-archive.org/interspeech_2025/ankita25_interspeech.html):** Children have higher voices and shorter throats, which breaks recognizers trained on adults when data is scarce. By normalizing child sound features and adding vocal-fold activity clues, the team cut character errors by 40% relative to their baseline. The evidence is limited to that specific child dataset and does not establish transfer to new schools, ages, or microphones.
- **[How Second-Language Learners Track Shifting Vowels](https://www.isca-archive.org/interspeech_2025/bakkouche25b_interspeech.html):** English vowels do not sit still; their tone glides from start to finish. Researchers tested whether second-language learners use that inner tone glide as their skill and immersion grow. The result is bounded to the tested learner group and vowel contrasts, not every native language.
- **[Rebuilding Missing High Tones in Narrow Recordings](https://www.isca-archive.org/interspeech_2025/bao25_interspeech.html):** Old phone lines cut off high tones, making "s" and "f" sounds blur together. Researchers trained a tone-map network to rebuild the missing upper band on French read speech using fewer parameters and less compute. Results were author-reported on French LibriSpeech and remain untested across other languages.
- **[EMOPARKNZ: Emotional Speech from Speakers with Parkinson's Disease](https://www.isca-archive.org/interspeech_2025/bendom25_interspeech.html):** Parkinson's disease softens voice loudness and flattens pitch, making emotions hard to read. Researchers recorded 13 New Zealand English speakers with Parkinson's across five emotions; 22 local listeners identified the right emotion 63% of the time. The small 13-speaker sample bounds what can be generalized across disease stages or regions.

---

### Why Walls, Phone Wires, and Cheap Mics Rewrite Your Voice
*Subtheme: Changing the path from source to sensor*

Three outside forces alter a voice before it ever reaches software:
- **Reverberant room mixture:** Direct sound reaches the microphone first, followed by delayed copies bouncing off walls and ceilings. Those late copies overlap the next syllable and blur word edges.
- **Microphone and channel coloration:** A cheap mic or compressed phone line boosts some tones, clips loud shouts, and drops quiet high-pitched sounds.
- **Non-airborne speech sensing:** Neck vibration sensors, lip cameras, or throat pads can capture speech in heavy wind or noise, yet they measure body motion rather than full airborne sound.

**What researchers tested at INTERSPEECH 2025:**
- **[Language and Gender Gaps in Phone and Neural Audio Compressors](https://www.isca-archive.org/interspeech_2025/altwlkany25_interspeech.html):** Do phone networks and modern audio compressors degrade some voices more than others? Researchers ran 2,061,600 VoxForge clips across 17 languages and 75,600 TIMIT clips through phone, internet-call, and neural compressors, scoring quality across languages and genders. Quality shifted by language and gender group, though why those gaps appear in live networks remains open.
- **[AISHELL-5: Recording Real Multi-Speaker Speech Inside Moving Cars](https://www.isca-archive.org/interspeech_2025/dai25c_interspeech.html):** Lab recordings fail inside cars filled with road rumble, engine hum, and four passengers talking at once. Researchers released an open Mandarin in-car dataset pairing close reference mics with far door mics under real driving conditions. Because it covers one language and specific car layouts, it does not settle which cleaner works best in every vehicle.
- **[Voxplorer: Inspecting Voice Datasets Visually](https://www.isca-archive.org/interspeech_2025/deluca25_interspeech.html):** Hidden recording flaws—such as one bad microphone or loud room—often hide inside huge voice datasets. Researchers built an interactive visual dashboard to filter and plot voice measurements so teams can spot odd clusters. What a viewer sees still depends on which measurements and plot settings they choose.
- **[Separating Dialect from Speaker Voice with Voice Conversion](https://www.isca-archive.org/interspeech_2025/fischbach25_interspeech.html):** When a dialect dataset has few speakers, software memorizes individual voices instead of the regional accent. Researchers converted 10-second clips into one shared target voice across 250 random speaker-separated splits before classifying dialects. Accuracy rose on those splits, yet higher scores do not guarantee that every subtle dialect cue survived conversion.

---

## 3. Hands-On Verification Lab (`labs/lab01_sound_bodies_rooms.py`)

**What we tested:** Two steady tones sit close together at 400 Hz and 480 Hz. We sliced the exact same signal with three different window lengths to test the **information** limit.

**Measured takeaway:** A short 10-millisecond window blurs both tones into one single false peak at 500.0 Hz. A 25-millisecond window still merges them into one peak at 440.0 Hz. Only the 64-millisecond window separates both tones clearly (406.2 Hz and 484.4 Hz).

| Window length (ms) | Audio samples | Tone spacing (Hz) | Peaks found (Hz) | Separated both tones? |
|---:|---:|---:|---|---|
| 10 | 80 | 100.0 | 500.0 | No |
| 25 | 200 | 40.0 | 440.0 | No |
| 64 | 512 | 15.6 | 406.2, 484.4 | Yes |

**Why this matters:** Short windows catch fast consonant snaps but blur close pitch tones. Long windows separate close tones but smear fast consonants. Every speech system must pick a tradeoff.

---

## 4. Research Momentum (`data/arxiv-speech-velocity.json`)

- **Topic slice:** Acoustics, rooms, and front-ends
- **Preprint counts (measured by query):** 2024 = **160**, 2025 = **187** (+16.9%), 2026 = **221** (+18.2%)
- **Boundary:** Preprint counts track research activity, not peer-reviewed acceptance or real-world product use.

---

## 5. Where Academia, Labs, and Products Pull Apart

### Learned Sound Front-Ends and Neural Audio Codecs
- **Problem:** Hand-tuned tone maps drop fine timing and pitch clues that newer models want.
- **Academia:** Papers test learned filters against classic tone maps on pitch and background noise.
- **Industrial labs (Descript, Google Research, Kyutai, Meta FAIR):** Labs release neural audio compressors such as EnCodec, DAC, SoundStream, and Mimi as shared audio inputs.
- **Products (Cartesia, Deepgram):** Live voice services still use fast classic tone maps for speech-to-text, while saving neural compressors for voice generation.
- **The gap:** Labs push end-to-end neural audio tokens, yet fast live transcription still prefers cheap, predictable tone frames.
- **Open limits:** Learned front-ends need more compute and can fail on microphones they never saw in training.

### Wearable and Multi-Sensor Voice Capture
- **Problem:** One distant microphone breaks down in wind, traffic, and crowded rooms.
- **Academia:** Researchers pair microphones with bone-conduction sensors, throat pads, and lip cameras to isolate one talker.
- **Industrial labs (Meta Reality Labs):** Teams release multi-microphone datasets recorded from smart glasses and earbuds.
- **Products (Apple, Meta Reality Labs):** Smart glasses and earbuds run on-chip microphone arrays for voice isolation and hearing support.
- **The gap:** Academic studies often assume microphones sit still on a table, while wearable sensors turn constantly with a user's head.
- **Open limits:** Tiny batteries and ear-canal fit cap how many sensors and how much compute can run on-device.

### Physics-Guided Room and Channel Modeling
- **Problem:** Simple random room simulations miss real wall bounce, talker head direction, and phone compression damage.
- **Academia:** Papers combine room physics equations with neural networks to match real acoustic spaces.
- **Industrial labs (Google Research, Microsoft Research):** Labs simulate thousands of rooms to train noise and echo cleaners.
- **Products (Krisp, NVIDIA):** Meeting tools rely on measured room profiles and live adaptive echo cancelers during calls.
- **The gap:** Simulated rooms look clean in papers, yet real glass-walled conference rooms still break echo cancelers.
- **Open limits:** Unseen rooms and cheap laptop microphones still create mismatch.

---

## 6. Verified Local Source Files Cited
- `reports/blogs/01-sound-bodies-rooms-and-recording.md`
- `data/speech-first-principles-taxonomy.json`
- `data/speech-subtheme-syntheses.json`
- `data/speech-trends.json`
- `data/arxiv-speech-velocity.json`
- `data/exports/lab-verification-results.json`
