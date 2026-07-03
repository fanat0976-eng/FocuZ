"""Core timer — state machine for Pomodoro phases."""
import time
import enum
import threading


class Phase(enum.Enum):
    IDLE = "idle"
    WORK = "work"
    REST = "rest"
    LONG_REST = "long_rest"
    PAUSED = "paused"


class PomodoroTimer:
    def __init__(self, work_min=25, rest_min=5, long_rest_min=15, sessions=4):
        self.work_sec = work_min * 60
        self.rest_sec = rest_min * 60
        self.long_rest_sec = long_rest_min * 60
        self.total_sessions = sessions

        self.phase = Phase.IDLE
        self.remaining = 0
        self.current_session = 0
        self.total_work_today = 0
        self.total_sessions_today = 0

        self._tick_callback = None
        self._phase_callback = None
        self._lock = threading.Lock()
        self._running = False
        self._thread = None

    def on_tick(self, callback):
        self._tick_callback = callback

    def on_phase_change(self, callback):
        self._phase_callback = callback

    def start(self):
        if self._running:
            return
        self._running = True
        self.current_session = 1
        self._start_phase(Phase.WORK)
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def pause(self):
        with self._lock:
            if self.phase in (Phase.WORK, Phase.REST, Phase.LONG_REST):
                self._prev_phase = self.phase
                self.phase = Phase.PAUSED
                self._notify_phase()

    def resume(self):
        with self._lock:
            if self.phase == Phase.PAUSED:
                self.phase = self._prev_phase
                self._notify_phase()

    def skip(self):
        with self._lock:
            if self.phase in (Phase.WORK, Phase.REST, Phase.LONG_REST):
                self.remaining = 0

    def reset(self):
        self.stop()
        self.current_session = 0
        self.total_work_today = 0
        self.total_sessions_today = 0

    def stop(self):
        self._running = False
        with self._lock:
            self.phase = Phase.IDLE
            self.remaining = 0

    def _start_phase(self, phase):
        self.phase = phase
        if phase == Phase.WORK:
            self.remaining = self.work_sec
        elif phase == Phase.REST:
            self.remaining = self.rest_sec
        elif phase == Phase.LONG_REST:
            self.remaining = self.long_rest_sec
        self._notify_phase()

    def _loop(self):
        while self._running:
            with self._lock:
                if self.phase == Phase.PAUSED:
                    pass
                elif self.phase in (Phase.WORK, Phase.REST, Phase.LONG_REST):
                    if self.remaining > 0:
                        self.remaining -= 1
                        if self.phase == Phase.WORK:
                            self.total_work_today += 1
                    if self.remaining <= 0:
                        self._on_phase_end()
            if self._tick_callback:
                self._tick_callback()
            time.sleep(1)

    def _on_phase_end(self):
        if self.phase == Phase.WORK:
            self.total_sessions_today += 1
            if self.current_session >= self.total_sessions:
                self._start_phase(Phase.LONG_REST)
                self.current_session = 0
            else:
                self._start_phase(Phase.REST)
        elif self.phase in (Phase.REST, Phase.LONG_REST):
            self.current_session += 1
            self._start_phase(Phase.WORK)

    def _notify_phase(self):
        if self._phase_callback:
            self._phase_callback()

    def get_time_str(self):
        mins = abs(self.remaining) // 60
        secs = abs(self.remaining) % 60
        sign = "-" if self.remaining < 0 else ""
        return f"{sign}{mins:02d}:{secs:02d}"

    def get_state(self):
        return {
            "phase": self.phase.value,
            "remaining": self.remaining,
            "time_str": self.get_time_str(),
            "session": self.current_session,
            "total_sessions": self.total_sessions_today,
            "work_today": self.total_work_today,
        }
