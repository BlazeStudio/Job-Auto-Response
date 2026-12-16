"""Сайт с вакансиями, с которым работает программа, и её прежние имена.

Адрес сайта записан только здесь: остальной код берёт SITE_HOST и SITE_URL. Прежние имена нужны, чтобы подхватить
настройки, историю и вход на сайт у тех, кто обновляется с версий до 1.1.6; новым установкам они не нужны.
"""

from __future__ import annotations

import os

SITE_HOST = "hh.ru"
SITE_URL = f"https://{SITE_HOST}"
STATE_ID = "HH-Lux-InitialState"  # <template> с данными о вакансиях на странице выдачи
SOURCE_PARAM = "hhtmFrom"  # параметр ссылки: откуда открыт поиск
ROLE_COOKIE = "hhrole"  # кто вошёл: anonymous — гость, applicant — соискатель

OLD_APP_DIR = "HH-Auto-Response"  # папка данных собранного приложения
OLD_DATA_DIR = "hh-data"  # папка данных при запуске из исходников
OLD_FILTERS = "hh_filters"  # раздел фильтров сайта в config.toml
OLD_LETTER_KIND = "hh"  # «письмо сайта» в сохранённой истории откликов
_PREFIX, _OLD_PREFIX = "JOB_", "HH_"


def is_site(host: str | None) -> bool:
    """Адрес ведёт на сайт с вакансиями (или его поддомен)."""
    return host == SITE_HOST or bool(host) and host.endswith("." + SITE_HOST)


def env(name: str, default: str = "") -> str:
    """Переменная окружения JOB_<name>; задана только с прежней приставкой — берём её."""
    return os.environ.get(_PREFIX + name) or os.environ.get(_OLD_PREFIX + name) or default
