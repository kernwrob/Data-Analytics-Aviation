"""Overview figure «source -> join key -> join type -> rows lost / gained» (criterion 2, integration of sources).

    python src/integration_overview.py

Reads the audit tables written by src/prepare.py (data/processed/integration_audit.csv,
metadata_integration_audit.csv, weather_integration_audit.csv) and writes
    outputs/figures/integration_overview.png
    outputs/tables/integration_overview.csv     the numbers behind the figure, one row per source
Nothing is recomputed: every number is copied from an audit table, so the figure cannot disagree with them.
"""

from pathlib import Path

import pandas as pd

try:
    from .plot_style import CATEGORY_LABELS, save_figure
except ImportError:
    from plot_style import CATEGORY_LABELS, save_figure

ROOT = Path(__file__).resolve().parents[1]
COLUMNS = [
    "source",
    "join_key",
    "join_type",
    "rows_in",
    "rows_out",
    "lost",
    "unmatched",
    "gained",
    "note",
]
# Cleaning stages of the OpenSky snapshots (integration_audit.csv) and the label shown for them.
OPENSKY_STAGES = {
    "current_bbox": "older bounding box",
    "collection_windows": "outside the windows",
    "excluded_periods": "excluded sleep period",
    "airborne": "on the ground",
    "required_fields_present": "required field missing",
    "valid_and_fresh": "stale or invalid position",
    "plausible_altitude": "implausible values",
    "plausible_speed": "implausible values",
    "plausible_vertical_rate": "implausible values",
}


def number(value):
    return f"{int(round(value)):,}"


def stage_value(audit, stage, column):
    return audit.loc[audit.stage.eq(stage), column].iloc[0]


def opensky_note(audit, top=3):
    """The largest removal reasons of the cleaning chain, merged by label; the rest is counted as «other»."""
    lost = {}
    for stage, label in OPENSKY_STAGES.items():
        if stage in set(audit.stage):
            lost[label] = lost.get(label, 0) + int(stage_value(audit, stage, "lost"))
    ranked = sorted(lost.items(), key=lambda item: -item[1])
    shown = [f"{label} {number(count)}" for label, count in ranked[:top] if count]
    rest = sum(count for _, count in ranked[top:])
    return "; ".join(shown + ([f"other {number(rest)}"] if rest else []))


def overview_rows(audit, metadata_audit, weather_audit):
    """One row per source in the order of the pipeline; rows_out of one row is rows_in of the next."""
    raw = int(stage_value(audit, "raw_all_snapshots", "rows"))
    after_clean = int(stage_value(audit, "unique_aircraft_position_timestamp", "rows"))
    after_buffer = int(stage_value(audit, "neighbour_airport_buffer", "rows"))
    meta, wind = metadata_audit.iloc[0], weather_audit.iloc[0]
    return pd.DataFrame(
        [
            {
                "source": "OpenSky states (REST, own collection)",
                "join_key": "—  (base table: icao24 + time_position)",
                "join_type": "snapshots selected and cleaned",
                "rows_in": raw,
                "rows_out": after_clean,
                "lost": raw - after_clean,
                "unmatched": 0,
                "gained": 0,
                "note": opensky_note(audit),
            },
            {
                "source": "OurAirports (3 main + 10 neighbour airports)",
                "join_key": "distance to the nearest main airport (haversine)",
                "join_type": "row-preserving; neighbour buffer removes rows",
                "rows_in": after_clean,
                "rows_out": after_buffer,
                "lost": after_clean - after_buffer,
                "unmatched": int(stage_value(audit, "airport_join", "unmatched")),
                "gained": int(stage_value(audit, "airport_join", "gained")),
                "note": "lost = rows in the neighbour buffer",
            },
            {
                "source": "OpenSky aircraft database",
                "join_key": "icao24",
                "join_type": "left join, unmatched kept",
                "rows_in": int(meta.observations_before),
                "rows_out": int(meta.observations_after),
                "lost": int(meta.lost),
                "unmatched": int(meta.unmatched_observations),
                "gained": int(meta.gained),
                "note": f"{meta.observation_match_fraction:.1%} of the rows matched; unmatched = category «Unbekannt»",
            },
            {
                "source": "Open-Meteo wind (model grid, 11 pressure levels)",
                "join_key": "hour + 0.5° grid cell; interpolated to the altitude",
                "join_type": "left join, unmatched kept",
                "rows_in": int(wind.observations),
                "rows_out": int(wind.observations),
                "lost": 0,
                "unmatched": int(wind.observations - wind.matched_observations),
                "gained": 0,
                "note": f"{wind.match_fraction:.1%} matched; {wind.interpolated_share:.1%} interpolated between levels",
            },
        ],
        columns=COLUMNS,
    )


def overview_figure(rows, path):
    import textwrap

    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    # (title, x position, characters per line); text is wrapped by hand because matplotlib's wrap ignores neighbours.
    columns = [("Source", 0.012, 26), ("Join key", 0.27, 30), ("Join type", 0.50, 28),
               ("Rows in → out", 0.69, 30), ("Lost / unmatched / gained", 0.84, 30)]
    count = len(rows)
    fig, ax = plt.subplots(figsize=(15, 1.45 * count + 1.0))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, count + 0.35)
    ax.axis("off")
    for title, x, _ in columns:
        ax.text(x, count + 0.12, title, fontsize=11, fontweight="bold", va="center")
    for index, row in enumerate(rows.itertuples()):
        y = count - index - 0.5
        ax.add_patch(FancyBboxPatch((0.005, y - 0.4), 0.99, 0.8, boxstyle="round,pad=0.003,rounding_size=0.01",
                                    facecolor="#F3F4F6", edgecolor="#9CA3AF", linewidth=0.8))
        cells = [row.source, row.join_key, row.join_type, f"{number(row.rows_in)} → {number(row.rows_out)}",
                 f"lost {number(row.lost)}\nunmatched {number(row.unmatched)}\ngained {number(row.gained)}"]
        for position, ((_, x, width), text) in enumerate(zip(columns, cells)):
            wrapped = "\n".join(textwrap.fill(line, width) for line in text.split("\n"))
            ax.text(x, y + 0.1, wrapped, fontsize=10.5 if position in (0, 3) else 9.5,
                    fontweight="bold" if position == 0 else "normal", va="center", linespacing=1.3)
        ax.text(0.012, y - 0.29, row.note.replace("«Unbekannt»", f"«{CATEGORY_LABELS['Unbekannt']}»"), fontsize=8.5, color="#374151", va="center")
        if index < count - 1:
            ax.add_patch(FancyArrowPatch((0.75, y - 0.42), (0.75, y - 0.58), arrowstyle="-|>", mutation_scale=14,
                                         color="#6B7280"))
    fig.suptitle("Data integration: sources, join keys and rows lost or gained at each step", fontsize=14,
                 fontweight="bold")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.9, bottom=0.02)
    save_figure(fig, path, "opensky", "airports", "aircraft_db", "wind")
    plt.close(fig)


def main():
    import matplotlib

    matplotlib.use("Agg")
    processed = ROOT / "data/processed"
    rows = overview_rows(
        pd.read_csv(processed / "integration_audit.csv"),
        pd.read_csv(processed / "metadata_integration_audit.csv"),
        pd.read_csv(processed / "weather_integration_audit.csv"),
    )
    (ROOT / "outputs/tables").mkdir(parents=True, exist_ok=True)
    rows.to_csv(ROOT / "outputs/tables/integration_overview.csv", index=False)
    overview_figure(rows, ROOT / "outputs/figures/integration_overview.png")
    print(rows.drop(columns=["join_key", "join_type", "note"]).to_string(index=False))


if __name__ == "__main__":
    main()
