# Local AI English Practice

A privacy-first, fully offline English pronunciation practice tool running on your local machine. Practice speaking English with real-time speech recognition, text-to-speech reference audio, and word-level pronunciation feedback — no cloud APIs required.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**[Documentation en Fran\u00e7ais](README.fr.md)**

---

## Features

- **Speech-to-Text**: Real-time transcription powered by Whisper (faster-whisper) with word-level timestamps
- **Text-to-Speech**: Reference audio in US and UK English accents powered by Piper TTS
- **Pronunciation Feedback**: Word-level scoring using Whisper's confidence scores — see which words you mispronounced
- **RAM-Tier Models**: Choose your model size based on your hardware (8GB / 16GB / 32GB RAM)
- **Persistent Models**: Models are downloaded once and cached in Docker volumes
- **Bilingual UI**: Interface available in English and French
- **Sentence Library**: Practice sentences organized by difficulty (Beginner, Intermediate, Advanced)

---

## Architecture

```
┌──────────────┐     WebSocket     ┌──────────────────┐
│   Browser    │ ◄───────────────► │   Whisper        │
│  (Frontend)  │                   │   (STT Service)  │
└──────┬───────┘                   └──────────────────┘
       │ HTTP
       │
       ▼
┌──────────────┐     HTTP          ┌──────────────────┐
│   Backend    │ ◄───────────────► │   Piper          │
│  (FastAPI)   │                   │   (TTS Service)  │
└──────────────┘                   └──────────────────┘
```

- **Whisper Service** (`docker/whisper/`): faster-whisper WebSocket server for speech recognition with word-level timestamps
- **Piper Service** (`docker/piper/`): Piper TTS HTTP server for generating reference audio
- **Backend** (`backend/`): FastAPI application proxying between frontend and AI services, providing pronunciation scoring
- **Frontend** (`frontend/`): Vanilla HTML/CSS/JS application served by the backend

---

## Quick Start

### Prerequisites

- Docker and Docker Compose (v2+)
- At least 8GB of RAM (16GB recommended)

### Installation

```bash
# 1. Clone the repository
git clone <repo-url>
cd english-practice-local

# 2. Run the setup script
chmod +x setup.sh
./setup.sh

# 3. Start the stack
docker compose up -d

# 4. Open http://localhost:8000 in your browser
```

### First-Run Model Download

On first startup, the stack will download Whisper and Piper models. This may take several minutes depending on your RAM tier and internet connection:

| RAM Tier | Whisper Model | Size   | Expected Download Time |
|----------|--------------|--------|----------------------|
| 8gb      | tiny         | ~75MB  | ~1 minute            |
| 16gb     | small        | ~244MB | ~3 minutes           |
| 32gb     | medium       | ~768MB | ~8 minutes           |

Models are cached in Docker volumes and won't be re-downloaded on subsequent startups.

---

## Configuration

### RAM Tier Selection

Edit `.env` to select your RAM tier:

```bash
# Options: 8gb, 16gb, 32gb
RAM_TIER=8gb
```

| Tier | Whisper Model | Accuracy | Speed     | Min RAM |
|------|--------------|----------|-----------|---------|
| 8gb  | tiny         | Basic    | Fast      | 8GB     |
| 16gb | small        | Good     | Moderate  | 16GB    |
| 32gb | medium       | Excellent| Slower    | 32GB    |

### Other Settings

| Variable | Default | Description |
|----------|---------|-------------|
| `PRONUNCIATION_THRESHOLD` | `0.6` | Confidence threshold (0.0-1.0) for marking words as mispronounced |
| `TTS_ACCENT` | `en-US` | Default TTS accent (`en-US` or `en-GB`) |
| `BACKEND_PORT` | `8000` | Backend API port |
| `WHISPER_PORT` | `8765` | Whisper WebSocket port |
| `PIPER_PORT` | `5000` | Piper TTS port |
| `WHISPER_LANGUAGE` | `en` | Whisper transcription language code |

---

## How Pronunciation Feedback Works

The pronunciation feedback system uses Whisper's built-in word-level confidence scoring:

1. **You speak** a reference sentence into your microphone
2. **Whisper transcribes** your speech with per-word confidence scores and timestamps
3. **The backend aligns** your transcribed words against the reference sentence
4. **Each word is scored**:
   - \u2705 **Correct** (green): Word matched with confidence \u2265 threshold
   - \u274c **Mispronounced** (red): Word transcribed with low confidence
   - \u274c **Missing** (gray): Word not detected in your speech
5. **Overall score** is the percentage of correctly pronounced words

The confidence threshold is configurable via `PRONUNCIATION_THRESHOLD` in `.env`.

---

## Usage

1. **Select a sentence** from the Sentence Library (left panel)
2. **Click "Listen"** to hear the reference pronunciation
3. **Click "Start Speaking"** and read the sentence aloud
4. **Click "Stop"** when finished
5. **Click "Check Pronunciation"** to see your word-level feedback
6. **Review feedback**: Green words are correct, red words need practice, gray words were missed

---

## Troubleshooting

### Container won't start

```bash
# Check logs
docker compose logs whisper
docker compose logs piper
docker compose logs backend
```

### Out of memory errors

Lower your `RAM_TIER` in `.env` or reduce memory limits:

```bash
RAM_TIER=8gb
WHISPER_MEMORY_LIMIT=1G
```

### Microphone not working

- Make sure your browser has microphone permissions for `localhost`
- Try Chrome or Firefox (best Web Audio API support)
- Ensure no other application is using your microphone

### Models fail to download

- Check your internet connection
- Models are downloaded from HuggingFace (Whisper) and the Piper voices repository
- You can manually download models and place them in the Docker volumes

### Slow transcription

- CPU-only inference is expected to be slower than GPU
- Use the `8gb` tier (tiny model) for fastest performance
- The `32gb` tier (medium model) provides best accuracy but is slower

---

## Stopping and Cleaning Up

```bash
# Stop services (models are preserved)
docker compose down

# Stop and remove models (will re-download on next start)
docker compose down -v
```

---

## License

MIT
