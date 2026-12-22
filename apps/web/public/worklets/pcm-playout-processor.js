/**
 * Auralis OS AudioWorklet: Ring-Buffer PCM Playout Processor with Instant Flush.
 *
 * Accepts Int16 mono PCM chunks via `port.postMessage({ type: 'enqueue', buffer })`
 * and supports instant `{ type: 'flush' }` clearing to meet the < 30 ms barge-in
 * playout-flush target (Lab 04).
 */

class PcmPlayoutProcessor extends AudioWorkletProcessor {
  constructor(options) {
    super();
    const opts = (options && options.processorOptions) || {};
    this.capacity = opts.capacitySamples || 32000; // 2 s @ 16 kHz
    this.ring = new Float32Array(this.capacity);
    this.readIndex = 0;
    this.writeIndex = 0;
    this.available = 0;

    this.port.onmessage = (event) => {
      const msg = event.data;
      if (!msg) return;

      if (msg.type === 'flush') {
        // Instant < 1 ms ring-buffer reset for barge-in yield
        this.readIndex = 0;
        this.writeIndex = 0;
        this.available = 0;
        this.port.postMessage({ type: 'flushed', timestamp: currentTime });
        return;
      }

      if (msg.type === 'enqueue' && msg.buffer) {
        const pcm = new Int16Array(msg.buffer);
        for (let i = 0; i < pcm.length; i++) {
          if (this.available >= this.capacity) {
            // Drop oldest sample on overflow to keep latency bounded
            this.readIndex = (this.readIndex + 1) % this.capacity;
            this.available--;
          }
          this.ring[this.writeIndex] = pcm[i] / 32768.0;
          this.writeIndex = (this.writeIndex + 1) % this.capacity;
          this.available++;
        }
      }
    };
  }

  process(_inputs, outputs) {
    const output = outputs[0];
    if (!output || !output[0]) {
      return true;
    }
    const channel = output[0];
    for (let i = 0; i < channel.length; i++) {
      if (this.available > 0) {
        channel[i] = this.ring[this.readIndex];
        this.readIndex = (this.readIndex + 1) % this.capacity;
        this.available--;
      } else {
        channel[i] = 0.0;
      }
    }
    return true;
  }
}

registerProcessor('pcm-playout-processor', PcmPlayoutProcessor);
