"""macOS: CoreGraphics gamma tables (public API) + optional grayscale (private API).

- Tint: CGSetDisplayTransferByTable. macOS restores the colours itself when the process
  exits for any reason, so it can't get stuck.
- Grayscale: CGDisplayForceToGray is undocumented and STAYS ON after the process exits.
  We record it in PersistentEffects before enabling, and turn it off on quit, on the next
  launch, and with `kindlemode --reset`.
"""

from __future__ import annotations

import ctypes
import ctypes.util

from kindlemode.backends.base import ScreenBackend
from kindlemode.filters import Filter, gamma_ramps
from kindlemode.state import PersistentEffects

CG_PATH = "/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics"
GRAYSCALE = "macos-grayscale"
MAX_DISPLAYS = 16


class MacBackend(ScreenBackend):
    name = "macos"
    supports_grayscale = True
    grayscale_experimental = True

    def __init__(self, effects: PersistentEffects | None = None) -> None:
        self.cg = ctypes.CDLL(CG_PATH)
        self.effects = effects or PersistentEffects()
        cg = self.cg
        cg.CGGetOnlineDisplayList.argtypes = [ctypes.c_uint32, ctypes.POINTER(ctypes.c_uint32), ctypes.POINTER(ctypes.c_uint32)]
        cg.CGGetOnlineDisplayList.restype = ctypes.c_int32
        cg.CGDisplayGammaTableCapacity.argtypes = [ctypes.c_uint32]
        cg.CGDisplayGammaTableCapacity.restype = ctypes.c_uint32
        cg.CGSetDisplayTransferByTable.argtypes = [ctypes.c_uint32, ctypes.c_uint32] + [ctypes.POINTER(ctypes.c_float)] * 3
        cg.CGSetDisplayTransferByTable.restype = ctypes.c_int32
        cg.CGDisplayRestoreColorSyncSettings.restype = None
        self._has_gray = hasattr(cg, "CGDisplayForceToGray") and hasattr(cg, "CGDisplayUsesForceToGray")
        if self._has_gray:
            cg.CGDisplayForceToGray.argtypes = [ctypes.c_bool]
            cg.CGDisplayForceToGray.restype = None
            cg.CGDisplayUsesForceToGray.restype = ctypes.c_bool
        else:
            self.supports_grayscale = False

    def displays(self) -> list[int]:
        ids = (ctypes.c_uint32 * MAX_DISPLAYS)()
        count = ctypes.c_uint32()
        err = self.cg.CGGetOnlineDisplayList(MAX_DISPLAYS, ids, ctypes.byref(count))
        if err:
            raise OSError(f"CGGetOnlineDisplayList failed ({err})")
        return list(ids[: count.value])

    def grayscale_on(self) -> bool:
        return bool(self._has_gray and self.cg.CGDisplayUsesForceToGray())

    def set_grayscale(self, on: bool) -> None:
        if not self._has_gray:
            return
        if on:
            self.effects.mark(GRAYSCALE)  # record BEFORE enabling, so a crash can be undone
            self.cg.CGDisplayForceToGray(True)
        else:
            self.cg.CGDisplayForceToGray(False)
            self.effects.clear(GRAYSCALE)

    def apply(self, f: Filter) -> None:
        for display in self.displays():
            size = max(2, min(256, self.cg.CGDisplayGammaTableCapacity(display) or 256))
            ramps = gamma_ramps(f, size)
            tables = [(ctypes.c_float * size)(*r) for r in ramps]
            err = self.cg.CGSetDisplayTransferByTable(display, size, *tables)
            if err:
                raise OSError(f"CGSetDisplayTransferByTable failed for display {display} ({err})")
        if self.supports_grayscale and f.grayscale != self.grayscale_on():
            self.set_grayscale(f.grayscale)

    def reset(self) -> None:
        self.cg.CGDisplayRestoreColorSyncSettings()
        if self._has_gray and (self.grayscale_on() or GRAYSCALE in self.effects.active()):
            self.set_grayscale(False)

    def recover(self) -> None:
        if GRAYSCALE in self.effects.active():
            self.reset()
