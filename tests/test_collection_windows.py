"""Offline checks for CC-13: collection windows and excluded periods in prepare.py (snapshot selection + audit)."""
import json
import unittest
from datetime import datetime, timezone

import pandas as pd
from src import prepare
from tests.test_category_and_bbox import NEW_BBOX, OLD_BBOX, PrepareFixture

T0 = 1794000000  # 2026-11-06T21:20:00Z


def iso(seconds):
    return datetime.fromtimestamp(seconds, timezone.utc).isoformat()


def state(icao24, t):
    return [icao24, "T", "X", t, t, 8.0, 47.0, 1000., False, 100., 90., 0., None, 1000., None, False, 0, 3]


class TimeStatusTests(unittest.TestCase):
    def setUp(self):
        self.windows = prepare.utc_periods([{"name": "w1", "start_utc": iso(T0), "end_utc": iso(T0 + 3600)}])
        self.excluded = prepare.utc_periods([{"start_utc": iso(T0 + 1800), "end_utc": iso(T0 + 3600),
                                              "reason": "sleep"}])

    def test_periods_are_half_open(self):
        status = [prepare.time_status(t, self.windows, self.excluded)
                  for t in (T0 - 1, T0, T0 + 1799, T0 + 1800, T0 + 3599, T0 + 3600)]
        self.assertEqual(status, ["outside_windows", "kept", "kept", "excluded_period", "excluded_period",
                                  "outside_windows"])

    def test_without_windows_every_time_is_inside(self):
        self.assertEqual(prepare.time_status(T0 - 10**6, [], []), "kept")
        self.assertEqual(prepare.time_status(T0 + 1800, [], self.excluded), "excluded_period")

    def test_invalid_periods_are_refused(self):
        with self.assertRaisesRegex(ValueError, "timezone"):
            prepare.utc_periods([{"start_utc": "2026-11-23T08:00:00", "end_utc": "2026-11-24T08:00:00+00:00"}])
        with self.assertRaisesRegex(ValueError, "does not end after"):
            prepare.utc_periods([{"start_utc": iso(T0), "end_utc": iso(T0)}])


class AssignWindowsTests(unittest.TestCase):
    def test_names_follow_half_open_windows_and_none_outside(self):
        windows = prepare.utc_periods([{"name": "w1", "start_utc": iso(T0), "end_utc": iso(T0 + 100)},
                                       {"name": "w2", "start_utc": iso(T0 + 200), "end_utc": iso(T0 + 300)}])
        times = pd.Series([T0 - 1, T0, T0 + 99, T0 + 100, T0 + 200, T0 + 300])
        names = prepare.assign_windows(times, windows)
        self.assertEqual(names.fillna("none").tolist(), ["none", "w1", "w1", "none", "w2", "none"])


class WindowFilterTests(PrepareFixture):
    """Snapshots before, in and after an excluded period, plus one before the window and one with an old bbox."""

    def timed_snapshot(self, name, t, n_states, bbox=NEW_BBOX):
        path = f"data/raw/opensky/{name}.json"
        states = [state(f"{name[:3]}{i:03d}", t) for i in range(n_states)]
        (self.root / path).write_text(json.dumps({"time": t, "states": states}))
        entry = {"source": "snapshot", "outcome": "success", "params": {**bbox, "extended": 1}, "path": path}
        with (self.root / "data/raw/manifest.jsonl").open("a") as f:
            f.write(json.dumps(entry) + "\n")

    def setUp(self):
        super().setUp()
        self.config["collection_windows"] = [
            {"name": "window_1", "start_utc": iso(T0), "end_utc": iso(T0 + 7200)},
            {"name": "window_2", "start_utc": iso(T0 + 14400), "end_utc": iso(T0 + 18000)}]
        self.config["excluded_periods"] = [{"start_utc": iso(T0 + 3600), "end_utc": iso(T0 + 7200),
                                            "reason": "collector asleep"}]
        self.timed_snapshot("test", T0 - 600, 5)        # before window 1 (test run)
        self.timed_snapshot("old", T0 + 300, 7, OLD_BBOX)  # old bbox wins over the time checks
        self.timed_snapshot("before", T0 + 600, 1)       # kept
        self.timed_snapshot("inside", T0 + 4000, 2)      # excluded period
        self.timed_snapshot("after", T0 + 7500, 3)       # between the windows
        self.timed_snapshot("second", T0 + 15000, 4)     # window 2, kept

    def test_only_snapshots_in_a_window_and_outside_the_exclusion_are_kept(self):
        with self.run_prepare():
            pass
        kept = sorted(row[0] for row in self.query("SELECT DISTINCT substr(icao24, 1, 3) FROM observations"))
        self.assertEqual(kept, ["bef", "sec"])
        audit = pd.read_csv(self.root / "data/processed/snapshot_bbox_audit.csv").iloc[0]
        self.assertEqual((audit.snapshots_total, audit.snapshots_kept, audit.snapshots_old_bbox,
                          audit.snapshots_outside_windows, audit.snapshots_excluded_period), (6, 2, 1, 2, 1))
        self.assertEqual((audit.rows_kept, audit.rows_outside_windows, audit.rows_excluded_period), (5, 8, 2))
        self.assertEqual(audit.excluded_period_reasons, "collector asleep")
        stages = pd.read_csv(self.root / "data/processed/integration_audit.csv").set_index("stage")
        self.assertEqual(stages.loc[["raw_all_snapshots", "current_bbox", "collection_windows", "excluded_periods",
                                     "raw"], "rows"].tolist(), [22, 15, 7, 5, 5])
        self.assertEqual(stages.loc["excluded_periods", "reason"], "collector asleep")

    def test_every_observation_gets_its_collection_window(self):
        with self.run_prepare():
            pass
        windows = dict(self.query("SELECT substr(icao24, 1, 3), collection_window FROM observations"))
        self.assertEqual(windows, {"bef": "window_1", "sec": "window_2"})
        audit = pd.read_csv(self.root / "data/processed/collection_window_audit.csv").set_index("collection_window")
        self.assertEqual(audit.observations.to_dict(), {"window_1": 1, "window_2": 4})
        self.assertEqual(audit.aircraft.to_dict(), {"window_1": 1, "window_2": 4})
        self.assertEqual(audit.snapshots_with_observations.to_dict(), {"window_1": 1, "window_2": 1})
        self.assertEqual(self.query("SELECT COUNT(*) FROM collection_window_audit")[0][0], 2)

    def test_snapshot_exactly_at_a_period_end_is_kept_or_outside(self):
        self.timed_snapshot("edge", T0 + 7200, 1)    # end of window 1 and of the exclusion: outside both
        self.timed_snapshot("start", T0 + 14400, 1)  # start of window 2: kept
        with self.run_prepare():
            pass
        audit = pd.read_csv(self.root / "data/processed/snapshot_bbox_audit.csv").iloc[0]
        self.assertEqual((audit.snapshots_kept, audit.snapshots_outside_windows), (3, 3))

    def test_snapshot_without_time_stops_with_a_clear_message(self):
        (self.root / "data/raw/opensky/before.json").write_text(json.dumps({"states": []}))
        with self.assertRaisesRegex(ValueError, "no 'time' field"):
            self.run_prepare()

    def test_config_without_windows_or_exclusions_keeps_every_current_bbox_snapshot(self):
        del self.config["collection_windows"], self.config["excluded_periods"]
        with self.run_prepare():
            pass
        self.assertEqual(self.query("SELECT COUNT(*) FROM observations")[0][0], 15)


if __name__ == "__main__":
    unittest.main()
