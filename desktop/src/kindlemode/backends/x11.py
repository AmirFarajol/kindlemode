"""Linux on X11: XRandR CRTC gamma ramps.

Tint only — gamma ramps can't make the screen grey. Gamma STAYS changed after the process
exits, so we save each screen's original ramps, restore them on quit, and record that a change
is active so the next launch (or `kindlemode --reset`) can restore a normal linear ramp.
Wayland is not supported: XWayland accepts the calls but they don't change the real screen.
"""

from __future__ import annotations

import ctypes
import ctypes.util

from kindlemode.backends.base import ScreenBackend
from kindlemode.filters import NEUTRAL, Filter, gamma_ramps
from kindlemode.state import PersistentEffects

GAMMA = "x11-gamma"
c_ulong = ctypes.c_ulong


class XRRScreenResources(ctypes.Structure):
    _fields_ = [
        ("timestamp", c_ulong),
        ("configTimestamp", c_ulong),
        ("ncrtc", ctypes.c_int),
        ("crtcs", ctypes.POINTER(c_ulong)),
        # remaining fields aren't needed
    ]


class XRRCrtcGamma(ctypes.Structure):
    _fields_ = [
        ("size", ctypes.c_int),
        ("red", ctypes.POINTER(ctypes.c_ushort)),
        ("green", ctypes.POINTER(ctypes.c_ushort)),
        ("blue", ctypes.POINTER(ctypes.c_ushort)),
    ]


def _load(name: str) -> ctypes.CDLL:
    path = ctypes.util.find_library(name)
    if not path:
        raise OSError(f"lib{name} not found (install libX11 and libXrandr)")
    return ctypes.CDLL(path)


class X11Backend(ScreenBackend):
    name = "x11"
    supports_grayscale = False

    def __init__(self, effects: PersistentEffects | None = None) -> None:
        self.effects = effects or PersistentEffects()
        x, xr = self.x, self.xr = _load("X11"), _load("Xrandr")
        x.XOpenDisplay.argtypes = [ctypes.c_char_p]
        x.XOpenDisplay.restype = ctypes.c_void_p
        x.XDefaultRootWindow.argtypes = [ctypes.c_void_p]
        x.XDefaultRootWindow.restype = c_ulong
        x.XFlush.argtypes = [ctypes.c_void_p]
        x.XCloseDisplay.argtypes = [ctypes.c_void_p]
        xr.XRRGetScreenResourcesCurrent.argtypes = [ctypes.c_void_p, c_ulong]
        xr.XRRGetScreenResourcesCurrent.restype = ctypes.POINTER(XRRScreenResources)
        xr.XRRFreeScreenResources.argtypes = [ctypes.POINTER(XRRScreenResources)]
        xr.XRRGetCrtcGammaSize.argtypes = [ctypes.c_void_p, c_ulong]
        xr.XRRGetCrtcGammaSize.restype = ctypes.c_int
        xr.XRRGetCrtcGamma.argtypes = [ctypes.c_void_p, c_ulong]
        xr.XRRGetCrtcGamma.restype = ctypes.POINTER(XRRCrtcGamma)
        xr.XRRAllocGamma.argtypes = [ctypes.c_int]
        xr.XRRAllocGamma.restype = ctypes.POINTER(XRRCrtcGamma)
        xr.XRRSetCrtcGamma.argtypes = [ctypes.c_void_p, c_ulong, ctypes.POINTER(XRRCrtcGamma)]
        xr.XRRFreeGamma.argtypes = [ctypes.POINTER(XRRCrtcGamma)]
        self.dpy = x.XOpenDisplay(None)
        if not self.dpy:
            raise OSError("can't open the X display (is DISPLAY set?)")
        self.originals: dict[int, tuple[list[int], list[int], list[int]]] = {}

    def crtcs(self) -> list[int]:
        res = self.xr.XRRGetScreenResourcesCurrent(self.dpy, self.x.XDefaultRootWindow(self.dpy))
        if not res:
            raise OSError("XRandR is not available on this display")
        try:
            return [res.contents.crtcs[i] for i in range(res.contents.ncrtc)]
        finally:
            self.xr.XRRFreeScreenResources(res)

    def _read(self, crtc: int) -> tuple[list[int], list[int], list[int]] | None:
        g = self.xr.XRRGetCrtcGamma(self.dpy, crtc)
        if not g:
            return None
        try:
            n = g.contents.size
            return tuple([ch[i] for i in range(n)] for ch in (g.contents.red, g.contents.green, g.contents.blue))  # type: ignore[return-value]
        finally:
            self.xr.XRRFreeGamma(g)

    def _write(self, crtc: int, ramps) -> None:
        size = len(ramps[0])
        g = self.xr.XRRAllocGamma(size)
        try:
            for ch, values in zip((g.contents.red, g.contents.green, g.contents.blue), ramps):
                for i, v in enumerate(values):
                    ch[i] = v
            self.xr.XRRSetCrtcGamma(self.dpy, crtc, g)
        finally:
            self.xr.XRRFreeGamma(g)

    def apply(self, f: Filter) -> None:
        self.effects.mark(GAMMA)
        for crtc in self.crtcs():
            size = self.xr.XRRGetCrtcGammaSize(self.dpy, crtc)
            if size < 2:
                continue
            if crtc not in self.originals:
                original = self._read(crtc)
                if original:
                    self.originals[crtc] = original
            ramps = [[round(v * 65535) for v in ch] for ch in gamma_ramps(f, size)]
            self._write(crtc, ramps)
        self.x.XFlush(self.dpy)

    def reset(self) -> None:
        for crtc in self.crtcs():
            if crtc in self.originals:
                self._write(crtc, self.originals[crtc])
            else:
                size = self.xr.XRRGetCrtcGammaSize(self.dpy, crtc)
                if size >= 2:
                    self._write(crtc, [[round(v * 65535) for v in ch] for ch in gamma_ramps(NEUTRAL, size)])
        self.x.XFlush(self.dpy)
        self.originals.clear()
        self.effects.clear(GAMMA)

    def recover(self) -> None:
        if GAMMA in self.effects.active():
            self.reset()
