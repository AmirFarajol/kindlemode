<p align="center">
  <img src="assets/icon/kindlemode-1024.png" width="128" alt="KindleMode icon: an open book on warm paper">
</p>

<h1 align="center">KindleMode</h1>

<p align="center">Make your whole screen calmer and more paper-like: warm, soft, and easier on the eyes.<br>For macOS, Windows and Linux, with an iPhone companion.</p>

<p align="center">
  <a href="https://github.com/AmirFarajol/kindlemode/actions/workflows/ci.yml"><img src="https://github.com/AmirFarajol/kindlemode/actions/workflows/ci.yml/badge.svg" alt="CI status"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/licence-MIT-blue" alt="MIT licence"></a>
</p>

> **Early prototype (0.1.0, unreleased).** It works and is tested, but there's no downloadable release yet. You can run it from source today.

## Introduction

KindleMode sits in your menu bar (Mac) or system tray (Windows, Linux) and puts a gentle filter over **everything** on screen: every app, web page and document. White becomes warm paper, black stays black, and blue light drops, especially in the evening. Turn on **E-ink** to remove colour altogether.

It needs no permissions, never reads your screen, has no network access, and collects nothing.

## Screenshots

![The same sample screen shown normally and through each KindleMode filter](assets/screenshots/filters-preview.png)

*Simulated preview: KindleMode changes the display's colour output, which screenshots can't capture, so this image applies the same colour maths to a sample screen.*

## Main features

- **Five eye-friendly filters:**

  | Filter | Use it for | Blue light removed |
  |---|---|---|
  | Paper | Daytime reading | 13% |
  | Sepia | Long sessions | 29% |
  | E-ink | Grey tones, no distracting colour | 11% + no colour |
  | Evening | After sunset | 47% |
  | Candlelight | A dark room before sleep | 73% |

- **Strength control** from 25% to 100%.
- **Smooth fades** between filters, with no sudden flashes.
- **Readable by design:** every filter keeps text contrast above the WCAG AA level, and automated tests check this.
- **20-20-20 eye-break reminders** (optional).
- **Never leaves your screen stuck:** colours go back to normal when you quit, and after a crash on the next launch.
- **iPhone:** a guide to setting up iOS's built-in whole-screen filters, plus a paper-like reader.

More in [docs/eye-comfort.md](docs/eye-comfort.md).

## Supported platforms

| Platform | Requirement | Whole-screen filters | E-ink grayscale | Status |
|---|---|---|---|---|
| Mac, Apple Silicon | macOS 14+ | ✓ | ✓ experimental (opt-in) | Tested on real hardware |
| Mac, Intel | macOS 14+ | ✓ | ✓ experimental (opt-in) | Universal build; not yet tested on Intel |
| Windows 10 / 11 | x64 | ✓ | ✓ | Preview: tested in CI only |
| Linux, X11 | x86_64 | ✓ | Tint only | Preview: tested in CI on a virtual display |
| Linux, Wayland | — | ✗ | ✗ | Not supported. Wayland doesn't let apps change screen colours. |
| iPhone / iPad | iOS | Guide to built-in settings | Built-in Greyscale | Runs in Expo Go; not yet on TestFlight or the App Store |

## Mac installation

**Not available yet.** Once the first release is published:

1. Download **KindleMode-&lt;version&gt;.dmg** from [Releases](https://github.com/AmirFarajol/kindlemode/releases).
2. Open it and drag **KindleMode** into **Applications**.
3. Open KindleMode. Look for the book icon in the menu bar.

No Python or developer tools needed. See the [Mac guide](docs/install-mac.md), [uninstall guide](docs/uninstall-mac.md), and the [Windows and Linux guide](docs/install-windows-linux.md).

## Homebrew installation

**Not available yet.** A Homebrew cask will be published after the first signed, notarised Mac release. See [docs/homebrew.md](docs/homebrew.md).

## iPhone installation

**Not available yet** on TestFlight or the App Store. iPhone apps can't be installed with Homebrew or Terminal; Apple only allows the App Store, TestFlight or developer builds. iOS also doesn't allow apps to filter the whole screen, so the iPhone app guides you through Apple's built-in settings instead. See [docs/iphone.md](docs/iphone.md).

## Developer setup

Requirements: Python 3.11+, Node.js 22 (iPhone app only), and Git. On Linux you also need an X11 session with `libX11` and `libXrandr`.

```bash
git clone https://github.com/AmirFarajol/kindlemode.git
cd kindlemode/desktop
python3 -m venv .venv
.venv/bin/pip install --require-hashes -r requirements-dev.lock
.venv/bin/pip install --no-deps -e .
.venv/bin/python -m kindlemode
```

On Windows, use `.venv\Scripts\pip` and `.venv\Scripts\python`.

**iPhone app:**

```bash
cd iphone
npm ci
npx expo start    # scan the QR code with the iPhone Camera; it opens in Expo Go
```

**Tests:**

```bash
QT_QPA_PLATFORM=offscreen desktop/.venv/bin/pytest
(cd iphone && npm test && npm run typecheck)
```

## Building from source

```bash
scripts/build_mac.sh              # macOS: .app, .dmg, .zip, SHA256SUMS.txt
scripts/verify_mac_build.sh       # check checksums, DMG contents, signature, bundled app
python scripts/build_desktop.py   # Windows .zip or Linux .tar.gz (run on that OS)
```

Local builds are **unsigned**, so other computers will warn about them. See [signing and notarisation](docs/signing-and-notarization.md) and [docs/developing.md](docs/developing.md).

## Known limitations

- **Wayland** isn't supported on Linux yet. On X11, E-ink gives the warm tint but can't remove colour.
- **Mac E-ink** uses an undocumented macOS function. If KindleMode is force-quit, grayscale stays on until you open KindleMode again or run `KindleMode --reset`.
- Mac, Windows and Linux builds aren't signed yet, so macOS Gatekeeper and Windows SmartScreen will warn.
- The Windows and Linux builds, and the Intel half of the Mac build, haven't been tested on real hardware yet.
- No automatic schedule yet (for example, Evening at sunset). Settings stay the same until you change them.
- Screen recordings and screenshots show normal colours. KindleMode only changes what your eyes see.
- **Name:** "Kindle" is an Amazon trademark. The public name may need to change before App Store submission (see [docs/iphone.md](docs/iphone.md#known-risk-the-name)).

## Roadmap

- **0.1.0, first prototype:** whole-screen filters on macOS, Windows and X11; iPhone guide and reader; packaging and CI.
- **0.2.0, expanded functionality:** sunset/sunrise schedule, start at login, keyboard shortcut, per-display settings, signed and notarised Mac release, Homebrew tap, TestFlight beta, hand-testing on Windows and Linux.
- **1.0.0, first stable release:** Wayland (via portals, where desktops support it), signed Windows builds, App Store release, accessibility review, localisation.

## Contributing

Contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md). Report security issues privately as described in [SECURITY.md](SECURITY.md). For how KindleMode handles security, see [docs/security-model.md](docs/security-model.md).

## Licence

[MIT](LICENSE) © 2026 KindleMode contributors.
