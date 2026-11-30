from datetime import datetime

import pytest

from papertint.filters import load_filters
from papertint.schedule import MORNING_CHOICES, NIGHT_CHOICES, WARMTH_RAMP, Schedule, hhmm, parse_hhmm

FILTER_IDS = {f.id for f in load_filters()[0]}


@pytest.mark.parametrize(
    "time,expected",
    [("00:00", "night"), ("06:59", "night"), ("07:00", "paper"), ("12:00", "paper"),
     ("20:59", "paper"), ("21:00", "night"), ("23:59", "night")],
)
def test_default_schedule(time, expected):
    assert Schedule().filter_at(parse_hhmm(time)) == expected


def test_default_modes_exist_and_never_need_grayscale_consent():
    s = Schedule()
    gray = {f.id for f in load_filters()[0] if f.grayscale}
    for fid in (s.day_filter, s.night_filter):
        assert fid in FILTER_IDS and fid not in gray


def test_invalid_order_rejected_and_with_times_ignores_it():
    with pytest.raises(ValueError):
        Schedule(morning=22 * 60, night=21 * 60)
    s = Schedule()
    assert s.with_times(morning=23 * 60) is s
    assert s.with_times(night=19 * 60).night == 19 * 60


def test_every_menu_combination_is_valid():
    for m in MORNING_CHOICES:
        for n in NIGHT_CHOICES:
            Schedule(morning=m, night=n)


def test_filter_now_and_helpers():
    assert Schedule().filter_now(datetime(2026, 1, 1, 21, 15)) == "night"
    assert hhmm(parse_hhmm("09:05")) == "09:05"
    with pytest.raises(ValueError):
        parse_hhmm("24:00")
    assert Schedule().describe() == "07:00 Paper · 21:00 Night"


def test_e_ink_warmth_schedule():
    s = Schedule()  # Night from 21:00, so warming runs 19:00 → 21:00
    assert s.warmth_at(12 * 60) == 0.0  # cool by day
    assert s.warmth_at(21 * 60 - WARMTH_RAMP) == 0.0  # warming starts two hours before Night...
    assert s.warmth_at(20 * 60) == pytest.approx(0.5)  # ...gradually
    assert s.warmth_at(21 * 60) == 1.0  # fully warm from the Night time
    assert s.warmth_at(3 * 60) == 1.0  # and until the morning


def test_warmth_never_jumps_by_more_than_a_tiny_step_per_minute():
    for night in NIGHT_CHOICES:
        s = Schedule(night=night)
        values = [s.warmth_at(m) for m in range(24 * 60)]
        steps = sorted(abs(b - a) for a, b in zip(values, values[1:]))
        # The only bigger change is the morning, when it cools back to daylight (faded on screen).
        assert steps[-2] <= 0.01
