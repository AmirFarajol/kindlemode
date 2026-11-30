import pytest

from kindlemode.controller import FADE_STEPS, ScreenController
from kindlemode.filters import load_filters

FILTERS, DEFAULT = load_filters()


def make(backend, qtbot=None):
    return ScreenController(backend, FILTERS)


def test_instant_apply_and_off(fake_backend, qtbot):
    c = make(fake_backend)
    c.set_strength(1.0, animate=False)
    c.set_filter("paper", animate=False)
    assert fake_backend.applied[-1].white == pytest.approx(c.filters["paper"].white)
    c.set_filter(None, animate=False)
    assert fake_backend.resets == 1 and c.active_id is None


def test_fade_is_gradual_and_ends_on_target(fake_backend, qtbot):
    c = make(fake_backend)
    c.set_strength(1.0, animate=False)
    with qtbot.waitSignal(c.changed, timeout=3000):
        c.set_filter("candle")
    blues = [f.white[2] for f in fake_backend.applied]
    assert len(blues) == FADE_STEPS  # several small steps, not one jump
    assert all(a >= b for a, b in zip(blues, blues[1:]))
    assert fake_backend.applied[-1].white == pytest.approx(c.filters["candle"].white)


def test_grayscale_switches_only_at_end_of_fade(fake_backend, qtbot):
    c = make(fake_backend)
    with qtbot.waitSignal(c.changed, timeout=3000):
        c.set_filter("eink")
    assert [f.grayscale for f in fake_backend.applied[:-1]] == [False] * (FADE_STEPS - 1)
    assert fake_backend.applied[-1].grayscale is True


def test_strength_is_clamped(fake_backend, qtbot):
    c = make(fake_backend)
    c.set_strength(0, animate=False)
    assert c.strength == 0.1
    c.set_strength(9, animate=False)
    assert c.strength == 1.0


def test_backend_failure_is_reported_not_raised(qtbot):
    from conftest import FakeBackend

    c = make(FakeBackend(fail=True))
    with qtbot.waitSignal(c.failed, timeout=1000) as blocker:
        c.set_filter("paper", animate=False)
    assert "display went away" in blocker.args[0]


def test_unknown_filter_rejected(fake_backend, qtbot):
    with pytest.raises(KeyError):
        make(fake_backend).set_filter("rainbow")


def test_reapply_resends_current(fake_backend, qtbot):
    c = make(fake_backend)
    c.set_filter("sepia", animate=False)
    n = len(fake_backend.applied)
    c.reapply()
    assert len(fake_backend.applied) == n + 1
