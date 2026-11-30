<p align="center">
  <img src="assets/icon/papertint-1024.png" width="128" alt="PaperTint icon: an open book on warm paper">
</p>

<h1 align="center">PaperTint</h1>

<p align="center"><b>Turn the screen you already have into an e-reader page.</b><br>A free, open-source alternative to buying a Kindle: matte paper, solid ink, 16 grey tones and a warm front light, across every app.<br>For macOS, Windows and Linux, with an iPhone companion.</p>

<p align="center">
  <a href="https://github.com/AmirFarajol/papertint/actions/workflows/ci.yml"><img src="https://github.com/AmirFarajol/papertint/actions/workflows/ci.yml/badge.svg" alt="CI status"></a>
  <a href="https://github.com/AmirFarajol/papertint/releases/latest"><img src="https://img.shields.io/github/v/release/AmirFarajol/papertint?label=download" alt="Latest release"></a>
  <img src="https://img.shields.io/badge/platforms-macOS%20%C2%B7%20Windows%20%C2%B7%20Linux-6b5b45" alt="macOS, Windows and Linux">
  <a href="LICENSE"><img src="https://img.shields.io/badge/licence-MIT-blue" alt="MIT licence"></a>
</p>

> **[⬇ Download PaperTint for Mac, Windows or Linux](https://github.com/AmirFarajol/papertint/releases/latest)** (free, version 0.1.0). This is an early release: please [report problems](https://github.com/AmirFarajol/papertint/issues).

## Introduction

E-readers are calm to read on because they look like paper: no glare, no bright colours, solid black text, and a warm light at night. PaperTint brings that look to your laptop or monitor, for **everything** on screen: books, PDFs, web articles, documents and code. It sits in your menu bar (Mac) or system tray (Windows, Linux).

### E-ink mode: a whole e-reader, not just a grey filter

| What a top e-reader does | What PaperTint does on your screen |
|---|---|
| Light-grey, matte paper, not glowing white | Paper #E6E3DA, modelled on E Ink Carta panels, with a faint paper grain and fibres (Mac) |
| 16 grey tones, no colour | The whole screen goes grey and is reduced to exactly 16 tones |
| Solid, print-like text | "Ink weight" darkens the soft edges of letters, so thin screen fonts look printed |
| Contrast of about 15–20:1 | About 14:1: crisp, without the harshness of pure black on pure white |
| Warm front light, scheduled for the evening | **E-ink warm light**: Off, Low, Medium, High, or **Automatic**: cool by day, warming gradually through the evening, amber at night |

There are also four colour modes for when you need colour: **Paper**, **Sepia** (Kindle-style brown ink on cream), **Evening** and **Candlelight**.

It needs no permissions, never reads your screen, has no network access, and collects nothing.

**Contents:** [Screenshots](#screenshots) · [Features](#main-features) · [Platforms](#supported-platforms) · [How to use](#how-to-use) · [Download and install](#download-and-install) · [Homebrew](#homebrew-installation) · [iPhone](#iphone-installation) · [Developer setup](#developer-setup) · [Building](#building-from-source) · [Troubleshooting](#troubleshooting) · [Project structure](#project-structure) · [Privacy and security](#privacy-and-security) · [Limitations](#known-limitations) · [Roadmap](#roadmap) · [Contributing](#contributing) · [Licence](#licence)

## Screenshots

![The same sample screen shown normally and through each PaperTint filter](assets/screenshots/filters-preview.png)

*Simulated preview: PaperTint changes the display's colour output, which screenshots can't capture, so this image applies the same colour maths to a sample screen.*

## Main features

- **Five reading modes:**

  | Filter | Use it for | Blue light removed |
  |---|---|---|
  | Paper | Daytime reading: warm book paper, soft black ink | 11% |
  | Sepia | Long sessions: cream pages, brown ink, like a Kindle sepia page | 20% |
  | **E-ink** | Like an e-reader: matte grey paper, 16 grey tones, paper grain, adjustable warm light | 15% by day, up to 36% with the warm light, + no colour |
  | Evening | After sunset: amber pages, dark-brown ink | 44% |
  | Candlelight | A dark room before sleep | 64% |

- **Printed-looking text:** every mode darkens mid-tones slightly ("ink weight"), so thin screen fonts look like ink on paper instead of faint grey.
- **Paper texture (Mac):** a very faint paper grain with fibres over the whole screen, strongest in E-ink, plus soft page lighting in the smooth modes. It ignores clicks and is hidden from screenshots.

- **Strength control** from 25% to 100%.
- **Smooth fades** between filters, with no sudden flashes.
- **Eye-friendly by design:** every mode keeps text contrast at the WCAG **AAA** level (7:1 or more), changes fade instead of flashing, the E-ink warm light shifts over an hour instead of jumping, and the paper grain is kept away from the size of text strokes. Automated tests check all of this.
- **Automatic schedule:** Paper in the day, Evening after sunset, Candlelight late at night, with times you choose.
- **20-20-20 eye-break reminders** (optional).
- **Open at login** and, on Windows and Linux, one-click on/off from the tray icon.
- **Never leaves your screen stuck:** colours go back to normal when you quit, and after a crash on the next launch.
- **iPhone:** a guide to setting up iOS's built-in whole-screen filters, plus a paper-like reader.

More in [docs/eye-comfort.md](docs/eye-comfort.md).

## Supported platforms

| Platform | Requirement | Whole-screen filters | E-ink grayscale | Status |
|---|---|---|---|---|
| Mac, Apple Silicon | macOS 14+ | ✓ | ✓ (system colour filter) + paper texture | Tested on real hardware |
| Mac, Intel | macOS 14+ | ✓ | ✓ (system colour filter) + paper texture | Universal build; not yet tested on Intel |
| Windows 10 / 11 | x64 | ✓ | ✓ | Preview: tested in CI only |
| Linux, X11 | x86_64 | ✓ | Tint only | Preview: tested in CI on a virtual display |
| Linux, Wayland | — | ✗ | ✗ | Not supported. Wayland doesn't let apps change screen colours. |
| iPhone / iPad | iOS | Guide to built-in settings | Built-in Greyscale | Runs in Expo Go; not yet on TestFlight or the App Store |

## How to use

Click the **open-book icon** in the menu bar (Mac) or system tray (Windows, Linux):

| Menu item | What it does |
|---|---|
| **Automatic (by time of day)** | Changes the filter for you: **Paper** from 07:00, **Evening** from 19:00, **Candlelight** from 22:00. Choosing a filter by hand switches Automatic off. |
| **Schedule** | Pick when Paper, Evening and Candlelight start (Candlelight can be set to *Never*). |
| **Off** | Normal screen colours. |
| **Paper / Sepia / E-ink / Evening / Candlelight** | Turns that filter on across the whole screen. Hover over one to see what it's for. |
| **E-ink warm light** | The E-ink front light: **Automatic** (the default: cool by day, warmer from your Evening time, amber from your Candlelight time), or Off, Low, Medium or High. |
| **Strength** | Light (25%), Medium (50%), Strong (75%) or Full (100%). |
| **Paper texture** | Mac only. Turns the paper grain on or off. |
| **20-20-20 eye-break reminders** | Every 20 minutes, a notification reminds you to look about 6 m (20 ft) away for 20 seconds. |
| **Open at login** | Starts PaperTint every time you log in. Untick to stop. |
| **About PaperTint** | Version and which screen system is in use. |
| **Quit PaperTint** | Puts your screen colours back to normal and closes the app. |

**Windows and Linux:** left-click the tray icon to switch the filter off, and click again to bring it back. Right-click opens the menu.

The first time it opens, PaperTint turns on **Paper at 75%** so you can see the difference. After that it remembers your filter, strength, schedule and reminder setting. On a Mac, **E-ink** uses the system's own grayscale colour filter (the one in System Settings → Accessibility → Display → Color Filters) and turns it off again when you pick another mode or quit. For the most e-reader-like page, use E-ink at **Full (100%)** with the warm light on **Automatic**.

**Suggested routine:** E-ink for reading at any time of day (the warm light follows the clock), or Paper or Sepia during the day, Evening after sunset, Candlelight in a dark room before sleep. Also lower your screen brightness at night; PaperTint works on top of it. Turn PaperTint off for photo, video or design work where colours must be accurate.

**Command line** (on Mac the program is at `/Applications/PaperTint.app/Contents/MacOS/PaperTint`):

```text
PaperTint --list      show the filters and how much blue light each removes
PaperTint --reset     put the screen colours back to normal and exit
PaperTint --version   show the version
```

## Download and install

Get the latest version from the **[Releases page](https://github.com/AmirFarajol/papertint/releases/latest)**. It's free and needs no Python or developer tools.

### Mac (macOS 14 or later, Apple Silicon or Intel)

1. Download **PaperTint-0.1.0.dmg**.
2. Open it and drag **PaperTint** into **Applications**.
3. Open PaperTint. The first time, macOS says it "could not verify" the app, because the app isn't signed with an Apple certificate yet. Click **Done**, then go to **System Settings → Privacy & Security**, scroll down and click **Open Anyway**. You only do this once.
4. Look for the book icon in the menu bar.

### Windows 10 / 11

1. Download **PaperTint-0.1.0-windows-x64.zip**.
2. Right-click it → **Extract All…**, then open the folder and double-click **PaperTint.exe**.
3. If "Windows protected your PC" appears, click **More info → Run anyway**.
4. The book icon is in the system tray (click **^** next to the clock).

### Linux (X11 session, x86_64)

```bash
tar -xzf PaperTint-0.1.0-linux-x86_64.tar.gz
./PaperTint/PaperTint
```

Wayland sessions aren't supported yet. See the full guides: [Mac](docs/install-mac.md), [Windows and Linux](docs/install-windows-linux.md), [uninstalling on Mac](docs/uninstall-mac.md).

**Check your download (optional):** compare `shasum -a 256 <file>` (Mac/Linux) or `certutil -hashfile <file> SHA256` (Windows) with **SHA256SUMS.txt** on the release page.

## Homebrew installation

**Not available yet.** A Homebrew cask will be published after the first signed, notarised Mac release. See [docs/homebrew.md](docs/homebrew.md).

## iPhone installation

**Not available yet** on TestFlight or the App Store. iPhone apps can't be installed with Homebrew or Terminal; Apple only allows the App Store, TestFlight or developer builds. iOS also doesn't allow apps to filter the whole screen, so the iPhone app guides you through Apple's built-in settings instead. See [docs/iphone.md](docs/iphone.md).

## Developer setup

Requirements: Python 3.11+, Node.js 22 (iPhone app only), and Git. On Linux you also need an X11 session with `libX11` and `libXrandr`.

```bash
git clone https://github.com/AmirFarajol/papertint.git
cd papertint/desktop
python3 -m venv .venv
.venv/bin/pip install --require-hashes -r requirements-dev.lock
.venv/bin/pip install --no-deps -e .
.venv/bin/python -m papertint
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

## Troubleshooting

| Problem | Fix |
|---|---|
| I can't see the icon | Mac: it's in the menu bar at the top right, and may be hidden behind the notch. Hold ⌘ and drag icons to make room. Windows: click **^** next to the clock. GNOME on Linux: install the AppIndicator extension. |
| The screen stays grey or tinted after a crash | Open PaperTint again (it fixes this when it starts), or run `PaperTint --reset`. |
| The filter disappeared after sleep or plugging in a display | PaperTint re-applies it within 30 seconds. Choosing the filter again re-applies it straight away. |
| Colours look doubled or too strong | Turn off the OS's own filters: macOS *Accessibility → Display → Colour Filters*, Windows *Accessibility → Colour filters*, Night Shift / Night Light. |
| "PaperTint is already running" | Only one copy can run at a time. Look for the existing icon. |
| Linux says Wayland isn't supported | Log out and choose an "Xorg" / X11 session on the login screen, or use your desktop's Night Light. |
| macOS: "Apple could not verify…" / Windows: "Windows protected your PC" | You have an unsigned development build. See the [Mac guide](docs/install-mac.md) and the [Windows and Linux guide](docs/install-windows-linux.md). |

## Project structure

```text
desktop/     Menu-bar / tray app (Python + PySide6) for macOS, Windows and Linux
  src/papertint/backends/   One screen-colour backend per OS
iphone/      iPhone companion (Expo + React Native + TypeScript)
shared/      Screen filters, reading presets and design tokens
tests/       Desktop and shared tests (iPhone tests live in iphone/src)
scripts/     Build, verify, icon, preview and Homebrew scripts
packaging/   Homebrew cask template
docs/        Guides for users, developers and maintainers
.github/     CI, CodeQL, dependency review, draft releases, Dependabot
```

## Privacy and security

- **No permissions:** no Screen Recording, Accessibility or admin rights. PaperTint changes how colours are shown and never reads the screen.
- **No network:** no telemetry, analytics, update checks or accounts.
- **Crash-safe:** anything that could outlive the app is recorded *before* it's switched on and undone on quit, on the next launch, or with `--reset`.
- **Supply chain:** dependencies are pinned with hashes, CI actions are pinned to exact commits, and CI scans for secrets, vulnerable dependencies and code issues.
- **Releases:** built by CI only, published as drafts for a maintainer to review, with SHA-256 checksums for every file.

Full details are in [docs/security-model.md](docs/security-model.md). To report a vulnerability, see [SECURITY.md](SECURITY.md).

## Documentation

| Guide | For |
|---|---|
| [install-mac.md](docs/install-mac.md) / [uninstall-mac.md](docs/uninstall-mac.md) | Mac users |
| [install-windows-linux.md](docs/install-windows-linux.md) | Windows and Linux users |
| [iphone.md](docs/iphone.md) | iPhone app, TestFlight and App Store |
| [eye-comfort.md](docs/eye-comfort.md) | What each feature does for your eyes |
| [homebrew.md](docs/homebrew.md) | Homebrew tap (planned) |
| [developing.md](docs/developing.md) | Running, testing and building from source |
| [releasing.md](docs/releasing.md) | Release checklist |
| [signing-and-notarization.md](docs/signing-and-notarization.md) | Apple, Windows and Linux signing |
| [security-model.md](docs/security-model.md) | Security design |

## Known limitations

- **Wayland** isn't supported on Linux yet. On X11, E-ink gives the warm tint but can't remove colour.
- **Mac E-ink** switches on macOS's own grayscale colour filter. If PaperTint is force-quit, grayscale stays on until you open PaperTint again, run `PaperTint --reset`, or turn off *System Settings → Accessibility → Display → Color Filters*.
- Mac, Windows and Linux builds aren't signed yet, so macOS Gatekeeper and Windows SmartScreen will warn.
- The Windows and Linux builds, and the Intel half of the Mac build, haven't been tested on real hardware yet.
- The schedule uses fixed clock times, not your local sunset.
- No global keyboard shortcut yet.
- Screen recordings and screenshots show normal colours. PaperTint only changes what your eyes see.

## Roadmap

- **0.1.0, first prototype:** whole-screen filters on macOS, Windows and X11, automatic time-of-day schedule, open at login; iPhone guide and reader; packaging and CI.
- **0.2.0, expanded functionality:** sunset-based schedule, keyboard shortcut, per-display settings, signed and notarised Mac release, Homebrew tap, TestFlight beta, hand-testing on Windows and Linux.
- **1.0.0, first stable release:** Wayland (via portals, where desktops support it), signed Windows builds, App Store release, accessibility review, localisation.

## Contributing

Contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md). Report security issues privately as described in [SECURITY.md](SECURITY.md). For how PaperTint handles security, see [docs/security-model.md](docs/security-model.md).

## Licence

[MIT](LICENSE) © 2026 PaperTint contributors.
