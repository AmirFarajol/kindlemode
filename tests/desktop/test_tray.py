import pytest
from PySide6.QtWidgets import QMessageBox

from kindlemode.app import TrayApp, main


@pytest.fixture
def tray(qapp, fake_backend, monkeypatch):
    t = TrayApp(qapp, fake_backend)
    yield t
    t.break_timer.stop()
    t.keepalive.stop()


def test_first_run_turns_on_default_gently(tray, fake_backend, qtbot):
    tray.start()
    assert tray.controller.active_id == tray.default_id
    assert tray.controller.strength == 0.5  # start softly
    assert tray.filter_actions[tray.default_id].isChecked()


def test_menu_lists_every_filter_with_blue_light_info(tray):
    for f in tray.filters:
        assert "blue light" in tray.filter_actions[f.id].toolTip()


def test_off_resets_screen(tray, fake_backend, qtbot):
    tray.start()
    tray.controller.set_filter("paper", animate=False)
    tray.choose(None)
    qtbot.waitUntil(lambda: fake_backend.resets >= 1, timeout=2000)
    assert tray.off_action.isChecked()


def test_experimental_grayscale_needs_consent(tray, fake_backend, monkeypatch):
    fake_backend.grayscale_experimental = True
    monkeypatch.setattr(tray, "_ask_grayscale_consent", lambda: False)
    tray.choose("eink")
    assert tray.controller.active_id != "eink"


def test_eye_break_reminders_toggle(tray):
    tray.set_breaks(True)
    assert tray.break_timer.isActive() and tray.break_timer.interval() == 20 * 60 * 1000
    tray.set_breaks(False)
    assert not tray.break_timer.isActive()


def test_failure_turns_filter_off_and_warns(tray, fake_backend, monkeypatch):
    shown = []
    monkeypatch.setattr(QMessageBox, "warning", lambda *a: shown.append(a))
    tray._on_failed("boom")
    assert shown and tray.controller.active_id is None


def test_cli_list(capsys):
    assert main(["kindlemode", "--list"]) == 0
    out = capsys.readouterr().out
    assert "paper" in out and "blue" in out
