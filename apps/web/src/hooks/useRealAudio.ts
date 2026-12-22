import { useCallback, useEffect, useRef, useState } from 'react';

export type MicStatus = 'idle' | 'starting' | 'streaming' | 'unavailable' | 'denied';

/** Convert a browser File (.wav) into raw base64 string (without data URL prefix). */
export function fileToBase64(file: File): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const result = typeof reader.result === 'string' ? reader.result : '';
      const commaIdx = result.indexOf(',');
      resolve(commaIdx >= 0 ? result.slice(commaIdx + 1) : result);
    };
    reader.onerror = () => reject(new Error('Failed to read audio file'));
    reader.readAsDataURL(file);
  });
}

/** Convert base64-encoded WAV bytes into an object URL suitable for <audio src={...} />. */
export function base64ToWavUrl(b64: string): string {
  const binary = atob(b64);
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i++) {
    bytes[i] = binary.charCodeAt(i);
  }
  const blob = new Blob([bytes], { type: 'audio/wav' });
  return URL.createObjectURL(blob);
}

/** Generate a single 20 ms 16-bit PCM voiced test frame (320 samples @ 16 kHz) for fallback streaming. */
export function makeSyntheticPcmFrame(phaseOffset = 0): ArrayBuffer {
  const frameSamples = 320;
  const pcm = new Int16Array(frameSamples);
  for (let i = 0; i < frameSamples; i++) {
    const t = (phaseOffset + i) / 16000;
    const val =
      0.32 * Math.sin(2 * Math.PI * 300 * t) + 0.18 * Math.sin(2 * Math.PI * 620 * t);
    pcm[i] = Math.round(val * 32767);
  }
  return pcm.buffer;
}

export interface UseRealAudioResult {
  micStatus: MicStatus;
  micNotice: string | null;
  framesSent: number;
  startMicStream: (onPcmFrame: (buf: ArrayBuffer) => void) => Promise<void>;
  stopMicStream: () => void;
  flushPlayout: () => void;
}

/**
 * Browser AudioWorklet microphone capture + instant-flush playout hook.
 * Gracefully handles missing mic hardware, non-HTTPS contexts, or denied permissions.
 */
export function useRealAudio(): UseRealAudioResult {
  const [micStatus, setMicStatus] = useState<MicStatus>('idle');
  const [micNotice, setMicNotice] = useState<string | null>(null);
  const [framesSent, setFramesSent] = useState<number>(0);

  const audioCtxRef = useRef<AudioContext | null>(null);
  const mediaStreamRef = useRef<MediaStream | null>(null);
  const captureNodeRef = useRef<AudioWorkletNode | null>(null);
  const playoutNodeRef = useRef<AudioWorkletNode | null>(null);

  const stopMicStream = useCallback(() => {
    if (captureNodeRef.current) {
      try {
        captureNodeRef.current.port.postMessage({ type: 'stop' });
        captureNodeRef.current.disconnect();
      } catch {
        // ignore cleanup errors
      }
      captureNodeRef.current = null;
    }
    if (playoutNodeRef.current) {
      try {
        playoutNodeRef.current.disconnect();
      } catch {
        // ignore cleanup errors
      }
      playoutNodeRef.current = null;
    }
    if (mediaStreamRef.current) {
      mediaStreamRef.current.getTracks().forEach((t) => t.stop());
      mediaStreamRef.current = null;
    }
    if (audioCtxRef.current) {
      void audioCtxRef.current.close().catch(() => {});
      audioCtxRef.current = null;
    }
    setMicStatus('idle');
  }, []);

  const flushPlayout = useCallback(() => {
    if (playoutNodeRef.current) {
      playoutNodeRef.current.port.postMessage({ type: 'flush' });
    }
  }, []);

  const startMicStream = useCallback(
    async (onPcmFrame: (buf: ArrayBuffer) => void) => {
      stopMicStream();
      setMicNotice(null);

      if (
        typeof navigator === 'undefined' ||
        !navigator.mediaDevices ||
        typeof navigator.mediaDevices.getUserMedia !== 'function'
      ) {
        setMicStatus('unavailable');
        setMicNotice(
          'Browser microphone capture is unavailable in this environment (requires HTTPS or localhost with mic access). Use "Send 20 ms PCM Test Burst" to stream real binary PCM frames instead.'
        );
        return;
      }

      if (typeof AudioContext === 'undefined') {
        setMicStatus('unavailable');
        setMicNotice('Web Audio API is not supported in this browser.');
        return;
      }

      setMicStatus('starting');
      try {
        const stream = await navigator.mediaDevices.getUserMedia({
          audio: {
            channelCount: 1,
            echoCancellation: true,
            noiseSuppression: false,
            autoGainControl: false,
          },
        });
        const ctx = new AudioContext({ sampleRate: 16000 });
        if (!ctx.audioWorklet) {
          stream.getTracks().forEach((t) => t.stop());
          void ctx.close();
          setMicStatus('unavailable');
          setMicNotice(
            'AudioWorklet is unavailable in this browser context. Use "Send 20 ms PCM Test Burst" for binary PCM streaming.'
          );
          return;
        }

        await ctx.audioWorklet.addModule('/worklets/pcm-capture-processor.js');
        await ctx.audioWorklet.addModule('/worklets/pcm-playout-processor.js');

        const source = ctx.createMediaStreamSource(stream);
        const captureNode = new AudioWorkletNode(ctx, 'pcm-capture-processor', {
          processorOptions: { targetSampleRate: 16000, frameSamples: 320 },
        });
        const playoutNode = new AudioWorkletNode(ctx, 'pcm-playout-processor');

        setFramesSent(0);
        captureNode.port.onmessage = (evt: MessageEvent) => {
          const data = evt.data as { type?: string; buffer?: ArrayBuffer } | undefined;
          if (data?.type === 'pcm_frame' && data.buffer) {
            setFramesSent((n) => n + 1);
            onPcmFrame(data.buffer);
          }
        };

        source.connect(captureNode);
        playoutNode.connect(ctx.destination);

        audioCtxRef.current = ctx;
        mediaStreamRef.current = stream;
        captureNodeRef.current = captureNode;
        playoutNodeRef.current = playoutNode;
        setMicStatus('streaming');
      } catch (err) {
        const msg = err instanceof Error ? err.message : String(err);
        const isDenied = /denied|permission|notallowed/i.test(msg);
        setMicStatus(isDenied ? 'denied' : 'unavailable');
        setMicNotice(
          isDenied
            ? 'Microphone permission was denied. You can still test real binary PCM frames with "Send 20 ms PCM Test Burst".'
            : `Microphone capture unavailable (${msg}). Use "Send 20 ms PCM Test Burst" to stream real binary PCM frames.`
        );
      }
    },
    [stopMicStream]
  );

  useEffect(() => {
    return () => {
      stopMicStream();
    };
  }, [stopMicStream]);

  return {
    micStatus,
    micNotice,
    framesSent,
    startMicStream,
    stopMicStream,
    flushPlayout,
  };
}
