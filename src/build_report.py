"""Run notebooks 01-04 in a fresh kernel and save the executed versions with their outputs (report version).

    python src/build_report.py [--only 01 03] [--timeout 900]

Writes outputs/report/<notebook>.ipynb (with outputs), outputs/report/<notebook>.html (self-contained, images
embedded, code collapsed; layout in src/report_html.py) and the start page outputs/report/index.html. The notebooks in notebooks/ stay without outputs: they are never modified, and outputs/ is not in
Git. The run also refreshes outputs/figures/ and outputs/tables/, because the notebooks write them.

Prerequisites (docs/REPRODUCE in the export package): data/processed/aircraft.sqlite built by src/prepare.py;
notebook 01 reads data/raw/manifest.jsonl; notebook 03 reads data/raw/opensky and data/raw/airports; notebook 04
needs DATABASE_URL (or .env) and a PostgreSQL mirror built by src/postgres_mirror.py.
"""

import argparse
import sys
import time
from pathlib import Path

try:
    from .report_html import render_index, render_notebook
except ImportError:
    from report_html import render_index, render_notebook

ROOT = Path(__file__).resolve().parents[1]
# name, page title, one sentence for the start page
PAGES = [
    ("01_data_and_eda", "01 · Data and exploratory analysis",
     "Data quality and cleaning, coverage, ground speed and altitude by zone, maps, wind and aircraft categories."),
    ("02_models", "02 · Prediction models",
     "Models 0, A-D and random forest, tested on the later collection window and on unseen aircraft."),
    ("03_statistics_and_clusters", "03 · Statistics and clusters",
     "Altitude x zone regression (hypothesis 1), sensitivity, group tests, Spearman correlation and k-means."),
    ("04_postgresql", "04 · PostgreSQL",
     "Joins, aggregations and window functions on a PostgreSQL mirror of the SQLite database."),
]
NOTEBOOKS = [name for name, _, _ in PAGES]


def output_problems(notebook):
    """Warnings and stderr text in the executed notebook (an error would already have stopped the run)."""
    problems = []
    for number, cell in enumerate(notebook.cells):
        for output in cell.get("outputs", []):
            if output.get("output_type") == "stream" and output.get("name") == "stderr":
                problems.append((number, output.get("text", "")[:200]))
    return problems


def execute(name, notebooks_dir, report_dir, root=ROOT, timeout=900):
    """Execute one notebook with `root` as working directory; returns (seconds, stderr problems)."""
    import nbformat
    from nbclient import NotebookClient

    notebook = nbformat.read(notebooks_dir / f"{name}.ipynb", as_version=4)
    started = time.time()
    NotebookClient(
        notebook,
        timeout=timeout,
        kernel_name="python3",
        resources={"metadata": {"path": str(root)}},
        allow_errors=False,
    ).execute()
    seconds = time.time() - started
    report_dir.mkdir(parents=True, exist_ok=True)
    nbformat.write(notebook, report_dir / f"{name}.ipynb")
    title = next((title for key, title, _ in PAGES if key == name), name)
    (report_dir / f"{name}.html").write_text(render_notebook(notebook, title), encoding="utf-8")
    return seconds, output_problems(notebook)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--only", nargs="*", default=[], help="notebook number prefixes, e.g. 01 03"
    )
    parser.add_argument("--timeout", type=int, default=900, help="seconds per cell")
    args = parser.parse_args(argv)
    names = [n for n in NOTEBOOKS if not args.only or n[:2] in args.only]
    for name in names:
        seconds, problems = execute(
            name, ROOT / "notebooks", ROOT / "outputs/report", timeout=args.timeout
        )
        print(f"{name}: ok in {seconds:.0f} s, {len(problems)} stderr block(s)")
        for number, text in problems:
            print(f"  cell {number}: {text!r}")
    write_index(ROOT / "outputs/report")
    return 0


def write_index(report_dir):
    report_dir.mkdir(parents=True, exist_ok=True)
    pages = [(f"{name}.html", title, sentence) for name, title, sentence in PAGES]
    (report_dir / "index.html").write_text(render_index(pages), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
