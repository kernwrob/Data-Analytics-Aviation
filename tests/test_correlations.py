"""Offline checks for the Spearman analysis per UTC day (src/correlations.py)."""
import unittest

import pandas as pd

from src import correlations


def day_frame(date, zone, n, sign=1.0, prefix=None):
    """n aircraft with speed strictly increasing (sign=1) or decreasing (sign=-1) with altitude."""
    prefix = prefix or f"{date}-{zone}"
    return pd.DataFrame({"icao24": [f"{prefix}-{i}" for i in range(n)], "date_utc": date, "zone": zone,
                         "observed_at_utc": pd.Timestamp(date, tz="UTC"),
                         "altitude_m": [100.0 * i for i in range(n)],
                         "velocity": [200.0 + sign * i for i in range(n)]})


class SpearmanByDayTests(unittest.TestCase):
    def test_every_day_and_zone_is_listed_and_holm_adjusted(self):
        data = pd.concat([day_frame("2026-11-12", "near", 25), day_frame("2026-11-12", "far", 25, sign=-1),
                          day_frame("2026-11-13", "near", 25), day_frame("2026-11-13", "far", 5)])
        table = correlations.spearman_by_day(data)
        self.assertEqual(len(table), 4)
        self.assertEqual(table.spearman_rho.round(6).tolist()[:3], [1.0, -1.0, 1.0])
        small = table.iloc[3]
        self.assertFalse(small.tested)
        self.assertEqual(small.n_aircraft, 5)
        self.assertTrue(pd.isna(small.p_holm))
        tested = table.loc[table.tested]
        self.assertTrue((tested.p_holm >= tested.p_value).all())

    def test_only_the_earliest_position_of_an_aircraft_counts(self):
        early = day_frame("2026-11-12", "near", 25)
        late = early.assign(observed_at_utc=pd.Timestamp("2026-11-12 12:00", tz="UTC"), zone="far",
                            velocity=early.velocity.to_numpy()[::-1])
        table = correlations.spearman_by_day(pd.concat([late, early])).set_index("zone")
        self.assertEqual(table.loc["near", "n_aircraft"], 25)
        self.assertEqual(table.loc["far", "n_aircraft"], 0)
        self.assertAlmostEqual(table.loc["near", "spearman_rho"], 1.0)

    def test_summary_gives_minimum_median_and_maximum_per_zone(self):
        data = pd.concat([day_frame("2026-11-12", "near", 25), day_frame("2026-11-13", "near", 25, sign=-1),
                          day_frame("2026-11-14", "near", 25)])
        summary = correlations.spearman_summary(correlations.spearman_by_day(data)).set_index("zone")
        self.assertEqual(summary.loc["near", "days"], 3)
        self.assertAlmostEqual(summary.loc["near", "rho_min"], -1.0)
        self.assertAlmostEqual(summary.loc["near", "rho_median"], 1.0)
        self.assertTrue(pd.isna(summary.loc["far", "rho_median"]))


if __name__ == "__main__":
    unittest.main()
