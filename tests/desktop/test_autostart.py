import plistlib

import pytest

from kindlemode.autostart import LABEL, RUN_VALUE, Autostart, desktop_exec, windows_command

APP = "/Applications/KindleMode.app/Contents/MacOS/KindleMode"


def test_macos_launch_agent_round_trip(tmp_path):
    a = Autostart("darwin", tmp_path, [APP])
    assert not a.is_enabled()
    a.enable()
    assert a.is_enabled()
    data = plistlib.loads(a.path.read_bytes())
    assert data["Label"] == LABEL and data["ProgramArguments"] == [APP] and data["RunAtLoad"] is True
    assert a.path.parent.name == "LaunchAgents"
    a.disable()
    assert not a.is_enabled()


def test_macos_plist_escapes_odd_paths(tmp_path):
    weird = "/Users/a&b/<x>/Kindle Mode.app/Contents/MacOS/KindleMode"
    a = Autostart("darwin", tmp_path, [weird])
    a.enable()
    assert plistlib.loads(a.path.read_bytes())["ProgramArguments"] == [weird]


def test_linux_desktop_entry(tmp_path, monkeypatch):
    monkeypatch.delenv("XDG_CONFIG_HOME", raising=False)
    a = Autostart("linux", tmp_path, ["/opt/Kindle Mode/KindleMode"])
    a.enable()
    text = a.path.read_text()
    assert a.path == tmp_path / ".config" / "autostart" / "kindlemode.desktop"
    assert 'Exec="/opt/Kindle Mode/KindleMode"' in text
    assert "Terminal=false" in text
    a.disable()
    assert not a.path.exists()


def test_linux_respects_xdg_config_home(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "cfg"))
    assert Autostart("linux", tmp_path, ["x"]).path == tmp_path / "cfg" / "autostart" / "kindlemode.desktop"


@pytest.mark.parametrize(
    "args,expected",
    [
        (["/usr/bin/kindlemode"], "/usr/bin/kindlemode"),
        (["/p/python", "-m", "kindlemode"], "/p/python -m kindlemode"),
        (['/a b/$x"`\\'], '"/a b/\\$x\\"\\`\\\\"'),
        (["/a/100%"], "/a/100%%"),
    ],
)
def test_desktop_exec_quoting(args, expected):
    assert desktop_exec(args) == expected


class FakeKey:
    def __init__(self, store):
        self.store = store

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class FakeWinreg:
    HKEY_CURRENT_USER = "HKCU"
    KEY_SET_VALUE = 2
    REG_SZ = 1

    def __init__(self):
        self.values = {}

    def CreateKey(self, root, path):
        return FakeKey(self.values)

    def OpenKey(self, root, path, *a):
        return FakeKey(self.values)

    def SetValueEx(self, key, name, _, kind, value):
        self.values[name] = value

    def QueryValueEx(self, key, name):
        if name not in self.values:
            raise FileNotFoundError(name)
        return self.values[name], 1

    def DeleteValue(self, key, name):
        if name not in self.values:
            raise FileNotFoundError(name)
        del self.values[name]


def test_windows_run_key_round_trip(tmp_path):
    reg = FakeWinreg()
    a = Autostart("win32", tmp_path, [r"C:\Program Files\KindleMode\KindleMode.exe"], registry=reg)
    assert not a.is_enabled()
    a.enable()
    assert reg.values[RUN_VALUE] == r'"C:\Program Files\KindleMode\KindleMode.exe"'
    assert a.is_enabled()
    a.disable()
    a.disable()  # second disable is harmless
    assert not a.is_enabled()


def test_windows_command_quotes_spaces_only():
    assert windows_command([r"C:\a\pythonw.exe", "-m", "kindlemode"]) == r"C:\a\pythonw.exe -m kindlemode"
