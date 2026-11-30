# Mac code signing and notarisation

## Why it matters

macOS Gatekeeper blocks apps downloaded from the internet unless they are:

1. **Signed** with a *Developer ID Application* certificate issued by Apple, and
2. **Notarised** — uploaded to Apple, automatically scanned for malware, and "stapled" with a ticket.

Without both, users see *"Apple could not verify 'PaperTint' is free of malware"* and must override it in System Settings. That is acceptable for developers, not for ordinary users.

**Ad-hoc signing is not a substitute.** PyInstaller applies an ad-hoc signature to every build so the app can run on the machine that built it; Gatekeeper treats it as unsigned. `scripts/verify_mac_build.sh` reports such builds as *UNSIGNED development build*.

## What you need

| Item | Cost | Notes |
|---|---|---|
| Apple Developer Program membership (individual or organisation) | US$99 per year (fee waivers exist for some non-profits and education) | Needs an Apple Account with two-factor authentication. Organisations also need a D-U-N-S number. |
| Developer ID Application certificate | Included | Created by the **Account Holder** in Xcode (Settings → Accounts → Manage Certificates) or at developer.apple.com. Keep the private key safe — it signs software in your name. |
| App Store Connect API key (for notarisation) | Included | App Store Connect → Users and Access → Integrations → Keys. Role: Developer. Downloadable once as a `.p8` file. |

The same membership covers TestFlight and the App Store for the iPhone app.

## Signing locally

```bash
security find-identity -v -p codesigning   # find "Developer ID Application: NAME (TEAMID)"
PAPERTINT_SIGN_IDENTITY="Developer ID Application: NAME (TEAMID)" scripts/build_mac.sh
xcrun notarytool submit dist/PaperTint-*.dmg --key AuthKey_XXXX.p8 --key-id XXXX --issuer YYYY --wait
xcrun stapler staple dist/PaperTint-*.dmg
REQUIRE_DEVELOPER_ID=1 scripts/verify_mac_build.sh
spctl --assess --type open --context context:primary-signature -v dist/PaperTint-*.dmg
```

PyInstaller signs with the hardened runtime. If notarisation reports missing entitlements, add an entitlements file to `desktop/papertint.spec` (`entitlements_file=`) with only the specific entitlement Apple asks for.

## Signing in GitHub Actions

`.github/workflows/release.yml` signs and notarises automatically **only if** these repository secrets exist (Settings → Secrets and variables → Actions):

| Secret | Value |
|---|---|
| `MACOS_CERT_P12_BASE64` | Developer ID certificate + private key exported as `.p12`, then `base64 -i cert.p12` |
| `MACOS_CERT_PASSWORD` | The `.p12` export password |
| `MACOS_SIGN_IDENTITY` | e.g. `Developer ID Application: NAME (TEAMID)` |
| `APPLE_NOTARY_KEY_P8_BASE64` | `base64 -i AuthKey_XXXX.p8` |
| `APPLE_NOTARY_KEY_ID` | Key ID from App Store Connect |
| `APPLE_NOTARY_ISSUER_ID` | Issuer ID from App Store Connect |

Once `MACOS_SIGN_IDENTITY` is set, the workflow **refuses** to produce a release that lacks a Developer ID signature.
The certificate is imported into a temporary keychain that is discarded with the runner. Secrets are never available to pull requests from forks.

**Never** commit `.p12`, `.p8`, `.cer` or provisioning files — `.gitignore` blocks them and CI's secret scan checks every push.

## Until signing is set up

Unsigned builds from CI are labelled `PaperTint-macOS-unsigned` and kept for 7 days for testing only. Don't distribute them as releases.

## Private API and notarisation

E-ink mode on macOS switches grayscale with `UAGrayscaleSetEnabled` from the private UniversalAccess framework (the same setting as Accessibility → Color Filters), falling back to the undocumented `CGDisplayForceToGray`. Notarisation scans for malware and code-signing problems. It doesn't review API use, so this doesn't block a Developer ID release. It **would** block the Mac App Store, which is why the Mac app is distributed as a DMG and through Homebrew. Apple could change or remove the function in any macOS update. PaperTint checks it exists before offering E-ink, and the colour tints don't depend on it.

## Windows and Linux

- **Windows:** unsigned builds trigger SmartScreen ("Windows protected your PC"). Removing that needs an Authenticode code-signing certificate. Options in 2026: Microsoft's **Azure Artifact Signing** (formerly Trusted Signing; a low monthly fee, identity verification required, availability depends on country) or an OV/EV certificate from a commercial CA (typically a few hundred US dollars per year, on a hardware token or cloud HSM). SmartScreen reputation still builds up over downloads.
- **Linux:** no OS-level signing. Users verify downloads with `SHA256SUMS.txt`. A future option is signing the checksum file with a published key (e.g. minisign or GPG), or publishing to Flathub, which builds from source.
