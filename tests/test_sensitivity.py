"""Offline checks for CC-12 (src/sensitivity.py): zone thresholds and neighbour buffer, on synthetic data."""
import copy
import unittest

import numpy as np
import pandas as pd
from src import inference, sensitivity
from tests.synthetic import CONFIG, SLOPES_INTERACTION, make_observations
from tests.test_category_and_bbox import NEW_BBOX, T0, PrepareFixture

NEIGHBOURS = {"idents": ["XXXX"], "radius_km": 15, "max_height_above_airport_m": 3000, "mode": "exclude"}
TEST_CONFIG = {**CONFIG, "near_km": 30, "far_km": 60, "neighbour_airports": NEIGHBOURS,
               "sensitivity": {"zone_thresholds_km": [[20, 50], [30, 60], [40, 80]]}}


def with_neighbours(frame, seed=1):
    """Spread distance_km over 5-120 km and put about 10 % of rows inside a neighbour buffer."""
    rng = np.random.default_rng(seed)
    frame = frame.copy()
    zone_ranges = {"near": (5, 30), "middle": (31, 59), "far": (60, 120)}
    frame["distance_km"] = [rng.uniform(*zone_ranges[z]) for z in frame.zone]
    inside = rng.random(len(frame)) < 0.1
    frame["neighbour_distance_km"] = np.where(inside, 5.0, 40.0)
    frame["neighbour_height_m"] = frame.altitude_m - 400
    return frame


class VariantTests(unittest.TestCase):
    def test_zone_rule_matches_prepare(self):
        zones = sensitivity.assign_zone(pd.Series([10, 20, 20.01, 49.9, 50, 80]), 20, 50).tolist()
        self.assertEqual(zones, ["near", "near", "middle", "middle", "far", "far"])

    def test_buffer_depends_on_zone_and_height(self):
        frame = pd.DataFrame({"distance_km": [25, 25, 70, 70], "neighbour_distance_km": [5, 5, 5, 20],
                              "neighbour_height_m": [1000, 1000, 5000, 1000]})
        rows_20, removed_20 = sensitivity.variant_frame(frame.iloc[:1], 20, 50, NEIGHBOURS, True)
        rows_30, removed_30 = sensitivity.variant_frame(frame.iloc[:1], 30, 60, NEIGHBOURS, True)
        self.assertEqual((removed_20, removed_30), (1, 0))  # 25 km is middle at 20/50, near at 30/60
        rows, removed = sensitivity.variant_frame(frame.iloc[2:], 30, 60, NEIGHBOURS, True)
        self.assertEqual(removed, 0)  # too high above the airport, or outside the radius
        rows, removed = sensitivity.variant_frame(frame, 30, 60, NEIGHBOURS, False)
        self.assertEqual((len(rows), removed), (4, 0))


class TableTests(unittest.TestCase):
    def setUp(self):
        self.data = with_neighbours(make_observations(SLOPES_INTERACTION, aircraft=300))
        self.table = sensitivity.sensitivity_table(self.data, TEST_CONFIG)

    def test_six_variants_and_main_marked(self):
        self.assertEqual(len(self.table), 6)
        self.assertEqual(self.table.main_variant.sum(), 1)
        main = self.table.loc[self.table.main_variant].iloc[0]
        self.assertEqual((main.near_km, main.far_km, main.buffer), (30, 60, True))
        without = self.table.loc[~self.table.buffer]
        self.assertTrue(without.n_observations.eq(len(self.data)).all())
        self.assertTrue((self.table.loc[self.table.buffer, "n_observations"] < len(self.data)).all())

    def test_main_variant_equals_the_cc8_model(self):
        frame, _ = sensitivity.variant_frame(self.data, 30, 60, NEIGHBOURS, True)
        coefficients = inference.run_inference(frame, TEST_CONFIG)["main_coefficients"].set_index("term")
        main = self.table.loc[self.table.main_variant].iloc[0]
        term = "alt_low_km:C(zone, Treatment('far'))[T.near]"
        self.assertAlmostEqual(main.alt_low_km_x_near_kmh, coefficients.loc[term, "estimate_kmh"], places=8)
        self.assertAlmostEqual(main.alt_low_km_ci_low, coefficients.loc[term, "ci_low_kmh"], places=8)
        # the built-in near interaction (95 - 60 = 35 km/h per 1,000 m below the knot) is inside the CI
        self.assertTrue(main.alt_low_km_ci_low < 35 < main.alt_low_km_ci_high)

class RebuildUnbufferedTests(PrepareFixture):
    """rebuild_unbuffered repeats prepare.py in memory with the buffer rows kept (mode own_zone)."""

    @staticmethod
    def state(icao24, lon):
        return [icao24, "T", "X", T0, T0, lon, 47.0, 1000., False, 100., 90., 0., None, 1000., None, False, 0, 3]

    def setUp(self):
        super().setUp()
        airports = pd.read_csv(self.root / "data/raw/airports/a.csv")
        neighbour = pd.DataFrame({"ident": ["NBR"], "name": ["Neighbour"], "latitude_deg": [47.0],
                                  "longitude_deg": [9.0], "elevation_ft": [100.0]})
        pd.concat([airports, neighbour]).to_csv(self.root / "data/raw/airports/a.csv", index=False)
        self.config["neighbour_airports"] = {"idents": ["NBR"], "radius_km": 15, "max_height_above_airport_m": 3000,
                                             "mode": "exclude"}
        # One aircraft above the main airport (near), one inside the neighbour's buffer, one far from both.
        self.snapshot("one", [self.state("aaaaaa", 8.0), self.state("bbbbbb", 9.0), self.state("cccccc", 10.4)],
                      NEW_BBOX)

    def test_buffer_rows_are_kept_in_their_own_zone_and_the_config_is_not_changed(self):
        original = copy.deepcopy(self.config)
        data = sensitivity.rebuild_unbuffered(self.root, self.config)
        self.assertEqual(self.config, original)  # mode stays "exclude" for the caller
        zones = dict(zip(data.icao24, data.zone))
        self.assertEqual(zones, {"aaaaaa": "near", "bbbbbb": "neighbour", "cccccc": "far"})

    def test_prepare_with_the_same_config_removes_the_buffer_rows(self):
        with self.run_prepare() as db:
            kept = {row[0] for row in db.execute("SELECT icao24 FROM observations")}
        self.assertEqual(kept, {"aaaaaa", "cccccc"})


if __name__ == "__main__":
    unittest.main()
