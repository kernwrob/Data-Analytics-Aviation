"""CC-4: robust group tests for notebook 03 (#20), one observation per aircraft so the groups are independent.

1. Kruskal-Wallis test of ground speed across near / middle / far INSIDE each altitude band (config.json
   group_tests.altitude_bands_m, intervals (lower, upper] as in notebook 01). Per aircraft and band one randomly
   chosen observation (random_state=42), so every aircraft is in exactly one zone of a band. A band is tested only
   if every zone has at least inference.min_aircraft_per_level aircraft; skipped bands are listed with the reason.
   Effect size epsilon^2 = H / (n - 1); p-values are Holm-adjusted across the tested bands.
2. Chi-squared test of independence, aircraft category x zone, one row per aircraft: its zone is the zone with
   most of its observations (ties: the nearer zone). Category Unbekannt (no type data) is left out and counted;
   categories with an expected count below 5 in any zone are merged into Sonstige. Effect size Cramer's V.

Both refuse to run on fewer than seven observed UTC dates, like the models. Descriptive: no causal claim, and no
test between variables derived from the same quantity (e.g. speed bins vs. speed clusters).
"""
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency, kruskal

try:
    from .aircraft_metadata import OTHER, UNKNOWN
    from .features import KMH_PER_MS, ZONES, check_observed_dates
except ImportError:
    from aircraft_metadata import OTHER, UNKNOWN
    from features import KMH_PER_MS, ZONES, check_observed_dates

RANDOM_STATE = 42
MIN_EXPECTED = 5


def holm(p_values):
    """Holm step-down adjusted p-values (same order as the input), capped at 1."""
    p = np.asarray(p_values, dtype=float)
    order = np.argsort(p)
    adjusted = np.empty_like(p)
    running = 0.0
    for rank, index in enumerate(order):
        running = max(running, (len(p) - rank) * p[index])
        adjusted[index] = min(running, 1.0)
    return adjusted


def band_labels(edges):
    return [f"({int(low)}, {int(high)}]" for low, high in zip(edges[:-1], edges[1:])]


def one_per_aircraft_and_band(frame, edges):
    """One random observation (random_state=42) per aircraft and altitude band; rows outside all bands are dropped."""
    data = frame.loc[frame.zone.isin(ZONES)].copy()
    data["altitude_band_m"] = pd.cut(data.altitude_m, edges, labels=band_labels(edges))
    data = data.dropna(subset=["altitude_band_m", "velocity"])
    shuffled = data.sample(frac=1, random_state=RANDOM_STATE)
    return shuffled.drop_duplicates(["icao24", "altitude_band_m"]).sort_index()


def kruskal_by_band(frame, config):
    """One row per altitude band: n per zone, median speed per zone (km/h), H, p, Holm-adjusted p, epsilon^2."""
    check_observed_dates(frame)
    edges = config["group_tests"]["altitude_bands_m"]
    minimum = config["inference"]["min_aircraft_per_level"]
    sample = one_per_aircraft_and_band(frame, edges)
    rows = []
    for band in band_labels(edges):
        part = sample.loc[sample.altitude_band_m.eq(band)]
        groups = {zone: part.loc[part.zone.eq(zone), "velocity"] * KMH_PER_MS for zone in ZONES}
        row = {"altitude_band_m": band, "n_total": len(part)}
        for zone, speeds in groups.items():
            row[f"n_{zone}"] = len(speeds)
            row[f"median_kmh_{zone}"] = speeds.median() if len(speeds) else np.nan
        small = [zone for zone, speeds in groups.items() if len(speeds) < minimum]
        if small:
            row.update(tested=False, reason=f"fewer than {minimum} aircraft in {', '.join(small)}")
        elif part.velocity.nunique() < 2:
            row.update(tested=False, reason="no variation in speed")
        else:
            result = kruskal(*groups.values())
            row.update(tested=True, reason="", H=result.statistic, p_value=result.pvalue,
                       epsilon_squared=result.statistic / (len(part) - 1))
        rows.append(row)
    table = pd.DataFrame(rows)
    for column in ("H", "p_value", "epsilon_squared"):
        if column not in table:
            table[column] = np.nan
    tested = table.tested
    table["p_holm"] = np.nan
    if tested.any():
        table.loc[tested, "p_holm"] = holm(table.loc[tested, "p_value"])
    table["bands_tested"] = int(tested.sum())
    return table


def aircraft_zone(frame):
    """One row per aircraft: the zone with most observations (ties: the nearer zone) and its category."""
    data = frame.loc[frame.zone.isin(ZONES)]
    counts = data.groupby(["icao24", "zone"]).size().unstack(fill_value=0).reindex(columns=ZONES, fill_value=0)
    zone = counts.idxmax(axis=1)  # idxmax takes the first maximum, and ZONES is ordered near -> far
    category = data.groupby("icao24").aircraft_category.agg(lambda s: s.mode().iloc[0])
    return pd.DataFrame({"zone": zone, "aircraft_category": category}).reset_index()


def merge_rare_categories(table):
    """Merge categories whose expected count is below MIN_EXPECTED in any zone into Sonstige, smallest first."""
    table = table.copy()
    merged = []
    while len(table) > 2:
        _, _, _, expected = chi2_contingency(table)
        low = table.index[(expected < MIN_EXPECTED).any(axis=1)]
        candidates = [c for c in low if c != OTHER] or list(low)
        if not candidates:
            break
        if candidates == [OTHER] and OTHER in table.index:
            # Sonstige itself is too small: merge it with the next smallest category.
            others = table.drop(index=OTHER).sum(axis=1).sort_values()
            candidates = [others.index[0]]
        smallest = table.loc[candidates].sum(axis=1).idxmin()
        row = table.loc[smallest]
        table = table.drop(index=smallest)
        table.loc[OTHER] = (table.loc[OTHER] if OTHER in table.index else 0) + row
        merged.append(smallest)
    return table, merged


def chi2_category_zone(frame):
    """Chi-squared test aircraft category x zone (one row per aircraft) with Cramer's V; returns (result, counts)."""
    check_observed_dates(frame)
    aircraft = aircraft_zone(frame)
    unknown = int(aircraft.aircraft_category.eq(UNKNOWN).sum())
    known = aircraft.loc[aircraft.aircraft_category.ne(UNKNOWN)]
    table = pd.crosstab(known.aircraft_category, known.zone).reindex(columns=ZONES, fill_value=0)
    table, merged = merge_rare_categories(table)
    if table.shape[0] < 2:
        raise RuntimeError("Fewer than two aircraft categories left for the chi-squared test.")
    statistic, p_value, dof, expected = chi2_contingency(table)
    n = int(table.to_numpy().sum())
    cramers_v = np.sqrt(statistic / (n * (min(table.shape) - 1)))
    result = pd.DataFrame([{"chi2": statistic, "df": dof, "p_value": p_value, "n_aircraft": n,
                            "cramers_v": cramers_v, "categories": table.shape[0],
                            "min_expected": float(expected.min()), "unknown_aircraft_excluded": unknown,
                            "merged_into_sonstige": "; ".join(merged)}])
    counts = table.rename_axis("aircraft_category").reset_index()
    for zone in ZONES:
        counts[f"expected_{zone}"] = expected[:, ZONES.index(zone)]
    return result, counts
