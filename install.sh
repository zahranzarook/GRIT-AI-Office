#!/bin/bash
# GRIT AI Office installer (Mac) — run once:  bash install.sh
set -e
cd "$(dirname "$0")"
DIR="$(pwd)"
PORT=8790
bold(){ printf "\n\033[1m%s\033[0m\n" "$1"; }

bold "1/4  Your local AI model"
RAM_GB=$(( $(sysctl -n hw.memsize 2>/dev/null || echo 8589934592) / 1073741824 ))
if [ "$RAM_GB" -ge 16 ]; then PICK="qwen3.5:9b"; else PICK="qwen3.5:4b"; fi
echo "This computer has ${RAM_GB} GB of memory. Best model for it: $PICK"
if ! command -v ollama >/dev/null 2>&1 && [ ! -x /usr/local/bin/ollama ] && [ ! -d "/Applications/Ollama.app" ]; then
  echo "Ollama (the free app that runs AI models on your computer) isn't installed."
  echo "Get it from https://ollama.com, open it once, then run this installer again."; exit 1
fi
OLLAMA_BIN="$(command -v ollama || echo /usr/local/bin/ollama)"
if "$OLLAMA_BIN" list 2>/dev/null | awk 'NR>1{print $1}' | grep -qx "$PICK"; then
  echo "✓ $PICK is ready"
else
  printf "Download %s now (a few GB, one time)? [Y/n] " "$PICK"; read -r ans || ans="y"
  if [[ ! "$ans" =~ ^[Nn] ]]; then "$OLLAMA_BIN" pull "$PICK" || echo "⚠ Couldn't download it. Open the Ollama app and run: ollama pull $PICK"; fi
  if ! "$OLLAMA_BIN" list 2>/dev/null | awk 'NR>1{print $1}' | grep -qx "$PICK"; then  # not downloaded: use a model already here
    HAVE=$("$OLLAMA_BIN" list 2>/dev/null | awk 'NR>1{print $1}' | grep -v -i embed | head -1)
    if [ -n "$HAVE" ]; then PICK="$HAVE"; echo "Using $PICK, already on this computer (change it any time in Settings)."; fi
  fi
fi
mkdir -p data
[ -f data/settings.json ] || printf '{\n  "model": "%s"\n}\n' "$PICK" > data/settings.json

bold "2/4  Creating a private Python environment"
PY=/usr/bin/python3; command -v python3 >/dev/null && PY="$(command -v python3)"
"$PY" -m venv .venv
.venv/bin/python -m pip install --quiet --upgrade pip || true

bold "3/4  Installing free extras (web search, Word and Excel files, voice, video tools)"
.venv/bin/python -m pip install --quiet ddgs python-docx openpyxl numpy soundfile scipy pillow edge-tts vosk imageio-ffmpeg \
  && echo "✓ Installed" \
  || echo "⚠ Couldn't install some extras. The office still works (built-in search, English voice only)."
command -v node >/dev/null 2>&1 || [ -x /opt/homebrew/bin/node ] || [ -x /usr/local/bin/node ] || echo "ℹ Node.js not found: only the video editor needs it (https://nodejs.org)."

bold "4/4  Creating the app"
mkdir -p "$HOME/Applications"
APP="$HOME/Applications/GRIT AI Office.app"
rm -rf "$APP"
osacompile -o "$APP" -e "do shell script \"cd '$DIR' && AI_OFFICE_PORT=$PORT nohup '$DIR/.venv/bin/python' app.py > '$DIR/data/app.log' 2>&1 &\"" >/dev/null
echo "✓ Created ~/Applications/GRIT AI Office.app (open it from Spotlight, Launchpad or the Dock)"

printf "\nStart the office automatically when you log in, so scheduled bots can run? [y/N] "
read -r ans || ans="n"
PLIST="$HOME/Library/LaunchAgents/io.grittech.aioffice.plist"
if [[ "$ans" =~ ^[Yy] ]]; then
  mkdir -p "$HOME/Library/LaunchAgents"
  cat > "$PLIST" <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>io.grittech.aioffice</string>
  <key>ProgramArguments</key><array><string>$DIR/.venv/bin/python</string><string>$DIR/app.py</string><string>--no-window</string></array>
  <key>EnvironmentVariables</key><dict><key>AI_OFFICE_PORT</key><string>$PORT</string></dict>
  <key>WorkingDirectory</key><string>$DIR</string>
  <key>RunAtLoad</key><true/><key>KeepAlive</key><true/>
  <key>StandardOutPath</key><string>$DIR/data/app.log</string><key>StandardErrorPath</key><string>$DIR/data/app.log</string>
</dict></plist>
PL
  launchctl unload "$PLIST" 2>/dev/null || true
  launchctl load "$PLIST"
  echo "✓ The office now runs in the background from login."
fi

lsof -ti tcp:$PORT 2>/dev/null | xargs kill 2>/dev/null || true  # stop an older copy of the office (not other apps)
sleep 1
bold "Done! Opening your AI office…"
open "$APP"
