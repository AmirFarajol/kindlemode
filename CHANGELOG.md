# Changelog

All notable changes to PaperTint are recorded here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Fixed
- **E-ink on Apple Silicon Macs:** the screen now actually turns grey. PaperTint uses macOS's own Accessibility grayscale filter; the old method reported success but left colours on. It no longer needs a consent prompt, and it never turns off grayscale you enabled yourself.

### Added
- **E-ink warm light:** E-ink gets an adjustable front-light warmth (Off, Low, Medium, High) and an **Automatic** setting, on by default: cool by day, warming gradually over the two hours before Night, amber at night.
- **Ink weight** in every mode: slightly darker mid-tones, so thin screen text looks printed.
- **E-ink paper grain (Mac):** E-ink now includes a very faint, matte paper grain with fibres and soft page lighting over the whole screen, so it looks like an e-reader page rather than a grey screen. It is part of E-ink, not a separate setting. Click-through, on every Space and full-screen app, hidden from screenshots. Paper and Night stay smooth.

### Changed
- **Three simple modes instead of five:** Paper, E-ink and Night. Sepia becomes Paper, and Evening and Candlelight become Night; saved settings carry over. Automatic is now Paper by day and Night from 21:00.
- **Modes redesigned from real reading devices:**
  - **E-ink** matches an E Ink Carta panel: light-grey paper, near-black ink, about 14:1 contrast, no colour, smooth tones.
  - **Paper and Night** use soft ink instead of pure black.
- **Eye comfort:** every mode now meets WCAG AAA contrast (7:1). Night's paper is slightly brighter to get there. The paper grain is softer, with less fine speckle near text.
- Filters can now set `blackPoint`, `inkWeight`, `warmLight` and `texture` in `shared/screen-filters.json`.
- First launch starts at 75% strength instead of 50%, so the filters are clearly visible.

## [0.1.0] - 2026-11-30

First prototype.

### Changed
- Renamed from KindleMode to **PaperTint**, to avoid using Amazon's "Kindle" trademark. The repository moved to `AmirFarajol/papertint` (old links redirect).

### Added
- Desktop app for macOS, Windows and Linux (X11): whole-screen Paper, Sepia, E-ink, Evening and Candlelight filters from the menu bar or system tray, with adjustable strength and smooth fades.
- Automatic mode: Paper by day, Evening after 19:00, Candlelight after 22:00, with adjustable times.
- Open at login (macOS LaunchAgent, Windows Run key, Linux XDG autostart), off by default.
- Windows and Linux: left-click the tray icon to switch the filter off and on.
- Optional 20-20-20 eye-break reminders.
- Crash-safe screen handling: effects that could outlive the app are recorded before they're enabled and undone on quit, on the next launch, or with `--reset`.
- macOS E-ink grayscale as an opt-in experimental mode, with a consent prompt.
- iPhone app: step-by-step guide to iOS's built-in whole-screen settings, eye-care tips, and an in-app reader.
- Universal macOS `.app` and `.dmg`; Windows `.zip` and Linux `.tar.gz` previews; SHA-256 checksums.
- CI checks the iPhone app's packages match the Expo SDK; Dependabot sends only security updates for them.
- CI on all three operating systems: tests, real-screen tests on Linux (virtual display) and Windows, dependency audits, secret scanning, CodeQL, build verification, and draft releases.
