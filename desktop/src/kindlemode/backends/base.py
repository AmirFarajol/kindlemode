from __future__ import annotations

from kindlemode.filters import Filter


class ScreenBackend:
    """Applies a Filter to every display."""

    name = "base"
    supports_grayscale = False
    #: True when grayscale relies on an undocumented OS feature (shown as "experimental").
    grayscale_experimental = False

    def apply(self, f: Filter) -> None:
        raise NotImplementedError

    def reset(self) -> None:
        """Return every display to normal colours. Must be safe to call at any time."""
        raise NotImplementedError

    def recover(self) -> None:
        """Undo anything a previous, crashed run left on screen."""
        self.reset()

    @property
    def available(self) -> bool:
        return True


class UnsupportedBackend(ScreenBackend):
    name = "unsupported"

    def __init__(self, reason: str) -> None:
        self.reason = reason

    @property
    def available(self) -> bool:
        return False

    def apply(self, f: Filter) -> None:
        raise RuntimeError(self.reason)

    def reset(self) -> None:
        pass

    def recover(self) -> None:
        pass
