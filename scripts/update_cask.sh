#!/usr/bin/env bash
# Render the Homebrew cask for a PUBLISHED release, after verifying the download.
#
#   scripts/update_cask.sh 0.1.0 > ../homebrew-kindlemode/Casks/kindlemode.rb
#
# Refuses to produce a cask if the DMG URL is unreachable, the checksum doesn't match the
# release's SHA256SUMS.txt, or the app isn't signed with a Developer ID and notarised.
set -euo pipefail
VERSION="${1:?usage: update_cask.sh VERSION}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BASE="https://github.com/AmirFarajol/kindlemode/releases/download/v$VERSION"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT

curl -fsSL -o "$TMP/KindleMode-$VERSION.dmg" "$BASE/KindleMode-$VERSION.dmg" || { echo "DMG not downloadable at $BASE" >&2; exit 1; }
curl -fsSL -o "$TMP/SHA256SUMS.txt" "$BASE/SHA256SUMS.txt" || { echo "SHA256SUMS.txt missing" >&2; exit 1; }
(cd "$TMP" && grep "KindleMode-$VERSION.dmg" SHA256SUMS.txt | shasum -a 256 -c -) >&2
SHA="$(shasum -a 256 "$TMP/KindleMode-$VERSION.dmg" | cut -d' ' -f1)"

if [[ "${ALLOW_UNNOTARISED:-0}" != 1 ]]; then
  xcrun stapler validate "$TMP/KindleMode-$VERSION.dmg" >&2 || { echo "DMG is not notarised; Homebrew users would be blocked by Gatekeeper." >&2; exit 1; }
fi

sed -e "s/@VERSION@/$VERSION/" -e "s/@SHA256@/$SHA/" "$ROOT/packaging/homebrew/kindlemode.rb.template"
