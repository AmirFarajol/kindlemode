import sys

import pytest

from kindlemode import backends


def test_wayland_is_refused_with_explanation(monkeypatch):
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setenv("XDG_SESSION_TYPE", "wayland")
    b = backends.get_backend()
    assert not b.available
    assert "Wayland" in b.reason
    with pytest.raises(RuntimeError):
        b.apply(None)


def test_unknown_platform(monkeypatch):
    monkeypatch.setattr(sys, "platform", "sunos5")
    assert not backends.get_backend().available


@pytest.mark.skipif(sys.platform != "win32", reason="Windows only")
def test_windows_backend_loads():
    from kindlemode.backends.windows import WindowsBackend

    WindowsBackend()  # Magnification.dll must be present on Windows 8+
