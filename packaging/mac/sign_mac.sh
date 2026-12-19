#!/bin/bash
# GRIT AI Office: sign the Mac app with GRIT's Developer ID certificate, have Apple notarize it, and staple the ticket,
# so it opens on any Mac with only the usual "downloaded from the internet" question (no "Open Anyway").
# The same Apple set-up as GRIT Film Studio (its packaging/MAC_SIGNING.md): the same five secrets, copied into this
# repository. Without them the app keeps its ad-hoc signature, as before, and the build says so.
#
#   packaging/mac/sign_mac.sh app "dist/GRIT AI Office.app"     sign, notarize and staple the app
#   packaging/mac/sign_mac.sh dmg "dist/GRIT-AI-Office-…dmg"     sign, notarize and staple the disk image
#
# Secrets (GitHub › Settings › Secrets and variables › Actions):
#   APPLE_CERT_P12_BASE64  the "Developer ID Application" certificate and its private key, exported as .p12, base64
#   APPLE_CERT_PASSWORD    the password chosen when exporting the .p12
#   APPLE_API_KEY_P8       the App Store Connect API key file (AuthKey_XXXXXXXXXX.p8), its whole text
#   APPLE_API_KEY_ID       that key's Key ID
#   APPLE_API_ISSUER_ID    the Issuer ID shown above the keys
set -euo pipefail
KIND="$1"
TARGET="$2"
HERE="$(cd "$(dirname "$0")" && pwd)"
ENT="$HERE/entitlements.plist"

if [ -z "${APPLE_CERT_P12_BASE64:-}" ]; then
  if [ "$KIND" = app ]; then
    echo "::warning::No Developer ID certificate (APPLE_CERT_P12_BASE64): the Mac app is only ad-hoc signed, so macOS will ask users to allow it."
    codesign --force --deep --sign - "$TARGET"
    codesign --verify --deep --strict "$TARGET"
  fi
  exit 0
fi
for v in APPLE_CERT_PASSWORD APPLE_API_KEY_P8 APPLE_API_KEY_ID APPLE_API_ISSUER_ID; do
  [ -n "${!v:-}" ] || { echo "::error::$v is not set (see packaging/mac/MAC_SIGNING.md)"; exit 1; }
done

WORK="$(mktemp -d)"
KC="$WORK/signing.keychain-db"
KCPW="$(uuidgen)"
cleanup() { security delete-keychain "$KC" >/dev/null 2>&1 || true; rm -rf "$WORK"; }
trap cleanup EXIT

# 1. a throwaway keychain holding only the certificate, for this step
echo "$APPLE_CERT_P12_BASE64" | base64 --decode > "$WORK/cert.p12"
security create-keychain -p "$KCPW" "$KC"
security set-keychain-settings -lut 21600 "$KC"
security unlock-keychain -p "$KCPW" "$KC"
security import "$WORK/cert.p12" -k "$KC" -P "$APPLE_CERT_PASSWORD" -T /usr/bin/codesign
# Apple's "Developer ID Certification Authority" (G2) intermediate: without it the certificate has no chain to Apple.
curl -fsSL --retry 3 -o "$WORK/DeveloperIDG2CA.cer" https://www.apple.com/certificateauthority/DeveloperIDG2CA.cer
openssl x509 -inform DER -in "$WORK/DeveloperIDG2CA.cer" -noout -subject | grep -q 'Developer ID Certification Authority' \
  || { echo "::error::Downloaded DeveloperIDG2CA.cer is not Apple's Developer ID intermediate"; exit 1; }
security import "$WORK/DeveloperIDG2CA.cer" -k "$KC" -t cert
security set-key-partition-list -S apple-tool:,apple:,codesign: -s -k "$KCPW" "$KC" >/dev/null
security list-keychains -d user -s "$KC" $(security list-keychains -d user | tr -d '"')
IDENTITY="$(security find-identity -v -p codesigning "$KC" | grep -o '"Developer ID Application: [^"]*"' | head -1 | tr -d '"')"
[ -n "$IDENTITY" ] || { echo "::error::The .p12 has no 'Developer ID Application' certificate"; security find-identity -v "$KC"; exit 1; }
echo "Signing as: $IDENTITY"
SIGN=(codesign --force --options runtime --timestamp --sign "$IDENTITY")

notarize() {  # $1: the zip or dmg to send to Apple
  printf '%s\n' "$APPLE_API_KEY_P8" > "$WORK/key.p8"
  xcrun notarytool submit "$1" --key "$WORK/key.p8" --key-id "$APPLE_API_KEY_ID" --issuer "$APPLE_API_ISSUER_ID" \
    --wait --timeout 60m --output-format json | tee "$WORK/notary.json"
  local status id
  status="$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1])).get("status",""))' "$WORK/notary.json")"
  if [ "$status" != "Accepted" ]; then
    id="$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1])).get("id",""))' "$WORK/notary.json")"
    echo "::error::Apple didn't notarize it (status: $status). Apple's report:"
    [ -n "$id" ] && xcrun notarytool log "$id" --key "$WORK/key.p8" --key-id "$APPLE_API_KEY_ID" --issuer "$APPLE_API_ISSUER_ID" || true
    exit 1
  fi
}

if [ "$KIND" = dmg ]; then
  "${SIGN[@]}" "$TARGET"
  notarize "$TARGET"
  xcrun stapler staple "$TARGET"
  xcrun stapler validate "$TARGET"
  echo "Signed, notarized and stapled: $TARGET"
  exit 0
fi

APP="$TARGET"
MAIN="$APP/Contents/MacOS/$(/usr/libexec/PlistBuddy -c 'Print CFBundleExecutable' "$APP/Contents/Info.plist")"

# 2. sign every program and library inside, the deepest first, then the app. Apple notarizes only an app whose every
#    program has the hardened runtime and a secure timestamp. Programs that run as their own process (Python, Node.js,
#    ffmpeg and the like) get the entitlements; libraries don't need them.
find "$APP/Contents/Resources" -type f \( -perm -u+x -o -name '*.so' -o -name '*.dylib' \) -print0 \
  | while IFS= read -r -d '' f; do
      case "$(file -b "$f")" in
        *Mach-O*executable*) echo "$f" >> "$WORK/programs.txt" ;;
        *Mach-O*) echo "$f" >> "$WORK/libraries.txt" ;;
      esac
    done
touch "$WORK/programs.txt" "$WORK/libraries.txt"
echo "Signing $(wc -l < "$WORK/libraries.txt") libraries and $(wc -l < "$WORK/programs.txt") programs"
awk '{ print length, $0 }' "$WORK/libraries.txt" | sort -rn | cut -d' ' -f2- | while IFS= read -r f; do "${SIGN[@]}" "$f"; done
while IFS= read -r f; do "${SIGN[@]}" --entitlements "$ENT" "$f"; done < "$WORK/programs.txt"
"${SIGN[@]}" --entitlements "$ENT" "$MAIN"
"${SIGN[@]}" --entitlements "$ENT" "$APP"
codesign --verify --deep --strict --verbose=2 "$APP"

# 3. notarize: Apple scans the app (usually a few minutes, longer for a big app) and issues a ticket
ditto -c -k --keepParent "$APP" "$WORK/notarize.zip"
notarize "$WORK/notarize.zip"

# 4. staple the ticket into the app, so it opens cleanly even offline, and check it the way a user's Mac will
xcrun stapler staple "$APP"
xcrun stapler validate "$APP"
spctl --assess --type execute --verbose=4 "$APP" 2>&1 | tee "$WORK/spctl.txt"
grep -q "Notarized Developer ID" "$WORK/spctl.txt" || { echo "::error::Gatekeeper doesn't see a notarized Developer ID app"; exit 1; }
echo "Signed, notarized and stapled: $APP"
