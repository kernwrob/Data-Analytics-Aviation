"""Offline checks for CC-11 (src/clusters.py): k-means on points and on aircraft-day profiles."""
import unittest

import numpy as np
import pandas as pd
from src import clusters


def three_phase_points(n_per_group=400, seed=0):
    """Three well separated point groups: low/slow/climbing, mid/descending, high/fast/level."""
    rng = np.random.default_rng(seed)
    centres = [(1000, 300, 10), (5000, 550, -8), (11000, 850, 0)]
    rows = []
    for group, (alt, kmh, rate) in enumerate(centres):
        for i in range(n_per_group):
            rows.append({"icao24": f"{group}{i:05d}", "date_utc": "2026-11-13", "zone": ["near", "middle", "far"][group],
                         "altitude_m": rng.normal(alt, 300), "velocity": rng.normal(kmh, 20) / 3.6,
                         "vertical_rate": rng.normal(rate, 1), "distance_km": 20.0 + 30 * group,
                         "aircraft_category": "Kurzstrecke", "flight_phase": "level"})
    return pd.DataFrame(rows)


class PointClusterTests(unittest.TestCase):
    def test_separated_groups_give_highest_silhouette_at_k3_and_are_reproducible(self):
        data = three_phase_points()
        data.loc[0, "vertical_rate"] = np.nan
        diagnostics, centroids, crosstab, points = clusters.cluster_points(data)
        self.assertEqual(diagnostics.loc[diagnostics.chosen, "k"].tolist(), [3])
        self.assertEqual(diagnostics.rows_dropped_no_vertical_rate.iloc[0], 1)
        self.assertEqual(diagnostics.k.tolist(), [2, 3, 4, 5, 6])
        self.assertTrue(diagnostics.inertia.is_monotonic_decreasing)
        k3 = centroids.loc[centroids.k.eq(3)].sort_values("altitude_m")
        np.testing.assert_allclose(k3.speed_kmh, [300, 550, 850], atol=10)
        self.assertEqual(k3.n.sum(), len(data) - 1)
        again = clusters.cluster_points(data)[0]
        pd.testing.assert_frame_equal(diagnostics, again)
        # every cross table of one k and one variable counts every point once
        totals = crosstab.groupby(["k", "variable"])["count"].sum()
        self.assertTrue(totals.eq(len(data) - 1).all())
        zone_k3 = crosstab.loc[crosstab.k.eq(3) & crosstab.variable.eq("zone")]
        self.assertTrue(zone_k3.loc[zone_k3["count"] > 0, "share_of_cluster"].eq(1.0).all())
        self.assertEqual(len(points), len(data) - 1)

    def test_too_few_rows_are_refused(self):
        with self.assertRaisesRegex(RuntimeError, "Too few rows"):
            clusters.cluster_points(three_phase_points(n_per_group=5))


class ProfileTests(unittest.TestCase):
    def test_profile_features_and_minimum_positions(self):
        frame = pd.DataFrame({
            "icao24": ["a"] * 4 + ["b"] * 2,
            "date_utc": ["2026-11-13"] * 6,
            "zone": ["near", "near", "far", "far", "far", "far"],
            "altitude_m": [1000, 2000, 9000, 10000, 5000, 5000],
            "velocity": [100, 120, 220, 230, 200, 200],
            "vertical_rate": [10, -5, np.nan, 0, 1, 1],
            "distance_km": [10, 20, 70, 80, 90, 90],
            "aircraft_category": ["Kurzstrecke"] * 4 + ["Langstrecke"] * 2})
        profiles, dropped = clusters.aircraft_day_profiles(frame)
        self.assertEqual(dropped, 1)  # b has only 2 positions
        row = profiles.set_index("icao24").loc["a"]
        self.assertEqual((row.positions, row.near_share, row.median_abs_vertical_rate), (4, 0.5, 5.0))
        self.assertEqual((row.median_altitude_m, row.median_distance_km), (5500.0, 45.0))
        self.assertAlmostEqual(row.median_speed_kmh, 170 * 3.6)
        self.assertEqual(row.zone, "near")  # tie 2:2 -> nearer zone

    def test_profile_clusters_on_separated_aircraft(self):
        data = three_phase_points(n_per_group=60)
        data = pd.concat([data.assign(altitude_m=data.altitude_m + d) for d in (0, 50, 100)], ignore_index=True)
        diagnostics, centroids, crosstab, profiles = clusters.cluster_profiles(data)
        self.assertEqual(len(profiles), 180)
        self.assertEqual(diagnostics.loc[diagnostics.chosen, "k"].tolist(), [3])
        self.assertEqual(diagnostics.profiles_dropped_few_positions.iloc[0], 0)
        self.assertEqual(set(crosstab.variable), {"aircraft_category", "zone"})


if __name__ == "__main__":
    unittest.main()
