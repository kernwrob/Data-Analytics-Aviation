"""Ground speed by aircraft category inside fixed altitude bands (notebook 01, descriptive only).

One value per aircraft: repeated positions of one aircraft are not independent, so each aircraft enters a group
with the median of its own observations. `icao24` is only the grouping key, never a variable.
"""

import pandas as pd

# Left-closed bands in metres, on the same edges as the other altitude-band tables of notebook 01.
ALTITUDE_BANDS = ((1000, 3000), (9000, 11000))
MIN_AIRCRAFT = 20


def band_label(low, high):
    return f"{low}-{high} m"


def aircraft_medians(observations, by=()):
    """Median ground speed (km/h) per band, category, the extra `by` columns and aircraft.

    `observations` needs icao24, aircraft_category, altitude_m, velocity (m/s) and the `by` columns. Rows outside
    every band are dropped.
    """
    parts = []
    for low, high in ALTITUDE_BANDS:
        inside = observations[(observations.altitude_m >= low) & (observations.altitude_m < high)]
        parts.append(inside.assign(altitude_band=band_label(low, high), speed_kmh=inside.velocity * 3.6))
    keys = ["altitude_band", "aircraft_category", *by, "icao24"]
    return pd.concat(parts).groupby(keys, as_index=False).speed_kmh.median()


def summarise(medians, by=()):
    """Number of aircraft and median of the per-aircraft medians for every group."""
    keys = ["altitude_band", "aircraft_category", *by]
    table = medians.groupby(keys, as_index=False).agg(aircraft=("icao24", "size"),
                                                      median_speed_kmh=("speed_kmh", "median"))
    return table.assign(below_min_aircraft=table.aircraft < MIN_AIRCRAFT)
