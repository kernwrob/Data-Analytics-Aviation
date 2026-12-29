# Three-student workflow

Use one designated collection computer. Each student has a separate local Git clone for code and notebooks. Keep accumulating data outside Git, and use dated, immutable exports in a restricted university OneDrive/Teams folder under `SHARING.md`. Do not sync the live collector folder or `.venv` through OneDrive.

## Repository and access

The code lives in the public repository `kernwrob/Data-Analytics-Aviation` (owner: Robin). Each student works on their own branch (for example `matteo/Data-Analytics-Aviation`) and merges through pull requests; nobody pushes to `main`. The repository holds code and documentation only; data stay outside Git (`SHARING.md`).

Collaborators need push permission on branches and the right to open pull requests (repository **Settings → Collaborators**). A public repository does not confer permission to publish datasets.

Before the first commit, set your identity. Use the GitHub no-reply address so that your private e-mail does not appear in the public history (`PUBLISHING_CHECK.md`):

```powershell
git config --local user.name "YOUR NAME"
git config --local user.email "YOUR VERIFIED EMAIL OR GITHUB NOREPLY EMAIL"
git status
git diff --cached --stat
git switch -c YOUR-NAME/Data-Analytics-Aviation
git push -u origin YOUR-NAME/Data-Analytics-Aviation
# then open a pull request on GitHub; never push to main
```

Authenticate through the GitHub login flow or `gh auth login`. Do not paste passwords, tokens or OAuth secrets into chats, files or remote URLs. Before every push check `git status` and `git diff --cached --stat`: nothing from `data/`, `outputs/`, `exports/`, `.venv/` and no `.env`.

Official guides: [pull requests](https://docs.github.com/en/pull-requests), [Git configuration](https://docs.github.com/en/get-started/git-basics/set-up-git).

## Each student: clone and install

To work on the code:

```powershell
git clone https://github.com/kernwrob/Data-Analytics-Aviation.git aircraft-project
cd aircraft-project
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
```

The lock was developed on macOS with Python 3.13 and should install on Windows too (environment markers); a Windows trial run is still open. In VS Code choose **Python: Select Interpreter → .venv\Scripts\python.exe** (macOS: `.venv/bin/python`), then use that environment in each notebook's kernel picker. Alternatively run `.venv\Scripts\python.exe -m jupyterlab` and select the environment's kernel.

Do not run `collect.py snapshot` or register collection tasks on classmates' computers. Existing preparation, EDA and models can use a shared export without API credentials.

## Obtain a dated data version

The collector owner produces an export:

```powershell
.venv\Scripts\python.exe src/export_data.py
```

This creates `exports/aircraft-data-UTC_TIMESTAMP/` with the unpacked `package/`, two ZIPs (`materials_group_36.zip` and `materials_group_36_part_2.zip`, the latter with only the aircraft metadata CSV) and a checksum file for each. Moodle accepts at most 100 MB per file. It freezes the collection manifest, copies every referenced raw file, verifies SHA-256, includes config/code/environment/source conditions, and rebuilds SQLite **inside the package**. This prevents a new raw manifest being paired with a stale live database. Originals are preserved and the command uploads nothing.

After confirming university/project sharing conditions, put both ZIPs and their `.zip.sha256` files into a member-restricted OneDrive/Teams folder, e.g. `AircraftProject/DataExports/`. Do not replace older ZIPs with a differently generated dataset. Record the export timestamp in your notebook notes and agree one data version for cross-review. Public sharing links are unsuitable.

Each student downloads and verifies both ZIPs:

```powershell
Get-FileHash -Algorithm SHA256 "C:\PATH\materials_group_36.zip", "C:\PATH\materials_group_36_part_2.zip"
```

Compare to the adjacent `.sha256` values. Extract both into the same separate dated folder. Follow `REPRODUCE.md`, or copy its `data/` folder into your own Git clone and retain the export's `config.json` as the dataset's configuration. Review any difference with the clone's config before using it; do not silently analyze data with different thresholds/bounds. If the clone already contains `data/`, preserve that whole folder outside the clone before copying the new one. Do not merge two exports: preparation reads every raw snapshot in the folder, so leftover files would silently change the agreed dataset. Never replace the live collector's data folder. Expected paths are:

- `data/raw/opensky/*.json`, `data/raw/airports/*.csv`, `data/raw/manifest.jsonl`;
- optional `data/raw/aircraft_metadata/*.csv`;
- `data/processed/aircraft.sqlite` and generated audit/descriptive CSVs.

Run `.venv\Scripts\python.exe src/prepare.py` to rebuild, then notebooks 01–03 in order. Optional metadata cells are appended to 01 and 02. The two-hour pilot cannot satisfy the multi-day model guard; do not remove that guard just to obtain numbers.

## Daily branch and review routine

Start with a clean working tree. Commit or otherwise preserve your own unfinished work before pulling.

```powershell
git switch main
git pull --ff-only
git switch -c student-b/eda-coverage
# Edit the assigned files and verify outputs locally.
git status
git add notebooks/01_data_and_eda.ipynb docs/DECISIONS.md
git diff --cached --stat
git commit -m "Explain coverage and altitude overlap"
git push -u origin student-b/eda-coverage
```

Open a pull request in GitHub, summarize the concrete change, name the tested data version and checks, and request another student's review. Merge after review, then everyone pulls `main`. Use meaningful branch names and small changes. Do not force-push shared branches or resolve a notebook conflict by blindly choosing one whole file.

## Notebook ownership and secrets

Roles during the project: Matteo ran the collection and the database code; notebook ownership and the roles for the final slides and the video are a group decision (`presentation/GRUPPENENTSCHEIDE_2026-12.md`). One person edits each notebook at a time; the others review explanations and results. Tell the group when ownership changes.

Keep notebooks in Git free of outputs: clear outputs before committing and keep generated figures and tables in ignored `outputs/`. The executed notebooks are created by `src/build_report.py` in `outputs/report/` and travel only in the data package. Before every commit inspect `git status`, notebook outputs and the staged diff. `.gitignore` excludes raw/processed data, exports, SQLite, environments, caches and secret files, but it cannot remove a secret already committed. No real credentials were found (`PUBLISHING_CHECK.md`); credential strings in tests are dummy fixtures.

The repository is public (grading bonus). The licence is still a group decision (`PUBLISHING_CHECK.md`, `presentation/GRUPPENENTSCHEIDE_2026-12.md`).
