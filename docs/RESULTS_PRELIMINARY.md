# Preliminary results

> **Both windows, sleep period excluded. DRAFT – both windows, to be interpreted by the group.**
> Data: collection window 1 (12.11.2026 18:30 to 23.11.2026 08:00 UTC; the DarkWake period 23.11. 08:00 to
> 26.11. 18:30 UTC is excluded, see `docs/DECISIONS.md`, «Two collection windows, sleep period excluded») and
> window 2 (28.11.2026 15:00 to 02.12.2026 15:00 UTC). The numbers describe the data; the interpretation is the
> group's job (#23). The section «Changes vs. window 1 only» compares with the run of 28.11.2026.

Rebuilt on 03.12.2026 with `src/prepare.py` (both windows, wind for all 20 days), then notebooks 01–04 executed
unchanged (`jupyter nbconvert --execute` into a temporary copy, kernel `.venv`) and `src/presentation_figures.py`.
The tables are written to `outputs/tables/` (not in Git); rerun the notebooks to rebuild them. No notebook printed a
warning or an error. «Window 1 only» below is the run of 28.11.2026 (same code, same thresholds, same buffer).

## Data basis

| Item | Both windows | Window 1 | Window 2 | Source |
|---|---|---|---|---|
| Snapshots in the folder | 4,280 | 3,128 | 1,152 | `snapshot_bbox_audit.csv` |
| Snapshots used | 4,183 | 3,032 | 1,151 | `snapshot_bbox_audit.csv`, `collection_window_audit.csv` |
| Excluded: old bbox / sleep period / outside every window | 11 / 85 / 1 | 10 + 1 test run (old bbox), 85 | 0 (1 outside, see below) | `snapshot_bbox_audit.csv` |
| Rows after snapshot selection | 367,734 | | | `integration_audit.csv` |
| Clean observations (after the neighbour buffer) | 235,450 | 171,566 | 63,884 | `collection_window_audit.csv` |
| Distinct aircraft | 8,747 | 7,613 | 4,952 | `collection_window_audit.csv` |
| UTC dates with observations | 17 | 12 (12.–23.11.) | 5 (28.11.–2.12.) | `collection_window_audit.csv` |
| Coverage of valid 5-minute slots | 4,184 of 4,194 (99.76 %) | 3,032 of 3,042 (99.67 %) | 1,152 of 1,152 (100 %) | `outputs/tables/collection_coverage_windows.csv` |
| Type join (observations) | 88.8 % (208,979 of 235,450) | 88.8 % | 88.8 % | `metadata_integration_audit.csv` |
| Category «Unbekannt» (observations) | 14.0 % | 14.0 % | 14.0 % | `category_audit.csv` |
| Wind match | 100 % (99.8 % interpolated, 0.015 % with a level gap above 500 m) | | | `weather_integration_audit.csv` |

Rows per cleaning stage (`integration_audit.csv`): on the ground removed 107,748 (airborne 259,986), required field
missing 1,140, invalid or stale 10,004, altitude 2, speed 3, vertical rate 29, neighbour buffer 13,358; result
235,450.

**Boundary effect, not corrected.** The first snapshot of window 2 was requested at 28.11. 15:00:00 UTC, but OpenSky
stamped it 14:59:49. `prepare.py` assigns snapshots by this own timestamp, so it falls before `start_utc` and counts as
«outside windows»: 4,183 snapshots are used instead of 4,184 (the coverage table matches by request time and shows
4,184). Changing it would change the window rule, and was decided on 29.12.2026: nothing is changed (`docs/DECISIONS.md`).

**The time split (changed 29.12.2026, #61).** The main split «later window» (`model_comparison.split_by_window`)
trains on all of collection window 1 (12.–23.11., 171,566 rows) and tests on all of window 2 (28.11.–2.12.,
63,884 rows, 4,952 aircraft, 3,818 of them also in training). Sensitivity «window 1 only»: the first 70 % of the
dates of window 1 train (12.–19.11., 118,834 rows), the rest test (20.–23.11., 52,732 rows).

## Hypothesis 1 – altitude × zone interaction (CC-8)

Source: notebook 03, cell 3 (`src/inference.py`); tables `ols_main_coefficients.csv`, `ols_interaction_tests.csv`,
`ols_zone_slopes.csv`. Model: `speed_kmh ~ (alt_low_km + alt_high_km) * C(zone, Treatment('far')) + C(airport) +
C(flight_phase)`, OLS with standard errors clustered by aircraft (8,747 clusters). Altitude knot at 3,000 m.

**Interaction coefficients (difference in slope vs. the far zone), km/h per 1,000 m:**

| Term | Window 1 only: estimate (95 % CI), p | Both windows: estimate (95 % CI), p |
|---|---|---|
| below 3,000 m × near | −13.2 (−21.5 to −5.0), 0.0017 | −13.0 (−20.3 to −5.8), 4.0 × 10⁻⁴ |
| above 3,000 m × near | −1.0 (−2.1 to 0.2), 0.095 | −1.9 (−2.9 to −1.0), 1.3 × 10⁻⁴ |
| below 3,000 m × middle | 11.0 (4.2 to 17.7), 0.0014 | 10.8 (4.2 to 17.3), 0.0013 |
| above 3,000 m × middle | −1.0 (−1.9 to 0.0), 0.053 | −1.6 (−2.5 to −0.7), 6.1 × 10⁻⁴ |

**Joint Wald tests:**

| Test | Window 1 only: F (df), p | Both windows: F (df), p |
|---|---|---|
| near vs. far (2 interaction terms) | 15.7 (2, 7612), 1.6 × 10⁻⁷ | 32.9 (2, 8746), 5.6 × 10⁻¹⁵ |
| all zones (4 interaction terms) | 13.8 (4, 7612), 3.4 × 10⁻¹¹ | 26.9 (4, 8746), 3.1 × 10⁻²² |
| airport × altitude, near zone, reference ZRH (4 terms) | 17.4 (4, 4962), 3.4 × 10⁻¹⁴ | 15.2 (4, 5841), 2.3 × 10⁻¹² |
| category × altitude, reference Kurzstrecke (12 terms) | 118.1 (12, 7612), 3.1 × 10⁻²⁷¹ | 157.3 (12, 8746), below 10⁻³⁰⁰ (underflow) |

**Slopes per zone, km/h per 1,000 m (95 % CI):**

| Zone | Segment | Window 1 only | Both windows | Observations / aircraft (both) |
|---|---|---|---|---|
| near | below 3,000 m | 130.0 (123.8–136.1) | 127.4 (122.6–132.1) | 45,164 / 5,842 |
| near | above 3,000 m | 43.1 (42.4–43.9) | 43.3 (42.7–44.0) | 45,164 / 5,842 |
| middle | below 3,000 m | 154.2 (147.6–160.8) | 151.2 (145.3–157.1) | 58,912 / 6,927 |
| middle | above 3,000 m | 43.1 (42.2–44.0) | 43.7 (42.9–44.5) | 58,912 / 6,927 |
| far | below 3,000 m | 143.2 (137.5–148.9) | 140.4 (134.7–146.1) | 131,374 / 8,574 |
| far | above 3,000 m | 44.1 (42.8–45.4) | 45.2 (44.1–46.4) | 131,374 / 8,574 |

**Per airport (near zone only, slopes in km/h per 1,000 m).** There is no zone × altitude test per airport; the
variant fits the near zone with airport × altitude (`ols_airport_slopes.csv`, `ols_airport_coefficients.csv`).

| Airport | Segment | Window 1 only | Both windows | Observations / aircraft (both) |
|---|---|---|---|---|
| ZRH | below 3,000 m | 136.6 (126.1–147.2) | 132.6 (124.2–141.0) | 20,763 / 3,772 |
| ZRH | above 3,000 m | 41.8 (40.9–42.7) | 41.6 (40.8–42.4) | 20,763 / 3,772 |
| BSL | below 3,000 m | 129.5 (123.0–136.0) | 127.4 (121.3–133.4) | 11,081 / 3,426 |
| BSL | above 3,000 m | 38.2 (36.9–39.5) | 38.5 (37.4–39.7) | 11,081 / 3,426 |
| GVA | below 3,000 m | 127.8 (123.8–131.8) | 125.8 (122.3–129.3) | 13,320 / 3,124 |
| GVA | above 3,000 m | 41.1 (39.9–42.3) | 40.8 (39.8–41.8) | 13,320 / 3,124 |

All 7 categories have at least 20 aircraft in the category variant (`ols_category_levels.csv`).

*DRAFT – both windows, to be interpreted by the group.* Description, not interpretation: below 3,000 m the
near-zone slope is lower than the far-zone slope (−13.0 km/h per 1,000 m, CI −20.3 to −5.8); slide 11 expected a
positive near-zone interaction. Above 3,000 m the near-zone difference is about −1.9 km/h per 1,000 m and now
excludes zero (window 1 only: −1.0, CI including zero). The finding below 3,000 m depends on the neighbour buffer
(see the sensitivity table).

## Hypothesis 2 – models 0, A–D and RF (CC-9)

Source: notebook 02 (`src/model_comparison.py`); tables `model_metrics.csv` (also per zone),
`model_rmse_bootstrap.csv`, `model_metrics_window1_only.csv`. Target `speed_kmh`. RMSE in km/h over all zones, 95 %
bootstrap interval over test aircraft (200 samples). Split «later window»: see «The time split». Split «other
aircraft»: 30 % of the aircraft held out (69,641 rows, 2,625 aircraft).

| Model | RMSE later window | R² later window | RMSE other aircraft | R² other aircraft |
|---|---|---|---|---|
| 0: mean baseline | 243.2 (237.0–249.3) | −0.000 | 251.8 (242.6–260.3) | −0.001 |
| A: altitude knot | 100.0 (97.6–102.6) | 0.831 | 109.8 (106.8–112.5) | 0.809 |
| B: + zone, airport, distance, flight phase | 91.8 (89.7–94.0) | 0.858 | 103.9 (101.5–106.2) | 0.829 |
| C: B + aircraft category | 82.3 (80.6–84.1) | 0.885 | 95.5 (93.7–97.0) | 0.856 |
| D: C + wind | 70.0 (67.8–72.2) | 0.917 | 66.1 (63.8–68.2) | 0.931 |
| RF: random forest (B + lat/lon) | 79.8 (77.8–81.7) | 0.892 | 86.8 (85.1–89.0) | 0.881 |

Step sizes (RMSE, km/h, from unrounded values), later window: 0 → A −143.2; A → B −8.2; B → C −9.5; **C → D −12.3**.
Other aircraft: 0 → A −141.9; A → B −5.9; B → C −8.5; **C → D −29.4**. Wind is the largest single step after
altitude in both splits.

RMSE per zone, later window: near 267.7 (0), 89.5 (A), 78.0 (B), 73.7 (C), 63.9 (D), 68.4 (RF); middle 233.4, 90.1,
86.2, 77.6, 63.2, 79.0; far 239.0, 107.1, 98.1, 86.8, 74.5, 83.4. R² is not compared between zones.

**Sensitivity «window 1 only» (not the main result):**

| Model | 0 | A | B | C | D | RF |
|---|---|---|---|---|---|---|
| RMSE km/h | 232.9 | 104.9 | 100.6 | 93.5 | 60.4 | 84.9 |

*DRAFT – both windows, to be interpreted by the group.* Description: the wind step C → D is −33.1 km/h when the test
days are inside window 1 and −12.3 km/h when window 2 is the test set, so the size of the wind gain depends on the
test period. The cause was not examined.

## Leakage demonstration (random row split, not a result)

Source: notebook 02; table `model_metrics.csv`, split `random_rows_demo` (70,635 rows).

| Model | Random rows | Later window | Other aircraft | Random minus later window | Random minus other aircraft |
|---|---|---|---|---|---|
| RF | 86.0 | 79.8 | 86.8 | +6.2 | −0.9 |
| D | 65.9 | 70.0 | 66.1 | −4.1 | −0.2 |
| C | 94.7 | 82.3 | 95.5 | +12.4 | −0.8 |

On these data the random split is **not** better than the genuine splits: it is no better than «other aircraft»
(−0.9 to −0.2) and, for models C and RF, worse than «later window». The leakage effect seen on synthetic data
(positions seconds apart) does not appear here. *DRAFT – both windows:* a possible reason for the group to check is
that consecutive positions of one aircraft are five minutes apart, so neighbouring rows of one flight are much less
alike; for «later window» the test set is also a different period.

## Sensitivity of the zone thresholds (CC-12)

Source: notebook 03, cell 6 (`src/sensitivity.py`); table `zone_threshold_sensitivity.csv`, figure
`zone_threshold_sensitivity.png`. The main OLS model of hypothesis 1 refitted for 20/50, 30/60 and 40/80 km, each
with and without the neighbour-airport buffer (cleaning repeated in memory with the buffer rows kept). The main
variant reproduces the database (235,450 rows) and the CC-8 coefficients exactly (assertion in the notebook).
Interaction coefficients in km/h per 1,000 m vs. the far zone.

| Thresholds | Buffer | Window 1 only: below 3,000 m × near (95 % CI), p | Both: below 3,000 m × near (95 % CI), p | Both: above 3,000 m × near (95 % CI), p | Both: Wald F, p | Both: n obs. (near / far) | Aircraft | Buffer rows removed |
|---|---|---|---|---|---|---|---|---|
| 20/50 km | yes | −17.0 (−25.9 to −8.2), 1.6 × 10⁻⁴ | −16.7 (−24.1 to −9.2), 1.1 × 10⁻⁵ | −2.32 (−3.37 to −1.27), 1.5 × 10⁻⁵ | 45.9, 1.5 × 10⁻²⁰ | 235,326 (25,777 / 149,478) | 8,747 | 13,482 |
| 20/50 km | no | −2.9 (−11.0 to 5.2), 0.48 | −2.8 (−9.4 to 3.7), 0.39 | −2.70 (−3.72 to −1.67), 2.5 × 10⁻⁷ | 23.7, 5.5 × 10⁻¹¹ | 248,808 (25,777 / 162,755) | 8,844 | 0 |
| 30/60 km **(main)** | yes | −13.2 (−21.5 to −5.0), 0.0017 | −13.0 (−20.3 to −5.8), 4.0 × 10⁻⁴ | −1.95 (−2.94 to −0.95), 1.3 × 10⁻⁴ | 32.9, 5.6 × 10⁻¹⁵ | 235,450 (45,164 / 131,374) | 8,747 | 13,358 |
| 30/60 km | no | 1.9 (−5.6 to 9.4), 0.62 | 1.9 (−4.3 to 8.0), 0.55 | −2.47 (−3.43 to −1.50), 5.1 × 10⁻⁷ | 16.4, 7.6 × 10⁻⁸ | 248,808 (45,164 / 144,610) | 8,844 | 0 |
| 40/80 km | yes | −12.7 (−20.6 to −4.8), 0.0017 | −13.0 (−20.2 to −5.7), 4.4 × 10⁻⁴ | −0.95 (−2.01 to 0.10), 0.076 | 15.2, 2.5 × 10⁻⁷ | 235,491 (66,483 / 97,557) | 8,747 | 13,317 |
| 40/80 km | no | 5.1 (−2.0 to 12.2), 0.16 | 4.9 (−1.2 to 11.0), 0.11 | −1.57 (−2.59 to −0.55), 0.0025 | 4.6, 0.01 | 248,808 (66,483 / 108,662) | 8,844 | 0 |

*DRAFT – both windows, to be interpreted by the group.* Description: with the buffer, the negative interaction below
3,000 m is present for all three threshold pairs (−16.7, −13.0, −13.0, all CIs below 0). Without the buffer it is
close to zero for every pair (−2.8 to +4.9, all CIs include 0). Above 3,000 m the variants range from −2.7 to −0.95.
So the thresholds matter little, and the buffer around the neighbouring airports (13,317–13,482 rows) decides the sign
of the finding below 3,000 m, as on window 1 alone.

## Group tests with one observation per aircraft (CC-4)

Source: notebook 03, cell 9 (`src/group_tests.py`); tables `kruskal_by_altitude_band.csv`, `chi2_category_zone.csv`,
`chi2_category_zone_counts.csv`. Proposed 28.11.2026 choices: one random position per aircraft and band
(`random_state=42`); aircraft zone = zone with most positions (ties: nearer zone); `Unbekannt` left out.

**Kruskal-Wallis, ground speed near / middle / far within 2,000 m altitude bands** (8 bands tested; the three bands
above 15,000 m have fewer than 20 aircraft per zone and are skipped; Holm correction over the 8 tested bands):

| Band (m) | n near / middle / far | Median km/h near / middle / far | H | p | p (Holm) | ε² | Window 1 only: ε² |
|---|---|---|---|---|---|---|---|
| (−1000, 1000] | 2,147 / 279 / 550 | 248.8 / 173.9 / 180.3 | 683.5 | 3.7 × 10⁻¹⁴⁹ | 3.0 × 10⁻¹⁴⁸ | 0.230 | 0.221 |
| (1000, 3000] | 1,874 / 958 / 1,717 | 358.8 / 383.8 / 341.9 | 22.2 | 1.5 × 10⁻⁵ | 7.6 × 10⁻⁵ | 0.005 | 0.003 |
| (3000, 5000] | 894 / 1,162 / 2,226 | 565.4 / 578.6 / 571.6 | 6.3 | 0.043 | 0.087 | 0.001 | 0.001 |
| (5000, 7000] | 372 / 945 / 2,843 | 667.6 / 675.9 / 685.3 | 11.1 | 0.004 | 0.012 | 0.003 | 0.004 |
| (7000, 9000] | 274 / 683 / 3,329 | 735.6 / 743.5 / 752.8 | 14.2 | 8.1 × 10⁻⁴ | 0.0032 | 0.003 | 0.005 |
| (9000, 11000] | 482 / 1,241 / 3,750 | 841.0 / 826.2 / 805.6 | 52.8 | 3.4 × 10⁻¹² | 2.4 × 10⁻¹¹ | 0.010 | 0.009 |
| (11000, 13000] | 562 / 1,271 / 3,262 | 852.6 / 836.1 / 825.2 | 27.4 | 1.1 × 10⁻⁶ | 6.8 × 10⁻⁶ | 0.005 | 0.005 |
| (13000, 15000] | 26 / 74 / 235 | 875.0 / 806.9 / 813.3 | 5.7 | 0.059 | 0.087 | 0.017 | 0.011 |

**Chi-squared, aircraft category × zone** (one row per aircraft): χ² = 246.0, df = 10, p = 3.8 × 10⁻⁴⁷,
n = 7,385 aircraft, Cramér's V = 0.13, 6 categories, smallest expected count 29.3 (no category merged),
1,362 aircraft with `Unbekannt` left out. Observed (expected) near-zone counts: Regionaljet 46 (29.3),
Business-Jet 166 (101.2), Kurzstrecke 308 (330.6), Sonstige 53 (83.5), Turboprop 24 (34.2), Langstrecke 164 (182.3).
(Window 1 only: χ² = 187.9, n = 6,459, V = 0.12.)

*DRAFT – both windows, to be interpreted by the group.* Description: after the Holm correction the zones differ in
6 of 8 bands (same number as on window 1 alone); apart from the lowest band (ε² = 0.23) the effect sizes are
about 0.017 or below. The band (3000, 5000] is no longer significant after the Holm correction, as before. The
aircraft mix differs between zones with a small effect (V = 0.13).

## k-means: possible flight phases and aircraft profiles (CC-11)

Source: notebook 03, cells 15 and 17 (`src/clusters.py`); tables `cluster_points_diagnostics.csv`,
`cluster_points_centroids.csv`, `cluster_points_crosstab.csv`, `cluster_profiles_diagnostics.csv`,
`cluster_profiles_centroids.csv`, `cluster_profiles_crosstab.csv` (cross tables for every k = 2–6). Standardised
features, `KMeans(n_init=10, random_state=42)`. Rule fixed before looking (proposed 28.11.2026): describe the k
with the highest silhouette (ties: smaller k); profiles need at least 3 positions; points without a vertical rate
are dropped. Centroids in original units; category shares within each cluster.

**Diagnostics (silhouette on 5,000 rows):**

| k | Points: inertia | Points: silhouette | Profiles: inertia | Profiles: silhouette |
|---|---|---|---|---|
| 2 | 351,247 | 0.506 | 76,680 | 0.421 |
| 3 (chosen A) | 220,037 | 0.534 | 51,469 | 0.486 |
| 4 (chosen B) | 148,297 | 0.530 | 39,584 | 0.506 |
| 5 | 126,667 | 0.500 | 34,926 | 0.394 |
| 6 | 107,724 | 0.489 | 30,686 | 0.282 |

The chosen k is the same as on window 1 alone (3 for points, 4 for profiles).

**A. Points, k = 3** (233,207 points; 2,243 without vertical rate dropped). Shares within each cluster: flight phase climb / descent / level; zone near / middle / far; category Kurzstrecke / Langstrecke / Regionaljet / Business-Jet / Turboprop / Sonstige / Unbekannt.

| Cluster | n (share) | Altitude m | Speed km/h | Vertical rate m/s | Climb / descent / level | Near / middle / far | Categories |
|---|---|---|---|---|---|---|---|
| 1 | 65,461 (28 %) | 2,471 | 352 | −3.2 | 6 % / 54 % / 40 % | 31 % / 27 % / 43 % | 33 % / 5 % / 5 % / 6 % / 7 % / 26 % / 18 % |
| 2 | 31,509 (14 %) | 5,294 | 608 | 10.9 | 100 % / 0 % / 0 % | 33 % / 20 % / 47 % | 59 % / 9 % / 9 % / 8 % / 3 % / 1 % / 12 % |
| 0 | 136,237 (58 %) | 10,406 | 804 | −0.9 | 7 % / 17 % / 77 % | 11 % / 25 % / 64 % | 61 % / 13 % / 6 % / 6 % / 2 % / 0 % / 12 % |

**B. Aircraft-day profiles, k = 4** (25,248 profiles with at least 3 positions; 5,631 with fewer dropped). Zone = majority zone of the profile.

| Cluster | n (share) | Median altitude m | Median speed km/h | Median abs. vertical rate m/s | Near share | Median distance km | Near / middle / far | Categories |
|---|---|---|---|---|---|---|---|---|
| 3 | 2,303 (9 %) | 1,960 | 234 | 1.5 | 4 % | 102 | 1 % / 23 % / 76 % | 1 % / 0 % / 0 % / 2 % / 12 % / 59 % / 26 % |
| 1 | 7,061 (28 %) | 4,904 | 592 | 6.1 | 41 % | 41 | 63 % / 12 % / 25 % | 50 % / 11 % / 8 % / 13 % / 3 % / 2 % / 13 % |
| 2 | 1,788 (7 %) | 6,972 | 686 | 6.9 | 1 % | 182 | 0 % / 0 % / 100 % | 56 % / 15 % / 5 % / 8 % / 2 % / 0 % / 14 % |
| 0 | 14,096 (56 %) | 10,826 | 814 | 0.8 | 11 % | 76 | 3 % / 22 % / 75 % | 56 % / 19 % / 4 % / 7 % / 1 % / 0 % / 13 % |

*DRAFT – both windows, to be interpreted by the group.* Description: the clusters have the same structure as on
window 1 alone (low descending or level traffic, climbing traffic with 100 % climb by construction of the
vertical-rate feature, cruise; and for profiles cruise overflights, near-airport days with 63 % near, mid-altitude
transits far from the airports, slow low traffic dominated by Sonstige/Unbekannt). Flight phase is derived from
vertical_rate, so its cross table is not independent evidence.

## Changes vs. window 1 only

What changed clearly (same code, thresholds and buffer; 235,450 instead of 171,566 observations, 8,747 instead of
7,613 aircraft, 17 instead of 12 dates):

- **Hypothesis 1, below 3,000 m:** practically unchanged (−13.0 instead of −13.2 km/h per 1,000 m, CI narrower:
  −20.3 to −5.8 instead of −21.5 to −5.0). The near-vs-far Wald F doubled (15.7 → 32.9).
- **Hypothesis 1, above 3,000 m:** the near-zone difference moved from −1.0 (CI −2.1 to 0.2) to −1.9 (CI −2.9 to
  −1.0) and the middle-zone difference from −1.0 to −1.6; both now exclude zero.
- **Buffer dependence unchanged:** without the buffer the interaction below 3,000 m stays near zero (1.9, CI −4.3
  to 8.0).
- **Hypothesis 2, time split:** not directly comparable, because the split changed on 29.12.2026 (window 1 trains,
  window 2 tests). Against the window-1-only figures the RMSE is lower for A, B, C and RF (e.g. C 93.5 → 82.3) but
  higher for D (60.4 → 70.0). The other-aircraft split is close to before (D 62.9 → 66.1; C → D −34.4 → −29.4).
- **Leakage demo:** the sign of «random minus later window» is mixed (RF +6.2, D −4.1, C +12.4); against «other
  aircraft» it is still about zero or slightly negative.
- **Kruskal-Wallis, chi-squared, k-means, sensitivity:** same picture (6 of 8 bands significant after Holm,
  small ε² except the lowest band; V 0.12 → 0.13; same chosen k; same buffer dependence).

## Other observations from the run

- 1,976 clean observations (0.84 %) have a ground speed below 10 m/s; 1,689 of the 1,832 such rows above 300 m are
  in the categories Sonstige or Unbekannt (probably gliders or balloons). They are kept (plausibility thresholds
  frozen in `docs/DECISIONS.md`).
- Spearman correlation of altitude and ground speed (notebook 03, `src/correlations.py`,
  `exploratory_correlations.csv`): every one of the 17 UTC dates, one earliest position per aircraft and day. ρ
  (minimum / median / maximum): near 0.905 / 0.922 / 0.945, far 0.587 / 0.708 / 0.835; all 34 p-values stay far below
  0.001 after the Holm correction. Separate p-values do not test whether near and far differ (hypothesis 1 does).
- Notebook 04 needs `python src/postgres_mirror.py` after every `prepare.py` run (otherwise it stops with
  «Mirror is out of date»); afterwards all row counts match (SQLite = PostgreSQL, 14 tables).
- No warnings or errors in any notebook.

## Limitations of the data

*DRAFT – facts for the group's limitations section; no filter was added (decided 29.12.2026).*

- **74 observations above 9,000 m with a ground speed below 150 km/h** (44 near, 2 middle, 28 far; 69 aircraft; 73
  of the 74 use the barometric altitude). This is implausibly slow for that height; a possible but unchecked reason is
  a wrong altitude or speed report. They are inside the frozen plausibility thresholds and stay in the data (0.03 %).
- **First snapshot of window 2** (stamped 14:59:49 by OpenSky, 11 seconds before the window start) is not used: 120
  clean observations (0.05 %). See «Boundary effect» above.
