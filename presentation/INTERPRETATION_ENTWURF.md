# Interpretation: Entwurf und Hilfen (Pflicht 7)

**Dies ist ein Vorschlag, kein Ergebnis der Gruppe.** Die 15 Platzhalterzellen in den Notebooks bleiben leer, bis die Gruppe die Entscheide in `GRUPPENENTSCHEIDE_2026-12.md` (vor allem Split #61, Forschungsfrage, Spearman-Tag) getroffen hat und die Texte **in eigenen Worten** schreibt. Die Bewertung (Pflicht 7, Video) prüft unser Verständnis, nicht die Textqualität einer KI. Jede Zeile hier ist so gebaut, dass man sie nachrechnen kann: Zahl, Quelle, zulässige Aussage, Fallstrick, Formulierungsvorschlag.

Die Formulierungsvorschläge sind **auf Englisch**, weil die Notebook-Zellen englisch sind; die Erklärung drumherum ist deutsch. Alle Zahlen: beide Sammelfenster, Stand 4.12.2026, Quellen in `outputs/tables/` (nicht in Git, mit `python src/build_report.py` neu erzeugbar) und `docs/RESULTS_PRELIMINARY.md`. Zahlen, die vom Split-Entscheid #61 abhängen, sind mit «⚠ Split» markiert und müssen nach dem Entscheid neu eingesetzt werden.

## Fallstricke, die für alle Zellen gelten (Prüfung 4.4)

1. **Hypothese 1 ist nicht bestätigt** und hängt vom Puffer um die 10 Nachbarflughäfen ab: unter 3'000 m × near −13.0 km/h pro 1'000 m (95-%-KI −20.3 bis −5.8; Notebook 03, Zelle 3), ohne Puffer +1.9 (KI −4.3 bis 8.0). Das Vorzeichen wird vom Puffer bestimmt, nicht von den Schwellen (30/60 oder 20/50 oder 40/80 km).
2. **Assoziation statt Kausalität.** Die Koeffizienten beschreiben Zusammenhänge über alle beobachteten Positionen; sie sagen nicht, dass der Flughafen die Steigung «verursacht» (Flugzeugmix, Flugphase, Flugverfahren, Wetter, Ausschluss der Nachbarflughäfen).
3. **RMSE statt R² zwischen Gruppen.** R² hängt von der Streuung innerhalb der Gruppe ab; Zonen und Splits vergleicht man mit RMSE und MAE in km/h. R² nur innerhalb eines Modells beschreiben.
4. **Signifikant ≠ gross.** Mit 8'747 Flugzeugen werden kleine Effekte signifikant: ε² ist ausser im untersten Höhenband (0.23) höchstens 0.017; Cramér's V ist 0.13.
5. **Leakage-Demo ohne Effekt erklären, nicht verstecken.** Der erwartete Effekt (Zufallssplit besser) tritt auf unseren Daten nicht auf. Das ist ein Negativbefund und hat eine plausible, aber ungeprüfte Erklärung (Positionen eines Flugzeugs sind 5 Minuten auseinander).
6. **Modellwind ist keine Messung am Flugzeug** (0.5°-Raster, stündlich). «Wind erklärt die Geschwindigkeit» ist zu stark; zulässig ist «das Modell mit Wind hat einen kleineren RMSE».
7. **k-Means vorsichtig:** Cluster sind «mögliche» Flugphasen bzw. Flugmuster, keine verifizierten Typen; die Flugphase ist aus `vertical_rate` abgeleitet, die auch Merkmal ist (der Steigflug-Cluster ist per Konstruktion zu 100 % «climb»).
8. **Abdeckung:** Flugzeugtyp ist zu 88.8 % bekannt, 14.0 % der Beobachtungen sind «Unbekannt»; 1'362 Flugzeuge fehlen in Chi².

---

## Notebook 01: Daten und EDA (7 Zellen)

### 01-Z5 Ausschlüsse und Flugphase

- **Fakten:** Entfernt wird am meisten «am Boden»: 107'748 Zeilen = 29.3 % der Zeilen vor dieser Stufe (`excluded_rows_by_reason.csv`); danach Position/Kontakt zu alt oder ungültig 10'004 (3.9 %), Nachbarflughafen-Puffer 13'358 (5.4 %), fehlende Pflichtfelder 1'140, unplausible Werte 2 + 3 + 29. Höhe kommt zu 99.4 % aus `geo_altitude`: barometrisch 926 (far), 282 (middle), 174 (near) von 235'450 (SQLite, Tabelle `observations`). Flugphase: near 26.8 % climb, 37.2 % level, 35.5 % descent, 0.4 % unknown; middle 15.8 / 60.5 / 22.8 / 0.9 %; far 17.7 / 59.5 / 21.6 / 1.2 % (`flight_phase_by_zone.csv`).
- **Zulässig:** Climb/Descent kommen nahe den Flughäfen häufiger vor (62.3 % der near-Beobachtungen gegenüber 39.3 % far), «level» dominiert fern. «unknown» ist klein (≤ 1.2 %).
- **Fallstrick:** Schwellen und Puffer sind «Proposed»; die Flugphase hängt am ±2.5-m/s-Schwellenwert; 29 % «am Boden» ist normal bei Flughäfen im Ausschnitt, kein Datenfehler.
- **Formulierungsvorschlag (von der Gruppe prüfen und in eigenen Worten übernehmen):** *«The largest exclusion is aircraft on the ground (107,748 rows, 29.3 % of the rows before that stage); all plausibility filters together remove only 34 rows. 99.4 % of the altitudes come from the geometric altitude. Climbing or descending observations are more frequent near the airports (62.3 %) than far away (39.3 %), where level flight dominates (59.5 %). The thresholds and the neighbour buffer are proposals of the group, see DECISIONS.md.»*

### 01-Z9 Abdeckung, Karte, Audit (Zelle nach Zelle 8)

- **Fakten:** 4'184 von 4'194 gültigen Slots (99.76 %), 17 UTC-Tage; 235'450 Beobachtungen, 8'747 Flugzeuge (`collection_coverage_windows.csv`, `date_coverage.csv`). Karte: Stichprobe von 1'500 Beobachtungen (`random_state=42`). Wind-Audit: Match 100 %, 99.8 % interpoliert, 0.015 % mit Höhenlücke über 500 m (`weather_integration_audit.csv`). Typ-Join 88.8 % (`metadata_integration_audit.csv`). Übersicht: `integration_overview.png`.
- **Zulässig:** Beschreiben, wo die Daten dicht sind (um ZRH, GVA, BSL) und dass die Karte nur eine Stichprobe zeigt. Wiederholte Beobachtungen desselben Flugzeugs sind nicht unabhängig.
- **Fallstrick:** ADS-B-Abdeckung ist nicht überall gleich (Verzerrung zu Gebieten mit Empfängern); die Zonen haben sehr unterschiedlich viele Flugzeuge (near 5'842, middle 6'927, far 8'574 in Hypothese 1) und Höhenüberlappung ist nicht überall gegeben (Band 13–15 km hat 152/360/907 Beobachtungen). Die Zelle verlangt «aircraft-balanced sensitivity before final conclusions»: die Chi²- und Kruskal-Tests nutzen eine Position pro Flugzeug (Notebook 03, Zelle 9); das kann man als diese Prüfung nennen.
- **Formulierungsvorschlag:** *«The collection covers 4,184 of 4,194 valid five-minute slots (99.76 %) on 17 UTC dates; the sleep period of the collector (23–26 Nov) is excluded and documented. The map shows a random sample of 1,500 observations, so density on the map is not traffic density. Joins keep every row: the airport join lost none, the aircraft type matched 88.8 % of the observations (the rest is kept as “Unbekannt”), the wind matched 100 %, 99.8 % of them interpolated between pressure levels.»*

### 01-Z14 Wind nach Höhenband und Zone

- **Fakten (`wind_by_altitude_zone.csv`):** Windgeschwindigkeit nimmt mit der Höhe zu: 3.0–5.6 m/s im untersten Band, 31.4–32.5 m/s auf 9–13 km. Mittlerer Rückenwind (positiv) nahe den Flughäfen: −2.3 (−1…1 km), −3.4 (1…3 km), +3.2 (3…5 km), −3.3 (7…9 km), +1.9 (9…11 km), +5.2 (11…13 km); far auf 9–13 km −3.5 und −3.0 (Gegenwindanteil 0.55–0.57). Interpolation: mindestens 99.5 % in jedem Band bis 13 km, 55–68 % im Band 13–15 km (`wind_interpolation_by_altitude.csv`, max. Höhenlücke 1'152 m).
- **Zulässig:** Der Modellwind wird mit der Höhe stärker; near und far haben in demselben Band teils verschiedene mittlere Rückenwinde (z. B. 11–13 km: +5.2 gegenüber −3.0 m/s). Das kann am Richtungsmix liegen (Ost/West), nicht am Flughafen.
- **Fallstrick:** Mittelwerte über Beobachtungen gewichten oft gesehene Flugzeuge stärker; Bänder mit wenigen Flugzeugen (13–15 km: 117/191/318) nicht deuten; Modellwind, nicht Messwind.
- **Formulierungsvorschlag:** *«Modelled wind speed rises from 3–6 m/s below 1,000 m to about 32 m/s between 9,000 and 13,000 m. Mean tailwind differs between near and far in the same band (for example +5.2 vs. −3.0 m/s at 11–13 km), which is more likely a consequence of the different mix of east- and westbound flights than of the airport itself (see the next block). The band above 13,000 m has fewer than 320 aircraft per zone and only 55–68 % interpolated rows; we do not interpret it.»*

### 01-Z16 Bodengeschwindigkeit gegen geschätzte Fluggeschwindigkeit

- **Fakten (eigene Nachrechnung aus `observations` und `observation_wind`, Median pro 2'000-m-Band; Notebook-Zelle 15 zeigt dieselbe Tabelle):** Median Bodengeschwindigkeit gegen geschätzte Fluggeschwindigkeit in m/s: 0–1 km 55.8 / 57.2; 1–3 km 85.2 / 92.1; 3–5 km 157.4 / 157.4; 5–7 km 185.5 / 187.9; 7–9 km 205.4 / 209.5; 9–11 km 222.7 / 230.0; 11–13 km 227.4 / 230.2. Die Fluggeschwindigkeit liegt im Median 0–7 m/s über der Bodengeschwindigkeit; der grösste Abstand ist auf 9–11 km (+7.3) und 1–3 km (+7.0).
- **Zulässig:** Der Median der geschätzten Fluggeschwindigkeit liegt auf fast allen Höhen leicht über dem der Bodengeschwindigkeit, es gibt keinen grossen systematischen Abstand. (Passt dazu, dass Ost- und Westflüge den Wind im Mittel aufheben.)
- **Fallstrick:** Die Schätzung erbt jeden Windfehler; `airspeed_est_ms` ist nie ein Merkmal (Leakage). Der Median über alle Richtungen versteckt den Effekt je Richtung (nächster Block).
- **Formulierungsvorschlag:** *«The median of the estimated airspeed is 0–7 m/s above the median ground speed in every band with enough aircraft; the largest gaps are at 9–11 km (+7.3 m/s) and 1–3 km (+7.0 m/s). Because eastbound and westbound flights have opposite tailwinds, the all-direction median hides most of the wind effect (see the next block). The estimate contains every error of the model wind and is never used as a feature.»*

### 01-Z18 Rückenwind nach Flugrichtung

- **Fakten (`tailwind_by_direction.csv`, Median Rückenwind m/s):** Ostflüge: +0.2 (−1…1 km), +2.0, +10.2 (3–5 km), +12.9, +15.0, +20.1 (9–11 km), +20.2 (11–13 km). Westflüge: −2.2, −6.2, −8.4, −12.9, −15.5, −19.7, −19.5. Nord/Süd: Median zwischen −2.3 und +1.0 in allen Bändern bis 13 km. Flugzeuge hinter jeder Box: z. B. 2'988 (Ost, 9–11 km), 3'030 (West), 3'797 (Nord/Süd).
- **Zulässig:** Die Daten zeigen den erwarteten Westwind (Jetstream): Ostflüge haben ab etwa 3 km einen Rückenwind von 10–20 m/s, Westflüge entsprechend einen Gegenwind; Nord/Süd-Flüge haben im Median keinen Rückenwind, dafür Seitenwind (z. B. −8.6 m/s auf 11–13 km).
- **Fallstrick:** Beobachtungen, nicht Flugzeuge, sind in den Mittelwerten; Modellwind; die Richtungssektoren sind eine Festlegung (Ost 45–135°, West 225–315°).
- **Formulierungsvorschlag:** *«Eastbound flights have a median tailwind of 10–20 m/s from 3,000 m upwards, westbound flights a headwind of the same size, while north/south flights have a median tailwind close to zero (−2.3 to +1.0 m/s up to 13 km) and mostly crosswind. This is what a westerly jet stream looks like in the model data. Each box above 3,000 m rests on about 2,000–3,800 aircraft; the thin bands below 1,000 m and above 13,000 m are not interpreted.»* (Zahl der Flugzeuge je Box bitte aus der Tabelle prüfen: 2'061–3'797 für die Bänder 3–13 km.)

### 01-Z20 Flugzeugkategorie nach Zone

- **Fakten (`category_share_by_zone.csv`, `category_coverage_by_airport_zone.csv`):** Anteil «Unbekannt» an den Beobachtungen: near 12.0 %, middle 13.9 %, far 14.7 %; nach Flughafen und Zone bekannte Kategorie 83.9–88.9 %. Kurzstrecke: 56.1 % der near-Beobachtungen, 52.6 % middle, 50.8 % far; als Anteil der Flugzeuge 45.1 / 40.9 / 37.3 %. Business-Jet 7.1 % der near-Beobachtungen, 12.2 % der near-Flugzeuge; Langstrecke 9.6 % der Beobachtungen, 18.2 % der Flugzeuge.
- **Zulässig:** Beobachtungs- und Flugzeuganteile erzählen nicht dieselbe Geschichte (Business-Jets und Langstrecke haben viele Flugzeuge mit wenigen Beobachtungen, Kurzstrecke und Regionaljet umgekehrt). Der Anteil «Unbekannt» steigt von near nach far leicht (12.0 → 14.7 %), die Metadaten-Abdeckung ist in LSZH far am tiefsten (86.6 %).
- **Fallstrick:** Abdeckungsverzerrung der Typ-Datenbank; Turboprop (186–317 Flugzeuge) und Regionaljet (244–283) sind klein; Flugzeuge in zwei Zonen zählen in beiden.
- **Formulierungsvorschlag:** *«The share of “Unbekannt” grows slightly from the near zone (12.0 % of the observations) to the far zone (14.7 %); metadata coverage per airport and zone lies between 86.6 and 91.7 %. Short-haul aircraft make up 51–56 % of the observations but only 37–45 % of the aircraft, whereas business jets and long-haul aircraft have many aircraft with few observations: a few frequently observed aircraft dominate the observation shares. Turboprop and regional jets have fewer than 320 aircraft per zone and are compared with caution.»*

### 01-Z22 Windkarte

- **Fakten:** Dargestellt ist die Stunde mit den meisten zugeordneten Beobachtungen: 14.11.2026 14:00 UTC, 250 hPa (ca. 10'344 m) (`outputs/figures/wind_map.png`, erzeugt in dieser Sitzung). Gitter 0.5°. Rückenwindskala ±26 m/s.
- **Zulässig:** Pfeile zeigen, wohin der Wind weht (`wind_dir_deg + 180°`), vorwiegend nach Osten; passt zur Richtungstabelle (Ostflüge +, Westflüge −). Kreise sind nach dem Wind in der eigenen Flughöhe gefärbt, nicht nach den Pfeilen der 250-hPa-Fläche.
- **Fallstrick:** Tiefe Flugzeuge können von den Pfeilen abweichen; Raster 0.5°, keine lokalen Details deuten; eine einzelne Stunde ist ein Beispiel, kein Beleg.
- **Formulierungsvorschlag:** *«The map shows the hour with the most matched observations (14 Nov 2026, 14:00 UTC) at 250 hPa (about 10.3 km). The arrows mostly point east, consistent with the tailwind of eastbound flights in the previous block. The colour of a circle is the wind at the aircraft's own altitude, so low aircraft can differ from the arrows. One hour on a 0.5° grid illustrates the wind field; it is not evidence on its own.»* (Richtung «vorwiegend nach Osten» bitte auf der Karte selbst prüfen, sie wurde hier nur aus dem Screenshot abgelesen.)

## Notebook 02: Modelle (1 Zelle)

### 02-Z8 Interpretation

- **Fakten ⚠ Split (Option 1 wie heute; Quelle `model_metrics.csv`, `model_rmse_bootstrap.csv`):** RMSE alle Zonen, spätere Tage: 0: 241.5 (KI 235.5–247.4); A 99.5 (96.9–101.9); B 91.4 (89.3–93.5); C 82.0 (80.5–84.0); D 69.5 (67.4–71.7); RF 79.5 (77.6–81.5). Schritte: A → B −8.1, B → C −9.4, C → D −12.5. Andere Flugzeuge: A 109.8, B 103.9, C 95.5, D 66.1; Schritte −5.9, −8.5, **−29.4**. R² später: A 0.830, B 0.857, C 0.885, D 0.917. Zonen (RMSE D): near 64.0, middle 62.9, far 73.9; Modell 0: near 267.2, far 236.9.
- **Zulässig:** Der grösste Gewinn kommt von 0 → A (Höhe): −142 km/h. Danach bringt Wind (C → D) den grössten Schritt in beiden Splits; die Intervalle von C und D überlappen im Split «spätere Tage» nicht. Der Zonenunterschied im Modell D ist klein gegenüber den Modellschritten (far schlechter als near/middle). Die Erwartung der Folie 10 «den grössten Sprung bringt der Ort (B)» ist **nicht** bestätigt: A → B bringt −8.1.
- **Fallstrick:** Der Wind-Gewinn hängt vom Testzeitraum ab (Entscheid #61: −12.3 bei Test Fenster 2, −33.1 bei Test nur Fenster 1); die Aussage «Wind hilft» gilt, die Grösse nicht. R² nicht zwischen Zonen oder zwischen Splits vergleichen (0.917 gegen 0.931), nur RMSE. Modell D ist auf «späteren Tagen» schlechter als auf «anderen Flugzeugen» (69.5 gegen 66.1). Leakage-Demo: Zufallssplit RF 86.0, D 65.9, C 94.7, also nicht besser als die echten Splits (RF −0.9, D −0.2, C −0.8 gegenüber «andere Flugzeuge»); gegenüber «spätere Tage» RF +6.5, D −3.6, C +12.7 (gemischt). Mögliche, ungeprüfte Erklärung: Positionen sind 5 Minuten auseinander. Die Erwartung «Zufallssplit überschätzt die Güte» ist auf unseren Daten **nicht bestätigt**.
- **Formulierungsvorschlag:** *«Altitude alone removes most of the error (RMSE 241.5 → 99.5 km/h). Among the added inputs, the modelled wind brings the largest step (C → D: −12.5 km/h on later days, −29.4 km/h on unseen aircraft), larger than zone and airport (A → B: −8.1) and than the aircraft category (B → C: −9.4); the bootstrap intervals of C and D do not overlap. The size of the wind gain depends on the test period (it is smaller when the test set is mostly window 2), so we report the direction, not a fixed number. We compare zones with RMSE only. The random split is not better than the genuine splits on our data, so we could not reproduce the leakage effect seen on synthetic data; one possible reason, which we did not test, is that consecutive positions of one aircraft are five minutes apart. The random split is a demonstration and never a result.»*

## Notebook 03: Statistik und Cluster (4 Zellen plus Spearman)

### 03-Z4 Höhe × Zone (Hypothese 1)

- **Fakten (`ols_main_coefficients.csv`, `ols_zone_slopes.csv`, `ols_interaction_tests.csv`, `ols_residual_profile.csv`):** Interaktion near gegen far, km/h pro 1'000 m: unter 3'000 m −13.0 (−20.3 bis −5.8), p = 4.0 × 10⁻⁴; über 3'000 m −1.9 (−2.9 bis −1.0), p = 1.3 × 10⁻⁴. Wald near gegen far: F = 32.9 (2, 8746), p = 5.6 × 10⁻¹⁵. Steigungen unter 3'000 m: near 127.4 (122.6–132.1), middle 151.2, far 140.4 (134.7–146.1); über 3'000 m: 43.3, 43.7, 45.2. Pro Flughafen (near, unter 3'000 m): ZRH 132.6, BSL 127.4, GVA 125.8. Residuenprofil: nicht flach (Median-Residuen far z. B. +37.0 bei 5–6 km, −20.4 bei 11–12 km, −29.7 bei 12–13 km; bei 13 km und mehr −33 bis −116 mit nur 6–885 Beobachtungen).
- **Zulässig:** Hypothese 1 (positive Interaktion) ist **nicht bestätigt**: unter 3'000 m steigt die Geschwindigkeit nahe den Flughäfen weniger stark mit der Höhe als im Streckenflug; über 3'000 m ist der Unterschied sehr klein (−1.9 von etwa 45 km/h pro 1'000 m). Mit dem Puffer ist der Unterschied unter 3'000 m negativ (siehe 03-Z7: er hängt am Puffer). Die Steigung über 3'000 m ist in allen Zonen ähnlich (43–45).
- **Fallstrick:** Assoziation, nicht Kausalität: der Flugzeugmix je Zone unterscheidet sich (siehe 03-Z10), Steigflugprofile (250-kt-Grenze), Flugphase ist nur als Kontrolle enthalten. Das Residuenprofil zeigt systematische Muster; ein zweiter Knick (`altitude_knot2_m`) wurde nicht eingeführt und wird nur nach der Form des Profils, nie nach p-Werten diskutiert. Den Befund nicht umdeuten, weil er die Erwartung nicht erfüllt.
- **Formulierungsvorschlag:** *«Hypothesis 1 (a steeper rise of speed with altitude near the airports) is not supported. Below 3,000 m the near-zone slope is 127.4 km/h per 1,000 m against 140.4 in the far zone: the interaction is −13.0 km/h per 1,000 m (95 % CI −20.3 to −5.8, p = 0.0004, standard errors clustered by aircraft). Above 3,000 m the near–far difference is −1.9 km/h per 1,000 m on a slope of about 45, which is statistically clear but small. These numbers are associations over all observed positions; they do not show that the airport causes the difference (aircraft mix, flight procedures and flight phase differ between zones). The residual profile is not flat, so the knot model is a simplification; we did not add a second knot.»*

### 03-Z7 Sensitivität

- **Fakten (`zone_threshold_sensitivity.csv`):** Mit Puffer unter 3'000 m × near: −16.7 (20/50 km), −13.0 (30/60, Hauptvariante), −13.0 (40/80); alle KI unter 0. Ohne Puffer: −2.8, +1.9, +4.9, alle KI schliessen 0 ein. Der Puffer entfernt 13'317–13'482 Zeilen. Über 3'000 m: −2.7 bis −0.95.
- **Zulässig:** Die Schwellen sind kaum wichtig, **der Puffer entscheidet das Vorzeichen** unter 3'000 m. Das Ergebnis ist also nicht robust gegen diese Entscheidung.
- **Fallstrick:** Nicht sagen, «mit Puffer ist richtig» wegen des Ergebnisses; der Puffer wurde am 17.11. vor den Daten festgelegt (begründet: Anflüge und Abflüge der Nachbarflughäfen sind keine Streckenflüge); beide Varianten zeigen. Warum der Puffer wirkt, wurde nicht untersucht (Zeilen im Puffer sind tiefe Anflug-/Abflugzeilen der Nachbarn, die als far zählen würden).
- **Formulierungsvorschlag:** *«The finding below 3,000 m is not robust: with the neighbour-airport buffer the interaction is negative for all three threshold pairs (−16.7, −13.0, −13.0 km/h per 1,000 m, all intervals below 0); without the buffer it is close to zero (−2.8 to +4.9, all intervals include 0). The thresholds matter little, the buffer (about 13,400 rows) decides the sign. The buffer was fixed on 17 Nov before the data were analysed, and we report both variants.»*

### 03-Z10 Gruppentests (Kruskal-Wallis, Chi²)

- **Fakten (`kruskal_by_altitude_band.csv`, `chi2_category_zone.csv`):** In 6 von 8 Bändern unterscheiden sich die Zonen nach Holm (p Holm < 0.05; nicht signifikant: 3–5 km mit 0.087 und 13–15 km mit 0.087). ε²: −1…1 km 0.230 (Median near 248.8 / middle 173.9 / far 180.3 km/h), alle anderen Bänder höchstens 0.017 (grösster: 13–15 km 0.017; 9–11 km 0.010). Chi² Kategorie × Zone: χ² = 246.0, df = 10, p = 3.8 × 10⁻⁴⁷, V = 0.129, n = 7'385 Flugzeuge, 1'362 «Unbekannt» ausgelassen; beobachtet gegen erwartet in near: Business-Jet 166 (101.2), Regionaljet 46 (29.3), Kurzstrecke 308 (330.6), Sonstige 53 (83.5).
- **Zulässig:** Nur im untersten Band (−1…1 km) ist der Zonenunterschied gross (ε² = 0.23: near fliegt dort viel schneller, Anflug/Abflug), sonst klein. Der Flugzeugmix unterscheidet sich zwischen den Zonen mit kleinem Effekt (V = 0.13): near hat mehr Business-Jets und Regionaljets, weniger Sonstige.
- **Fallstrick:** «Signifikant» ist hier fast immer wahr und sagt wenig; der Flugzeugmix kann einen Teil der Geschwindigkeitsunterschiede erklären (nicht getestet); 1'362 Flugzeuge ohne Typ fehlen in Chi² (Abdeckungsverzerrung); die Bänder 15–21 km wurden übersprungen (weniger als 20 Flugzeuge je Zone).
- **Formulierungsvorschlag:** *«After the Holm correction the zones differ in ground speed in 6 of 8 altitude bands, but the effect is large only in the lowest band (ε² = 0.23); in all other bands ε² is 0.017 or less, so these are small differences found with many aircraft. The aircraft mix also differs between zones (χ² = 246.0, df = 10, p < 10⁻⁴⁵, Cramér's V = 0.13, a small effect; 1,362 aircraft without type are left out). Part of the speed differences between zones may therefore be caused by the different mix of aircraft; we did not test this.»*

### 03-Z11/12 Spearman (keine Platzhalterzelle, aber nötig für Bonus 4)

- **Fakten:** Notebook-Zelle 11 (13.11., eine Position pro Flugzeug): near ρ = 0.933 (n = 267), far ρ = 0.757 (n = 1'631), beide p < 0.001 (`exploratory_correlations.csv`). Über alle 17 Tage: near 0.905–0.945, far 0.587–0.835 (siehe `GRUPPENENTSCHEIDE_2026-12.md`, Entscheid 2).
- **Zulässig:** Höhe und Geschwindigkeit hängen in beiden Zonen stark monoton zusammen, nahe den Flughäfen stärker als weit weg. Das ist eine triviale, erwartbare Beziehung (Steig- und Sinkflug).
- **Fallstrick:** Zwei getrennte p-Werte testen nicht, ob sich near und far unterscheiden (das tut Hypothese 1); Abhängigkeit durch gemeinsames Wetter und Tageszeit; die Wahl des Tags (Entscheid 2). Ein p-Wert ist nicht die Wahrscheinlichkeit, dass die Hypothese stimmt.
- **Formulierungsvorschlag:** *«Altitude and ground speed are strongly and monotonically related in both zones (Spearman ρ = 0.93 near, 0.76 far on 13 Nov; across all 17 days 0.91–0.95 near and 0.59–0.84 far). The p-values are tiny but add little because the relation is expected for climbing and descending aircraft; two separate p-values also do not test whether near and far differ, which is the question of hypothesis 1.»*

### 03-Z15 k-Means

- **Fakten (`cluster_points_*.csv`, `cluster_profiles_*.csv`):** Punkte, k = 3 (höchste Silhouette 0.534): Cluster 1 28 % (2'471 m, 352 km/h, −3.2 m/s, 54 % descent), Cluster 2 14 % (5'294 m, 608 km/h, +10.9 m/s, 100 % climb), Cluster 0 58 % (10'406 m, 804 km/h, 77 % level). Profile, k = 4 (Silhouette 0.506): Cluster 0 56 % (10'826 m, 814 km/h), Cluster 1 28 % (4'904 m, 592 km/h, 41 % der Positionen near, 63 % near), Cluster 2 7 % (6'972 m, 686 km/h, 100 % far), Cluster 3 9 % (1'960 m, 234 km/h, 59 % Sonstige, 26 % Unbekannt). Silhouette k = 2–6 Punkte: 0.506, 0.534, 0.530, 0.500, 0.489; Profile 0.421, 0.486, 0.506, 0.394, 0.282.
- **Zulässig:** Punkte-Cluster lassen sich vorsichtig als «möglicherweise Flugphasen» (tiefer Sinkflug oder Anflug, Steigflug, Reiseflug) lesen; Profil-Cluster als «mögliche Flugmuster» (Reise-Überflüge, Flugzeuge um den Flughafen, Transit in mittlerer Höhe, langsame tiefe Flugzeuge, die meist Sonstige/Unbekannt sind). Die Silhouette von k = 3 und k = 4 liegt bei den Punkten nahe beieinander (0.534 / 0.530), das gewählte k folgt der vorab festgelegten Regel.
- **Fallstrick:** Flugphase ist aus `vertical_rate` abgeleitet und diese ist Merkmal: der Steigflug-Cluster ist per Konstruktion 100 % «climb», die Kreuztabelle ist keine unabhängige Evidenz; keinen Chi² von Geschwindigkeitsklassen gegen diese Cluster als Beleg rechnen; Cluster sind keine verifizierten Flugzeugtypen; die Wahl von k nicht nach dem schönsten Bild.
- **Formulierungsvorschlag:** *«The point-level k-means (k = 3, highest silhouette 0.534) separates low descending or level traffic (28 %), a climbing cluster (14 %) and cruise (58 %); we read them cautiously as possible flight phases. Because the flight phase is derived from the vertical rate, which is also a clustering feature, the cross table with the flight phase is descriptive and not independent evidence. The aircraft-day profiles (k = 4, silhouette 0.506) show cruise overflights (56 %), days around the airports (28 %), mid-altitude transits far from the airports (7 %) and slow low traffic dominated by “Sonstige” and “Unbekannt” (9 %); these are possible flight patterns, not verified aircraft types. Another k can be inspected in the CSV files, which contain all k = 2–6.»*

## Notebook 04: PostgreSQL (3 Zellen)

### 04-Z6 Join

- **Fakten (`postgres_airport_zone_wind.csv`):** Mittlerer Rückenwind (m/s) near/middle/far: LFSB +1.08 / −0.01 / −0.48; LSGG −1.31 / −4.62 / **−9.76**; LSZH −0.03 / +1.55 / +1.00. Beobachtungen und Flugzeuge je Gruppe: 11'081–73'601 und 3'124–7'267. Alle Gruppen haben mindestens 3'124 Flugzeuge.
- **Zulässig:** Alle neun Gruppen sind gross genug zum Vergleichen. Genf hat im Mittel deutlich mehr Gegenwind (far −9.76 m/s) als Zürich und Basel; das ist die mittlere Windkomponente der beobachteten Flüge, nicht der Wind am Flughafen.
- **Fallstrick:** Mittel über Beobachtungen gewichten oft gesehene Flugzeuge stärker; der Richtungsmix je Flughafen (mehr Ost- oder Westflüge) kann den Unterschied erklären (nicht getestet).
- **Formulierungsvorschlag:** *«All nine airport–zone groups have more than 3,100 aircraft and can be compared. The mean tailwind is similar around Zurich and Basel (−0.5 to +1.6 m/s) but clearly negative around Geneva, in particular in the far zone (−9.8 m/s). The mean is taken over observations and depends on the share of east- and westbound flights at each airport, which we did not test.»*

### 04-Z9 Zone und Höhenband

- **Fakten (`postgres_zone_altitude_band.csv`, Median Bodengeschwindigkeit m/s): −1…1 km near 67.8, middle 43.8, far 46.4; 1…3 km 98.3 / 92.0 / 60.4; 9…11 km 227.8 / 224.1 / 221.3; 11…13 km 235.5 / 228.5 / 225.0. Medianer Rückenwind im selben Band: 9…11 km +2.6 / −3.2 / −5.8; 11…13 km +8.4 / −0.3 / −5.1.
- **Zulässig:** Im selben Höhenband unterscheiden sich die Zonen: tief (bis 3 km) fliegt near deutlich schneller als far (+21 m/s im ersten Band, +38 m/s im zweiten), im Reiseflug ist der Unterschied klein (6.5 m/s im Band 9–11 km, 10.5 m/s im Band 11–13 km), und er geht mit unterschiedlichem Rückenwind einher (near +8.4, far −5.1 m/s im Band 11–13 km).
- **Fallstrick:** Bevor man ein Verhalten der Flugzeuge als Ursache nennt, den Windunterschied vergleichen (er kann bis zu 13 m/s ausmachen und erklärt dann den ganzen Reiseflug-Unterschied); der Höhenmix innerhalb des Bands wird nicht kontrolliert.
- **Formulierungsvorschlag:** *«Within the same altitude band the near zone is faster below 3,000 m (median 67.8 vs. 46.4 m/s at −1,000–1,000 m and 98.3 vs. 60.4 m/s at 1,000–3,000 m) while the differences in cruise are small (6.5 and 10.5 m/s at 9–11 and 11–13 km). In the cruise bands the near zone also has a higher median tailwind (+8.4 vs. −5.1 m/s at 11–13 km), which is of similar size to the speed difference, so the wind rather than the behaviour of the aircraft can account for it. We did not control for the altitude mix within a band.»*

### 04-Z12 Schnellste Flugzeuge

- **Fakten (`postgres_fastest_per_airport.csv`):** Die fünf schnellsten je Flughafen fliegen 324–333 m/s (1'167–1'198 km/h) auf 9'840–12'600 m mit Rückenwind 61–80 m/s; Typen B77W, A359, A35K, B78X, einzelne «Unbekannt». Beobachtungen je Flugzeug 2–17.
- **Zulässig:** Die schnellsten Beobachtungen sind Grossraumflugzeuge mit sehr hohem Modell-Rückenwind (61–80 m/s); der Rang ist also zugleich ein Wind- und ein Typ-Effekt, nicht getrennt.
- **Fallstrick:** Beschreibend; der Rang hängt davon ab, welche Flugzeuge beobachtet wurden; keine einzelnen Flugzeuge oder Betreiber nennen (kein `icao24`, keine Rufzeichen auf Folien); Rückenwind 80 m/s ist ein Modellwert in der Jetstream.
- **Formulierungsvorschlag:** *«The fastest observations at all three airports are wide-body types (B77W, A359, A35K, B78X) at 9,800–12,600 m with a modelled tailwind of 61–80 m/s, so type and wind cannot be separated in this ranking. The ranking only describes the aircraft that happened to be observed.»*

---

## Antwort auf die Forschungsfrage (Entwurf, 5 Sätze, Deutsch; von der Gruppe prüfen und in eigenen Worten übernehmen)

⚠ Zahlen mit Split-Bezug nach Entscheid #61 einsetzen.

1. Die Geschwindigkeit steigt in allen Zonen stark mit der Höhe; nahe den Flughäfen steigt sie unter 3'000 m **weniger** stark als im Streckenflug (−13.0 km/h pro 1'000 m, KI −20.3 bis −5.8), über 3'000 m ist der Unterschied sehr klein (−1.9), unsere Erwartung einer stärkeren Zunahme nahe den Flughäfen hat sich damit nicht bestätigt.
2. Dieser Befund ist eine Assoziation, hängt vom Puffer um die Nachbarflughäfen ab (ohne Puffer +1.9 mit Intervall über null) und ist deshalb kein belastbarer Beleg für einen Flughafeneffekt.
3. Zusätzlicher Kontext senkt den Vorhersagefehler für ungesehene Tage und Flugzeuge: den grössten Schritt nach der Höhe bringt der Modellwind (RMSE-Schritt −12.5 km/h auf späteren Tagen, −29.4 km/h auf unbekannten Flugzeugen), kleiner sind Ort (−8.1) und Flugzeugkategorie (−9.4).
4. Wie gross der Wind-Gewinn ist, hängt vom Testzeitraum ab, und der Zufallssplit überschätzt die Güte auf unseren Daten nicht, wie wir es erwartet hatten.
5. Einschränkungen: Modellwind statt Messwind, Typ nur zu 88.8 % bekannt, zwei Sammelfenster mit einer Pause von fünf Tagen, ein selbst gewählter Puffer um zehn Nachbarflughäfen.

## Schlussfolgerung pro Notebook (Entwurf, Englisch, je 2–3 Sätze)

- **Notebook 01:** *«The data are dense around the three airports, cover 17 days and keep every row through the joins (aircraft type 88.8 %, wind 100 %). Speed rises with altitude in all zones, near the airports there are more climbing and descending observations, and the modelled wind behaves as a westerly jet stream (eastbound tailwind, westbound headwind). Coverage and the mix of aircraft differ between zones, which limits every zone comparison.»*
- **Notebook 02:** *«Altitude explains most of the variation in ground speed; the modelled wind gives the largest further reduction of the error, ahead of zone, airport and aircraft category. The gain depends on the test period, zones are compared with RMSE only, and the random split is not better than the real splits on these data.»*
- **Notebook 03:** *«Hypothesis 1 is not supported: below 3,000 m the near-zone slope is lower than the far-zone slope, and this depends on the neighbour-airport buffer, so it is not a robust or causal result. Group tests show small differences between zones except in the lowest altitude band, the aircraft mix differs between zones, and the k-means clusters describe possible flight phases and patterns.»*
- **Notebook 04:** *«The PostgreSQL mirror reproduces all 14 SQLite tables with the same row counts and answers joins, aggregations and window-function questions from Python. The airport comparison of the wind shows clear differences (Geneva) that depend on the direction mix of the observed flights.»*

*Prüfliste vor dem Einsetzen:* jede Zahl mit der CSV vergleichen; kein Wort wie «verursacht», «beweist», «Effekt des Flughafens»; «nicht bestätigt» ausdrücklich schreiben; RMSE statt R² zwischen Gruppen; Entscheid #61 und Spearman-Tag zuerst; Text in eigenen Worten.
