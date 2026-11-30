# Security policy

## Supported versions

Only the latest release receives security fixes while KindleMode is below 1.0.

## Reporting a vulnerability

**Please do not open a public issue for security problems.**

Report privately through GitHub: go to the repository's **Security** tab → **Report a vulnerability**.
You should get a reply within 7 days. Please include steps to reproduce, the affected version and platform, and the impact you expect.

We will confirm the problem, prepare a fix, and credit you in the release notes unless you ask us not to.

## What KindleMode does and doesn't do

- **No network access.** Neither app sends or receives data. There is no telemetry, analytics or account.
- **No permissions.** The desktop app never reads your screen; it only adjusts the display's colour output. It needs no Screen Recording, Accessibility or admin rights.
- **Never stuck.** If KindleMode crashes, any screen change that could outlive it is undone on the next launch, or with `KindleMode --reset`.
- **No secrets in the repository.** Signing certificates and Apple API keys live only in GitHub Actions encrypted secrets.

## Verifying downloads

Every release lists SHA-256 checksums. After downloading:

```bash
shasum -a 256 KindleMode-*      # Windows: certutil -hashfile <file> SHA256
```

Compare the result with `SHA256SUMS.txt` on the release page. Only download KindleMode from this repository's Releases page.
