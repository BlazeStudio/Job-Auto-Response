"""Папка данных после смены названия программы: прежняя переезжает целиком, занятая — остаётся рабочей.

    python -m unittest tests/test_paths.py
"""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from job_auto.core import paths, site  # noqa: E402


class DataHome(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.old, self.new = self.base / "old", self.base / paths.APP_DIR
        paths.data_home.cache_clear()
        self.addCleanup(paths.data_home.cache_clear)

    def test_first_install(self):
        self.assertEqual(paths.data_home(self.new, self.old), self.new)

    def test_old_data_moves(self):
        (self.old / "browser-profile").mkdir(parents=True)
        (self.old / "config.toml").write_text("x = 1", encoding="utf-8")
        self.assertEqual(paths.data_home(self.new, self.old), self.new)
        self.assertEqual((self.new / "config.toml").read_text(encoding="utf-8"), "x = 1")
        self.assertTrue((self.new / "browser-profile").is_dir())
        self.assertFalse(self.old.exists())

    def test_new_data_is_never_replaced(self):
        for folder, text in ((self.old, "old"), (self.new, "new")):
            folder.mkdir()
            (folder / "config.toml").write_text(text, encoding="utf-8")
        self.assertEqual(paths.data_home(self.new, self.old), self.new)
        self.assertEqual((self.new / "config.toml").read_text(encoding="utf-8"), "new")
        self.assertTrue(self.old.exists())

    def test_busy_folder_stays_for_the_whole_run(self):
        self.old.mkdir()
        with mock.patch.object(Path, "rename", side_effect=PermissionError):
            self.assertEqual(paths.data_home(self.new, self.old), self.old)
        self.assertEqual(paths.data_home(self.new, self.old), self.old)  # посреди работы папка не меняется

    def test_old_variable_still_works(self):
        with mock.patch.dict(os.environ, {site._OLD_PREFIX + "AUTO_HOME": str(self.base / "own")}):
            os.environ.pop("JOB_AUTO_HOME", None)
            self.assertEqual(paths.app_root(), self.base / "own")


if __name__ == "__main__":
    unittest.main()
