## Context

The project starts from scratch — a fresh codebase that needs a complete Docker Compose stack for local English practice. The stack must run entirely offline, with no cloud dependencies, and adapt to varying hardware (8GB / 16GB / 32GB RAM). Users range from developers comfortable with Docker to non-technical language learners.

## Goals / Non-Goals

**Goals:**
- Fully offline English practice with speech recognition, text-to-speech, and pronunciation feedback
- RAM-tier model selection via `.env` (8GB / 16GB / 32GB)
- Persistent model downloads across container restarts via Docker volumes
- Word-level pronunciation scoring using Whisper timestamps
- Bilingual documentation (English + French README)
- One-command startup: `docker compose up -d`

**Non-Goals:**
- Multi-user support or authentication
- Mobile app or native desktop client
- Support for languages other than English
- GPU acceleration (CPU-only for maximum portability)
- Conversational AI or LLM-based dialogue partners

## Decisions

### Speech-to-Text: faster-whisper (whisper.cpp wrapper) over raw Whisper Python
**Rationale**: faster-whisper provides the same model family with lower memory footprint and faster inference via C++ backend. It outputs word-level timestamps needed for pronunciation feedback. Raw Whisper Python has heavier dependencies and higher memory usage.

### Text-to-Speech: Piper over Coqui TTS / Mozilla TTS
**Rationale**: Piper is extremely lightweight (~50MB models), runs entirely on CPU, and supports multiple English accents (US, UK, Australian). Coqui TTS requires GPU for reasonable performance and has a much larger footprint.

### Pronunciation Feedback: Whisper word-level timestamps alignment
**Rationale**: Whisper naturally outputs word-level timestamps during transcription. By comparing the user's transcribed words against reference text and analyzing confidence scores per word, we can identify mispronunciations without needing a separate phoneme-level model. Words with low confidence or missing from transcription are flagged.

### Backend: Python FastAPI
**Rationale**: FastAPI provides async endpoints for streaming audio, WebSocket support for real-time transcription, and easy integration with the Whisper and Piper Python libraries.

### Frontend: Vanilla HTML/JS with WebRTC for microphone capture
**Rationale**: Keeps the stack minimal and dependency-free. Web Audio API handles microphone input, and the browser sends audio chunks to the backend via WebSocket. No build step needed.

### Configuration: `.env` with RAM_TIER variable
**Rationale**: A single `.env` variable (`RAM_TIER=8gb|16gb|32gb`) controls which models are downloaded. Docker Compose passes this to each service, which selects the appropriate model variant at startup.

### Model Persistence: Docker named volumes
**Rationale**: Models are downloaded once to named volumes (`whisper-models`, `piper-models`) and persist across container restarts. Rebuilding or updating the stack doesn't re-download models.

## Risks / Trade-offs

[Large model downloads on first run] → Models are cached in Docker volumes after initial download. Provide clear progress indicators during first startup.

[CPU-only inference may be slow on older hardware] → 8GB tier uses tiny/base models that trade accuracy for speed. Document expected latency per tier.

[Whisper word-level timestamps may not be perfectly accurate for all accents] → Confidence thresholds are configurable. The system flags low-confidence words rather than making hard right/wrong judgments.

[Memory pressure with multiple services] → Each service runs in its own container with memory limits defined in docker-compose.yml per RAM tier.

## Migration Plan

Not applicable — this is a new project with no existing deployment to migrate from.

## Open Questions

- Should we support GPU acceleration as an optional mode (CUDA containers)? Deferred until initial CPU-only stack is stable.
- Should the practice app include a lesson library, or is it purely free-form conversation practice? Starting with free-form; lessons can be added later.
