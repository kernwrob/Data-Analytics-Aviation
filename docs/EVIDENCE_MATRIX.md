# Evidence matrix – where each criterion is met

Updated 3.12.2026 (both windows, collection finished). Final check before the Moodle upload (10.1.2027).
Criteria quoted from `docs/COURSE_EVALUATION.md`. Repository: https://github.com/kernwrob/Data-Analytics-Aviation

Status: ✅ done · 🟡 code done, final result or text pending · ❌ open

## Minimum requirements (9 points)

| # | Criterion | Where to find it | Status |
|---|---|---|---|
| 1 | Data collection via Web API, collected by the group | `src/collect.py` (OpenSky REST API, every 5 min), `scripts/collection_mac.sh`, `scripts/collection.ps1`; collection windows and gaps in `docs/COLLECTION.md`, `docs/COLLECTION_LOG.md`, `config.json` (`collection_windows`, `excluded_periods`); finished 2.12.2026: 4,184 of 4,194 valid slots (99.76 %), 235,450 clean observations (`outputs/tables/collection_coverage_windows.csv`) | ✅ group confirms the two windows and the exclusion |
| 2 | Integration of ≥ 2 sources, documented (keys, joins, inconsistencies, records lost/gained) | Sources: OpenSky states, OurAirports, OpenSky aircraft database (typecode), Open-Meteo wind (`src/weather.py`). Joins and audits in `src/prepare.py` and `src/aircraft_metadata.py`; audit tables `integration_audit`, `category_audit`, `weather_integration_audit`; Notebook 01, data-quality section; `docs/METADATA.md`, `docs/WEATHER.md`, `docs/DECISIONS.md` | ✅ |
| 3 | SQLite database and SQL queries from Python | `src/prepare.py` → `data/processed/aircraft.sqlite`, views `observations_enriched`, `observations_with_wind`; SQL queries in Notebooks 01–03 | ✅ |
| 4 | Rich non-graphical and graphical EDA | Notebook 01 (executed 3.12.2026 on both windows): data quality, exclusions per reason, distributions, altitude × speed, altitude bands, flight phase per zone, aircraft category, wind by altitude and zone, tailwind by direction, maps | ✅ texts for the figures by the group (#16, #48) |
| 5 | Regression with a question beyond standard prediction (group comparison) | Notebook 03, «Research question, part 1»: OLS with altitude × zone interaction, cluster-robust SE (near vs far, airports ZRH/GVA/BSL, aircraft category); Notebook 02: model chain 0, A–D, RF; numbers for both windows in `docs/RESULTS_PRELIMINARY.md` | 🟡 split «later days» still open (#61) |
| 6 | Model evaluation with suitable measures of fit | Notebook 02: MAE, RMSE, R² per split (later days, unseen aircraft) and zone, baseline model 0, bootstrap CI, leakage demonstration; rerun on both windows 3.12.2026 (`outputs/tables/model_metrics.csv`) | ✅ |
| 7 | Correct interpretation of results and measures of fit | «Interpretation (group)» cells in Notebooks 01–04; numbers in `docs/RESULTS_PRELIMINARY.md` (both windows, DRAFT; changes against window 1 only listed) | ❌ group (#23) |
| 8 | Documentation of AI usage incl. advantages, disadvantages, what did not work | `docs/AI_USAGE_LOG.csv`, `docs/CHANGELOG_MATTEO.md`, `docs/AI_REFLECTION.md`; video section «AI reflection» | 🟡 entries Kevin/Robin, reflection |
| 9 | Material available on Moodle | Data package from `src/export_data.py` (created 3.12.2026: `exports/aircraft-data-20261203T215757080231Z.zip`, raw data with checksums, SQLite), notebooks with outputs + HTML, video, this matrix | 🟡 package exists, Moodle upload 10.1.2027 |

## Additional points (max. 6)

| # | Criterion | Where to find it | Status |
|---|---|---|---|
| 1 | Creativity (beyond lessons and exercises) | Ground speed split into aircraft + wind (model D, `src/weather.py`, vertical interpolation on 11 pressure levels); own typecode categories (`data/reference/typecode_category.csv`); leakage demonstration (Notebook 02); sensitivity of zone thresholds and buffer (Notebook 03); aircraft-day profiles in k-means; two collection windows with documented exclusion | ✅ explain in video |
| 2 | PostgreSQL with joins and aggregations from Python | `src/postgres_mirror.py` (types, primary and foreign keys); Notebook 04: join, aggregation, window function, row-count check against SQLite (all 14 tables equal on 3.12.2026); `docs/POSTGRESQL.md`. Confirmed as bonus in addition to SQLite by Mr Gellrich by e-mail (`docs/DECISIONS.md`) | ✅ |
| 3 | Geographical data integrated and visualized | Spatial join to airports and zones (`src/prepare.py`); Folium maps and wind map in Notebook 01; title map `outputs/figures/presentation/title_map.png` (regenerated 3.12.2026) | ✅ |
| 4 | Chi², ANOVA or correlation with p-value | Notebook 03: Kruskal-Wallis per altitude band (Holm, ε²), Chi² category × zone (Cramér's V), Spearman correlation | ✅ |
| 5 | k-means in addition to regression | Notebook 03, «k-means»: point level and aircraft-day profiles, k = 2–6, inertia and silhouette, cross tables; both windows | ✅ interpretation open |
| 6 | Code on a public GitHub repository | https://github.com/kernwrob/Data-Analytics-Aviation; `docs/PUBLISHING_CHECK.md`; README status updated 3.12.2026; URL on the slides | 🟡 licence decision, URL on the slides |

## Video (max. 7 points)

Length: 3 students × 5 min = **15 min**. Based on the slide set (PDF).

| # | Criterion | Where / how | Status |
|---|---|---|---|
| 1 | Structure & outline | `presentation/VIDEO_OUTLINE.md` | ❌ |
| 2 | Topic presentation | Research question and hypotheses (slides) | ❌ |
| 3 | Content | Data, methods, results incl. negative findings | ❌ |
| 4 | Language (freely spoken) | All three speak | ❌ |
| 5 | Quality of presentation & slides | Figures from `outputs/figures/` | ❌ |
| 6 | Reflection on AI usage (slides and video) | Tools, how used, advantages, disadvantages, what did not work (`docs/AI_REFLECTION.md`) | ❌ |
| 7 | Time keeping | 15 min | ❌ |
