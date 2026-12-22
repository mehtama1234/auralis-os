/**
 * Auralis OS AudioWorklet: 20 ms 16-bit Mono PCM Capture Processor.
 *
 * Captures mono audio from the browser microphone, resamples linearly to 16 kHz
 * when needed, accumulates 320 samples (20 ms @ 16 kHz), and posts Int16 PCM
 * ArrayBuffers to the main thread for binary WebSocket streaming.
 */

class PcmCaptureProcessor extends AudioWorkletProcessor {
  constructor(options) {
    super();
    const opts = (options && options.processorOptions) || {};
    this.targetSampleRate = opts.targetSampleRate || 16000;
    this.frameSamples = opts.frameSamples || 320; // 20 ms @ 16 kHz
    this.ratio = sampleRate / this.targetSampleRate;
    this.buffer = new Int16Array(this.frameSamples);
    this.writeOffset = 0;
    this.phase = 0;
    this.active = true;

    this.port.onmessage = (event) => {
      if (event.data && event.data.type === 'stop') {
        this.active = false;
      }
    };
  }

  process(inputs) {
    if (!this.active) {
      return false;
    }
    const input = inputs[0];
    if (!input || !input[0] || input[0].length === 0) {
      return true;
    }
    const channel = input[0];

    // Linear downsampling to 16 kHz (or 1:1 copy when sampleRate === 16000)
    while (this.phase < channel.length) {
      const idx = Math.floor(this.phase);
      const frac = this.phase - idx;
      const nextIdx = Math.min(idx + 1, channel.length - 1);
      const sample = channel[idx] * (1 - frac) + channel[nextIdx] * frac;
      const clamped = Math.max(-1, Math.min(1, sample));
      this.buffer[this.writeOffset++] =
        clamped < 0 ? Math.round(clamped * 32768) : Math.round(clamped * 32767);

      if (this.writeOffset >= this.frameSamples) {
        const out = this.buffer.slice().buffer;
        this.port.postMessage({ type: 'pcm_frame', buffer: out }, [out]);
        this.writeOffset = 0;
      }
      this.phase += this.ratio;
    }
    this.phase -= channel.length;
    return true;
  }
}

registerProcessor('pcm-capture-processor', PcmCaptureProcessor);
