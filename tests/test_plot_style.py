"""Offline tests for the shared figure helpers and the integration overview (synthetic audit tables)."""
import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from src import integration_overview, plot_style  # noqa: E402


def synthetic_audits():
    audit = pd.DataFrame({
        "stage": ["raw_all_snapshots", "current_bbox", "collection_windows", "excluded_periods", "raw", "airborne",
                  "required_fields_present", "valid_and_fresh", "plausible_altitude", "plausible_speed",
                  "plausible_vertical_rate", "unique_aircraft_position_timestamp", "airport_join",
                  "neighbour_airport_buffer"],
        "rows": [1000, 990, 980, 950, 950, 600, 590, 560, 560, 559, 558, 558, 558, 500],
        "lost": [0, 10, 10, 30, 0, 350, 10, 30, 0, 1, 1, 0, 0, 58],
        "unmatched": [None] * 12 + [0.0, None],
        "gained": [None] * 12 + [0.0, None],
    })
    metadata = pd.DataFrame([{"observations_before": 500, "observations_after": 500, "unmatched_observations": 50,
                              "observation_match_fraction": 0.9, "gained": 0, "lost": 0}])
    weather = pd.DataFrame([{"observations": 500, "matched_observations": 500, "match_fraction": 1.0,
                             "interpolated_share": 0.99}])
    return audit, metadata, weather


class MapTilesTest(unittest.TestCase):
    def test_every_notebook_map_uses_the_swisstopo_tiles(self):
        notebook = Path(__file__).resolve().parents[1] / "notebooks/01_data_and_eda.ipynb"
        code = "".join("".join(cell["source"]) for cell in json.loads(notebook.read_text())["cells"])
        self.assertEqual(code.count("folium.Map("), code.count("folium.Map(tiles=MAP_TILES, attr=MAP_ATTRIBUTION, "))
        self.assertEqual(code.count("folium.Map("), code.count("control_scale=True"))
        self.assertNotIn("OpenStreetMap", code)
        self.assertIn("swisstopo", plot_style.MAP_ATTRIBUTION)


class SourceLineTest(unittest.TestCase):
    def test_lists_only_requested_sources(self):
        line = plot_style.source_line("opensky", "wind")
        self.assertIn("OpenSky Network", line)
        self.assertIn("Open-Meteo (CC BY 4.0)", line)
        self.assertNotIn("OurAirports", line)

    def test_unknown_or_missing_source_is_an_error(self):
        with self.assertRaises(KeyError):
            plot_style.source_line("opensky", "unknown")
        with self.assertRaises(ValueError):
            plot_style.source_line()

    def test_save_figure_writes_a_png_with_the_source_line(self):
        fig, ax = plt.subplots(figsize=(4, 3))
        ax.plot([0, 1], [0, 1])
        ax.set_xlabel("x")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sub" / "figure.png"
            plot_style.save_figure(fig, path, "opensky")
            self.assertGreater(path.stat().st_size, 1000)
        texts = [t.get_text() for t in fig.texts]
        self.assertEqual(texts, [plot_style.source_line("opensky")])
        plt.close(fig)

    def test_screenshot_is_skipped_without_chrome(self):
        with mock.patch.dict(os.environ, {"CHROME_BIN": "/nonexistent/chrome"}), contextlib.redirect_stdout(io.StringIO()):
            self.assertFalse(plot_style.screenshot_map("map.html", "map.png"))


class IntegrationOverviewTest(unittest.TestCase):
    def test_rows_chain_and_numbers_come_from_the_audits(self):
        rows = integration_overview.overview_rows(*synthetic_audits())
        self.assertEqual(list(rows.columns), integration_overview.COLUMNS)
        self.assertEqual(list(rows.rows_in[1:]), list(rows.rows_out[:-1]))  # each step starts where the last ended
        self.assertEqual(rows.loc[0, "rows_in"], 1000)
        self.assertEqual(rows.loc[0, "lost"], 1000 - 558)
        self.assertEqual(rows.loc[1, "lost"], 58)
        self.assertEqual(rows.loc[2, "unmatched"], 50)
        self.assertEqual(rows.loc[3, "unmatched"], 0)
        # The same removals as in the audit: sum of the stage losses of the OpenSky step.
        self.assertEqual(rows.loc[0, "lost"], 10 + 10 + 30 + 350 + 10 + 30 + 0 + 1 + 1)

    def test_note_names_the_largest_reasons(self):
        note = integration_overview.opensky_note(synthetic_audits()[0])
        self.assertTrue(note.startswith("on the ground 350"))
        self.assertIn("other", note)

    def test_figure_is_written(self):
        rows = integration_overview.overview_rows(*synthetic_audits())
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "overview.png"
            integration_overview.overview_figure(rows, path)
            self.assertGreater(path.stat().st_size, 5000)


if __name__ == "__main__":
    unittest.main()
