## 1. Project scaffolding

- [x] 1.1 Create directory structure: `backend/`, `frontend/`, `docker/`, `models/`
- [x] 1.2 Create `.env.example` with all configurable variables (RAM_TIER, PRONUNCIATION_THRESHOLD, accents, ports)
- [x] 1.3 Create root `docker-compose.yml` with service placeholders for whisper, piper, backend, and web

## 2. Speech-to-text service (faster-whisper)

- [x] 2.1 Create `docker/whisper/Dockerfile` based on Python slim image with faster-whisper installed
- [x] 2.2 Create Whisper service entrypoint script that downloads the model for the configured RAM tier on first run
- [x] 2.3 Implement a WebSocket server endpoint accepting 16kHz PCM audio chunks and returning incremental JSON transcription with word-level timestamps
- [x] 2.4 Implement word-level timestamp extraction from Whisper output (word, start, end, probability)
- [x] 2.5 Add the Whisper service to `docker-compose.yml` with volume mount for model persistence

## 3. Text-to-speech service (Piper)

- [x] 3.1 Create `docker/piper/Dockerfile` with Piper TTS installed
- [x] 3.2 Create Piper service entrypoint script that downloads US and UK voice models on first run
- [x] 3.3 Implement an HTTP endpoint accepting text and accent parameter, returning WAV audio
- [x] 3.4 Add the Piper service to `docker-compose.yml` with volume mount for voice model persistence

## 4. Backend API (FastAPI)

- [x] 4.1 Create `backend/` with FastAPI project structure (main.py, requirements.txt, Dockerfile)
- [x] 4.2 Implement WebSocket proxy endpoint connecting browser clients to the Whisper service
- [x] 4.3 Implement pronunciation feedback endpoint: accepts reference text + transcription data, returns per-word scoring (correct/mispronounced/missing) with confidence
- [x] 4.4 Implement TTS proxy endpoint forwarding text and accent to the Piper service
- [x] 4.5 Implement sentence library endpoint serving practice sentences by difficulty level
- [x] 4.6 Add CORS middleware for frontend access
- [x] 4.7 Create `backend/Dockerfile` and add the backend service to `docker-compose.yml`

## 5. Frontend web application

- [x] 5.1 Create `frontend/` with index.html, styles.css, and app.js
- [x] 5.2 Implement microphone capture using Web Audio API (16kHz mono PCM encoding)
- [x] 5.3 Implement WebSocket connection to backend for streaming audio and receiving real-time transcription
- [x] 5.4 Build transcription display area showing live text updates
- [x] 5.5 Build pronunciation feedback UI with color-coded word results (green/red/gray)
- [x] 5.6 Implement reference audio playback button fetching TTS audio from backend
- [x] 5.7 Implement sentence library browser with difficulty level filtering
- [x] 5.8 Implement English/French language toggle for all UI text
- [x] 5.9 Style the interface with modern, responsive CSS

## 6. RAM tier configuration

- [x] 6.1 Implement RAM tier logic in Whisper service: map 8gb→tiny, 16gb→small, 32gb→medium
- [x] 6.2 Implement RAM tier logic in Piper service: map tier to voice quality
- [x] 6.3 Add container memory limits to `docker-compose.yml` per RAM tier using env variable interpolation
- [x] 6.4 Validate RAM_TIER on startup with fallback to 8gb for invalid values

## 7. Documentation

- [x] 7.1 Create `README.md` in English covering: overview, architecture, quick start, RAM tier guide, pronunciation feedback explanation, troubleshooting
- [x] 7.2 Create `README.fr.md` in French with the same sections translated
- [x] 7.3 Add inline comments in `.env.example` explaining each variable

## 8. Integration and testing (manual — requires Docker runtime)

- [ ] 8.1 Test full pipeline: microphone → Whisper transcription → pronunciation feedback → display
- [ ] 8.2 Test TTS pipeline: reference text → Piper synthesis → audio playback
- [ ] 8.3 Verify model persistence across `docker compose down && docker compose up -d`
- [ ] 8.4 Test each RAM tier configuration (8gb, 16gb, 32gb) for correct model loading
- [ ] 8.5 Verify French UI language toggle works for all interface elements
