#!/bin/bash
# Build "GRIT AI Office.app" and a .dmg for one Mac architecture.
#   bash packaging/mac/build.sh arm64|x86_64
# Needs: macOS, curl, a Node.js folder in NODE_DIR (the build copies it into the app), GITHUB_TOKEN (optional).
# Signing: with the Apple secrets (packaging/mac/MAC_SIGNING.md) the app and .dmg are signed with GRIT's Developer ID and
# notarized by Apple (packaging/mac/sign_mac.sh); without them the app is ad-hoc signed, as before.
set -euo pipefail
ARCH="${1:-$(uname -m)}"
case "$ARCH" in
  arm64|aarch64) ARCH=arm64; TRIPLE=aarch64-apple-darwin ;;
  x86_64|x64) ARCH=x86_64; TRIPLE=x86_64-apple-darwin ;;
  *) echo "Unknown architecture: $ARCH"; exit 1 ;;
esac
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
NAME="GRIT AI Office"
VER="$(python3 -c "import json;print(json.load(open('$ROOT/packaging/version.json'))['version'])")"
OUT="$ROOT/dist"
APPB="$OUT/$NAME.app"
RES="$APPB/Contents/Resources"
rm -rf "$OUT" && mkdir -p "$APPB/Contents/MacOS" "$RES"

echo "── Python ($TRIPLE)"
PYURL="$(python3 "$ROOT/packaging/pick_python.py" "$TRIPLE")"
echo "$PYURL"
curl -fsSL "$PYURL" | tar -xz -C "$RES"          # → $RES/python
PY="$RES/python/bin/python3"
HOSTARCH="$(uname -m)"
if [ "$HOSTARCH" = "$ARCH" ]; then
  "$PY" -m pip install --no-cache-dir --upgrade pip
  "$PY" -m pip install --no-cache-dir -r "$ROOT/packaging/requirements.txt"
  "$PY" -m pip install --no-cache-dir -r "$ROOT/packaging/requirements-optional.txt" || echo "(optional packages skipped)"
else
  # Building for the other kind of Mac: this Mac can't run that Python, so a local Python 3.12 fetches the
  # ready-made packages for the target ($ARCH) straight into the bundled Python.
  HOSTPY="${HOST_PYTHON:-python3.12}"
  SITE="$(echo "$RES"/python/lib/python3.12/site-packages)"
  PLAT=(--platform "macosx_11_0_$ARCH" --platform macosx_11_0_universal2 --platform macosx_10_9_universal2)
  for v in 12 13 14 15; do PLAT+=(--platform "macosx_${v}_0_$ARCH"); done
  "$HOSTPY" -m pip install --no-cache-dir --target "$SITE" --upgrade --only-binary=:all: --python-version 3.12 \
    --implementation cp "${PLAT[@]}" -r "$ROOT/packaging/requirements.txt"
  "$HOSTPY" -m pip install --no-cache-dir --target "$SITE" --upgrade --only-binary=:all: --python-version 3.12 \
    --implementation cp "${PLAT[@]}" -r "$ROOT/packaging/requirements-optional.txt" || echo "(optional packages skipped)"
fi

echo "── Node.js"
mkdir -p "$RES/runtime"
if [ "$HOSTARCH" = "$ARCH" ]; then
  : "${NODE_DIR:?Set NODE_DIR to a Node.js folder (with bin/node)}"
  cp -R "$NODE_DIR" "$RES/runtime/node"
  "$RES/runtime/node/bin/node" --version
else
  NV="$(node --version)"; NA="$([ "$ARCH" = arm64 ] && echo arm64 || echo x64)"
  curl -fsSL "https://nodejs.org/dist/$NV/node-$NV-darwin-$NA.tar.gz" | tar -xz -C "$RES/runtime"
  mv "$RES/runtime/node-$NV-darwin-$NA" "$RES/runtime/node"
  file "$RES/runtime/node/bin/node"
fi

echo "── The office"
mkdir -p "$RES/app"
rsync -a --exclude node_modules --exclude 'video-engine/out' --exclude data --exclude .venv --exclude dist --exclude .git \
  --exclude .github --exclude tests --exclude outputs --exclude '__pycache__' --exclude install.sh "$ROOT/" "$RES/app/"
echo "── Compile the office's code (machine code, not readable text)"
HOSTPY="${HOST_PYTHON:-python3.12}"
"$HOSTPY" -m pip install --quiet --no-cache-dir cython setuptools
"$HOSTPY" "$ROOT/packaging/compile_app.py" "$RES/app" mac "$ARCH" "$(echo "$RES"/python/include/python3.12)"
if [ "$HOSTARCH" = "$ARCH" ]; then
  "$PY" "$ROOT/packaging/check_compiled.py" "$RES/app"
else  # can't run the other chip's Python here: at least check nothing readable is left
  "$HOSTPY" -c "import glob,os,sys; a=sys.argv[1]; left=[p for p in [os.path.join(a,'app.py')]+glob.glob(os.path.join(a,'core','*.py')) if os.path.isfile(p) and not p.endswith('__init__.py')]; sys.exit('readable code left: %s' % left if left else 0)" "$RES/app"
fi
rm -f "$RES/app/packaging/compile_app.py" "$RES/app/packaging/check_compiled.py" "$RES/app/packaging/developer_source.py"
rm -rf "$RES/app/packaging/keys" "$RES/app/docs" "$RES/app/CLAUDE.md"  # notes on how the code works: Developer licences get them with the code
if [ "$HOSTARCH" = "$ARCH" ]; then "$PY" -m compileall -q "$RES/app" >/dev/null || true; else "${HOST_PYTHON:-python3.12}" -m compileall -q "$RES/app" >/dev/null || true; fi
file "$PY" "$(ls "$RES"/python/lib/python3.12/site-packages/numpy/_core/*.so 2>/dev/null | head -1)" || true

# The app's start file is a small program built for this Mac chip ($ARCH), not a script: macOS treats script apps as
# Intel apps and asks Apple-chip Macs to install Rosetta.
clang -O2 -arch "$ARCH" -mmacosx-version-min=11.0 -o "$APPB/Contents/MacOS/$NAME" "$ROOT/packaging/mac/launcher.c"
file "$APPB/Contents/MacOS/$NAME"

echo "── Icon"
ICONSET="$OUT/icon.iconset"; mkdir -p "$ICONSET"
for s in 16 32 128 256 512; do
  sips -z $s $s "$ROOT/packaging/assets/icon.png" --out "$ICONSET/icon_${s}x${s}.png" >/dev/null
  sips -z $((s*2)) $((s*2)) "$ROOT/packaging/assets/icon.png" --out "$ICONSET/icon_${s}x${s}@2x.png" >/dev/null
done
iconutil -c icns "$ICONSET" -o "$RES/icon.icns"; rm -rf "$ICONSET"

cat > "$APPB/Contents/Info.plist" <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleName</key><string>$NAME</string>
  <key>CFBundleDisplayName</key><string>$NAME</string>
  <key>CFBundleIdentifier</key><string>io.grittech.aioffice</string>
  <key>CFBundleExecutable</key><string>$NAME</string>
  <key>CFBundleIconFile</key><string>icon</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleShortVersionString</key><string>$VER</string>
  <key>CFBundleVersion</key><string>$VER</string>
  <key>LSMinimumSystemVersion</key><string>11.0</string>
  <key>LSArchitecturePriority</key><array><string>$ARCH</string></array>
  <key>NSHighResolutionCapable</key><true/>
  <key>NSMicrophoneUsageDescription</key><string>Talk to your AI office with your voice.</string>
  <key>NSAppleEventsUsageDescription</key><string>Open apps and save Numbers or Pages copies when you ask the team to.</string>
</dict></plist>
PL

echo "── Check: every program inside is for $ARCH"
WRONG="$(find "$APPB" -type f \( -perm -u+x -o -name '*.so' -o -name '*.dylib' \) -print0 | xargs -0 file 2>/dev/null \
  | grep 'Mach-O' | grep -v '(for architecture' | grep -v 'universal binary' | grep -v "$ARCH" || true)"
if [ -n "$WRONG" ]; then echo "Programs for the wrong chip:"; echo "$WRONG" | head -20; exit 1; fi
echo "All programs match $ARCH"

echo "── Signing (Developer ID and Apple notarization when the Apple secrets are set, otherwise ad-hoc)"
bash "$ROOT/packaging/mac/sign_mac.sh" app "$APPB"

echo "── Disk image"
STAGE="$OUT/dmg"; mkdir -p "$STAGE"
cp -R "$APPB" "$STAGE/"
ln -s /Applications "$STAGE/Applications"
[ -n "${APPLE_CERT_P12_BASE64:-}" ] || cp "$ROOT/packaging/mac/How to open.txt" "$STAGE/" 2>/dev/null || true  # only the unsigned app needs it
DMG="$OUT/GRIT-AI-Office-$VER-mac-$ARCH.dmg"
hdiutil create -volname "$NAME" -srcfolder "$STAGE" -ov -format UDZO "$DMG"
rm -rf "$STAGE"
bash "$ROOT/packaging/mac/sign_mac.sh" dmg "$DMG"
du -sh "$APPB" "$DMG"
echo "Built $DMG"
