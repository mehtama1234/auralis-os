# Speech Verification Lab: Zero-GPU Reproducible Experiments

**Runner:** `lab/run_speech_lab.py` (`python3-stdlib-zero-gpu`)  
**Experiments:** 8 (1 per theme)  
**Deterministic SHA-256:** `f86dcfe59fec9581eb93b5a8c3c36883a34048b2b2406f5bfa93b41447b49446`

> **Evidence boundary:** These are controlled, zero-GPU first-principles verification experiments. They verify mechanism tradeoffs directly and do not rerun external conference papers' proprietary datasets.

## 1. Window length vs. frequency separation (400 Hz and 480 Hz tones)

- **Theme:** `sound-and-production`
- **Method:** Synthesized two equal tones (400 Hz, 480 Hz) at 8 kHz with Hann windows of 10, 25, and 64 ms.
- **Measured finding:** A 10 ms window merges both tones into one peak; 25 ms and 64 ms windows resolve both.

| window_ms | samples | bin_spacing_hz | peaks_found_hz | resolved_both_tones |
|---|---|---|---|---|
| 10 | 80 | 100.0 | [500.0] | False |
| 25 | 200 | 40.0 | [440.0] | False |
| 64 | 512 | 15.6 | [406.2, 484.4] | True |

## 2. Spectral-gating noise suppression across 0, 5, and 10 dB SNR

- **Theme:** `listening-and-separation`
- **Method:** Mixed a 3-formant synthetic vowel with Gaussian noise and ran 64-sample overlap-add spectral gating.
- **Measured finding:** Spectral gating improved SNR by 4.43 dB at 0 dB input and 3.88 dB at 10 dB input.

| input_snr_db | output_snr_db | snr_gain_db |
|---|---|---|
| 0.07 | 4.5 | 4.43 |
| 5.1 | 8.7 | 3.6 |
| 10.03 | 13.91 | 3.88 |

## 3. Identical 10% WER with 0% vs. 100% critical-entity failure

- **Theme:** `recognition-and-alignment`
- **Method:** Computed exact Levenshtein WER and critical-entity error on two 20-word medical transcripts.
- **Measured finding:** Both transcripts score 10.0% WER (2 edits in 20 words), yet critical-entity error jumps from 0.0% to 100.0%.

| case | ref_words | word_edits | wer_pct | critical_entity_error_pct |
|---|---|---|---|---|
| Filler-only omissions | 20 | 2 | 10.0 | 0.0 |
| Drug name and dose errors | 20 | 2 | 10.0 | 100.0 |

## 4. Acoustic silence timers vs. semantic turn detection (200 simulated turns)

- **Theme:** `meaning-and-interaction`
- **Method:** Simulated 200 turns where 55% contain mid-sentence pauses (250-950 ms) and measured false cuts vs. lag.
- **Measured finding:** A 300 ms timer cuts off 48.5% of turns; semantic detection drops false cuts to 7.0% at 310.0 ms lag.

| policy | false_interrupt_pct | response_lag_ms |
|---|---|---|
| Acoustic timer (300 ms) | 48.5 | 300.0 |
| Acoustic timer (700 ms) | 16.5 | 700.0 |
| Acoustic timer (1200 ms) | 0.0 | 1200.0 |
| Semantic turn detector (250 ms) | 7.0 | 310.0 |

## 5. Neural audio codec frame rate vs. bitrate and context length (8 codebooks, 10-bit)

- **Theme:** `voice-generation-and-control`
- **Method:** Computed exact kbps and tokens per minute at 12.5, 25, 50, and 75 Hz with 8 10-bit RVQ codebooks.
- **Measured finding:** Dropping frame rate from 75 Hz to 12.5 Hz cuts audio context from 36,000 to 6,000 tokens per minute (6x reduction).

| codec_class | frame_rate_hz | codebooks | bitrate_kbps | tokens_per_minute |
|---|---|---|---|---|
| Mimi-class (12.5 Hz) | 12.5 | 8 | 1.0 | 6000 |
| Low-rate RVQ (25 Hz) | 25.0 | 8 | 2.0 | 12000 |
| Mid-rate RVQ (50 Hz) | 50.0 | 8 | 4.0 | 24000 |
| EnCodec-class (75 Hz) | 75.0 | 8 | 6.0 | 36000 |

## 6. Pooled average error vs. atypical-speech subgroup disparity (1,000 utterances)

- **Theme:** `people-variation-and-health`
- **Method:** Evaluated an 850/150 split where standard speech has 3.5% error and atypical speech has 23.3% error.
- **Measured finding:** A 6.5% pooled average masks a 23.3% error rate on atypical speech (6.7x worse than standard speech).

| group | utterances | errors | error_rate_pct |
|---|---|---|---|
| Standard speech (85% of set) | 850 | 30 | 3.5 |
| Atypical speech (15% of set) | 150 | 35 | 23.3 |
| Pooled headline average | 1000 | 65 | 6.5 |

## 7. Self-training confidence threshold vs. regional-accent retention (1,000 clips)

- **Theme:** `languages-accents-and-resources`
- **Method:** Simulated 700 standard and 300 regional clips filtered at 0.50, 0.75, and 0.90 confidence.
- **Measured finding:** Raising the filter from 0.50 to 0.90 lifts label accuracy to 98.7% but cuts regional-accent share from 28.7% to 2.6%.

| confidence_threshold | clips_kept | label_accuracy_pct | regional_accent_share_pct |
|---|---|---|---|
| 0.5 | 980 | 85.2 | 28.7 |
| 0.75 | 720 | 91.7 | 12.6 |
| 0.9 | 227 | 98.7 | 2.6 |

## 8. Spoof-detection EER and threshold drift under phone-codec shift (2,000 trials)

- **Theme:** `evaluation-deployment-and-consequence`
- **Method:** Swept decision thresholds on 1,000 genuine + 1,000 spoof scores, then re-evaluated under codec shift.
- **Measured finding:** Clean EER is 1.15% at threshold 0.01; under phone-codec shift, false-accept rate jumps to 4.6% and false-reject rate to 8.3%.

| condition | threshold | far_pct | frr_pct | eer_or_avg_pct |
|---|---|---|---|---|
| Clean calibration set | 0.01 | 1.2 | 1.1 | 1.15 |
| Phone-codec score shift (same threshold) | 0.01 | 4.6 | 8.3 | 6.45 |
