#!/usr/bin/env bash
# macOS: build PaperTint.app, PaperTint-<version>.dmg, a .zip and SHA-256 checksums into dist/.
#
#   scripts/build_mac.sh            # universal (Apple Silicon + Intel)
#   PAPERTINT_ARCH=arm64 scripts/build_mac.sh
#
# Signing: set PAPERTINT_SIGN_IDENTITY="Developer ID Application: NAME (TEAMID)" to sign.
# Without it the build is UNSIGNED and only suitable for local testing (see docs/signing-and-notarization.md).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PY="${PYTHON:-$ROOT/desktop/.venv/bin/python}"
VERSION="$(sed -n 's/^__version__ = "\(.*\)"/\1/p' "$ROOT/desktop/src/papertint/__init__.py")"
DIST="$ROOT/dist"
WORK="$ROOT/build"
APP="$DIST/PaperTint.app"
DMG="$DIST/PaperTint-$VERSION.dmg"
ZIP="$DIST/PaperTint-$VERSION-macOS.zip"

[[ -n "$VERSION" ]] || { echo "Could not read version" >&2; exit 1; }
echo "==> Building PaperTint $VERSION (${PAPERTINT_ARCH:-universal2})"

rm -rf "$DIST" "$WORK"
[[ -f "$ROOT/assets/icon/PaperTint.icns" ]] || QT_QPA_PLATFORM=offscreen "$PY" "$ROOT/scripts/make_icon.py"
"$PY" -m PyInstaller --noconfirm --clean --distpath "$DIST" --workpath "$WORK" "$ROOT/desktop/papertint.spec"

# Verify bundle version matches source.
PLIST_VERSION="$(/usr/libexec/PlistBuddy -c 'Print :CFBundleShortVersionString' "$APP/Contents/Info.plist")"
[[ "$PLIST_VERSION" == "$VERSION" ]] || { echo "Version mismatch: $PLIST_VERSION != $VERSION" >&2; exit 1; }
echo "==> Architectures: $(lipo -archs "$APP/Contents/MacOS/PaperTint")"

# Remove the onedir leftover; keep only the .app.
rm -rf "$DIST/PaperTint"

echo "==> Creating ZIP"
ditto -c -k --sequesterRsrc --keepParent "$APP" "$ZIP"

echo "==> Creating DMG"
STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT
cp -R "$APP" "$STAGE/"
ln -s /Applications "$STAGE/Applications"
hdiutil create -quiet -volname "PaperTint $VERSION" -srcfolder "$STAGE" -fs HFS+ -format UDZO -ov "$DMG"

if [[ -n "${PAPERTINT_SIGN_IDENTITY:-}" ]]; then
  codesign --force --timestamp --sign "$PAPERTINT_SIGN_IDENTITY" "$DMG"
fi

echo "==> Checksums"
(cd "$DIST" && shasum -a 256 "$(basename "$DMG")" "$(basename "$ZIP")" > SHA256SUMS.txt && cat SHA256SUMS.txt)
echo "==> Done: $DIST"
