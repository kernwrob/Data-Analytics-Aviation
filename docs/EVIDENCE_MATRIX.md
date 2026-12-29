# Evidence matrix – where each criterion is met

Updated 29.12.2026 (after the group decisions). Final check before the Moodle upload (10.1.2027).
Criteria quoted from `docs/COURSE_EVALUATION.md`. Repository: https://github.com/kernwrob/Data-Analytics-Aviation

Status: ✅ done · 🟡 code done, group work or final result pending · ❌ open

How to read the paths: notebook cells are counted from 0 (cell 0 is the first cell). Files below `outputs/`, `data/` and
`exports/` are generated and not in Git: `python src/build_report.py` and `python src/export_data.py` rebuild them.
`python src/check_evidence.py` checks that every path in this file exists (generated paths only with `--generated`);
files that do not exist yet are listed in `PENDING` of that script and marked «to be written by the group» here.

## Minimum requirements (9 points)

| # | Criterion | Where to find it | Status |
|---|---|---|---|
| 1 | Data collection via Web API, collected by the group | `src/collect.py` (OpenSky REST API, every 5 min), `scripts/collection_mac.sh`, `scripts/collection.ps1`; windows and gaps in `docs/COLLECTION.md`, `docs/COLLECTION_LOG.md`, `config.json` (`collection_windows`, `excluded_periods`); finished 2.12.2026: 4,184 of 4,194 valid slots (99.76 %), 235,450 clean observations; figure `outputs/figures/collection_coverage.png` (notebook 01, cell 10), table `outputs/tables/collection_coverage_windows.csv` | ✅ |
| 2 | Integration of ≥ 2 sources, documented (keys, joins, inconsistencies, records lost/gained) | Sources: OpenSky states, OurAirports, OpenSky aircraft database (typecode), Open-Meteo wind (`src/weather.py`). Joins and audits in `src/prepare.py` and `src/aircraft_metadata.py`; overview figure `outputs/figures/integration_overview.png` (source → key → join → rows lost/gained, built by `src/integration_overview.py`) and table `outputs/tables/integration_overview.csv`; audit tables `outputs/tables/category_audit.csv`, `outputs/tables/weather_integration_audit.csv`, `outputs/tables/excluded_rows_by_reason.csv` (notebook 01, cell 5); `docs/METADATA.md`, `docs/WEATHER.md`, `docs/DECISIONS.md` | ✅ |
| 3 | SQLite database and SQL queries from Python | `src/prepare.py` → `data/processed/aircraft.sqlite`, views `observations_enriched`, `observations_with_wind`; SQL queries in notebook 01 (cells 1, 3, 5, 7, 14, 17, 20, 26, 29, 32) and notebook 03 (cells 1 and 3) | ✅ |
| 4 | Rich non-graphical and graphical EDA | Notebook 01 (`notebooks/01_data_and_eda.ipynb`): data quality and exclusions (cell 5), flight phase per zone (cell 7, `outputs/figures/flight_phase_by_zone.png`), altitude × speed (cell 12, `outputs/figures/altitude_speed.png`), ground speed by aircraft category at comparable altitude (cell 29, `src/category_speed.py`, `outputs/figures/category_speed_by_band.png`, `outputs/tables/category_speed_by_band_phase.csv`), wind by altitude and zone (cell 20), ground vs airspeed (cell 23, `outputs/figures/ground_vs_airspeed_altitude.png`), tailwind by direction (cell 26, `outputs/figures/tailwind_by_direction.png`), aircraft category by zone (cell 29, `outputs/figures/category_share_by_zone.png`), maps (cell 14 `outputs/figures/aircraft_map.png`, cell 32 `outputs/figures/wind_map.png`). Executed report with outputs: `outputs/report/01_data_and_eda.html` | ✅ interpretation texts by the group (#23, #48) |
| 5 | Regression with a question beyond standard prediction (group comparison) | Notebook 03 (`notebooks/03_statistics_and_clusters.ipynb`), «Research question, part 1»: OLS with altitude × zone interaction, cluster-robust SE (`src/inference.py`, cell 3; `outputs/figures/ols_slopes_by_zone.png`, `outputs/tables/ols_interaction_tests.csv`); notebook 02 (`notebooks/02_models.ipynb`): model chain 0, A–D, RF; numbers for both windows in `docs/RESULTS_PRELIMINARY.md` | ✅ interpretation open (#23) |
| 6 | Model evaluation with suitable measures of fit | Notebook 02 (cells 5, 7, 11): MAE, RMSE, R² per split (later window = train window 1, test window 2; unseen aircraft; window 1 only as sensitivity) and zone, baseline model 0, bootstrap CI, leakage demonstration (cell 9); `src/model_comparison.py`; `outputs/tables/model_metrics.csv`, `outputs/tables/model_rmse_bootstrap.csv`, `outputs/figures/model_rmse_by_zone_split.png` | ✅ |
| 7 | Correct interpretation of results and measures of fit | The 15 «Interpretation (group)» cells in notebooks 01–04 are placeholders until the group has written them; draft and pitfalls in `presentation/INTERPRETATION_ENTWURF.md`; numbers in `docs/RESULTS_PRELIMINARY.md` (DRAFT) | ❌ group (#23) |
| 8 | Documentation of AI usage incl. advantages, disadvantages, what did not work | `docs/AI_USAGE_LOG.csv` (column `person`; 48 rows: Matteo, and Kevin for the concept presentation; Robin to add his), `docs/CHANGELOG_MATTEO.md`; reflection `docs/AI_REFLECTION.md` (to be written by the group from the answers in `presentation/KI_REFLEXION_VORLAGE.md`); video section «AI reflection» | 🟡 entries Robin, reflection |
| 9 | Material available on Moodle | Export package from `src/export_data.py`: raw data with checksums, SQLite, executed notebooks and HTML, figures, tables, `REPRODUCE.md` (macOS and Windows), split into two ZIPs below the Moodle limit of 100 MB per file (checked 29.12.2026); final build only after the interpretation | 🟡 final package open (after the interpretation) |

## Additional points (max. 6)

| # | Criterion | Where to find it | Status |
|---|---|---|---|
| 1 | Creativity (beyond lessons and exercises) | Ground speed split into aircraft + wind (model D, `src/weather.py`, vertical interpolation on 11 pressure levels; notebook 01, cell 23); own typecode categories (`data/reference/typecode_category.csv`); leakage demonstration (notebook 02, cell 9); sensitivity of zone thresholds and buffer (notebook 03, cell 6, `outputs/figures/zone_threshold_sensitivity.png`); aircraft-day profiles in k-means; two collection windows with documented exclusion | ✅ explain in the video |
| 2 | PostgreSQL with joins and aggregations from Python | `src/postgres_mirror.py` (types, primary and foreign keys); notebook 04 (`notebooks/04_postgresql.ipynb`): row-count check against SQLite (cell 3, `outputs/tables/postgres_row_counts.csv`), join (cell 5), aggregation (cell 8), window function (cell 11), `outputs/figures/postgres_median_speed_by_band.png`; `docs/POSTGRESQL.md`. Confirmed as bonus in addition to SQLite by Mr Gellrich by e-mail (`docs/DECISIONS.md`, mail date still to be added) | ✅ |
| 3 | Geographical data integrated and visualized | Spatial join to airports and zones (`src/prepare.py`); Folium maps in notebook 01 (cells 14 and 32) with PNG versions `outputs/figures/aircraft_map.png` and `outputs/figures/wind_map.png` (both with scale bar); title map `outputs/figures/presentation/title_map.png` | ✅ |
| 4 | Chi², ANOVA or correlation with p-value | Notebook 03: Kruskal-Wallis per altitude band (Holm, ε²; cell 9, `src/group_tests.py`, `outputs/tables/kruskal_by_altitude_band.csv`), Chi² category × zone (Cramér's V, `outputs/tables/chi2_category_zone.csv`), Spearman correlation for every UTC day (cell 12, `src/correlations.py`, `outputs/tables/exploratory_correlations.csv`) | ✅ interpretation by the group |
| 5 | k-means in addition to regression | Notebook 03, «k-means» (cells 15 and 17, `src/clusters.py`): point level and aircraft-day profiles, k = 2–6, inertia and silhouette (`outputs/tables/cluster_points_diagnostics.csv`, `outputs/tables/cluster_profiles_diagnostics.csv`), `outputs/figures/cluster_profiles.png`, `outputs/figures/cluster_points.png` | ✅ interpretation open |
| 6 | Code on a public GitHub repository | https://github.com/kernwrob/Data-Analytics-Aviation; `docs/PUBLISHING_CHECK.md`; README; `LICENSE` (MIT) | 🟡 URL on the slides |

## Video (max. 7 points)

Length: 3 students × 5 min = **15 min**. Based on the slide set (PDF). Templates: `presentation/SCHLUSSFOLIEN_GLIEDERUNG.md`,
`presentation/VIDEO_SKRIPT_ENTWURF.md`, `presentation/VIDEO_OUTLINE.md`.

| # | Criterion | Where / how | Status |
|---|---|---|---|
| 1 | Structure & outline | `presentation/VIDEO_SKRIPT_ENTWURF.md` (blocks and minutes), `presentation/SCHLUSSFOLIEN_GLIEDERUNG.md` | 🟡 roles decided 29.12. (`docs/DECISIONS.md`) |
| 2 | Topic presentation | Research question and hypotheses (slide 2; wording: decision 3 in `presentation/GRUPPENENTSCHEIDE_2026-12.md`) | ❌ group |
| 3 | Content | Data, methods, results incl. negative findings (slides 3–12) | ❌ group |
| 4 | Language (freely spoken) | All three speak, keywords only | ❌ group |
| 5 | Quality of presentation & slides | Figures from `outputs/figures/` (English, with source line) | ❌ group |
| 6 | Reflection on AI usage (slides and video) | Facts in `presentation/KI_REFLEXION_VORLAGE.md`, text in `docs/AI_REFLECTION.md` (to be written by the group) | ❌ group |
| 7 | Time keeping | 15 min, stopwatch rehearsal (checklist in `presentation/VIDEO_SKRIPT_ENTWURF.md`) | ❌ group |
