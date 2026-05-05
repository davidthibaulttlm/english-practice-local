## Why

Language learners need a privacy-first, offline-capable English practice tool that provides real-time speech recognition, text-to-speech, and pronunciation feedback — without relying on cloud APIs. This stack makes it possible to run everything locally with models sized to the user's hardware (8GB / 16GB / 32GB RAM tiers).

## What Changes

- Adds a complete Docker Compose stack running locally: Whisper (speech-to-text), a text-to-speech engine (piper), and a web application for English practice
- Provides `.env`-based configuration so users select their RAM tier and the stack pulls appropriately-sized models automatically
- Implements pronunciation feedback using Whisper's word-level timestamps to compare user speech against reference pronunciations
- Includes a comprehensive README in both English and French

## Capabilities

### New Capabilities

- **speech-to-text**: Whisper-based speech recognition service with word-level timestamp extraction for pronunciation analysis
- **text-to-speech**: Piper-based local TTS service for generating reference audio in multiple English accents
- **pronunciation-feedback**: Word-level pronunciation scoring by aligning Whisper timestamps against reference text, identifying mispronounced words with timing and confidence data
- **practice-web-app**: Frontend application providing conversational practice interface with real-time transcription, audio playback, and pronunciation scoring
- **ram-tier-config**: Environment-driven model selection (8GB / 16GB / 32GB) with corresponding Whisper and TTS model variants, data volume persistence

### Modified Capabilities

(No existing capabilities to modify — this is a new project.)

## Impact

- New dependencies: Docker, Docker Compose (user-side); Whisper.cpp or faster-whisper, Piper TTS, Python backend, frontend framework (project-side)
- New directories: `docker/`, `backend/`, `frontend/`, configuration files
- Data volumes for model persistence across container restarts
- No external API dependencies — fully self-hosted
