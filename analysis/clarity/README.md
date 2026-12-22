# Clarity log for the site (CLARITY-BRIEF)

`scripts/site/clarity_audit.py` reads every page in `publish/` and checks the site's own sentences: at most 20 words,
no vague words or cliches from the brief's list. It writes `site-audit.json` (per page: sentence count, pass, any
offenders). Paper records keep their own words and are not audited; each card carries an "In plain words" line we wrote.

Per-page notes (what was rewritten, which terms are defined on first use):

| Page | Source of the words | Rewritten | Terms defined on the page |
|---|---|---|---|
| index.html | written new from the data files | all (new) | speech chain, D1/D2/D3, abstract, signal |
| icassp.html | old landing (build_page.py) and `data/icassp-2026-themes.json` | all; method labels from the data renamed ("adversarial / robust / privacy" → "attacks, robustness, privacy") | speech recognition, speech enhancement, self-supervised, large language model, diffusion |
| evidence.html | the artifact and execution audit reports | all (new) | paper-reported, the ladder of checks |
| course.html | `course_spine.py` | every section cut to ≤ 20-word sentences; "topology" kept as the old name and explained; the five-second caption example kept | signal, signal processing, ASR, streaming, diarization, spectrum, Hz, self-supervised, generative, deepfake, word error rate |
| themes.html | taxonomy names | door questions written new | theme, part |
| theme-1.html | taxonomy + essay 01 | intro (7 sentences), 4 parts (about 45 sentences), 16 plain paper lines | vocal folds, Hz, sample, echo, pitch F0, harmonics, formants, source, filter, gesture, coarticulation, MRI, aliasing, window, reverberation, clipping |
| theme-2.html | taxonomy + essay 02 | intro (6), 5 parts (about 45), 20 plain paper lines | noise, mask, separation, dB, tone band, learned model, blind separation, target speaker extraction, beamformer, delay, echo cancellation, packet, intelligibility, cochlear implant |
| theme-3.html | taxonomy + essay 03 | intro (6), 4 parts (about 40), 16 plain paper lines | ASR, frame, candidate, word error rate, acoustic score, language score, pronunciation, adapter, alignment, filler, context biasing, open vocabulary |
| theme-4.html | taxonomy + essay 04 | intro (6), 4 parts (about 40), 16 plain paper lines | prosody, intent, turn, LLM, pitch line, paralinguistic, probability, dialogue state, backchannel, repair, grounding, speech act |
| theme-5.html | taxonomy + essay 05 | intro (5), 4 parts (about 40), 16 plain paper lines | TTS, vocoder, codec, kbit/s, pronunciation plan, duration, bit, artifact, voice fingerprint, zero-shot, prosody control, latency |
| theme-6.html | taxonomy + essay 06 | intro (5), 4 parts (about 35), 16 plain paper lines | vocal tract, speaker verification, marker, dysarthria, threshold, equal error rate, confound, dementia, EEG, EMG, listener effort, consent |
| theme-7.html | taxonomy + essay 07 | intro (5), 4 parts (about 35), 16 plain paper lines | low-resource language, label, code-switching, dialect, transfer, language identification, self-training, confidence, prompt, corpus, accent, average error |
| theme-8.html | taxonomy + essay 08 | intro (6), 5 parts (about 45), 19 plain paper lines | benchmark, spoofing, real-time factor, audit trail, mean opinion score, calibration, distribution shift, fallback, pruning, replay attack, anti-spoofing, watermark, contest |

Vague words removed in the theme-1 rewrite: "pressure" (used in the essays for "the problem"), "move", "boundary",
"instantiate", "undifferentiated variable", "violate its assumptions" → the specific cause ("a body, room or device
breaks those assumptions").

Across themes 2-8 the essays' template words were replaced throughout: "ordinary pressure" → the concrete situation
(a cafe, a smart home, a bank line); "the recurring move" → what the papers actually do; "boundary" → where the method
stops working; "neighbor test", "instantiate", "D2/D3 support" → plain statements of what was read. Each theme's
numbers come from a stated formula or are labelled as made up for the drawing; the taxonomy counts are counted.
