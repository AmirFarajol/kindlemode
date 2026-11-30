"""Real OS integration tests. They change the screen briefly, so they only run in CI
(or when PAPERTINT_SCREEN_TESTS=1), never during a normal local test run."""

import os
import sys

import pytest

from papertint.filters import load_filters

FILTERS = {f.id: f for f in load_filters()[0]}
enabled = os.environ.get("PAPERTINT_SCREEN_TESTS") == "1"
pytestmark = pytest.mark.skipif(not enabled, reason="set PAPERTINT_SCREEN_TESTS=1 to touch the real screen")


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="Linux only")
def test_x11_gamma_apply_and_restore(tmp_path):
    from papertint.backends.x11 import X11Backend
    from papertint.state import PersistentEffects

    b = X11Backend(PersistentEffects(tmp_path / "fx.json"))
    crtcs = [c for c in b.crtcs() if b.xr.XRRGetCrtcGammaSize(b.dpy, c) >= 2]
    if not crtcs:
        pytest.skip("this X server has no gamma-capable outputs")
    before = b._read(crtcs[0])
    b.apply(FILTERS["paper"])
    after = b._read(crtcs[0])
    assert after[2][-1] < after[0][-1], "blue top end must be lower than red after a warm filter"
    assert (tmp_path / "fx.json").exists(), "persistent gamma must be recorded for crash recovery"
    b.reset()
    assert b._read(crtcs[0]) == before
    assert not (tmp_path / "fx.json").exists()


@pytest.mark.skipif(sys.platform != "win32", reason="Windows only")
def test_windows_magnification_apply_and_reset():
    from papertint.backends.windows import WindowsBackend

    b = WindowsBackend()
    try:
        b.apply(FILTERS["eink"])
    except OSError as exc:  # CI desktops without an interactive session
        pytest.skip(f"Magnification API unavailable here: {exc}")
    b.reset()


@pytest.mark.skipif(sys.platform != "darwin", reason="macOS only")
def test_macos_apply_and_reset(tmp_path):
    from papertint.backends.macos import MacBackend
    from papertint.state import PersistentEffects

    b = MacBackend(PersistentEffects(tmp_path / "fx.json"))
    was_gray = b.grayscale_on()  # e.g. PaperTint itself is running in E-ink
    b.apply(FILTERS["paper"])
    b.reset()
    # Never touches grayscale it didn't turn on itself.
    assert b.grayscale_on() == was_gray
