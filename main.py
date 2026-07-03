"""
FocuZ — Pomodoro Timer in System Tray
"""
import sys

import pystray

from timer import PomodoroTimer, Phase
from tray import create_icon
from notifications import notify
from stats import Stats
from settings_window import SettingsWindow, load_settings
from i18n import t, set_lang


class FocuZ:
    def __init__(self):
        self.timer = None
        self.stats = Stats()
        self.icon = None
        self._settings = None

    def run(self):
        # 1. Load saved settings and set language
        self._settings = load_settings()
        set_lang(self._settings.get("language", "ru"))

        # 2. Show settings window
        win = SettingsWindow()
        result = win.show()
        if result is None:
            sys.exit(0)

        self._settings = result
        set_lang(result.get("language", "ru"))

        # 3. Create timer
        self.timer = PomodoroTimer(
            work_min=result["work_min"],
            rest_min=result["rest_min"],
            long_rest_min=result["long_rest_min"],
            sessions=result["sessions"],
        )
        self.timer.on_tick(self._on_tick)
        self.timer.on_phase_change(self._on_phase_change)

        # 4. Create tray icon
        state = self.timer.get_state()
        img = create_icon(state["time_str"], self.timer.phase)

        self.icon = pystray.Icon(
            "FocuZ",
            icon=img,
            title=f"FocuZ — {state['time_str']}",
            menu=self._make_menu(),
        )

        # 5. Start timer
        self.timer.start()

        # 6. Run tray (blocking)
        self.icon.run()

    def _make_menu(self):
        state = self.timer.get_state() if self.timer else {}
        phase = self.timer.phase if self.timer else Phase.IDLE

        phase_names = {
            Phase.WORK: t("focus"),
            Phase.REST: t("break_"),
            Phase.LONG_REST: t("long_break"),
            Phase.PAUSED: t("paused"),
            Phase.IDLE: t("ready"),
        }
        phase_name = phase_names.get(phase, "?")

        items = [
            pystray.MenuItem(f"{phase_name}: {state.get('time_str', '00:00')}", None, enabled=False),
            pystray.MenuItem(f"{t('session')} {state.get('session', 0)}/{self.timer.total_sessions if self.timer else 4}", None, enabled=False),
            pystray.MenuItem(f"{t('today')}: {state.get('total_sessions', 0)} {t('pomodoros')}", None, enabled=False),
            pystray.Menu.SEPARATOR,
        ]

        if phase in (Phase.WORK, Phase.REST, Phase.LONG_REST):
            items.append(pystray.MenuItem(t("pause"), lambda i, i2: self.timer.pause()))
        elif phase == Phase.PAUSED:
            items.append(pystray.MenuItem(t("resume"), lambda i, i2: self.timer.resume()))

        if phase != Phase.IDLE:
            items.append(pystray.MenuItem(t("skip"), lambda i, i2: self.timer.skip()))
            items.append(pystray.MenuItem(t("reset"), lambda i, i2: self._reset()))

        items.extend([
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(t("settings"), lambda i, i2: self._open_settings()),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(t("exit"), lambda i, i2: self._exit()),
        ])

        return pystray.Menu(*items)

    def _on_tick(self):
        if self.icon:
            state = self.timer.get_state()
            self.icon.icon = create_icon(state["time_str"], self.timer.phase)
            self.icon.title = f"FocuZ — {state['time_str']} | {t('session')} {state['session']}"
            self.icon.menu = self._make_menu()

    def _on_phase_change(self):
        state = self.timer.get_state()
        phase = self.timer.phase
        sound = self._settings.get("sound", True) if self._settings else True

        # Log completed work session
        if phase in (Phase.REST, Phase.LONG_REST):
            self.stats.log("work", self.timer.work_sec, True)

        # Notify with translated message
        if phase == Phase.REST:
            notify("FocuZ", t("notif_break"), sound=sound)
        elif phase == Phase.LONG_REST:
            notify("FocuZ", t("notif_long_break"), sound=sound)
        elif phase == Phase.WORK:
            notify("FocuZ", t("notif_focus"), sound=sound)

    def _reset(self):
        self.timer.reset()
        if self.icon:
            self.icon.stop()
        self.run()

    def _open_settings(self):
        self.timer.pause()
        win = SettingsWindow()
        result = win.show()
        if result:
            self._settings = result
            set_lang(result.get("language", "ru"))
            self.timer.work_sec = result["work_min"] * 60
            self.timer.rest_sec = result["rest_min"] * 60
            self.timer.long_rest_sec = result["long_rest_min"] * 60
            self.timer.total_sessions = result["sessions"]
        self.timer.resume()

    def _exit(self):
        self.timer.stop()
        self.stats.close()
        if self.icon:
            self.icon.stop()
        sys.exit(0)


def main():
    app = FocuZ()
    app.run()


if __name__ == "__main__":
    main()
