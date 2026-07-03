"""Settings window — tkinter GUI for Pomodoro config with i18n."""
import tkinter as tk
from tkinter import ttk
import json
from pathlib import Path
from i18n import t, set_lang, get_langs, current_lang


SETTINGS_FILE = Path(__file__).parent / "settings.json"

DEFAULTS = {
    "work_min": 25,
    "rest_min": 5,
    "long_rest_min": 15,
    "sessions": 4,
    "sound": True,
    "language": "ru",
}


def load_settings() -> dict:
    if SETTINGS_FILE.exists():
        try:
            return json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return DEFAULTS.copy()


def save_settings(settings: dict):
    SETTINGS_FILE.write_text(json.dumps(settings, indent=2, ensure_ascii=False), encoding="utf-8")


class SettingsWindow:
    def __init__(self):
        self.result = None
        self._labels = {}
        self.root = tk.Tk()
        self.root.resizable(False, False)
        self.root.configure(bg="#1e1e2e")
        self._center()
        self._build()

    def _center(self):
        self.root.update_idletasks()
        w = 340
        h = 420
        x = (self.root.winfo_screenwidth() // 2) - (w // 2)
        y = (self.root.winfo_screenheight() // 2) - (h // 2)
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def _build(self):
        # Set language from saved settings
        settings = load_settings()
        set_lang(settings.get("language", "ru"))

        bg = "#1e1e2e"
        fg = "#cdd6f4"
        accent = "#89b4fa"

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TLabel", background=bg, foreground=fg, font=("Segoe UI", 11))
        style.configure("TButton", background=accent, foreground="#1e1e2e", font=("Segoe UI", 11, "bold"))
        style.configure("TCheckbutton", background=bg, foreground=fg, font=("Segoe UI", 11))
        style.configure("TCombobox", font=("Segoe UI", 10))

        # Title
        self._labels["title"] = ttk.Label(self.root, text=t("app_name"), font=("Segoe UI", 22, "bold"))
        self._labels["title"].pack(pady=(15, 2))
        self._labels["subtitle"] = ttk.Label(self.root, text=t("subtitle"), font=("Segoe UI", 10))
        self._labels["subtitle"].pack()

        frame = tk.Frame(self.root, bg=bg)
        frame.pack(pady=12, padx=30, fill="x")

        # Language selector (row 0)
        self._labels["lang"] = ttk.Label(frame, text=t("language"))
        self._labels["lang"].grid(row=0, column=0, sticky="w", pady=4)
        langs = get_langs()
        self.lang_var = tk.StringVar(value=langs.get(settings.get("language", "ru"), "Русский"))
        lang_combo = ttk.Combobox(frame, textvariable=self.lang_var, values=list(langs.values()),
                                   state="readonly", width=10)
        lang_combo.grid(row=0, column=1, pady=4)
        self._lang_map = {v: k for k, v in langs.items()}
        lang_combo.bind("<<ComboboxSelected>>", self._on_lang_change)

        ttk.Separator(frame, orient="horizontal").grid(row=1, column=0, columnspan=2, sticky="ew", pady=8)

        # Work
        self._labels["work"] = ttk.Label(frame, text=t("work"))
        self._labels["work"].grid(row=2, column=0, sticky="w", pady=4)
        self.work_var = tk.IntVar(value=settings["work_min"])
        ttk.Spinbox(frame, from_=1, to=120, textvariable=self.work_var, width=8,
                     font=("Segoe UI", 11)).grid(row=2, column=1, pady=4)

        # Rest
        self._labels["rest"] = ttk.Label(frame, text=t("rest"))
        self._labels["rest"].grid(row=3, column=0, sticky="w", pady=4)
        self.rest_var = tk.IntVar(value=settings["rest_min"])
        ttk.Spinbox(frame, from_=1, to=30, textvariable=self.rest_var, width=8,
                     font=("Segoe UI", 11)).grid(row=3, column=1, pady=4)

        # Long rest
        self._labels["long_rest"] = ttk.Label(frame, text=t("long_rest"))
        self._labels["long_rest"].grid(row=4, column=0, sticky="w", pady=4)
        self.long_rest_var = tk.IntVar(value=settings["long_rest_min"])
        ttk.Spinbox(frame, from_=1, to=60, textvariable=self.long_rest_var, width=8,
                     font=("Segoe UI", 11)).grid(row=4, column=1, pady=4)

        # Sessions
        self._labels["sessions"] = ttk.Label(frame, text=t("sessions"))
        self._labels["sessions"].grid(row=5, column=0, sticky="w", pady=4)
        self.sessions_var = tk.IntVar(value=settings["sessions"])
        ttk.Spinbox(frame, from_=1, to=10, textvariable=self.sessions_var, width=8,
                     font=("Segoe UI", 11)).grid(row=5, column=1, pady=4)

        # Sound
        self.sound_var = tk.BooleanVar(value=settings["sound"])
        self._labels["sound"] = ttk.Checkbutton(frame, text=t("sound"), variable=self.sound_var)
        self._labels["sound"].grid(row=6, column=0, columnspan=2, sticky="w", pady=4)

        # Start button
        self._start_btn = ttk.Button(self.root, text=t("start"), command=self._on_start)
        self._start_btn.pack(pady=15)

    def _on_lang_change(self, event=None):
        display = self.lang_var.get()
        lang_code = self._lang_map.get(display, "ru")
        set_lang(lang_code)

        # Update all labels
        self._labels["title"].config(text=t("app_name"))
        self._labels["subtitle"].config(text=t("subtitle"))
        self._labels["lang"].config(text=t("language"))
        self._labels["work"].config(text=t("work"))
        self._labels["rest"].config(text=t("rest"))
        self._labels["long_rest"].config(text=t("long_rest"))
        self._labels["sessions"].config(text=t("sessions"))
        self._labels["sound"].config(text=t("sound"))
        self._start_btn.config(text=t("start"))
        self.root.title(t("settings_title"))

    def _on_start(self):
        lang_code = self._lang_map.get(self.lang_var.get(), "ru")
        self.result = {
            "work_min": self.work_var.get(),
            "rest_min": self.rest_var.get(),
            "long_rest_min": self.long_rest_var.get(),
            "sessions": self.sessions_var.get(),
            "sound": self.sound_var.get(),
            "language": lang_code,
        }
        save_settings(self.result)
        self.root.destroy()

    def show(self) -> dict | None:
        self.root.mainloop()
        return self.result
