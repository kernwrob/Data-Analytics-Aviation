# Aircraft movements around Switzerland (ZHAW Data Analytics, group 36)

**Status (4 December 2026): data collection finished (two windows), pipeline and notebooks run on both windows, figures carry titles and source lines, the report version of the notebooks is built by `src/build_report.py`. Interpretation, the AI reflection, the video and the final Moodle package are group work.**

Repository: https://github.com/kernwrob/Data-Analytics-Aviation (public). Research question and hypotheses: `docs/ROADMAP_5.5.md`; their wording is fixed as on the concept slides (`docs/DECISIONS.md`).

- **Collection:** OpenSky snapshots every 5 minutes on a dedicated Mac. Window 1: 12.11.2026 18:30 to 26.11.2026 18:30 UTC, of which 23.11. 08:00 to 26.11. 18:30 UTC is excluded (collector stuck in DarkWake after a power outage); window 2: 28.11. 15:00 to 02.12.2026 15:00 UTC. 4,184 of 4,194 valid slots have a snapshot (99.76 %), about 14.5 clean days (`docs/COLLECTION_LOG.md`, `docs/COLLECTION.md`).
- **Data:** 235,450 clean observations of 8,747 aircraft on 17 UTC dates (`data/processed/aircraft.sqlite`, not in Git). Sources: OpenSky states, OurAirports, the OpenSky aircraft database (type, 88.8 % matched) and modelled Open-Meteo wind (100 % matched).
- **Pipeline:** `src/collect.py` (collection) → `src/weather.py fetch` → `src/prepare.py` (cleaning with audit per stage, SQLite) → optional `src/postgres_mirror.py` (bonus) → notebooks 01–04 → `src/build_report.py` (executed notebooks as .ipynb and HTML) → `src/presentation_figures.py`, `src/integration_overview.py` (figures) → `src/export_data.py` (dated package).
- **Notebooks:** 01 data and EDA, 02 models (0, A–D, random forest, later-window and other-aircraft splits, leakage demonstration), 03 statistics and clusters (OLS interaction, sensitivity, Kruskal-Wallis, chi-squared, Spearman, k-means), 04 PostgreSQL. All run without errors on both windows. The notebooks in Git have no outputs; the executed versions are created in `outputs/report/` (not in Git).
- **Results are preliminary and described, not interpreted:** `docs/RESULTS_PRELIMINARY.md` (both windows, with the changes against window 1 only). Decisions (split, correlation, research question, thresholds, license) are recorded in `docs/DECISIONS.md`. Plan, criteria and what is still open: `docs/ROADMAP_5.5.md`, `docs/FINAL_CHECKLIST.md`, `docs/EVIDENCE_MATRIX.md`.

The first technical pilot (1 October 2026, 35 snapshots) is documented in `docs/PILOT.md`.

`PROJECT_PLAN.md` holds the original plan and grading map. The group has three students (Kevin, Matteo, Robin); the final submission is due on 10 January 2027, the concept presentation on 15 December 2026.

## Local setup (Windows)

For a new local copy, open a terminal in this folder and install the environment:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Teammates should then follow `docs/COLLABORATION.md` to obtain a dated export, rebuild SQLite and select the notebook kernel. Only the designated collector downloads new source data. The source retrieval below documents how the data were first collected (finished; do not repeat it to resume collection):

```powershell
.venv\Scripts\python.exe src/collect.py airports
.venv\Scripts\python.exe src/collect.py snapshot
.venv\Scripts\python.exe src/collect.py metadata
.venv\Scripts\python.exe src/prepare.py
.venv\Scripts\python.exe src/pilot_report.py
```

Anonymous collection is supported. For authenticated access, create your own OpenSky OAuth client and set `OPENSKY_CLIENT_ID` and `OPENSKY_CLIENT_SECRET` as environment variables before running. Never put secrets in notebooks, GitHub, screenshots, or the AI log. Basic username/password authentication from the old example is obsolete.

On Windows, call the `.venv` executable directly instead of activating it. For a clean reproduction install `requirements-lock.txt` instead of the version ranges (Python 3.12 or newer). The Windows trial run of the lockfile by a second student is still open.

Metadata is optional; skip its download if unavailable. Original dated files and SHA-256 acquisition records are preserved. The official metadata is out of date (server timestamp November 2024); see `docs/METADATA.md` for fields, duplicate resolution, coverage and limitations.

The main collection ran from 12 November to 2 December 2026 in two windows (see Status above) and is finished; the job on the collector is paused. For a new collection, choose its date, duration and designated computer. `scripts/collection.ps1` (Windows) and `scripts/collection_mac.sh` (macOS, launchd) provide Start, Pause, Resume and Status, sharing one schedule so the collector can be handed over between computers; optional modelled wind is fetched afterwards with `src/weather.py fetch` (see `docs/WEATHER.md`); see `docs/COLLECTION.md` for exact commands and travelling-laptop behavior. It keeps five-minute sampling, uses absolute paths and preserves normal sleep/shutdown behavior. Offline/sleep periods are missing observations. After reboot sign in and inspect the manifest; deliberate pauses require Resume. Do not launch competing collectors. Failure entries record status and retry information without credentials.

After collecting enough observations:

```powershell
.venv\Scripts\python.exe src/prepare.py
.venv\Scripts\python.exe -m jupyterlab
```

Open notebooks in order and select the `.venv` kernel. The modeling notebook requires at least seven observed UTC dates, and recommends 14 complete collection days. It deliberately refuses to turn a single snapshot into a final evaluation.

## Local setup (macOS)

Developed and tested on macOS with Python 3.13 from Homebrew (`python3.13`). In Terminal, in the project folder:

```bash
python3.13 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements-lock.txt
.venv/bin/python -m unittest discover -s tests -v
```

`requirements-lock.txt` carries environment markers, so the same file installs on Windows and macOS: `pywinpty` only on Windows, `appnope` only on macOS, `pexpect` and `ptyprocess` everywhere except Windows.

With a dated data export (see `docs/COLLABORATION.md`) or a read-only copy of the collector's `data/raw/` (see `docs/COLLECTION.md`), rebuild the analysis database and open the notebooks with the `.venv` kernel:

```bash
.venv/bin/python src/weather.py fetch      # modelled wind for the collected days (docs/WEATHER.md)
.venv/bin/python src/prepare.py
.venv/bin/python src/postgres_mirror.py    # optional, only for notebook 04 (docs/POSTGRESQL.md)
.venv/bin/python -m jupyterlab
```

If `rsync` or `ssh` to the collector reports `No route to host` from the VS Code terminal, run it in the macOS Terminal app instead: VS Code may lack the macOS permission «Local Network».

## Data sources and terms

The repository contains code and documentation only; collected data stay outside Git (see `docs/SHARING.md`).

- **OpenSky Network** state vectors (`/states/all`): used under the [OpenSky terms of use](https://opensky-network.org/about/terms-of-use) for non-profit research and education; redistribution of the raw data is restricted. Cite: M. Schäfer, M. Strohmeier, V. Lenders, I. Martinovic, M. Wilhelm (2014), *Bringing up OpenSky: A large-scale ADS-B sensor network for research*, IPSN 2014.
- **OpenSky aircraft database** (type and model per `icao24`, version pinned in `config.json`): supplied without a license and outside the general terms; not redistributed (`docs/METADATA.md`).
- **OurAirports** airport file: [public domain](https://ourairports.com/data/), credited although not required.
- **Open-Meteo** Historical Forecast API (modelled wind, `docs/WEATHER.md`): data under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); attribution «Weather data by Open-Meteo.com».

The code is licensed under the MIT license ([`LICENSE`](LICENSE)). The license covers the code only, **not** the data: the data of the sources above keep their own terms.

## Contents

- `PROJECT_PLAN.md`: recommended question, alternative aircraft questions, grading map, timeline, roles, risks, completion criteria.
- `config.json`: spatial extent, airport selection, distance thresholds, freshness threshold.
- `src/collect.py`: retrieves one OpenSky snapshot or airport reference file, with source manifest and SHA-256.
- `src/prepare.py`: cleans observations, spatially assigns an airport, performs an audited SQL join, writes SQLite and audit tables.
- `src/aircraft_metadata.py`: normalizes metadata keys, resolves/audits duplicates and validates a row-preserving left join.
- `src/features.py`: altitude knot features (km below/above 3,000 m), zone × altitude interactions and the 7-date guard shared by the models and the inference.
- `src/model_comparison.py`: the single definition of the prediction models 0, A–D and RF, the later-window / other-aircraft splits, a labelled leakage demonstration, metrics in km/h, coefficient tables and bootstrap intervals (used by notebook 02).
- `src/correlations.py`: Spearman correlation of altitude and speed for every UTC day, Holm-adjusted (used by notebook 03).
- `src/inference.py`: OLS with altitude × zone interaction and standard errors clustered by aircraft (hypothesis 1), slopes per zone, airport and category variants (used by notebook 03).
- `src/postgres_mirror.py`: optional bonus; mirrors the SQLite tables into PostgreSQL with explicit types, primary and foreign keys, in one checked transaction (`DATABASE_URL` from the environment or `.env`; see `docs/POSTGRESQL.md`).
- `src/export_data.py`: freezes a dated, checksum-verified data package (raw files, rebuilt SQLite, executed notebooks with HTML, figures, tables, `REPRODUCE.md` for macOS and Windows) without changing originals or uploading.
- `src/build_report.py`: runs notebooks 01–04 in a fresh kernel and writes `outputs/report/*.ipynb`, `*.html` (layout in `src/report_html.py`: code collapsed, sidebar, long tables folded) and the start page `outputs/report/index.html`.
- `src/plot_style.py`: one source line under every report figure, plus Folium-map screenshots through headless Chrome.
- `src/integration_overview.py`: overview figure «source → join key → join type → rows lost or gained» from the audit tables.
- `src/weather.py`, `src/group_tests.py`, `src/clusters.py`, `src/sensitivity.py`, `src/collection_coverage.py`, `src/presentation_figures.py`: modelled wind and tailwind (Open-Meteo), Kruskal-Wallis and chi-squared tests, k-means, sensitivity of zone thresholds and neighbour buffer, collection coverage per window, numbers and figures for the concept presentation.
- `src/category_speed.py`: ground speed by aircraft category (and flight phase) inside two altitude bands, one median per aircraft (used by notebook 01).
- `src/pilot_report.py`: verifies raw-file checksums and reports collection attempts, hourly coverage, cleaning and proximity/altitude coverage.
- `docs/PILOT.md`: completed technical pilot evidence and methods explanation; earlier one-day setup is retained as history.
- `docs/COLLECTION.md`, `docs/METADATA.md`, `docs/COLLABORATION.md`, `docs/SHARING.md`: collection controls, aircraft metadata, team workflow and exports, source conditions.
- `notebooks/01_data_and_eda.ipynb`: data quality, exclusions per reason, SQL aggregations, distributions, flight phase, aircraft category, wind and tailwind, maps.
- `notebooks/02_models.ipynb`: models 0 and A–D (altitude knot, zone, airport, flight phase, aircraft category, wind) and a random forest; later-window (train window 1, test window 2) and other-aircraft splits, a window-1-only sensitivity, bootstrap intervals and the leakage demonstration.
- `notebooks/03_statistics_and_clusters.ipynb`: OLS with altitude × zone interaction (hypothesis 1), sensitivity to thresholds and buffer, Kruskal-Wallis, chi-squared, Spearman correlation per UTC day and k-means.
- `notebooks/04_postgresql.ipynb`: optional; joins, aggregations and window functions in PostgreSQL from Python, with a row-count check against SQLite.
- `docs/AI_USAGE_LOG.csv` (one row per task and person), `docs/DECISIONS.md`, `docs/FINAL_CHECKLIST.md`, `docs/EVIDENCE_MATRIX.md`: kept up to date while the work progresses.
- `presentation/`: outline and drafts for the concept presentation, the final slides and the video (German, templates for the group).

## Verification and limits

The pipeline, the notebooks and 130+ offline tests (`.venv/bin/python -m unittest discover -s tests -v`) run on macOS; the notebooks ran without errors or warnings on both collection windows (see `docs/RESULTS_PRELIMINARY.md`). Not yet verified: the Windows setup from `requirements-lock.txt` by a second student, the OAuth login of the collector (anonymous access was used), and lecturer acceptance. Fixtures in `tests/` are synthetic and are not project evidence. `requirements-lock.txt` records the tested environment.

SQLite is built from the two collection windows (`src/prepare.py`) and stays the primary database. The PostgreSQL mirror is built from SQLite with explicit types and keys and counts as the bonus in addition (confirmed by the lecturer, `docs/DECISIONS.md`; see `docs/POSTGRESQL.md`). Results are described but not yet interpreted; the interpretation is group work.

The public repository holds code and documentation only. OpenSky raw data may not be redistributed freely, so the data go only to the course (Moodle, university folder) as the course task requires all data there (`docs/SHARING.md`). No credentials are stored in the repository.

## Three-student access and dated exports

The code lives in the public GitHub repository `kernwrob/Data-Analytics-Aviation`; each student works on their own branch and merges through pull requests. See `docs/COLLABORATION.md` for cloning, environment and kernel selection, data placement, branches and pull requests. Keep one collector and independent local copies for the other students.

```powershell
.venv\Scripts\python.exe src/export_data.py
```

The command creates a dated folder under ignored `exports/` with two ZIPs (each below Moodle's 100 MB limit per file; extract both into the same folder) and their checksums. It needs the report version of the notebooks first (`python src/build_report.py`). Use the latest agreed export in a restricted university folder under `docs/SHARING.md`; the command uploads nothing. Source terms and citation instructions accompany the package. Raw data, databases, environments, caches and exports are excluded from Git.
