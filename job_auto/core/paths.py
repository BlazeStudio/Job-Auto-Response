"""Где лежат config.toml, логи, память и профиль браузера.

Из исходников — в папке app-data/ внутри проекта (общая для приложения и консольных скриптов).
В собранном приложении — в папке данных пользователя, куда всегда можно писать:
Windows — %LOCALAPPDATA%\\Job-Auto-Response, macOS — ~/Library/Application Support/Job-Auto-Response,
Linux — ~/.local/share/Job-Auto-Response (или $XDG_DATA_HOME/Job-Auto-Response).
Переменная окружения JOB_AUTO_HOME задаёт свою папку (так работает Docker-образ).

До 1.1.6 программа называлась иначе: папка данных с прежним названием переезжает сюда сама, прежняя переменная
тоже понимается — настройки, история и вход на сайт при переходе на новую версию не теряются.
"""

from __future__ import annotations

import os
import sys
from functools import lru_cache
from pathlib import Path

from .site import OLD_APP_DIR, OLD_DATA_DIR, env

PROJECT_DIR = Path(__file__).resolve().parents[2]  # job_auto/core/paths.py → корень проекта
APP_DIR = "Job-Auto-Response"
DATA_DIR = "app-data"
# До 1.0.4 из исходников всё это лежало прямо в папке проекта
_OLD_SOURCE_LAYOUT = ("config.toml", "app_prefs.json", "browser-profile", "data", "logs")


def is_frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def user_data_dir() -> Path:
    if sys.platform == "win32":
        return Path(os.environ.get("LOCALAPPDATA") or Path.home())
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support"
    return Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share")


def move_old_source_layout(project: Path, root: Path) -> None:
    """Перенести данные из корня проекта (как было до 1.0.4) в app-data/. Занятое (например, профиль
    открытого браузера) остаётся на месте и переедет при следующем запуске."""
    for name in _OLD_SOURCE_LAYOUT:
        old, new = project / name, root / name
        if old.exists() and not new.exists():
            try:
                root.mkdir(parents=True, exist_ok=True)
                old.rename(new)
            except OSError:
                pass


@lru_cache(maxsize=None)  # решаем один раз за запуск: папка не должна смениться посреди работы
def data_home(root: Path, old: Path) -> Path:
    """Папка данных. Осталась от версии с прежним названием (old) — переименовать её; занята (прежняя версия
    ещё открыта) — работать с ней и переименовать в другой раз."""
    if not root.exists() and old.is_dir():
        try:
            old.rename(root)
        except OSError:
            return old
    return root


def app_root() -> Path:
    own = env("AUTO_HOME")  # JOB_AUTO_HOME — своя папка данных, например volume в Docker
    if own:
        root = Path(own).expanduser()
    elif is_frozen():
        base = user_data_dir()
        root = data_home(base / APP_DIR, base / OLD_APP_DIR)
    else:
        root = data_home(PROJECT_DIR / DATA_DIR, PROJECT_DIR / OLD_DATA_DIR)
        move_old_source_layout(PROJECT_DIR, root)
    root.mkdir(parents=True, exist_ok=True)
    return root


def bundled(relative: str) -> Path:
    """Файл, упакованный внутрь приложения (иконка и т.п.)."""
    base = Path(getattr(sys, "_MEIPASS", PROJECT_DIR))
    return base / relative
