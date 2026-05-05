import io
import os
import wave
import logging

import numpy as np
from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("piper-server")

app = FastAPI(title="Piper TTS Service")

MODEL_DIR = "/app/models"

QUALITY = os.getenv("PIPER_VOICE_QUALITY", "standard").lower()
if QUALITY in ("high-quality", "high"):
    us_tier = "high"
    # UK Alan has no high tier in rhasspy/piper-voices; keep medium for en-GB
    uk_tier = "medium"
else:
    us_tier = "medium"
    uk_tier = "medium"

US_VOICE_NAME = f"en_US-lessac-{us_tier}"
UK_VOICE_NAME = f"en_GB-alan-{uk_tier}"

logger.info(
    "Piper PIPER_VOICE_QUALITY=%s -> US=%s UK=%s",
    os.getenv("PIPER_VOICE_QUALITY", "standard"),
    US_VOICE_NAME,
    UK_VOICE_NAME,
)

VOICES = {
    "en-US": {
        "model": f"{MODEL_DIR}/{US_VOICE_NAME}/{US_VOICE_NAME}.onnx",
        "config": f"{MODEL_DIR}/{US_VOICE_NAME}/{US_VOICE_NAME}.onnx.json",
    },
    "en-GB": {
        "model": f"{MODEL_DIR}/{UK_VOICE_NAME}/{UK_VOICE_NAME}.onnx",
        "config": f"{MODEL_DIR}/{UK_VOICE_NAME}/{UK_VOICE_NAME}.onnx.json",
    },
}

# Load Piper voices at startup
from piper import PiperVoice

loaded_voices = {}


def load_voices():
    for accent, paths in VOICES.items():
        if os.path.exists(paths["model"]):
            logger.info(f"Loading voice: {accent} ({paths['model']})")
            loaded_voices[accent] = PiperVoice.load(
                paths["model"], config_path=paths["config"]
            )
        else:
            logger.warning(f"Voice model not found for {accent}: {paths['model']}")


load_voices()


class TTSRequest(BaseModel):
    text: str
    accent: str = "en-US"


def synthesize(text: str, accent: str) -> bytes:
    """Synthesize text to WAV audio using the Piper Python API."""
    if accent not in loaded_voices:
        raise HTTPException(
            status_code=400,
            detail=f"Voice not loaded for accent: {accent}",
        )

    voice = loaded_voices[accent]

    # Generate audio samples
    samples = voice.synthesize(text)
    sample_rate = voice.config.sample_rate

    # Write WAV to buffer
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        # Convert float32 to int16
        int_audio = np.clip(samples, -1, 1).astype(np.int16)
        wf.writeframes(int_audio.tobytes())

    return buf.getvalue()


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/tts")
async def tts(request: TTSRequest):
    accent = request.accent
    if accent not in VOICES:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported accent: {accent}. Use en-US or en-GB",
        )

    audio = synthesize(request.text, accent)
    return Response(content=audio, media_type="audio/wav")


if __name__ == "__main__":
    import uvicorn

    logger.info(f"Available voices: {list(loaded_voices.keys())}")
    uvicorn.run(app, host="0.0.0.0", port=5000)
