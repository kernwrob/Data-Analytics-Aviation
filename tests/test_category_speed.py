"""Offline checks for src/category_speed.py with synthetic observations."""

import unittest

import pandas as pd

from src import category_speed


def rows(icao24, category, altitude_m, speeds_ms, phase="level"):
    return [{"icao24": icao24, "aircraft_category": category, "altitude_m": altitude_m, "velocity": speed,
             "flight_phase": phase} for speed in speeds_ms]


class CategorySpeedTest(unittest.TestCase):
    def test_every_aircraft_counts_once(self):
        data = pd.DataFrame(rows("a", "Turboprop", 2000, [100] * 50) + rows("b", "Turboprop", 2000, [200]))
        table = category_speed.summarise(category_speed.aircraft_medians(data))
        self.assertEqual(table.aircraft.tolist(), [2])
        self.assertAlmostEqual(table.median_speed_kmh.iloc[0], 150 * 3.6)

    def test_bands_are_left_closed_and_other_altitudes_are_dropped(self):
        data = pd.DataFrame(rows("low", "Turboprop", 1000, [100]) + rows("edge", "Turboprop", 3000, [100])
                            + rows("between", "Turboprop", 5000, [100]) + rows("high", "Turboprop", 9000, [100])
                            + rows("top", "Turboprop", 11000, [100]))
        medians = category_speed.aircraft_medians(data)
        self.assertEqual(sorted(medians.icao24), ["high", "low"])
        self.assertEqual(sorted(medians.altitude_band), ["1000-3000 m", "9000-11000 m"])

    def test_extra_column_splits_the_aircraft_value(self):
        data = pd.DataFrame(rows("a", "Turboprop", 2000, [100], "climb") + rows("a", "Turboprop", 2000, [200], "descent"))
        table = category_speed.summarise(category_speed.aircraft_medians(data, ["flight_phase"]), ["flight_phase"])
        self.assertEqual(table.flight_phase.tolist(), ["climb", "descent"])
        self.assertEqual(table.aircraft.tolist(), [1, 1])

    def test_small_groups_are_flagged_at_the_threshold(self):
        data = []
        for number in range(category_speed.MIN_AIRCRAFT):
            data += rows(f"big{number}", "Langstrecke", 10000, [250])
        for number in range(category_speed.MIN_AIRCRAFT - 1):
            data += rows(f"small{number}", "Turboprop", 10000, [150])
        table = category_speed.summarise(category_speed.aircraft_medians(pd.DataFrame(data)))
        flagged = dict(zip(table.aircraft_category, table.below_min_aircraft))
        self.assertEqual(flagged, {"Langstrecke": False, "Turboprop": True})


if __name__ == "__main__":
    unittest.main()
