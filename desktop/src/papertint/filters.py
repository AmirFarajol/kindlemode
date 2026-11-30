"""Whole-screen colour filters: presets and the colour maths shared by every backend.

A filter maps pure white to a warmer, softer "white point" (the paper) and black to a
"black point" (the ink; black by default), so text contrast stays high while blue light and
glare drop. Optionally the screen is made grey first. E-ink lifts the black point to a soft
charcoal and dims the paper, which is what makes a real e-reader page calm to look at.
Everything here is pure Python so it can be tested on any OS.
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass, replace
from pathlib import Path

FILTERS_FILENAME = "screen-filters.json"
# Rec. 709 luma weights: how bright each channel looks to the eye.
LUMA = (0.2126, 0.7152, 0.0722)


@dataclass(frozen=True)
class Filter:
    id: str
    name: str
    description: str
    white: tuple[float, float, float]  # 0..1 per channel
    grayscale: bool
    black: tuple[float, float, float] = (0.0, 0.0, 0.0)  # what pure black becomes (the ink)
    levels: int = 0  # tone levels per channel, like an e-ink panel's 16 greys (0 = smooth)
    texture: float = 0.0  # how visible the paper grain is (0..1)
    weight: float = 1.0  # ink weight: >1 darkens mid-tones so thin screen text looks printed
    # A front light's warmth, like an e-reader's warmth slider: paper and ink at full warmth.
    warm_white: tuple[float, float, float] | None = None
    warm_black: tuple[float, float, float] | None = None

    @property
    def has_warmth(self) -> bool:
        return self.warm_white is not None

    def with_warmth(self, warmth: float) -> "Filter":
        """Blend paper and ink towards the warm light (0 = cool/neutral, 1 = fully warm)."""
        if self.warm_white is None or warmth <= 0:
            return self
        t = min(1.0, warmth)
        warm_black = self.warm_black or self.black
        white = tuple(a + (b - a) * t for a, b in zip(self.white, self.warm_white))
        black = tuple(a + (b - a) * t for a, b in zip(self.black, warm_black))
        return replace(self, white=white, black=black)

    def ramp_point(self, x: float) -> float:
        """Where input level x (0..1) lands between ink (0) and paper (1)."""
        y = x ** self.weight if self.weight != 1.0 else x
        if self.levels >= 2:  # posterise, like an e-ink panel's limited greys
            n = self.levels - 1
            y = round(y * n) / n
        return y

    def at_strength(self, strength: float) -> "Filter":
        """Blend from no effect (0) to the full filter (1)."""
        s = min(1.0, max(0.0, strength))
        white = tuple(1.0 + (w - 1.0) * s for w in self.white)
        black = tuple(k * s for k in self.black)
        weight = 1.0 + (self.weight - 1.0) * s
        return replace(self, white=white, black=black, texture=self.texture * s, weight=weight)


NEUTRAL = Filter("off", "Off", "Normal screen colours.", (1.0, 1.0, 1.0), False)


def hex_to_rgb(value: str) -> tuple[float, float, float]:
    return tuple(int(value[i : i + 2], 16) / 255 for i in (1, 3, 5))  # type: ignore[return-value]


def filters_path() -> Path:
    candidates = []
    bundle_dir = getattr(sys, "_MEIPASS", None)  # set inside the packaged app
    if bundle_dir:
        candidates.append(Path(bundle_dir) / "shared" / FILTERS_FILENAME)
    candidates.append(Path(__file__).resolve().parents[3] / "shared" / FILTERS_FILENAME)
    for path in candidates:
        if path.is_file():
            return path
    raise FileNotFoundError(f"{FILTERS_FILENAME} not found in: " + ", ".join(map(str, candidates)))


def load_filters(path: Path | None = None) -> tuple[list[Filter], str]:
    data = json.loads((path or filters_path()).read_text(encoding="utf-8"))
    filters = [
        Filter(
            f["id"],
            f["name"],
            f["description"],
            hex_to_rgb(f["whitePoint"]),
            bool(f["grayscale"]),
            hex_to_rgb(f.get("blackPoint", "#000000")),
            int(f.get("levels", 0)),
            float(f.get("texture", 0.0)),
            float(f.get("inkWeight", 1.0)),
            hex_to_rgb(f["warmLight"]["whitePoint"]) if "warmLight" in f else None,
            hex_to_rgb(f["warmLight"].get("blackPoint", f.get("blackPoint", "#000000"))) if "warmLight" in f else None,
        )
        for f in data["filters"]
    ]
    if data["default"] not in {f.id for f in filters}:
        raise ValueError(f"default filter {data['default']!r} is not defined")
    return filters, data["default"]


def gamma_ramps(f: Filter, size: int = 256) -> tuple[list[float], list[float], list[float]]:
    """Per-channel lookup tables (0..1) for gamma-table APIs (macOS, X11)."""
    if size < 2:
        raise ValueError("ramp size must be at least 2")
    steps = [f.ramp_point(i / (size - 1)) for i in range(size)]
    return tuple([k + x * (w - k) for x in steps] for w, k in zip(f.white, f.black))  # type: ignore[return-value]


def color_matrix(f: Filter) -> list[list[float]]:
    """5×5 row-vector colour matrix ([r g b a 1] · M) for the Windows Magnification API."""
    m = [[0.0] * 5 for _ in range(5)]
    for out in range(3):
        for inp in range(3):
            span = f.white[out] - f.black[out]
            if f.grayscale:
                m[inp][out] = LUMA[inp] * span
            else:
                m[inp][out] = span if inp == out else 0.0
        m[4][out] = f.black[out]  # translation row: lifts black to the ink colour
    m[3][3] = 1.0
    m[4][4] = 1.0
    return m


def relative_luminance(rgb: tuple[float, float, float]) -> float:
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return sum(w * c for w, c in zip(LUMA, lin))


def contrast_on_black(f: Filter) -> float:
    """WCAG contrast between the filtered white (paper) and black (ink) — how readable text stays."""
    return (relative_luminance(f.white) + 0.05) / (relative_luminance(f.black) + 0.05)


def blue_reduction(f: Filter) -> float:
    """Fraction of blue light removed from white (0 = none, 1 = all)."""
    return 1.0 - f.white[2]
