"""The export package must contain executed notebooks (with outputs), HTML, figures and tables (synthetic root)."""
import contextlib
import hashlib
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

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


class TwoArchives(unittest.TestCase):
    CSV = "data/raw/aircraft_metadata/synthetic.csv"

    def build(self, folder):
        package, output = Path(folder) / "package", Path(folder)
        for name in (self.CSV, "data/raw/aircraft_metadata/second.csv", "data/processed/aircraft.sqlite",
                     "REPRODUCE.md", export_data.PART_2_README, "src/.DS_Store"):
            (package / name).parent.mkdir(parents=True, exist_ok=True)
            (package / name).write_text(name)
        return package, export_data.write_archives(package, output, self.CSV, {"exported_at_utc": "x"})

    def names(self, archive):
        with zipfile.ZipFile(archive) as bundle:
            self.assertEqual({info.compress_type for info in bundle.infolist()}, {zipfile.ZIP_DEFLATED})
            return set(bundle.namelist())

    def test_csv_goes_only_into_part_2_and_the_parts_add_up_to_the_package(self):
        with tempfile.TemporaryDirectory() as folder:
            package, (first, second) = self.build(folder)
            self.assertEqual([first.name, second.name], ["materials_group_36.zip", "materials_group_36_part_2.zip"])
            one, two = self.names(first), self.names(second)
            self.assertEqual(two, {self.CSV, "data/raw/aircraft_metadata/second.csv", "README_PART_2.md"})
            self.assertFalse(one & two)
            expected = {p.relative_to(package).as_posix() for p in package.rglob("*")
                        if p.is_file() and p.name != ".DS_Store"}
            self.assertEqual(one | two, expected)

    def test_listing_names_the_archive_of_every_file_and_checksums_match(self):
        with tempfile.TemporaryDirectory() as folder, tempfile.TemporaryDirectory() as target:
            package, archives = self.build(folder)
            for archive in archives:
                zipfile.ZipFile(archive).extractall(target)
                digest, name = archive.with_name(archive.name + ".sha256").read_text().split()
                self.assertEqual((digest, name), (hashlib.sha256(archive.read_bytes()).hexdigest(), archive.name))
            listing = json.loads((Path(target) / "package_contents.json").read_text())["files"]
            self.assertEqual(len(listing), 5)
            for entry in listing:
                self.assertIn(entry["path"], self.names(Path(folder) / entry["archive"]))
                self.assertEqual(export_data.checksum(Path(target) / entry["path"]), entry["sha256"])

    def check(self, size, limit=1000, warn=950):
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / "part.zip"
            archive.write_bytes(b"x" * size)
            printed = io.StringIO()
            with mock.patch.object(export_data, "MAX_ARCHIVE_BYTES", limit), \
                    mock.patch.object(export_data, "WARN_ARCHIVE_BYTES", warn), contextlib.redirect_stdout(printed):
                try:
                    export_data.check_sizes([archive])
                finally:
                    self.assertTrue(archive.exists())
            return printed.getvalue()

    def test_size_check_warns_near_the_limit_and_fails_above_it(self):
        self.assertNotIn("WARNING", self.check(949))
        self.assertIn("WARNING", self.check(950))
        self.assertIn("WARNING", self.check(1000))
        with self.assertRaisesRegex(SystemExit, "part.zip"):
            self.check(1001)

    def test_missing_or_unset_metadata_file_stops_with_a_clear_message(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            with self.assertRaisesRegex(ValueError, "metadata_file"):
                export_data.pinned_metadata(root, {})
            with self.assertRaisesRegex(FileNotFoundError, "synthetic.csv"):
                export_data.pinned_metadata(root, {"metadata_file": self.CSV})
            (root / self.CSV).parent.mkdir(parents=True)
            (root / self.CSV).write_text("a\n")
            with self.assertRaisesRegex(ValueError, "checksum"):
                export_data.pinned_metadata(root, {"metadata_file": self.CSV, "metadata_sha256": "0"})
            digest = export_data.checksum(root / self.CSV)
            self.assertEqual(export_data.pinned_metadata(root, {"metadata_file": self.CSV, "metadata_sha256": digest}),
                             self.CSV)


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


if __name__ == "__main__":
    unittest.main()
