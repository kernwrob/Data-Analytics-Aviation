"""Check that every file path named in docs/EVIDENCE_MATRIX.md exists.

    python src/check_evidence.py [--generated]

Without --generated only paths that belong in Git are checked (outputs/, data/ and exports/ are generated and
missing on a fresh clone). With --generated every path must exist, which is what to run before the Moodle upload.
Files the group still has to write are listed in PENDING; they are reported but do not fail the check.
Exit code 0 if nothing is missing, 1 otherwise.
"""

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "docs/EVIDENCE_MATRIX.md"
GENERATED_PREFIXES = ("outputs/", "data/processed/", "data/raw/", "exports/")
PENDING = {"docs/AI_REFLECTION.md"}  # to be written by the group
FILE_SUFFIXES = (".py", ".md", ".csv", ".json", ".png", ".html", ".ipynb", ".sh", ".ps1", ".sqlite", ".zip")


def paths_in_matrix(text):
    """Backticked tokens that look like repository paths (a slash and a known file suffix, no wildcard)."""
    paths = []
    for token in re.findall(r"`([^`\n]+)`", text):
        if "/" in token and token.endswith(FILE_SUFFIXES) and "*" not in token and " " not in token:
            paths.append(token)
    return sorted(set(paths))


def check(root=ROOT, matrix=MATRIX, generated=False):
    """Return (missing, pending, skipped) path lists."""
    missing, pending, skipped = [], [], []
    for path in paths_in_matrix(matrix.read_text(encoding="utf-8")):
        if (root / path).exists():
            continue
        if path in PENDING:
            pending.append(path)
        elif path.startswith(GENERATED_PREFIXES) and not generated:
            skipped.append(path)
        else:
            missing.append(path)
    return missing, pending, skipped


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--generated", action="store_true", help="also require generated files (outputs/, data/)")
    args = parser.parse_args(argv)
    missing, pending, skipped = check(generated=args.generated)
    for path in missing:
        print(f"MISSING  {path}")
    for path in pending:
        print(f"PENDING  {path} (to be written by the group)")
    if skipped:
        print(f"skipped {len(skipped)} generated path(s); use --generated to require them")
    print("evidence matrix: ok" if not missing else f"evidence matrix: {len(missing)} path(s) missing")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
