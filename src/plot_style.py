"""Shared figure helpers: one source line at the bottom of every report figure, and one way to save it.

Every figure of the notebooks and of src/ ends with `save_figure(fig, path, "opensky", "airports", ...)`.
The keys name the data sources the figure actually uses; the line is added below the lowest element of the
figure (title, axes, legend), so it never overlaps the plot. Wording of the sources follows docs/METADATA.md
and docs/WEATHER.md. Open-Meteo data is CC BY 4.0, which requires the attribution.
"""

from pathlib import Path

SOURCES = {
    "opensky": "OpenSky Network (own collection, 12 Nov-2 Dec 2026)",
    "airports": "OurAirports",
    "aircraft_db": "OpenSky aircraft database",
    "wind": "Open-Meteo (CC BY 4.0)",
}
FONT_SIZE = 7
# One colour per zone in every figure and map.
ZONE_COLORS = {"near": "#DD8452", "middle": "#55A868", "far": "#4C72B0", "neighbour": "#9CA3AF"}
# Display names only: the values in the database and the CSV files stay as they are.
CATEGORY_LABELS = {"Kurzstrecke": "Short-haul", "Regionaljet": "Regional jet", "Langstrecke": "Long-haul",
                   "Turboprop": "Turboprop", "Business-Jet": "Business jet", "Sonstige": "Other",
                   "Unbekannt": "Unknown"}
# Map background: swisstopo tiles need no key and also load from a local file (no referrer); attribution is mandatory.
MAP_TILES = "https://wmts.geo.admin.ch/1.0.0/ch.swisstopo.pixelkarte-grau/default/current/3857/{z}/{x}/{y}.jpeg"
MAP_ATTRIBUTION = '&copy; <a href="https://www.swisstopo.admin.ch">swisstopo</a>'
GAP_INCHES = 0.12


def source_line(*keys):
    """«Data: OpenSky Network (...), OurAirports»; unknown keys are an error, not silently dropped."""
    if not keys:
        raise ValueError("A figure needs at least one data source.")
    unknown = [key for key in keys if key not in SOURCES]
    if unknown:
        raise KeyError(f"Unknown source keys: {unknown}; known: {sorted(SOURCES)}")
    return "Data: " + ", ".join(SOURCES[key] for key in keys)


def add_source(fig, *keys):
    """Write the source line left-aligned under everything that is already on the figure."""
    fig.canvas.draw()
    box = fig.get_tightbbox(
        fig.canvas.get_renderer()
    )  # inches, includes titles and outside legends
    width, height = fig.get_size_inches()
    return fig.text(
        box.x0 / width,
        box.y0 / height - GAP_INCHES / height,
        source_line(*keys),
        fontsize=FONT_SIZE,
        color="#555555",
        ha="left",
        va="top",
    )


def save_figure(fig, path, *keys, dpi=160, facecolor="white"):
    """Add the source line and save with a tight bounding box (the line is part of the saved image)."""
    add_source(fig, *keys)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=dpi, facecolor=facecolor, bbox_inches="tight")


CHROME = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")


def screenshot_map(html_path, png_path, width=1400, height=1000, wait_ms=8000):
    """Save a Folium HTML map as PNG with headless Chrome (no extra Python package).

    The map tiles are loaded from the internet, so `wait_ms` gives the browser time to fetch them. Returns True
    if the PNG was written; False (with a printed reason) if Chrome is missing or the screenshot failed, so a
    notebook still runs on a machine without Chrome. Set the CHROME_BIN environment variable for another path.
    """
    import os
    import subprocess

    chrome = Path(os.environ.get("CHROME_BIN", CHROME))
    if not chrome.exists():
        print(f"Map screenshot skipped: Chrome not found at {chrome} (set CHROME_BIN).")
        return False
    html_path, png_path = Path(html_path).resolve(), Path(png_path)
    try:
        subprocess.run(
            [str(chrome), "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={width},{height}",
             f"--virtual-time-budget={wait_ms}", f"--screenshot={png_path.resolve()}", html_path.as_uri()],
            check=True, capture_output=True, timeout=120)
    except (subprocess.SubprocessError, OSError) as error:
        print(f"Map screenshot failed: {error}")
        return False
    return png_path.exists()
