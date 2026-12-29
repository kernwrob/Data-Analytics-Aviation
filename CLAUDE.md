# CLAUDE.md – Data-Analytics-Aviation

Type: team
Todo list: Data Analytics
Board: https://github.com/users/mat058/projects/3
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

- 2026-12-29: group decisions implemented (split window 1 → window 2, Spearman for all days, MIT license, one figure style, readable HTML report with `outputs/report/index.html`); PR #72 merged.
- Data: 2 windows, 235'450 observations, 8'747 aircraft, 17 UTC dates; interpretation cells in notebooks are still placeholders on purpose.
- 2026-12-29: PR #74 merged; the export writes two ZIPs below Moodle's 100 MB per file (test build 89.5 and 20.7 MB). EDA addition for #16/#17 (category speeds, map scale bars): pull request open, Matteo merges.
- Open (group): interpretation (#66), AI reflection (#67), slides and video in English, spelling of names; final package (planned 7 January). No mail about the Moodle limit needed.
- Matteo: check `.env.example` by hand, add the Gellrich mail date (PostgreSQL) to `docs/DECISIONS.md`.
- After the interpretation: `build_report.py`, final export, `check_evidence.py --generated`.
