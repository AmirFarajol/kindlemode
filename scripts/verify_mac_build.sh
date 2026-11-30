#!/usr/bin/env bash
# Smoke-test a built DMG: mount it, check contents, launch the app briefly, and verify checksums.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DIST="$ROOT/dist"
DMG="$(ls "$DIST"/KindleMode-*.dmg | head -1)"

(cd "$DIST" && shasum -a 256 -c SHA256SUMS.txt)

MNT="$(mktemp -d)"
hdiutil attach -quiet -nobrowse -readonly -mountpoint "$MNT" "$DMG"
trap 'hdiutil detach -quiet "$MNT" || true; rm -rf "$MNT"' EXIT
[[ -d "$MNT/KindleMode.app" ]] || { echo "KindleMode.app missing from DMG" >&2; exit 1; }
[[ -L "$MNT/Applications" ]] || { echo "Applications link missing from DMG" >&2; exit 1; }
# PyInstaller always applies an ad-hoc signature, which is NOT distribution signing.
AUTHORITY="$(codesign -dv --verbose=2 "$MNT/KindleMode.app" 2>&1 | sed -n 's/^Authority=//p' | head -1)"
if [[ "$AUTHORITY" == Developer\ ID\ Application* ]] && codesign --verify --deep --strict "$MNT/KindleMode.app"; then
  echo "Signature: $AUTHORITY"
  spctl --assess --type execute --verbose "$MNT/KindleMode.app" || echo "Gatekeeper: not accepted (is it notarised?)"
elif [[ "${REQUIRE_DEVELOPER_ID:-0}" == 1 ]]; then
  echo "Signature: missing Developer ID — refusing (REQUIRE_DEVELOPER_ID=1)" >&2; exit 1
else
  echo "Signature: UNSIGNED development build (ad-hoc only). Gatekeeper will block it on other Macs."
fi

# Run the bundled binary's command-line mode: proves Qt loads, the filters are bundled and the
# macOS backend loads — without changing the screen colours of the machine running the check.
BIN="$MNT/KindleMode.app/Contents/MacOS/KindleMode"
OUT="$("$BIN" --list)"
echo "$OUT"
grep -q "paper" <<<"$OUT" || { echo "filters missing from bundle" >&2; exit 1; }
"$BIN" --reset
[[ "$(/usr/libexec/PlistBuddy -c 'Print :LSUIElement' "$MNT/KindleMode.app/Contents/Info.plist")" == "true" ]] || { echo "LSUIElement not set" >&2; exit 1; }
echo "Bundle smoke test: OK"
