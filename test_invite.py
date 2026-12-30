import unittest
from io import StringIO
from pathlib import Path
from overlap import load, utc
from invite import check


class Invitation(unittest.TestCase):
    def setUp(self):
        folder = Path(__file__).parent
        with (folder / "windows.csv").open(encoding="utf8") as f:
            self.windows = load(f)
        self.good = (folder / "invite.csv").read_text(encoding="utf8")
        self.bad = (folder / "wrong-day.csv").read_text(encoding="utf8")

    def test_match(self):
        a,b = check(self.windows, StringIO(self.good), 30)
        self.assertEqual(a,utc("2026-06-17T17:15-07:00"))
        self.assertEqual(b,utc("2026-06-18T09:45+09:00"))

    def test_bad_date(self):
        with self.assertRaisesRegex(ValueError, "Bo:"):
            check(self.windows, StringIO(self.bad), 30)

    def test_unknown_alias(self):
        with self.assertRaises(ValueError):
            check(self.windows, StringIO(self.good.replace("Bo,", "X,")), 30)

    def test_missing_or_repeated(self):
        lines = self.good.splitlines()
        for rows in [lines[:2], lines + [lines[1]]]:
            with self.assertRaises(ValueError):
                check(self.windows, StringIO("\n".join(rows)), 30)

    def test_bad_time(self):
        with self.assertRaises(ValueError):
            check(self.windows, StringIO(self.good.replace('09:45', '09:44')), 30)

    def test_no_match(self):
        with self.assertRaisesRegex(ValueError, "No shared"):
            check(self.windows, StringIO(self.good), 60)
