# Schlussfolien: Gliederung (Vorschlag, Stand 4.12.2026)

**Vorschlag, von der Gruppe zu prüfen.** Aufbau nach der Moodle-Struktur: Titel, Einleitung, Material und Methoden, Resultate und Diskussion, Schlussfolgerungen, KI-Reflexion, GitHub-URL. Danach ein Anhang «Wie wir die Punkte erreicht haben».

Regeln für alle Folien:
- Zahlen nur aus der Spalte «Quelle». Wo eine Zahl vom Entscheid der Gruppe abhängt (Split #61, Spearman-Tag, siehe `GRUPPENENTSCHEIDE_2026-12.md`), steht «offen» und wird nach dem Entscheid aus `outputs/tables/` neu abgelesen.
- Grafiken stammen aus `outputs/figures/` (Englisch, mit Quellenzeile). Die Grafiken in `outputs/figures/presentation/` sind deutsch beschriftet (Konzeptfolien); für die Schlussfolien entweder neu erzeugen oder die englischen verwenden. Eine Sprache pro Foliensatz.
- Aussagen, die zu den Notebook-Interpretationen gehören, erst übernehmen, wenn die Gruppe sie in `INTERPRETATION_ENTWURF.md` geprüft hat.
- Die Kernaussagen sind Stichworte. Texte auf den Folien kurz halten (Video wird frei gesprochen).

## Hauptteil

### Folie 1: Titel
- **Kernaussage:** Titel des Projekts, Kurs, Datum.
- **Inhalt:** Projekttitel (Gruppe entscheidet, Arbeitstitel: «Does speed look different near airports? Aircraft speed by altitude and airport zone, western Switzerland»), **volle Namen** von Kevin ___, Matteo Rotzer, Robin ___ (Nachnamen von Kevin und Robin ergänzen), **Gruppe 36**, ZHAW Data Analytics, Abgabedatum.
- **Grafik:** `outputs/figures/presentation/title_map.png` (deutsch beschriftet; bei Bedarf neu erzeugen) oder `outputs/figures/aircraft_map.png`.

### Folie 2: Einleitung – Frage und Hypothesen
- **Kernaussage:** Wir vergleichen die Geschwindigkeit über Grund in der Nähe von Flughäfen mit der weit entfernten Zone, bei gleicher Höhe.
- **Inhalt:** Forschungsfrage (endgültiger Wortlaut: Gruppenentscheid 3), Gebiet (3 Hauptflughäfen ZRH, GVA, BSL), Hypothese 1 (Interaktion Höhe × Zone), Hypothese 2 (Modell mit Flugzeugkategorie und Wind vs. einfaches Modell). Warum es interessiert: Geschwindigkeitsmuster nahe Flughäfen, Wind als Störgrösse.
- **Zahlen:** keine.
- **Grafik:** keine oder Kartenausschnitt mit Zonen (`outputs/figures/aircraft_map.png`).

### Folie 3: Material – Datensammlung (Pflicht 1)
- **Kernaussage:** Eigene Sammlung über die OpenSky-REST-API, alle 5 Minuten, in zwei Fenstern.
- **Zahlen:** 4'184 von 4'194 gültigen 5-Minuten-Slots (99,76 %); 4'183 genutzte Snapshots; 367'734 Rohzeilen nach der Snapshot-Auswahl; 20 Sammeltage (12.–26.11. mit Ausschluss 23.11. 08:00 bis 26.11. 18:30 UTC, 28.11.–2.12.). Quelle: `outputs/tables/presentation_numbers.csv`, `outputs/tables/collection_coverage_windows.csv`, `docs/RESULTS_PRELIMINARY.md`.
- **Grafik:** `outputs/figures/collection_coverage.png`.
- **Hinweis:** Ausschluss der Schlafperiode (Mac im DarkWake) ehrlich nennen; Randeffekt 14:59:49 nur bei Nachfrage (Gruppenentscheid 6).

### Folie 4: Material – Integration der Quellen (Pflicht 2)
- **Kernaussage:** Vier Quellen, über Schlüssel verbunden; jede Zeile verloren oder gewonnen ist dokumentiert.
- **Zahlen:** OpenSky → 235'450 saubere Beobachtungen, 8'747 Flugzeuge; Typ-Join 88,8 % der Zeilen (Rest «Unbekannt» = 14,0 %); Wind-Match 100 % (99,8 % interpoliert); Nachbarflughafen-Puffer entfernt 13'358 Zeilen. Quelle: `outputs/tables/integration_overview.csv`, `presentation_numbers.csv`.
- **Grafik:** `outputs/figures/integration_overview.png` (Quelle → Schlüssel → Join → Zeilen verloren/gewonnen).

### Folie 5: Methoden – Datenbank und Bereinigung (Pflicht 3)
- **Kernaussage:** SQLite als Arbeitsdatenbank, Bereinigung in nachvollziehbaren Stufen.
- **Zahlen:** Zeilen pro Bereinigungsstufe (am Boden entfernt 107'748, Pflichtfeld fehlt 1'140, ungültig oder veraltet 10'004, Puffer 13'358). Quelle: `outputs/tables/excluded_rows_by_reason.csv`, `docs/RESULTS_PRELIMINARY.md`.
- **Grafik:** Balkendiagramm der Ausschlussgründe (Notebook 01, Zelle 3; Tabelle `excluded_rows_by_reason.csv`), oder nur Tabelle.

### Folie 6: Methoden – Modelle und Bewertung
- **Kernaussage:** Keine Zufallsaufteilung, sondern spätere Tage und ungesehene Flugzeuge; RMSE in km/h gegen ein Basismodell.
- **Inhalt:** Modellkette 0 (Basis), A–D, Random Forest; Splits «spätere Tage» (**Zahlen nach Gruppenentscheid 1**) und «ungesehene Flugzeuge»; Leakage-Verbote (`velocity`, `speed_kmh`, `airspeed_est_ms`, `icao24` nie Merkmale).
- **Zahlen:** aus `outputs/tables/model_metrics.csv` (nach Entscheid 1 neu lesen).
- **Grafik:** `outputs/figures/model_rmse_by_zone_split.png`.

### Folie 7: Resultate – EDA (Pflicht 4)
- **Kernaussage:** Was die Daten zeigen, bevor wir modellieren.
- **Zahlen:** Median Wind 9–11 km ≈ 98 km/h, ≈ 12 % der Bodengeschwindigkeit (56'587 Beobachtungen); Flugphase pro Zone; Kategorienanteile pro Zone. Quelle: `presentation_numbers.csv`, `flight_phase_by_zone.csv`, `category_share_by_zone.csv`.
- **Grafiken:** `outputs/figures/altitude_speed.png`, `flight_phase_by_zone.png`, `category_share_by_zone.png`, `tailwind_by_direction.png`, `wind_map.png`.
- **Hinweis:** Pro Grafik eine Aussage; die Interpretation stammt aus den von der Gruppe geprüften Zellen 01-Z5 bis Z22.

### Folie 8: Resultate – Regression mit Gruppenvergleich (Pflicht 5, Hypothese 1)
- **Kernaussage:** Steigung der Geschwindigkeit über der Höhe unterscheidet sich zwischen nah und weit, aber der Befund ist zurückhaltend zu formulieren (Assoziation, nicht Ursache; abhängig vom Puffer).
- **Zahlen:** Interaktion «unter 3'000 m × nah» −13,0 km/h pro 1'000 m (95 %-KI −20,3 bis −5,8; p = 4,0 × 10⁻⁴), «über 3'000 m × nah» −1,9 (−2,9 bis −1,0). Quelle: `outputs/tables/ols_main_coefficients.csv`, `ols_interaction_tests.csv`, `docs/RESULTS_PRELIMINARY.md`, Abschnitt Hypothese 1. Zahlen nach Entscheid 1 und 2 prüfen.
- **Grafiken:** `outputs/figures/ols_slopes_by_zone.png`, `ols_residuals_by_altitude.png`.

### Folie 9: Resultate – Modellvergleich (Pflicht 6, Hypothese 2)
- **Kernaussage:** Zwischen den Gruppen RMSE vergleichen, nicht R²; Leakage-Demo zeigt, warum die Zufallsaufteilung nicht verwendet wird.
- **Zahlen:** `outputs/tables/model_metrics.csv`, `model_rmse_bootstrap.csv` (Bootstrap-KI). Nach Entscheid 1 ablesen.
- **Grafiken:** `outputs/figures/model_rmse_by_zone_split.png`, `residuals_by_altitude.png`.

### Folie 10: Resultate – Statistik und Cluster (Bonus 4, 5)
- **Kernaussage:** Gruppentests mit einer Beobachtung pro Flugzeug (Unabhängigkeit); k-means nur beschreibend.
- **Zahlen:** Kruskal-Wallis pro Höhenband mit Holm und ε²; Chi² Kategorie × Zone mit Cramér's V; Spearman (Tag nach Entscheid 2); k-means k = 2–6 mit Silhouette. Quelle: `kruskal_by_altitude_band.csv`, `chi2_category_zone.csv`, `exploratory_correlations.csv`, `cluster_*_diagnostics.csv`.
- **Grafiken:** `outputs/figures/group_distributions.png`, `cluster_profiles.png`, `cluster_points.png`.

### Folie 11: Resultate – PostgreSQL und Sensitivität (Bonus 2)
- **Kernaussage:** Dieselben Daten in PostgreSQL: Join, Aggregation, Fensterfunktion; Zeilenzahlen aller 14 Tabellen gleich wie in SQLite. Sensitivität der Zonengrenzen.
- **Zahlen:** `outputs/tables/postgres_row_counts.csv`, `zone_threshold_sensitivity.csv`.
- **Grafiken:** `outputs/figures/postgres_median_speed_by_band.png`, `zone_threshold_sensitivity.png`.

### Folie 12: Diskussion und Grenzen
- **Kernaussage:** Was wir nicht sagen können.
- **Inhalt:** nur Assoziation; Hypothese 1 nicht eindeutig bestätigt und vom Puffer abhängig; Test-Set zu 97 % Fenster 2 (Entscheid 1); unbekannte Flugzeugtypen 14,0 %; nur zwei Fenster, 17 UTC-Daten, Wind aus Modellraster; Flughafen-Zuordnung ist Nähe, nicht der tatsächliche Abflughafen.
- **Quelle:** `INTERPRETATION_ENTWURF.md` (nach Prüfung), `docs/DECISIONS.md`.

### Folie 13: Schlussfolgerungen
- **Kernaussage:** Antwort auf die Forschungsfrage in 3–5 Sätzen (Entwurf in `INTERPRETATION_ENTWURF.md`, Abschnitt «Antwort auf die Forschungsfrage»), je eine Schlussfolgerung pro Notebook, ein Ausblick.
- **Zahlen:** nur die zwei bis drei wichtigsten.

### Folie 14: KI-Reflexion (Pflicht 8, Video-Kriterium 6)
- **Kernaussage:** Wo KI geholfen hat, wo nicht, wie wir geprüft haben.
- **Inhalt:** Tools und Anzahl (Fakten: `KI_REFLEXION_VORLAGE.md`, Abschnitt 1), 2–3 Fehlschläge mit Korrektur (Abschnitt 2), Vorteile und Nachteile **aus den Antworten der drei Personen**. KI-Nutzung bei diesen Folien ins Log eintragen.
- **Quelle:** `docs/AI_USAGE_LOG.csv`, `docs/AI_REFLECTION.md` (entsteht aus den Antworten).

### Folie 15: Code und Material
- **Kernaussage:** Alles ist öffentlich und reproduzierbar.
- **Inhalt:** GitHub-URL https://github.com/kernwrob/Data-Analytics-Aviation, Lizenz (Gruppenentscheid 5), Moodle-Paket mit `REPRODUCE.md`, Datenquellen mit Lizenzhinweis (Open-Meteo CC BY 4.0).

## Anhang: «Wie wir die Punkte erreicht haben»

Pro Kriterium eine Folie (oder zwei pro Folie, klein): links Screenshot oder Grafik, rechts Code-Ausschnitt, unten Datei und Zelle. Ort der Belege laut `docs/EVIDENCE_MATRIX.md`. Zellennummern zählen ab 0 (wie `INTERPRETATION_ENTWURF.md`).

| Kriterium | Beleg (Datei, Zelle) | Screenshot / Grafik | Snippet |
|---|---|---|---|
| Pflicht 1 Datensammlung | `src/collect.py`, `docs/COLLECTION.md` | `collection_coverage.png` | S1 |
| Pflicht 2 Integration | `src/prepare.py`, `src/aircraft_metadata.py`, `src/weather.py`; Notebook 01 | `integration_overview.png` | S2 |
| Pflicht 3 SQLite und SQL | `src/prepare.py`; SQL in Notebook 01 (Zellen 3, 11, 13, 19) | Ausschnitt einer SQL-Zelle | S3 |
| Pflicht 4 EDA | Notebook 01 (Zellen 3–22) | `altitude_speed.png`, `flight_phase_by_zone.png`, `tailwind_by_direction.png` | – |
| Pflicht 5 Regression | Notebook 03 Zelle 3, `src/inference.py`; Notebook 02 | `ols_slopes_by_zone.png` | S4 |
| Pflicht 6 Modellbewertung | Notebook 02 Zellen 3, 4, 7; `src/model_comparison.py` | `model_rmse_by_zone_split.png` | S5 |
| Pflicht 7 Interpretation | Interpretationszellen in Notebooks 01–04 (nach Gruppenarbeit) | Ausschnitt einer Interpretationszelle | – |
| Pflicht 8 KI-Doku | `docs/AI_USAGE_LOG.csv`, `docs/AI_REFLECTION.md` (noch zu schreiben) | Log-Ausschnitt | – |
| Pflicht 9 Moodle | Export-Paket aus `src/export_data.py` | Paketinhalt (`REPRODUCE.md`) | – |
| Bonus 1 Kreativität | `src/weather.py` (Modell D, Interpolation), `data/reference/typecode_category.csv`, Leakage-Demo (Notebook 02 Zelle 6) | `ground_vs_airspeed_altitude.png` | S6 |
| Bonus 2 PostgreSQL | `src/postgres_mirror.py`; Notebook 04 Zellen 3, 5, 8, 11 | `postgres_median_speed_by_band.png` | S7 |
| Bonus 3 Geodaten | Raumjoin in `src/prepare.py`; Notebook 01 Zellen 8, 21 | `aircraft_map.png`, `wind_map.png` | S8 |
| Bonus 4 Tests mit p-Wert | Notebook 03 Zellen 9, 11; `src/group_tests.py` | `group_distributions.png` | S9 |
| Bonus 5 k-means | Notebook 03 Zellen 13, 14; `src/clusters.py` | `cluster_profiles.png` | S10 |
| Bonus 6 GitHub | https://github.com/kernwrob/Data-Analytics-Aviation | Repo-Startseite (Screenshot) | – |

### Fertige kurze Snippets

Die Snippets sind **Vorschläge** und müssen vor der Verwendung gegen den aktuellen Code geprüft werden (Dateien können sich bis zur Abgabe ändern). Alle in Ausschnitten kürzen, nicht umschreiben.

**S1 Datensammlung** (`src/collect.py`): ein Aufruf holt einen Snapshot der Bounding Box von OpenSky und schreibt Rohdaten und Manifest-Eintrag; der Zeitplaner ruft ihn alle 5 Minuten. Zeigen: Funktion, die die URL baut, und eine Zeile des Manifests.

**S2 Integration** (`src/prepare.py`): Join auf `icao24` mit Audit.

```python
# left join keeps unmatched aircraft; the audit counts rows before and after
enriched = observations.merge(metadata, on="icao24", how="left", validate="many_to_one", indicator=True)
# the audit then compares the row count before and after
assert len(enriched) == len(observations)
```

**S3 SQL aus Python** (Notebook 01):

```python
with closing(sqlite3.connect(DB)) as con:
    bands = pd.read_sql_query(
        "SELECT zone, COUNT(*) AS n, AVG(speed_kmh) AS mean_speed FROM observations_enriched GROUP BY zone", con)
```

**S4 Regression mit Interaktion** (`src/inference.py`):

```python
formula = "speed_kmh ~ (alt_low_km + alt_high_km) * C(zone, Treatment('far')) + C(airport) + C(flight_phase)"
fit = smf.ols(formula, data).fit(cov_type="cluster", cov_kwds={"groups": data["icao24"]})
```

**S5 Bewertung** (`src/model_comparison.py`): MAE, RMSE, R² pro Split und Zone; Basismodell 0 als Vergleich.

```python
rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))  # same unit as the target: km/h
```

**S6 Kreativität** (`src/weather.py`): Wind wird zwischen Druckstufen auf die Flughöhe interpoliert; Geschwindigkeit über Grund minus Windkomponente ergibt die geschätzte Fluggeschwindigkeit.

**S7 PostgreSQL** (Notebook 04): Join, Aggregation und Fensterfunktion in einer Abfrage zeigen (`RANK() OVER (PARTITION BY airport_ident ORDER BY velocity DESC)`).

**S8 Geodaten**: Zone nach Distanz zum nächsten Hauptflughafen (Haversine) und die Karte mit Folium.

**S9 Gruppentests**: eine Beobachtung pro Flugzeug, `scipy.stats.kruskal`, Holm-Korrektur, ε².

**S10 k-means**: `KMeans(n_clusters=k, n_init=10, random_state=42)`, Silhouette pro k.

Die Snippets S2, S4, S5, S7 und S10 wurden am 4.12.2026 gegen `src/` und Notebook 04 abgeglichen (Zeile: Join, Formel, RMSE, Fensterfunktion, k-means); S1, S3, S6, S8 und S9 sind Gerüste. Vor der Folie die echte Stelle im Code öffnen und den Ausschnitt von dort kopieren; die Quellen oben nennen die Datei.
