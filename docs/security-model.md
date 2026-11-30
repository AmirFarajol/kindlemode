# Security model

PaperTint changes how every screen on the computer looks. That's a privileged-sounding job, so the design keeps the app's reach as small as possible and makes sure it can never leave a screen stuck.

## What the desktop app can and can't do

| Concern | Decision |
|---|---|
| Permissions | None requested. PaperTint **never reads the screen**. It only changes the display's colour output tables. No Screen Recording, Accessibility, camera, microphone, location or admin rights. No installer and no background service. |
| Network | No network code at all. Qt's network module is excluded from the bundle. No telemetry, analytics, update checks or accounts. |
| Files written | Only its own folder: `settings.ini`, a lock file, and `persistent-effects.json` (macOS `~/Library/Application Support/PaperTint`, Windows `%APPDATA%\PaperTint`, Linux `~/.local/state/PaperTint`). Written atomically. |
| Untrusted input | None from outside. The settings file is the only input and is read defensively (bad values fall back to defaults; a corrupt crash-state file counts as empty). |
| Native code | Calls OS display APIs through `ctypes` with explicit argument and return types. Buffers are sized from the OS's reported table sizes. |
| Single instance | A lock file stops two copies from fighting over the screen. |
| Open at login | Off until you tick it. Per-user only, no admin rights: a LaunchAgent plist (macOS, written with `plistlib`), the HKCU `Run` registry value (Windows), or an XDG autostart file (Linux, `Exec=` quoted to the spec). It only starts PaperTint itself. Unticking removes it. |

## Never leaving the screen stuck (availability / safety)

| Platform | Effect after a crash | Handling |
|---|---|---|
| macOS tint | Restored by macOS | — |
| macOS grayscale (Accessibility colour filter, via a private framework) | **Stays on** | Recorded on disk *before* it's enabled; cleared on quit, Ctrl-C/SIGTERM/SIGHUP, next launch, and `--reset`. Tested with a simulated hard crash on real hardware. Never turns off grayscale the user enabled themselves. |
| Windows | Removed by Windows | — |
| Linux X11 gamma | **Stays changed** | Original gamma saved and restored on quit; recorded on disk; reset on next launch or `--reset`. |
| Wayland | Refused | XWayland would accept the calls but they don't affect the screen, so PaperTint says so and exits rather than pretending. |

Every failure from an OS API turns the filter off and shows a message instead of leaving a half-applied state.

## iPhone app

No permissions, no network, no data collection. It doesn't use private APIs or undocumented `App-prefs:` links (App Review rejects them). The whole-screen look is done with Apple's own Accessibility settings.

## Supply chain

| Concern | Decision |
|---|---|
| Python dependencies | Exact versions **with SHA-256 hashes** for macOS, Windows and Linux (`desktop/requirements*.lock`, universal resolution). CI installs with `--require-hashes`. `pip-audit` fails CI on known vulnerabilities. |
| npm dependencies | `package-lock.json` committed. CI uses `npm ci --ignore-scripts` (no install scripts run). `npm audit --omit=dev --audit-level=high` fails CI. Known: one moderate advisory in a build-time Expo tool (`minimatch`, not shipped in the app). |
| GitHub Actions | Every action **pinned to a full commit SHA**. Dependabot proposes updates weekly. |
| Workflow permissions | Default `contents: read`. Only the draft-release job gets `contents: write`; only CodeQL gets `security-events: write`. `persist-credentials: false` on every checkout. |
| Forks | `pull_request` runs get a read-only token and no secrets. There are no `pull_request_target` workflows. |
| New dependencies in PRs | `dependency-review` fails PRs that add packages with high-severity advisories. |
| Code scanning | CodeQL for Python, TypeScript and the workflow files themselves, on every PR and weekly. |
| Review | CODEOWNERS requires maintainer review for `.github/`, `scripts/` and `packaging/`. |

## Secrets

- `.gitignore` blocks `.env`, `.p12`, `.p8`, `.pem`, `.key`, `.cer`, provisioning profiles and keychains.
- **gitleaks** scans the full Git history on every push and PR.
- Signing certificates and Apple API keys exist only as GitHub encrypted secrets. They're used only in the tag-triggered release workflow and imported into a throwaway keychain that is deleted with the runner.

## Releases

- Built only by CI from a tagged commit, after tests pass on all three operating systems.
- The tag must match every version number and the changelog.
- SHA-256 checksums are published for every asset.
- Releases are created as **drafts**. A maintainer publishes them by hand.
- Once Mac signing is configured, a build without a Developer ID signature is refused.
- The Homebrew cask is generated only from a published, checksum-verified, notarised DMG.

## Recommended GitHub settings (maintainer)

- Ruleset on `main`: require PRs and passing CI; block force-pushes and deletion.
- Security: enable **Private vulnerability reporting**, **Dependabot alerts and security updates**, **Secret scanning** and **Push protection**.
- Actions → General: workflow permissions **read-only** by default; don't let Actions approve pull requests.
- Two-factor authentication on maintainer accounts.

## Reporting

See [SECURITY.md](../SECURITY.md).
