import pytest

from papertint.backends.base import ScreenBackend


class FakeBackend(ScreenBackend):
    name = "fake"
    supports_grayscale = True

    def __init__(self, fail: bool = False):
        self.applied = []
        self.resets = 0
        self.fail = fail

    def apply(self, f):
        if self.fail:
            raise OSError("display went away")
        self.applied.append(f)

    def reset(self):
        self.resets += 1


@pytest.fixture
def fake_backend():
    return FakeBackend()


@pytest.fixture(autouse=True)
def isolated_settings(tmp_path, monkeypatch):
    """Keep tests away from the real user's settings and state files."""
    monkeypatch.setattr("papertint.state.state_dir", lambda: tmp_path / "state")
    monkeypatch.setattr("papertint.app.state_dir", lambda: tmp_path / "state")


@pytest.fixture(autouse=True)
def no_real_settings(tmp_path, monkeypatch):
    """Fail loudly if any test would write outside tmp_path."""
    import papertint.app as app_mod
    from papertint import state

    monkeypatch.setattr(state, "state_dir", lambda: tmp_path / "state")
    monkeypatch.setattr(app_mod, "state_dir", lambda: tmp_path / "state")


@pytest.fixture(autouse=True)
def no_real_autostart(tmp_path, monkeypatch):
    """Open-at-login in tests writes under tmp_path, never the real LaunchAgents/registry/autostart."""
    import sys

    import papertint.app as app_mod
    from papertint.autostart import Autostart

    platform = "darwin" if sys.platform == "win32" else sys.platform  # file-based on every test OS
    monkeypatch.setattr(app_mod, "Autostart", lambda: Autostart(platform, tmp_path / "home", ["/x/PaperTint"]))
