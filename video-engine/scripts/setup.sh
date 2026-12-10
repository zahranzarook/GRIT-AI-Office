#!/bin/bash
# bash scripts/setup.sh [--sinhala]   — idempotent environment setup (works in the Claude sandbox and on a Mac/Linux box)
cd "$(dirname "$0")/.." || exit 1
echo "== node deps";   [ -d node_modules ] || npm install --no-audit --no-fund 2>&1 | tail -2
echo "== python deps"; python3 -c "import kokoro_onnx, soundfile, scipy, numpy" 2>/dev/null || pip install -q kokoro-onnx soundfile scipy numpy 2>&1 | tail -1 || pip install -q --break-system-packages kokoro-onnx soundfile scipy numpy 2>&1 | tail -1
python3 -c "import kokoro_onnx, soundfile, scipy, numpy" 2>/dev/null || pip install -q --break-system-packages kokoro-onnx soundfile scipy numpy 2>&1 | tail -1
echo "== ffmpeg";      ffmpeg -version | head -1 || echo "INSTALL ffmpeg (brew install ffmpeg / apt-get install ffmpeg)"
KD=${KOKORO_DIR:-$HOME/.cache/kokoro}; mkdir -p "$KD"
echo "== kokoro model ($KD)"
BASE=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -s "$KD/kokoro.onnx" ] || curl -sL -o "$KD/kokoro.onnx" $BASE/kokoro-v1.0.onnx
[ -s "$KD/voices.bin" ]  || curl -sL -o "$KD/voices.bin"  $BASE/voices-v1.0.bin
ls -la "$KD" | tail -2
echo "== sfx + grain"
[ -s public/sfx/click.wav ] || python3 scripts/make_sfx.py
[ -s public/grain.png ] || ffmpeg -loglevel error -y -f lavfi -i "color=c=gray:s=512x512,noise=alls=80:allf=t+u" -frames:v 1 public/grain.png
mkdir -p public/voice out briefs
if [ "$1" = "--sinhala" ]; then
  echo "== sinhala support (root/apt only): espeak-ng + Noto fonts"
  (apt-get update -q && apt-get install -y -q espeak-ng fonts-noto-core) 2>&1 | tail -1
  echo "For a natural Sinhala voice on a machine with internet: pip install edge-tts, then tts.py --engine edge --voice si-LK-ThiliniNeural"
fi
fc-list 2>/dev/null | grep -qi "inter" || echo "NOTE: Inter font not found; text falls back to system-ui. (apt-get install fonts-inter / brew install --cask font-inter)"
echo "setup done"
