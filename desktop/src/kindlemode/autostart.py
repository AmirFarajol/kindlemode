"""Open KindleMode at login, using each system's own per-user mechanism (no admin rights).

- macOS:   ~/Library/LaunchAgents/io.github.amirfarajol.kindlemode.plist
- Windows: HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run  ->  "KindleMode"
- Linux:   ~/.config/autostart/kindlemode.desktop  (XDG autostart)
"""

from __future__ import annotations

import os
import plistlib
import sys
from pathlib import Path

LABEL = "io.github.amirfarajol.kindlemode"
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_VALUE = "KindleMode"


def launch_command() -> list[str]:
    """How to start this copy of KindleMode: the packaged app, or Python + module from source."""
    if getattr(sys, "frozen", False):
        return [sys.executable]
    python = sys.executable
    if sys.platform == "win32":  # pythonw has no console window
        pythonw = Path(python).with_name("pythonw.exe")
        if pythonw.exists():
            python = str(pythonw)
    return [python, "-m", "kindlemode"]


def desktop_exec(args: list[str]) -> str:
    """Quote arguments for a .desktop Exec= line (freedesktop Desktop Entry spec)."""
    out = []
    for a in args:
        if any(c in a for c in ' \t\n"\'\\><~|&;$*?#()`='):
            a = '"' + "".join("\\" + c if c in '"`$\\' else c for c in a) + '"'
        out.append(a.replace("%", "%%"))
    return " ".join(out)


def windows_command(args: list[str]) -> str:
    return " ".join(f'"{a}"' if (" " in a or not a) else a for a in args)


class Autostart:
    def __init__(self, platform: str | None = None, home: Path | None = None, command: list[str] | None = None, registry=None):
        self.platform = platform or sys.platform
        self.home = home or Path.home()
        self.command = command or launch_command()
        self._registry = registry  # injectable for tests; defaults to winreg on Windows

    # --- file locations ---------------------------------------------------
    @property
    def path(self) -> Path | None:
        if self.platform == "darwin":
            return self.home / "Library" / "LaunchAgents" / f"{LABEL}.plist"
        if self.platform.startswith("linux"):
            config = Path(os.environ.get("XDG_CONFIG_HOME", self.home / ".config"))
            return config / "autostart" / "kindlemode.desktop"
        return None

    @property
    def supported(self) -> bool:
        return self.platform == "darwin" or self.platform.startswith("linux") or self.platform == "win32"

    # --- content ----------------------------------------------------------
    def plist_bytes(self) -> bytes:
        return plistlib.dumps(
            {
                "Label": LABEL,
                "ProgramArguments": self.command,
                "RunAtLoad": True,
                "ProcessType": "Interactive",
            }
        )

    def desktop_entry(self) -> str:
        return (
            "[Desktop Entry]\n"
            "Type=Application\n"
            "Name=KindleMode\n"
            "Comment=Calmer, paper-like screen colours\n"
            f"Exec={desktop_exec(self.command)}\n"
            "Terminal=false\n"
            "X-GNOME-Autostart-enabled=true\n"
        )

    # --- operations -------------------------------------------------------
    def _reg(self):
        if self._registry is None:
            import winreg  # noqa: PLC0415 - Windows only

            self._registry = winreg
        return self._registry

    def is_enabled(self) -> bool:
        if self.platform == "win32":
            reg = self._reg()
            try:
                with reg.OpenKey(reg.HKEY_CURRENT_USER, RUN_KEY) as key:
                    reg.QueryValueEx(key, RUN_VALUE)
                return True
            except OSError:
                return False
        return bool(self.path and self.path.is_file())

    def enable(self) -> None:
        if self.platform == "win32":
            reg = self._reg()
            with reg.CreateKey(reg.HKEY_CURRENT_USER, RUN_KEY) as key:
                reg.SetValueEx(key, RUN_VALUE, 0, reg.REG_SZ, windows_command(self.command))
            return
        path = self.path
        if path is None:
            raise OSError(f"Open at login isn't supported on {self.platform}")
        path.parent.mkdir(parents=True, exist_ok=True)
        data = self.plist_bytes() if self.platform == "darwin" else self.desktop_entry().encode("utf-8")
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_bytes(data)
        os.replace(tmp, path)

    def disable(self) -> None:
        if self.platform == "win32":
            reg = self._reg()
            try:
                with reg.OpenKey(reg.HKEY_CURRENT_USER, RUN_KEY, 0, reg.KEY_SET_VALUE) as key:
                    reg.DeleteValue(key, RUN_VALUE)
            except OSError:
                pass
            return
        if self.path:
            self.path.unlink(missing_ok=True)
