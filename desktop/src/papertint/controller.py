"""Applies filters to the screen with smooth fades. No UI here, so it can be unit-tested."""

from __future__ import annotations

from dataclasses import replace

from PySide6.QtCore import QObject, QTimer, Signal

from papertint.backends.base import ScreenBackend
from papertint.filters import NEUTRAL, Filter

FADE_STEPS = 12
FADE_INTERVAL_MS = 30  # ~0.36 s: gentle, never a sudden flash


def _blend(a: Filter, b: Filter, t: float) -> Filter:
    white = tuple(x + (y - x) * t for x, y in zip(a.white, b.white))
    black = tuple(x + (y - x) * t for x, y in zip(a.black, b.black))
    texture = a.texture + (b.texture - a.texture) * t
    weight = a.weight + (b.weight - a.weight) * t
    return replace(b, white=white, black=black, texture=texture, weight=weight)


class ScreenController(QObject):
    changed = Signal()
    failed = Signal(str)
    shown = Signal(object)  # the Filter now on screen, every fade step included

    def __init__(self, backend: ScreenBackend, filters: list[Filter], parent: QObject | None = None) -> None:
        super().__init__(parent)
        self.backend = backend
        self.filters = {f.id: f for f in filters}
        self.active_id: str | None = None
        self.strength = 0.75
        self.warmth = 0.0  # front-light warmth, for filters that have one (E-ink)
        self._shown = NEUTRAL
        self._target = NEUTRAL
        self._step = 0
        self._start = NEUTRAL
        self._timer = QTimer(self, interval=FADE_INTERVAL_MS)
        self._timer.timeout.connect(self._tick)

    # --- public API -------------------------------------------------------
    def set_filter(self, filter_id: str | None, animate: bool = True) -> None:
        if filter_id is not None and filter_id not in self.filters:
            raise KeyError(filter_id)
        self.active_id = filter_id
        self._go(animate)

    def set_strength(self, strength: float, animate: bool = True) -> None:
        self.strength = min(1.0, max(0.1, strength))
        if self.active_id is not None:  # while off, just remember it
            self._go(animate)

    def set_warmth(self, warmth: float, animate: bool = True) -> None:
        warmth = min(1.0, max(0.0, warmth))
        if abs(warmth - self.warmth) < 1e-3:
            return
        self.warmth = warmth
        if self.active_id is not None and self.filters[self.active_id].has_warmth:
            self._go(animate)

    def target(self) -> Filter:
        if self.active_id is None:
            return NEUTRAL
        return self.filters[self.active_id].with_warmth(self.warmth).at_strength(self.strength)

    def reapply(self) -> None:
        """Re-send the current filter (after a display is plugged in, wake from sleep, etc.)."""
        if self.active_id is not None and not self._timer.isActive():
            self._send(self._shown)

    def turn_off_now(self) -> None:
        self._timer.stop()
        self.active_id = None
        self._shown = NEUTRAL
        self.backend.reset()
        self.shown.emit(NEUTRAL)
        self.changed.emit()

    # --- internals --------------------------------------------------------
    def _go(self, animate: bool) -> None:
        self._target = self.target()
        if self.active_id is None and not animate:
            self.turn_off_now()
            return
        if not animate:
            self._timer.stop()
            self._finish()
            return
        self._start, self._step = self._shown, 0
        self._timer.start()

    def _tick(self) -> None:
        self._step += 1
        if self._step >= FADE_STEPS:
            self._timer.stop()
            self._finish()
            return
        # Grayscale switches once, at the end, rather than flickering mid-fade.
        mid = _blend(self._start, self._target, self._step / FADE_STEPS)
        mid = replace(mid, grayscale=self._start.grayscale, levels=self._start.levels)
        self._send(mid)

    def _finish(self) -> None:
        if self.active_id is None:
            self._shown = NEUTRAL
            self.backend.reset()
            self.shown.emit(NEUTRAL)
        else:
            self._send(self._target)
        self.changed.emit()

    def _send(self, f: Filter) -> None:
        try:
            self.backend.apply(f)
            self._shown = f
            self.shown.emit(f)
        except (OSError, RuntimeError) as exc:
            self._timer.stop()
            self.failed.emit(str(exc))
