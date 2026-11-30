"""macOS backend logic with a fake CoreGraphics, so tests never change the real screen."""

import ctypes
import sys

import pytest

from papertint.filters import load_filters
from papertint.state import PersistentEffects

pytestmark = pytest.mark.skipif(sys.platform != "darwin", reason="macOS only")
FILTERS = {f.id: f for f in load_filters()[0]}


class FakeFn:
    def __init__(self, impl):
        self.impl = impl

    def __call__(self, *a):
        return self.impl(*a)


class FakeCG:
    """CoreGraphics and (when with_ua) UniversalAccess, which the backend loads with CDLL."""

    def __init__(self, effects_path, with_ua=True):
        self.gray = False
        self.calls = []
        self.effects_path = effects_path
        self.marker_when_gray_enabled = None

        def online(maxn, ids, count):
            ids[0], ids[1] = 1, 2
            count._obj.value = 2
            return 0

        def force(on):
            if on:
                self.marker_when_gray_enabled = self.effects_path.exists()
            self.gray = on
            self.calls.append(("gray", on))

        self.CGGetOnlineDisplayList = FakeFn(online)
        self.CGDisplayGammaTableCapacity = FakeFn(lambda d: 1024)
        self.CGSetDisplayTransferByTable = FakeFn(lambda d, n, r, g, b: self.calls.append(("table", d, n, b[n - 1])) or 0)
        self.CGDisplayRestoreColorSyncSettings = FakeFn(lambda: self.calls.append(("restore",)))
        self.CGDisplayForceToGray = FakeFn(force)
        self.CGDisplayUsesForceToGray = FakeFn(lambda: self.gray)
        if with_ua:
            self.UAGrayscaleSetEnabled = FakeFn(lambda on: force(on) or self.calls.append(("ua", on)))
            self.UAGrayscaleIsEnabled = FakeFn(lambda: self.gray)


@pytest.fixture(params=["accessibility", "coregraphics"])
def mac(request, tmp_path, monkeypatch):
    from papertint.backends import macos

    path = tmp_path / "effects.json"
    fake = FakeCG(path, with_ua=request.param == "accessibility")
    monkeypatch.setattr(macos.ctypes, "CDLL", lambda p: fake)
    backend = macos.MacBackend(PersistentEffects(path))
    return backend, fake, path


def test_tint_sets_every_display(mac):
    backend, fake, _ = mac
    backend.apply(FILTERS["paper"])
    tables = [c for c in fake.calls if c[0] == "table"]
    assert [t[1] for t in tables] == [1, 2]
    assert tables[0][2] == 256  # capped table size
    assert tables[0][3] == pytest.approx(FILTERS["paper"].white[2], abs=1e-6)
    assert not fake.gray


def test_grayscale_is_recorded_before_it_is_enabled(mac):
    backend, fake, path = mac
    backend.apply(FILTERS["eink"])
    assert fake.gray is True
    assert fake.marker_when_gray_enabled is True, "crash marker must exist before grayscale turns on"
    assert path.exists()


def test_reset_turns_grayscale_off_and_clears_marker(mac):
    backend, fake, path = mac
    backend.apply(FILTERS["eink"])
    backend.reset()
    assert fake.gray is False and not path.exists()
    assert ("restore",) in fake.calls


def test_recover_after_crash(mac):
    backend, fake, path = mac
    backend.apply(FILTERS["eink"])
    # simulate a crash: new process, grayscale still on, marker still there
    backend.recover()
    assert fake.gray is False and not path.exists()


def test_recover_is_noop_when_clean(mac):
    backend, fake, _ = mac
    backend.recover()
    assert fake.calls == []


def test_switching_from_eink_to_tint_turns_grayscale_off(mac):
    backend, fake, path = mac
    backend.apply(FILTERS["eink"])
    backend.apply(FILTERS["sepia"])
    assert fake.gray is False and not path.exists()


def test_uses_accessibility_grayscale_when_available(tmp_path, monkeypatch):
    from papertint.backends import macos

    fake = FakeCG(tmp_path / "fx.json")
    monkeypatch.setattr(macos.ctypes, "CDLL", lambda p: fake)
    backend = macos.MacBackend(PersistentEffects(tmp_path / "fx.json"))
    assert backend.grayscale_experimental is False
    backend.apply(FILTERS["eink"])
    assert ("ua", True) in fake.calls


def test_leaves_users_own_grayscale_alone(mac):
    backend, fake, path = mac
    fake.gray = True  # the user had grayscale on before PaperTint
    backend.apply(FILTERS["eink"])
    backend.apply(FILTERS["paper"])
    backend.reset()
    assert fake.gray is True and not path.exists()
    assert not [c for c in fake.calls if c[0] in ("gray", "ua")]
