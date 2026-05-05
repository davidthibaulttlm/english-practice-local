#!/bin/bash
# ============================================================
# Local AI English Practice - Setup Script
# Validates configuration and prepares the stack for startup.
# ============================================================
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "============================================"
echo "  Local AI English Practice - Setup"
echo "============================================"
echo ""

# Check for .env file
if [ ! -f ".env" ]; then
  if [ ! -f ".env.example" ]; then
    echo "[ERROR] .env.example not found. Cannot create .env"
    exit 1
  fi
  echo "[SETUP] Creating .env from .env.example..."
  cp .env.example .env
  echo "[SETUP] Done. Edit .env to configure your RAM tier."
  echo ""
fi

# Source .env to get values
set -a
source .env
set +a

# Validate RAM_TIER
VALID_TIERS=("8gb" "16gb" "32gb")
RAM_TIER="${RAM_TIER:-8gb}"

tier_valid=false
for tier in "${VALID_TIERS[@]}"; do
  if [ "$RAM_TIER" = "$tier" ]; then
    tier_valid=true
    break
  fi
done

if [ "$tier_valid" = false ]; then
  echo "[WARN] Invalid RAM_TIER='$RAM_TIER'. Valid values: 8gb, 16gb, 32gb"
  echo "[WARN] Defaulting to 8gb"
  RAM_TIER="8gb"
  sed -i "s/^RAM_TIER=.*/RAM_TIER=8gb/" .env
fi

echo "[CONFIG] RAM_TIER = $RAM_TIER"

# Set memory limits based on tier
case "$RAM_TIER" in
  8gb)
    WHISPER_MEMORY_LIMIT="${WHISPER_MEMORY_LIMIT:-2G}"
    PIPER_MEMORY_LIMIT="${PIPER_MEMORY_LIMIT:-1G}"
    BACKEND_MEMORY_LIMIT="${BACKEND_MEMORY_LIMIT:-512M}"
    ;;
  16gb)
    WHISPER_MEMORY_LIMIT="${WHISPER_MEMORY_LIMIT:-4G}"
    PIPER_MEMORY_LIMIT="${PIPER_MEMORY_LIMIT:-1G}"
    BACKEND_MEMORY_LIMIT="${BACKEND_MEMORY_LIMIT:-512M}"
    ;;
  32gb)
    WHISPER_MEMORY_LIMIT="${WHISPER_MEMORY_LIMIT:-8G}"
    PIPER_MEMORY_LIMIT="${PIPER_MEMORY_LIMIT:-2G}"
    BACKEND_MEMORY_LIMIT="${BACKEND_MEMORY_LIMIT:-1G}"
    ;;
esac

# Update .env with resolved memory limits
sed -i "s/^WHISPER_MEMORY_LIMIT=.*/WHISPER_MEMORY_LIMIT=$WHISPER_MEMORY_LIMIT/" .env
sed -i "s/^PIPER_MEMORY_LIMIT=.*/PIPER_MEMORY_LIMIT=$PIPER_MEMORY_LIMIT/" .env
sed -i "s/^BACKEND_MEMORY_LIMIT=.*/BACKEND_MEMORY_LIMIT=$BACKEND_MEMORY_LIMIT/" .env

echo "[CONFIG] Whisper memory limit: $WHISPER_MEMORY_LIMIT"
echo "[CONFIG] Piper memory limit:   $PIPER_MEMORY_LIMIT"
echo "[CONFIG] Backend memory limit:  $BACKEND_MEMORY_LIMIT"
echo ""

# Check Docker
if ! command -v docker &> /dev/null; then
  echo "[ERROR] Docker is not installed. Please install Docker and try again."
  exit 1
fi

if ! docker compose version &> /dev/null 2>&1; then
  echo "[ERROR] Docker Compose is not available. Please install Docker Compose v2."
  exit 1
fi

echo "[OK] Docker and Docker Compose are available."
echo ""
echo "============================================"
echo "  Setup complete!"
echo "  Run: docker compose up -d"
echo "  Then open: http://localhost:$BACKEND_PORT"
echo "============================================"
