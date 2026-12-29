"""Freeze a manifest, copy immutable raw files, rebuild in the package, then write two ZIPs.

Moodle accepts at most 100 MB per file, so the package is split: part 2 holds the aircraft metadata CSV,
part 1 everything else. Both keep the same relative paths.

Never moves/deletes source data or uploads to a service. The export is restricted
project data; see docs/SHARING.md before transferring it to a university folder.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", ".ipynb_checkpoints", ".DS_Store")
# outputs/tables/temporal_predictions.csv (38 MB, one row per test observation) is rebuilt by notebook 02.
EXCLUDED_TABLES = {"temporal_predictions.csv"}
# Left over from an old run, no code creates it any more.
EXCLUDED_FIGURES = {"aircraft_profiles.png"}
REPORT_NOTEBOOKS = ["01_data_and_eda", "02_models", "03_statistics_and_clusters", "04_postgresql"]
MAX_ARCHIVE_BYTES = 100_000_000  # Moodle limit per file
WARN_ARCHIVE_BYTES = 95_000_000
PART_1 = "materials_group_36.zip"
PART_2 = "materials_group_36_part_2.zip"
METADATA_FOLDER = "data/raw/aircraft_metadata/"
PART_2_README = "README_PART_2.md"
REPRODUCE = """# Restricted dated data package

## First: unpack both ZIPs into the same folder

The package comes as two files: `materials_group_36.zip` (this part) and `materials_group_36_part_2.zip`
(only the OpenSky aircraft metadata CSV and `README_PART_2.md`). Extract both into one folder before running
`src/prepare.py`; they keep the same relative paths and share no file.

With part 1 alone you can read the delivered SQLite database and run notebooks 01 to 03. You cannot rebuild
the database: `src/prepare.py` stops because the pinned CSV is missing. The CSV comes from `metadata_url` in
`config.json`; its expected SHA-256 is `metadata_sha256` there.

Use only for this university project under docs/SHARING.md and the linked source conditions.
The raw acquisition manifest was frozen before copying. All referenced raw bytes were
checksum-verified; SQLite was rebuilt from exactly the copied source files and config.
Original project files were preserved. This package does not collect new snapshots.

## What is in the package

- `outputs/report/index.html`: start here. Links to the four notebooks as HTML (open in any browser; code is
  hidden behind «Show code»). The same folder holds the executed notebooks (.ipynb) with all outputs.
- `outputs/figures/`, `outputs/tables/`: every figure (PNG, maps as HTML and PNG) and result table.
  `outputs/tables/temporal_predictions.csv` (38 MB) is left out; notebook 02 recreates it.
- `notebooks/`: the same notebooks without outputs (the versions in Git). `src/`, `docs/`, `config.json`.
- `data/raw/` (frozen manifest, OpenSky snapshots, airports, aircraft metadata, wind) and
  `data/processed/aircraft.sqlite` (rebuilt from the raw files).

## Re-run (Python 3.12 or newer)

macOS / Linux:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-lock.txt
.venv/bin/python src/prepare.py
.venv/bin/python -m jupyterlab
```

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\\Scripts\\python.exe -m pip install -r requirements-lock.txt
.venv\\Scripts\\python.exe src/prepare.py
.venv\\Scripts\\python.exe -m jupyterlab
```

Select `.venv` as the notebook kernel. Run the notebooks in the order 01, 02, 03, 04, or all at once with
`python src/build_report.py` (writes `outputs/report/`).

## What each notebook needs

| Notebook | Needs |
|---|---|
| 01 data and EDA | `data/processed/aircraft.sqlite` and `data/raw/manifest.jsonl` (collection coverage). The two map PNGs need Google Chrome (set `CHROME_BIN` for another path); without Chrome they are skipped |
| 02 models | `data/processed/aircraft.sqlite` |
| 03 statistics and clusters | `data/processed/aircraft.sqlite` and the raw files `data/raw/opensky/` and `data/raw/airports/` (sensitivity analysis rebuilds the data without the neighbour buffer) |
| 04 PostgreSQL | a running PostgreSQL server, the variable `DATABASE_URL` (or a `.env` line `DATABASE_URL=postgresql+psycopg://localhost/aviation`) and the mirror: `python src/postgres_mirror.py` after `src/prepare.py`; see `docs/POSTGRESQL.md` |

`python src/integration_overview.py` redraws the source/join overview figure from the audit tables.

## Notes

Do not run a second collector. To use this dataset with your Git clone, copy the package's data/ folder into
that clone, retain its dated config.json as the data version's configuration, and record the export timestamp.
Review configuration differences before switching datasets. If your analysis clone already has data/, preserve
that whole folder outside the clone before copying the new data/ folder. Do not merge exports: preparation
reads all raw snapshot files, so leftover files would change the dataset. Never replace the live collector's data.
Verify package_contents.json hashes after extracting both parts; its `archive` field names the ZIP of each file.
The .sha256 file next to each ZIP checks transfer integrity of that archive. Missing collection periods are missing observations, not zero aircraft activity.
"""


def add_report_files(package, root=ROOT):
    """Copy the executed notebooks (+ HTML), figures and tables into the package; fail if the report is missing."""
    missing = [f"{name}.{ext}" for name in REPORT_NOTEBOOKS for ext in ("ipynb", "html")
               if not (root / "outputs/report" / f"{name}.{ext}").exists()]
    if not (root / "outputs/report/index.html").exists():
        missing.append("index.html")
    if missing:
        raise FileNotFoundError(f"Run python src/build_report.py first; missing in outputs/report: {missing}")
    shutil.copytree(root / "outputs/report", package / "outputs/report", ignore=IGNORE)
    shutil.copytree(root / "outputs/figures", package / "outputs/figures",
                    ignore=shutil.ignore_patterns(*EXCLUDED_FIGURES, "__pycache__", ".DS_Store"))
    shutil.copytree(root / "outputs/tables", package / "outputs/tables",
                    ignore=shutil.ignore_patterns(*EXCLUDED_TABLES, "__pycache__", ".DS_Store"))


def checksum(path):
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


LEAK_PATTERNS = (
    re.compile(r"/Users/[A-Za-z0-9_.-]+"),
    re.compile(r"[A-Za-z]:\\Users\\[A-Za-z0-9_.-]+"),
    re.compile(r"postgres(?:ql)?://[^\s:@/]+:[^\s@/]+@"),
)
TEXT_SUFFIXES = {".py", ".md", ".json", ".jsonl", ".plist", ".xml", ".txt", ".csv", ".html", ".ipynb", ".sh", ".ps1"}
COLLECTOR_HOME = re.compile("/Users/" "sammler")


def pinned_metadata(root, config):
    """Relative path of the metadata CSV named in config.json; fail early if it cannot go into part 2."""
    name = (config.get("metadata_file") or "").strip().replace("\\", "/")
    if not name:
        raise ValueError('config.json "metadata_file" is empty; the export needs the pinned aircraft metadata CSV.')
    source = (root / name).resolve()
    if not source.is_relative_to((root / "data/raw").resolve()):
        raise ValueError("metadata_file is outside data/raw.")
    if not source.is_file():
        raise FileNotFoundError(f'Metadata CSV not found: {name} (config.json "metadata_file").')
    if checksum(source) != config.get("metadata_sha256"):
        raise ValueError(f"Pinned metadata checksum mismatch: {name}")
    return Path(name).as_posix()


def part_2_readme(config):
    return f"""# Part 2 of 2: aircraft metadata

Extract this ZIP into the same folder as `{PART_1}`. It adds `{config["metadata_file"]}`,
which `src/prepare.py` needs.

- Source: {config.get("metadata_url", "see config.json")}
- SHA-256: {config.get("metadata_sha256", "see config.json")}

Restricted project data: see `docs/SHARING.md` in part 1.
"""


def write_archives(package, output, metadata_file, details):
    """Write package_contents.json, the two ZIPs and their .sha256 files; return the two archive paths.

    Part 2 gets the pinned CSV, anything else in the metadata folder and its README. All other files,
    including package_contents.json (which lists both parts), go into part 1.
    """
    files = {}
    for path in sorted(package.rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts and path.name != ".DS_Store":
            files[path.relative_to(package).as_posix()] = path
    parts = {name: PART_2 if name in (metadata_file, PART_2_README) or name.startswith(METADATA_FOLDER) else PART_1
             for name in files}
    contents = [{"path": name, "archive": parts[name], "bytes": path.stat().st_size, "sha256": checksum(path)}
                for name, path in files.items()]
    listing = package / "package_contents.json"
    listing.write_text(json.dumps({**details, "files": contents}, indent=2) + "\n", encoding="utf-8")
    files[listing.name], parts[listing.name] = listing, PART_1
    archives = [output / PART_1, output / PART_2]
    for archive in archives:
        with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_DEFLATED) as bundle:
            for name, path in files.items():
                if parts[name] == archive.name:
                    bundle.write(path, name)
        archive.with_name(archive.name + ".sha256").write_text(
            checksum(archive) + "  " + archive.name + "\n", encoding="ascii")
    return archives


def check_sizes(archives):
    """Print each archive size; warn from WARN_ARCHIVE_BYTES, exit with an error above MAX_ARCHIVE_BYTES."""
    too_large = []
    for archive in archives:
        size = archive.stat().st_size
        print(f"{archive.name}: {size / 1e6:.1f} MB")
        if size > MAX_ARCHIVE_BYTES:
            too_large.append(archive.name)
        elif size >= WARN_ARCHIVE_BYTES:
            print(f"WARNING: {archive.name} is close to the limit of {MAX_ARCHIVE_BYTES / 1e6:.0f} MB per file.")
    if too_large:
        raise SystemExit(f"Over the limit of {MAX_ARCHIVE_BYTES / 1e6:.0f} MB per file: {', '.join(too_large)}. "
                         "The files are kept for analysis; do not upload them.")


def redact_schedules(folder):
    """Replace the collector's home folder in copied launchd files; the originals stay untouched."""
    for path in folder.glob("*.plist"):
        path.write_text(COLLECTOR_HOME.sub("<collector-home>", path.read_text(encoding="utf-8")), encoding="utf-8")


def find_leaks(package):
    """(relative path, matched text) for private paths or database credentials in the text files of the package."""
    hits = []
    for path in sorted(package.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES or path.stat().st_size > 20_000_000:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for pattern in LEAK_PATTERNS:
            match = pattern.search(text)
            if match:
                hits.append((str(path.relative_to(package)).replace("\\", "/"), match.group(0)))
    return hits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", type=Path, default=ROOT / "exports",
                        help="Local export parent folder. Default: ignored project exports/.")
    args = parser.parse_args()
    config = json.loads((ROOT / "config.json").read_text())
    pinned = pinned_metadata(ROOT, config)
    manifest_bytes = (ROOT / "data/raw/manifest.jsonl").read_bytes()
    # Freeze at a complete JSONL boundary if a collector is appending concurrently.
    manifest_bytes = manifest_bytes[:manifest_bytes.rfind(b"\n") + 1]
    entries = [json.loads(line) for line in manifest_bytes.decode("utf-8-sig").splitlines() if line.strip()]
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    output = args.destination.resolve() / f"aircraft-data-{stamp}"
    package = output / "package"
    package.mkdir(parents=True, exist_ok=False)
    (package / "data/raw").mkdir(parents=True)
    (package / "data/raw/manifest.jsonl").write_bytes(manifest_bytes)
    for entry in entries:
        if "path" not in entry:
            continue
        # Manifest paths must stay within data/raw; absolute paths/traversal are rejected.
        relative = Path(entry["path"].replace("\\", "/"))
        source = (ROOT / relative).resolve()
        if not source.is_relative_to((ROOT / "data/raw").resolve()):
            raise ValueError("Manifest path is outside data/raw.")
        if checksum(source) != entry["sha256"]:
            raise ValueError(f"Original checksum mismatch: {relative}")
        target = package / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        if checksum(target) != entry["sha256"]:
            raise ValueError(f"Export checksum mismatch: {relative}")
    # The pinned metadata CSV is local-only and may lack a manifest entry after a later rsync from the
    # collector; copy it by its config.json path (checksum verified above) so prepare.py can rebuild.
    if not (package / pinned).exists():
        (package / pinned).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / pinned, package / pinned)
    for folder in ("src", "notebooks", "docs", "data/reference"):
        shutil.copytree(ROOT / folder, package / folder, ignore=IGNORE)
    for name in ("config.json", "requirements.txt", "requirements-lock.txt", "README.md", "PROJECT_PLAN.md", "LICENSE"):
        shutil.copy2(ROOT / name, package / name)
    # Schedules of every collection window (CC-13): main_schedule.json points to the newest window only,
    # older windows are kept as main_schedule_<window>.json.
    for path in [ROOT / "data/raw/collection_control.jsonl", *sorted((ROOT / "data/raw").glob("main_schedule*.json"))]:
        if path.exists():
            shutil.copy2(path, package / "data/raw" / path.name)
    if (ROOT / "data/raw/schedules").is_dir():
        shutil.copytree(ROOT / "data/raw/schedules", package / "data/raw/schedules")
        redact_schedules(package / "data/raw/schedules")
    evidence = package / "provenance"
    evidence.mkdir()
    for name in ("schedule.json", "stop.json", "coverage_summary.json", "task-before-stop.xml", "task_verification.json"):
        path = ROOT / "outputs/pilot" / name
        if path.exists():
            shutil.copy2(path, evidence / name)
    add_report_files(package)
    # Rebuilding from the frozen manifest's copied files prevents a stale database /
    # new-manifest mismatch. No API requests are made in this subprocess.
    environment = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    subprocess.run([sys.executable, str(package / "src/prepare.py")], cwd=package, check=True, env=environment)
    (package / "REPRODUCE.md").write_text(REPRODUCE, encoding="utf-8")
    (package / PART_2_README).write_text(part_2_readme(config), encoding="utf-8")
    leaks = find_leaks(package)
    if leaks:
        raise ValueError("Private path or credential in the package: " + "; ".join(f"{p}: {t}" for p, t in leaks[:10]))
    archives = write_archives(package, output, pinned, {"exported_at_utc": stamp,
                              "python_version": sys.version, "acquisition_entries": len(entries)})
    print(f"Export folder: {output}\nOriginal files preserved; nothing uploaded.")
    check_sizes(archives)

if __name__ == "__main__":
    main()
