"""Product 01: Auralis Duplex (Sessions, Local WAV Transcription & Real-Time WebSocket Audio Gateway)."""

from __future__ import annotations

import base64
import io
import json
import wave
from typing import Any

from auralis_schemas import SessionConfig, SessionRecord
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel

from ..container import ServiceContainer, get_container
from ..engines.neural_inference import transcribe_wav_local
from ..engines.real_audio import SampleKind, analyze_pcm_frame, generate_sample_wav
from ..observability import decode_wav_b64_bounded

router = APIRouter(tags=["duplex"])

MAX_PCM_BUFFER_BYTES = 16000 * 2 * 10  # 10 s of 16 kHz, 16-bit mono PCM


class TranscribeWavRequest(BaseModel):
    wav_b64: str | None = None
    use_sample: bool = False
    sample_kind: SampleKind = "speech_cadence"
    entity_lock: bool = True
    reference_hint: str | None = None


def _wrap_pcm16_as_wav(pcm_bytes: bytes, sample_rate: int = 16000) -> bytes:
    usable = pcm_bytes[: len(pcm_bytes) - (len(pcm_bytes) % 2)]
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(usable)
    return buf.getvalue()


@router.post("/api/v1/sessions", response_model=SessionRecord)
def create_session(
    config: SessionConfig,
    container: ServiceContainer = Depends(get_container),
) -> SessionRecord:
    try:
        return container.duplex.create_session(config)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@router.get("/api/v1/sessions/{session_id}", response_model=SessionRecord)
def get_session(
    session_id: str,
    container: ServiceContainer = Depends(get_container),
) -> SessionRecord:
    rec = container.store.get_session(session_id)
    if not rec:
        raise HTTPException(status_code=404, detail="Session not found")
    return SessionRecord(**rec)


@router.post("/api/v1/duplex/transcribe-wav")
def duplex_transcribe_wav(
    req: TranscribeWavRequest,
    container: ServiceContainer = Depends(get_container),
) -> dict[str, Any]:
    if req.use_sample or not req.wav_b64:
        wav_bytes = generate_sample_wav(
            kind=req.sample_kind, duration_s=1.5, sample_rate=16000
        )
    else:
        wav_bytes = decode_wav_b64_bounded(
            req.wav_b64, container.settings.max_wav_bytes
        )
    try:
        result = transcribe_wav_local(
            wav_bytes=wav_bytes,
            entity_lock=req.entity_lock,
            reference_hint=req.reference_hint,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=400, detail=f"Failed to transcribe WAV: {exc}"
        ) from exc
    result["original_wav_b64"] = base64.b64encode(wav_bytes).decode("ascii")
    return result


@router.websocket("/ws/v1/audio/{session_id}")
async def audio_websocket(websocket: WebSocket, session_id: str) -> None:
    container = get_container(websocket)
    raw_session = container.store.get_session(session_id)
    if not raw_session:
        await websocket.close(code=4404, reason="Session not found")
        return
    session = SessionRecord(**raw_session)
    pcm_buffer = bytearray()
    await websocket.accept()
    container.metrics.inc_ws()
    try:
        while True:
            msg = await websocket.receive()
            if msg["type"] == "websocket.disconnect":
                break
            if msg.get("bytes") is not None:
                # Binary 20 ms PCM frame ingress -> rolling buffer + real frame energy/VAD + live turn state
                frame_bytes = msg["bytes"]
                pcm_buffer.extend(frame_bytes)
                if len(pcm_buffer) > MAX_PCM_BUFFER_BYTES:
                    excess = len(pcm_buffer) - MAX_PCM_BUFFER_BYTES
                    excess += excess % 2  # keep 16-bit sample alignment
                    del pcm_buffer[:excess]
                frame_metrics = analyze_pcm_frame(frame_bytes, sample_rate=16000)
                evt = container.duplex.step_turn_state(
                    session, event_kind="user_speaking"
                )
                payload = evt.model_dump()
                payload["frame_dbfs"] = frame_metrics["dbfs"]
                payload["voice_detected"] = frame_metrics["is_speech"]
                payload["zero_crossing_rate"] = frame_metrics["zero_crossing_rate"]
                await websocket.send_json(payload)
            elif msg.get("text") is not None:
                payload = json.loads(msg["text"])
                kind = payload.get("type", "user_speaking")
                if kind == "config_update":
                    cfg_data = session.config.model_dump()
                    cfg_data.update(payload.get("config", {}))
                    session = SessionRecord(
                        session_id=session.session_id,
                        created_at=session.created_at,
                        mode=session.mode,
                        config=SessionConfig(**cfg_data),
                        tokens_per_minute=container.duplex.tokens_per_minute(
                            cfg_data["codec_hz"]
                        ),
                        consent_verified=session.consent_verified,
                    )
                    await websocket.send_json(
                        {
                            "type": "config_ack",
                            "tokens_per_minute": session.tokens_per_minute,
                            "endpointing_mode": session.config.endpointing_mode,
                        }
                    )
                elif kind == "transcribe_burst":
                    buffered_bytes = len(pcm_buffer)
                    wav_bytes = _wrap_pcm16_as_wav(
                        bytes(pcm_buffer), sample_rate=16000
                    )
                    pcm_buffer.clear()
                    entity_lock = bool(
                        payload.get("entity_lock", session.config.entity_lock)
                    )
                    result = transcribe_wav_local(
                        wav_bytes=wav_bytes,
                        entity_lock=entity_lock,
                        reference_hint=payload.get("reference_hint"),
                    )
                    await websocket.send_json(
                        {
                            "type": "transcription_result",
                            "session_id": session_id,
                            "buffered_bytes": buffered_bytes,
                            **result,
                        }
                    )
                elif kind == "transcript_probe":
                    delta = container.duplex.extract_transcript_delta(
                        session,
                        text=payload.get("text", ""),
                        translated_text=payload.get("translated_text"),
                    )
                    await websocket.send_json(delta.model_dump())
                elif kind == "end_session":
                    await websocket.send_json(
                        {"type": "session_ended", "session_id": session_id}
                    )
                    break
                else:
                    evt = container.duplex.step_turn_state(
                        session,
                        event_kind=kind,
                        pause_ms=int(payload.get("pause_ms", 0)),
                        is_backchannel=bool(payload.get("is_backchannel", False)),
                    )
                    await websocket.send_json(evt.model_dump())
    except WebSocketDisconnect:
        return
    finally:
        container.metrics.dec_ws()
