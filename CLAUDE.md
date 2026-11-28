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

- 2026-11-28: CC-13 (two windows, DarkWake 23.11. 08:00–26.11. 18:30 UTC excluded), CC-4, CC-11, CC-12, CC-5, CC-6 done; all notebooks run on window 1.
- Preliminary results in `docs/RESULTS_PRELIMINARY.md`; hypothesis 1 depends on the neighbour buffer (CC-12).
- Window 2 is collected until 02.12. 15:00 UTC; then follow `docs/ROADMAP_5.5.md`, section 7 (rsync, wind, prepare, all notebooks).
- Not pushed yet: commits e4e3e47..HEAD on `matteo/Data-Analytics-Aviation`; group decisions open (issue for the day split).
