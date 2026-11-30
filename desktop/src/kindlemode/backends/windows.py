"""Windows 8+: Magnification API full-screen colour effect.

MagSetFullscreenColorEffect takes a 5×5 colour matrix, so it can tint and make grey in one
step. The effect belongs to this process: Windows removes it when we call MagUninitialize or
when the process exits, so it can't get stuck.
"""

from __future__ import annotations

import ctypes

from kindlemode.backends.base import ScreenBackend
from kindlemode.filters import NEUTRAL, Filter, color_matrix

MatrixType = (ctypes.c_float * 5) * 5


class WindowsBackend(ScreenBackend):
    name = "windows"
    supports_grayscale = True

    def __init__(self) -> None:
        self.mag = ctypes.WinDLL("Magnification.dll", use_last_error=True)  # type: ignore[attr-defined]
        self.mag.MagInitialize.restype = ctypes.c_bool
        self.mag.MagUninitialize.restype = ctypes.c_bool
        self.mag.MagSetFullscreenColorEffect.argtypes = [ctypes.POINTER(MatrixType)]
        self.mag.MagSetFullscreenColorEffect.restype = ctypes.c_bool
        self._initialised = False

    def _ensure(self) -> None:
        if not self._initialised:
            if not self.mag.MagInitialize():
                raise OSError(f"MagInitialize failed (error {ctypes.get_last_error()})")
            self._initialised = True

    def _set(self, f: Filter) -> None:
        self._ensure()
        m = MatrixType(*[(ctypes.c_float * 5)(*row) for row in color_matrix(f)])
        if not self.mag.MagSetFullscreenColorEffect(ctypes.byref(m)):
            raise OSError(f"MagSetFullscreenColorEffect failed (error {ctypes.get_last_error()})")

    def apply(self, f: Filter) -> None:
        self._set(f)

    def reset(self) -> None:
        if self._initialised:
            try:
                self._set(NEUTRAL)
            finally:
                self.mag.MagUninitialize()
                self._initialised = False

    def recover(self) -> None:
        pass  # nothing can outlive the process on Windows
