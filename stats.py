"""Stats — SQLite for Pomodoro history."""
import sqlite3
import time
from pathlib import Path


DB_PATH = Path(__file__).parent / "focuz.db"


class Stats:
    def __init__(self):
        self._conn = sqlite3.connect(str(DB_PATH))
        self._conn.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                phase TEXT NOT NULL,
                duration INTEGER NOT NULL,
                completed INTEGER NOT NULL DEFAULT 0
            )
        """)
        self._conn.commit()

    def log(self, phase: str, duration: int, completed: bool):
        date = time.strftime("%Y-%m-%d")
        self._conn.execute(
            "INSERT INTO sessions (date, phase, duration, completed) VALUES (?, ?, ?, ?)",
            (date, phase, duration, int(completed)),
        )
        self._conn.commit()

    def today_summary(self) -> dict:
        date = time.strftime("%Y-%m-%d")
        cur = self._conn.execute(
            "SELECT phase, COUNT(*), SUM(duration) FROM sessions WHERE date=? AND phase='work' AND completed=1 GROUP BY phase",
            (date,),
        )
        row = cur.fetchone()
        return {
            "sessions": row[1] if row else 0,
            "total_min": (row[2] // 60) if row else 0,
        }

    def week_summary(self) -> list:
        cur = self._conn.execute(
            "SELECT date, COUNT(*), SUM(duration) FROM sessions WHERE phase='work' AND completed=1 GROUP BY date ORDER BY date DESC LIMIT 7"
        )
        return [{"date": r[0], "sessions": r[1], "minutes": r[2] // 60} for r in cur.fetchall()]

    def close(self):
        self._conn.close()
