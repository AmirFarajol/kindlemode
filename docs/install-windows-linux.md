# Installing KindleMode on Windows and Linux (preview)

> **Status:** No release has been published yet. Windows and Linux builds are **previews**: they are built and smoke-tested in CI, but haven't yet been tested by hand on real hardware. Please report problems.

## Windows 10 and 11

1. Download **KindleMode-&lt;version&gt;-windows-x64.zip** from [Releases](https://github.com/AmirFarajol/kindlemode/releases).
2. Right-click → **Extract All…** and choose a folder, for example `C:\Users\<you>\Apps\KindleMode`.
3. Open the folder and double-click **KindleMode.exe**.
4. Find the book icon in the system tray (click **^** next to the clock if it's hidden). Left-click it to switch the filter off and on; right-click for the menu. Tick **Open at login** to start it automatically.

**"Windows protected your PC" (SmartScreen):** preview builds aren't code-signed yet. If you downloaded KindleMode from this repository's Releases page, click **More info → Run anyway**.

**How it works:** KindleMode uses the Windows Magnification API's full-screen colour effect. Windows removes the effect automatically when KindleMode quits or crashes.

**Note:** Windows' own *Settings → Accessibility → Colour filters* uses the same system. Turn that off while you use KindleMode.

## Linux (X11)

**Supported:** desktops running an **X11 / Xorg** session (for example Xfce, MATE, Cinnamon, or GNOME/KDE "on Xorg").
**Not supported yet:** **Wayland** sessions. Wayland doesn't let apps change screen colours. KindleMode will tell you and close. Use your desktop's Night Light instead.

1. Download **KindleMode-&lt;version&gt;-linux-x86_64.tar.gz** from Releases.
2. Extract it and run the app:
   ```bash
   tar -xzf KindleMode-*-linux-x86_64.tar.gz
   ./KindleMode/KindleMode
   ```
3. The book icon appears in your system tray. GNOME needs the *AppIndicator* extension to show tray icons.

Needed system libraries (normally already installed): `libX11`, `libXrandr`, `libxcb-cursor0`.

**E-ink on Linux** gives the warm paper tint but can't remove colour, because X11 gamma can't make the screen grey.

**If the colours stay changed after a crash:** X11 keeps gamma settings after a program exits. Open KindleMode again (it resets automatically on launch), or run:

```bash
./KindleMode/KindleMode --reset
```

## Removing KindleMode

Untick **Open at login** and quit KindleMode from the tray menu, then delete the folder. (If you deleted the folder first: on Windows remove the `KindleMode` value under `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Run` with Registry Editor; on Linux `rm ~/.config/autostart/kindlemode.desktop`.) To remove settings too:

- **Windows:** delete `%APPDATA%\KindleMode`
- **Linux:** `rm -rf ~/.local/state/KindleMode`
