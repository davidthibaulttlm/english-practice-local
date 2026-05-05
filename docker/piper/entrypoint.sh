#!/bin/bash
set -e

RAM_TIER="${RAM_TIER:-8gb}"
MODEL_DIR="/app/models"
mkdir -p "$MODEL_DIR"

QUALITY="${PIPER_VOICE_QUALITY:-standard}"
case "$QUALITY" in
  high-quality|high)
    US_TIER="high"
    # Alan UK has no "high" on rhasspy/piper-voices — keep medium for UK
    UK_TIER="medium"
    ;;
  *)
    US_TIER="medium"
    UK_TIER="medium"
    ;;
esac

US_VOICE="en_US-lessac-${US_TIER}"
UK_VOICE="en_GB-alan-${UK_TIER}"

echo "RAM_TIER=$RAM_TIER -> Piper PIPER_VOICE_QUALITY=$QUALITY (US=$US_VOICE UK=$UK_VOICE)"

download_voice_nested() {
    local rel_path="$1"
    local name="$2"
    local output_dir="$MODEL_DIR/$name"
    if [ -d "$output_dir" ] && [ -f "$output_dir/$name.onnx" ]; then
        echo "Voice $name already cached, skipping download"
        return
    fi

    echo "Downloading voice: $name (path $rel_path)"
    mkdir -p "$output_dir"
    local base="https://huggingface.co/rhasspy/piper-voices/resolve/main/en/${rel_path}"

    wget -q "${base}/${name}.onnx" -O "$output_dir/$name.onnx" || \
    curl -sL "${base}/${name}.onnx" -o "$output_dir/$name.onnx"

    wget -q "${base}/${name}.onnx.json" -O "$output_dir/$name.onnx.json" || \
    curl -sL "${base}/${name}.onnx.json" -o "$output_dir/$name.onnx.json"

    echo "Voice $name downloaded"
}

download_voice_nested "en_US/lessac/${US_TIER}" "$US_VOICE"
download_voice_nested "en_GB/alan/${UK_TIER}" "$UK_VOICE"

echo "All voices ready. Starting Piper TTS server..."
exec python server.py
