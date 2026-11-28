import unittest

import pandas as pd
from src.collection_coverage import summarize_coverage, window_coverage
from src.prepare import utc_periods

T0 = pd.Timestamp("2026-11-12T18:00:00Z")


def success(minutes):
    time = (T0 + pd.Timedelta(minutes, unit="min")).isoformat()
    return {"source_url": "https://opensky-network.org/api/states/all", "attempted_at_utc": time,
            "retrieved_at_utc": time, "outcome": "success", "status": 200, "state_count": 5, "path": "x"}


def period(start_min, end_min, **extra):
    return {"start_utc": (T0 + pd.Timedelta(start_min, unit="min")).isoformat(),
            "end_utc": (T0 + pd.Timedelta(end_min, unit="min")).isoformat(), **extra}


class CoverageTests(unittest.TestCase):
    def test_failure_empty_and_no_collection_are_different(self):
        def entry(time, outcome, status, count=None):
            return {"source_url": "https://opensky-network.org/api/states/all", "attempted_at_utc": time,
                    "retrieved_at_utc": time, "outcome": outcome, "status": status, "state_count": count}
        entries = [entry("2026-10-01T10:00:01Z", "success", 200, 0),
                   entry("2026-10-01T10:05:01Z", "failure", 503)]
        _, slots, _, summary = summarize_coverage(entries, "2026-10-01T12:00:00+02:00", "2026-10-01T10:15:00Z")
        self.assertEqual(slots.outcome.tolist(), ["successful_response", "failed_request", "no_collection"])
        self.assertTrue(slots.empty_response.iloc[0])
        self.assertEqual(summary["empty_responses"], 1)


class WindowCoverageTests(unittest.TestCase):
    """Two synthetic windows of 1 h (12 slots each) and an excluded period over the second half of window 1."""

    def setUp(self):
        self.windows = utc_periods([period(0, 60, name="window_1"), period(120, 180, name="window_2")])
        self.excluded = utc_periods([period(30, 60, reason="asleep")])
        # Window 1: slots 0-25 min ok, 30-55 excluded (sparse snapshots at 40 and 47.5, the latter off-slot). Window 2: 120-175 ok
        # except 140 and 145 (one gap of 2 slots). One test snapshot at 90 lies between the windows.
        times = [0, 5, 10, 15, 20, 25, 40, 47.5, 90] + [m for m in range(120, 180, 5) if m not in (140, 145)]
        self.entries = [success(m) for m in times]

    def run_coverage(self, now_min=600):
        now = T0 + pd.Timedelta(now_min, unit="min")
        entries = [e for e in self.entries if pd.Timestamp(e["attempted_at_utc"]) <= now]  # nothing from the future
        return window_coverage(entries, self.windows, self.excluded, 300, now)

    def test_counts_per_window_and_total(self):
        summary, gaps, excluded = self.run_coverage()
        summary = summary.set_index("window")
        self.assertEqual(summary.loc["window_1", ["planned_slots", "excluded_slots", "valid_slots",
                                                  "successful_slots", "gaps"]].tolist(), [12, 6, 6, 6, 0])
        self.assertEqual(summary.loc["window_2", ["planned_slots", "valid_slots", "successful_slots", "gaps",
                                                  "missing_slots"]].tolist(), [12, 12, 10, 1, 2])
        total = summary.loc["total"]
        self.assertEqual((total.planned_slots, total.valid_slots, total.successful_slots), (24, 18, 16))
        self.assertAlmostEqual(total.coverage_pct, round(100 * 16 / 18, 2))
        self.assertAlmostEqual(total.excluded_hours, 0.5)
        self.assertAlmostEqual(total.valid_days, 18 * 300 / 86400)
        self.assertEqual(gaps[["window", "missing_slots"]].values.tolist(), [["window_2", 2]])
        self.assertEqual(gaps.gap_start_utc.iloc[0], T0 + pd.Timedelta(140, unit="min"))
        self.assertEqual(excluded[["window", "excluded_slots", "successful_snapshots_dropped", "reason"]]
                         .values.tolist(), [["window_1", 6, 2, "asleep"]])

    def test_running_and_future_windows(self):
        summary, _, _ = self.run_coverage(now_min=137)
        summary = summary.set_index("window")
        # Window 2 is running: it ends after its newest snapshot (135 min), so 140/145 are not yet missing.
        self.assertEqual(summary.loc["window_2", ["status", "planned_slots", "gaps"]].tolist(), ["running", 4, 0])
        summary, _, _ = self.run_coverage(now_min=100)
        self.assertEqual(summary.set_index("window").loc["window_2", ["status", "planned_slots"]].tolist(),
                         ["not started", 0])


if __name__ == "__main__":
    unittest.main()
