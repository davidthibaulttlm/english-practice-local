import asyncio
import json
import logging
import os

import numpy as np
import websockets
from faster_whisper import WhisperModel
from websockets.datastructures import Headers
from websockets.http11 import Response

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("whisper-server")

RAM_TIER = os.getenv("RAM_TIER", "8gb")
WHISPER_LANGUAGE = os.getenv("WHISPER_LANGUAGE", "en")
MODEL_DIR = os.getenv("HF_HUB_CACHE", "/app/models")

# Map RAM tier to Whisper model size
MODEL_MAP = {
    "8gb": "tiny",
    "16gb": "small",
    "32gb": "medium",
}
WHISPER_MODEL_NAME = MODEL_MAP.get(RAM_TIER, "tiny")


def load_model():
    logger.info(f"Loading Whisper model: {WHISPER_MODEL_NAME} (RAM_TIER: {RAM_TIER})")
    model = WhisperModel(
        WHISPER_MODEL_NAME,
        device="cpu",
        compute_type="int8",
        download_root=MODEL_DIR,
    )
    logger.info("Whisper model loaded successfully")
    return model


model = load_model()


def pcm_to_numpy(raw_bytes: bytes) -> np.ndarray:
    """Convert raw 16-bit PCM bytes to numpy float32 array normalized to [-1, 1]."""
    samples = np.frombuffer(raw_bytes, dtype=np.int16)
    return samples.astype(np.float32) / 32768.0


async def handle_websocket(websocket):
    buffer = bytearray()
    logger.info("Client connected to Whisper WebSocket")

    try:
        async for message in websocket:
            if isinstance(message, bytes):
                buffer.extend(message)
    except websockets.exceptions.ConnectionClosed:
        logger.info("Client disconnected (connection closed)")
    finally:
        try:
            if len(buffer) > 0:
                audio = pcm_to_numpy(bytes(buffer))
                segments, _info = model.transcribe(
                    audio,
                    language=WHISPER_LANGUAGE,
                    word_timestamps=True,
                    vad_filter=True,
                )
                words = []
                for segment in segments:
                    for word in segment.words or []:
                        words.append(
                            {
                                "word": word.word.strip(),
                                "start": round(word.start, 3),
                                "end": round(word.end, 3),
                                "probability": round(word.probability, 4),
                            }
                        )
                text = " ".join(w["word"] for w in words)
                await websocket.send(
                    json.dumps({"text": text, "words": words, "final": True})
                )
            else:
                await websocket.send(
                    json.dumps({"text": "", "words": [], "final": True})
                )
        except Exception as e:
            logger.warning("Could not send final transcription: %s", e)
        buffer.clear()


def process_request(connection, request):
    """HTTP GET /health for Docker healthchecks (websockets v12+ Response API)."""
    if request.path == "/health":
        return Response(
            status_code=200,
            reason_phrase="OK",
            headers=Headers([("Content-Type", "application/json")]),
            body=b'{"status": "ok"}',
        )
    return None


async def main():
    logger.info(
        f"Starting Whisper server (model: {WHISPER_MODEL_NAME}, language: {WHISPER_LANGUAGE})"
    )
    async with websockets.serve(
        handle_websocket,
        "0.0.0.0",
        8765,
        process_request=process_request,
    ):
        await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
