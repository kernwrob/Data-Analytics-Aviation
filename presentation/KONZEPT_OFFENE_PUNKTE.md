# Konzeptpräsentation – Änderungen und offene Punkte

**Stand:** 03.12.2026 (Werte in Teil B berechnet, Folien noch nicht angefasst) · **Präsentation:** Di, 15.12.2026, 10 Min., vor Ort in Winterthur
**Datei:** `Konzeptpraesentation_Flugdaten_Schweiz_v2.pptx` (iCloud → ZHAW/HS26:27/Data Analytics/Leistungsnachweise/PP, nicht im Repo)
**Nächster Schritt:** Die Werte in Teil B (Spalte «Neuer Wert») in die PowerPoint eintragen (Matteo). Die Sammlung ist seit dem 2.12.2026 abgeschlossen, zwei Fenster.

> **Platzhalter finden:** In PowerPoint nach `[DATEN` und `[OFFEN` suchen. Alle Platzhalter sind **pink und fett**, auf den Folien und in den Sprechnotizen.
> **Achtung:** Die Datei in PowerPoint schliessen, bevor Claude sie bearbeitet. Sonst überschreibt das Speichern in PowerPoint die Änderungen (so passiert am 17.11.).

---

## Teil A – Schon erledigt (17.11.2026)

| Folie | Vorher → Nachher | Begründung |
|---|---|---|
| 1 | Datum 19.11.2026 → **15.12.2026** | Termin verschoben |
| 3 (Notiz) | Antwort auf Rückfrage zum 250-kt-Limit ergänzt | Limit hängt von der Luftraumklasse ab, deshalb «meist» |
| 4 (Notiz) | Forschungsfrage nicht mehr wörtlich vorlesen, sondern in einem Satz frei zusammenfassen | Kriterium 7: frei gesprochen |
| 5 (+ Notiz) | Flugzeugdatenbank 520'000 → **617'000 Einträge, Stand 08/2025** | Seit 12.11. gepinnte Version: 616'675 Einträge (`docs/METADATA.md`) |
| 6 | Beispielzeile: Steigrate −5 → **+8 m/s** | Punkt liegt südöstlich von ZRH, Kurs 140° = weg vom Flughafen; Sinken war unplausibel, Steigen passt zu einem Start auf Piste 16 |
| 6 (+ Notiz) | Kategorie «Jet» → **«Kurzstrecke»**, Notiz nennt die 7 Typecode-Kategorien | Seit 12.11. gilt das Typecode-Schema (`data/reference/typecode_category.csv`) |
| 6 | Zonen < 30 / > 60 km → **≤ 30 / ≥ 60 km** | So ist es im Code definiert |
| 6 | Titel des Umfang-Kastens → **«Umfang Hauptsammlung (12.–26.11.2026, 14 Tage)»** | Pilotzahlen sind am 15.12. überholt |
| 7 (+ Notiz) | Typ-Join «67 %» → **«ca. 88 %»** | 67.3 % galt mit der alten Datenbank, neu 88.5 % (`metadata_integration_audit.csv`, Stand 12.11.) |
| 8 | Titel → **«Erster Blick auf die Sammlung»**, Pilot-Text ersetzt | neuer Termin |
| 8 | Wind-Check richtig datiert (**22.10.**) und in **km/h** statt m/s | Die 53 m/s stammen vom 22.10., nicht vom Pilot (`docs/WEATHER.md`) |
| 9 (+ Notiz) | Lineare Regression **mit Knick bei 3'000 m** (250-kt-Grenze), **Flugphase aus der Steigrate** als Kontrollvariable | Die Kurve flacht oben ab, eine Gerade wäre falsch spezifiziert (Kriterium 5). **Gruppe muss das bestätigen.** |
| 10 (+ Notiz) | **Chi²-Test (Kategorie × Zone)** ergänzt | Zusatzpunkt 4 doppelt abgesichert |
| 10 | Fliesstext «Zusätzlich: …» → Überschrift **«Zusätzlich geplant»** und **5 graue Kacheln** (Statistik, k-Means, Karte, PostgreSQL, GitHub) im Stil der Modell-Bausteine auf Folie 9 | Passt besser ins Design und ist schneller erfassbar (Kriterium 8) |
| 11 | Hypothese 1 prüfbar: **«Messbar: Interaktion Höhe × Zone, p < 0.05»**; Hypothese 2: **«R² im Tag-Split»** | Kriterium 6: Erwartung an die Forschungsfrage gekoppelt |
| 11 (Notiz) | «Zahlen erst nach der Hauptsammlung» → «Sammlung abgeschlossen, Auswertung prüft die Hypothesen» | neuer Termin |
| 12 | Zeitstrahl: **12.11.** Start (statt «ab ca. 13.11.»), **26.11.** abgeschlossen und **gelb als erledigt** markiert, Dezember «Interpretation, Video» | falsches Startdatum, Stand am 15.12. |
| 12 (+ Notiz) | Risiko «Flugzeugtyp nur zu ca. 67 % bekannt» → **«ca. 12 % unbekannt»**; Notiz in der Vergangenheit («lief vom 12. bis 26.11.») | siehe Folie 7, neuer Termin |

---

## Teil B – Platzhalter nach Sammelende (ab 26.11.2026)

**Voraussetzungen** (alle am 03.12.2026 erledigt)
- [x] Rohdaten vom Sammler auf den Analyse-Mac gespiegelt (rsync gemäss `docs/COLLECTION.md`)
- [x] `src/prepare.py` laufen lassen (SQLite und Audits neu, beide Fenster)
- [x] Wind für alle Sammeltage geholt (20 Tage, `python src/weather.py fetch`)
- [x] Notebooks 01–04 auf beiden Fenstern ausgeführt
- [x] Zahlen und Grafiken: `python src/presentation_figures.py` → `outputs/tables/presentation_numbers.csv` und `outputs/figures/presentation/` (nicht im Git; bei Bedarf neu erzeugen)

**Hinweis zu den Zahlen:** Die Sammlung besteht aus **zwei Fenstern**: 12.11. 18:30 bis 26.11. 18:30 UTC (davon 23.11. 08:00 bis 26.11. 18:30 UTC ausgeschlossen, 82.5 h) und 28.11. 15:00 bis 2.12. 15:00 UTC. Der Titel «Hauptsammlung 12.–26.11.2026, 14 Tage» auf den Folien 1, 6 und 8 stimmt damit nicht mehr; vorgeschlagen: «Hauptsammlung 12.11.–2.12.2026, zwei Fenster, ca. 14.5 Tage nach Ausschluss».

| # | Folie | Platzhalter | Neuer Wert | Quelle | Status |
|---|---|---|---|---|---|
| B1 | 1 | `[DATEN: Karte aus Hauptsammlung neu …]` | Neue Titelkarte: 1'500 zufällige Beobachtungen, finaler Ausschnitt. Bildunterschrift: «Hauptsammlung 12.11.–2.12.2026 (zwei Fenster): 1'500 zufällig gezogene Beobachtungen, …». Marker löschen | Datei `outputs/figures/presentation/title_map.png` (von `src/presentation_figures.py`) | Grafik neu erzeugt 03.12., Folie offen |
| B2 | 6 | `[DATEN: n]` ×4 im Umfang-Kasten | Abfragen **4'183** (erfolgreiche Snapshots mit aktuellem Ausschnitt), Rohzeilen **367'734**, bereinigte Beobachtungen **235'450**, Flugzeuge **8'747**. Zusätzlich möglich: 17 UTC-Daten. Titel des Kastens anpassen (siehe Hinweis oben) | `outputs/tables/presentation_numbers.csv` (`successful_queries`, `raw_rows`, `clean_observations`, `distinct_aircraft`) | Wert berechnet, Folie offen |
| B3 | 6 (Notiz) | `[DATEN: n]` ×3 | wie B2 (4'183 / 367'734 / 235'450 / 8'747) | wie B2 | Wert berechnet, Folie offen |
| B4 | 7 | `[DATEN: Wert aus 14 Tagen]` | Trefferquote Typ-Join **88.8 %** der Beobachtungen (88.6 % der Flugzeuge) | `presentation_numbers.csv` (`type_join_match_pct`), `data/processed/metadata_integration_audit.csv` | Wert berechnet, Folie offen |
| B5 | 7 (Notiz) | `[DATEN: 88]` | **88** (wie B4) | wie B4 | Wert berechnet, Folie offen |
| B6 | 8 | **Grafik** + `[DATEN: Grafik neu …]` | Scatterplot aus beiden Fenstern, y «Geschwindigkeit über Grund (km/h)», x «Flughöhe (m)», Legende «Zone: nah / mittel / fern» (orange / grün / blau), deckende grössere Legendenpunkte | Datei `outputs/figures/presentation/altitude_speed_kmh.png` | Grafik neu erzeugt 03.12., Folie offen |
| B7 | 8 | `[DATEN: n]` in der Bildunterschrift | **3'000** zufällig gezogene Beobachtungen (`random_state=42`) | `presentation_numbers.csv` (`scatter_sample_n`) | Wert berechnet, Folie offen |
| B8 | 8 | `[DATEN: n] Beobachtungen …, [DATEN: x] Lücken` | **235'450** Beobachtungen; **1 dokumentierte Lücke** (12.11. 18:30–19:20 UTC, 0.8 h, 10 Snapshots mit altem Kartenausschnitt, #52); Abdeckung **4'184 von 4'194** gültigen Slots (**99.76 %**) in ca. **14.6** Tagen; **ausgeschlossen 82.5 h** (23.11. 08:00 bis 26.11. 18:30 UTC, Sammel-Mac im DarkWake nach Stromausfall) | `presentation_numbers.csv` (`clean_observations`, `coverage_gaps`, `coverage_missing_hours`, `coverage_successful_slots`, `coverage_expected_slots`, `coverage_pct`, `coverage_valid_days`, `coverage_excluded_hours`), `outputs/tables/collection_coverage_windows.csv`, `docs/COLLECTION_LOG.md` | Wert berechnet, Folie offen |
| B9 | 8 | `[DATEN: Median 14 Tage]` | Wind-Median auf 9–11 km: **98 km/h** (n = 56'587 Beobachtungen mit Wind); das sind **12 %** der Geschwindigkeit über Grund auf dieser Höhe (Median/Median). Ersetzt den Check vom 22.10. (53 m/s ≈ 191 km/h an einem Tag) | `presentation_numbers.csv` (`wind_median_9_11km_kmh`, `wind_share_of_ground_speed_pct`, `wind_observations_9_11km`), View `observations_with_wind` | Wert berechnet, Folie offen. Aussage «ein Viertel» vom 22.10. gilt nicht mehr, prüfen |
| B10 | 8 (Notiz) | `[DATEN: x]` | Lücken: **1** (0.8 h), wie B8 | wie B8 | Wert berechnet, Folie offen |
| B11 | 12 | `[DATEN: Stand?]` beim 30.11. | Meilenstein erledigt: Notebooks 01–04 liefen am 03.12.2026 auf beiden Fenstern ohne Fehler (Zeitstrahl: Datum ggf. auf 3.12. anpassen) | Notebooks 01–04, `docs/RESULTS_PRELIMINARY.md` | Stand geklärt, Folie offen |
| B12 | 12 | `[DATEN: Ergebnis x Lücken, y h]` | Ergebnis Risiko «Sammelausfall»: Sammlung vollständig bis 2.12.; **1 Lücke, 0.8 h** (alter Ausschnitt) und **82.5 h ausgeschlossen** (Stromausfall 23.11., Ursache und Massnahme in `docs/COLLECTION_LOG.md`); Abdeckung 99.76 % | wie B8 | Wert berechnet, Folie offen |
| B13 | 12 | `[DATEN]` bei «ca. 12 % unbekannt» | **14.0 %** der Beobachtungen mit Kategorie «Unbekannt» (statt ca. 12 %; Text anpassen) | `presentation_numbers.csv` (`unknown_category_pct`), `data/processed/category_audit.csv` | Wert berechnet, Folie offen |
| B14 | 12 | `[OFFEN: Puffer umgesetzt?]` (Folie + Notiz) | **Ja, umgesetzt (CC-10, CC-12):** Puffer um **10** Nachbarflughäfen (LIMC, LIME, EDNY, LSZB, LSZA, LSGS, LFLB, LFLP, LSZR, EDJA), Radius 15 km, höchstens 3'000 m über dem Flughafen, Beobachtungen ausgeschlossen (**13'358** Zeilen); Sensitivitätscheck für Schwellen und Puffer vorhanden (`docs/RESULTS_PRELIMINARY.md`). Die Liste auf der Folie hat 8 Flughäfen, es sind 10 | `presentation_numbers.csv` (`neighbour_buffer_airports`, `neighbour_buffer_removed_rows`), `config.json` | Wert berechnet, Folie offen |
| B15 | 12 (Notiz) | `[DATEN: Stand EDA, Modelle, Evaluation]`, `[DATEN: 88]`, `[DATEN: x Lücken, total y Stunden]` | Stand: EDA, Modelle, Evaluation, Tests, Cluster und Sensitivität gerechnet auf beiden Fenstern (Notebooks 01–04); Trefferquote **88** %; **1 Lücke, total 0.8 h** (plus 82.5 h ausgeschlossen) | wie B4, B8, `docs/RESULTS_PRELIMINARY.md` | Wert berechnet, Folie offen |

**Am Schluss:** In PowerPoint nach `[DATEN` und `[OFFEN` suchen, es darf nichts mehr gefunden werden. Danach als PDF exportieren.

---

## Teil C – Entscheide der Gruppe (unabhängig von den Daten)

- [ ] **Wer präsentiert welchen Teil?** Folie 2: «[ERGÄNZEN: Person 1/2/3]» und in allen Sprechnotizen «[Person 1/2/3, ca. … Sekunden]» bzw. «zeigt [Person 2]», «erklärt jetzt [Person 3]» durch Namen ersetzen
- [ ] **Name auf Folie 1:** Schreibweise «Hou Yün Chiu» mit Kevin klären; Folie und Vorstellung («Wir sind Kevin, …») sollen zueinander passen
- [ ] **Gruppennummer 36** mit der Anmeldung auf Moodle abgleichen
- [ ] **Methode Folie 9 bestätigen:** Knick bei 3'000 m und Flugphase aus der Steigrate (sonst Spline/Polynom)
- [ ] **Moodle:** Gilt die PDF-Frist (ursprünglich 14.11.) auch verschoben? Finale Version als PDF hochladen
- [ ] **Fragen an Mario nach der Präsentation:** Zählt PostgreSQL zusätzlich zu SQLite für den Zusatzpunkt? Reichen die Typecode-Kategorien? Antwort in `docs/DECISIONS.md` eintragen
- [ ] **Proben:** Notizen auf Stichworte kürzen, jede Person probt ihren Teil mit Stoppuhr (Ziel unter 10 Min., Notizen ergeben heute ca. 9:20)
