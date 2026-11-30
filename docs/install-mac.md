# Installing PaperTint on a Mac

**Requires:** macOS 14 Sonoma or later, on Apple Silicon or Intel. You don't need Python or any developer tools.

> **Download:** [PaperTint-0.1.0.dmg on the Releases page](https://github.com/AmirFarajol/papertint/releases/latest). The app isn't signed with an Apple certificate yet, so follow the **Open Anyway** step below the first time.

## Install

1. Go to [Releases](https://github.com/AmirFarajol/papertint/releases) and download **PaperTint-&lt;version&gt;.dmg**.
2. Double-click it. A window opens showing PaperTint and an Applications folder.
3. Drag **PaperTint** onto **Applications**, then eject the disk image (⏏ in Finder's sidebar).
4. Open **PaperTint** from Applications or Launchpad.

PaperTint lives in the **menu bar** (a small open-book icon at the top right). It has no Dock icon. The first time, it turns on the **Paper** filter at 75% so you can see the difference. Click the icon to choose a filter, change the strength or turn it off.

PaperTint asks for **no permissions**: no Screen Recording, Accessibility or network access.

## E-ink (grayscale) on Mac

E-ink mode turns on macOS's own grayscale colour filter (*System Settings → Accessibility → Display → Color Filters*) and adds matte paper and soft charcoal ink on top. Choose **Strength → Full (100%)** for the most e-reader-like page.

PaperTint turns grayscale off again when you choose another mode or quit. If you had grayscale on yourself before, PaperTint leaves it on. Unlike the colour tints, grayscale can stay on if PaperTint is force-quit. Opening PaperTint again turns it off, or you can switch off Color Filters in System Settings, or run:

```bash
/Applications/PaperTint.app/Contents/MacOS/PaperTint --reset
```


## Open at login (optional)

Click the PaperTint icon and tick **Open at login**. macOS may show a notification that a background item was added; that's this setting. Untick it to stop.

## "Apple could not verify 'PaperTint'…"

You'll see this the first time, because releases aren't signed with an Apple Developer certificate yet. Only continue if you downloaded PaperTint from this repository's Releases page:

1. Try to open PaperTint once and close the warning.
2. Go to **System Settings → Privacy & Security**, scroll down, and click **Open Anyway**.

## Check your download (optional)

```bash
shasum -a 256 ~/Downloads/PaperTint-*.dmg
```

The result must match `SHA256SUMS.txt` on the release page.

To remove PaperTint, see [uninstall-mac.md](uninstall-mac.md).
