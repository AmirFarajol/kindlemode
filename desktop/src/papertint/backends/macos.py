"""macOS: CoreGraphics gamma tables (public API) + grayscale.

- Tint: CGSetDisplayTransferByTable. macOS restores the colours itself when the process
  exits for any reason, so it can't get stuck.
- Grayscale: the Accessibility colour filter (System Settings > Accessibility > Display >
  Color Filters), switched with UniversalAccess's UAGrayscaleSetEnabled. The older
  CGDisplayForceToGray reports success on Apple Silicon but leaves the screen in colour,
  so it is only a fallback. Both STAY ON after the process exits: we record it in
  PersistentEffects before enabling, and turn it off on quit, on the next launch, and with
  `papertint --reset`. If the user already had grayscale on themselves, we leave it alone.
"""

from __future__ import annotations

import ctypes
import ctypes.util

from papertint.backends.base import ScreenBackend
from papertint.filters import Filter, gamma_ramps
from papertint.state import PersistentEffects

CG_PATH = "/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics"
UA_PATH = "/System/Library/PrivateFrameworks/UniversalAccess.framework/UniversalAccess"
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
        self._gray_set, self._gray_get = self._load_grayscale()
        self._has_gray = self._gray_set is not None
        if not self._has_gray:
            self.supports_grayscale = False

    def _load_grayscale(self):
        """Prefer the Accessibility colour filter; fall back to CGDisplayForceToGray."""
        try:
            ua = ctypes.CDLL(UA_PATH)
        except OSError:
            ua = None
        if ua is not None and hasattr(ua, "UAGrayscaleSetEnabled") and hasattr(ua, "UAGrayscaleIsEnabled"):
            ua.UAGrayscaleSetEnabled.argtypes = [ctypes.c_bool]
            ua.UAGrayscaleSetEnabled.restype = None
            ua.UAGrayscaleIsEnabled.restype = ctypes.c_bool
            # The same switch as in System Settings, so it's documented to the user and easy to undo.
            self.grayscale_experimental = False
            return ua.UAGrayscaleSetEnabled, ua.UAGrayscaleIsEnabled
        cg = self.cg
        if hasattr(cg, "CGDisplayForceToGray") and hasattr(cg, "CGDisplayUsesForceToGray"):
            cg.CGDisplayForceToGray.argtypes = [ctypes.c_bool]
            cg.CGDisplayForceToGray.restype = None
            cg.CGDisplayUsesForceToGray.restype = ctypes.c_bool
            return cg.CGDisplayForceToGray, cg.CGDisplayUsesForceToGray
        return None, None

    def displays(self) -> list[int]:
        ids = (ctypes.c_uint32 * MAX_DISPLAYS)()
        count = ctypes.c_uint32()
        err = self.cg.CGGetOnlineDisplayList(MAX_DISPLAYS, ids, ctypes.byref(count))
        if err:
            raise OSError(f"CGGetOnlineDisplayList failed ({err})")
        return list(ids[: count.value])

    def grayscale_on(self) -> bool:
        return bool(self._has_gray and self._gray_get())

    def set_grayscale(self, on: bool) -> None:
        if not self._has_gray:
            return
        if on:
            if self.grayscale_on():
                return  # the user turned it on themselves: not ours to turn off later
            self.effects.mark(GRAYSCALE)  # record BEFORE enabling, so a crash can be undone
            self._gray_set(True)
        else:
            if GRAYSCALE not in self.effects.active():
                return  # we didn't turn it on, so leave the user's setting as it is
            self._gray_set(False)
            self.effects.clear(GRAYSCALE)

    def apply(self, f: Filter) -> None:
        for display in self.displays():
            size = max(2, min(256, self.cg.CGDisplayGammaTableCapacity(display) or 256))
            ramps = gamma_ramps(f, size)
            tables = [(ctypes.c_float * size)(*r) for r in ramps]
            err = self.cg.CGSetDisplayTransferByTable(display, size, *tables)
            if err:
                raise OSError(f"CGSetDisplayTransferByTable failed for display {display} ({err})")
        if self.supports_grayscale:
            ours = GRAYSCALE in self.effects.active()
            if f.grayscale and not ours:
                self.set_grayscale(True)
            elif not f.grayscale and ours:
                self.set_grayscale(False)

    def reset(self) -> None:
        self.cg.CGDisplayRestoreColorSyncSettings()
        if self._has_gray:
            self.set_grayscale(False)

    def recover(self) -> None:
        if GRAYSCALE in self.effects.active():
            self.reset()
