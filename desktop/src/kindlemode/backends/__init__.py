"""Pick the right whole-screen colour backend for this computer."""

from __future__ import annotations

import os
import sys

from kindlemode.backends.base import ScreenBackend, UnsupportedBackend


def is_wayland() -> bool:
    return os.environ.get("XDG_SESSION_TYPE") == "wayland" or bool(os.environ.get("WAYLAND_DISPLAY"))


def get_backend() -> ScreenBackend:
    try:
        if sys.platform == "darwin":
            from kindlemode.backends.macos import MacBackend

            return MacBackend()
        if sys.platform == "win32":
            from kindlemode.backends.windows import WindowsBackend

            return WindowsBackend()
        if sys.platform.startswith("linux"):
            if is_wayland():
                return UnsupportedBackend(
                    "Wayland doesn't let apps change screen colours yet. Log in with an X11 (\"Xorg\") "
                    "session, or use your desktop's built-in Night Light."
                )
            from kindlemode.backends.x11 import X11Backend

            return X11Backend()
    except OSError as exc:  # missing system library, no display, etc.
        return UnsupportedBackend(f"Screen colours can't be changed here: {exc}")
    return UnsupportedBackend(f"{sys.platform} isn't supported.")
