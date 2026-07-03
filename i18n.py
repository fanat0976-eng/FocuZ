"""Internationalization — RU, EN, ZH."""

LANGUAGES = {
    "ru": {
        "app_name": "FocuZ",
        "settings_title": "FocuZ — Настройки",
        "subtitle": "Настройки Pomodoro таймера",
        "work": "Работа (мин):",
        "rest": "Отдых (мин):",
        "long_rest": "Длинный отдых (мин):",
        "sessions": "Сессий:",
        "sound": "Звуковые уведомления",
        "language": "Язык:",
        "start": "Начать фокус",
        "focus": "Фокус",
        "break_": "Перерыв",
        "long_break": "Длинный перерыв",
        "paused": "Пауза",
        "ready": "Готов",
        "session": "Сессия",
        "today": "Сегодня",
        "pomodoros": "помодоро",
        "pause": "Пауза",
        "resume": "Продолжить",
        "skip": "Пропустить",
        "reset": "Сбросить",
        "settings": "Настройки",
        "exit": "Выход",
        "notif_break": "Время перерыва!",
        "notif_focus": "Время фокуса!",
        "notif_long_break": "Длинный перерыв!",
    },
    "en": {
        "app_name": "FocuZ",
        "settings_title": "FocuZ — Settings",
        "subtitle": "Pomodoro Timer Settings",
        "work": "Work (min):",
        "rest": "Break (min):",
        "long_rest": "Long break (min):",
        "sessions": "Sessions:",
        "sound": "Sound notifications",
        "language": "Language:",
        "start": "Start Focus",
        "focus": "Focus",
        "break_": "Break",
        "long_break": "Long Break",
        "paused": "Paused",
        "ready": "Ready",
        "session": "Session",
        "today": "Today",
        "pomodoros": "pomodoros",
        "pause": "Pause",
        "resume": "Resume",
        "skip": "Skip",
        "reset": "Reset",
        "settings": "Settings",
        "exit": "Exit",
        "notif_break": "Time for a break!",
        "notif_focus": "Focus time!",
        "notif_long_break": "Long break time!",
    },
    "zh": {
        "app_name": "FocuZ",
        "settings_title": "FocuZ — 设置",
        "subtitle": "番茄钟设置",
        "work": "工作 (分钟):",
        "rest": "休息 (分钟):",
        "long_rest": "长休息 (分钟):",
        "sessions": "轮数:",
        "sound": "声音通知",
        "language": "语言:",
        "start": "开始专注",
        "focus": "专注",
        "break_": "休息",
        "long_break": "长休息",
        "paused": "暂停",
        "ready": "就绪",
        "session": "第",
        "today": "今天",
        "pomodoros": "个番茄",
        "pause": "暂停",
        "resume": "继续",
        "skip": "跳过",
        "reset": "重置",
        "settings": "设置",
        "exit": "退出",
        "notif_break": "休息时间到！",
        "notif_focus": "专注时间到！",
        "notif_long_break": "长休息时间到！",
    },
}

current_lang = "ru"


def t(key: str) -> str:
    return LANGUAGES.get(current_lang, LANGUAGES["ru"]).get(key, key)


def set_lang(lang: str):
    global current_lang
    if lang in LANGUAGES:
        current_lang = lang


def get_langs():
    return {"ru": "Русский", "en": "English", "zh": "中文"}
