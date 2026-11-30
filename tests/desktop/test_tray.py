import pytest
from PySide6.QtWidgets import QMessageBox

from papertint.app import TrayApp, main


@pytest.fixture
def tray(qapp, fake_backend, monkeypatch):
    t = TrayApp(qapp, fake_backend)
    yield t
    t.break_timer.stop()
    t.keepalive.stop()
    t.schedule_timer.stop()
    t.warmth_timer.stop()


def test_first_run_turns_on_default_gently(tray, fake_backend, qtbot):
    tray.start()
    assert tray.controller.active_id == tray.default_id
    assert tray.controller.strength == 0.75  # strong enough to see the difference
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
    assert main(["papertint", "--list"]) == 0
    out = capsys.readouterr().out
    assert "paper" in out and "blue" in out


# --- automatic schedule -------------------------------------------------------
from datetime import datetime  # noqa: E402

import papertint.schedule as schedule_mod  # noqa: E402


def freeze_time(monkeypatch, hour, minute=0):
    class Fixed(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(2026, 11, 30, hour, minute)

    monkeypatch.setattr(schedule_mod, "datetime", Fixed)


def test_automatic_picks_mode_for_time_of_day(tray, monkeypatch):
    freeze_time(monkeypatch, 12)
    tray.set_auto(True)
    assert tray.controller.active_id == "paper"
    assert tray.schedule_timer.isActive()
    assert "(automatic)" in tray.status_action.text()
    freeze_time(monkeypatch, 22)
    tray._apply_schedule()
    assert tray.controller.active_id == "night"


def test_choosing_by_hand_turns_automatic_off(tray, monkeypatch):
    freeze_time(monkeypatch, 12)
    tray.set_auto(True)
    tray.choose("eink")
    assert not tray.auto and not tray.schedule_timer.isActive()
    assert tray.controller.active_id == "eink"
    assert not tray.auto_action.isChecked()


def test_schedule_time_changes_apply_and_persist(tray, monkeypatch):
    freeze_time(monkeypatch, 19, 30)
    tray.set_auto(True)
    assert tray.controller.active_id == "paper"
    tray.set_schedule_time("night", 19 * 60)
    assert tray.controller.active_id == "night"
    assert int(tray.settings.value("schedule/night")) == 19 * 60
    assert tray.time_actions["night"][19 * 60].isChecked()


def test_schedule_survives_restart(qapp, fake_backend, monkeypatch, tray):
    freeze_time(monkeypatch, 22, 30)
    tray.set_schedule_time("night", 23 * 60)
    tray.set_auto(True)
    again = TrayApp(qapp, fake_backend, settings=tray.settings)
    again.start()
    assert again.auto and again.schedule.night == 23 * 60
    assert again.controller.active_id == "paper"
    again.schedule_timer.stop()
    again.warmth_timer.stop()
    again.keepalive.stop()


def test_corrupt_schedule_settings_fall_back_to_defaults(qapp, fake_backend, tray):
    tray.settings.setValue("schedule/morning", "banana")
    tray.settings.setValue("schedule/night", "60")  # earlier than morning: invalid
    again = TrayApp(qapp, fake_backend, settings=tray.settings)
    assert again.schedule == schedule_mod.Schedule()
    again.keepalive.stop()


@pytest.mark.parametrize("old,new", [("sepia", "paper"), ("evening", "night"), ("candle", "night")])
def test_modes_from_older_versions_carry_over(tray, old, new):
    tray.settings.setValue("filter", old)
    tray.start()
    assert tray.controller.active_id == new


def test_only_three_simple_modes():
    from papertint.filters import load_filters

    assert [f.id for f in load_filters()[0]] == ["paper", "eink", "night"]


# --- tray click toggle ----------------------------------------------------------
def test_toggle_off_and_back_on(tray):
    tray.choose("eink")
    tray.toggle()
    assert tray.controller.active_id is None
    tray.toggle()
    assert tray.controller.active_id == "eink"


def test_toggle_resumes_automatic(tray, monkeypatch):
    freeze_time(monkeypatch, 22)
    tray.set_auto(True)
    tray.toggle()
    assert tray.controller.active_id is None and not tray.auto
    tray.toggle()
    assert tray.auto and tray.controller.active_id == "night"


# --- open at login --------------------------------------------------------------
def test_open_at_login_menu(tray):
    tray.start()
    assert not tray.login_action.isChecked()
    tray.set_open_at_login(True)
    assert tray.login_action.isChecked() and tray.autostart.is_enabled()
    assert tray.autostart.path.is_file()
    tray.set_open_at_login(False)
    assert not tray.login_action.isChecked() and not tray.autostart.is_enabled()


def test_open_at_login_failure_is_reported(tray, monkeypatch):
    shown = []
    monkeypatch.setattr(QMessageBox, "warning", lambda *a: shown.append(a))

    def boom():
        raise OSError("read-only")

    monkeypatch.setattr(tray.autostart, "enable", boom)
    tray.set_open_at_login(True)
    assert shown and not tray.login_action.isChecked()


def test_eink_warm_light_follows_the_menu(tray, fake_backend, qtbot):
    tray.start()
    tray.controller.set_strength(1.0, animate=False)
    tray.choose("eink")
    tray.set_warmth(1.0)
    qtbot.waitUntil(lambda: fake_backend.applied[-1].white[2] < 0.7, timeout=3000)
    assert tray.warmth_actions[1.0].isChecked() and not tray.warmth_timer.isActive()
    assert "warm light 100%" in tray.status_action.text()
    tray.set_warmth(0.0)
    qtbot.waitUntil(lambda: fake_backend.applied[-1].white[2] > 0.8, timeout=3000)


def test_eink_warmth_is_automatic_by_default(tray, monkeypatch):
    monkeypatch.setattr(type(tray.schedule), "warmth_now", lambda self, now=None: 0.5)
    tray.start()
    assert tray.warmth_auto_action.isChecked() and tray.warmth_timer.isActive()


def test_old_warm_eink_setting_is_migrated(tray):
    tray.settings.setValue("filter", "eink-warm")
    tray.start()
    assert tray.controller.active_id == "eink"
    assert tray.controller.warmth == 1.0


def test_warm_light_menu_is_only_active_in_e_ink(tray):
    tray.choose("paper")
    assert not tray.warmth_menu.isEnabled()
    tray.choose("eink")
    assert tray.warmth_menu.isEnabled()
