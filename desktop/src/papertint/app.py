"""PaperTint menu-bar / system-tray app."""

from __future__ import annotations

import argparse
import signal
import sys

from PySide6.QtCore import QLockFile, QPointF, QSettings, Qt, QTimer
from PySide6.QtGui import QAction, QActionGroup, QGuiApplication, QIcon, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import QApplication, QMenu, QMessageBox, QSystemTrayIcon

from papertint import __version__
from papertint.autostart import Autostart
from papertint.backends import get_backend
from papertint.backends.base import ScreenBackend
from papertint.controller import ScreenController
from papertint.filters import blue_reduction, load_filters
from papertint.schedule import MORNING_CHOICES, NIGHT_CHOICES, Schedule, hhmm
from papertint.state import state_dir
from papertint.texture import PaperTexture

SCHEDULE_CHECK_MS = 60_000
STRENGTHS = [(0.25, "Light (25%)"), (0.5, "Medium (50%)"), (0.75, "Strong (75%)"), (1.0, "Full (100%)")]
WARMTHS = [(0.0, "Off (cool white)"), (0.33, "Low"), (0.66, "Medium"), (1.0, "High (amber)")]
BREAK_MINUTES = 20
BREAK_MESSAGE = "Look at something about 6 metres (20 feet) away for 20 seconds, and blink a few times."


def tray_icon() -> QIcon:
    """Monochrome open-book glyph. On macOS it's a template image, so it follows light/dark menu bars."""
    pm = QPixmap(44, 44)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setPen(QPen(Qt.GlobalColor.black, 3.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
    for side in (-1, 1):
        path = QPainterPath(QPointF(22, 13))
        path.cubicTo(22 + side * 5, 10, 22 + side * 12, 10, 22 + side * 17, 11)
        path.lineTo(22 + side * 17, 33)
        path.cubicTo(22 + side * 12, 32, 22 + side * 5, 32, 22, 35)
        p.drawPath(path)
    p.drawLine(QPointF(22, 13), QPointF(22, 35))
    p.end()
    icon = QIcon(pm)
    icon.setIsMask(True)
    return icon


class TrayApp:
    def __init__(
        self,
        app: QApplication,
        backend: ScreenBackend,
        settings: QSettings | None = None,
        autostart: Autostart | None = None,
    ) -> None:
        self.app = app
        self.backend = backend
        self.autostart = autostart or Autostart()
        # A plain .ini next to the crash-state file: same place on every OS, easy to remove.
        self.settings = settings or QSettings(str(state_dir() / "settings.ini"), QSettings.Format.IniFormat)
        filters, default_id = load_filters()
        self.filters = filters
        self.default_id = default_id
        self.controller = ScreenController(backend, filters)
        self.controller.failed.connect(self._on_failed)
        self.texture = PaperTexture()
        self.texture.set_enabled(self.settings.value("texture", True, type=bool))
        self.controller.shown.connect(lambda f: self.texture.set_amount(f.texture, page_light=f.levels < 2))
        self.schedule = self._load_schedule()
        self.auto = False
        self._last_filter: str | None = None  # remembered by the tray-click toggle
        self._resume_auto = False

        self.tray = QSystemTrayIcon(tray_icon())
        self.tray.setToolTip("PaperTint")
        self.menu = QMenu()
        self._build_menu()
        self.tray.setContextMenu(self.menu)
        if sys.platform != "darwin":
            # Windows/Linux: left-click the tray icon to switch the filter off and on again.
            # (On macOS a click opens the menu, as menu-bar users expect.)
            self.tray.activated.connect(self._on_tray_activated)

        self.schedule_timer = QTimer(interval=SCHEDULE_CHECK_MS)
        self.schedule_timer.timeout.connect(self._apply_schedule)

        self.warmth_timer = QTimer(interval=SCHEDULE_CHECK_MS)
        self.warmth_timer.timeout.connect(lambda: self._apply_warmth())

        self.break_timer = QTimer(interval=BREAK_MINUTES * 60 * 1000)
        self.break_timer.timeout.connect(self._eye_break)
        # Displays reset their colours on plug-in, wake, resolution change: re-send ours.
        self.keepalive = QTimer(interval=30_000)
        self.keepalive.timeout.connect(self.controller.reapply)
        self.keepalive.start()
        for sig in (QGuiApplication.instance().screenAdded, QGuiApplication.instance().screenRemoved):
            sig.connect(lambda *_: QTimer.singleShot(1000, self.controller.reapply))

    # --- menu -------------------------------------------------------------
    def _build_menu(self) -> None:
        m = self.menu
        status = m.addAction("PaperTint")
        status.setEnabled(False)
        self.status_action = status
        m.addSeparator()

        self.auto_action = QAction("Automatic (by time of day)", m, checkable=True)
        self.auto_action.setToolTip("Paper in the day, Night from the evening.")
        self.auto_action.triggered.connect(self.set_auto)
        m.addAction(self.auto_action)
        self._build_schedule_menu(m.addMenu("Schedule"))
        m.addSeparator()

        self.filter_group = QActionGroup(m)
        self.off_action = self._radio(m, self.filter_group, "Off", lambda: self.choose(None))
        self.filter_actions = {}
        for f in self.filters:
            label = f.name
            if f.grayscale and not self.backend.supports_grayscale:
                label += " (tint only here)"
            elif f.grayscale and self.backend.grayscale_experimental:
                label += " (experimental)"
            a = self._radio(m, self.filter_group, label, lambda _=False, fid=f.id: self.choose(fid))
            a.setToolTip(f"{f.description} Cuts blue light by {round(blue_reduction(f) * 100)}%.")
            a.setStatusTip(f.description)
            self.filter_actions[f.id] = a
        m.setToolTipsVisible(True)

        self.warmth_menu = m.addMenu("E-ink warm light")
        self._build_warmth_menu(self.warmth_menu)
        strength_menu = m.addMenu("Strength")
        self.strength_group = QActionGroup(strength_menu)
        self.strength_actions = {}
        for value, label in STRENGTHS:
            self.strength_actions[value] = self._radio(
                strength_menu, self.strength_group, label, lambda _=False, v=value: self.set_strength(v)
            )

        self.texture_action = QAction("Paper texture", m, checkable=True)
        self.texture_action.setToolTip("A fine, matte paper grain over the screen. Hidden from screenshots.")
        self.texture_action.setChecked(self.texture.enabled)
        self.texture_action.setVisible(self.texture.supported)
        self.texture_action.toggled.connect(self.set_texture)
        m.addAction(self.texture_action)

        m.addSeparator()
        self.break_action = QAction("20-20-20 eye-break reminders", m, checkable=True)
        self.break_action.setToolTip(f"Every {BREAK_MINUTES} minutes, a gentle reminder to rest your eyes.")
        self.break_action.toggled.connect(self.set_breaks)
        m.addAction(self.break_action)
        self.login_action = QAction("Open at login", m, checkable=True)
        self.login_action.setEnabled(self.autostart.supported)
        self.login_action.triggered.connect(self.set_open_at_login)
        m.addAction(self.login_action)
        m.addSeparator()
        m.addAction("About PaperTint", self.about)
        m.addAction("Quit PaperTint", self.app.quit)

    def _build_warmth_menu(self, menu: QMenu) -> None:
        menu.setToolTipsVisible(True)
        group = QActionGroup(menu)
        self.warmth_auto_action = self._radio(menu, group, "Automatic (warmer in the evening)", lambda: self.set_warmth("auto"))
        self.warmth_auto_action.setToolTip(
            "Like an e-reader's scheduled warmth: cool by day, warming gradually over the two hours before Night."
        )
        menu.addSeparator()
        self.warmth_actions = {}
        for value, label in WARMTHS:
            self.warmth_actions[value] = self._radio(menu, group, label, lambda _=False, v=value: self.set_warmth(v))

    def _build_schedule_menu(self, menu: QMenu) -> None:
        self.schedule_summary = menu.addAction("")
        self.schedule_summary.setEnabled(False)
        menu.addSeparator()
        self.time_actions: dict[str, dict] = {}
        for key, title, choices in (
            ("morning", "Paper from", MORNING_CHOICES),
            ("night", "Night from", NIGHT_CHOICES),
        ):
            sub = menu.addMenu(title)
            group = QActionGroup(sub)
            self.time_actions[key] = {}
            for value in choices:
                label = hhmm(value)
                self.time_actions[key][value] = self._radio(
                    sub, group, label, lambda _=False, k=key, v=value: self.set_schedule_time(k, v)
                )

    @staticmethod
    def _radio(menu: QMenu, group: QActionGroup, text: str, slot) -> QAction:
        a = QAction(text, menu, checkable=True)
        a.triggered.connect(slot)
        group.addAction(a)
        menu.addAction(a)
        return a

    # --- actions ----------------------------------------------------------
    def choose(self, filter_id: str | None) -> None:
        if filter_id and self._needs_grayscale_consent(filter_id) and not self._ask_grayscale_consent():
            self._sync_checks()
            return
        if self.auto:  # picking a filter by hand takes over from the schedule
            self._set_auto_flag(False)
        self.controller.set_filter(filter_id)
        self.settings.setValue("filter", filter_id or "off")
        self._sync_checks()

    # --- E-ink front-light warmth --------------------------------------------
    def _warmth_setting(self) -> str | float:
        value = self.settings.value("einkWarmth", "auto")
        if value == "auto":
            return "auto"
        try:
            return min(1.0, max(0.0, float(value)))
        except (TypeError, ValueError):
            return "auto"

    def set_warmth(self, value: str | float) -> None:
        self.settings.setValue("einkWarmth", value)
        self._apply_warmth()
        self._sync_checks()

    def _apply_warmth(self, animate: bool = True) -> None:
        value = self._warmth_setting()
        if value == "auto":
            self.warmth_timer.start()
            self.controller.set_warmth(self.schedule.warmth_now(), animate=animate)
        else:
            self.warmth_timer.stop()
            self.controller.set_warmth(float(value), animate=animate)

    def set_strength(self, value: float) -> None:
        self.controller.set_strength(value)
        self.settings.setValue("strength", value)
        self._sync_checks()

    # --- automatic schedule -------------------------------------------------
    def _load_schedule(self) -> Schedule:
        def minutes(key: str, default):
            value = self.settings.value(f"schedule/{key}", default)
            if value in (None, "", "none", "None"):
                return None
            try:
                return int(value)
            except (TypeError, ValueError):
                return default

        base = Schedule()
        # 0.1.x's "Candlelight from" time (schedule/night) carries over as "Night from".
        return base.with_times(
            morning=minutes("morning", base.morning) or base.morning,
            night=minutes("night", base.night) or base.night,
        )

    def _set_auto_flag(self, on: bool) -> None:
        self.auto = on
        self.settings.setValue("auto", on)
        if on:
            self.schedule_timer.start()
        else:
            self.schedule_timer.stop()

    def set_auto(self, on: bool) -> None:
        self._set_auto_flag(on)
        if on:
            self._apply_schedule()
        self._sync_checks()

    def _apply_schedule(self) -> None:
        if not self.auto:
            return
        target = self.schedule.filter_now()
        if target != self.controller.active_id:
            self.controller.set_filter(target)
            self.settings.setValue("filter", target)
            self._sync_checks()

    def set_schedule_time(self, key: str, value: int) -> None:
        self.schedule = self.schedule.with_times(**{key: value})
        self._apply_warmth()
        self.settings.setValue(f"schedule/{key}", getattr(self.schedule, key))
        self._apply_schedule()
        self._sync_checks()

    # --- tray click toggle --------------------------------------------------
    def _on_tray_activated(self, reason) -> None:
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.toggle()

    def toggle(self) -> None:
        if self.controller.active_id is not None:
            self._last_filter = self.controller.active_id
            self._resume_auto = self.auto
            self.choose(None)
        elif self._resume_auto:
            self.set_auto(True)
        else:
            self.choose(self._last_filter or self.default_id)

    # --- open at login ------------------------------------------------------
    def set_open_at_login(self, on: bool) -> None:
        try:
            self.autostart.enable() if on else self.autostart.disable()
        except OSError as exc:
            QMessageBox.warning(None, "PaperTint", f"Couldn't change Open at login.\n\n{exc}")
        self.login_action.setChecked(self.autostart.is_enabled())

    def set_breaks(self, on: bool) -> None:
        self.settings.setValue("breaks", on)
        if on:
            self.break_timer.start()
        else:
            self.break_timer.stop()

    def _eye_break(self) -> None:
        self.tray.showMessage("Time for an eye break", BREAK_MESSAGE, QSystemTrayIcon.MessageIcon.Information, 15_000)

    def _needs_grayscale_consent(self, filter_id: str) -> bool:
        f = self.controller.filters[filter_id]
        return (
            f.grayscale
            and self.backend.grayscale_experimental
            and not self.settings.value("grayscaleConsent", False, type=bool)
        )

    def _ask_grayscale_consent(self) -> bool:
        box = QMessageBox(
            QMessageBox.Icon.Information,
            "Experimental grayscale",
            "E-ink mode makes your whole screen grey using a macOS feature that Apple doesn't document.\n\n"
            "PaperTint turns it off when you quit or choose another mode. If PaperTint is force-quit, "
            "the screen can stay grey until you open PaperTint again — it fixes it on launch.",
        )
        box.addButton("Turn on E-ink", QMessageBox.ButtonRole.AcceptRole)
        cancel = box.addButton("Cancel", QMessageBox.ButtonRole.RejectRole)
        box.exec()
        ok = box.clickedButton() is not cancel
        if ok:
            self.settings.setValue("grayscaleConsent", True)
        return ok

    def _sync_checks(self) -> None:
        fid = self.controller.active_id
        (self.filter_actions.get(fid) if fid else self.off_action).setChecked(True)
        nearest = min(self.strength_actions, key=lambda v: abs(v - self.controller.strength))
        self.strength_actions[nearest].setChecked(True)
        self.warmth_menu.setEnabled(bool(fid and self.controller.filters[fid].has_warmth))
        warmth = self._warmth_setting()
        if warmth == "auto":
            self.warmth_auto_action.setChecked(True)
        else:
            self.warmth_actions[min(self.warmth_actions, key=lambda v: abs(v - warmth))].setChecked(True)
        name = self.controller.filters[fid].name if fid else "Off"
        if fid and self.controller.filters[fid].has_warmth and self.controller.warmth > 0:
            name += f", warm light {round(self.controller.warmth * 100)}%"
        if self.auto:
            name += " (automatic)"
        self.status_action.setText(f"PaperTint — {name}")
        self.tray.setToolTip(f"PaperTint — {name}")
        self.auto_action.setChecked(self.auto)
        self.schedule_summary.setText(self.schedule.describe())
        for key, actions in self.time_actions.items():
            current = getattr(self.schedule, key)
            if current in actions:
                actions[current].setChecked(True)

    def _on_failed(self, message: str) -> None:
        self.controller.turn_off_now()
        self.settings.setValue("filter", "off")
        self._sync_checks()
        QMessageBox.warning(None, "PaperTint", f"Couldn't change the screen colours.\n\n{message}")

    def about(self) -> None:
        QMessageBox.about(
            None,
            "About PaperTint",
            f"PaperTint {__version__}\n\nA calmer, paper-like screen.\n"
            f"Colour backend: {self.backend.name}\n\nOpen source under the MIT licence.",
        )

    # --- lifecycle --------------------------------------------------------
    def start(self) -> None:
        first_run = self.settings.value("filter") is None
        strength = float(self.settings.value("strength", 0.75))
        self.controller.set_strength(strength, animate=False)
        self._migrate_old_modes()
        self._apply_warmth(animate=False)
        self.login_action.setChecked(self.autostart.is_enabled())
        self.break_action.setChecked(self.settings.value("breaks", False, type=bool))
        if self.settings.value("auto", False, type=bool):
            self.set_auto(True)
            self.tray.show()
            return
        saved = self.settings.value("filter", self.default_id)
        if saved not in self.controller.filters:
            saved = None
        if saved and self._needs_grayscale_consent(saved):
            saved = self.default_id  # never turn on an experimental mode without asking
        self.controller.set_filter(saved, animate=True)
        self.settings.setValue("filter", saved or "off")
        self._sync_checks()
        self.tray.show()
        if first_run:
            where = "menu bar" if sys.platform == "darwin" else "system tray"
            self.tray.showMessage(
                "PaperTint is on",
                f"Your screen now uses the {self.controller.filters[self.default_id].name} filter. "
                f"Click the book icon in the {where} to change it or turn it off.",
                QSystemTrayIcon.MessageIcon.Information,
                10_000,
            )

    def set_texture(self, on: bool) -> None:
        self.texture.set_enabled(on)
        self.settings.setValue("texture", on)

    # Modes from earlier versions and the mode that replaces each one.
    OLD_MODES = {"sepia": "paper", "evening": "night", "candle": "night", "eink-warm": "eink"}

    def _migrate_old_modes(self) -> None:
        old = self.settings.value("filter")
        if old in self.OLD_MODES:
            self.settings.setValue("filter", self.OLD_MODES[old])
            if old == "eink-warm":
                self.settings.setValue("einkWarmth", 1.0)

    def shutdown(self) -> None:
        self.controller.turn_off_now()
        self.texture.clear()


def run_cli(args: argparse.Namespace) -> int | None:
    if args.list:
        filters, default = load_filters()
        for f in filters:
            mark = "*" if f.id == default else " "
            print(f"{mark} {f.id:<9} {f.name:<12} blue −{round(blue_reduction(f) * 100):>2}%  {f.description}")
        return 0
    if args.reset:
        backend = get_backend()
        backend.reset()
        print("Screen colours reset." if backend.available else f"Nothing to reset: {getattr(backend, 'reason', '')}")
        return 0
    return None


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv if argv is None else argv
    parser = argparse.ArgumentParser(prog="papertint", description="A calmer, paper-like screen.")
    parser.add_argument("--reset", action="store_true", help="return the screen to normal colours and exit")
    parser.add_argument("--list", action="store_true", help="list the filters and exit")
    parser.add_argument("--version", action="version", version=f"PaperTint {__version__}")
    args, _ = parser.parse_known_args(argv[1:])  # ignore -psn_… args macOS may add
    result = run_cli(args)
    if result is not None:
        return result

    app = QApplication(argv)
    app.setApplicationName("PaperTint")
    app.setApplicationVersion(__version__)
    app.setQuitOnLastWindowClosed(False)

    state_dir().mkdir(parents=True, exist_ok=True)
    lock = QLockFile(str(state_dir() / "papertint.lock"))
    if not lock.tryLock(100):
        QMessageBox.information(None, "PaperTint", "PaperTint is already running. Look for the book icon.")
        return 0

    backend = get_backend()
    if not backend.available:
        QMessageBox.warning(None, "PaperTint", getattr(backend, "reason", "Not supported on this system."))
        return 1
    backend.recover()  # undo anything a previous crash left behind

    if not QSystemTrayIcon.isSystemTrayAvailable():
        QMessageBox.warning(None, "PaperTint", "PaperTint needs a menu bar or system tray, and none was found.")
        return 1

    tray = TrayApp(app, backend)
    app.aboutToQuit.connect(tray.shutdown)
    # Ctrl-C / kill / logout: quit cleanly so the screen is always restored.
    for sig in (signal.SIGINT, signal.SIGTERM, getattr(signal, "SIGHUP", None)):
        if sig is not None:
            signal.signal(sig, lambda *_: app.quit())
    pulse = QTimer(interval=500)  # lets Python notice signals while Qt's loop runs
    pulse.timeout.connect(lambda: None)
    pulse.start()

    tray.start()
    try:
        return app.exec()
    finally:
        backend.reset()
        lock.unlock()


if __name__ == "__main__":
    raise SystemExit(main())
