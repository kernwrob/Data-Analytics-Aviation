# CLAUDE.md – Data-Analytics-Aviation

Type: team
Todo list: Data Analytics
Board: none
Notion history: https://app.notion.com/p/4169c8c5db4c814285d3f50d554217ea (Chronik: https://app.notion.com/p/4169c8c5db4c8112b18ff71e1634ccba)

## Project

ZHAW module Data Analytics, group project (Kevin, Matteo, Robin; repository owner: Robin). Research question,
grading criteria and status per criterion: `docs/ROADMAP_5.5.md`. Decisions: `docs/DECISIONS.md`.

## Working rules for this repo

- Team repo: work on a feature branch (Matteo: `matteo/Data-Analytics-Aviation`), never push to `main`; Matteo
  pushes and opens pull requests himself.
- Never commit data: `data/raw/`, `data/processed/`, `outputs/`, `exports/`, `.venv/`. Clear notebook outputs
  before a commit.
- Leakage: `velocity`, `speed_kmh`, `airspeed_est_ms` and `icao24` are never features.
- Thresholds frozen in `docs/DECISIONS.md` are not moved after seeing results; new decisions are marked
  «Proposed <date>, to be acknowledged by the group».
- Tests: `python -m unittest discover -s tests -v` after every change; new logic gets offline tests with
  synthetic data.
- Code style: the repository has no formatter configuration and uses lines of up to about 120 characters. Do
  not reformat whole files (a global `ruff format` hook with 88 characters would rewrite unrelated lines).
- Language: code, comments and repo docs in English, except `docs/COLLECTION_LOG.md` and
  `docs/CHANGELOG_MATTEO.md` (German).
- Per task: one row in `docs/AI_USAGE_LOG.csv` and one entry in `docs/CHANGELOG_MATTEO.md`.
- The collector Mac (user `Sammler`) is never changed from an analysis session.

## Current status / next steps

- 2026-12-03: collection finished (window 1: 12.–26.11. with 23.11. 08:00–26.11. 18:30 UTC excluded; window 2: 28.11.–02.12., 1'152 of 1'152 slots). Collector job paused; all raw data is local.
- 2026-12-03: wind for all 20 days, `prepare.py` on both windows (235'450 observations, 8'747 aircraft, 17 UTC dates, new column `collection_window`), PostgreSQL mirror, notebooks 01–04, presentation figures, export package and `docs/RESULTS_PRELIMINARY.md` rebuilt; `docs/ROADMAP_5.5.md` section 7, steps 1–6 done. 116 tests green.
- Open (group): interpretation (#23), day split (#61), all «Proposed» entries in `docs/DECISIONS.md`, licence, report notebooks (#48), slide values (#55), Moodle package (#25, #29), video (#27, #28). Matteo: upload the export to the group folder, add the Gellrich mail date to `docs/DECISIONS.md`.
- 2026-12-03: criteria check (report `../Pruefung_Bewertung_2026-12-03.md`): about 9 of 22 points secure; gaps are 15 interpretation placeholders in the notebooks, video and final slides, AI reflection (`docs/AI_REFLECTION.md` missing), Moodle package (notebooks without outputs, no figures, outdated docs), no LICENSE.
- 2026-12-04: submission preparation phases A–F done (PR to `main`): AI log with `person` column, privacy clean-up, report-ready figures (`src/plot_style.py`, integration overview, map PNGs), report version (`src/build_report.py`) and export with executed notebooks, docs cleaned, templates for the group in `presentation/` (decisions, interpretation draft, AI reflection, slides, video script), evidence matrix with path check (`src/check_evidence.py`). 138 tests green. Status overview: `../Projekt_Status_2026-12-04.md`.
- Known boundary effect: the first window-2 snapshot (OpenSky time 14:59:49) falls before `start_utc` and is dropped by `prepare.py`; not changed (window rule, group question).
