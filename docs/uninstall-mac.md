# Uninstalling KindleMode from a Mac

1. Click the KindleMode menu-bar icon and choose **Quit KindleMode**. This puts your screen colours back to normal.
2. If you added it to Login Items, remove it in *System Settings → General → Login Items*.
3. In **Finder → Applications**, drag **KindleMode** to the Bin and empty the Bin.

## Remove settings too (optional)

```bash
rm -rf ~/Library/"Application Support"/KindleMode
```

## Screen still grey?

If KindleMode was force-quit while E-ink was on and you've already deleted the app, reinstall KindleMode, open it once and quit it. Quitting always turns grayscale off, even if the settings folder was deleted.

## Installed with Homebrew?

```bash
brew uninstall --cask kindlemode        # app only
brew uninstall --zap --cask kindlemode  # app and settings
```
