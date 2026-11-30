from datetime import datetime

import pytest

from papertint.filters import load_filters
from papertint.schedule import EVENING_CHOICES, MORNING_CHOICES, NIGHT_CHOICES, Schedule, hhmm, parse_hhmm

FILTER_IDS = {f.id for f in load_filters()[0]}


@pytest.mark.parametrize(
    "time,expected",
    [("00:00", "candle"), ("03:30", "candle"), ("06:59", "candle"), ("07:00", "paper"), ("12:00", "paper"),
     ("18:59", "paper"), ("19:00", "evening"), ("21:59", "evening"), ("22:00", "candle"), ("23:59", "candle")],
)
def test_default_schedule(time, expected):
    assert Schedule().filter_at(parse_hhmm(time)) == expected


def test_without_night_evening_runs_until_morning():
    s = Schedule(night=None)
    assert s.filter_at(parse_hhmm("02:00")) == "evening"
    assert s.filter_at(parse_hhmm("23:30")) == "evening"
    assert s.filter_at(parse_hhmm("08:00")) == "paper"


def test_default_filters_exist_and_never_need_grayscale_consent():
    s = Schedule()
    gray = {f.id for f in load_filters()[0] if f.grayscale}
    for fid in (s.day_filter, s.evening_filter, s.night_filter):
        assert fid in FILTER_IDS and fid not in gray


def test_invalid_orders_rejected():
    with pytest.raises(ValueError):
        Schedule(morning=20 * 60, evening=19 * 60)
    with pytest.raises(ValueError):
        Schedule(evening=22 * 60, night=21 * 60)


def test_with_times_ignores_invalid_change():
    s = Schedule()
    assert s.with_times(evening=23 * 60) is s
    assert s.with_times(evening=18 * 60).evening == 18 * 60


def test_every_menu_combination_is_valid():
    for m in MORNING_CHOICES:
        for e in EVENING_CHOICES:
            for n in NIGHT_CHOICES:
                Schedule(morning=m, evening=e, night=n)


def test_filter_now_and_helpers():
    assert Schedule().filter_now(datetime(2026, 1, 1, 20, 15)) == "evening"
    assert hhmm(parse_hhmm("09:05")) == "09:05"
    with pytest.raises(ValueError):
        parse_hhmm("24:00")
    assert Schedule().describe() == "07:00 Paper · 19:00 Evening · 22:00 Candlelight"


def test_e_ink_warmth_schedule():
    s = Schedule()
    assert s.warmth_at(12 * 60) == 0.0  # cool by day
    assert s.warmth_at(19 * 60) == 0.0  # warming starts at the evening time...
    assert s.warmth_at(19 * 60 + 30) == 0.25  # ...gradually, never a sudden jump
    assert s.warmth_at(20 * 60) == 0.5  # warmer from the evening
    assert s.warmth_at(22 * 60 + 30) == 0.75
    assert s.warmth_at(23 * 60) == 1.0  # amber at night
    assert s.warmth_at(3 * 60) == 1.0  # still night before the morning
    assert Schedule(night=None).warmth_at(23 * 60) == 0.75


def test_warmth_never_jumps_by_more_than_a_tiny_step_per_minute():
    s = Schedule()
    values = [s.warmth_at(m) for m in range(24 * 60)]
    steps = [abs(b - a) for a, b in zip(values, values[1:])]
    # The only bigger change is the morning, when it cools back to daylight (faded on screen).
    assert sorted(steps)[-2] <= 0.01
