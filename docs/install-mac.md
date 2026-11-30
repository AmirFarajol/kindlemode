# Installing PaperTint on a Mac

**Requires:** macOS 14 Sonoma or later, on Apple Silicon or Intel. You don't need Python or any developer tools.

> **Status:** No release has been published yet. These steps apply from the first release (0.1.0).

## Install

1. Go to [Releases](https://github.com/AmirFarajol/papertint/releases) and download **PaperTint-&lt;version&gt;.dmg**.
2. Double-click it. A window opens showing PaperTint and an Applications folder.
3. Drag **PaperTint** onto **Applications**, then eject the disk image (⏏ in Finder's sidebar).
4. Open **PaperTint** from Applications or Launchpad.

PaperTint lives in the **menu bar** (a small open-book icon at the top right). It has no Dock icon. The first time, it turns on the **Paper** filter at 50% so you can see the difference. Click the icon to choose a filter, change the strength or turn it off.

PaperTint asks for **no permissions**: no Screen Recording, Accessibility or network access.

## E-ink (grayscale) on Mac

E-ink mode uses an undocumented macOS feature, so PaperTint asks before turning it on the first time. Unlike the colour tints, grayscale can stay on if PaperTint is force-quit. Opening PaperTint again turns it off. You can also run:

```bash
/Applications/PaperTint.app/Contents/MacOS/PaperTint --reset
```

Turn off macOS's own *System Settings → Accessibility → Display → Colour Filters* while using PaperTint, so the two don't stack.

## Open at login (optional)

Click the PaperTint icon and tick **Open at login**. macOS may show a notification that a background item was added; that's this setting. Untick it to stop.

## "Apple could not verify 'PaperTint'…"

Official releases are meant to be signed and notarised by Apple, so you shouldn't see this. If you do, it's an unsigned development build. Only continue if you got it from this repository:

1. Try to open PaperTint once and close the warning.
2. Go to **System Settings → Privacy & Security**, scroll down, and click **Open Anyway**.

## Check your download (optional)

```bash
shasum -a 256 ~/Downloads/PaperTint-*.dmg
```

The result must match `SHA256SUMS.txt` on the release page.

To remove PaperTint, see [uninstall-mac.md](uninstall-mac.md).
