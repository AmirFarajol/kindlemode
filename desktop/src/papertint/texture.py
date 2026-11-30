"""Paper grain: a transparent, click-through layer over every screen.

Colour filters alone can't make glass look like paper. Real paper and e-ink have a fine,
matte grain and a soft, cloudy unevenness, so we draw a very faint tile of both on top of
everything. The layer ignores the mouse and keyboard, never takes focus, follows the user
across Spaces and full-screen apps, and is left out of screenshots and screen recordings.

macOS only for now: it's the only platform it has been tested on. On Windows a stray
always-on-top window must never block clicks, and on X11 a translucent window without a
compositor turns black, so those platforms keep the colour filters without the grain.
"""

from __future__ import annotations

import ctypes
import ctypes.util
import math
import os
import random
import sys

from PySide6.QtCore import QObject, QPointF, QRect, Qt
from PySide6.QtGui import (
    QBrush,
    QColor,
    QGuiApplication,
    QImage,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QRadialGradient,
    QScreen,
)
from PySide6.QtWidgets import QWidget

TILE = 256
# Eye comfort first: fine speckle at text-stroke size competes with letters, so the grain is
# mostly soft, low-frequency cloudiness (paper feel) with only a little fine speckle.
MAX_OPACITY = 0.055  # at texture 1.0: visible up close, invisible from reading distance
MOTTLE_CELLS = 8  # low-frequency cloudiness, like uneven pulp
FIBRES = 60  # short, faint curved strands, like the fibres in uncoated book paper
PAGE_SHADE = 0.05  # at texture 1.0: edges this much darker than the middle, like a lit page


def grain_values(size: int = TILE, seed: int = 7) -> list[float]:
    """Tileable grain in -1..1: fine speckle plus soft, cloudy mottling. Deterministic."""
    rng = random.Random(seed)
    cells = MOTTLE_CELLS
    grid = [[rng.uniform(-1, 1) for _ in range(cells)] for _ in range(cells)]

    def mottle(x: float, y: float) -> float:  # bilinear, wrapping, so the tile repeats seamlessly
        gx, gy = x * cells / size, y * cells / size
        x0, y0 = int(gx) % cells, int(gy) % cells
        x1, y1 = (x0 + 1) % cells, (y0 + 1) % cells
        tx, ty = gx - int(gx), gy - int(gy)
        tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
        top = grid[y0][x0] + (grid[y0][x1] - grid[y0][x0]) * tx
        bottom = grid[y1][x0] + (grid[y1][x1] - grid[y1][x0]) * tx
        return top + (bottom - top) * ty

    out = []
    for y in range(size):
        for x in range(size):
            v = 0.35 * rng.gauss(0, 0.5) + 0.65 * mottle(x, y)
            out.append(max(-1.0, min(1.0, v)))
    return out


def grain_image(size: int = TILE) -> QImage:
    """Dark specks where the grain is negative, light ones where positive (premultiplied ARGB)."""
    data = bytearray(size * size * 4)
    for i, v in enumerate(grain_values(size)):
        a = round(abs(v) * 255)
        c = a if v > 0 else 0  # white × alpha, or black
        data[i * 4 : i * 4 + 4] = bytes((c, c, c, a))  # BGRA in memory
    img = QImage(bytes(data), size, size, size * 4, QImage.Format.Format_ARGB32_Premultiplied).copy()
    _draw_fibres(img, size)
    return img


def _draw_fibres(img: QImage, size: int, seed: int = 11) -> None:
    """Faint curved strands. Each is drawn at 9 offsets so it wraps and the tile stays seamless."""
    rng = random.Random(seed)
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    for _ in range(FIBRES):
        x, y = rng.uniform(0, size), rng.uniform(0, size)
        angle = rng.uniform(0, math.pi)
        length = rng.uniform(6, 22)
        bend = rng.uniform(-4, 4)
        dx, dy = math.cos(angle) * length, math.sin(angle) * length
        light = rng.random() < 0.5
        colour = QColor(255, 255, 255, rng.randint(60, 120)) if light else QColor(0, 0, 0, rng.randint(50, 100))
        p.setPen(QPen(colour, rng.uniform(0.5, 1.0), Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        for ox in (-size, 0, size):
            for oy in (-size, 0, size):
                path = QPainterPath(QPointF(x + ox, y + oy))
                path.quadTo(
                    QPointF(x + ox + dx / 2 - dy / length * bend, y + oy + dy / 2 + dx / length * bend),
                    QPointF(x + ox + dx, y + oy + dy),
                )
                p.drawPath(path)
    p.end()


class GrainWindow(QWidget):
    def __init__(self, screen: QScreen, tile: QPixmap) -> None:
        super().__init__(
            None,
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowTransparentForInput
            | Qt.WindowType.WindowDoesNotAcceptFocus
            | Qt.WindowType.NoDropShadowWindowHint,
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.tile = tile
        self.opacity = 0.0
        self.page_light = True
        self.place(screen)

    def place(self, screen: QScreen) -> None:
        self.setScreen(screen)
        self.setGeometry(screen.geometry())

    def set_opacity(self, opacity: float, page_light: bool = True) -> None:
        if abs(opacity - self.opacity) > 1e-4 or page_light != self.page_light:
            self.opacity = opacity
            self.page_light = page_light
            self.update()

    def paintEvent(self, _event) -> None:  # noqa: N802 (Qt override)
        p = QPainter(self)
        p.setCompositionMode(QPainter.CompositionMode.CompositionMode_Source)
        p.fillRect(self.rect(), Qt.GlobalColor.transparent)
        p.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)
        p.setOpacity(self.opacity)
        p.fillRect(QRect(0, 0, self.width(), self.height()), QBrush(self.tile))
        # Page lighting: a lit sheet of paper is a touch brighter in the middle than at the edges.
        shade = self.opacity / MAX_OPACITY * PAGE_SHADE
        if shade > 0 and self.page_light:
            w, h = self.width(), self.height()
            g = QRadialGradient(QPointF(w / 2, h / 2), math.hypot(w, h) / 2)
            g.setColorAt(0.0, QColor(0, 0, 0, 0))
            g.setColorAt(0.55, QColor(0, 0, 0, 0))
            g.setColorAt(1.0, QColor(0, 0, 0, round(255 * shade)))
            p.setOpacity(1.0)
            p.fillRect(self.rect(), QBrush(g))
        p.end()


class _Cocoa:
    """Just enough Objective-C to make a window float over everything, everywhere."""

    SCREEN_SAVER_LEVEL = 1000  # above the menu bar, the Dock and full-screen apps
    # canJoinAllSpaces | stationary | ignoresCycle | fullScreenAuxiliary
    COLLECTION = (1 << 0) | (1 << 4) | (1 << 6) | (1 << 8)
    SHARING_NONE = 0  # leave it out of screenshots and screen recordings

    def __init__(self) -> None:
        self.objc = ctypes.cdll.LoadLibrary(ctypes.util.find_library("objc") or "/usr/lib/libobjc.A.dylib")
        self.objc.sel_registerName.restype = ctypes.c_void_p
        self.objc.sel_registerName.argtypes = [ctypes.c_char_p]
        self.send = self.objc.objc_msgSend

    def _call(self, obj: int, sel: str, *args, restype=ctypes.c_void_p, argtypes=()):
        self.send.restype = restype
        self.send.argtypes = [ctypes.c_void_p, ctypes.c_void_p, *argtypes]
        return self.send(obj, self.objc.sel_registerName(sel.encode()), *args)

    def float_everywhere(self, view_id: int) -> None:
        window = self._call(view_id, "window")
        if not window:
            return
        self._call(window, "setLevel:", self.SCREEN_SAVER_LEVEL, restype=None, argtypes=(ctypes.c_long,))
        self._call(window, "setCollectionBehavior:", self.COLLECTION, restype=None, argtypes=(ctypes.c_ulong,))
        self._call(window, "setIgnoresMouseEvents:", True, restype=None, argtypes=(ctypes.c_bool,))
        self._call(window, "setHasShadow:", False, restype=None, argtypes=(ctypes.c_bool,))
        # Qt makes Tool windows NSPanels that hide when the app isn't active, and a menu-bar
        # app is almost never active: keep the layer up all the time.
        if self._call(window, "respondsToSelector:", self.objc.sel_registerName(b"setHidesOnDeactivate:"),
                      restype=ctypes.c_bool, argtypes=(ctypes.c_void_p,)):
            self._call(window, "setHidesOnDeactivate:", False, restype=None, argtypes=(ctypes.c_bool,))
        self._call(window, "orderFrontRegardless", restype=None)
        if not os.environ.get("PAPERTINT_GRAIN_IN_SCREENSHOTS"):  # set it to make README screenshots
            self._call(window, "setSharingType:", self.SHARING_NONE, restype=None, argtypes=(ctypes.c_ulong,))


class PaperTexture(QObject):
    """Keeps one grain layer per screen, at the strength the current filter asks for."""

    supported = sys.platform == "darwin"

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self.enabled = True
        self.amount = 0.0
        self.page_light = True
        self._windows: dict[QScreen, GrainWindow] = {}
        self._tile: QPixmap | None = None
        self._cocoa: _Cocoa | None = None
        if self.supported:
            app = QGuiApplication.instance()
            app.screenAdded.connect(lambda *_: self._sync())
            app.screenRemoved.connect(self._screen_removed)

    def set_enabled(self, on: bool) -> None:
        self.enabled = on
        self._sync()

    def set_amount(self, amount: float, page_light: bool = True) -> None:
        """page_light=False for posterised modes, where a smooth fade would show as a hard ring."""
        amount = max(0.0, min(1.0, amount))
        if abs(amount - self.amount) > 1e-3 or page_light != self.page_light:
            self.amount = amount
            self.page_light = page_light
            self._sync()

    def visible(self) -> bool:
        return any(w.isVisible() for w in self._windows.values())

    def clear(self) -> None:
        for w in self._windows.values():
            w.close()
            w.deleteLater()
        self._windows.clear()

    def _screen_removed(self, screen: QScreen) -> None:
        w = self._windows.pop(screen, None)
        if w is not None:
            w.close()
            w.deleteLater()

    def _sync(self) -> None:
        if not (self.supported and self.enabled and self.amount > 0):
            for w in self._windows.values():
                w.hide()
            return
        if self._tile is None:
            self._tile = QPixmap.fromImage(grain_image())
        for screen in QGuiApplication.screens():
            w = self._windows.get(screen)
            if w is None:
                w = self._windows[screen] = GrainWindow(screen, self._tile)
            else:
                w.place(screen)
            w.set_opacity(self.amount * MAX_OPACITY, self.page_light)
            if not w.isVisible():
                w.show()
                self._float(w)

    def _float(self, w: GrainWindow) -> None:
        try:
            if self._cocoa is None:
                self._cocoa = _Cocoa()
            self._cocoa.float_everywhere(int(w.winId()))
        except (OSError, AttributeError):
            pass  # still works as an ordinary always-on-top layer
