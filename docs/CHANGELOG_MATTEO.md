# Änderungsprotokoll Matteo

Ein Eintrag pro Änderung, als Vorlage für Notion. Punkt-Nummern beziehen sich auf den Auftrag «Sammler-Fix, Analyse-Ausbau, Doku» (Punkte 1–8).

---

## Phase 0 – Lokale Umgebung auf dem Mac

**Datum · Branch · PR-Link:** 2026-10-22 · – (nur lokal, kein Commit) · –

**Punkt:** 8

**Was wurde geändert:** Auf dem Mac eine virtuelle Umgebung (`.venv`) mit Python 3.13.17 angelegt und alle Pakete aus `requirements-lock.txt` installiert. `pywinpty` gibt es nur für Windows. Deshalb wurde es über eine temporäre Kopie des Lockfiles mit dem Marker `sys_platform == "win32"` ausgelassen.

**Warum:** Damit auf dem Mac mit genau denselben Paketversionen analysiert werden kann wie auf dem Windows-Sammelgerät.

**Geänderte Dateien und Funktionen:** keine im Repo. Lokal nur `.venv/`, das von Git ignoriert wird.

**Wie getestet:** 17/17 Unit-Tests grün, `pip check` ohne Konflikte, alle Imports der drei Notebooks funktionieren.

**Auswirkung auf Daten/Ergebnisse:** keine.

**Offene Fragen an die Gruppe:**
- Sollen `appnope`, `pexpect` und `ptyprocess` (nur Mac/Linux) in Phase 3 mit Markern ins Lockfile? Heute installiert pip sie ohne feste Version.
- Wer stellt einen aktuellen Datenexport für Phase 2a bereit?

---

## Phase 1 – Sammler-Fix

### Punkt 1 – `extended=1` und ADS-B-Kategorie

**Datum · Branch · PR-Link:** 2026-10-22 · `fix/sammler-extended` · https://github.com/kernwrob/Data-Analytics-Aviation/pull/1

**Punkt:** 1

**Was wurde geändert:** Der Sammler schickt bei jedem Snapshot zusätzlich `extended=1` an OpenSky. Dadurch kommt pro Flugzeug ein 18. Feld mit, die ADS-B-Kategorie (`category`). Im Manifest steht neu `category_present`, also der Anteil der Vektoren mit 18 Feldern. In `prepare.py` ist die Spalte `category` jetzt immer vorhanden: Alte Pilot-Dateien mit 17 Feldern bekommen eine leere Spalte statt gar keine.

**Warum:** Der Dozent will, dass die Flugzeugkategorie zentral in der Analyse steht. Die ADS-B-Kategorie liefert OpenSky nur mit `extended=1`. Wird das nicht vor der Hauptsammlung eingebaut, fehlt sie für die ganze Sammlung.

**Geänderte Dateien und Funktionen:**
- `src/collect.py`: `retrieve()` (Request-Parameter und `category_present` im Manifest)
- `src/prepare.py`: `read_states()` (feste Spalten, `category` als ganze Zahl mit Lücken)
- `tests/test_collect.py`: 4 neue Tests (`test_snapshot_requests_extended_category_and_logs_its_share`, `test_empty_snapshot_has_no_category_share`, `test_category_is_read_and_old_vectors_stay_readable`, `test_only_old_vectors_still_produce_an_empty_category_column`)

**Wie getestet:** 22/22 Tests grün. Gegenprobe: Mit dem alten Code schlagen 3 der neuen Tests fehl. Dazu ein manueller Live-Snapshot (22.10.2026, 14:48 Uhr Zürich): Manifest zeigt `extended: 1` und `category_present: 1.0`, und `category` kommt als Integer in der SQLite-Tabelle `observations` und im View `observations_enriched` an.

**Auswirkung auf Daten/Ergebnisse:** Keine Zeilen mehr oder weniger, nur eine zusätzliche Spalte. Live-Snapshot: 167 Vektoren, alle mit 18 Feldern. Aber 162 haben Kategorie 0 («keine Information»), je 1× Light, Heavy und Rotorcraft, 2× Kategorie 1. Nach den bestehenden Filtern bleiben 124 Zeilen, davon 119 mit Kategorie 0.

**Offene Fragen an die Gruppe:**
- Fast alle Flugzeuge melden Kategorie 0. Die ADS-B-Kategorie taugt deshalb vermutlich nur als Kreuzcheck. Die eigentliche Kategorie muss aus den Metadaten kommen (Typecode-Mapping, Phase 2a). Einverstanden?
- Das ist erst ein Snapshot. Mit der Hauptsammlung prüfen, ob der Anteil Kategorie 0 so hoch bleibt.

### Punkt 2 – Rohdaten vollständig

**Datum · Branch · PR-Link:** 2026-10-22 · `fix/sammler-extended` · https://github.com/kernwrob/Data-Analytics-Aviation/pull/1

**Punkt:** 2

**Was wurde geändert:** Geprüft, dass `save_response()` die komplette JSON-Antwort unverändert speichert: Die SHA-256-Prüfsumme der Datei stimmt mit dem Manifest überein, und beim Sammeln wird nichts gefiltert. Neu ist ein Test, der sicherstellt, dass `baro_altitude`, `vertical_rate` und `category` bis in die SQLite-Tabelle `observations` kommen. An den Filtern in `prepare.py` wurde nichts geändert.

**Warum:** Für den Höhen-Fallback (Phase 2a) und das Modell D mit `vertical_rate` müssen diese Felder in der Datenbank vorhanden sein.

**Geänderte Dateien und Funktionen:** `tests/test_collect.py`: neuer Test `test_raw_altitude_vertical_rate_and_category_reach_observations`. Er baut mit `prepare.main()` eine Test-Datenbank aus einer alten (17 Felder) und einer neuen (18 Felder) Fixture-Datei.

**Wie getestet:** Neuer Offline-Test grün. Live-Snapshot zusätzlich von Hand geprüft.

**Auswirkung auf Daten/Ergebnisse:** Keine Änderung. Info für Phase 2a: Im Live-Snapshot fallen 33 von 167 Zeilen wegen fehlender `geo_altitude` heraus. 29 davon stehen aber am Boden und würden sowieso entfernt. Von den 4 Flugzeugen in der Luft haben 2 eine `baro_altitude`, der Fallback würde hier also 2 Zeilen zurückholen.

**Offene Fragen an die Gruppe:** Die Spalte `sensors` wird in `prepare.py` absichtlich entfernt. Sie ist ohne Sensor-Filter bei OpenSky immer leer (167/167). Kein Handlungsbedarf, nur zur Info.

### Punkt 3 – Doku und PR

**Datum · Branch · PR-Link:** 2026-10-22 · `fix/sammler-extended` · https://github.com/kernwrob/Data-Analytics-Aviation/pull/1

**Punkt:** 3

**Was wurde geändert:** In `docs/COLLECTION.md` steht ein kurzer Absatz zur Änderung. Darin steht auch, dass der Sammel-Laptop vor Start oder Resume `git switch main` und `git pull origin main` ausführen muss. In `docs/DECISIONS.md` gibt es einen neuen Abschnitt «Collector fix», und `docs/AI_USAGE_LOG.csv` hat neue Zeilen für Phase 0 und Phase 1.

**Warum:** Der Sammel-Laptop ruft `src/collect.py` direkt aus dem Repo-Ordner auf. Nur mit dem aktuellen Stand wird `extended=1` wirklich gesendet.

**Geänderte Dateien und Funktionen:** `docs/COLLECTION.md`, `docs/DECISIONS.md`, `docs/AI_USAGE_LOG.csv`, `docs/CHANGELOG_MATTEO.md` (neu).

**Wie getestet:** CSV-Struktur des KI-Logs geprüft (alle Zeilen 10 Spalten), Tests 22/22 grün.

**Auswirkung auf Daten/Ergebnisse:** keine.

**Offene Fragen an die Gruppe:** Wer macht den `git pull` auf dem Sammel-Laptop (Robin?), und wann startet die Hauptsammlung?

---

## Mac-Sammler und Wechsel Windows ↔ Mac

**Datum · Branch · PR-Link:** 2026-11-11 · `matteo/Data-Analytics-Aviation` · –

**Was wurde geändert:** Neues Skript `scripts/collection_mac.sh` als Mac-Gegenstück zu `collection.ps1` (Aktionen `start`, `pause`, `resume`, `status`). Es registriert einen launchd-Agent, der alle 5 Minuten `src/collect.py snapshot --scheduled --until-utc …` aufruft. `collection.ps1` wurde minimal angepasst: `Start` verweigert einen neuen Zeitraum auch dann, wenn das Zeitfenster auf dem Mac gestartet wurde, und `Resume` funktioniert auch ohne lokalen Task (Übergabe Mac → Windows). In `docs/COLLECTION.md` gibt es neue Abschnitte zum Mac und zur Übergabe, im README einen Satz.

**Warum:** Die Hauptsammlung soll wahlweise auf Matteos Mac oder auf einem Windows-Laptop laufen können. Der Ordner `data/raw` wandert mit dem Sammler, deshalb müssen nie zwei Datenstände zusammengeführt werden.

**Geänderte Dateien und Funktionen:** `scripts/collection_mac.sh` (neu), `scripts/collection.ps1`, `docs/COLLECTION.md`, `README.md`, `docs/AI_USAGE_LOG.csv`, `docs/CHANGELOG_MATTEO.md`.

**Wie getestet:** Syntaxcheck (`bash -n`) und Simulation unter Linux mit nachgebautem `launchctl`: Start, doppelter Start wird verweigert, Pause, neuer Start bei gültigem Fenster wird verweigert, Resume, Resume mit einer von Windows geschriebenen Zeitplan-Datei. Ein echter Lauf auf macOS steht noch aus. Die Windows-Änderung ist nicht auf Windows getestet.

**Auswirkung auf Daten/Ergebnisse:** keine, `collect.py` ist unverändert.

**Offene Fragen an die Gruppe:** Auf welchem Gerät startet die Hauptsammlung, und ab wann?

---

## Setup-Skript für den Sammel-Mac

**Datum · Branch · PR-Link:** 2026-11-11 · `matteo/Data-Analytics-Aviation` · –

**Was wurde geändert:** `scripts/setup_sammler_mac.sh` richtet einen frischen Mac als Sammelgerät ein (Git, Repo klonen, `.venv` nur mit `requests`, Testabruf, Energie-Einstellungen). `docs/SETUP_MACBOOK.md` ist die Schritt-für-Schritt-Anleitung dazu (MacBook Pro A1502).

**Wie getestet:** Syntaxcheck (`bash -n`). Echter Lauf auf dem MacBook steht noch aus.

**Auswirkung auf Daten/Ergebnisse:** keine.

---

## Winddaten als dritte Quelle (Issue #36)

**Datum · Branch · PR-Link:** 2026-11-11 · `matteo/Data-Analytics-Aviation` · –

**Was wurde geändert:** Neues Modul `src/weather.py`. `fetch` holt pro UTC-Tag modellierten Wind (Open-Meteo Historical Forecast API, 10 Druckniveaus, 0.5°-Raster über dem Sammelgebiet) und speichert die Rohantworten mit Manifest-Eintrag. `src/prepare.py` hängt jeder Beobachtung den Wind an (nächste Stunde, nächster Rasterpunkt, Niveau mit der nächsten geopotentiellen Höhe) und berechnet Rückenwind, Seitenwind und geschätzte Fluggeschwindigkeit. Neue Tabellen `weather_levels`, `observation_wind`, `weather_integration_audit` und View `observations_with_wind`. Einstellungen in `config.json` unter `weather`. Doku in `docs/WEATHER.md`.

**Warum:** Ein Teil der Unterschiede in der Grundgeschwindigkeit ist Wind, nicht Flugzeugverhalten. Der Dozent wollte zusätzliche Komplexität. Winddaten lassen sich nachträglich holen, deshalb blockiert das die Sammlung nicht.

**Geänderte Dateien und Funktionen:** `src/weather.py` (neu), `src/prepare.py` (`main`), `config.json`, `tests/test_weather.py` (neu), `docs/WEATHER.md` (neu), `README.md`.

**Wie getestet:** 7 neue Offline-Tests (Windkomponenten, Raster, Stunden-/Punkt-/Niveau-Zuordnung, zeilenerhaltender Join, Fetch mit gemocktem Server inkl. Fehlerfall, `prepare.main` mit View). Bestehende Tests in `test_collect` und `test_metadata` weiterhin grün. Ein echter Abruf bei Open-Meteo steht noch aus (aus der Testumgebung nicht erreichbar).

**Auswirkung auf Daten/Ergebnisse:** Tabelle `observations` unverändert. Wind nur in den neuen Tabellen bzw. der View.

**Offene Fragen an die Gruppe:** Entscheid in #22: Wind als Feature in den Modellen (z. B. Rückenwind als zusätzliche Variable) oder nur beschreibend?

---

## Wind: vertikale Interpolation, 150 hPa, Modell D

**Datum · Branch · PR-Link:** 2026-11-11 · `matteo/Data-Analytics-Aviation` · –

**Was wurde geändert:** `src/weather.py` interpoliert den Wind jetzt linear zwischen den zwei Druckniveaus über und unter dem Flugzeug, und zwar als Ost-/Nord-Komponenten (neue Funktion `vertical_wind`, neue Spalte `wind_interpolated`, Audit `interpolated_share`). Zusätzliches Niveau 150 hPa (ca. 13,5 km) in `config.json`. `src/model_comparison.py` hat ein optionales Modell D (Raum + Kategorie + Rücken-/Seitenwind) und eine Prüfung, dass keine vom Ziel abgeleitete Spalte (z. B. `airspeed_est_ms`) als Feature verwendet wird.

**Warum:** Beim ersten echten Abruf lagen 22 % der Beobachtungen mehr als 500 m neben der nächsten Windstufe. Nach der Interpolation sind 96 % interpoliert; der Rest liegt über 200 hPa und wird mit 150 hPa abgedeckt.

**Geänderte Dateien und Funktionen:** `src/weather.py` (`vertical_wind`, `attach_wind`), `src/model_comparison.py`, `config.json`, `tests/test_weather.py`, `tests/test_coverage_and_models.py`, `docs/WEATHER.md`.

**Wie getestet:** 31/31 Tests grün (2 neue: Interpolation mit Richtungswechsel, Modell D ohne Ziel-Leakage). `prepare.py` auf dem Snapshot vom 22.10. neu gebaut: 124/124 gematcht, 96 % interpoliert.

**Auswirkung auf Daten/Ergebnisse:** `observations` unverändert. Wegen der neuen Druckstufe lädt `python src/weather.py fetch` den 22.10. einmal neu.

---

## EDA: Wind und Flugzeugtyp in Notebook 01 (Roadmap CC-2, #16, #17)

**Datum · Branch · PR-Link:** 2026-11-11 · `matteo/Data-Analytics-Aviation` · –

**Was wurde geändert:** `notebooks/01_data_and_eda.ipynb` hat einen neuen Abschnitt «Wind and aircraft type» mit fünf Blöcken. Alle lesen per SQL aus `observations_with_wind`, `observations_enriched` und `weather_levels`:
1. Tabelle Höhenband × Zone mit mittlerem Wind, Rückenwind und Gegenwind-Anteil. Es zählen nur Zeilen mit `wind_matched = 1`. Der Anteil `wind_interpolated` wird pro Höhenband und Zone und zusätzlich pro Höhenband allein ausgewiesen.
2. Grafik: Grundgeschwindigkeit und geschätzte Fluggeschwindigkeit (`airspeed_est_ms`) über der Höhe, nur beschreibend.
3. Rückenwind nach Flugrichtung in Sektoren: Ost = `true_track` 45–135°, West = 225–315°, Rest = Nord/Süd. Dazu ein Histogramm, ein Boxplot pro Höhenband und eine Tabelle.
4. Anteil der Beobachtungen und der Flugzeuge pro Kategorie und Zone, inkl. `unknown/other`. Die Anteile rechnet SQL mit einer Fensterfunktion.
5. Folium-Karte: Windpfeile des Rasters für eine wählbare Stunde und Druckstufe (Standard: die Stunde mit den meisten Beobachtungen, 250 hPa). Die Pfeile zeigen nach `wind_dir_deg + 180°`, also dorthin, wohin der Wind weht. Die Beobachtungen dieser Stunde sind nach Rückenwind eingefärbt.

Nach jedem Block steht ein Interpretations-Platzhalter mit Leitfragen für die Gruppe. Das Wind-Audit (`weather_integration_audit`) steht neu im Datenqualitätsteil. Ohne Winddaten überspringt das Notebook die Wind-Blöcke mit einem Hinweis.

**Warum:** Die Roadmap verlangt Wind und Kategorie in der EDA (Pflicht 4 «reiche EDA», Bonus Kreativität und Karte). Die Zerlegung «Grundgeschwindigkeit = Flugzeug + Wind» soll schon in der EDA sichtbar sein.

**Geänderte Dateien und Funktionen:** `notebooks/01_data_and_eda.ipynb` (Datenqualitäts-Zelle, neuer Abschnitt mit `flight_direction` und `wind_arrow`). Neue Ausgaben: `outputs/figures/ground_vs_airspeed_altitude.png`, `tailwind_by_direction.png`, `category_share_by_zone.png`, `wind_map.html` und `outputs/tables/weather_integration_audit.csv`, `wind_by_altitude_zone.csv`, `wind_interpolation_by_altitude.csv`, `tailwind_by_direction.csv`, `category_share_by_zone.csv`.

**Wie getestet:**
- Ganzes Notebook mit `jupyter nbconvert --execute` auf dem Pilot-Snapshot vom 22.10. (124 Beobachtungen, alle mit Wind) ausgeführt, ohne Fehler.
- Zusätzlich in Kopien der Datenbank: (a) ohne Wind-Tabellen, dabei wurden die Hinweise ausgegeben und die Wind-Blöcke übersprungen; (b) mit Test-Kategorien, um Legende und Farben in Block 4 zu prüfen.
- Grafiken und Karte angeschaut. Die Pfeile zeigen bei Wind aus ~300° nach Ost-Südost. Ostflüge haben auf 9–11 km im Median +44 m/s Rückenwind, Westflüge −48 m/s, was zur Vorzeichen-Konvention passt.
- Unit-Tests: 31/31 grün (`python -m unittest discover -s tests`).
- Kein neuer Unit-Test, die Hilfsfunktionen bleiben im Notebook (so entschieden).

**Auswirkung auf Daten/Ergebnisse:** Keine Änderung an `src/`, Datenbank oder Modellen. Das Notebook ist ohne Ausgaben gespeichert. Auf dem Mac fehlen die Metadaten, deshalb ist dort alles `unknown/other`. Die Zahlen aus dem Pilot (ein Snapshot) sind kein Ergebnis.

**Offene Fragen an die Gruppe:** Welche Stunde und Druckstufe soll die Karte für die Präsentation zeigen? Die Interpretationen in den Platzhaltern schreibt die Gruppe nach der Hauptsammlung.

---

## PostgreSQL-Bonus: Mirror und Notebook 04 (Roadmap CC-3, #22)

**Datum · Branch · PR-Link:** 2026-11-11 · `matteo/Data-Analytics-Aviation` · –

**Was wurde geändert:**
- Neues Skript `src/postgres_mirror.py`. Es kopiert die SQLite-Tabellen in eine PostgreSQL-Datenbank `aviation` mit expliziten Typen (`TIMESTAMPTZ`, `DATE`, `BIGINT`, `DOUBLE PRECISION`, …), Primärschlüsseln und Fremdschlüsseln (`observations.airport_ident → airports`, `observation_wind → observations`). Gespiegelt werden `airports`, `observations`, `aircraft_metadata`, `weather_levels`, `observation_wind` und die drei Audit-Tabellen.
- Alles läuft in einer einzigen Transaktion: Tabellen neu anlegen, Daten per `COPY` laden, Zeilenzahlen mit SQLite vergleichen. Bei einem Fehler bleibt PostgreSQL unverändert.
- Die Verbindung kommt aus der Umgebungsvariable `DATABASE_URL` oder aus der Datei `.env` im Projektordner (gitignored). Vorlage ist `.env.example`. Im Code steht kein Passwort, und die URL wird immer mit `***` statt Passwort ausgegeben.
- Neues Notebook `notebooks/04_postgresql.ipynb` mit vier Teilen:
  1. Abgleich mit SQLite: Zeilenzahlen aller Tabellen und dieselbe SQL-Aggregation in beiden Datenbanken.
  2. Join Beobachtungen – Flughäfen – Wind.
  3. Aggregation nach Zone und Höhenband mit echtem Median (`percentile_cont`), dazu eine Grafik.
  4. Fensterfunktionen `ROW_NUMBER`/`RANK`: die schnellsten Flugzeuge pro Flughafen, jedes Flugzeug nur einmal.
- Doku `docs/POSTGRESQL.md` mit Installation, `.env`, Laden der Variablen in VS Code-Notebooks, je einem Abschnitt für macOS und Windows (für Kevin und Robin) und einer Fehlertabelle.
- `psycopg[binary]` und `sqlalchemy` in `requirements.txt`, die Versionen fest in `requirements-lock.txt`. README angepasst.

**Warum:** Das ist ein Bonuspunkt («PostgreSQL mit Joins/Aggregationen aus Python»), und ohne ihn liegt das Maximum bei 21/22. SQLite bleibt die Hauptdatenbank, PostgreSQL ist nur eine Kopie.

**Geänderte Dateien und Funktionen:**
- Neu: `src/postgres_mirror.py` (`TABLES`, `load_database_url`, `redact`, `create_table_sql`, `check_schema`, `read_sqlite`, `to_copy_rows`, `mirror`, `engine`), `notebooks/04_postgresql.ipynb`, `docs/POSTGRESQL.md`, `tests/test_postgres_mirror.py`, `.env.example`.
- Geändert: `requirements.txt`, `requirements-lock.txt`, `README.md`.

**Wie getestet:**
- 8 neue Offline-Tests ohne Server: Typen und Schlüssel im `CREATE TABLE`, Lade-Reihenfolge der Fremdschlüssel, Schema passt zu allen Tabellen, die `prepare.py` schreibt (mit und ohne Wind), Umwandlung von leeren Werten, Ganzzahlen und Zeiten, `.env`-Logik, kein Passwort in Ausgabe und Code. Gesamt 39/39 grün.
- Lokal mit PostgreSQL 16 (Homebrew): Mirror auf dem Pilot-Snapshot, alle Zeilenzahlen gleich. Ein zweiter Lauf liefert dasselbe Ergebnis.
- Absichtlich kaputte SQLite-Kopie (Flughafen existiert nicht): Der Fremdschlüssel greift, und PostgreSQL bleibt unverändert (geprüft an `weather_levels`).
- Notebook 04 mit `nbconvert` ausgeführt, ohne Fehler. Die Grafik habe ich angeschaut und so angepasst, dass Linien bei Bändern mit zu wenigen Flugzeugen unterbrochen sind statt gerade durchgezogen.
- Der Windows-Abschnitt ist nicht auf Windows getestet.

**Auswirkung auf Daten/Ergebnisse:** Keine. SQLite, `prepare.py` und die anderen Notebooks bleiben unverändert. Die PostgreSQL-Kopie muss nach jedem `prepare.py` neu gebaut werden.

**Offene Fragen an die Gruppe:** Antwort des Dozenten zu #22 abwarten: zählt die Kopie aus SQLite als «PostgreSQL statt SQLite»? Kevin oder Robin sollten den Windows-Weg einmal durchspielen.

---

## Fix: Notebook 01, Block 2 (Linien über dünne Höhenbänder)

**Datum · Branch · PR-Link:** 2026-11-11 · `matteo/Data-Analytics-Aviation` · –

**Was wurde geändert:** Die Median-Linien in der Grafik «Ground speed vs. estimated airspeed» werden jetzt unterbrochen, wenn ein Höhenband zu wenige Flugzeuge hat. Vorher wurden solche Bänder weggelassen, und die Linie lief gerade darüber hinweg. Die Schwelle zählt neu einzelne Flugzeuge statt Beobachtungen (mindestens 5, gleiche Regel wie in Notebook 04). Die Tabelle unter der Grafik zeigt pro Band zusätzlich die Anzahl Flugzeuge.

**Warum:** Eine gerade Linie über ein fehlendes Band täuscht einen Verlauf vor, den die Daten nicht zeigen. Das ist mir bei Notebook 04 (CC-3) aufgefallen.

**Geänderte Dateien und Funktionen:** `notebooks/01_data_and_eda.ipynb` (Zelle Block 2).

**Wie getestet:** Notebook auf dem Pilot-Snapshot ausgeführt, die Grafik ist unverändert, weil alle Bänder genug Flugzeuge haben. Zusätzlich auf einer Kopie, in der das Band 3000–5000 m nur noch 4 Flugzeuge hat: Die Linie bricht dort ab. Unit-Tests 39/39 grün.

**Auswirkung auf Daten/Ergebnisse:** Nur die Darstellung, keine Daten.

---

## Hauptsammlung gestartet und Kartenausschnitt vergrössert

**Datum · Branch · PR-Link:** 2026-11-12 · `matteo/Data-Analytics-Aviation` · –

**Was wurde geändert:**
- Hauptsammlung auf dem alten MacBook gestartet: 12.11. 19:30 bis 26.11. 19:30, alle 5 Minuten (Issue #47, #32).
- Kartenausschnitt in `config.json` von 45.7–48.0 °N / 5.8–10.6 °E auf **45.6–48.2 °N / 5.2–10.6 °E** vergrössert.
- Doku nachgeführt: `DECISIONS.md` (Sammlung und Ausschnitt, Zeile «Collection owner and dates» nicht mehr *Pending*), `COLLECTION.md` (aktueller Stand, Fernzugriff, Ablauf bei Änderungen), `SETUP_MACBOOK.md` (Stand, Fernzugriff, Bildschirm aus).

**Warum:** Genf lag nur 24 km vom Westrand entfernt, Basel 46 km vom Nordrand. Vom Ring 30–60 km um Genf lagen nur 68 % im Ausschnitt, bei Basel 91 %. An- und Abflüge über Frankreich fehlten, der Flughafenvergleich wäre schief gewesen. Jetzt liegen alle drei Flughäfen mindestens 68 km vom Rand entfernt. Der Ausschnitt bleibt unter 25 Quadratgrad und kostet weiterhin 1 Credit pro Abruf.

**Geänderte Dateien und Funktionen:** `config.json` (`bbox`), `docs/DECISIONS.md`, `docs/COLLECTION.md`, `docs/SETUP_MACBOOK.md`, `docs/AI_USAGE_LOG.csv`, dieses Protokoll. Kein Code geändert.

**Wie getestet:** Abstände und Anteile pro Zone mit Haversine-Distanz und Stichprobe berechnet (alter und neuer Ausschnitt). Credit-Regel in der OpenSky-REST-Doku nachgelesen. Unit-Tests verwenden eigene Test-Konfigurationen und sind nicht betroffen. Nach dem Wechsel auf dem Sammel-Mac: erster Snapshot mit `"lomin": 5.2` im Manifest und `success` prüfen.

**Auswirkung auf Daten/Ergebnisse:** Ab dem Wechsel mehr Beobachtungen, vor allem westlich von Genf und nördlich von Basel. Die Snapshots mit altem Ausschnitt (ca. 1–2 h am 12.11.) werden in der Hauptanalyse ausgeschlossen, damit alle denselben Raum abdecken. Der Filter in `prepare.py` ist noch offen (eigenes Issue). Das Wind-Raster wird automatisch grösser.

**Offene Fragen an die Gruppe:** Entscheid zur Kenntnis nehmen. Einverstanden, dass die ersten 1–2 Stunden mit altem Ausschnitt nicht in die Hauptanalyse kommen?


---

## CC-7: Flugzeugkategorie über Typecode und Filter alter Kartenausschnitt

**Datum · Branch · PR-Link:** 2026-11-12 · `matteo/Data-Analytics-Aviation` · – (Issues #12, #52)

**Was wurde geändert:**
- **Neue Metadaten-Datei:** Statt `aircraftDatabase.csv` (4.11.2024) nehmen wir neu die vollständige Monatsdatei `aircraft-database-complete-2025-08.csv` von OpenSky (616'675 Einträge, 0 Duplikate). `config.json` legt die Datei mit Pfad **und SHA-256** fest (`metadata_file`, `metadata_sha256`). `collect.py` liest die Download-URL neu aus `config.json` (`metadata_url`).
- **Robustes Einlesen:** Die neue Datei hat ein anderes Format (einfache Anführungszeichen, camelCase, `icaoAircraftClass`). `read_metadata_csv()` erkennt beide Formate.
- **Neue Kategorien über den Typecode:** Kurzstrecke, Regionaljet, Langstrecke, Turboprop, Business-Jet, Sonstige, Unbekannt.
  - Zuordnung: Typecode-Tabelle → ICAO-Beschreibung (`L?T` → Turboprop, `L?P`/`H??`/`G??` → Sonstige) → Unbekannt.
  - Jets ohne bekannten Typecode werden nicht geraten. Widersprüchliche Duplikate (Typecode oder Beschreibung) werden Unbekannt.
  - Neue Spalte `category_source` (`typecode` / `icao_description` / `none`).
- **Referenztabelle** `data/reference/typecode_category.csv` mit 140 Typecodes: alle Beispiele aus dem Schema plus jeder Typecode, der in den ersten 13 Snapshots vorkommt. Bei unsicheren Typen steht eine Begründung in `source_note`.
- **SQLite:**
  - Tabelle `typecode_categories`. Der View `observations_enriched` berechnet die Kategorie per SQL-Join, und `prepare.py` prüft, dass SQL und Python dasselbe ergeben.
  - Neu im View: `adsb_category_label` (ADS-B-Kategorie als lesbarer Text, nur Kreuzcheck).
  - Neue Audit-Tabelle `category_audit`, Liste `outputs/tables/unmapped_typecodes.csv`.
- **Alter Kartenausschnitt:** `prepare.py` nimmt nur Snapshots, deren Ausschnitt laut Manifest dem aktuellen `config.json` entspricht (`require_current_bbox: true`). Snapshots ohne Manifest-Eintrag fallen auch raus.
  - Neue Audit-Stufen `raw_all_snapshots` → `current_bbox`.
  - Neue Tabelle `snapshot_bbox_audit`.
- `unknown/other` heisst überall `Unbekannt` (Code, Notebooks 01/02/04, Tests).
- Notebook 01, Block 4: neue Tabelle «Abdeckung pro Flughafen × Zone» (Anteil mit Metadaten, mit bekannter Kategorie, über Typecode). Notebook 01 zeigt neu auch das Snapshot- und das Kategorie-Audit.
- PostgreSQL-Mirror: neue Spalten und Tabellen im Schema. `export_data.py` kopiert `data/reference/` und die gepinnte Metadaten-Datei ins Paket.
- `.gitignore`: `data/raw_backup*/` (lokale Sicherung von `data/raw`).
- Doku: `METADATA.md` (neue Version, Kategorien, alte Beschreibung als Historie), `DECISIONS.md` (Schema eingefroren, Metadaten-Version, Umsetzung Ausschnitt-Filter), `COLLECTION.md` (Daten nur lesend vom Sammler kopieren).

**Warum:** Die alte Kategorie über die ICAO-Beschreibung hat A320, B777 und Citation in dieselbe Klasse gesteckt («Jet landplane»). Der Dozent will die Kategorie aber zentral in der Analyse. Die alte Metadaten-Datei ist laut OpenSky unvollständig und lag nur auf einem Windows-Gerät. Die Snapshots mit altem Ausschnitt decken weniger Fläche ab und würden den Flughafenvergleich verzerren.

**Geänderte Dateien und Funktionen:**
- `src/aircraft_metadata.py`: `read_metadata_csv`, `normalize_metadata_columns`, `load_typecode_categories`, `description_category`, `assign_categories` (neu); `prepare_metadata`, `enrich_observations` (angepasst); `UNKNOWN = "Unbekannt"`, `CATEGORIES`.
- `src/prepare.py`: `manifest_bboxes`, `same_bbox`, `select_snapshots`, `count_states`, `load_pinned_metadata` (neu); `main` (Filter, Pinning, neue Tabellen, View, Audits).
- `src/collect.py` (`retrieve`), `src/model_comparison.py`, `src/postgres_mirror.py` (`TABLES`), `src/export_data.py` (`main`).
- `config.json`, `data/reference/typecode_category.csv` (neu), `.gitignore`.
- Notebooks 01, 02, 04.
- Tests: `tests/test_category_and_bbox.py` (neu, 12 Tests), Anpassungen in `test_collect.py` (+2 Tests), `test_metadata.py`, `test_weather.py`, `test_postgres_mirror.py`, `test_coverage_and_models.py`.
- Doku: `docs/METADATA.md`, `docs/DECISIONS.md`, `docs/COLLECTION.md`.

**Wie getestet:**
- 53/53 Unit-Tests grün (vorher 39), alle offline mit kleinen Fixtures. Abgedeckt sind:
  - Reihenfolge der Zuordnung, Typecode schlägt falsche Beschreibung, Jets werden nicht geraten
  - Typecode-Konflikt → Unbekannt und gezählt
  - beide CSV-Formate
  - falsche Prüfsumme oder fehlende Datei → Abbruch, leerer Eintrag → alles Unbekannt
  - Ausschnitt-Filter (alter raus, neuer drin, Flag aus → alles drin, fehlender Manifest-Eintrag raus, Windows-Pfad)
  - View, ADS-B-Label und Liste der nicht gemappten Typecodes
- Echte Daten: 13 Snapshots vom Sammel-Mac (nur lesend per `rsync` kopiert), `prepare.py` gelaufen, SQL = Python bei allen Zeilen.
- Notebook 01 und Notebook 04 (mit neu gebautem PostgreSQL-Mirror) ohne Fehler ausgeführt, Outputs nur im Scratchpad. Die Notebooks im Repo sind ohne Outputs.
- Notebook 02 nicht ausgeführt: Die 7-Tage-Sperre greift und bleibt.

**Auswirkung auf Daten/Ergebnisse:**
- Hauptanalyse heute: 13 Snapshots, davon 11 mit altem Ausschnitt ausgeschlossen (777 Zeilen). Es bleiben 2 Snapshots → 122 Beobachtungen, 77 Flugzeuge.
- Metadaten-Treffer: 88,5 % der Beobachtungen (Pilot mit alter Datei: 67,3 %). Davon haben 99,1 % einen Typecode aus der Tabelle.
- Kategorien (Hauptanalyse, Beobachtungen / Flugzeuge): Kurzstrecke 79 / 50, Unbekannt 15 / 10, Regionaljet 10 / 5, Business-Jet 8 / 5, Langstrecke 5 / 4, Turboprop 5 / 3.
- Modell C (Raum + Kategorie) bekommt jetzt echte Klassen statt fast nur «Jet landplane». Ergebnisse gibt es erst ab 7 Sammeltagen.

**Offene Fragen an die Gruppe:**
1. Kategorie-Schema und Referenztabelle zur Kenntnis nehmen (`DECISIONS.md`, Status «to be acknowledged by the group»). Passen die Grenzfälle: A220 als Kurzstrecke, A306 als Langstrecke, CRJ2 inkl. Challenger 850 als Regionaljet, PC-6 als Sonstige?
2. Die Metadaten-Datei (108 MB, SHA-256 `41309cab…`) geht über die gemeinsame Ablage (#14) an Kevin und Robin. Ohne sie bricht `prepare.py` mit einer klaren Meldung ab. Wer ohne Metadaten arbeiten will, setzt `"metadata_file": ""`.
3. Die neue Datei hat eine Spalte `timestamp`. Damit könnte man bei Duplikaten den neusten Eintrag wählen. Wir behalten die bisherige Regel (vollständigster Eintrag, dann Reihenfolge). In dieser Datei gibt es **0 Duplikate** und **0 Duplikate mit unterschiedlichem Typecode**, die Frage ist also aktuell ohne Wirkung.
4. Die Liste der nicht gemappten Typecodes ist heute leer, weil alle beobachteten Typecodes eingetragen sind. Wer prüft sie während der Sammlung (z. B. nach 7 Tagen) und ergänzt neue Typecodes?
5. Aufgefallen, nicht Teil dieses Auftrags: 75 von 203 Zeilen fallen in der Stufe `required_fields_present` weg, alle wegen fehlender `geo_altitude`. 74 davon sind Flugzeuge am Boden (`on_ground`), die in der Stufe `airborne` ohnehin wegfielen. Die Audit-Tabelle schreibt sie also der falschen Stufe zu. Für CC-10 (Höhe aus `baro_altitude`, Reihenfolge der Filter) vormerken.
6. Aufgefallen: Der PostgreSQL-Mirror enthält jetzt alle 616'648 Metadaten-Zeilen (vorher 0 auf dem Mac). Er läuft trotzdem in Sekunden, sollte aber nur die Flugzeuge aus den Beobachtungen spiegeln, falls er auf Windows zu langsam wird.

---

## CC-10: Aufbereitung (Höhe, Plausibilität, Nachbarflughäfen, Flugphase) und Präsentationsgrafiken

**Datum · Branch · PR-Link:** 2026-11-17 · `matteo/Data-Analytics-Aviation` · – (Issue #13, noch nicht gepusht)

**Was wurde geändert:**
- **Reihenfolge im Audit (NEU-3):** zuerst `on_ground == False`, danach die Pflichtfelder. Jede Stufe hat eine Zeile in `integration_audit`, `lost` ist jetzt für jede Stufe gefüllt und alle Stufen addieren sich von `raw` bis zum Ende.
- **Neue Audit-Tabelle `missing_fields_audit`:** fehlende Werte pro Spalte, vor jedem Filter, einmal für alle Rohzeilen und einmal nur für Zeilen in der Luft.
- **Höhe:** neue Spalten `altitude_m` (`geo_altitude`, sonst `baro_altitude`) und `altitude_source` (`geo`/`baro`). `altitude_m` ist Pflichtfeld, `geo_altitude` nicht mehr, bleibt aber als Spalte erhalten.
- **Plausibilität** (Schwellen in `config.json`, Grenzen inklusive): Höhe −300 bis 15'500 m, Geschwindigkeit 0 bis 350 m/s, |Steigrate| ≤ 40 m/s. Fehlende Steigrate wird nicht gefiltert. Drei eigene Audit-Stufen.
- **Puffer um Nachbarflughäfen:** 15 km um LIMC, LIME, EDNY, LSZB, LSZA, LSGS, LFLB, LFLP, LSZR, EDJA (Koordinaten aus der gepinnten OurAirports-Datei). Modus `exclude` (Standard) oder `own_zone` (`zone = "neighbour"`). Die nahe Zone von ZRH/GVA/BSL hat Vorrang. Neue Spalten `neighbour_ident`, `neighbour_distance_km`, `neighbour_buffer`, neue Tabelle `neighbour_airports`.
- **Neue Spalten** `airport` (ZRH/GVA/BSL aus `iata_code`) und `flight_phase` (`climb`/`level`/`descent`, ±2.5 m/s; ohne Steigrate `unknown`).
- **Downstream auf `altitude_m` umgestellt:** Modelle (`model_comparison.py`), Wind-Interpolation (`weather.py`), Pilot-Report, Notebooks 01–04, PostgreSQL-Mirror (neue Spalten und Tabellen). Die Views `observations_enriched` und `observations_with_wind` enthalten die neuen Spalten automatisch (`o.*`).
- **Notebook 01:** Tabelle «ausgeschlossene Zeilen pro Grund» (vorher/verloren/nachher/Anteil), `missing_fields_audit`, Herkunft der Höhe, Flugphase pro Zone (Tabelle und Grafik), Interpretations-Platzhalter.
- **Neues Skript `src/presentation_figures.py`:** schreibt `outputs/tables/presentation_numbers.csv` (19 Kennzahlen für B1–B15 mit Quelle und Platzhalter-Nummer), `altitude_speed_kmh.png` (Folie 8) und `title_map.png` (Titelfolie). Feste Stichprobe `random_state=42`, nur finaler Ausschnitt.
- **Doku:** `DECISIONS.md` (Vorschläge mit Begründung), `WEATHER.md`, `ROADMAP_5.5.md` (CC-10 erledigt), `KONZEPT_OFFENE_PUNKTE.md` (eine Zeile in Teil B).

**Warum:** Review 15.11., Punkte H2 (Flugphase), H4 (Nachbarflughäfen), M3 (Plausibilität) und NEU-3 (Audit-Reihenfolge). Ohne Plausibilitätsfilter und mit falsch zugeordneten Ausschlüssen ist Pflichtkriterium 2 («resolving inconsistencies») schwach belegt. Der Puffer verhindert, dass Starts und Landungen in Mailand, Bern oder Lugano als «Streckenflug» (fern) zählen. Die Präsentationszahlen sollen nach dem 26.11. mit einem einzigen Befehl entstehen.

**Geänderte Dateien und Funktionen:**
- `src/prepare.py`: `cleaning_settings`, `add_altitude`, `flight_phase`, `missing_fields_audit`, `select_airports`, `select_neighbour_airports`, `nearest_airport` (neu); `clean_and_join`, `main` (angepasst).
- `src/presentation_figures.py` (neu): `load_database`, `coverage_gaps`, `presentation_numbers`, `altitude_speed_figure`, `circle`, `title_map_figure`, `main`.
- `src/weather.py` (`vertical_wind`, `attach_wind`), `src/model_comparison.py` (`ALTITUDE`, `SPATIAL`), `src/pilot_report.py`, `src/postgres_mirror.py` (`TABLES`).
- `config.json`: `plausibility`, `flight_phase_threshold_ms`, `neighbour_airports`.
- Notebooks 01, 02, 03, 04.
- Tests: `tests/test_cleaning.py` (neu, 14 Tests), `tests/test_presentation_figures.py` (neu, 4 Tests), `tests/cleaning_config.py` (gemeinsame Testwerte), Fixtures in 5 bestehenden Testdateien ergänzt.
- Doku: `docs/DECISIONS.md`, `docs/WEATHER.md`, `docs/ROADMAP_5.5.md`, `presentation/KONZEPT_OFFENE_PUNKTE.md`, `docs/AI_USAGE_LOG.csv`, dieses Changelog.

**Wie getestet:**
- 71/71 Unit-Tests grün (vorher 53), alle offline mit kleinen Fixtures: Boden vor Pflichtfeldern, Höhe aus baro, jede Plausibilitätsgrenze knapp drin und knapp draussen, Puffer in beiden Modi inkl. Vorrang der nahen Zone, Flugphase inkl. ±2.5 und `unknown`, Audit-Summe, fehlende Config-Schlüssel, Präsentationsskript mit und ohne Wind, Lückenzählung, Kreisradius in km.
- Gegenprobe: zwei absichtlich eingebaute Fehler (Vorrang der nahen Zone weg, Schwelle `>` statt `≥`) wurden von 5 Tests erkannt.
- `prepare.py` auf den 13 lokalen Snapshots, PostgreSQL-Mirror neu gebaut (Zeilenzahlen stimmen), Notebooks 01 und 04 ausgeführt (Outputs nur im Scratchpad). Notebooks 02 und 03 stoppen an ihren bestehenden Sperren (zu wenige Sammeltage), dort wurden nur Spaltennamen ersetzt.
- Beide Grafiken und die CSV angeschaut.

**Auswirkung auf Daten/Ergebnisse (lokal, 2 Snapshots mit finalem Ausschnitt, 203 Rohzeilen):**
- Vorher: Pflichtfelder −75, am Boden −0, Frische −6 → 122 Beobachtungen, 77 Flugzeuge.
- Jetzt: am Boden −74, Pflichtfelder −1, Frische −6, Plausibilität Höhe/Speed/Steigrate je −0, Duplikate −0, Puffer −9 → **113 Beobachtungen, 72 Flugzeuge**.
- Alle 113 Höhen stammen aus `geo_altitude`; der baro-Ersatz hat lokal keine Zeile zurückgeholt (unter den Flugzeugen in der Luft fehlte nur 1 Höhe, und bei dieser fehlte auch baro).
- Flugphase: nah 41 % Steigen / 15 % Reiseflug / 44 % Sinken; fern 8 % / 75 % / 17 %.
- Typ-Join 88.5 %, Kategorie «Unbekannt» 12.4 %.
- Modelle: neu `altitude_m` statt `geo_altitude`, Ergebnisse gibt es erst ab 7 Sammeltagen.

**Offene Fragen an die Gruppe:**
1. Schwellen, Puffer-Radius 15 km, Modus `exclude` und Flugphase ±2.5 m/s bestätigen (`DECISIONS.md`, Status «Proposed 17.11.2026»).
2. LSZR (St. Gallen-Altenrhein) und EDJA (Memmingen) zusätzlich zur Liste aus dem Review aufnehmen? Beide liegen im Ausschnitt und haben Linienverkehr.
3. **Höhengrenze für den Puffer?** Der Puffer gilt heute in jeder Höhe. Lokal waren 4 der 9 entfernten Zeilen Überflüge in Reiseflughöhe (über Lugano 11'700 m, Bern 10'400 m). Vorschlag: nur Zeilen unter z. B. 3'000 m über dem Flughafen puffern, als weiterer Wert in `config.json`. Vor der Hauptanalyse entscheiden.
4. Wind wird jetzt auch für Zeilen mit barometrischer Höhe interpoliert. Die kann einige 100 m von der geometrischen Höhe abweichen (in `WEATHER.md` dokumentiert). OK so?

---

## CC-8 + CC-9: Puffer-Höhengrenze, Höhe mit Knick, OLS-Interaktionstest, einheitliche Modelle A–D, Leakage-Demo

**Datum · Branch · PR-Link:** 2026-11-17 · `matteo/Data-Analytics-Aviation` · – (Issues #18, #19; zwei Commits, noch nicht gepusht)

**Was wurde geändert:**
- **Schritt 0 – Puffer nur in Bodennähe (eigener Commit):** Eine Zeile wird nur noch gepuffert, wenn sie im 15-km-Radius **und** höchstens 3'000 m über dem Nachbarflughafen liegt (`max_height_above_airport_m` in `config.json`, Flughafenhöhe aus `elevation_ft` × 0.3048). Fehlt die Höhe eines Nachbarflughafens, bricht `prepare.py` ab. Neue Spalte `neighbour_height_m` (auch im PostgreSQL-Mirror). Notebook 01 zählt die Zeilen, die nur wegen der Höhe nicht gepuffert werden.
- **Höhe mit Knick (`src/features.py`):** `alt_low_km` = Höhe bis 3'000 m in km, `alt_high_km` = Höhe über 3'000 m in km (`altitude_knot_m`). Jeder Koeffizient heisst damit direkt «km/h pro 1'000 m unter bzw. über 3'000 m». Ein zweiter Knick ist vorbereitet, aber aus (`altitude_knot2_m: null`). Dazu Zonen-Dummies (Referenz fern), Interaktionen Zone × Knick und die 7-Tage-Sperre an einer Stelle.
- **CC-8 (`src/inference.py`, Notebook 03):** OLS `speed_kmh ~ (alt_low_km + alt_high_km) * C(zone, Treatment('far')) + C(airport) + C(flight_phase)` mit cluster-robusten Standardfehlern nach Flugzeug. Gemeinsame Wald-Tests (nah vs. fern; alle Zonen), Steigung pro Zone mit 95-%-KI, Varianten Flughafen (nur nah) und Flugzeugkategorie, Formprüfung der Residuen pro 1'000-m-Band. Alle Tabellen in km/h und m/s mit n Beobachtungen und n Flugzeugen, zwei Grafiken mit deutschen Labels. Der Abschnitt steht in Notebook 03 vor Spearman.
- **CC-9 (`src/model_comparison.py`, Notebook 02):** eine einzige Definition der Modelle 0 (Mittelwert), A (Knick), B (+ Zone, Zone × Knick, Flughafen, Distanz, Flugphase), C (+ Kategorie), D (+ Wind), RF (B + Breiten-/Längengrad). Zielgrösse in km/h, alle drei Zonen, `latitude`/`longitude` nur noch im Random Forest. Dazu Splits nach Tag, nach Flugzeug und ein zufälliger Split nur als Leakage-Demo («Demonstration, nicht Ergebnis»), Koeffiziententabelle (pro Standardabweichung und in Originaleinheiten), Bootstrap-Intervall des RMSE nach Flugzeug und eine RMSE-Grafik Modell × Zone × Split. Notebook 02 ruft nur noch diese Funktionen auf und holt Kategorie und Wind per SQL-Join. Damit ist CC-1 mit erledigt.
- `statsmodels` 0.14.6 und `patsy` 1.0.3 in `requirements.txt` und `requirements-lock.txt`.
- Doku: `DECISIONS.md` (Vorschläge), `ROADMAP_5.5.md` (CC-1, CC-8, CC-9 erledigt), `README.md`, `METADATA.md`.

**Warum:** Review 15.11., Punkte K3 (Forschungsfrage ohne p-Wert), H1 (Gerade in der Höhe ist falsch, `latitude`/`longitude` linear sinnlos), H3 (Leakage zeigen) und M5 (Fehlergrafik). Folie 9 kündigt den Knick bei 3'000 m und die Flugphase als Kontrolle an, Folie 11 die Hypothesen. Der Puffer hat bisher auch Überflüge in Reiseflughöhe entfernt.

**Geänderte Dateien und Funktionen:**
- `src/prepare.py`: `select_neighbour_airports` (Höhe Pflicht), `cleaning_settings` (`NEIGHBOUR_KEYS`), `clean_and_join` (Höhengrenze, `neighbour_height_m`).
- `src/features.py` (neu): `knot_settings`, `altitude_terms`, `knot_features`, `interaction_columns`, `add_model_features`, `check_observed_dates`, `residual_profile`.
- `src/inference.py` (neu): `formulas`, `fit_clustered`, `coefficient_table`, `wald_interaction`, `group_slopes`, `inference_frame`, `run_inference`, `slope_figure`, `residual_figure`.
- `src/model_comparison.py` (neu geschrieben): `ModelSpec`, `model_specs`, `make_pipeline_for`, `model_frame`, `split_by_date`, `split_by_aircraft`, `split_random_demo`, `evaluate_models`, `coefficient_table`, `rmse_bootstrap`, `rmse_figure`. Entfernt: `make_comparison_models`, `compare_models`.
- `src/postgres_mirror.py` (Spalte `neighbour_height_m`), `config.json` (`max_height_above_airport_m`, `altitude_knot_m`, `altitude_knot2_m`, `inference.min_aircraft_per_level`).
- Notebooks 01 (Höhen-Zählung), 02 (neu aufgebaut), 03 (OLS-Abschnitt).
- Tests: `tests/test_inference.py` (9), `tests/test_models.py` (8), `tests/synthetic.py` (Generator), 4 neue Tests in `tests/test_cleaning.py`; die 3 alten Modelltests in `test_coverage_and_models.py` ersetzt.
- `requirements.txt`, `requirements-lock.txt`, `README.md`, `docs/DECISIONS.md`, `docs/METADATA.md`, `docs/ROADMAP_5.5.md`.

**Wie getestet:**
- 89/89 Unit-Tests grün, alle offline mit synthetischen Daten:
  - bekannte Interaktion wird gefunden (p < 0.05, richtiges Vorzeichen, wahrer Wert im KI)
  - ohne Interaktion ist p in 20 Läufen nicht systematisch klein
  - Steigung pro Zone = Grundsteigung + Interaktion
  - kleine Kategorien werden ausgelassen und gezählt
  - Knick-Merkmale an den Rändern und bei negativer Höhe
  - keine Leakage-Spalten, Breiten-/Längengrad nur im Random Forest
  - Notebook 02 enthält keine eigenen Modelle
  - zufälliger Split besser als Flugzeug-Split
  - 7-Tage-Sperre greift
  - Puffer: Überflug bleibt, Anflug fliegt raus, Grenze inklusive, fehlende Flughafenhöhe → Fehler, `own_zone`
- Gegenprobe: Ohne die Höhenbedingung schlagen 3 Tests fehl.
- Notebooks 02 und 03 einmal komplett auf einer synthetischen Datenbank mit 8 Tagen ausgeführt (nur im Scratchpad), Grafiken angeschaut. Auf den echten lokalen Daten stoppen beide an der 7-Tage-Sperre; Notebooks 01 und 04 laufen.
- Python 3.10: nicht installiert. Geprüft wurden die f-Strings mit einem Tokenizer-Scan (findet den alten Fehler aus `83cbf25`, im neuen Code nichts) und die Voraussetzungen von `statsmodels` 0.14.6.

**Auswirkung auf Daten/Ergebnisse:**
- Puffer (lokal, 1 Tag): entfernt jetzt 3 statt 9 Zeilen, 6 Überflüge bleiben → 119 Beobachtungen.
- Modelle und OLS laufen erst ab 7 Sammeltagen. Es gibt noch **keine Resultate**, nichts wurde interpretiert.
- Modelle neu auf allen drei Zonen und in km/h; alte Kennzahlen (m/s, nur nah/fern) sind damit nicht direkt vergleichbar.

**Offene Fragen an die Gruppe:**
1. Knick bei 3'000 m, Flugphase als Kontrolle, Modellkette 0/A–D/RF auf allen drei Zonen, Höhengrenze 3'000 m für den Puffer bestätigen (`DECISIONS.md`, «Proposed 17.11.2026»).
2. LSZR und EDJA in der Puffer-Liste (seit CC-10 offen).
3. Zweiter Knick: Wer schaut nach dem 26.11. die Residuen-Grafik `ols_residuals_by_altitude.png` an und entscheidet, **bevor** wir die Ergebnisse interpretieren?
4. Mindestens 20 Flugzeuge pro Kategorie bzw. Flughafen in den Varianten: passt die Schwelle?
5. Kann jemand mit Python 3.10 oder 3.11 (Windows) einmal `python -m unittest discover -s tests` laufen lassen?

---

## CC-13 – Zwei Sammelfenster, Ausschluss der Schlafphase, Coverage pro Fenster

**Datum · Branch · PR-Link:** 2026-11-28 · `matteo/Data-Analytics-Aviation` · – (noch nicht gepusht)

**Was wurde geändert:**
- `config.json`: neu `collection_windows` (Fenster 1: 12.11. 18:30 bis 26.11. 18:30 UTC, Fenster 2: 28.11. 15:00 bis 2.12. 15:00 UTC) und `excluded_periods` (23.11. 08:00 bis 26.11. 18:30 UTC, mit Grund).
- `prepare.py`: Snapshots ausserhalb aller Fenster oder in einem ausgeschlossenen Zeitraum werden ausgeschlossen und gezählt, genau wie der alte Kartenausschnitt. Massgebend ist das Feld `time` des Snapshots.
- Neue Audit-Spalten in `snapshot_bbox_audit` (`snapshots/rows_outside_windows`, `snapshots/rows_excluded_period`, `excluded_period_reasons`) und zwei neue Stufen mit Grund in `integration_audit` (`collection_windows`, `excluded_periods`).
- Abdeckung: `collection_coverage.window_coverage` rechnet pro Fenster und total. Ausgegeben werden geplante, ausgeschlossene, gültige und erfolgreiche Slots, Abdeckung in %, gültige Tage, Lücken und die ausgeschlossene Zeit mit Grund.
- `presentation_figures.py` liest dafür nicht mehr `main_schedule.json`, sondern `config.json`. Neue Tabellen: `collection_coverage_windows.csv`, `collection_gaps.csv`, `collection_excluded_time.csv`. Neue Zahlen: `coverage_planned_slots`, `coverage_pct`, `coverage_valid_days`, `coverage_excluded_hours`.
- `export_data.py` friert zusätzlich `main_schedule_fenster1.json` und `data/raw/schedules/` ein.
- PostgreSQL-Spiegel: Schema um die neuen Audit-Spalten ergänzt.
- Skripte:
  - `setup_sammler_mac.sh` setzt `pmset -a … standby 0 powernap 0` statt `pmset -c`.
  - `collection_mac.sh status` warnt bei «Entering Sleep» in den letzten 24 h im `pmset -g log`.
- Doku:
  - `COLLECTION.md`: «Lessons learned: power outage and DarkWake»
  - `DECISIONS.md`: Entscheid «proposed»
  - `COLLECTION_LOG.md`: neue Kopfzeile, Zeile 28.11., Korrektur-Notiz zum 23.11.
  - `KONZEPT_OFFENE_PUNKTE.md`: B8 und B12
  - `ROADMAP_5.5.md`

**Warum:** Nach dem Stromausfall vom 23.11. lief der Sammel-Mac nur im DarkWake und machte 16–24 Snapshots pro Tag, immer zu ähnlichen Uhrzeiten. Diese Snapshots sind zeitlich verzerrt und würden bestimmte Tageszeiten übergewichten. Die alte Coverage kannte nur das neueste Fenster.

**Geänderte Dateien und Funktionen:**
- `config.json`
- `src/prepare.py`: `utc_periods`, `in_periods`, `time_status`, `select_snapshots`, `snapshot_stages`, `main`
- `src/collection_coverage.py`: `missing_runs`, `window_coverage`
- `src/presentation_figures.py`: `coverage_gaps`, `presentation_numbers`, `main`
- `src/export_data.py`: `main`
- `src/postgres_mirror.py`: `TABLES`
- `scripts/setup_sammler_mac.sh`, `scripts/collection_mac.sh`
- Tests: `tests/test_collection_windows.py` (neu), `tests/test_coverage_and_models.py`, `tests/test_presentation_figures.py`
- Doku wie oben

**Wie getestet:**
- 98/98 Unit-Tests grün. Davon 9 neu:
  - Zeitgrenzen halboffen
  - Snapshots vor, in und nach dem Ausschluss sowie zwischen den Fenstern
  - zwei synthetische Fenster mit Ausschluss, laufendem und noch nicht begonnenem Fenster
  - Snapshot genau an einer Periodengrenze, Snapshot ohne `time`
- `code-reviewer`-Subagent: keine blockierenden Fehler. Behoben: klare Fehlermeldung bei Snapshot ohne `time`, `now` ohne Zeitzone, leere statt `nan` bei `coverage_pct`, Zeitpläne im Export per Muster `main_schedule*.json`, `pmset -g log` darf im Status fehlschlagen. Dokumentiert statt geändert: Coverage zählt nach Slot (5 s vor bis 90 s nach dem Slot), `prepare.py` nach Snapshot-Zeit; an einer Grenze kann das um einen Snapshot abweichen.
- Grenze im Manifest geprüft: letzter regulärer Snapshot 23.11. 07:55:00 UTC, erster unregelmässiger 08:03:48 UTC.
- `prepare.py` und `presentation_figures.py` auf Fenster 1 gelaufen. Beide zählen 85 ausgeschlossene Snapshots.
- Die Sleep-Prüfung (awk auf `pmset -g log`) ist auf dem Analyse-Mac getestet, **nicht** auf dem Sammel-Mac (der wurde nicht angefasst).
- `export_data.py` wurde nicht ausgeführt, weil es alle Rohdaten kopieren würde.

**Auswirkung auf Daten/Ergebnisse:**
- Fenster 1:
  - 85 Snapshots bzw. 7'961 Rohzeilen ausgeschlossen
  - **171'566** bereinigte Beobachtungen (vorher 176'680), 7'613 Flugzeuge
  - 12 UTC-Daten (12.11.–23.11., beide Randtage nur teilweise)
  - Typ-Join 88.8 %, Wind-Match 100 %
- Coverage Fenster 1:
  - 4'032 geplante Slots, davon 990 ausgeschlossen (82.5 h)
  - 3'042 gültig, 3'032 erfolgreich = **99.7 %**
  - 10.6 gültige Tage
  - Einzige Lücke: 12.11. 18:30–19:20 UTC (10 Snapshots mit dem alten Kartenausschnitt, #52)
- Fenster 2 ist lokal noch nicht vorhanden. Es wird nach dem 2.12. automatisch mitgezählt.

**Split «spätere Tage» (nur Bericht, nichts geändert):** `split_by_date` in `src/model_comparison.py` (Notebook 02 importiert ihn) sortiert die *beobachteten* UTC-Daten und nimmt die ersten 70 % (`int(n × 0.7)`) als Training. Die Lücke 23.11.–28.11. ist für den Split unsichtbar, weil dort keine Daten mehr sind.
- **Jetzt (nur Fenster 1, 12 Daten):** Training 12.–19.11. (8 Daten), Test 20.–23.11. (4 Daten, davon der 23.11. nur bis 07:55 UTC).
- **Nach dem 2.12. (17 Daten):** Training 12.–22.11. (11 Daten), Test 23.11. (Morgen) + 28.11.–2.12. (6 Daten). Der Test ist dann praktisch «Fenster 2».
- Folgen:
  - Der Test liegt 5 Tage nach dem Training.
  - Er enthält nur die Wochentage Sa–Mi (28.11.–2.12.) plus den Montagmorgen 23.11.; Donnerstag und Freitag fehlen im Test.
  - Der 23.11. (Montagmorgen) ist ein Teiltag.
  - Für die Forschungsfrage («ungesehene Tage») ist das eher strenger als ein zusammenhängender Split, aber nicht sauber benannt.
- **Empfehlung:** beides als Varianten zeigen.
  - Hauptergebnis: «Test = Fenster 2» bewusst so benennen, weil es der härteste und ehrlichste Test für ungesehene Tage ist.
  - Variante: Split nur innerhalb Fenster 1 (12.–19. vs. 20.–23.11.) als Robustheitscheck.
  - Weichen die beiden stark voneinander ab, ist das selbst ein Ergebnis (Drift über die Zeit).
  - Die Umsetzung wäre ein kleiner Parameter in `split_by_date`. Sie kommt erst nach dem Entscheid der Gruppe.

**Offene Fragen an die Gruppe:**
1. Entscheid «Two collection windows, sleep period excluded» bestätigen (`DECISIONS.md`, «Proposed 28.11.2026»), oder die Alternative: nur die 10.5 Tage aus Fenster 1.
2. Split «spätere Tage»: Test = Fenster 2 bewusst so benennen, Split nur innerhalb Fenster 1, oder beides als Varianten (Empfehlung: beides)?
3. Soll die Lücke 12.11. 18:30–19:20 UTC (alter Ausschnitt) auf den Folien als Lücke zählen, oder der Start von Fenster 1 auf 19:20 UTC gelegt werden? (Vorschlag: so lassen, als «1 Lücke, 50 min» mit Grund.)
4. Startzeit Fenster 2 prüfen, sobald die Daten da sind: `config.json` sagt 15:00 UTC, die launchd-Datei heisst `20261128T152325-main-mac.plist`. Kommt der erste Snapshot später, entsteht am Anfang eine falsche Lücke. Dann `start_utc` auf den ersten echten Slot setzen (als Doku-Korrektur, nicht nach Resultaten).

---

## Phase B – Notebooks 01–04 auf den echten Daten (Fenster 1)

**Datum · Branch · PR-Link:** 2026-11-28 · `matteo/Data-Analytics-Aviation` · – (noch nicht gepusht)

**Was wurde geändert:**
- Die Notebooks 01, 02, 03 und 04 einmal komplett auf der echten Datenbank ausgeführt (Fenster 1, Schlafphase ausgeschlossen). Ausgeführt wurden nur Kopien im Scratchpad. Die Notebooks im Repo bleiben ohne Output.
- Neue Datei `docs/RESULTS_PRELIMINARY.md` mit den Zahlen zu Hypothese 1, Hypothese 2 und der Leakage-Demo. Jede Zahl hat eine Quelle (Notebook, Zelle, CSV).
- Notebook 02, Zelle 5: Der Text zur Leakage-Demo ist jetzt neutral formuliert («can look smaller»). Statt «Sekunden auseinander» steht dort neu «ein Snapshot alle fünf Minuten».

**Warum:** Die erste Auswertung auf echten Daten zeigt, ob alles läuft, und liefert vorläufige Zahlen für Folien und Bericht. Der alte Leakage-Text behauptete etwas, das die echten Daten nicht zeigen.

**Geänderte Dateien und Funktionen:** `docs/RESULTS_PRELIMINARY.md` (neu), `notebooks/02_models.ipynb` (nur Markdown-Zelle 5), `docs/ROADMAP_5.5.md` (CC-8, CC-9), Logs.

**Wie getestet:**
- Alle vier Notebooks laufen ohne Fehler und ohne Warnungen: 01 in 9 s, 02 in 20 s, 03 in 8 s, 04 in 3 s.
- Notebook 04 lief erst, nachdem `src/postgres_mirror.py` neu ausgeführt war. Danach stimmen die Zeilenzahlen in SQLite und PostgreSQL überein.
- Die Zahlen in der Ergebnisdatei sind per Skript aus `outputs/tables/` gezogen und gegengeprüft.
- Die wichtigsten Grafiken habe ich angeschaut.
- 98/98 Unit-Tests grün.

**Auswirkung auf Daten/Ergebnisse (vorläufig, nur Fenster 1):**
- **Hypothese 1:** Interaktion «unter 3'000 m × nah» = **−13.2 km/h pro 1'000 m** (95-%-KI −21.5 bis −5.0, p = 0.0017). Über 3'000 m sind es −1.0 (−2.1 bis 0.2, p = 0.095). Der Wald-Test nah gegen fern ergibt F = 15.7, p = 1.6 × 10⁻⁷. Das Vorzeichen ist negativ, auf Folie 11 war positiv erwartet.
- **Hypothese 2:** RMSE im Tag-Split, in km/h:

  | Modell | 0 | A | B | C | D | RF |
  |---|---|---|---|---|---|---|
  | RMSE | 232.9 | 104.9 | 100.6 | 93.5 | **60.4** | 84.9 |

  Der grösste Sprung durch Kontext ist C → D (Wind) mit −33 km/h. Der Flugzeug-Split zeigt dieselbe Reihenfolge.
- **Leakage-Demo:** Der zufällige Split ist *nicht* besser als die echten Splits. Beim RF liegt er +3.7 km/h über dem Tag-Split und +0.8 über dem Flugzeug-Split.
- **Langsame Flugzeuge:** 1'363 Beobachtungen haben unter 10 m/s, fast alle «Sonstige» oder «Unbekannt». Sie bleiben drin.

**Offene Fragen an die Gruppe:**
1. Hypothese 1: Wie deuten wir die negative Interaktion unter 3'000 m? (Entwurf in `RESULTS_PRELIMINARY.md`, als DRAFT markiert.)
2. Leakage-Demo: Zeigen wir sie trotzdem, mit dem ehrlichen Befund «auf unseren Daten kein Effekt, weil 5-Minuten-Abstand», oder lassen wir sie weg?
3. Wind (Modell D) bringt den grössten Gewinn. Ist das plausibel genug, oder soll jemand den Wind-Join (Rückenwind-Komponente) nochmals prüfen, bevor wir es präsentieren?
4. Analysetag für die explorative Korrelation (jetzt 13.11.) festlegen, die Regel steht in `DECISIONS.md` noch auf «Pending».

---

## Phase C – CC-4: Robustere Gruppentests in Notebook 03 (Issue #20)

**Datum · Branch · PR-Link:** 2026-11-28 · `matteo/Data-Analytics-Aviation` · – (noch nicht gepusht)

**Was wurde geändert:**
- Neues Modul `src/group_tests.py` mit zwei Tests, beide mit **einer Zeile pro Flugzeug**.
- **Kruskal-Wallis:**
  - Vergleicht die Geschwindigkeit nah/mittel/fern innerhalb jedes 2'000-m-Höhenbands (Bänder wie in Notebook 01, neu in `config.json` unter `group_tests.altitude_bands_m`).
  - Pro Flugzeug und Band wird eine zufällige Position gewählt (`random_state=42`).
  - Ein Band wird nur getestet, wenn jede Zone mindestens 20 Flugzeuge hat. Ausgelassene Bänder stehen mit Grund in der Tabelle.
  - Ausgegeben werden H, p, n, Median pro Zone, ε² und Holm-korrigierte p-Werte.
- **Chi²-Test Kategorie × Zone:**
  - Die Zone eines Flugzeugs ist die Zone mit den meisten Positionen. Bei Gleichstand gilt die nähere Zone.
  - «Unbekannt» wird weggelassen und gezählt.
  - Seltene Kategorien werden zu «Sonstige» zusammengefasst.
  - Ausgegeben wird Cramér's V.
- Neuer Abschnitt in Notebook 03 nach der OLS: Er erklärt die Annahmen, schreibt die drei CSVs und hat einen Platzhalter für die Interpretation durch die Gruppe.

**Warum:** Issue #20 und Kriterium Zusatz 4 verlangen einen Test nach Zone mit p-Wert, der die Abhängigkeit der Punkte desselben Flugzeugs berücksichtigt. Bei mehreren Höhenbändern braucht es eine Korrektur für multiples Testen.

**Geänderte Dateien und Funktionen:**
- `src/group_tests.py` (neu): `holm`, `band_labels`, `one_per_aircraft_and_band`, `kruskal_by_band`, `aircraft_zone`, `merge_rare_categories`, `chi2_category_zone`
- `config.json`
- `notebooks/03_statistics_and_clusters.ipynb` (3 neue Zellen)
- `tests/test_group_tests.py` (neu)
- `docs/RESULTS_PRELIMINARY.md`, `docs/ROADMAP_5.5.md`, Logs

**Wie getestet:**
- 106/106 Unit-Tests grün. Davon 8 neu:
  - Holm gegen eine Handrechnung
  - nur eine Zeile pro Flugzeug und Band, reproduzierbar
  - ein bekannter Zoneneffekt wird gefunden, ohne Effekt kein kleiner p-Wert
  - ein zu kleines Band wird ausgelassen
  - Mehrheitszone mit Gleichstand-Regel
  - seltene Kategorie wird zusammengefasst, «Unbekannt» weggelassen
  - perfekte Abhängigkeit ergibt V = 1
  - 7-Tage-Sperre
- Notebook 03 auf den echten Daten ausgeführt (Kopie im Scratchpad), ohne Fehler und ohne Warnungen.

**Auswirkung auf Daten/Ergebnisse (vorläufig, nur Fenster 1):**
- **Kruskal-Wallis:** 8 Bänder getestet. Nach Holm unterscheiden sich die Zonen in 6 von 8 Bändern.
  - Im untersten Band (bis 1'000 m) ist der Effekt gross: ε² = 0.22. Der Median nah liegt bei 247 km/h, fern bei 184 km/h.
  - In allen anderen Bändern ist ε² unter 0.011, also sehr klein.
  - Nicht signifikant: 3'000–5'000 m und 13'000–15'000 m.
- **Chi²:** χ² = 187.9, df = 10, p = 5.3 × 10⁻³⁵, n = 6'459 Flugzeuge, Cramér's V = 0.12. 1'154 Flugzeuge mit «Unbekannt» sind weggelassen, keine Kategorie musste zusammengefasst werden.

**Offene Fragen an die Gruppe:**
1. Die drei Entscheide bestätigen: zufällige Position pro Flugzeug und Band, Mehrheitszone pro Flugzeug, «Unbekannt» weggelassen.
2. Wie deuten wir «signifikant, aber winzig» (ε² < 0.01) in den oberen Bändern?
3. Unterstes Band: Fern sind die Flugzeuge unter 1'000 m langsamer, vermutlich Kleinflugzeuge, Segelflieger und Helikopter («Sonstige»). Soll das in die Interpretation, eventuell mit einer Variante ohne «Sonstige»?

---

## Phase D – CC-11: k-Means aussagekräftiger (Issue #21)

**Datum · Branch · PR-Link:** 2026-11-28 · `matteo/Data-Analytics-Aviation` · – (noch nicht gepusht)

**Was wurde geändert:**
- Neues Modul `src/clusters.py` mit zwei Varianten:
  - **A, Punkte:** Höhe, Geschwindigkeit (km/h) und `vertical_rate` jeder Beobachtung, standardisiert. Punkte ohne `vertical_rate` werden weggelassen und gezählt.
  - **B, Profile pro Flugzeug und Tag** (mindestens 3 Positionen): Median-Höhe, Median-Speed, Median |vertical_rate|, Anteil nah, Median-Distanz.
- Beide Varianten:
  - k = 2–6 mit `KMeans(n_init=10, random_state=42)`.
  - Inertia und Silhouette auf einer festen Stichprobe von 5'000 Zeilen.
  - Zentroide in Originaleinheiten.
  - Kreuztabellen Cluster × Kategorie und Cluster × Zone, bei Variante A zusätzlich × Flugphase, und zwar **für jedes k**.
  - Beschrieben wird das k mit der höchsten Silhouette (Regel vorher festgelegt).
- Notebook 03: Die alte k-Means-Zelle (nur zwei Mediane pro Flugzeug) ist ersetzt durch einen Abschnitt mit Methode, Grenzen, zwei Code-Zellen mit Diagnosegrafik und Streudiagramm sowie einem Platzhalter für die Interpretation. Die alten CSVs `cluster_diagnostics.csv` und `cluster_centroids.csv` gibt es nicht mehr, dafür sechs neue `cluster_points_*` und `cluster_profiles_*`.

**Warum:** Issue #21 und Kriterium Zusatz 5. Das alte Ergebnis war trivial, es trennte nur «tief und langsam» von «hoch und schnell». Mit `vertical_rate` und Tagesprofilen lassen sich die Cluster mit Flugphasen, Zonen und Kategorien vergleichen.

**Geänderte Dateien und Funktionen:**
- `src/clusters.py` (neu): `point_frame`, `aircraft_day_profiles`, `fit_kmeans`, `cross_tables`, `cluster_points`, `cluster_profiles`
- `notebooks/03_statistics_and_clusters.ipynb`
- `tests/test_clusters.py` (neu)
- `docs/RESULTS_PRELIMINARY.md`, `docs/ROADMAP_5.5.md`, Logs

**Wie getestet:**
- 110/110 Unit-Tests grün. Davon 4 neu:
  - drei klar getrennte Gruppen werden mit k = 3 gefunden, die Zentroide stimmen
  - die Ergebnisse sind reproduzierbar
  - jede Kreuztabelle zählt jeden Punkt genau einmal
  - die Profilmerkmale stimmen nachgerechnet, inklusive der Regel für zu wenige Positionen und für Gleichstand
  - zu wenige Zeilen geben eine klare Fehlermeldung
- Notebook 03 auf den echten Daten ausgeführt (Kopie im Scratchpad, 11 s), ohne Fehler und ohne Warnungen.
- Die Ergebnistabellen in der Doku sind per Skript aus den CSVs erzeugt.

**Auswirkung auf Daten/Ergebnisse (vorläufig, nur Fenster 1):**
- **Punkte:** 169'940 Punkte, 1'626 ohne `vertical_rate`. Gewählt wurde k = 3 (Silhouette 0.535).
  - Reiseflug: 10'362 m, 803 km/h, 59 %
  - tief: 2'484 m, 354 km/h, 55 % Sinkflug, 28 %
  - Steigflug: 5'292 m, 607 km/h, +10.8 m/s, 13 %
- **Profile:** 18'150 Profile, 3'989 mit weniger als 3 Positionen weggelassen. Gewählt wurde k = 4 (Silhouette 0.502).
  - Überflüge im Reiseflug: 56 %
  - Tage in Flughafennähe: 62 % davon in der Mehrheitszone «nah», 28 %
  - Transit in mittlerer Höhe weit weg: 7 %
  - langsamer tiefer Verkehr: 57 % «Sonstige», 9 %

**Offene Fragen an die Gruppe:**
1. Die Entscheide bestätigen: mindestens 3 Positionen pro Profil, k nach höchster Silhouette, fehlende `vertical_rate` weglassen.
2. Wie benennen wir die Cluster auf den Folien («mögliche Flugphasen» bzw. «Flugmuster»)?
3. Der Steig-Cluster ist zu 100 % «climb». Das folgt aus der Konstruktion, weil die Flugphase aus `vertical_rate` abgeleitet ist. Das muss in die Präsentation, damit es nicht als Befund gelesen wird.

---

## Phase E – CC-12: Sensitivität der Zonenschwellen und des Puffers (Issue #50)

**Datum · Branch · PR-Link:** 2026-11-28 · `matteo/Data-Analytics-Aviation` · – (noch nicht gepusht)

**Was wurde geändert:**
- Neues Modul `src/sensitivity.py`. Es rechnet das Hauptmodell aus CC-8 neu für die Schwellen 20/50, 30/60 und 40/80 km, jeweils mit und ohne Puffer um die Nachbarflughäfen. Das sind 6 Varianten.
- Pro Variante werden ausgegeben:
  - Interaktion «nah × Höhe» unter und über 3'000 m, mit 95-%-KI und p
  - Wald-Test nah gegen fern
  - n Beobachtungen, Flugzeuge, nah, mittel, fern
  - entfernte Puffer-Zeilen
- Die Puffer-Zeilen stehen nicht in der Datenbank, und welche Zeilen gepuffert werden, hängt von der nahen Zone ab. Darum wiederholt `rebuild_unbuffered` die Bereinigung aus `prepare.py` im Speicher, mit erhaltenen Puffer-Zeilen. Dabei wird nichts geschrieben.
- Neu in `config.json`: `sensitivity.zone_thresholds_km`. Die Hauptschwellen 30/60 km bleiben unverändert.
- Notebook 03: neuer Abschnitt nach der OLS. Er enthält eine Assertion (die Hauptvariante muss genau die Datenbank und CC-8 reproduzieren), die Tabelle, eine Grafik und einen Platzhalter für den Interpretationssatz der Gruppe.
- In `RESULTS_PRELIMINARY.md` habe ich die Zellnummern von Notebook 03 nachgeführt, weil sie sich durch den neuen Abschnitt verschoben haben.

**Warum:** Issue #50 und `PROJECT_PLAN.md` versprechen zu zeigen, dass das Resultat nicht an einer willkürlichen Schwelle hängt. Review-Punkt H4 verlangt zusätzlich die Variante mit und ohne Puffer.

**Geänderte Dateien und Funktionen:**
- `src/sensitivity.py` (neu): `rebuild_unbuffered`, `assign_zone`, `variant_frame`, `core_effect`, `sensitivity_table`, `effect_figure`
- `config.json`
- `notebooks/03_statistics_and_clusters.ipynb` (3 neue Zellen)
- `tests/test_sensitivity.py` (neu)
- `docs/RESULTS_PRELIMINARY.md`, `docs/ROADMAP_5.5.md`, Logs

**Wie getestet:**
- 114/114 Unit-Tests grün. Davon 4 neu:
  - Zonenregel wie in `prepare.py`
  - Puffer hängt von Zone und Höhe ab (25 km ist bei 20/50 «mittel» und wird gepuffert, bei 30/60 ist es «nah» und wird nicht gepuffert)
  - 6 Varianten, die Hauptvariante ist markiert, ohne Puffer gibt es mehr Zeilen
  - die Hauptvariante ist identisch mit `inference.run_inference`, und die eingebaute synthetische Interaktion liegt im KI
- Auf den echten Daten reproduziert die Hauptvariante genau 171'566 Zeilen und −13.230 (Assertion im Notebook).
- Notebook 03 ohne Fehler und ohne Warnungen ausgeführt, Grafik angeschaut.
- Ohne eigenen Offline-Test ist `rebuild_unbuffered`. Es wird nur durch die Assertion gegen die echte Datenbank geprüft.

**Auswirkung auf Daten/Ergebnisse (vorläufig, nur Fenster 1):**

| Variante | unter 3'000 m × nah | KI |
|---|---|---|
| 20/50 mit Puffer | −17.0 | −25.9 bis −8.2 |
| **30/60 mit Puffer (Haupt)** | **−13.2** | −21.5 bis −5.0 |
| 40/80 mit Puffer | −12.7 | −20.6 bis −4.8 |
| 20/50 ohne Puffer | −2.9 | −11.0 bis 5.2 |
| 30/60 ohne Puffer | +1.9 | −5.6 bis 9.4 |
| 40/80 ohne Puffer | +5.1 | −2.0 bis 12.2 |

Über 3'000 m liegen alle Varianten zwischen −1.7 und −0.2.

- **Die Schwellen ändern wenig.**
- **Der Puffer (rund 9'600 Zeilen) entscheidet über das Vorzeichen** unter 3'000 m.

**Offene Fragen an die Gruppe:**
1. Den einen Interpretationssatz formulieren: Ist das Resultat robust? Gegenüber den Schwellen ja, gegenüber dem Puffer nein.
2. Was bedeutet das für Hypothese 1? Ohne Puffer zählen An- und Abflüge der Nachbarflughäfen (z. B. Bern, Lugano, Friedrichshafen) als «mittel» oder «fern». Das ist inhaltlich die Begründung für den Puffer, muss aber in der Präsentation offen gezeigt werden.
3. Soll jemand anschauen, welche Flugzeuge der Puffer genau entfernt (Kategorie, Höhe)? Das wäre eine reine Beschreibung, ohne den Puffer nachträglich zu ändern.

---

## Phase F (1/2) – CC-5: Mac-Setup und Lockfile für beide Plattformen (Issue #25)

**Datum · Branch · PR-Link:** 2026-11-28 · `matteo/Data-Analytics-Aviation` · – (noch nicht gepusht)

**Was wurde geändert:**
- `requirements-lock.txt` bekommt Umgebungsmarker:
  - `pywinpty` nur auf Windows
  - `appnope` 1.0.0 nur auf macOS
  - `pexpect` 4.9.0 und `ptyprocess` 0.7.0 überall ausser Windows

  Die Versionen stammen aus der funktionierenden `.venv`. Keine andere Version wurde geändert.
- README: neuer Abschnitt «Local setup (macOS)» mit venv, Installation, Tests, Wind holen, `prepare.py`, optionalem PostgreSQL-Spiegel, JupyterLab und dem Hinweis zum macOS-Recht «Lokales Netzwerk» im VS-Code-Terminal.

**Warum:** Die offene Frage aus Phase 0. Bisher scheiterte das Lockfile auf dem Mac an `pywinpty`, und drei Mac-Pakete wurden ohne feste Version installiert. Jetzt installiert dieselbe Datei auf beiden Systemen.

**Geänderte Dateien und Funktionen:** `requirements-lock.txt`, `README.md`, `docs/ROADMAP_5.5.md`, Logs.

**Wie getestet:**
- Frische venv mit `python3.13` in einem temporären Ordner, `pip install -r requirements-lock.txt` ohne Fehler, `pip check` sauber.
- `pip freeze` ist identisch mit dem Lockfile (ausser `pywinpty`).
- 114/114 Tests mit dieser venv grün. Die bestehende `.venv` blieb unberührt.
- **Windows nicht getestet**, dafür habe ich kein Gerät.

**Auswirkung auf Daten/Ergebnisse:** keine.

**Offene Fragen an die Gruppe:**
1. Kann Kevin oder Robin auf Windows einmal `python -m pip install -r requirements-lock.txt` in einer frischen venv und danach die Tests laufen lassen?

---

## Phase F (2/2) – CC-6: Publishing-Check (Issues #24, #51)

**Datum · Branch · PR-Link:** 2026-11-28 · `matteo/Data-Analytics-Aviation` · – (noch nicht gepusht)

**Was wurde geändert:**
- Neuer Bericht `docs/PUBLISHING_CHECK.md` (Englisch). Die ganze Git-Historie aller Branches ist geprüft, aber **nicht umgeschrieben**. Die Funde sind maskiert, weil der Bericht selbst öffentlich ist.
- README: neuer Abschnitt «Data sources and terms» zu OpenSky (Nutzungsbedingungen, Zitat Schäfer et al. 2014), OpenSky-Flugzeugdatenbank (ohne Lizenz), OurAirports (Public Domain) und Open-Meteo (CC BY 4.0).

**Warum:** Das Repo ist schon öffentlich. Bevor wir es als Bonus-Punkt «öffentlicher Code» angeben, muss klar sein, dass keine Zugangsdaten, Rohdaten oder Flugzeugkennungen drinliegen.

**Geänderte Dateien und Funktionen:** `docs/PUBLISHING_CHECK.md` (neu), `README.md`, `docs/ROADMAP_5.5.md`, Logs.

**Wie getestet:**
- `gitleaks` über alle Branches: keine Lecks.
- Eigene Mustersuche über alle Diffs: E-Mail, Pfade, private IPs, Passwörter und Tokens, Datenbank-URLs.
- Autor-Adressen aller Commits, alle Dateipfade der Historie, Cell-Outputs jeder Notebook-Version.
- 114/114 Tests grün (kein Code geändert).

**Ergebnis:**
- **Keine** Zugangsdaten, keine Daten- oder SQLite-Dateien und keine Notebook-Outputs in der Historie.
- **E-Mail-Adressen in den Commit-Metadaten:** deine private Gmail-Adresse (37 Commits) und eine ZHAW-Adresse (1 Commit). Das lässt sich ohne Umschreiben nicht entfernen, aber für die Zukunft vermeiden.
- **Private IP des Sammel-Macs** in vier Doku-Dateien. Geringes Risiko, weil sie nur im Heimnetz gilt.
- Eine alte `.DS_Store` (am 11.11. hinzugefügt und wieder entfernt) mit harmlosen Finder-Einstellungen.
- **Lizenz-Vorschlag:** MIT für den Code, keine Lizenz für die Daten. Die `LICENSE`-Datei habe ich **nicht** angelegt.

**Offene Fragen an die Gruppe:**
1. Lizenz MIT? Entscheiden muss Robin als Repo-Owner. Mit welchen Namen im Copyright?
2. Stellt jede Person für künftige Commits die GitHub-No-Reply-Adresse ein? (Anleitung im Bericht.)
3. Soll die IP in den aktuellen Doku-Dateien durch `<collector-ip>` ersetzt werden?

---

## Phase G – Abschluss 28.11.: Roadmap nachgeführt

**Datum · Branch · PR-Link:** 2026-11-28 · `matteo/Data-Analytics-Aviation` · – (noch nicht gepusht)

**Was wurde geändert:**
- `docs/ROADMAP_5.5.md`:
  - Stand aller Pflicht- und Bonuskriterien nachgeführt (✅/🟡/❌), mit dem Hinweis, dass alle Ergebnisse vom 28.11. vorläufig sind.
  - CC-7 als erledigt markiert. Es stand noch auf «als Nächstes».
  - Eintrag «28. November 2026» unter «Bereits umgesetzt».
  - Zwei neue Risiken: Hypothese 1 hängt am Puffer, und der Split «spätere Tage» testet praktisch nur Fenster 2.
  - Neuer Abschnitt 7 «Was nach dem 2.12. noch zu tun ist» mit 10 Schritten in fester Reihenfolge.

**Warum:** Damit die Gruppe auf einen Blick sieht, was steht, was vorläufig ist und was nach dem 2.12. in welcher Reihenfolge zu tun ist.

**Geänderte Dateien und Funktionen:** `docs/ROADMAP_5.5.md`, Logs.

**Wie getestet:** Jede geänderte Zeile gegen die Commits und die Doku dieser Session gelesen. 114/114 Tests grün.

**Auswirkung auf Daten/Ergebnisse:** keine.

**Offene Fragen an die Gruppe:** siehe Abschnitt 7, Schritt 7 der Roadmap (alle «Proposed»-Entscheide).

---

## Phase A – Sammelende dokumentiert (03.12.)

**Datum · Branch · PR-Link:** 2026-12-03 · `matteo/Data-Analytics-Aviation` · – (Merge in Phase G)

**Was wurde geändert:**
- `docs/COLLECTION_LOG.md`: Zeile «2026-12-03 22:27» (Schlussprüfung Fenster 2), Kopfbereich mit Fenster 2 als abgeschlossen (100 %) und Total beider Fenster.
- `docs/COLLECTION.md`: Warnung, dass `rsync` das lokale `manifest.jsonl` überschreibt (Wetter-Zeilen gehen verloren), mit Vorgehen zum Sichern und Zusammenführen.
- `docs/ROADMAP_5.5.md`: Pflicht 1 nachgeführt, Abschnitt 7 Schritt 1 abgehakt. `CLAUDE.md`: Status vom 03.12.
- Zahlen aus `data/raw/manifest.jsonl` und `config.json` selbst nachgerechnet: Fenster 2 1'152 von 1'152 Slots, 108/288/288/288/180 Snapshots pro UTC-Tag, 0 Fehler, 0 deferred, grösster Abstand 5.1 Min., States Ø 88 (min 2, max 210), 27 Wetter-Zeilen identisch mit der Sicherung, keine doppelten Snapshot-Pfade.

**Warum:** Das Sammelende und die Panne beim `rsync` sollen nachvollziehbar belegt sein (Pflicht 1: Lücken erklärt).

**Geänderte Dateien und Funktionen:** `docs/COLLECTION_LOG.md`, `docs/COLLECTION.md`, `docs/ROADMAP_5.5.md`, `CLAUDE.md`; Nachrechnung mit `src/collection_coverage.py` (`window_coverage`), nichts am Code geändert.

**Wie getestet:** Nachgerechnet aus Manifest und Config; 114/114 Tests grün.

**Auswirkung auf Daten/Ergebnisse:** Keine. Korrektur nachgetragen in Phase D: Meine erste Nachrechnung von Fenster 1 (3'042 von 3'042) war falsch, weil ich `window_coverage` mit den rohen Manifest-Zeilen aufgerufen hatte, inklusive der 10 Snapshots mit altem Kartenausschnitt. Mit dem Filter aus `presentation_figures.py` stimmen die Erwartungen: Fenster 1 3'032 von 3'042 (99.7 %), Fenster 2 1'152 von 1'152, total 4'184 von 4'194 (99.76 %). `COLLECTION_LOG.md` und Roadmap sind korrigiert.

**Offene Fragen an die Gruppe:** Entscheid der Gruppe zu den zwei Fenstern und zum Ausschluss (DECISIONS.md, «Proposed»).

---

## Phase B – Wind für Fenster 2 geholt (03.12.)

**Datum · Branch · PR-Link:** 2026-12-03 · `matteo/Data-Analytics-Aviation` · – (Merge in Phase G)

**Was wurde geändert:**
- `python src/weather.py fetch` ohne Argumente. Vorher ohne Download geprüft, welche Tage fehlen: genau 28.11., 29.11., 30.11., 1.12. und 2.12. (Erwartung erfüllt, kein Tag aus Fenster 1).
- Der fünfte Tag (2.12.) scheiterte zweimal (HTTP 429 Rate-Limit, dann 500) und klappte beim dritten Versuch nach einigen Minuten Pause. Die Fehlversuche stehen als `failure` im Manifest und werden von `fetch` ignoriert.
- Ergebnis: 20 Tage mit Erfolg (12.–26.11. und 28.11.–2.12.), alle mit `grid_step_deg` 0.5 und denselben 11 Druckstufen wie bei Fenster 1; 20 Dateien in `data/raw/weather/`.
- `docs/WEATHER.md`: Abschnitt «Coverage of the main collection» mit den Tagen beider Fenster.

**Warum:** Ohne Wind für 28.11.–2.12. wäre Modell D und die Wind-Auswertung nur auf Fenster 1 möglich (Roadmap Abschnitt 7, Schritt 2).

**Geänderte Dateien und Funktionen:** `docs/WEATHER.md`; neue Rohdateien `data/raw/weather/*` und `weather`-Zeilen im Manifest (nicht im Git). Kein Code geändert.

**Wie getestet:** Manifest nach dem Lauf ausgewertet (20 Erfolge, gleiche Parameter); Wind-Match 100 % in Phase C bestätigt.

**Auswirkung auf Daten/Ergebnisse:** Wind für alle 20 Sammeltage verfügbar; siehe Phase C (Match 100 %).

**Offene Fragen an die Gruppe:** Keine.

---

## Phase C – `prepare.py` auf beiden Fenstern, Spalte `collection_window`, PostgreSQL-Mirror (03.12.)

**Datum · Branch · PR-Link:** 2026-12-03 · `matteo/Data-Analytics-Aviation` · – (Merge in Phase G)

**Was wurde geändert:**
- `python src/prepare.py` auf beiden Fenstern: 4'280 Snapshots, davon 4'183 verwendet (11 mit altem Kartenausschnitt, 1 ausserhalb aller Fenster, 85 in der Schlafphase). 376'645 Rohzeilen, 367'734 nach Snapshot-Auswahl, 235'450 Beobachtungen nach Bereinigung und Puffer.
- Neue Spalte `observations.collection_window` (aus `config.json`, nach dem eigenen Zeitstempel des Snapshots) und neue Audit-Tabelle `collection_window_audit` (Beobachtungen, Flugzeuge, Snapshots, Tage pro Fenster; auch als CSV und im Postgres-Mirror). Funktionen `assign_windows` und `window_audit` in `src/prepare.py`.
- Gefundener Randeffekt: der erste Snapshot von Fenster 2 (angefragt 28.11. 15:00:00.4 UTC) trägt von OpenSky die Zeit 14:59:49 und fällt deshalb vor `start_utc`; `prepare.py` zählt ihn als «ausserhalb der Fenster». Verwendet werden damit 3'032 + 1'151 = 4'183 statt 4'184 Snapshots. Nicht geändert (wäre Methodik), Meldung an die Gruppe.
- `python src/postgres_mirror.py` (lokaler PostgreSQL 16 lief): alle 14 Tabellen mit gleicher Zeilenzahl wie SQLite, u. a. observations 235'450.

**Warum:** Roadmap Abschnitt 7, Schritt 3. Jede Beobachtung muss einem Sammelfenster zugeordnet werden können, damit Fenster 1 allein gegen beide Fenster verglichen werden kann.

**Geänderte Dateien und Funktionen:** `src/prepare.py` (`assign_windows`, `window_audit`, `main`), `src/postgres_mirror.py` (Spalte und Tabelle im Schema), `tests/test_collection_windows.py` (2 neue Tests).

**Wie getestet:** 116/116 Tests grün (vorher 114). `prepare.py` und `postgres_mirror.py` auf den echten Daten gelaufen; Fenster 1 allein ergibt wie am 28.11. 171'566 Beobachtungen, 7'613 Flugzeuge, 12 Tage.

**Auswirkung auf Daten/Ergebnisse:** Fenster 2 bringt 63'884 Beobachtungen, 4'952 Flugzeuge und 5 UTC-Tage dazu. Total: 235'450 Beobachtungen, 8'747 Flugzeuge, 17 UTC-Tage. Typ-Join 88.8 % (208'979 von 235'450; Fenster 1 allein 88.8 %), Anteil «Unbekannt» 14.0 %, Wind-Match 100 %, 99.76 % interpoliert. Beobachtungen pro Bereinigungsstufe: airborne 259'986, Pflichtfelder 258'846, gültig und frisch 248'842, Höhe 248'840, Speed 248'837, Steigrate 248'808, Puffer 235'450.

**Offene Fragen an die Gruppe:** Der erste Snapshot von Fenster 2 fällt wegen 11 s Zeitversatz vor den Fensterstart (1 von 4'184 Snapshots). Soll die Fensterzuordnung die Anfragezeit statt der Snapshot-Zeit nehmen? Bisher nicht geändert.

---

## Phase D – Notebooks und Präsentationsgrafiken auf beiden Fenstern (03.12.)

**Datum · Branch · PR-Link:** 2026-12-03 · `matteo/Data-Analytics-Aviation` · – (Merge in Phase G)

**Was wurde geändert:**
- Notebooks 01, 02, 03 und 04 nacheinander mit `jupyter nbconvert --execute` in eine temporäre Kopie ausgeführt (Kernel `.venv`, Originale unverändert, keine Outputs im Repo): 0 Fehler, 0 Warnungen. Notebook 04 nach `postgres_mirror.py`.
- `python src/presentation_figures.py`: Abdeckung wie erwartet (Fenster 1 3'032 von 3'042 = 99.67 %, Fenster 2 1'152 von 1'152, total 4'184 von 4'194 = 99.76 %, 14.6 gültige Tage); `outputs/tables/presentation_numbers.csv` und die Grafiken Titelkarte und Streudiagramm neu.
- Split «spätere Tage» festgehalten (nicht geändert, #61): 17 Daten, Training 12.–22.11. (11 Daten, 169'254 Zeilen), Test 23.11. und 28.11.–2.12. (6 Daten, 66'196 Zeilen, 5'086 Flugzeuge); der Test besteht zu 97 % aus Fenster 2.
- Kennzahlen Fenster 1 allein (Lauf vom 28.11., gesichert) gegen beide Fenster verglichen: Hypothese 1, Hypothese 2, Leakage-Demo, Kruskal-Wallis, Chi², k-Means, Sensitivität. Der Vergleich steht in `docs/RESULTS_PRELIMINARY.md` (Phase E).
- Deutlichste Änderungen: Hypothese 1 unter 3'000 m praktisch gleich (−13.0 statt −13.2 km/h pro 1'000 m, Konfidenzintervall enger); über 3'000 m Differenz nah vs. fern −1.9 statt −1.0 (Intervall schliesst 0 jetzt aus); Wind-Gewinn im Split «spätere Tage» von −33.1 auf −12.5 km/h gesunken; Leakage-Demo mit gemischten Vorzeichen.

**Warum:** Roadmap Abschnitt 7, Schritt 4: alle Ergebnisse mit beiden Fenstern neu, ohne neue Methodik.

**Geänderte Dateien und Funktionen:** Keine Code-Änderung in dieser Phase. Neu erzeugt (nicht im Git): `outputs/tables/*`, `outputs/figures/*`, `outputs/figures/presentation/*`.

**Wie getestet:** Notebooks fehlerfrei durchgelaufen, `assert` in Notebook 03 (Hauptvariante gleich Datenbank und CC-8) bestanden; Abdeckung gegen die Erwartung aus dem Auftrag geprüft; 116/116 Tests grün.

**Auswirkung auf Daten/Ergebnisse:** Alle Ergebnisse jetzt auf 235'450 Beobachtungen, 8'747 Flugzeugen, 17 Daten. Zahlen siehe `docs/RESULTS_PRELIMINARY.md`.

**Offene Fragen an die Gruppe:** Split «spätere Tage» (#61): Test ist praktisch Fenster 2, Wind-Gewinn und Leakage-Demo hängen davon ab. Interpretation (#23).

---

## Phase E – Einfrieren, Resultate, Folien-Werte (03.12.)

**Datum · Branch · PR-Link:** 2026-12-03 · `matteo/Data-Analytics-Aviation` · – (Merge in Phase G)

**Was wurde geändert:**
- `python src/export_data.py`: Paket `exports/aircraft-data-20261203T215757080231Z` (ZIP 95 MB, SHA-256 `aa0d8f5575bdd5a0edb5d2702132d2cae199a35b479f47b2fa6a503733fbd2e4`). Geprüft: beide Zeitpläne (`main_schedule_fenster1.json`, `main_schedule.json`, `schedules/`), `config.json`, Manifest mit 4'326 Zeilen (4'319 plus 7 neue Wetter-Zeilen), 4'280 Snapshots, 20 Wetterdateien, Audits in `data/processed/`; keine `.env`, keine Zugangsdaten. Das Paket liegt im ignorierten Ordner `exports/`; Hochladen in den Gruppenordner macht Matteo (#14, #15).
- `docs/RESULTS_PRELIMINARY.md` mit beiden Fenstern neu, mit dem Abschnitt «Changes vs. window 1 only» und allen DRAFT-Markierungen («DRAFT – both windows, to be interpreted by the group»). Die Tabellen sind per Skript aus den CSVs erzeugt, nicht abgetippt.
- `presentation/KONZEPT_OFFENE_PUNKTE.md`: für B1–B15 neuer Wert, Quelle und Status eingetragen; Grafiken für B1 (`outputs/figures/presentation/title_map.png`) und B6 (`outputs/figures/presentation/altitude_speed_kmh.png`) neu erzeugt. Die PowerPoint wurde nicht angefasst.
- Hinweise in der Datei: Der Titel «Hauptsammlung 12.–26.11., 14 Tage» stimmt nicht mehr (zwei Fenster); «ca. 12 % unbekannt» ist jetzt 14.0 %; die Liste der Nachbarflughäfen hat 10 statt 8 Einträge; die Aussage «Wind ein Viertel der Geschwindigkeit» (Check vom 22.10.) gilt jetzt als 12 %.

**Warum:** Roadmap Abschnitt 7, Schritte 5, 6 und 9: Daten einfrieren, Resultate mit beiden Fenstern, Folien-Werte bereitstellen.

**Geänderte Dateien und Funktionen:** `docs/RESULTS_PRELIMINARY.md`, `presentation/KONZEPT_OFFENE_PUNKTE.md`; Export in `exports/` (nicht im Git).

**Wie getestet:** Export lief durch (inklusive Neuaufbau im Paket); Manifest-Zeilen, Zeitpläne und Dateianzahl nachgezählt; Werte in der Folien-Datei gegen `presentation_numbers.csv` und die Audit-CSVs geprüft; 116/116 Tests grün.

**Auswirkung auf Daten/Ergebnisse:** Keine neuen Daten. Die Ergebnisse in `RESULTS_PRELIMINARY.md` ersetzen die Zahlen vom 28.11. (Fenster 1 allein).

**Offene Fragen an die Gruppe:** Interpretation (#23). Split «spätere Tage» (#61). Folien-Werte von Matteo in die PowerPoint eintragen (#55). Export in den Gruppenordner (#14, #15).

---

## Phase F – Restliche Repo-Punkte (03.12.)

**Datum · Branch · PR-Link:** 2026-12-03 · `matteo/Data-Analytics-Aviation` · – (Merge in Phase G)

**Was wurde geändert:**
- `docs/DECISIONS.md`: Zeile «SQLite plus optional PostgreSQL» von Pending auf entschieden: SQLite Pflicht, PostgreSQL-Mirror als Bonus, bestätigt per Mail von Herrn Gellrich bis 28.11.2026; das genaue Mail-Datum steht als «to be added by Matteo». Roadmap: Bonus 2 ohne Vorbehalt, Risiko 6 erledigt, Hinweis bei den Fragen an Mario.
- `README.md`: Status-Block (noch vom Pilot) durch den aktuellen Stand ersetzt: zwei Fenster, Pipeline, Notebooks, Verweise auf Roadmap, Resultate und Collection-Log. Setup-Abschnitte Windows und macOS unverändert. Drei weitere veraltete Sätze korrigiert (Hauptsammlung nicht gestartet, SQLite aus Pilotdaten, kein Remote).
- `docs/FINAL_CHECKLIST.md`: 12 von 24 Punkten abgehakt, jeweils mit Beleg (Datei, Notebook, Tabelle); Gruppenarbeit und alles Unbelegte bleibt offen mit Grund.
- `docs/EVIDENCE_MATRIX.md`: auf beide Fenster und die neuen Ergebnisse nachgeführt.
- Veraltete Aussagen gesucht und korrigiert: `docs/COLLECTION.md` (Status und Monitoring), Roadmap (Legende, Abschnitt 7, CC-8/CC-9). Bewusst historisch gelassen: CHANGELOG, COLLECTION_LOG, REVIEW-Dateien, PILOT, REORIENTATION, COLLABORATION, SETUP_MACBOOK, `presentation/Konzeptpraesentation_Aufbau.md` (Folienentwurf, Abweichungen stehen in `KONZEPT_OFFENE_PUNKTE.md`).

**Warum:** Die Repo-Doku soll den Stand nach dem Sammelende zeigen und keine Pilot- oder Fenster-1-Aussagen mehr enthalten, die falsch geworden sind.

**Geänderte Dateien und Funktionen:** `docs/DECISIONS.md`, `docs/ROADMAP_5.5.md`, `README.md`, `docs/FINAL_CHECKLIST.md`, `docs/EVIDENCE_MATRIX.md`, `docs/COLLECTION.md`.

**Wie getestet:** Belege der Checkliste einzeln geprüft (z. B. `TARGET_DERIVED` in `src/model_comparison.py`, Test in `tests/test_models.py`, Pipeline-Fit auf Trainingszeilen); 116/116 Tests grün.

**Auswirkung auf Daten/Ergebnisse:** Keine, nur Dokumentation.

**Offene Fragen an die Gruppe:** Mail-Datum von Herrn Gellrich in `docs/DECISIONS.md` nachtragen (Matteo). Lizenz (#24, #51).

---

## Phase G – Abschluss, Merge und Statusübersicht (03.12.)

**Datum · Branch · PR-Link:** 2026-12-03 · `matteo/Data-Analytics-Aviation` · https://github.com/kernwrob/Data-Analytics-Aviation/pull/64

**Was wurde geändert:**
- `docs/ROADMAP_5.5.md`: Stand aller Kriterien nachgeführt (Pflicht 1, 4, 6 ✅; 5, 8, 9 🟡; 7 ❌; Bonus 1–5 ✅, Bonus 6 🟡), Abschnitt 3 «Bereits umgesetzt» mit **3. Dezember 2026**, Abschnitt 7 mit Haken. `CLAUDE.md`: Status vom 03.12.
- Tests grün (116/116), Push, PR #64 auf `main` erstellt und mit Merge-Commit gemergt (Vorgehen wie bei #62/#63). Im PR-Text auf den falsch benannten Commit `204c675` («Spring Boot Extension Pack») hingewiesen; er wurde nicht umgeschrieben.
- Statusübersicht ausserhalb des Repos: `~/Developer/ZHAW/data_analytics/LN/Projekt_Status_2026-12-03.md` (Deutsch).

**Warum:** Die Arbeit des Tages soll auf `main` liegen und der Stand für spätere Rückfragen an einer Stelle zusammengefasst sein.

**Geänderte Dateien und Funktionen:** `docs/ROADMAP_5.5.md`, `CLAUDE.md`, `docs/CHANGELOG_MATTEO.md`, `docs/AI_USAGE_LOG.csv`; ausserhalb des Repos `Projekt_Status_2026-12-03.md`.

**Wie getestet:** 116/116 Tests grün; Diff des Branchs gegen `main` gelesen (nur Code in `src/prepare.py`, `src/postgres_mirror.py`, Test; keine Dateien aus `data/`, `outputs/`, `exports/`, `.venv/`, keine `.env`, keine Notebook-Änderungen).

**Auswirkung auf Daten/Ergebnisse:** Keine zusätzliche Auswirkung auf Daten oder Ergebnisse.

**Offene Fragen an die Gruppe:** Alle Gruppenentscheide und die Gruppenarbeit, siehe `Projekt_Status_2026-12-03.md`.

## Phase A (04.12.) – KI-Log und Datenschutz

**Datum · Branch · PR-Link:** 2026-12-04 · `matteo/Data-Analytics-Aviation` · PR folgt am Ende des Auftrags

**Was wurde geändert:**
- `docs/AI_USAGE_LOG.csv`: neue Spalte `person` (alle 33 bisherigen Einträge «Matteo»), `tool_model` vereinheitlicht («Claude Code (model not recorded)», «Claude Cowork (…)»). Kein Eintrag inhaltlich geändert.
- Private IP des Sammel-Macs in `COLLECTION.md`, `COLLECTION_LOG.md`, `REVIEW_2026-11-15.md`, `SETUP_MACBOOK.md` durch `<collector-ip>` ersetzt; Vermerk in `PUBLISHING_CHECK.md`. Historie nicht umgeschrieben.
- Neuer Test `tests/test_docs_integrity.py` (CSV gültig, Spalten, Datumsformat, Personen, Werkzeugnamen).

**Warum:** Der KI-Nachweis (Pflicht 8) muss pro Person auswertbar sein, und die öffentliche Doku soll keine Heimnetz-Adresse zeigen.

**Geänderte Dateien und Funktionen:** siehe oben; kein Code in `src/`.

**Wie getestet:** Alte und neue CSV Spalte für Spalte verglichen (nur `tool_model` unterscheidet sich); `git grep 192.168` findet nur noch den Vermerk.

**Auswirkung auf Daten/Ergebnisse:** Keine.

**Offene Fragen an die Gruppe:** `.env.example` konnte ich wegen der Berechtigungseinstellungen nicht lesen: bitte kurz von Hand prüfen, dass nur Platzhalter drinstehen.

## Phase B (04.12.) – Grafiken abgabereif

**Datum · Branch · PR-Link:** 2026-12-04 · `matteo/Data-Analytics-Aviation` · PR folgt am Ende des Auftrags

**Was wurde geändert:**
- Neu `src/plot_style.py`: `save_figure` schreibt unter jede Grafik eine Quellenzeile (nur die tatsächlich verwendeten Quellen, inkl. «Open-Meteo (CC BY 4.0)») und speichert; `screenshot_map` speichert Folium-Karten mit Chrome headless als PNG (keine neue Python-Abhängigkeit; ohne Chrome wird übersprungen).
- Alle Grafiken aus Notebooks 01–04 und `src/` (`inference`, `model_comparison`, `sensitivity`) auf Englisch, mit Titel, Achsen, Legende und Quellenzeile; Notebook 01 Zelle 6, 7, Notebook 02 Zelle 3 und Notebook 03 Zellen 13/14 hatten Titel/Legenden gar nicht. Die Präsentationsgrafiken in `src/presentation_figures.py` bleiben deutsch (sie gehören zu den deutschen Konzeptfolien).
- Neu `src/integration_overview.py`: Übersichtsgrafik «Quelle → Schlüssel → Join → Zeilen verloren/gewonnen» aus den drei Audit-CSVs (`outputs/figures/integration_overview.png`, Zahlen in `outputs/tables/integration_overview.csv`).
- Karten `aircraft_map.png` und `wind_map.png` neben den HTML-Karten.
- Neu `src/build_report.py` (siehe Phase C): führt die Notebooks aus; damit alle PNGs neu erzeugt.

**Warum:** Kriterium «Qualität der Darstellung» und die Namensnennung bei Open-Meteo; ein einheitlicher Helfer statt Kopien.

**Geänderte Dateien und Funktionen:** `src/plot_style.py`, `src/integration_overview.py` (neu); `inference.slope_figure/residual_figure`, `model_comparison.rmse_figure`, `sensitivity.effect_figure`; Notebooks 01–04 (nur Plot-Zellen, weiter ohne Outputs); `tests/test_plot_style.py`.

**Wie getestet:** 128 Tests grün; Notebooks 01–04 neu ausgeführt (14/27/25/4 s, ohne Fehler und ohne stderr); `outputs/tables/`: 40 CSVs byteweise gleich, 8 nur im Gleitkomma-Rauschen anders, keine inhaltliche Änderung; alle neuen PNGs angeschaut.

**Auswirkung auf Daten/Ergebnisse:** Keine. Die Spalte `segment` in `ols_*.csv` bleibt deutsch («unter 3'000 m»), weil eine Änderung die Tabellen ändern würde; nur die Grafik-Titel sind englisch.

**Offene Fragen an die Gruppe:** Sprache der Schlussfolien (die Präsentationsgrafiken sind deutsch).

## Phase C (04.12.) – Berichtsversion und Moodle-Paket

**Datum · Branch · PR-Link:** 2026-12-04 · `matteo/Data-Analytics-Aviation` · PR folgt am Ende des Auftrags

**Was wurde geändert:**
- Neu `src/build_report.py`: führt Notebooks 01–04 in einem frischen Kernel aus und schreibt `outputs/report/<name>.ipynb` (mit Outputs) und `.html` (nicht in Git; die Notebooks in `notebooks/` bleiben ohne Outputs).
- `src/export_data.py`: nimmt ausgeführte Notebooks, HTML, `outputs/figures/` und `outputs/tables/` ins Paket (ohne `temporal_predictions.csv`), schliesst `.DS_Store` und `__pycache__` aus und bricht ab, wenn der Bericht fehlt. `REPRODUCE.md` mit macOS- und Windows-Befehlen und den Abhängigkeiten pro Notebook (01 Manifest, 03 `data/raw/opensky` und `data/raw/airports`, 04 `DATABASE_URL` und Mirror).
- Neuer Test `tests/test_export_package.py` (Notebooks mit Outputs, HTML, Grafiken, Ausschlüsse, Abbruch ohne Bericht).
- Testbau des Pakets (nur im Scratchpad, nicht final): Zip 113 MB, entpackt 391 MB.

**Warum:** Pflicht 9 verlangt Notebooks mit Outputs und Grafiken im Paket; das alte Paket enthielt nur leere Notebooks und nur Windows-Befehle.

**Geänderte Dateien und Funktionen:** `src/build_report.py` (neu), `src/export_data.py` (`add_report_files`, `REPRODUCE`, `IGNORE`), `tests/test_export_package.py`.

**Wie getestet:** 132 Tests grün; Testbau mit Prüfung des Zips (kein `.DS_Store`, keine `temporal_predictions.csv`, 34 Dateien in `outputs/report` und `outputs/figures`).

**Auswirkung auf Daten/Ergebnisse:** Keine.

**Offene Fragen an die Gruppe:** Moodle-Upload-Limit (Mail an Herrn Gellrich); finales Paket erst nach Interpretation und Gruppenentscheiden. Grössen für die Entscheidung: Gesamt 113 MB komprimiert; ohne OpenSky-Rohdaten und Metadaten ca. 77 MB (aber Notebook 03 braucht die Rohdaten); ohne SQLite (rebuildable mit `prepare.py`) ca. 57 MB.

## Phase D (04.12.) – Doku bereinigen

**Datum · Branch · PR-Link:** 2026-12-04 · `matteo/Data-Analytics-Aviation` · PR folgt am Ende des Auftrags

**Was wurde geändert:**
- `README.md`: Starter-Sätze ersetzt (Status 4.12., öffentliches Repo, Termine statt «confirm the deadline»), «Contents» vollständig (u. a. `weather.py`, `group_tests.py`, `clusters.py`, `sensitivity.py`, `build_report.py`, `plot_style.py`, `integration_overview.py`), «Verification and limits» ohne «final evaluation unverified», Windows-only-Aussagen auf macOS/Windows korrigiert.
- `docs/COLLABORATION.md`: «Private GitHub»-Abschnitt durch den tatsächlichen Ablauf ersetzt (öffentliches Repo von Robin, Branch pro Person, PR, GitHub-No-Reply-Adresse); `docs/DECISIONS.md`: Zeilen «Pending» nur noch dort, wo die Gruppe wirklich entscheidet (Forschungsfrage, Analysetag, Namen/Sprache/Rollen) mit Verweis auf `presentation/GRUPPENENTSCHEIDE_2026-12.md`; 30/60 km als «Proposed, in allen Resultaten verwendet»; Starter-Texte «Private GitHub» und «later authorized step» entfernt.
- `docs/FINAL_CHECKLIST.md`: Grafikpunkt und Notebook-Lauf auf den Stand vom 4.12. gebracht.
- Notebook-Kopfzellen: 01-Z0 («No results are supplied» entfernt), 03-Z0 und 03-Z11 (Analysetag nicht bestätigt statt «after pilot»), 03-Z2 (Hypothese 1 bleibt wie formuliert, plus Hinweis auf die Besprechung im Resultatteil). Keine Interpretation hinzugefügt.
- Neue Tests in `tests/test_sensitivity.py` für `rebuild_unbuffered` (Pufferzeilen bleiben in Zone «neighbour», Config unverändert, `prepare` mit gleicher Config entfernt sie).

**Warum:** Prüfung 4.9: Widersprüche zwischen Doku und Realität kosten Glaubwürdigkeit bei der Bewertung.

**Geänderte Dateien und Funktionen:** siehe oben; kein Produktivcode.

**Wie getestet:** Tests grün; Diff gelesen; Notebooks weiter ohne Outputs.

**Auswirkung auf Daten/Ergebnisse:** Keine.

**Offene Fragen an die Gruppe:** Die verbleibenden «Pending»-/«Proposed»-Einträge, siehe Entscheidungsvorlage.

## Phase E (04.12.) – Vorlagen für die Gruppe

**Datum · Branch · PR-Link:** 2026-12-04 · `matteo/Data-Analytics-Aviation` · PR folgt am Ende des Auftrags

**Was wurde geändert:** Fünf neue deutsche Dateien in `presentation/`: `GRUPPENENTSCHEIDE_2026-12.md` (7 offene Entscheide mit Optionen, Zahlen, Empfehlung, leerem Entscheidfeld; Zahlen für den Split #61 und den Spearman-Tag mit Skripten ausserhalb des Repos gerechnet), `INTERPRETATION_ENTWURF.md` (Fakten, zulässige Aussage, Fallstricke und Formulierungsvorschlag pro Platzhalterzelle, Antwort auf die Forschungsfrage), `KI_REFLEXION_VORLAGE.md` (Fakten aus dem Log, 8 dokumentierte Fehlschläge, Leitfragen mit leeren Feldern für Kevin, Matteo, Robin), `SCHLUSSFOLIEN_GLIEDERUNG.md` (Folie für Folie plus Anhang «Wie wir die Punkte erreicht haben» mit Snippets), `VIDEO_SKRIPT_ENTWURF.md` (3 × 5 Minuten, Stichworte, Aufnahme-Checkliste).

**Warum:** Gruppenentscheide und Interpretation dürfen nicht von mir getroffen werden (Pflicht 7, KI-Reflexion muss ehrlich sein); die Vorlagen sparen der Gruppe Zeit.

**Geänderte Dateien und Funktionen:** nur die fünf Dateien; kein Code, keine Notebooks.

**Wie getestet:** Zahlen gegen `outputs/tables/` und `docs/RESULTS_PRELIMINARY.md` geprüft; einige Ungenauigkeiten im ersten Entwurf korrigiert; Snippets S2, S4, S5, S7, S10 gegen den Code geprüft. Tests grün (134).

**Auswirkung auf Daten/Ergebnisse:** Keine.

**Offene Fragen an die Gruppe:** Alle Entscheide in `GRUPPENENTSCHEIDE_2026-12.md`; Namen und Rollen für Folien und Video.

## Phase F (04.12.) – Abschluss

**Datum · Branch · PR-Link:** 2026-12-04 · `matteo/Data-Analytics-Aviation` · PR zu `main` (Link in der Statusübersicht)

**Was wurde geändert:** `docs/EVIDENCE_MATRIX.md` neu geschrieben (pro Punkt Datei, Notebook-Zelle und Grafik; neue Belege: Übersichtsgrafik, Karten-PNGs, HTML-Berichte, KI-Log mit Personen; Gruppenarbeit als offen markiert, `docs/AI_REFLECTION.md` als «noch zu schreiben»); `src/check_evidence.py` prüft alle Pfade der Matrix auf Existenz (`--generated` verlangt auch Dateien unter `outputs/` und `data/`); `tests/test_check_evidence.py`; `docs/ROADMAP_5.5.md` (Abschnitt 3 mit 4.12., Kriterien, Schritte 11–13) und `CLAUDE.md` nachgeführt.

**Warum:** Die Matrix war die einzige Stelle mit einem Verweis auf eine fehlende Datei und ohne Zellenangaben; die Prüfung verhindert, dass sie wieder veraltet.

**Geänderte Dateien und Funktionen:** `src/check_evidence.py` (`paths_in_matrix`, `check`, `main`), Doku.

**Wie getestet:** `python src/check_evidence.py --generated` (nur `docs/AI_REFLECTION.md` offen, erwartet); 138 Tests grün; Zellennummern gegen die Notebook-JSON verglichen. Das Skript prüft Dateien, nicht Zellennummern.

**Auswirkung auf Daten/Ergebnisse:** Keine.

**Offene Fragen an die Gruppe:** Siehe `presentation/GRUPPENENTSCHEIDE_2026-12.md`.

## Nachtrag Phase F (04.12.) – Befund aus dem Code-Review

**Was wurde geändert:** Der `code-reviewer` fand, dass `data/raw/schedules/*.plist` im Export-Paket den privaten Home-Ordner des Sammel-Macs enthalten (nicht in Git, aber im Moodle-Zip). `src/export_data.py`: `redact_schedules` ersetzt ihn in den Kopien durch `<collector-home>`, `find_leaks` sucht vor dem Archiv in allen Textdateien nach privaten Pfaden und Datenbank-Zugangsdaten und bricht bei einem Treffer ab; Test in `tests/test_export_package.py`; Vermerk in `docs/PUBLISHING_CHECK.md`.

**Wie getestet:** 139 Tests grün; Scan über Quellcode, Doku, Notebooks, Berichtsversion und Tabellen ohne Treffer. Den kompletten Export habe ich danach nicht neu gebaut.

**Auswirkung auf Daten/Ergebnisse:** Keine. Weitere Review-Punkte (kein Filter für `docs/`, kein Aktualitätscheck des Berichts, `--strict` für `build_report.py`) sind in der Statusübersicht notiert, nicht umgesetzt.

## Nachtrag (09.12.) – KI-Log: Einträge von Kevin und zur Konzeptpräsentation v3

**Datum · Branch · PR-Link:** 2026-12-09, committet am 2026-12-29 · `matteo/Data-Analytics-Aviation`

**Was wurde geändert:** `docs/AI_USAGE_LOG.csv`: Kevins 7 Einträge aus `AI_USAGE_LOG_Kevin_Konzeptpraesentation.csv` (iCloud, Final Project/KI-log) unverändert übernommen und nach Datum einsortiert (5 × 16.11., 2 × 4.12.), dazu 2 neue Einträge vom 09.12. (Review der Konzeptpräsentation v2_2, Version v3 und dieser Log-Nachtrag). Status-Zeilen zu Pflicht 8 in `docs/EVIDENCE_MATRIX.md`, `docs/FINAL_CHECKLIST.md` und `docs/ROADMAP_5.5.md` nachgeführt: offen sind noch Robins Einträge und die Reflexion.

**Warum:** Pflicht 8 verlangt die KI-Dokumentation aller Gruppenmitglieder; Kevins Einträge lagen nur in iCloud.

**Geänderte Dateien und Funktionen:** `docs/AI_USAGE_LOG.csv`, `docs/EVIDENCE_MATRIX.md`, `docs/FINAL_CHECKLIST.md`, `docs/ROADMAP_5.5.md`, dieses Changelog. Kein Code geändert.

**Wie getestet:** CSV neu eingelesen: 48 Einträge, alle mit 11 Spalten, Datum im Format JJJJ-MM-TT und aufsteigend sortiert; Diff zeigt nur die 9 neuen Zeilen. `tests/test_docs_integrity.py` konnte nicht laufen (Ordner `tests/` nicht freigegeben). Neu sind die Person «Kevin» und der Werkzeugname «Claude (Opus 5.5)» – falls der Test nur bekannte Namen zulässt, dort ergänzen. Nachtrag 29.12.: Test gelaufen, «Claude (» als erlaubter Werkzeugname in `tests/test_docs_integrity.py` ergänzt, danach grün.

**Auswirkung auf Daten/Ergebnisse:** Keine.

## Gruppenentscheide umgesetzt (29.12.)

**Datum · Branch · PR-Link:** 2026-12-29 · `matteo/Data-Analytics-Aviation` · Pull Request auf `main` (noch nicht gemergt)

**Was wurde geändert:** (A) Hauptsplit neu: Training Fenster 1, Test Fenster 2 (`split_by_window`, Name `later_window`); nur Fenster 1 als Sensitivität. (B) Spearman für alle 17 Tage mit Holm-Korrektur (`src/correlations.py`). (C) `LICENSE` (MIT, nur Code), Entscheide in `docs/DECISIONS.md`, Doku nachgeführt. (D) Eine Zonenpalette, km/h auf den Achsen, englische Kategorien in den Grafiken. (E) HTML-Bericht mit Startseite, Inhaltsverzeichnis, eingeklapptem Code und eingeklappten langen Tabellen (`src/report_html.py`). `aircraft_profiles.png` wird nicht mehr exportiert.

**Warum:** Entscheide vom 29.12. (Matteo mit Vollmacht für die Gruppe); der Bericht war unübersichtlich.

**Geänderte Dateien und Funktionen:** `src/model_comparison.py`, `src/correlations.py`, `src/report_html.py`, `src/build_report.py`, `src/export_data.py`, `src/plot_style.py`, Notebooks 01–04, Tests, Doku, `presentation/`.

**Wie getestet:** 153 Tests grün; alle Notebooks neu gelaufen ohne stderr; Tabellen vorher/nachher verglichen (geändert: Modell- und Spearman-Tabellen, sonst gleich); `check_evidence.py --generated` ok; Screenshots der Berichtsseiten (headless Chrome).

**Auswirkung auf Daten/Ergebnisse:** Hauptresultat Modell D RMSE 70.0 km/h (vorher 69.5), C → D −12.3 km/h. Keine Schwellen, kein Puffer, keine Filter geändert.

**Offene Punkte:** CartoDB-Kacheln verlangen neu einen API-Key, darum unverändert OpenStreetMap; beim Öffnen der interaktiven Karten per Doppelklick kann «Access blocked» erscheinen (erledigt, siehe nächsten Eintrag). Interpretation, KI-Reflexion, Folien und Video bleiben Gruppenarbeit.

## Karten auf swisstopo (#73)

**Datum · Branch · PR-Link:** 2026-12-29 · `matteo/Data-Analytics-Aviation` · PR #72 (noch nicht gemergt)

**Was wurde geändert:** Beide Karten in Notebook 01 nutzen die graue Landeskarte von swisstopo (`MAP_TILES`, `MAP_ATTRIBUTION` in `src/plot_style.py`), zoomen auf den Datenausschnitt (Viertel-Zoomstufen) und zeigen die Legende unten rechts. `ground_vs_airspeed_altitude.png` hat die Achse in km/h. Moodle-Limit in `CLAUDE.md` und `docs/FINAL_CHECKLIST.md` als geklärt eingetragen (100 MB pro Datei, mehrere Dateien möglich; keine Mail nötig).

**Warum:** OpenStreetMap sperrt Kachelaufrufe ohne Referer («Access blocked» beim Öffnen als Datei). Damit ist der offene Punkt zu den Karten geschlossen.

**Geänderte Dateien und Funktionen:** `notebooks/01_data_and_eda.ipynb`, `src/plot_style.py`, `tests/test_plot_style.py`, `docs/METADATA.md`, Doku.

**Wie getestet:** 156 Tests grün; `build_report.py --only 01` ohne stderr; beide Karten und Bericht 01 als `file://` in headless Chrome geprüft; keine Aufrufe von `openstreetmap.org` in den Dateien.

**Auswirkung auf Daten/Ergebnisse:** Keine. Daten und Zellennummern unverändert.

**Offene Punkte:** Die Tabelle unter der Grafik zeigt die Mediane weiterhin in m/s. Doppelklick-Test im eigenen Browser steht aus.

## Moodle-Export in zwei ZIPs

**Datum · Branch · PR-Link:** 2026-12-29 · `matteo/Data-Analytics-Aviation` · Pull Request auf `main` (noch nicht gemergt)

**Was wurde geändert:** `src/export_data.py` schreibt `materials_group_36.zip` und `materials_group_36_part_2.zip` (nur die Flugzeug-CSV und `README_PART_2.md`) mit gleichen Pfaden, je eine `.sha256`-Datei, `package_contents.json` mit Feld `archive`, Grössenprüfung (Warnung ab 95 MB, Fehler über 100 MB). Die Exportordner enthalten jetzt `package/` neben den ZIPs.

**Warum:** Moodle nimmt höchstens 100 MB pro Datei, die Vorgabe verlangt alle Daten.

**Geänderte Dateien und Funktionen:** `src/export_data.py` (`pinned_metadata`, `part_2_readme`, `write_archives`, `check_sizes`), `tests/test_export_package.py`, `docs/SHARING.md`, `docs/COLLABORATION.md`, `README.md`, Status-Dokumente.

**Wie getestet:** 160 Tests grün. Testbau in einen temporären Ordner: 89.5 und 20.7 MB; beide ZIPs entpackt, alle Prüfsummen stimmen, `prepare.py` ergibt 235'450 Beobachtungen wie im Repo. Mit nur Teil 1 bricht `prepare.py` mit klarer Meldung ab, Notebooks 01–03 laufen (04 braucht PostgreSQL, nicht geprüft). Entpacken unter Windows nicht geprüft.

**Auswirkung auf Daten/Ergebnisse:** Keine.

**Offene Punkte:** Finales Paket nach der Interpretation.

## EDA-Ergänzung: Kategorien auf vergleichbarer Höhe, Massstabsbalken (#16, #17)

**Datum · Branch · PR-Link:** 2026-12-29 · `matteo/Data-Analytics-Aviation` · Pull Request auf `main` (noch nicht gemergt)

**Was wurde geändert:** Notebook 01, Zelle 29: Boxplots der Geschwindigkeit nach Flugzeugkategorie in den Höhenbändern 1000–3000 m und 9000–11000 m (ein Median pro Flugzeug und Band, Gruppen unter 20 Flugzeugen nicht gezeichnet, aber genannt) und eine Tabelle nach Kategorie und Flugphase mit Anzahl Flugzeuge. Beide Karten (Zellen 14 und 32) haben einen Massstabsbalken.

**Warum:** Offene Punkte aus #16 und #17. Rein beschreibend, keine neue Methodik, keine Interpretation.

**Geänderte Dateien und Funktionen:** `src/category_speed.py` (`aircraft_medians`, `summarise`), `tests/test_category_speed.py`, `tests/test_plot_style.py`, `notebooks/01_data_and_eda.ipynb`, `README.md`, `docs/EVIDENCE_MATRIX.md`, `CLAUDE.md`.

**Wie getestet:** 164 Tests grün; `build_report.py --only 01` ohne stderr; Grafik und beide Karten-PNGs angeschaut.

**Auswirkung auf Daten/Ergebnisse:** Keine an bestehenden Resultaten; neu `category_speed_by_band.png`, `category_speed_by_band.csv`, `category_speed_by_band_phase.csv`. Zellennummern unverändert.

**Offene Punkte:** In der Tabelle hat die Flugphase «unknown» (keine Steigrate) bei 9000–11000 m teils Mediane nahe 0 km/h (z. B. Kurzstrecke, 28 Flugzeuge: 5.6 km/h). Das sind vermutlich fehlerhafte Meldungen. Schwellen und Daten sind nicht geändert; die Gruppe entscheidet, ob das als Limitation genannt wird.
