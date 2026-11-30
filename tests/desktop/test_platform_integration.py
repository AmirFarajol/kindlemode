"""Real OS integration tests. They change the screen briefly, so they only run in CI
(or when KINDLEMODE_SCREEN_TESTS=1), never during a normal local test run."""

import os
import sys

import pytest

from kindlemode.filters import load_filters

FILTERS = {f.id: f for f in load_filters()[0]}
enabled = os.environ.get("KINDLEMODE_SCREEN_TESTS") == "1"
pytestmark = pytest.mark.skipif(not enabled, reason="set KINDLEMODE_SCREEN_TESTS=1 to touch the real screen")


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="Linux only")
def test_x11_gamma_apply_and_restore(tmp_path):
    from kindlemode.backends.x11 import X11Backend
    from kindlemode.state import PersistentEffects

    b = X11Backend(PersistentEffects(tmp_path / "fx.json"))
    crtcs = [c for c in b.crtcs() if b.xr.XRRGetCrtcGammaSize(b.dpy, c) >= 2]
    if not crtcs:
        pytest.skip("this X server has no gamma-capable outputs")
    before = b._read(crtcs[0])
    b.apply(FILTERS["sepia"])
    after = b._read(crtcs[0])
    assert after[2][-1] < after[0][-1], "blue top end must be lower than red after a warm filter"
    assert (tmp_path / "fx.json").exists(), "persistent gamma must be recorded for crash recovery"
    b.reset()
    assert b._read(crtcs[0]) == before
    assert not (tmp_path / "fx.json").exists()


@pytest.mark.skipif(sys.platform != "win32", reason="Windows only")
def test_windows_magnification_apply_and_reset():
    from kindlemode.backends.windows import WindowsBackend

    b = WindowsBackend()
    try:
        b.apply(FILTERS["eink"])
    except OSError as exc:  # CI desktops without an interactive session
        pytest.skip(f"Magnification API unavailable here: {exc}")
    b.reset()


@pytest.mark.skipif(sys.platform != "darwin", reason="macOS only")
def test_macos_apply_and_reset(tmp_path):
    from kindlemode.backends.macos import MacBackend
    from kindlemode.state import PersistentEffects

    b = MacBackend(PersistentEffects(tmp_path / "fx.json"))
    b.apply(FILTERS["paper"])
    b.reset()
    assert not b.grayscale_on()
