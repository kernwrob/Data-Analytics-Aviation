# Aircraft movements around Switzerland: project starter

**Status (3 December 2026): data collection finished (two windows), pipeline and notebooks run on both windows; interpretation, the report version of the notebooks, the video and the Moodle package are group work.**

- **Collection:** OpenSky snapshots every 5 minutes on a dedicated Mac. Window 1: 12.11.2026 18:30 to 26.11.2026 18:30 UTC, of which 23.11. 08:00 to 26.11. 18:30 UTC is excluded (collector stuck in DarkWake after a power outage); window 2: 28.11. 15:00 to 02.12.2026 15:00 UTC. 4,184 of 4,194 valid slots have a snapshot (99.76 %), about 14.5 clean days (`docs/COLLECTION_LOG.md`, `docs/COLLECTION.md`).
- **Data:** 235,450 clean observations of 8,747 aircraft on 17 UTC dates (`data/processed/aircraft.sqlite`, not in Git). Sources: OpenSky states, OurAirports, the OpenSky aircraft database (type, 88.8 % matched) and modelled Open-Meteo wind (100 % matched).
- **Pipeline:** `src/collect.py` (collection) → `src/weather.py fetch` → `src/prepare.py` (cleaning with audit per stage, SQLite) → optional `src/postgres_mirror.py` (bonus) → notebooks 01–04 → `src/presentation_figures.py` → `src/export_data.py` (dated package).
- **Notebooks:** 01 data and EDA, 02 models (0, A–D, random forest, later-days and other-aircraft splits, leakage demonstration), 03 statistics and clusters (OLS interaction, sensitivity, Kruskal-Wallis, chi-squared, k-means), 04 PostgreSQL. All run without errors on both windows.
- **Results are preliminary and described, not interpreted:** `docs/RESULTS_PRELIMINARY.md` (both windows, with the changes against window 1 only). Open group decisions are listed in `docs/DECISIONS.md` (entries marked «Proposed»). Plan, criteria and what is still open: `docs/ROADMAP_5.5.md`, `docs/FINAL_CHECKLIST.md`, `docs/EVIDENCE_MATRIX.md`.

The first technical pilot (1 October 2026, 35 snapshots) is documented in `docs/PILOT.md`.

Read `PROJECT_PLAN.md` first. The group has three students and at least six weeks available. The selected direction is aircraft movements. Confirm the exact deadline and presentation language.

## Local setup (Windows / VS Code)

For a new local copy, open a terminal in this folder and install the environment:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Teammates should then follow `docs/COLLABORATION.md` to obtain a dated export, rebuild SQLite and select the notebook kernel. Only the designated collector downloads new source data. The following commands document the initial source setup, which is already complete on this laptop; do not repeat them to resume collection:

```powershell
.venv\Scripts\python.exe src/collect.py airports
.venv\Scripts\python.exe src/collect.py snapshot
.venv\Scripts\python.exe src/collect.py metadata
.venv\Scripts\python.exe src/prepare.py
.venv\Scripts\python.exe src/pilot_report.py
```

Anonymous collection is supported. For authenticated access, create your own OpenSky OAuth client and set `OPENSKY_CLIENT_ID` and `OPENSKY_CLIENT_SECRET` as environment variables before running. Never put secrets in notebooks, GitHub, screenshots, or the AI log. Basic username/password authentication from the old example is obsolete.

On the tested machine, `python` works while `py -0p` reports no installed Pythons. Setup has already created `.venv`; use its executable directly. For a clean reproduction with Python 3.13 on Windows, install `requirements-lock.txt` instead of the version ranges. Do not recreate the environment just to collect another snapshot.

Metadata is optional; skip its download if unavailable. Original dated files and SHA-256 acquisition records are preserved. The official metadata is out of date (server timestamp November 2024); see `docs/METADATA.md` for fields, duplicate resolution, coverage and limitations.

The main collection ran from 12 November to 2 December 2026 in two windows (see Status above) and is finished; the job on the collector is paused. For a new collection, choose its date, duration and designated computer. `scripts/collection.ps1` (Windows) and `scripts/collection_mac.sh` (macOS, launchd) provide Start, Pause, Resume and Status, sharing one schedule so the collector can be handed over between computers; optional modelled wind is fetched afterwards with `src/weather.py fetch` (see `docs/WEATHER.md`); see `docs/COLLECTION.md` for exact commands and travelling-laptop behavior. It keeps five-minute sampling, uses absolute paths and preserves normal sleep/shutdown behavior. Offline/sleep periods are missing observations. After reboot sign in and inspect the manifest; deliberate pauses require Resume. Do not launch competing collectors. Failure entries record status and retry information without credentials.

After collecting enough observations:

```powershell
.venv\Scripts\python.exe src/prepare.py
.venv\Scripts\python.exe -m jupyterlab
```

Open notebooks in order and select the `.venv` kernel. The modeling notebook requires at least seven observed UTC dates, and recommends 14 complete collection days. It deliberately refuses to turn a single snapshot into a final evaluation.

## Local setup (macOS)

Tested on macOS with Python 3.13.17 from Homebrew (`python3.13`). In Terminal, in the project folder:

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

A license for the code is proposed in `docs/PUBLISHING_CHECK.md` and still to be decided by the group.

## Contents

- `PROJECT_PLAN.md`: recommended question, alternative aircraft questions, grading map, timeline, roles, risks, completion criteria.
- `config.json`: spatial extent, airport selection, distance thresholds, freshness threshold.
- `src/collect.py`: retrieves one OpenSky snapshot or airport reference file, with source manifest and SHA-256.
- `src/prepare.py`: cleans observations, spatially assigns an airport, performs an audited SQL join, writes SQLite and audit tables.
- `src/aircraft_metadata.py`: normalizes metadata keys, resolves/audits duplicates and validates a row-preserving left join.
- `src/features.py`: altitude knot features (km below/above 3,000 m), zone × altitude interactions and the 7-date guard shared by the models and the inference.
- `src/model_comparison.py`: the single definition of the prediction models 0, A–D and RF, the later-days / other-aircraft splits, a labelled leakage demonstration, metrics in km/h, coefficient tables and bootstrap intervals (used by notebook 02).
- `src/inference.py`: OLS with altitude × zone interaction and standard errors clustered by aircraft (hypothesis 1), slopes per zone, airport and category variants (used by notebook 03).
- `src/postgres_mirror.py`: optional bonus; mirrors the SQLite tables into PostgreSQL with explicit types, primary and foreign keys, in one checked transaction (`DATABASE_URL` from the environment or `.env`; see `docs/POSTGRESQL.md`).
- `src/export_data.py`: freezes a dated, checksum-verified data package and rebuilds its SQLite database without changing originals or uploading.
- `src/pilot_report.py`: verifies raw-file checksums and reports collection attempts, hourly coverage, cleaning and proximity/altitude coverage.
- `docs/PILOT.md`: completed technical pilot evidence and methods explanation; earlier one-day setup is retained as history.
- `docs/COLLECTION.md`, `docs/METADATA.md`, `docs/COLLABORATION.md`, `docs/SHARING.md`: collection controls, optional enrichment, private GitHub/team exports and source conditions.
- `notebooks/01_data_and_eda.ipynb`: SQL, descriptive analysis, group comparisons, maps.
- `notebooks/02_models.ipynb`: baseline, altitude regression, spatial regression, random forest; later-day and held-out-aircraft evaluations.
- `notebooks/03_statistics_and_clusters.ipynb`: exploratory correlation with p-values and standardized k-means.
- `notebooks/04_postgresql.ipynb`: optional; joins, aggregations and window functions in PostgreSQL from Python, with a row-count check against SQLite.
- `docs/AI_USAGE_LOG.csv`, `docs/DECISIONS.md`, `docs/FINAL_CHECKLIST.md`: fill as work progresses.
- `presentation/VIDEO_OUTLINE.md`: final 15-minute presentation structure.

## Verification and limits

Windows setup, anonymous scheduled downloads, cleaning, row-preserving airport/metadata joins and SQLite integrity have been checked locally. Focused offline tests (`.venv\Scripts\python.exe -m unittest discover -s tests -v`) cover collection failures, coverage states, optional metadata and unseen categories; fixtures are not project evidence. OAuth, actual sleep/reboot recovery, extended collection, final multi-day model evaluation and lecturer acceptance remain unverified. `requirements-lock.txt` records the tested environment.

SQLite is built from the two collection windows (`src/prepare.py`). The PostgreSQL mirror (confirmed as the bonus in addition to SQLite, `docs/DECISIONS.md`) (bonus) is built from SQLite with explicit types and keys; SQLite stays the primary database (see `docs/POSTGRESQL.md`). Maps, EDA and the models run on the collected data (modeling requires at least seven observed dates). A final presentation must use real generated outputs and group-approved interpretations.

For public GitHub, publish code and documentation first. Decide what raw OpenSky data can be redistributed under its terms before adding datasets. Deliver required data on Moodle in accordance with those terms and course instructions. Do not upload credentials found in the reference files.

## Three-student access and dated exports

The code lives in the public GitHub repository `kernwrob/Data-Analytics-Aviation`; each student works on their own branch and merges through pull requests. See `docs/COLLABORATION.md` for private repository creation, invitations, cloning, environment/kernel selection, data placement, branches and pull requests. Keep one collector and independent local copies for the other students.

```powershell
.venv\Scripts\python.exe src/export_data.py
```

The command creates a dated folder, ZIP and ZIP checksum under ignored `exports/`. Use the latest agreed export in a restricted university OneDrive/Teams folder under `docs/SHARING.md`; the command uploads nothing. Source terms and citation instructions accompany the package. Raw data, databases, environments, caches and exports are excluded from Git. Public code publication remains a later grading-bonus decision.
