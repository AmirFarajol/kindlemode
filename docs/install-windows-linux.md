# Installing PaperTint on Windows and Linux (preview)

> **Download:** [the Releases page](https://github.com/AmirFarajol/papertint/releases/latest). Windows and Linux builds are **previews**: they're built and tested automatically, but haven't been tested by hand on real hardware yet. Please [report problems](https://github.com/AmirFarajol/papertint/issues).

## Windows 10 and 11

1. Download **PaperTint-&lt;version&gt;-windows-x64.zip** from [Releases](https://github.com/AmirFarajol/papertint/releases).
2. Right-click → **Extract All…** and choose a folder, for example `C:\Users\<you>\Apps\PaperTint`.
3. Open the folder and double-click **PaperTint.exe**.
4. Find the book icon in the system tray (click **^** next to the clock if it's hidden). Left-click it to switch the filter off and on; right-click for the menu. Tick **Open at login** to start it automatically.

**"Windows protected your PC" (SmartScreen):** builds aren't code-signed yet. If you downloaded PaperTint from this repository's Releases page, click **More info → Run anyway**.

**How it works:** PaperTint uses the Windows Magnification API's full-screen colour effect. Windows removes the effect automatically when PaperTint quits or crashes.

**Note:** Windows' own *Settings → Accessibility → Colour filters* uses the same system. Turn that off while you use PaperTint.

## Linux (X11)

**Supported:** desktops running an **X11 / Xorg** session (for example Xfce, MATE, Cinnamon, or GNOME/KDE "on Xorg").
**Not supported yet:** **Wayland** sessions. Wayland doesn't let apps change screen colours. PaperTint will tell you and close. Use your desktop's Night Light instead.

1. Download **PaperTint-&lt;version&gt;-linux-x86_64.tar.gz** from Releases.
2. Extract it and run the app:
   ```bash
   tar -xzf PaperTint-*-linux-x86_64.tar.gz
   ./PaperTint/PaperTint
   ```
3. The book icon appears in your system tray. GNOME needs the *AppIndicator* extension to show tray icons.

Needed system libraries (normally already installed): `libX11`, `libXrandr`, `libxcb-cursor0`.

**E-ink on Linux** gives the warm paper tint but can't remove colour, because X11 gamma can't make the screen grey.

**If the colours stay changed after a crash:** X11 keeps gamma settings after a program exits. Open PaperTint again (it resets automatically on launch), or run:

```bash
./PaperTint/PaperTint --reset
```

## Removing PaperTint

Untick **Open at login** and quit PaperTint from the tray menu, then delete the folder. (If you deleted the folder first: on Windows remove the `PaperTint` value under `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Run` with Registry Editor; on Linux `rm ~/.config/autostart/papertint.desktop`.) To remove settings too:

- **Windows:** delete `%APPDATA%\PaperTint`
- **Linux:** `rm -rf ~/.local/state/PaperTint`
