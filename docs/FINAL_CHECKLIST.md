# Completion checklist

Status 29 December 2026. `[x]` = verifiable in the repository now (evidence after the arrow); `[ ]` = open or group work (reason in brackets).

- [ ] Lecturer formally approves topic; concept requirement handled separately. (group; concept presentation 15.12.2026)
- [x] Own collection from OpenSky documented; old-group data not primary evidence. → `src/collect.py`, `data/raw/manifest.jsonl`, `docs/COLLECTION.md`, `docs/COLLECTION_LOG.md`; old data not used (`README.md`).
- [x] Both source URLs, retrieval times, checksums, dates and units documented. → manifest entries with `source_url`, `retrieved_at_utc`, `sha256`; `docs/METADATA.md`, `docs/WEATHER.md`; units in `src/model_comparison.py` (km/h and m/s tables).
- [x] Collection gaps and duplicate aircraft observations explained. → gaps: `docs/COLLECTION_LOG.md`, `outputs/tables/collection_gaps.csv`, `collection_excluded_time.csv`; duplicates: stage `unique_aircraft_position_timestamp` in `integration_audit.csv`.
- [x] Cleaning exclusions and join gained/lost/unmatched counts exported. → `data/processed/integration_audit.csv`, `snapshot_bbox_audit.csv`, `collection_window_audit.csv`, `metadata_integration_audit.csv`, `weather_integration_audit.csv`; notebook 01, «Exclusions per reason».
- [ ] SQLite delivered; Python SQL shown; optional PostgreSQL demonstrated if pursued. (SQLite and PostgreSQL mirror exist: `src/prepare.py`, `src/postgres_mirror.py`, notebooks 01–04; delivery on Moodle is open, #25, #29)
- [x] EDA contains substantive tables and charts, geographical comparison and sample sizes. → notebook 01 (executed 03.12.2026 on both windows), `outputs/tables/`, `outputs/figures/`.
- [x] Research question includes actual group/region/time or feature-set comparisons. → notebook 03 (altitude × zone, airport, category), notebook 02 (models 0, A–D, RF), `docs/RESULTS_PRELIMINARY.md`. (Wording fixed as on the concept slides, `docs/DECISIONS.md`.)
- [x] Target and target-derived columns excluded from model inputs. → `TARGET_DERIVED` in `src/model_comparison.py`, test `tests/test_models.py::test_no_leakage_and_lat_lon_only_in_the_forest`.
- [x] Preprocessing fit only on training data; final test not used for tuning. → scaling and imputation inside the sklearn pipeline fitted on training rows (`src/model_comparison.py`); no tuning on the test set.
- [x] Primary later-day and secondary aircraft splits explained without conflating them. → `split_by_window`, `split_by_aircraft` in `src/model_comparison.py`; notebook 02; `docs/RESULTS_PRELIMINARY.md` («The time split»); decided 29.12.2026 (#61).
- [x] MAE, RMSE, R-squared and baseline values generated from real held-out data. → `outputs/tables/model_metrics.csv` (model 0 is the baseline), `model_rmse_bootstrap.csv`.
- [ ] Error by group and common altitude support interpreted. (numbers per zone exist in `model_metrics.csv`; interpretation is group work, #23)
- [x] Statistical p-values generated, assumptions explained, dependence addressed. → cluster-robust OLS (`src/inference.py`), Kruskal-Wallis and chi-squared with one observation per aircraft (`src/group_tests.py`), Holm correction; `docs/RESULTS_PRELIMINARY.md`.
- [ ] K-means features scaled and clusters interpreted cautiously. (features are scaled, `src/clusters.py`; interpretation is group work, #23)
- [x] Figures have units, titles, legends and source attribution. → `src/plot_style.py` (source line under every figure), all figure code in the notebooks and `src/`; maps also as PNG (`outputs/figures/aircraft_map.png`, `wind_map.png`); overview `outputs/figures/integration_overview.png`. (Captions with the interpretation belong to the report version, #48)
- [ ] AI log includes actual benefits, failed attempts and human corrections. (`docs/AI_USAGE_LOG.csv` is complete for Matteo's sessions and has Kevin's concept-presentation entries; entries from Robin and the reflection are open, #26)
- [x] All notebooks run in order from a fresh kernel on frozen collected data. → `python src/build_report.py` (4 December 2026: 01 in 14 s, 02 in 27 s, 03 in 25 s, 04 in 4 s, no errors, no stderr output) after `prepare.py` on both windows; executed versions in `outputs/report/` (not in Git). The frozen package of 3.12. (`exports/aircraft-data-20261203T215757080231Z.zip`) is outdated and is rebuilt after the group decisions.
- [ ] Tested environment pinned; reproduction instructions checked by another student. (`requirements-lock.txt` is pinned and tested on macOS; the Windows trial run by Kevin or Robin is open)
- [ ] Public GitHub code sanitized; URL included on slides if bonus pursued. (`docs/PUBLISHING_CHECK.md` found no secrets or data; license: MIT, `LICENSE`; the URL on the slides is open, #24, #51)
- [ ] Data redistribution checked against source terms and Moodle requirements. (`docs/SHARING.md` covers the source terms and the Moodle submission: all data as the course requires, limit 100 MB per file)
- [ ] Slide PDF uses final verified outputs; all three student names included. (group; values for the slides are in `presentation/KONZEPT_OFFENE_PUNKTE.md`)
- [ ] Video is approximately 15 minutes, all members speak, AI reflection included. (group, #27, #28)
- [ ] Moodle package contains data, database, notebooks, scripts, README, environment and requested presentation files. (group, #25, #29; deadline 10.01.2027) Upload limit clarified on 29.12.2026: 100 MB per file, several files are possible; `src/export_data.py` writes two ZIPs, no mail about the limit needed. The final package is open.
