# Preliminary results

> **Window 1 only, sleep period excluded, will be recomputed after 2.12.2026.**
> Data: collection window 1 from 12.11.2026 18:30 to 23.11.2026 08:00 UTC (the DarkWake period 23.11. 08:00 to
> 26.11. 18:30 UTC is excluded, see `docs/DECISIONS.md`, «Two collection windows, sleep period excluded»).
> Window 2 (28.11. to 02.12.2026) is not included yet. Every number below changes once it is added.

Built on 28.11.2026 with `src/prepare.py`, then notebooks 01–04 executed unchanged (`jupyter nbconvert --execute`,
kernel `.venv`). The tables are written to `outputs/tables/` (not in Git); rerun the notebooks to rebuild them.

## Data basis

| Item | Value | Source |
|---|---|---|
| Snapshots used / excluded (sleep period) / excluded (old bbox) | 3,032 / 85 / 11 | `data/processed/snapshot_bbox_audit.csv` |
| Clean observations | 171,566 | `integration_audit.csv`, stage `neighbour_airport_buffer` |
| Distinct aircraft | 7,613 | `observations` |
| Observed UTC dates | 12 (12.11.–23.11.; the first and last are partial days) | `outputs/tables/date_coverage.csv` |
| Coverage of valid 5-minute slots | 3,032 of 3,042 (99.7 %); one gap of 50 min at the start (old bbox) | `outputs/tables/collection_coverage_windows.csv` |
| Type join (observations) | 88.8 % | `metadata_integration_audit.csv` |
| Wind match | 100 % | `weather_integration_audit.csv` |

## Hypothesis 1 – altitude × zone interaction (CC-8)

Source: notebook 03, cell 3 (`src/inference.py`); tables `ols_main_coefficients.csv`, `ols_interaction_tests.csv`,
`ols_zone_slopes.csv`. Model: `speed_kmh ~ (alt_low_km + alt_high_km) * C(zone, Treatment('far')) + C(airport) +
C(flight_phase)`, OLS with standard errors clustered by aircraft (7,613 clusters). Altitude knot at 3,000 m.

**Interaction coefficients (difference in slope vs. the far zone), km/h per 1,000 m:**

| Term | Estimate | 95 % CI | p |
|---|---|---|---|
| below 3,000 m × near | −13.2 | −21.5 to −5.0 | 0.0017 |
| above 3,000 m × near | −1.0 | −2.1 to 0.2 | 0.095 |
| below 3,000 m × middle | 11.0 | 4.2 to 17.7 | 0.0014 |
| above 3,000 m × middle | −1.0 | −1.9 to 0.0 | 0.053 |

**Joint Wald tests:**

| Test | F | df | p |
|---|---|---|---|
| near vs. far (2 interaction terms) | 15.7 | 2, 7612 | 1.6 × 10⁻⁷ |
| all zones (4 interaction terms) | 13.8 | 4, 7612 | 3.4 × 10⁻¹¹ |

**Slopes per zone, km/h per 1,000 m (95 % CI):**

| Zone | Below 3,000 m | Above 3,000 m | Observations | Aircraft |
|---|---|---|---|---|
| near | 130.0 (123.8–136.1) | 43.1 (42.4–43.9) | 33,297 | 4,963 |
| middle | 154.2 (147.6–160.8) | 43.1 (42.2–44.0) | 43,240 | 5,964 |
| far | 143.2 (137.5–148.9) | 44.1 (42.8–45.4) | 95,029 | 7,439 |

**Per airport.** There is no zone × altitude test per airport. Variant (a) fits the near zone only with airport ×
altitude (reference ZRH): joint test of the 4 airport × altitude terms F = 17.4 (df 4, 4962), p = 3.4 × 10⁻¹⁴
(`ols_airport_slopes.csv`, `ols_airport_coefficients.csv`). Slopes in the near zone, km/h per 1,000 m:

| Airport | Below 3,000 m | Above 3,000 m | Observations | Aircraft |
|---|---|---|---|---|
| ZRH | 136.6 (126.1–147.2) | 41.8 (40.9–42.7) | 15,514 | 3,087 |
| BSL | 129.5 (123.0–136.0) | 38.2 (36.9–39.5) | 8,019 | 2,770 |
| GVA | 127.8 (123.8–131.8) | 41.1 (39.9–42.3) | 9,764 | 2,580 |

Variant (b), aircraft category × altitude (reference Kurzstrecke): F = 118.1 (df 12, 7612), p = 3.1 × 10⁻²⁷¹;
all 7 categories have at least 20 aircraft (`ols_category_levels.csv`).

*DRAFT – preliminary, window 1 only.* Description, not interpretation: below 3,000 m the near-zone slope is lower
than the far-zone slope (negative interaction); slide 11 expected a positive near-zone interaction. Above 3,000 m
the three zones differ by about 1 km/h per 1,000 m. The group interprets this.

## Hypothesis 2 – models 0, A–D and RF (CC-9)

Source: notebook 02, cell 7 (`src/model_comparison.py`); tables `model_metrics.csv` (also per zone),
`model_rmse_bootstrap.csv`. Target `speed_kmh`. RMSE in km/h over all zones, 95 % bootstrap interval over test
aircraft (200 samples). Split «later days»: train 12.–19.11., test 20.–23.11. (52,732 rows, 4,394 aircraft).
Split «other aircraft»: 30 % of aircraft held out (52,316 rows, 2,284 aircraft).

| Model | RMSE later days | R² later days | RMSE other aircraft | R² other aircraft |
|---|---|---|---|---|
| 0: mean baseline | 232.9 (227.9–237.2) | −0.014 | 243.9 (236.8–251.8) | −0.001 |
| A: altitude knot | 104.9 (102.9–106.5) | 0.794 | 109.4 (106.9–111.9) | 0.799 |
| B: + zone, airport, distance, flight phase | 100.6 (99.0–102.2) | 0.811 | 104.6 (102.4–106.8) | 0.816 |
| C: B + aircraft category | 93.5 (92.0–94.9) | 0.837 | 97.4 (95.4–99.3) | 0.840 |
| D: C + wind | 60.4 (58.8–62.3) | 0.932 | 62.9 (60.7–65.4) | 0.933 |
| RF: random forest (B + lat/lon) | 84.9 (83.3–86.5) | 0.865 | 87.8 (85.9–89.9) | 0.870 |

Step sizes in the later-days split (RMSE, km/h): 0 → A −128.0; A → B −4.2; B → C −7.1; **C → D −33.1** (largest
step from added context; the bootstrap intervals of C and D do not overlap). The other-aircraft split shows the
same order (A → B −4.8, B → C −7.2, C → D −34.4).

*DRAFT – preliminary, window 1 only.* The test period is four days directly after training. After 2.12. the
later-days test set will be almost only window 2 (see `docs/CHANGELOG_MATTEO.md`, CC-13, and the open group
question on the split).

## Leakage demonstration (random row split, not a result)

Source: notebook 02, cells 6–7; table `model_metrics.csv`, split `random_rows_demo` (51,470 rows).

| Model | Random rows | Later days | Other aircraft | Random minus later days | Random minus other aircraft |
|---|---|---|---|---|---|
| RF | 88.6 | 84.9 | 87.8 | +3.7 | +0.8 |
| D | 63.6 | 60.4 | 62.9 | +3.2 | +0.7 |
| C | 98.8 | 93.5 | 97.4 | +5.4 | +1.5 |

On these data the random split is **not** better than the genuine splits; the leakage effect seen on synthetic
data (positions seconds apart) does not appear here. *DRAFT – preliminary, window 1 only:* a possible reason
for the group to check is that consecutive positions of one aircraft are five minutes apart in the collected
data, so neighbouring rows of one flight are much less alike.

## Sensitivity of the zone thresholds (CC-12)

Source: notebook 03, cell 6 (`src/sensitivity.py`); table `zone_threshold_sensitivity.csv`, figure
`zone_threshold_sensitivity.png`. The main OLS model of hypothesis 1 refitted for 20/50, 30/60 and 40/80 km, each
with and without the neighbour-airport buffer (cleaning repeated in memory with the buffer rows kept). The main
variant reproduces the database (171,566 rows) and the CC-8 coefficients exactly (assertion in the notebook).
Interaction coefficients in km/h per 1,000 m vs. the far zone.

| Thresholds | Buffer | Below 3,000 m × near (95 % CI), p | Above 3,000 m × near (95 % CI), p | Wald F, p | n obs. (near / far) | Aircraft | Buffer rows removed |
|---|---|---|---|---|---|---|---|
| 20/50 km | yes | -17.0 (-25.9 to -8.2), 1.6e-04 | -1.26 (-2.45 to -0.07), 0.038 | 22.5, 1.8e-10 | 171,499 (19,056 / 108,166) | 7,613 | 9,665 |
| 20/50 km | no | -2.9 (-11.0 to 5.2), 0.48 | -1.69 (-2.85 to -0.53), 0.0043 | 8.4, 2.3e-04 | 181,164 (19,056 / 117,730) | 7,694 | 0 |
| 30/60 km **(main)** | yes | -13.2 (-21.5 to -5.0), 0.0017 | -0.96 (-2.08 to 0.17), 0.095 | 15.7, 1.6e-07 | 171,566 (33,297 / 95,029) | 7,613 | 9,598 |
| 30/60 km | no | 1.9 (-5.6 to 9.4), 0.62 | -1.53 (-2.62 to -0.44), 0.0058 | 4.8, 0.008 | 181,164 (33,297 / 104,569) | 7,694 | 0 |
| 40/80 km | yes | -12.7 (-20.6 to -4.8), 0.0017 | -0.25 (-1.45 to 0.95), 0.68 | 8.7, 1.7e-04 | 171,584 (49,084 / 70,823) | 7,613 | 9,580 |
| 40/80 km | no | 5.1 (-2.0 to 12.2), 0.16 | -0.92 (-2.07 to 0.24), 0.12 | 1.4, 0.24 | 181,164 (49,084 / 78,966) | 7,694 | 0 |

*DRAFT – preliminary, window 1 only.* Description: with the buffer, the negative interaction below 3,000 m is
present for all three threshold pairs (−17.0, −13.2, −12.7, all CIs below 0). Without the buffer it is close to
zero for every pair (−2.9 to +5.1, all CIs include 0). Above 3,000 m all variants stay within about −1.7 to −0.2
km/h per 1,000 m. So the thresholds matter little; the buffer around the neighbouring airports (9,580–9,665 rows)
changes the sign of the main finding below 3,000 m. The group interprets this.

## Group tests with one observation per aircraft (CC-4)

Source: notebook 03, cell 9 (`src/group_tests.py`); tables `kruskal_by_altitude_band.csv`, `chi2_category_zone.csv`,
`chi2_category_zone_counts.csv`. Proposed 28.11.2026 choices: one random position per aircraft and band
(`random_state=42`); aircraft zone = zone with most positions (ties: nearer zone); `Unbekannt` left out.

**Kruskal-Wallis, ground speed near / middle / far within 2,000 m altitude bands** (8 bands tested; the three
bands above 15,000 m are empty and skipped; Holm correction over the 8 tested bands):

| Band (m) | n near / middle / far | Median km/h near / middle / far | H | p | p (Holm) | ε² |
|---|---|---|---|---|---|---|
| (−1000, 1000] | 1,740 / 231 / 448 | 246.9 / 175.6 / 183.7 | 534.7 | 7.7 × 10⁻¹¹⁷ | 6.2 × 10⁻¹¹⁶ | 0.221 |
| (1000, 3000] | 1,526 / 825 / 1,392 | 352.3 / 387.2 / 346.3 | 11.1 | 0.0038 | 0.012 | 0.003 |
| (3000, 5000] | 777 / 961 / 1,773 | 565.2 / 573.3 / 573.4 | 3.5 | 0.17 | 0.34 | 0.001 |
| (5000, 7000] | 300 / 806 / 2,334 | 667.6 / 674.5 / 683.0 | 12.2 | 0.0022 | 0.0089 | 0.004 |
| (7000, 9000] | 225 / 565 / 2,808 | 732.1 / 732.2 / 748.5 | 17.9 | 0.00013 | 0.0007 | 0.005 |
| (9000, 11000] | 450 / 1,091 / 3,255 | 831.3 / 825.8 / 801.4 | 44.1 | 2.6 × 10⁻¹⁰ | 1.8 × 10⁻⁹ | 0.009 |
| (11000, 13000] | 411 / 1,099 / 2,739 | 856.8 / 837.5 / 825.0 | 21.2 | 2.5 × 10⁻⁵ | 0.00015 | 0.005 |
| (13000, 15000] | 25 / 50 / 170 | 859.4 / 798.7 / 810.6 | 2.6 | 0.27 | 0.34 | 0.011 |

**Chi-squared, aircraft category × zone** (one row per aircraft): χ² = 187.9, df = 10, p = 5.3 × 10⁻³⁵,
n = 6,459 aircraft, Cramér's V = 0.12, 6 categories, smallest expected count 28.9 (no category merged),
1,154 aircraft with `Unbekannt` left out. Observed (expected) near-zone counts: Regionaljet 49 (28.9),
Business-Jet 142 (89.5), Kurzstrecke 301 (327.6), Sonstige 46 (71.5), Turboprop 18 (29.7), Langstrecke 160 (168.8).

*DRAFT – preliminary, window 1 only.* Description: after the Holm correction the zones differ in 6 of 8 bands,
but apart from the lowest band (ε² = 0.22) the effect sizes are below 0.01. The aircraft mix differs between zones
with a small effect (V = 0.12). The group interprets this.

## k-means: possible flight phases and aircraft profiles (CC-11)

Source: notebook 03, cells 13–14 (`src/clusters.py`); tables `cluster_points_diagnostics.csv`,
`cluster_points_centroids.csv`, `cluster_points_crosstab.csv`, `cluster_profiles_diagnostics.csv`,
`cluster_profiles_centroids.csv`, `cluster_profiles_crosstab.csv` (cross tables for every k = 2–6). Standardised
features, `KMeans(n_init=10, random_state=42)`. Rule fixed before looking (proposed 28.11.2026): describe the k
with the highest silhouette (ties: smaller k); profiles need at least 3 positions; points without a vertical rate
are dropped. Centroids in original units; category shares within each cluster.

**Diagnostics (silhouette on 5,000 rows):**

| k | Points: inertia | Points: silhouette | Profiles: inertia | Profiles: silhouette |
|---|---|---|---|---|
| 2 | 258,283 | 0.511 | 55,026 | 0.423 |
| 3 (chosen A) | 162,060 | 0.535 | 37,140 | 0.484 |
| 4 (chosen B) | 110,221 | 0.516 | 28,936 | 0.502 |
| 5 | 94,551 | 0.490 | 25,567 | 0.389 |
| 6 | 80,918 | 0.476 | 22,470 | 0.279 |

**A. Points, k = 3** (169,940 points; 1,626 without vertical rate dropped). Shares within each cluster: flight phase climb / descent / level; zone near / middle / far; category Kurzstrecke / Langstrecke / Regionaljet / Business-Jet / Turboprop / Sonstige / Unbekannt.

| Cluster | n (share) | Altitude m | Speed km/h | Vertical rate m/s | Climb / descent / level | Near / middle / far | Categories |
|---|---|---|---|---|---|---|---|
| 1 | 47,400 (28 %) | 2,484 | 354 | -3.3 | 6 % / 55 % / 40 % | 31 % / 27 % / 42 % | 34 % / 5 % / 6 % / 6 % / 7 % / 25 % / 18 % |
| 2 | 22,839 (13 %) | 5,292 | 607 | 10.8 | 100 % / 0 % / 0 % | 33 % / 20 % / 46 % | 59 % / 9 % / 9 % / 8 % / 3 % / 1 % / 12 % |
| 0 | 99,701 (59 %) | 10,362 | 803 | -0.9 | 7 % / 16 % / 77 % | 11 % / 26 % / 64 % | 62 % / 13 % / 6 % / 6 % / 1 % / 0 % / 12 % |

**B. Aircraft-day profiles, k = 4** (18,150 profiles with at least 3 positions; 3,989 with fewer dropped). Zone = majority zone of the profile.

| Cluster | n (share) | Median altitude m | Median speed km/h | Median abs. vertical rate m/s | Near share | Median distance km | Near / middle / far | Categories |
|---|---|---|---|---|---|---|---|---|
| 3 | 1,550 (9 %) | 1,907 | 233 | 1.5 | 3 % | 105 | 1 % / 23 % / 76 % | 1 % / 0 % / 1 % / 2 % / 12 % / 57 % / 27 % |
| 1 | 5,077 (28 %) | 4,884 | 588 | 6.0 | 41 % | 41 | 62 % / 12 % / 26 % | 50 % / 11 % / 8 % / 13 % / 3 % / 2 % / 13 % |
| 2 | 1,316 (7 %) | 6,949 | 680 | 6.8 | 2 % | 181 | 0 % / 1 % / 99 % | 56 % / 15 % / 5 % / 8 % / 2 % / 0 % / 15 % |
| 0 | 10,207 (56 %) | 10,763 | 814 | 0.8 | 11 % | 76 | 3 % / 23 % / 75 % | 56 % / 19 % / 4 % / 7 % / 1 % / 0 % / 12 % |

*DRAFT – preliminary, window 1 only.* Description: the point clusters line up with low traffic that is mostly
descending or level, climbing traffic (100 % climb by construction of the vertical-rate feature) and cruise. The
profile clusters separate cruise overflights, near-airport approach/departure days (62 % near), mid-altitude
transits far from the airports and slow low traffic dominated by Sonstige/Unbekannt. Flight phase is derived from
vertical_rate, so its cross table is not independent evidence. The group interprets this.

## Other observations from the run

- 1,363 clean observations (0.8 %) have a ground speed below 10 m/s; 1,164 of the 1,266 such rows above 300 m are
  in the categories Sonstige or Unbekannt (e.g. aircraft 4b44xx, probably gliders or balloons). They are kept
  (plausibility thresholds frozen in `docs/DECISIONS.md`).
- Notebook 03, cell 11 (exploratory Spearman correlation) uses the analysis day 13.11.2026; the date rule is still
  «Pending» in `docs/DECISIONS.md`.
- Notebook 04 needs `python src/postgres_mirror.py` after every `prepare.py` run (otherwise it stops with
  «Mirror is out of date»); afterwards all row counts match.
- No warnings or errors in any notebook.
