"""Обновление с версий до 1.1.6: прежние раздел фильтров, переменные и записи истории не теряются.

    python -m unittest tests/test_old_names.py
"""

from __future__ import annotations

import os
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from job_auto.board.negotiations import LETTER_NAMES  # noqa: E402
from job_auto.core import site  # noqa: E402
from job_auto.board.responder import MOVED  # noqa: E402
from job_auto.reports.stats import skip_kind  # noqa: E402
from job_auto.core.config import load_config, upgrade_config  # noqa: E402

CONFIG = f"""search_url = ""

[{site.OLD_FILTERS}]
# моя заметка
order_by = "publication_time"
experience = ["between1And3"]

[limits]
max_responses = 42
"""


class OldNames(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "config.toml"
        self.path.write_text(CONFIG, encoding="utf-8")

    def check(self):
        cfg = load_config(self.path, check_search_url=False)
        self.assertEqual(cfg.site_filters.order_by, "publication_time")
        self.assertEqual(cfg.site_filters.experience, ["between1And3"])
        self.assertEqual(cfg.limits.max_responses, 42)
        self.assertNotIn(site.OLD_FILTERS, " ".join(cfg.ignored))

    def test_old_section_is_read(self):
        self.check()

    def test_old_section_is_renamed_in_file(self):
        upgrade_config(self.path)
        text = self.path.read_text(encoding="utf-8")
        self.assertIn("# моя заметка", text)
        self.assertNotIn(site.OLD_FILTERS, text)
        self.assertIn("site_filters", tomllib.loads(text))
        self.assertEqual(self.path.with_name("config.toml.bak").read_text(encoding="utf-8"), CONFIG)
        self.check()

    def test_old_variables_still_work(self):
        with mock.patch.dict(os.environ, {site._OLD_PREFIX + "AI_API_KEY": "old"}):
            os.environ.pop("JOB_AI_API_KEY", None)
            self.assertEqual(site.env("AI_API_KEY"), "old")
            os.environ["JOB_AI_API_KEY"] = "new"
            self.assertEqual(site.env("AI_API_KEY"), "new")

    def test_old_letter_kind_has_the_same_name(self):
        self.assertEqual(LETTER_NAMES[site.OLD_LETTER_KIND], LETTER_NAMES["site"])

    def test_moved_vacancy_is_not_a_skip(self):
        self.assertIsNone(skip_kind(MOVED))
        self.assertIsNone(skip_kind(MOVED.replace("Сайт", site.OLD_LETTER_KIND)))

    def test_site_address(self):
        self.assertTrue(site.is_site(site.SITE_HOST) and site.is_site("www." + site.SITE_HOST))
        self.assertFalse(site.is_site("evil" + site.SITE_HOST) or site.is_site(None) or site.is_site("ipinfo.io"))


if __name__ == "__main__":
    unittest.main()
