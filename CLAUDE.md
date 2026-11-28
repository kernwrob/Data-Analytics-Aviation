# CLAUDE.md – Data-Analytics-Aviation

Type: team
Todo list: Data Analytics
Board: none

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

## Current status

2026-11-28: CC-13 done locally (two collection windows, DarkWake period 23.11. 08:00 to 26.11. 18:30 UTC excluded).
Window 2 is being collected from 28.11. 15:00 to 02.12. 15:00 UTC; all results so far are preliminary (window 1 only).
