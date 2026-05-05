import json
import logging
import os
import asyncio
from itertools import zip_longest

import httpx
import websockets
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Request
from fastapi.responses import Response, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from Levenshtein import opcodes

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("backend")

app = FastAPI(title="English Practice Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

WHISPER_URL = os.getenv("WHISPER_URL", "ws://localhost:8765")
PIPER_URL = os.getenv("PIPER_URL", "http://localhost:5000")
PRONUNCIATION_THRESHOLD = float(os.getenv("PRONUNCIATION_THRESHOLD", "0.6"))

# Mount frontend static files
FRONTEND_DIR = "/app/frontend"
if os.path.isdir(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


# -------------------------------------------------------
# Sentence library
# -------------------------------------------------------
SENTENCES = {
    "beginner": [
        "My name is John and I am from Canada.",
        "I would like a cup of coffee, please.",
        "The weather is nice today.",
        "I go to work by bus every morning.",
        "She has a beautiful garden in her backyard.",
        "We had dinner at a restaurant last night.",
        "Can you help me find the train station?",
        "I enjoy reading books in my free time.",
        "The cat is sleeping on the sofa.",
        "I need to buy groceries after work.",
    ],
    "intermediate": [
        "Learning a new language takes time and patience.",
        "The conference was scheduled for next month but got postponed.",
        "She decided to travel alone after years of saving money.",
        "Technology has changed the way we communicate with each other.",
        "The company announced a significant increase in productivity this quarter.",
        "Despite the heavy rain, the outdoor event continued as planned.",
        "He admitted that he had made a mistake in the calculation.",
        "The documentary provided fascinating insights into marine biology.",
        "I would rather stay home and read than go to the party tonight.",
        "The new policy will take effect at the beginning of next year.",
    ],
    "advanced": [
        "The implementation of renewable energy sources requires substantial investment and political will.",
        "Her dissertation examined the socio-economic implications of urban gentrification.",
        "The philosopher argued that consciousness cannot be reduced to mere neural activity.",
        "Sustainable development demands a delicate balance between economic growth and environmental preservation.",
        "The negotiation reached an impasse when neither side was willing to compromise on the key issues.",
        "Artificial intelligence has the potential to revolutionize healthcare diagnostics and treatment protocols.",
        "The historian contended that the treaty was less a diplomatic achievement than a calculated surrender.",
        "Quantum computing promises to solve problems that are intractable for classical computational methods.",
        "The epidemiologist warned that vaccine hesitancy could undermine decades of public health progress.",
        "Cultural appropriation remains a contentious topic in contemporary discourse on identity and representation.",
    ],
}


@app.get("/api/sentences")
async def get_sentences(level: str | None = None):
    if level and level in SENTENCES:
        return {"level": level, "sentences": SENTENCES[level]}
    return {"levels": list(SENTENCES.keys()), "sentences": SENTENCES}


# -------------------------------------------------------
# WebSocket proxy to Whisper
# -------------------------------------------------------
@app.websocket("/ws/transcribe")
async def websocket_transcribe(websocket: WebSocket):
    await websocket.accept()
    logger.info("Client connected for transcription")

    try:
        async with websockets.connect(WHISPER_URL) as whisper_ws:

            async def forward_to_whisper():
                try:
                    while True:
                        data = await websocket.receive_bytes()
                        await whisper_ws.send(data)
                except WebSocketDisconnect:
                    await whisper_ws.close()

            async def forward_to_client():
                try:
                    async for message in whisper_ws:
                        await websocket.send_text(message)
                except Exception as e:
                    logger.error(f"Whisper forward error: {e}")

            await asyncio.gather(forward_to_whisper(), forward_to_client())
    except Exception as e:
        logger.error(f"WebSocket proxy error: {e}")
    finally:
        await websocket.close()


# -------------------------------------------------------
# Pronunciation feedback
# -------------------------------------------------------
def _normalize_token(w: str) -> str:
    return w.lower().strip(".,!?;:'\"")


class TranscribedWord(BaseModel):
    word: str
    start: float | None = None
    end: float | None = None
    probability: float | None = None


class PronunciationRequest(BaseModel):
    reference_text: str
    transcribed_words: list[TranscribedWord]


def compute_pronunciation_feedback(
    reference_text: str,
    transcribed_words: list[TranscribedWord],
    threshold: float,
) -> list[dict]:
    ref_words = [_normalize_token(w) for w in reference_text.split()]
    hyp_entries: list[dict] = [
        {
            "word": _normalize_token(tw.word),
            "raw": tw.word.strip(),
            # If client omits confidence, treat as neutral (lenient) rather than 0
            "probability": float(tw.probability) if tw.probability is not None else 1.0,
        }
        for tw in transcribed_words
    ]
    hyp_words = [h["word"] for h in hyp_entries]

    if not ref_words:
        return []

    feedback: list[dict] = []

    for tag, i1, i2, j1, j2 in opcodes(tuple(ref_words), tuple(hyp_words)):
        if tag == "equal":
            for k in range(i2 - i1):
                ref_w = ref_words[i1 + k]
                h = hyp_entries[j1 + k]
                prob = float(h["probability"])
                status = "correct" if prob >= threshold else "mispronounced"
                feedback.append(
                    {
                        "word": ref_w,
                        "status": status,
                        "confidence": prob,
                        "transcribed": h["raw"],
                    }
                )
        elif tag == "delete":
            for idx in range(i1, i2):
                feedback.append(
                    {
                        "word": ref_words[idx],
                        "status": "missing",
                        "confidence": 0.0,
                        "transcribed": None,
                    }
                )
        elif tag == "insert":
            # Hypothesis-only words: no reference token to attach to
            continue
        elif tag == "replace":
            ref_slice = ref_words[i1:i2]
            hyp_slice = hyp_entries[j1:j2]
            for rw, h in zip_longest(ref_slice, hyp_slice, fillvalue=None):
                if rw is None:
                    continue
                if h is None:
                    feedback.append(
                        {
                            "word": rw,
                            "status": "missing",
                            "confidence": 0.0,
                            "transcribed": None,
                        }
                    )
                elif rw == h["word"]:
                    prob = float(h["probability"])
                    status = "correct" if prob >= threshold else "mispronounced"
                    feedback.append(
                        {
                            "word": rw,
                            "status": status,
                            "confidence": prob,
                            "transcribed": h["raw"],
                        }
                    )
                else:
                    prob = float(h["probability"])
                    feedback.append(
                        {
                            "word": rw,
                            "status": "mispronounced",
                            "confidence": prob,
                            "transcribed": h["raw"],
                        }
                    )

    return feedback


@app.post("/api/pronunciation")
async def pronunciation_feedback(request: PronunciationRequest):
    feedback = compute_pronunciation_feedback(
        request.reference_text, request.transcribed_words, PRONUNCIATION_THRESHOLD
    )
    overall_score = sum(1 for f in feedback if f["status"] == "correct") / max(
        len(feedback), 1
    )
    return {"feedback": feedback, "overall_score": round(overall_score, 2)}


# -------------------------------------------------------
# TTS proxy
# -------------------------------------------------------
@app.post("/api/tts")
async def tts_proxy(request: Request):
    body = await request.json()
    text = body.get("text", "")
    accent = body.get("accent", "en-US")

    try:
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{PIPER_URL}/tts",
                json={"text": text, "accent": accent},
                timeout=30.0,
            )
    except httpx.RequestError as e:
        logger.error("TTS upstream unreachable: %s", e)
        return JSONResponse(
            status_code=502,
            content={"detail": "TTS service unavailable"},
        )

    if resp.status_code >= 400:
        detail = "TTS request failed"
        try:
            err_json = resp.json()
            if isinstance(err_json, dict) and "detail" in err_json:
                detail = err_json["detail"]
        except Exception:
            pass
        return JSONResponse(status_code=resp.status_code, content={"detail": detail})

    return Response(content=resp.content, media_type="audio/wav", status_code=200)


# -------------------------------------------------------
# Frontend SPA fallback
# -------------------------------------------------------
@app.get("/{full_path:path}")
async def serve_frontend(full_path: str):
    if full_path.startswith("api/") or full_path.startswith("ws/"):
        raise HTTPException(status_code=404, detail="Not found")
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return JSONResponse(status_code=404, content={"detail": "Not found"})
