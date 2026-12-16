"""Оконное приложение Job-Auto-Response: python scripts/gui.py (из исходников) или Job-Auto-Response.exe (собранное)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # пакет job_auto лежит в папке проекта

from job_auto.ui.gui import main  # noqa: E402

if __name__ == "__main__":
    main()
