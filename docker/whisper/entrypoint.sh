#!/bin/bash
set -e

RAM_TIER="${RAM_TIER:-8gb}"
MODEL_DIR="/app/models"
mkdir -p "$MODEL_DIR"

# Map RAM tier to Whisper model size
case "$RAM_TIER" in
  8gb)  WHISPER_MODEL="tiny" ;;
  16gb) WHISPER_MODEL="small" ;;
  32gb) WHISPER_MODEL="medium" ;;
  *)    WHISPER_MODEL="tiny" ;;
esac

echo "RAM_TIER=$RAM_TIER -> Whisper model: $WHISPER_MODEL"

# The model is downloaded lazily on first use by faster-whisper
# and cached in the HuggingFace cache directory.
# We set the cache to our persistent volume.
export HF_HUB_CACHE="$MODEL_DIR"

exec python server.py
