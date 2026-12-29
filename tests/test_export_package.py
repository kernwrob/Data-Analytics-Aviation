"""The export package must contain executed notebooks (with outputs), HTML, figures and tables (synthetic root)."""
import json
import tempfile
import unittest
from pathlib import Path

from src import export_data


def make_root(folder, with_report=True):
    root = Path(folder)
    for sub in ("outputs/report", "outputs/figures", "outputs/tables"):
        (root / sub).mkdir(parents=True)
    if with_report:
        for name in export_data.REPORT_NOTEBOOKS:
            notebook = {"cells": [{"cell_type": "code", "source": "1", "outputs": [{"output_type": "stream"}]}]}
            (root / f"outputs/report/{name}.ipynb").write_text(json.dumps(notebook))
            (root / f"outputs/report/{name}.html").write_text("<html></html>")
        (root / "outputs/report/index.html").write_text("<html></html>")
    (root / "outputs/figures/aircraft_profiles.png").write_bytes(b"old")
    (root / "outputs/figures/plot.png").write_bytes(b"png")
    (root / "outputs/figures/.DS_Store").write_bytes(b"junk")
    (root / "outputs/tables/model_metrics.csv").write_text("a\n1\n")
    (root / "outputs/tables/temporal_predictions.csv").write_text("big\n")
    return root


class PackageContentTest(unittest.TestCase):
    def test_package_has_executed_notebooks_figures_and_tables(self):
        with tempfile.TemporaryDirectory() as source, tempfile.TemporaryDirectory() as target:
            root, package = make_root(source), Path(target) / "package"
            package.mkdir()
            export_data.add_report_files(package, root)
            for name in export_data.REPORT_NOTEBOOKS:
                notebook = json.loads((package / f"outputs/report/{name}.ipynb").read_text())
                outputs = [o for cell in notebook["cells"] for o in cell.get("outputs", [])]
                self.assertTrue(outputs, f"{name} has no outputs")
                self.assertTrue((package / f"outputs/report/{name}.html").exists())
            self.assertTrue((package / "outputs/figures/plot.png").exists())
            self.assertTrue((package / "outputs/tables/model_metrics.csv").exists())

    def test_large_prediction_table_and_ds_store_are_left_out(self):
        with tempfile.TemporaryDirectory() as source, tempfile.TemporaryDirectory() as target:
            root, package = make_root(source), Path(target) / "package"
            package.mkdir()
            export_data.add_report_files(package, root)
            self.assertFalse((package / "outputs/tables/temporal_predictions.csv").exists())
            self.assertFalse(list(package.rglob(".DS_Store")))
            self.assertFalse((package / "outputs/figures/aircraft_profiles.png").exists())

    def test_missing_start_page_stops_the_export(self):
        with tempfile.TemporaryDirectory() as source, tempfile.TemporaryDirectory() as target:
            root = make_root(source)
            (root / "outputs/report/index.html").unlink()
            with self.assertRaisesRegex(FileNotFoundError, "index.html"):
                export_data.add_report_files(Path(target), root)

    def test_missing_report_stops_the_export(self):
        with tempfile.TemporaryDirectory() as source, tempfile.TemporaryDirectory() as target:
            root = make_root(source, with_report=False)
            with self.assertRaises(FileNotFoundError):
                export_data.add_report_files(Path(target), root)

    def test_reproduce_text_covers_both_systems_and_the_dependencies(self):
        text = export_data.REPRODUCE
        for needle in ("macOS / Linux", "Windows (PowerShell)", "data/raw/manifest.jsonl", "data/raw/opensky",
                       "data/raw/airports", "DATABASE_URL", "postgres_mirror.py"):
            self.assertIn(needle, text)


if __name__ == "__main__":
    unittest.main()


class LeakScan(unittest.TestCase):
    def test_finds_private_paths_and_credentials_and_redacts_schedules(self):
        import tempfile
        from pathlib import Path

        from src import export_data

        with tempfile.TemporaryDirectory() as tmp:
            package = Path(tmp)
            (package / "a.md").write_text("see /Users/someone/project", encoding="utf-8")
            (package / "b.json").write_text('{"url": "postgresql://user:secret@localhost/db"}', encoding="utf-8")
            (package / "c.md").write_text("clean text, clang-2100.3.34.2", encoding="utf-8")
            schedules = package / "schedules"
            schedules.mkdir()
            (schedules / "x.plist").write_text("<string>/Users/sammler/app</string>", encoding="utf-8")
            export_data.redact_schedules(schedules)
            self.assertEqual((schedules / "x.plist").read_text(encoding="utf-8"), "<string><collector-home>/app</string>")
            self.assertEqual([path for path, _ in export_data.find_leaks(package)], ["a.md", "b.json"])
