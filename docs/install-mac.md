# Installing KindleMode on a Mac

**Requires:** macOS 14 Sonoma or later, on Apple Silicon or Intel. You don't need Python or any developer tools.

> **Status:** No release has been published yet. These steps apply from the first release (0.1.0).

## Install

1. Go to [Releases](https://github.com/AmirFarajol/kindlemode/releases) and download **KindleMode-&lt;version&gt;.dmg**.
2. Double-click it. A window opens showing KindleMode and an Applications folder.
3. Drag **KindleMode** onto **Applications**, then eject the disk image (⏏ in Finder's sidebar).
4. Open **KindleMode** from Applications or Launchpad.

KindleMode lives in the **menu bar** (a small open-book icon at the top right). It has no Dock icon. The first time, it turns on the **Paper** filter at 50% so you can see the difference. Click the icon to choose a filter, change the strength or turn it off.

KindleMode asks for **no permissions**: no Screen Recording, Accessibility or network access.

## E-ink (grayscale) on Mac

E-ink mode uses an undocumented macOS feature, so KindleMode asks before turning it on the first time. Unlike the colour tints, grayscale can stay on if KindleMode is force-quit. Opening KindleMode again turns it off. You can also run:

```bash
/Applications/KindleMode.app/Contents/MacOS/KindleMode --reset
```

Turn off macOS's own *System Settings → Accessibility → Display → Colour Filters* while using KindleMode, so the two don't stack.

## Open at login (optional)

Click the KindleMode icon and tick **Open at login**. macOS may show a notification that a background item was added; that's this setting. Untick it to stop.

## "Apple could not verify 'KindleMode'…"

Official releases are meant to be signed and notarised by Apple, so you shouldn't see this. If you do, it's an unsigned development build. Only continue if you got it from this repository:

1. Try to open KindleMode once and close the warning.
2. Go to **System Settings → Privacy & Security**, scroll down, and click **Open Anyway**.

## Check your download (optional)

```bash
shasum -a 256 ~/Downloads/KindleMode-*.dmg
```

The result must match `SHA256SUMS.txt` on the release page.

To remove KindleMode, see [uninstall-mac.md](uninstall-mac.md).
