"""CC-11: k-means on standardised features for notebook 03 (#21). Descriptive only, never a model input.

Two variants, both with k = 2..6, KMeans(n_init=10, random_state=42), inertia and a silhouette on a fixed sample:
A. Points: altitude_m, velocity, vertical_rate of every observation (rows without a vertical rate are dropped
   and counted). Clusters can be read cautiously as possible flight phases.
B. Profiles per aircraft and UTC day (at least MIN_POSITIONS positions): median altitude, median speed, median
   |vertical rate|, share of positions in the near zone, median distance to the nearest main airport. Clusters
   can be read cautiously as possible aircraft types or flight patterns.
The k for the description follows a rule fixed before looking: highest silhouette, ties -> smaller k. Cross tables
(cluster x category / zone / flight phase) are written for EVERY k, so another k can be inspected without choosing
it afterwards. Flight phase is derived from vertical_rate, so cluster x flight phase is descriptive, never a test.
"""
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

try:
    from .features import KMH_PER_MS, ZONES
except ImportError:
    from features import KMH_PER_MS, ZONES

RANDOM_STATE = 42
K_RANGE = range(2, 7)
SILHOUETTE_SAMPLE = 5000
MIN_POSITIONS = 3
POINT_FEATURES = ["altitude_m", "speed_kmh", "vertical_rate"]
PROFILE_FEATURES = ["median_altitude_m", "median_speed_kmh", "median_abs_vertical_rate", "near_share",
                    "median_distance_km"]


def point_frame(frame):
    """Observations of the three zones with a vertical rate; returns (points, rows dropped for a missing rate)."""
    data = frame.loc[frame.zone.isin(ZONES)].copy()
    data["speed_kmh"] = data.velocity * KMH_PER_MS
    kept = data.dropna(subset=POINT_FEATURES)
    return kept.reset_index(drop=True), len(data) - len(kept)


def aircraft_day_profiles(frame, min_positions=MIN_POSITIONS):
    """One row per aircraft and UTC day with the profile features, its majority zone (ties: the nearer zone) and
    category; returns (profiles, number of profiles dropped for too few positions)."""
    data = frame.loc[frame.zone.isin(ZONES)].copy()
    data["speed_kmh"] = data.velocity * KMH_PER_MS
    data["abs_vertical_rate"] = data.vertical_rate.abs()
    data["is_near"] = data.zone.eq("near")
    keys = ["icao24", "date_utc"]
    grouped = data.groupby(keys)
    profiles = grouped.agg(positions=("icao24", "size"), median_altitude_m=("altitude_m", "median"),
                           median_speed_kmh=("speed_kmh", "median"),
                           median_abs_vertical_rate=("abs_vertical_rate", "median"),
                           near_share=("is_near", "mean"), median_distance_km=("distance_km", "median"),
                           aircraft_category=("aircraft_category", lambda s: s.mode().iloc[0]))
    counts = data.groupby(keys + ["zone"]).size().unstack(fill_value=0).reindex(columns=ZONES, fill_value=0)
    profiles["zone"] = counts.idxmax(axis=1)  # first maximum; ZONES is ordered near -> far
    enough = profiles.positions.ge(min_positions)
    profiles = profiles.loc[enough].dropna(subset=PROFILE_FEATURES).reset_index()
    return profiles, int((~enough).sum())


def fit_kmeans(table, features):
    """k-means for k = 2..6 on standardised features: (diagnostics, labels per k, centroids per k)."""
    if len(table) < max(K_RANGE) * 10:
        raise RuntimeError(f"Too few rows ({len(table)}) for k-means with k up to {max(K_RANGE)}.")
    scaler = StandardScaler()
    scaled = scaler.fit_transform(table[features])
    rng = np.random.default_rng(RANDOM_STATE)
    sample = rng.choice(len(scaled), size=min(SILHOUETTE_SAMPLE, len(scaled)), replace=False)
    rows, labels, centroids = [], {}, {}
    for k in K_RANGE:
        model = KMeans(n_clusters=k, n_init=10, random_state=RANDOM_STATE).fit(scaled)
        labels[k] = model.labels_
        silhouette = silhouette_score(scaled[sample], model.labels_[sample])
        rows.append({"k": k, "inertia": model.inertia_, "silhouette": silhouette,
                     "rows": len(table), "silhouette_sample": len(sample)})
        centre = pd.DataFrame(scaler.inverse_transform(model.cluster_centers_), columns=features)
        centre.insert(0, "cluster", range(k))
        centre.insert(0, "k", k)
        centre["n"] = np.bincount(model.labels_, minlength=k)
        centre["share"] = centre.n / len(table)
        centroids[k] = centre
    diagnostics = pd.DataFrame(rows)
    best = diagnostics.sort_values(["silhouette", "k"], ascending=[False, True]).k.iloc[0]
    diagnostics["chosen"] = diagnostics.k.eq(best)
    return diagnostics, labels, pd.concat(centroids.values(), ignore_index=True)


def cross_tables(table, labels, columns):
    """Long table: k, cluster, variable, level, count, share of the cluster (for every k and every column)."""
    parts = []
    for k, label in labels.items():
        for column in columns:
            counts = pd.crosstab(label, table[column].to_numpy()).stack().rename("count").reset_index()
            counts.columns = ["cluster", "level", "count"]
            counts["share_of_cluster"] = counts["count"] / counts.groupby("cluster")["count"].transform("sum")
            counts.insert(0, "variable", column)
            counts.insert(0, "k", k)
            parts.append(counts)
    return pd.concat(parts, ignore_index=True)


def cluster_points(frame):
    """Variant A: (diagnostics incl. rows dropped without vertical rate, centroids, cross tables, points with
    the cluster of the chosen k)."""
    points, dropped = point_frame(frame)
    diagnostics, labels, centroids = fit_kmeans(points, POINT_FEATURES)
    crosstab = cross_tables(points, labels, ["aircraft_category", "zone", "flight_phase"])
    best = int(diagnostics.loc[diagnostics.chosen, "k"].iloc[0])
    points = points.assign(cluster=labels[best])
    return diagnostics.assign(rows_dropped_no_vertical_rate=dropped), centroids, crosstab, points


def cluster_profiles(frame, min_positions=MIN_POSITIONS):
    """Variant B: (diagnostics incl. profiles dropped for too few positions, centroids, cross tables, profiles with
    the cluster of the chosen k)."""
    profiles, dropped = aircraft_day_profiles(frame, min_positions)
    diagnostics, labels, centroids = fit_kmeans(profiles, PROFILE_FEATURES)
    crosstab = cross_tables(profiles, labels, ["aircraft_category", "zone"])
    best = int(diagnostics.loc[diagnostics.chosen, "k"].iloc[0])
    profiles = profiles.assign(cluster=labels[best])
    return diagnostics.assign(profiles_dropped_few_positions=dropped), centroids, crosstab, profiles
