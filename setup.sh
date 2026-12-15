#!/usr/bin/env bash
# PiyoBatch macOS / Linux setup - creates .venv and installs dependencies.
set -euo pipefail
cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1; then
  echo "[ERROR] python3 not found. Install Python 3.12 from https://www.python.org/downloads/"
  echo "        On macOS with Homebrew: brew install python@3.12"
  exit 1
fi

if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "[WARN] FFmpeg not found on PATH. Rendering needs FFmpeg:"
  if [ "$(uname -s)" = "Darwin" ]; then
    echo "       brew install ffmpeg   (Homebrew: https://brew.sh)"
  else
    echo "       sudo apt install ffmpeg   (Debian/Ubuntu, or see https://ffmpeg.org/download.html)"
  fi
fi

if [ ! -d .venv ]; then
  echo "Creating virtual environment..."
  python3 -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .

echo
echo "Setup complete! Try:"
echo "  source .venv/bin/activate"
echo "  piyobatch doctor"
echo '  piyobatch generate --theme "富士山" --genre trivia'
echo "  piyobatch gui"
