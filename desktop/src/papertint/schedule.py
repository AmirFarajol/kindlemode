"""Automatic filter by time of day: Paper in the day, Evening after sunset, Candlelight at night."""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime

MORNING_CHOICES = [5 * 60, 6 * 60, 7 * 60, 8 * 60, 9 * 60]
EVENING_CHOICES = [16 * 60, 17 * 60, 18 * 60, 19 * 60, 20 * 60]
NIGHT_CHOICES = [21 * 60, 22 * 60, 23 * 60, None]  # None = no night period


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
    evening: int = 19 * 60
    night: int | None = 22 * 60
    day_filter: str = "paper"
    evening_filter: str = "evening"
    night_filter: str = "candle"

    def __post_init__(self) -> None:
        if not self.morning < self.evening:
            raise ValueError("morning must start before evening")
        if self.night is not None and not self.evening < self.night:
            raise ValueError("night must start after evening")

    def periods(self) -> list[tuple[int, str]]:
        p = [(self.morning, self.day_filter), (self.evening, self.evening_filter)]
        if self.night is not None:
            p.append((self.night, self.night_filter))
        return p

    def filter_at(self, minute_of_day: int) -> str:
        periods = self.periods()
        current = periods[-1][1]  # before the morning start, it's still last night's period
        for start, filter_id in periods:
            if minute_of_day >= start:
                current = filter_id
        return current

    def filter_now(self, now: datetime | None = None) -> str:
        now = now or datetime.now()
        return self.filter_at(now.hour * 60 + now.minute)

    def warmth_at(self, minute_of_day: int) -> float:
        """E-ink front-light warmth, like an e-reader's scheduled warmth: none by day,
        warmer from the evening, fully warm at night."""
        if self.morning <= minute_of_day < self.evening:
            return 0.0
        if self.night is not None and self.evening <= minute_of_day < self.night:
            return 0.5
        if self.night is None and minute_of_day >= self.evening:
            return 0.75
        return 1.0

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
        parts = [f"{hhmm(self.morning)} Paper", f"{hhmm(self.evening)} Evening"]
        if self.night is not None:
            parts.append(f"{hhmm(self.night)} Candlelight")
        return " · ".join(parts)
