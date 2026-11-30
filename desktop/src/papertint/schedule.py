"""Automatic mode by time of day: Paper in the day, Night from the evening.

Also times E-ink's warm front light, like an e-reader's scheduled warmth: cool by day,
warming gradually over the two hours before Night starts, fully warm through the night.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime

MORNING_CHOICES = [5 * 60, 6 * 60, 7 * 60, 8 * 60, 9 * 60]
NIGHT_CHOICES = [18 * 60, 19 * 60, 20 * 60, 21 * 60, 22 * 60, 23 * 60]
WARMTH_RAMP = 120  # minutes the E-ink warm light takes to reach full, like a slow sunset


def hhmm(minutes: int) -> str:
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def parse_hhmm(text: str) -> int:
    h, m = text.split(":")
    value = int(h) * 60 + int(m)
    if not 0 <= value < 24 * 60:
        raise ValueError(text)
    return value


@dataclass(frozen=True)
class Schedule:
    morning: int = 7 * 60
    night: int = 21 * 60
    day_filter: str = "paper"
    night_filter: str = "night"

    def __post_init__(self) -> None:
        if not self.morning < self.night:
            raise ValueError("morning must start before night")

    def is_day(self, minute_of_day: int) -> bool:
        return self.morning <= minute_of_day < self.night

    def filter_at(self, minute_of_day: int) -> str:
        return self.day_filter if self.is_day(minute_of_day) else self.night_filter

    def filter_now(self, now: datetime | None = None) -> str:
        now = now or datetime.now()
        return self.filter_at(now.hour * 60 + now.minute)

    def warmth_at(self, minute_of_day: int) -> float:
        """E-ink warm light: 0 by day, rising gradually to 1 by the Night time, 1 until morning.
        It changes by less than 1% a minute, so the eyes never see a shift."""
        m = minute_of_day
        if not self.is_day(m):
            return 1.0
        start = max(self.morning, self.night - WARMTH_RAMP)
        if m < start:
            return 0.0
        return (m - start) / (self.night - start)

    def warmth_now(self, now: datetime | None = None) -> float:
        now = now or datetime.now()
        return self.warmth_at(now.hour * 60 + now.minute)

    def with_times(self, **times) -> "Schedule":
        """Change times; if the result would be invalid, return self unchanged."""
        try:
            return replace(self, **times)
        except ValueError:
            return self

    def describe(self) -> str:
        return f"{hhmm(self.morning)} Paper · {hhmm(self.night)} Night"
