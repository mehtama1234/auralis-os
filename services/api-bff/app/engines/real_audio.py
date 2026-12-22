"""Real PCM/WAV DSP Engine (Python stdlib only — zero GPU, zero heavy dependencies).

Implements:
- Deterministic 16-bit mono PCM WAV synthesis (`dual_tone_noisy`, `speech_cadence`)
- Real STFT / Cooley-Tukey radix-2 FFT + spectral-gating noise reduction
- Real 8 kHz telephony downsampling + G.711 mu-law 8-bit companding + upsampling
- Real 20 ms live WebSocket PCM frame energy (dBFS), zero-crossing rate, and VAD
"""

from __future__ import annotations

import base64
import cmath
import io
import math
import struct
import wave
from typing import Any, Literal

SampleKind = Literal["dual_tone_noisy", "speech_cadence"]


def _lcg_noise(n: int, seed: int = 20260417) -> list[float]:
    """Deterministic zero-mean pseudo-random noise in [-1.0, 1.0]."""
    state = seed & 0xFFFFFFFF
    out: list[float] = []
    for _ in range(n):
        state = (1664525 * state + 1013904223) & 0xFFFFFFFF
        out.append((state / 2147483648.0) - 1.0)
    return out


def _encode_wav_16bit_mono(samples: list[float], sample_rate: int = 16000) -> bytes:
    """Encode normalized float samples in [-1.0, 1.0] to 16-bit PCM mono WAV bytes."""
    buf = io.BytesIO()
    pcm_ints = [max(-32767, min(32767, int(round(s * 32767.0)))) for s in samples]
    raw = struct.pack(f"<{len(pcm_ints)}h", *pcm_ints)
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(raw)
    return buf.getvalue()


def _decode_wav_mono(wav_bytes: bytes) -> tuple[list[float], int]:
    """Decode a 16-bit (or 8-bit) PCM WAV buffer to mono float samples in [-1.0, 1.0]."""
    buf = io.BytesIO(wav_bytes)
    with wave.open(buf, "rb") as wf:
        channels = wf.getnchannels()
        sampwidth = wf.getsampwidth()
        sample_rate = wf.getframerate()
        n_frames = wf.getnframes()
        raw = wf.readframes(n_frames)

    if n_frames == 0:
        return [], sample_rate

    if sampwidth == 2:
        total = n_frames * channels
        ints = struct.unpack(f"<{total}h", raw[: total * 2])
        if channels == 1:
            samples = [v / 32768.0 for v in ints]
        else:
            samples = [
                sum(ints[i : i + channels]) / (channels * 32768.0)
                for i in range(0, total, channels)
            ]
    elif sampwidth == 1:
        total = n_frames * channels
        vals = raw[:total]
        if channels == 1:
            samples = [(b - 128) / 128.0 for b in vals]
        else:
            samples = [
                sum((vals[i + c] - 128) for c in range(channels)) / (channels * 128.0)
                for i in range(0, total, channels)
            ]
    else:
        raise ValueError(f"Unsupported WAV sample width: {sampwidth} bytes (expected 1 or 2)")

    return samples, sample_rate


def _next_pow2(n: int) -> int:
    p = 1
    while p < n:
        p <<= 1
    return p


def _fft(x: list[complex]) -> list[complex]:
    """Iterative radix-2 Cooley-Tukey FFT (pure Python stdlib)."""
    n = len(x)
    if n <= 1:
        return list(x)

    # Bit-reversal permutation
    out = list(x)
    j = 0
    for i in range(1, n):
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j ^= bit
        if i < j:
            out[i], out[j] = out[j], out[i]

    size = 2
    while size <= n:
        half = size >> 1
        angle = -2.0 * math.pi / size
        w_step = cmath.exp(1j * angle)
        for start in range(0, n, size):
            w = 1.0 + 0.0j
            for k in range(half):
                u = out[start + k]
                v = out[start + k + half] * w
                out[start + k] = u + v
                out[start + k + half] = u - v
                w *= w_step
        size <<= 1
    return out


def _ifft(x: list[complex]) -> list[complex]:
    """Inverse FFT via conjugate symmetry."""
    n = len(x)
    conj = [v.conjugate() for v in x]
    transformed = _fft(conj)
    return [v.conjugate() / n for v in transformed]


def _rms_db(samples: list[float]) -> float:
    if not samples:
        return -96.0
    mean_sq = sum(s * s for s in samples) / len(samples)
    rms = math.sqrt(mean_sq)
    if rms <= 1e-9:
        return -96.0
    return round(20.0 * math.log10(rms), 2)


def generate_sample_wav(
    kind: SampleKind = "dual_tone_noisy",
    duration_s: float = 1.5,
    sample_rate: int = 16000,
) -> bytes:
    """Generate a real 16-bit mono PCM WAV for interactive DSP & telephony experiments.

    - `dual_tone_noisy`: 440 Hz + 510 Hz close tones + deterministic broadband noise (Lab 01 & 02).
    - `speech_cadence`: modulated formant-like speech bursts with realistic pauses + light noise.
    """
    n_samples = max(160, int(round(duration_s * sample_rate)))
    noise = _lcg_noise(n_samples, seed=440510 if kind == "dual_tone_noisy" else 160008)
    samples: list[float] = []

    if kind == "dual_tone_noisy":
        for i in range(n_samples):
            t = i / sample_rate
            # Subtle amplitude envelope so it sounds natural when played back
            env = 0.85 + 0.15 * math.sin(2.0 * math.pi * 2.0 * t)
            tone_a = 0.28 * math.sin(2.0 * math.pi * 440.0 * t)
            tone_b = 0.26 * math.sin(2.0 * math.pi * 510.0 * t)
            broadband = 0.18 * noise[i]
            samples.append(max(-0.98, min(0.98, env * (tone_a + tone_b) + broadband)))
    elif kind == "speech_cadence":
        # Three voiced syllable bursts separated by short pauses (0.10-0.45s, 0.58-0.98s, 1.10-1.42s)
        bursts = [(0.08, 0.44, 145.0, 520.0, 1450.0), (0.56, 0.96, 165.0, 680.0, 1720.0), (1.08, 1.42, 138.0, 460.0, 1280.0)]
        for i in range(n_samples):
            t = i / sample_rate
            val = 0.03 * noise[i]
            for start_s, end_s, f0, f1, f2 in bursts:
                if start_s <= t <= end_s:
                    rel = (t - start_s) / (end_s - start_s)
                    env = math.sin(math.pi * rel) ** 0.7
                    pitch = f0 * (1.0 + 0.06 * math.sin(2.0 * math.pi * 3.5 * t))
                    voiced = (
                        0.32 * math.sin(2.0 * math.pi * pitch * t)
                        + 0.24 * math.sin(2.0 * math.pi * f1 * t)
                        + 0.16 * math.sin(2.0 * math.pi * f2 * t)
                        + 0.09 * math.sin(2.0 * math.pi * 2650.0 * t)
                    )
                    val += env * voiced
            samples.append(max(-0.98, min(0.98, val)))
    else:
        raise ValueError(f"Unknown sample kind: {kind}")

    return _encode_wav_16bit_mono(samples, sample_rate=sample_rate)


def _downsample_bins(avg_mags: list[float], n_bins: int = 32) -> list[float]:
    """Pool magnitude spectrum into `n_bins` evenly spaced bins normalized to [0, 1]."""
    if not avg_mags:
        return [0.0] * n_bins
    total = len(avg_mags)
    pooled: list[float] = []
    for b in range(n_bins):
        lo = int(b * total / n_bins)
        hi = max(lo + 1, int((b + 1) * total / n_bins))
        chunk = avg_mags[lo:hi]
        pooled.append(sum(chunk) / len(chunk))
    peak = max(pooled) if pooled else 1.0
    if peak <= 1e-12:
        return [0.0] * n_bins
    return [round(v / peak, 4) for v in pooled]


def _detect_resolved_peaks(
    avg_mags: list[float],
    sample_rate: int,
    n_fft: int,
    window_ms: int,
) -> list[float]:
    """Find prominent spectral peaks in Hz using true main-lobe spacing for `window_ms`."""
    if len(avg_mags) < 5:
        return []
    max_mag = max(avg_mags)
    if max_mag <= 1e-9:
        return []
    threshold = max_mag * 0.35
    bin_hz = sample_rate / n_fft
    # Minimum resolvable frequency separation scales inversely with window length (Rayleigh limit)
    min_sep_hz = max(35.0, 1000.0 / max(window_ms, 1))

    candidates: list[tuple[float, float]] = []
    for k in range(1, len(avg_mags) - 1):
        if avg_mags[k] >= threshold and avg_mags[k] >= avg_mags[k - 1] and avg_mags[k] >= avg_mags[k + 1]:
            freq = k * bin_hz
            if 60.0 <= freq <= sample_rate * 0.45:
                candidates.append((avg_mags[k], freq))

    # Greedy peak suppression within Rayleigh main-lobe width
    candidates.sort(key=lambda pair: pair[0], reverse=True)
    selected: list[float] = []
    for _, freq in candidates:
        if all(abs(freq - existing) >= min_sep_hz for existing in selected):
            selected.append(round(freq, 1))
        if len(selected) >= 6:
            break
    selected.sort()
    return selected


def process_wav_dsp(
    wav_bytes: bytes,
    window_ms: int = 25,
    gate_strength: float = 0.8,
) -> dict[str, Any]:
    """Run real STFT analysis and spectral-gating noise reduction on a PCM WAV buffer."""
    samples, sample_rate = _decode_wav_mono(wav_bytes)
    if not samples:
        raise ValueError("Empty WAV audio buffer")

    gate_strength = max(0.0, min(1.0, float(gate_strength)))
    window_ms = int(window_ms)
    if window_ms not in (10, 25, 64):
        window_ms = 25

    # Limit analysis duration to 4 seconds for responsive pure-Python execution
    max_samples = sample_rate * 4
    if len(samples) > max_samples:
        samples = samples[:max_samples]

    win_len = max(32, int(round(sample_rate * window_ms / 1000.0)))
    hop = max(16, win_len // 2)
    n_fft = _next_pow2(win_len)
    half_bins = n_fft // 2 + 1

    # Hann window
    hann = [
        0.5 * (1.0 - math.cos(2.0 * math.pi * n / max(1, win_len - 1)))
        for n in range(win_len)
    ]

    # Forward STFT
    frames_spec: list[list[complex]] = []
    frame_starts = list(range(0, max(1, len(samples) - win_len + 1), hop))
    if not frame_starts:
        frame_starts = [0]

    for start in frame_starts:
        buf = [0.0 + 0.0j] * n_fft
        for i in range(win_len):
            idx = start + i
            val = samples[idx] if idx < len(samples) else 0.0
            buf[i] = complex(val * hann[i], 0.0)
        frames_spec.append(_fft(buf))

    n_frames = len(frames_spec)
    # Average input magnitude per bin (0..Nyquist)
    avg_before = [0.0] * half_bins
    for spec in frames_spec:
        for k in range(half_bins):
            avg_before[k] += abs(spec[k])
    avg_before = [v / n_frames for v in avg_before]

    # Estimate broadband noise floor from median across bins (robust against tonal/formant peaks)
    sorted_mags = sorted(avg_before[1:]) if len(avg_before) > 1 else [0.0]
    median_bin_mag = sorted_mags[len(sorted_mags) // 2] if sorted_mags else 0.0
    noise_thresh = median_bin_mag * (1.35 + 1.15 * gate_strength)

    # Apply soft spectral gating per frame & reconstruct via overlap-add
    out_len = frame_starts[-1] + win_len
    recon = [0.0] * out_len
    win_norm = [0.0] * out_len
    avg_after = [0.0] * half_bins

    min_gain = max(0.06, 1.0 - 0.92 * gate_strength)

    for frame_idx, start in enumerate(frame_starts):
        spec = frames_spec[frame_idx]
        gated = [0.0 + 0.0j] * n_fft
        for k in range(half_bins):
            mag = abs(spec[k])
            if mag <= 1e-12:
                gain = min_gain
            elif mag >= noise_thresh:
                gain = 1.0
            else:
                ratio = mag / max(noise_thresh, 1e-12)
                gain = min_gain + (1.0 - min_gain) * (ratio * ratio)
            val = spec[k] * gain
            gated[k] = val
            if 0 < k < n_fft // 2:
                gated[n_fft - k] = val.conjugate()
            avg_after[k] += abs(val)

        time_frame = _ifft(gated)
        for i in range(win_len):
            w = hann[i]
            recon[start + i] += time_frame[i].real * w
            win_norm[start + i] += w * w

    avg_after = [v / n_frames for v in avg_after]

    # Normalize overlap-add output
    processed: list[float] = []
    for i in range(len(samples)):
        denom = win_norm[i] if i < len(win_norm) and win_norm[i] > 1e-6 else 1.0
        val = recon[i] / denom if i < len(recon) else 0.0
        processed.append(max(-0.98, min(0.98, val)))

    input_rms_db = _rms_db(samples)
    output_rms_db = _rms_db(processed)

    # Measure SNR before and after using signal bins (above threshold) vs noise-floor bins
    sig_before = sum(m * m for m in avg_before if m >= noise_thresh)
    noi_before = sum(m * m for m in avg_before if m < noise_thresh) + 1e-12
    sig_after = sum(m * m for m, mb in zip(avg_after, avg_before) if mb >= noise_thresh)
    noi_after = sum(m * m for m, mb in zip(avg_after, avg_before) if mb < noise_thresh) + 1e-12

    snr_before_db = 10.0 * math.log10((sig_before + 1e-12) / noi_before)
    snr_after_db = 10.0 * math.log10((sig_after + 1e-12) / noi_after)
    estimated_snr_gain_db = round(max(0.0, snr_after_db - snr_before_db), 2)

    # Display 0..2400 Hz (the speech/dual-tone core band) in 32 crisp bins so 440/510 Hz & formants are clearly visible
    max_display_bin = max(32, min(half_bins, int(round(2400.0 * n_fft / sample_rate))))
    spectrum_before = _downsample_bins(avg_before[:max_display_bin], n_bins=32)
    spectrum_after = _downsample_bins(avg_after[:max_display_bin], n_bins=32)
    resolved_peaks = _detect_resolved_peaks(avg_after, sample_rate, n_fft, window_ms)

    processed_wav = _encode_wav_16bit_mono(processed, sample_rate=sample_rate)

    return {
        "sample_rate": sample_rate,
        "duration_s": round(len(samples) / sample_rate, 3),
        "window_ms": window_ms,
        "gate_strength": gate_strength,
        "input_rms_db": input_rms_db,
        "output_rms_db": output_rms_db,
        "estimated_snr_gain_db": estimated_snr_gain_db,
        "spectrum_before": spectrum_before,
        "spectrum_after": spectrum_after,
        "resolved_peaks": resolved_peaks,
        "resolves_close_tones": len(resolved_peaks) >= 2 and window_ms >= 25,
        "processed_wav_b64": base64.b64encode(processed_wav).decode("ascii"),
    }


def _mu_law_quantize(x: float, mu: float = 255.0) -> float:
    """Real G.711 mu-law 8-bit companding encode + decode."""
    x = max(-1.0, min(1.0, x))
    sign = 1.0 if x >= 0.0 else -1.0
    # Compress to [0, 1]
    compressed = math.log1p(mu * abs(x)) / math.log1p(mu)
    # 7-bit magnitude + 1-bit sign = 8-bit mu-law quantization (127 levels per sign)
    quantized = round(compressed * 127.0) / 127.0
    # Expand back to linear PCM
    expanded = (1.0 / mu) * (((1.0 + mu) ** quantized) - 1.0)
    return sign * expanded


def degrade_wav_telephony(wav_bytes: bytes) -> dict[str, Any]:
    """Apply real 8 kHz downsampling + G.711 mu-law 8-bit companding + upsampling to original SR."""
    samples, original_sr = _decode_wav_mono(wav_bytes)
    if not samples:
        raise ValueError("Empty WAV audio buffer")

    codec_sr = 8000
    n = len(samples)

    # 1. Anti-alias low-pass filter (3-tap [0.25, 0.5, 0.25] binomial filter) before decimation
    filtered = [0.0] * n
    for i in range(n):
        prev_s = samples[i - 1] if i > 0 else samples[i]
        next_s = samples[i + 1] if i + 1 < n else samples[i]
        filtered[i] = 0.25 * prev_s + 0.5 * samples[i] + 0.25 * next_s

    # 2. Resample down to 8 kHz
    ratio = original_sr / codec_sr
    n_8k = max(1, int(round(n / ratio)))
    down_8k: list[float] = []
    for k in range(n_8k):
        pos = k * ratio
        idx = min(n - 1, int(pos))
        frac = pos - idx
        nxt = min(n - 1, idx + 1)
        val = filtered[idx] * (1.0 - frac) + filtered[nxt] * frac
        # 3. Real G.711 mu-law 8-bit companding quantization
        down_8k.append(_mu_law_quantize(val))

    # 4. Upsample back to original_sr via linear interpolation
    degraded: list[float] = []
    for i in range(n):
        pos = i / ratio
        idx = min(n_8k - 1, int(pos))
        frac = pos - idx
        nxt = min(n_8k - 1, idx + 1)
        val = down_8k[idx] * (1.0 - frac) + down_8k[nxt] * frac
        degraded.append(max(-0.98, min(0.98, val)))

    # Measure real signal-to-distortion ratio (dB)
    sig_power = sum(s * s for s in samples) / n
    err_power = sum((s - d) ** 2 for s, d in zip(samples, degraded)) / n
    if err_power <= 1e-12:
        sdr_db = 60.0
    else:
        sdr_db = round(10.0 * math.log10(max(sig_power, 1e-12) / err_power), 2)

    degraded_wav = _encode_wav_16bit_mono(degraded, sample_rate=original_sr)

    return {
        "original_sr": original_sr,
        "codec_sr": codec_sr,
        "companding": "g711_mu_law_8bit",
        "duration_s": round(n / original_sr, 3),
        "signal_distortion_db": sdr_db,
        "degraded_wav_b64": base64.b64encode(degraded_wav).decode("ascii"),
        "takeaway": (
            f"Real {original_sr} Hz -> {codec_sr} Hz G.711 mu-law 8-bit codec shift "
            f"(measured SDR {sdr_db} dB). High frequencies > 4 kHz are stripped and quantization "
            "noise alters spectral cues used by uncalibrated detectors (Lab 08)."
        ),
    }


def stress_wav_adversarial(
    wav_bytes: bytes,
    reverb_rt60_s: float = 0.6,
    packet_loss_pct: float = 10.0,
    noise_snr_db: float = 3.0,
    phone_codec: bool = False,
) -> dict[str, Any]:
    """Apply real comb-filter room reverb, 20 ms packet-loss dropouts, broadband noise, and optional 8 kHz mu-law."""
    samples, sample_rate = _decode_wav_mono(wav_bytes)
    if not samples:
        raise ValueError("Empty WAV audio buffer")

    n = len(samples)
    rt60 = max(0.0, min(2.0, float(reverb_rt60_s)))
    loss_pct = max(0.0, min(50.0, float(packet_loss_pct)))
    snr_db = max(-10.0, min(30.0, float(noise_snr_db)))
    use_phone = bool(phone_codec)

    # 1. Parallel Schroeder comb-filter room reverb (3 mutually prime delay lines)
    if rt60 > 0.01:
        delays_ms = (29.7, 37.1, 43.7)
        wet = [0.0] * n
        for d_ms in delays_ms:
            d_samp = max(1, int(round(sample_rate * d_ms / 1000.0)))
            delay_s = d_samp / sample_rate
            gain = min(0.86, 10.0 ** (-3.0 * delay_s / max(rt60, 0.05)))
            comb = [0.0] * n
            for i in range(n):
                delayed = comb[i - d_samp] if i >= d_samp else 0.0
                comb[i] = samples[i] + gain * delayed
                wet[i] += comb[i]
        wet_mix = min(0.55, 0.15 + 0.30 * rt60)
        dry_mix = 1.0 - 0.5 * wet_mix
        sig = [dry_mix * samples[i] + (wet_mix / len(delays_ms)) * wet[i] for i in range(n)]
    else:
        sig = list(samples)

    # 2. 20 ms frame packet-loss dropouts (deterministic pseudo-random frame selection)
    frame_len = max(1, int(round(sample_rate * 0.02)))
    total_frames = max(1, (n + frame_len - 1) // frame_len)
    loss_prob = loss_pct / 100.0
    frame_rolls = _lcg_noise(total_frames, seed=9021020)
    dropped_frames = 0
    for f_idx in range(total_frames):
        u = (frame_rolls[f_idx] + 1.0) * 0.5  # [0, 1)
        if loss_prob > 0.0 and u < loss_prob:
            dropped_frames += 1
            start = f_idx * frame_len
            end = min(n, start + frame_len)
            for i in range(start, end):
                sig[i] = 0.0

    # 3. Deterministic broadband noise scaled to target SNR (dB) relative to clean signal RMS
    sig_power = sum(s * s for s in samples) / n
    clean_rms = math.sqrt(max(sig_power, 1e-12))
    raw_noise = _lcg_noise(n, seed=771203)
    noise_rms = math.sqrt(max(sum(v * v for v in raw_noise) / n, 1e-12))
    target_noise_rms = clean_rms / (10.0 ** (snr_db / 20.0))
    noise_scale = target_noise_rms / noise_rms
    sig = [sig[i] + raw_noise[i] * noise_scale for i in range(n)]

    # 4. Optional 8 kHz G.711 mu-law telephony codec degradation
    if use_phone:
        codec_sr = 8000
        filtered = [0.0] * n
        for i in range(n):
            prev_s = sig[i - 1] if i > 0 else sig[i]
            next_s = sig[i + 1] if i + 1 < n else sig[i]
            filtered[i] = 0.25 * prev_s + 0.5 * sig[i] + 0.25 * next_s

        ratio = sample_rate / codec_sr
        n_8k = max(1, int(round(n / ratio)))
        down_8k: list[float] = []
        for k in range(n_8k):
            pos = k * ratio
            idx = min(n - 1, int(pos))
            frac = pos - idx
            nxt = min(n - 1, idx + 1)
            val = filtered[idx] * (1.0 - frac) + filtered[nxt] * frac
            down_8k.append(_mu_law_quantize(val))

        upsampled: list[float] = []
        for i in range(n):
            pos = i / ratio
            idx = min(n_8k - 1, int(pos))
            frac = pos - idx
            nxt = min(n_8k - 1, idx + 1)
            val = down_8k[idx] * (1.0 - frac) + down_8k[nxt] * frac
            upsampled.append(val)
        sig = upsampled

    stressed = [max(-0.98, min(0.98, v)) for v in sig]

    # Measure real SNR/SDR drop relative to clean input
    err_power = sum((s - d) ** 2 for s, d in zip(samples, stressed)) / n
    if err_power <= 1e-12:
        sdr_db = 30.0
    else:
        sdr_db = 10.0 * math.log10(max(sig_power, 1e-12) / err_power)
    estimated_snr_drop_db = round(max(0.0, 30.0 - sdr_db), 2)

    stressed_wav = _encode_wav_16bit_mono(stressed, sample_rate=sample_rate)
    codec_label = " + 8 kHz G.711 mu-law" if use_phone else ""

    return {
        "original_wav_b64": base64.b64encode(wav_bytes).decode("ascii"),
        "stressed_wav_b64": base64.b64encode(stressed_wav).decode("ascii"),
        "reverb_rt60_s": round(rt60, 2),
        "packet_loss_pct": round(loss_pct, 1),
        "noise_snr_db": round(snr_db, 1),
        "phone_codec": use_phone,
        "dropped_frames": dropped_frames,
        "total_frames": total_frames,
        "estimated_snr_drop_db": estimated_snr_drop_db,
        "takeaway": (
            f"Applied RT60 {rt60:.2f} s comb reverb, {dropped_frames}/{total_frames} dropped 20 ms "
            f"frames ({loss_pct:.1f}%), {snr_db:.1f} dB noise{codec_label}. "
            f"Measured signal drop: {estimated_snr_drop_db:.1f} dB."
        ),
    }


def analyze_pcm_frame(pcm_bytes: bytes, sample_rate: int = 16000) -> dict[str, Any]:
    """Compute real frame RMS energy (dBFS), zero-crossing rate, and VAD flag for 16-bit PCM."""
    n_samples = len(pcm_bytes) // 2
    if n_samples == 0:
        return {
            "sample_count": 0,
            "duration_ms": 0.0,
            "dbfs": -96.0,
            "zero_crossing_rate": 0.0,
            "is_speech": False,
        }

    ints = struct.unpack(f"<{n_samples}h", pcm_bytes[: n_samples * 2])
    samples = [v / 32768.0 for v in ints]

    mean_sq = sum(s * s for s in samples) / n_samples
    rms = math.sqrt(mean_sq)
    dbfs = -96.0 if rms <= 1e-9 else round(20.0 * math.log10(rms), 2)

    crossings = 0
    for i in range(1, n_samples):
        if (samples[i - 1] >= 0.0 > samples[i]) or (samples[i - 1] < 0.0 <= samples[i]):
            crossings += 1
    zcr = round(crossings / max(1, n_samples - 1), 4)

    # Simple real-time energy + ZCR speech activity gate
    is_speech = bool(dbfs > -42.0 and zcr <= 0.45)

    return {
        "sample_count": n_samples,
        "duration_ms": round((n_samples / sample_rate) * 1000.0, 2),
        "dbfs": dbfs,
        "zero_crossing_rate": zcr,
        "is_speech": is_speech,
    }
