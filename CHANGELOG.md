# Changelog

All notable changes to PaperTint are recorded here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Fixed
- **E-ink on Apple Silicon Macs:** the screen now actually turns grey. PaperTint uses macOS's own Accessibility grayscale filter; the old method reported success but left colours on. It no longer needs a consent prompt, and it never turns off grayscale you enabled yourself.

### Changed
- **E-ink looks like a real e-reader page:** matte grey paper and soft charcoal ink instead of bright white and pure black (contrast about 10:1, well above the 4.5:1 reading minimum). Filters can now set a black point (`blackPoint` in `shared/screen-filters.json`).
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
