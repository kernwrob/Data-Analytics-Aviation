"""Secondary, descriptive analysis of notebook 03: Spearman correlation of altitude and ground speed per UTC day.

Every observed UTC date is shown, so no day can be picked for its result (docs/DECISIONS.md, 29.12.2026). Each
aircraft counts once per day, with its earliest position of that day, in the zone of that position (near or far;
an aircraft first seen in the middle ring is in neither). A day and zone is tested
with at least `MIN_AIRCRAFT` aircraft and some variation in both values. p-values are Holm-adjusted across all
tests. Separate p-values do not test whether the near and far relationships differ (that is hypothesis 1).
"""
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

try:
    from .group_tests import holm
except ImportError:
    from group_tests import holm

MIN_AIRCRAFT = 20
ZONES = ("near", "far")


def spearman_by_day(frame):
    """One row per UTC date and zone: aircraft, rho, p-value, Holm-adjusted p-value, or why it was not tested."""
    one = (frame.sort_values("observed_at_utc", kind="stable").drop_duplicates(["date_utc", "icao24"]))
    rows = []
    for day in sorted(one.date_utc.unique()):
        for zone in ZONES:
            part = one.loc[one.date_utc.eq(day) & one.zone.eq(zone)].dropna(subset=["altitude_m", "velocity"])
            row = {"date_utc": day, "zone": zone, "n_aircraft": len(part), "spearman_rho": np.nan,
                   "p_value": np.nan, "tested": False}
            if len(part) >= MIN_AIRCRAFT and part.altitude_m.nunique() > 1 and part.velocity.nunique() > 1:
                result = spearmanr(part.altitude_m, part.velocity)
                row.update(spearman_rho=result.statistic, p_value=result.pvalue, tested=True)
            rows.append(row)
    table = pd.DataFrame(rows)
    table["p_holm"] = np.nan
    if table.tested.any():
        table.loc[table.tested, "p_holm"] = holm(table.loc[table.tested, "p_value"])
    return table


def spearman_summary(table):
    """Minimum, median and maximum of rho per zone over the tested days."""
    tested = table.loc[table.tested]
    return (tested.groupby("zone").spearman_rho.agg(days="count", rho_min="min", rho_median="median", rho_max="max")
            .reindex(ZONES).reset_index())
