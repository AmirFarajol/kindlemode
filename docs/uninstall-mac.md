# Uninstalling PaperTint from a Mac

1. Click the PaperTint menu-bar icon and choose **Quit PaperTint**. This puts your screen colours back to normal.
2. If you turned on **Open at login**, untick it in the PaperTint menu first. (If the app is already gone: `rm ~/Library/LaunchAgents/io.github.amirfarajol.papertint.plist`.)
3. In **Finder → Applications**, drag **PaperTint** to the Bin and empty the Bin.

## Remove settings too (optional)

```bash
rm -rf ~/Library/"Application Support"/PaperTint
```

## Screen still grey?

If PaperTint was force-quit while E-ink was on and you've already deleted the app, reinstall PaperTint, open it once and quit it. Quitting always turns grayscale off, even if the settings folder was deleted.

## Installed with Homebrew?

```bash
brew uninstall --cask papertint        # app only
brew uninstall --zap --cask papertint  # app and settings
```
