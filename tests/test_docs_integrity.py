"""Checks on the documentation files that are part of the grading evidence (offline, no data needed)."""

import csv
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOG = ROOT / "docs" / "AI_USAGE_LOG.csv"
COLUMNS = [
    "date",
    "person",
    "tool_model",
    "task",
    "prompt_summary",
    "output_used",
    "benefit",
    "problem_or_limitation",
    "human_verification",
    "changes_made",
    "evidence_file",
]


class AiUsageLogTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with LOG.open(newline="", encoding="utf-8") as handle:
            cls.rows = list(csv.DictReader(handle))

    def test_header_is_exact(self):
        with LOG.open(newline="", encoding="utf-8") as handle:
            self.assertEqual(next(csv.reader(handle)), COLUMNS)

    def test_every_row_is_complete(self):
        self.assertGreater(len(self.rows), 0)
        for number, row in enumerate(self.rows, start=2):
            self.assertIsNone(row.get(None), f"line {number}: too many fields")
            for column in COLUMNS:
                self.assertTrue(
                    (row[column] or "").strip(), f"line {number}: empty {column}"
                )

    def test_dates_are_iso(self):
        for row in self.rows:
            date.fromisoformat(row["date"])

    def test_person_is_known(self):
        self.assertTrue(
            {row["person"] for row in self.rows} <= {"Matteo", "Kevin", "Robin"}
        )

    def test_tool_names_are_consistent(self):
        allowed_prefixes = ("Claude Code (", "Claude Cowork (", "Claude (", "ChatGPT Codex")
        for row in self.rows:
            self.assertTrue(
                row["tool_model"].startswith(allowed_prefixes), row["tool_model"]
            )


if __name__ == "__main__":
    unittest.main()
