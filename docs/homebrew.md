# Homebrew distribution

**Status: not available yet.** The cask will only be published once a signed, notarised release exists.

## Plan

KindleMode will be installable with:

```text
brew install --cask amirfarajol/kindlemode/kindlemode
```

(`brew install --cask kindlemode` with no tap prefix only works once the app is accepted into the official `homebrew/cask` repository, which requires a notable, maintained, signed app. A personal tap comes first.)

## Why it waits for notarisation

Homebrew downloads apps with the macOS quarantine flag, so Gatekeeper checks them like any browser download.
Homebrew has deprecated the `--no-quarantine` option and is phasing out casks that fail Gatekeeper checks.
An unsigned KindleMode cask would install and then refuse to open — a bad first experience — so `scripts/update_cask.sh` refuses to generate a cask for a DMG that isn't notarised.

## Setting up the tap (maintainer)

1. Create a public repository named **`homebrew-kindlemode`** under the same account.
2. Add `Casks/kindlemode.rb`, generated from a published release:

   ```bash
   scripts/update_cask.sh 0.1.0 > ../homebrew-kindlemode/Casks/kindlemode.rb
   ```

   The script downloads the DMG, checks it against the release's `SHA256SUMS.txt`, checks it is notarised, and fills in the version and checksum from `packaging/homebrew/kindlemode.rb.template`.
3. Test locally before pushing:

   ```bash
   brew tap amirfarajol/kindlemode ../homebrew-kindlemode
   brew audit --cask --strict --online amirfarajol/kindlemode/kindlemode
   brew install --cask amirfarajol/kindlemode/kindlemode
   ```
4. Repeat step 2 for every release (part of [releasing.md](releasing.md)).
