import io
import unittest
from pathlib import Path
from overlap import earliest, load, utc, merge


class Windows(unittest.TestCase):
    def setUp(self):
        with Path(__file__).with_name("windows.csv").open(encoding="utf8") as f:
            self.windows = load(f)

    def test_across_midnight(self):
        expected = (utc("2026-06-18T00:15+00:00"), utc("2026-06-18T00:45+00:00"))
        self.assertEqual(earliest(self.windows, 30), expected)

    def test_exact_fit(self):
        self.assertIsNotNone(earliest(self.windows, 45))
        self.assertIsNone(earliest(self.windows, 46))

    def test_add_participant(self):
        self.windows["Cy"] = [(utc("2026-06-18T01:00+00:00"), utc("2026-06-18T03:00+00:00"))]
        self.assertIsNone(earliest(self.windows, 1))

    def test_merge(self):
        self.assertEqual(merge([(3, 4), (1, 3), (2, 3), (6, 8)]), [(1, 4), (6, 8)])

    def test_missing_offset_and_empty_roster(self):
        with self.assertRaises(ValueError):
            utc("2026-06-18T09:15")
        with self.assertRaises(ValueError):
            load(io.StringIO("person,start,end\n"))

    def test_bad_duration(self):
        with self.assertRaises(ValueError):
            earliest(self.windows, 0)
