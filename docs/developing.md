# Developing PaperTint

## Repository layout

```text
iphone/      Expo (React Native + TypeScript) app
desktop/     Python + PySide6 menu-bar/tray app for macOS, Windows and Linux
             (src/papertint/backends/: one screen-colour backend per OS)
shared/      Screen filters (desktop), reading presets (iPhone), design tokens
tests/       Desktop and shared tests (pytest). iPhone tests live next to the code (iphone/src/*.test.ts)
scripts/     Build, verify, icon, screenshot and Homebrew scripts
packaging/   Homebrew cask template
assets/      Icon, screenshots, sample text
docs/        Guides
.github/     CI, CodeQL, dependency review, draft releases, Dependabot
```

## Requirements

- macOS 14+, Windows 10/11, or Linux with X11
- Python 3.11+ (3.13 recommended; the python.org universal installer is needed for universal builds)
- Node.js 22 LTS and npm
- Xcode (only for the iOS simulator or native iOS builds)

## Desktop app from source

```bash
cd desktop
python3 -m venv .venv
.venv/bin/pip install --require-hashes -r requirements-dev.lock   # Windows: .venv\Scripts\pip
.venv/bin/pip install --no-deps -e .
.venv/bin/python -m papertint            # run (menu bar / tray)
.venv/bin/python -m papertint --list     # list filters
.venv/bin/python -m papertint --reset    # put screen colours back to normal
QT_QPA_PLATFORM=offscreen .venv/bin/pytest   # tests; never touch the real screen
PAPERTINT_SCREEN_TESTS=1 .venv/bin/pytest ../tests/desktop/test_platform_integration.py   # briefly changes the real screen
```

Linux needs `libX11` and `libXrandr` and an X11 session.

### How the screen filter works

| OS | API | Grayscale | If the app crashes |
|---|---|---|---|
| macOS | `CGSetDisplayTransferByTable` (public) | Accessibility colour filter via `UAGrayscaleSetEnabled` (private framework); `CGDisplayForceToGray` as a fallback | Tint: macOS restores it. Grayscale: stays on until the next launch or `--reset`. |
| Windows | `MagSetFullscreenColorEffect` | Yes, via colour matrix | Windows removes it. |
| Linux X11 | `XRRSetCrtcGamma` | No | Gamma stays until the next launch or `--reset`. |

Effects that can outlive the process are recorded in `persistent-effects.json` in the settings folder *before* they're turned on (see `state.py`).

```text
```

## Building

```bash
scripts/build_mac.sh          # macOS: dist/PaperTint.app, .dmg, .zip, SHA256SUMS.txt
scripts/verify_mac_build.sh   # checksums, DMG contents, signature, bundled-binary smoke test
python scripts/build_desktop.py   # Windows (.zip) or Linux (.tar.gz), run on that OS
```

The default build is **universal** (Apple Silicon + Intel). For a smaller single-architecture build: `PAPERTINT_ARCH=arm64 scripts/build_mac.sh`.

## iPhone app

```bash
cd iphone
npm ci
npm test
npm run typecheck
npx expo start
```

See [iphone.md](iphone.md) for devices, TestFlight and the App Store.

## Updating dependencies

Python (regenerates hash-pinned lockfiles; needs [uv](https://docs.astral.sh/uv/)):

```bash
cd desktop
# --universal resolves for macOS, Windows and Linux at once
uv pip compile pyproject.toml --extra dev --universal --generate-hashes --python-version 3.11 -o requirements-dev.lock
uv pip compile pyproject.toml --universal --generate-hashes --python-version 3.11 -o requirements.lock
.venv/bin/pip-audit --require-hashes -r requirements-dev.lock
```

iPhone:

```bash
cd iphone
npx expo install <package>      # never plain npm install for Expo packages
npx expo install --check
npm audit --omit=dev
```

Dependabot opens weekly pull requests for Python, npm and GitHub Actions updates.

## Icons and screenshots

```bash
desktop/.venv/bin/python scripts/make_icon.py      # assets/icon/*, iphone/assets/icon.png
desktop/.venv/bin/python scripts/make_preview.py   # assets/screenshots/filters-preview.png (simulated)
```
