# Releasing

Versions follow [Semantic Versioning](https://semver.org/): `0.1.0` first prototype, `0.2.0` expanded functionality, `1.0.0` first stable release.
Desktop and iPhone apps share one version number.

## Checklist

1. **Branch:** `git switch -c release/X.Y.Z` from an up-to-date `main`.
2. **Version** — set `X.Y.Z` in all three:
   - `desktop/src/papertint/__init__.py` (`__version__`)
   - `desktop/pyproject.toml` (`version`)
   - `iphone/app.json` (`expo.version`) and `iphone/package.json` (`version`); increase `expo.ios.buildNumber`
3. **Changelog:** move **Unreleased** items into `## [X.Y.Z] - YYYY-MM-DD` in `CHANGELOG.md`.
4. **Docs:** update README (features, limitations, roadmap) and install guides if anything changed.
5. **Test locally:**
   ```bash
   QT_QPA_PLATFORM=offscreen desktop/.venv/bin/pytest
   (cd iphone && npm test && npm run typecheck)
   scripts/build_mac.sh && scripts/verify_mac_build.sh
   ```
   Open `dist/PaperTint.app`: try every filter and strength, E-ink (the screen really turns grey), eye-break reminders, Quit (colours restored), force-quit during E-ink then relaunch (grayscale cleared), and log out with it running.
6. **Pull request** → CI green → merge to `main`.
7. **Tag:** `git tag -a vX.Y.Z -m "PaperTint X.Y.Z" && git push origin vX.Y.Z`
8. **Draft release:** the *Release (draft)* workflow checks the tag matches every version number and the changelog, runs tests, builds Mac/Windows/Linux, signs/notarises the Mac build (if configured), verifies, generates checksums, and creates a **draft** release.
9. **Review the draft:** download each asset, verify checksums, and install on a clean Mac, a Windows PC and an X11 Linux desktop. Read the notes.
10. **Publish** the draft by hand on GitHub (maintainer approval — nothing is published automatically).
11. **Homebrew** (once notarised): `scripts/update_cask.sh X.Y.Z > ../homebrew-papertint/Casks/papertint.rb`, run `brew audit`, commit, push.
12. **iPhone:** `eas build --profile production --platform ios && eas submit --platform ios`.
