"""CC-12: sensitivity of the core near-vs-far effect to the zone thresholds and the neighbour-airport buffer (#50).

The core effect is the CC-8 interaction of altitude x zone (near vs. the far reference) in the main OLS model
(src/inference.py, same formula, standard errors clustered by aircraft). It is refitted for every pair in
config.json sensitivity.zone_thresholds_km (e.g. 20/50, 30/60, 40/80 km), each with and without the buffer
around the neighbouring airports. The main thresholds near_km / far_km in config.json are never changed here.

The buffer is applied by prepare.py before the database is written, and it depends on the zone (the near zone
takes precedence), so the buffered rows are not in the database. rebuild_unbuffered() therefore repeats the
cleaning of prepare.py in memory with neighbour_airports.mode = "own_zone" (rows kept, nothing written); each
variant then reassigns the zone from distance_km and applies the buffer rule again (or not).
"""
import copy
import json

import numpy as np
import pandas as pd

try:
    from . import prepare
    from .plot_style import save_figure
    from .inference import ZONE_FACTOR, fit_clustered, formulas, inference_frame, interaction_name, wald_interaction
    from .features import altitude_terms
except ImportError:
    import prepare
    from plot_style import save_figure
    from inference import ZONE_FACTOR, fit_clustered, formulas, inference_frame, interaction_name, wald_interaction
    from features import altitude_terms


def rebuild_unbuffered(root, config):
    """Cleaned observations as in prepare.py, but with the neighbour-buffer rows kept (mode own_zone)."""
    config = copy.deepcopy(config)
    config["neighbour_airports"]["mode"] = "own_zone"
    paths = sorted((root / "data/raw/opensky").glob("*.json"))
    kept, _ = prepare.select_snapshots(paths, root, config)
    airport_raw = pd.read_csv(sorted((root / "data/raw/airports").glob("*.csv"))[0])
    data, _, _, _ = prepare.clean_and_join(prepare.read_states(kept), airport_raw, config)
    return data


def assign_zone(distance_km, near_km, far_km):
    """near <= near_km, far >= far_km, middle in between (same rule as prepare.py)."""
    return pd.Series(np.select([distance_km.le(near_km), distance_km.ge(far_km)], ["near", "far"], default="middle"),
                     index=distance_km.index)


def variant_frame(data, near_km, far_km, neighbours, buffer):
    """Rows of one variant: zone from distance_km; with buffer, rows inside the neighbour buffer and not near are
    dropped (prepare.py rule). Returns (rows, number of rows removed by the buffer)."""
    frame = data.copy()
    frame["zone"] = assign_zone(frame.distance_km, near_km, far_km)
    if not buffer:
        return frame, 0
    buffered = (frame.neighbour_distance_km.le(neighbours["radius_km"]) &
                frame.neighbour_height_m.le(neighbours["max_height_above_airport_m"]) & frame.zone.ne("near"))
    return frame.loc[~buffered].reset_index(drop=True), int(buffered.sum())


def core_effect(frame, config):
    """Near x altitude interaction per altitude segment (estimate, 95 % CI, p) and the near-vs-far Wald test."""
    data = inference_frame(frame, config)
    terms = altitude_terms(config)
    result = fit_clustered(formulas(config)["main"], data)
    names = list(result.params.index)
    ci = result.conf_int(0.05)
    row = {"n_observations": int(result.nobs), "n_aircraft": data.icao24.nunique(),
           **{f"n_{zone}": int(data.zone.eq(zone).sum()) for zone in ("near", "middle", "far")}}
    for term in terms:
        name = interaction_name(names, term, ZONE_FACTOR, "near")
        row.update({f"{term}_x_near_kmh": result.params[name], f"{term}_ci_low": ci.loc[name, 0],
                    f"{term}_ci_high": ci.loc[name, 1], f"{term}_p": result.pvalues[name]})
    wald = wald_interaction(result, terms, ZONE_FACTOR, ["near"], "near vs far")
    row.update({"wald_F": wald["F"], "wald_p": wald["p_value"]})
    return row


def sensitivity_table(data, config):
    """One row per threshold pair x buffer (on/off); data must contain the buffer rows (rebuild_unbuffered)."""
    neighbours = config["neighbour_airports"]
    rows = []
    for near_km, far_km in config["sensitivity"]["zone_thresholds_km"]:
        for buffer in (True, False):
            frame, removed = variant_frame(data, near_km, far_km, neighbours, buffer)
            main = (near_km, far_km) == (config["near_km"], config["far_km"]) and buffer
            rows.append({"near_km": near_km, "far_km": far_km, "buffer": buffer, "main_variant": main,
                         "buffer_rows_removed": removed, **core_effect(frame, config)})
    return pd.DataFrame(rows)


def effect_figure(table, path, config):
    """Near x altitude interaction with 95 % CI per variant, one panel per altitude segment."""
    import matplotlib.pyplot as plt
    terms = altitude_terms(config)
    labels = [f"{r.near_km}/{r.far_km} km\n{'with' if r.buffer else 'without'} buffer" for r in table.itertuples()]
    fig, axes = plt.subplots(1, len(terms), figsize=(6 * len(terms), 4.5), squeeze=False)
    for ax, term in zip(axes[0], terms):
        estimate = table[f"{term}_x_near_kmh"]
        error = np.vstack([estimate - table[f"{term}_ci_low"], table[f"{term}_ci_high"] - estimate])
        colors = np.where(table.main_variant, "#B03030", "#4C72B0")
        x = np.arange(len(table))
        for i in x:
            ax.errorbar(i, estimate.iloc[i], yerr=error[:, [i]], fmt="o", color=colors[i], capsize=4)
        ax.axhline(0, color="grey", linewidth=0.8)
        ax.set_xticks(x, labels, fontsize=8)
        ax.set_ylabel("Interaction near × altitude (km/h per 1,000 m)")
        ax.set_title({"alt_low_km": "below the knot", "alt_high_km": "above the knot"}.get(term, term))
    fig.suptitle("Sensitivity: near vs. far interaction (red = main variant 30/60 km with buffer)")
    fig.tight_layout()
    save_figure(fig, path, "opensky", "airports")
    plt.close(fig)


if __name__ == "__main__":
    ROOT = prepare.ROOT
    settings = json.loads((ROOT / "config.json").read_text())
    print(sensitivity_table(rebuild_unbuffered(ROOT, settings), settings).round(3).to_string(index=False))
