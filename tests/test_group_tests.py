"""Offline checks for CC-4 (src/group_tests.py): Kruskal-Wallis per altitude band and chi-squared category x zone."""
import unittest

import numpy as np
import pandas as pd
from src import group_tests
from tests.synthetic import CONFIG, make_observations

BANDS = {"altitude_bands_m": [-1000, 1000, 3000, 5000, 7000, 9000, 11000, 13000]}
TEST_CONFIG = {**CONFIG, "group_tests": BANDS}


def zone_shift(frame, kmh):
    """Add kmh to every near-zone speed: a known zone effect inside every band."""
    frame = frame.copy()
    frame.loc[frame.zone.eq("near"), "velocity"] += kmh / 3.6
    return frame


class HolmTests(unittest.TestCase):
    def test_matches_hand_calculation(self):
        # sorted 0.01, 0.02, 0.04 -> 3*0.01=0.03, max(0.03, 2*0.02=0.04)=0.04, max(0.04, 1*0.04)=0.04
        self.assertEqual(group_tests.holm([0.04, 0.01, 0.02]).round(6).tolist(), [0.04, 0.03, 0.04])
        self.assertEqual(group_tests.holm([0.6, 0.5]).tolist(), [1.0, 1.0])


class KruskalTests(unittest.TestCase):
    def test_one_observation_per_aircraft_and_band(self):
        data = make_observations(aircraft=300, per_aircraft=12)
        sample = group_tests.one_per_aircraft_and_band(data, BANDS["altitude_bands_m"])
        self.assertFalse(sample.duplicated(["icao24", "altitude_band_m"]).any())
        again = group_tests.one_per_aircraft_and_band(data, BANDS["altitude_bands_m"])
        self.assertTrue(sample.index.equals(again.index))  # fixed random_state

    def test_known_zone_effect_is_found_and_absent_effect_is_not(self):
        data = make_observations(aircraft=600, per_aircraft=12, aircraft_sd=10, noise_sd=10)
        shifted = group_tests.kruskal_by_band(zone_shift(data, 150), TEST_CONFIG)
        tested = shifted.loc[shifted.tested]
        self.assertGreaterEqual(len(tested), 4)
        self.assertTrue(tested.p_holm.lt(0.001).all())
        self.assertTrue(tested.epsilon_squared.between(0, 1).all())
        self.assertTrue((tested.median_kmh_near > tested.median_kmh_far).all())
        flat = group_tests.kruskal_by_band(data, TEST_CONFIG).loc[lambda t: t.tested]
        self.assertGreater(flat.p_value.min(), 0.001)
        self.assertTrue((flat.p_holm >= flat.p_value).all())

    def test_band_with_too_few_aircraft_is_skipped_with_reason(self):
        data = make_observations(aircraft=600, per_aircraft=12)
        data = data.loc[~(data.altitude_m.between(1000.01, 3000) & data.zone.eq("middle"))]
        table = group_tests.kruskal_by_band(data, TEST_CONFIG).set_index("altitude_band_m")
        self.assertFalse(table.loc["(1000, 3000]", "tested"])
        self.assertIn("middle", table.loc["(1000, 3000]", "reason"])
        self.assertTrue(np.isnan(table.loc["(1000, 3000]", "p_holm"]))
        self.assertEqual(table.bands_tested.iloc[0], int(table.tested.sum()))

    def test_seven_date_guard(self):
        with self.assertRaisesRegex(RuntimeError, "seven observed"):
            group_tests.kruskal_by_band(make_observations(dates=3), TEST_CONFIG)


class ChiSquaredTests(unittest.TestCase):
    def test_aircraft_zone_is_majority_with_nearer_zone_on_ties(self):
        frame = pd.DataFrame({"icao24": ["a", "a", "a", "b", "b"], "zone": ["far", "far", "near", "middle", "far"],
                              "aircraft_category": ["Kurzstrecke"] * 3 + ["Langstrecke"] * 2})
        result = group_tests.aircraft_zone(frame).set_index("icao24").zone.to_dict()
        self.assertEqual(result, {"a": "far", "b": "middle"})

    def test_rare_categories_are_merged_and_unknown_excluded(self):
        data = make_observations(aircraft=600, per_aircraft=3)
        rare = data.icao24.isin(data.icao24.unique()[:4])
        data.loc[rare, "aircraft_category"] = "Turboprop"
        data.loc[data.icao24.isin(data.icao24.unique()[4:40]), "aircraft_category"] = "Unbekannt"
        result, counts = group_tests.chi2_category_zone(data)
        row = result.iloc[0]
        self.assertEqual(row.unknown_aircraft_excluded, 36)
        self.assertIn("Turboprop", row.merged_into_sonstige)
        self.assertNotIn("Unbekannt", counts.aircraft_category.tolist())
        self.assertGreaterEqual(row.min_expected, 5)
        self.assertEqual(row.n_aircraft, 600 - 36)
        self.assertTrue(0 <= row.cramers_v <= 1)

    def test_association_gives_large_cramers_v(self):
        data = make_observations(aircraft=600, per_aircraft=3)
        data["aircraft_category"] = data.zone.map({"near": "Regionaljet", "middle": "Kurzstrecke", "far": "Langstrecke"})
        row = group_tests.chi2_category_zone(data)[0].iloc[0]
        self.assertAlmostEqual(row.cramers_v, 1.0, places=6)
        self.assertLess(row.p_value, 1e-10)


if __name__ == "__main__":
    unittest.main()
