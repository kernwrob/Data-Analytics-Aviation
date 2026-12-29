# Roadmap zur Note 5.5–6

**Nachtrag 29. Dezember 2026:** Gruppenentscheide gefällt (`docs/DECISIONS.md`): Split Fenster 1 → Fenster 2, Spearman über alle Tage, Forschungsfrage unverändert, alle «Proposed» bestätigt, Lizenz MIT, Folien und Video auf Englisch.

Stand: 11. November 2026, aktualisiert am 12. November 2026 nach dem Projekt-Review (`docs/REVIEW_2026-11-12.md`), **zuletzt am 4. Dezember 2026** nach der Abgabevorbereitung (Abschnitt 3, Phasen A–F; Abschnitt 7, Schritte 11–13), davor am 3. Dezember nach dem Sammelende und dem Neu-Rechnen mit beiden Fenstern (Abschnitt 7, Schritte 1–6; vorläufige Zahlen in `docs/RESULTS_PRELIMINARY.md`). Branch `matteo/Data-Analytics-Aviation`. Erstellt nach einer Durchsicht von Code, Notebooks, Tests und Doku gegen das Bewertungsraster in `docs/COURSE_EVALUATION.md`. Eine Note lässt sich nicht garantieren; diese Liste zeigt, wo die Punkte liegen und was dafür noch fehlt.

## 1. Wo die Punkte liegen

Schlussprojekt: **max. 22 Punkte** = 9 Pflicht + 6 Bonus + 7 Video. Wie Punkte in Noten umgerechnet werden, steht im Auszug nicht. Für eine 5.5–6 sollte das Ziel sein: **alle 9 Pflichtpunkte, mindestens 5 der 6 Bonuspunkte und 6–7 Punkte beim Video.** Jeder fehlende Pflichtpunkt kostet mehr als ein Bonuspunkt bringt.

Die Konzeptpräsentation (15.12., 10 Min., 8 Kriterien) ist separat bewertet. Ob und wie stark sie in die Note eingeht, ist im Auszug nicht angegeben.

## 2. Stand pro Kriterium

Legende: ✅ steht · 🟡 Code steht, Ergebnis fehlt oder ist vorläufig · ❌ fehlt. Alle Ergebnisse sind **vorläufig**: Stand 28.11. nur Fenster 1, **seit 3.12. mit beiden Fenstern neu gerechnet** (`docs/RESULTS_PRELIMINARY.md`); die Interpretation fehlt noch (Abschnitt 7).

### Pflicht (9 Punkte)

| # | Kriterium | Stand | Beleg im Repo | Was noch fehlt |
|---|---|---|---|---|
| 1 | Eigene Datensammlung per API | ✅ | `src/collect.py`, Pilot 1.10., Mac-/Windows-Skripte. **Zwei Sammelfenster** auf dem alten MacBook: Fenster 1 12.11. 18:30 bis 26.11. 18:30 UTC (Ausschnitt am ersten Abend vergrössert, #47, #52), davon 23.11. 08:00 bis 26.11. 18:30 UTC wegen DarkWake nach Stromausfall ausgeschlossen; Fenster 2 28.11. 15:00 bis 2.12. 15:00 UTC. **CC-13 erledigt (28.11.):** Ausschluss mit Audit in `prepare.py`, Abdeckung pro Fenster (`presentation_figures.py`), Lessons learned in `COLLECTION.md`, Entscheid «proposed» in `DECISIONS.md` | **Sammlung abgeschlossen (3.12.):** Fenster 2 1'152 von 1'152 Slots (100 %), Fenster 1 nach Ausschluss 3'032 von 3'042 Slots (99.7 %); beide Fenster zusammen 4'184 von 4'194 (99.76 %, `docs/COLLECTION_LOG.md`). Offen: Einfrieren und Gruppenordner (#15), Entscheid der Gruppe zu den zwei Fenstern und dem Ausschluss |
| 2 | Integration ≥ 2 Quellen, dokumentiert | ✅ | OpenSky + OurAirports (räumlich), Flugzeug-Metadaten über Typecode (CC-7, Join 88.8 %), Wind (Zeit/Ort/Höhe, Match 100 %); Bereinigung mit Audit pro Stufe (CC-10), Ausschluss alter Ausschnitt und Schlafphase mit Audit (CC-13) | Audits auf beiden Fenstern gerechnet (3.12., `collection_window_audit`); **Übersichtsgrafik «Quelle → Schlüssel → Join → Zeilen verloren/gewonnen»** (4.12., `outputs/figures/integration_overview.png`); Schwellen und Puffer durch die Gruppe bestätigen |
| 3 | SQLite + SQL aus Python | ✅ | `prepare.py`, Views `observations_enriched`, `observations_with_wind`, SQL-Aggregationen in Notebook 01 | – |
| 4 | Reiche EDA (Tabellen + Grafiken) | ✅ | Notebook 01 läuft auf den echten Daten (28.11.): Qualität, Abdeckung, Verteilungen, Höhe×Speed, Höhenbänder, Flugphase pro Zone, Ausschlüsse pro Grund, Karte, Wind und Kategorie | Notebook 01 auf beiden Fenstern gelaufen (3.12.); Grafiken abgabereif (englisch, Quellenzeile, Karten zusätzlich als PNG, 4.12.); Texte zu den Grafiken durch die Gruppe (#16, #48; Entwurf `presentation/INTERPRETATION_ENTWURF.md`) |
| 5 | Regression mit Frage über Standard-Vorhersage hinaus | 🟡 | OLS Höhe × Zone mit clustered SE (CC-8), Flughafen- und Kategorie-Variante, Modellkette 0/A–D/RF in km/h (CC-9), Sensitivität der Schwellen und des Puffers (CC-12); auf beiden Fenstern gelaufen | Mit beiden Fenstern neu gerechnet (3.12.). Split am 29.12. entschieden (Training Fenster 1, Test Fenster 2, #61). Offen: Interpretation |
| 6 | Evaluation mit Gütemassen | ✅ | MAE, RMSE, R² pro Split und Zone, Baseline, Bootstrap-KI über Flugzeuge, Leakage-Demo; auf beiden Fenstern gelaufen (3.12.) | – |
| 7 | Korrekte Interpretation | ❌ | Platzhalter in den Notebooks; Zahlen und als DRAFT markierte Beschreibungen in `docs/RESULTS_PRELIMINARY.md` | Interpretation durch die Gruppe (#23; Zahlen mit beiden Fenstern liegen vor): negative Interaktion unter 3'000 m, Abhängigkeit vom Puffer, Wind als grösster Gewinn, Leakage-Demo ohne Effekt; Notebooks als Bericht (#48), Walkthrough (#49) |
| 8 | KI-Dokumentation inkl. Vor-/Nachteile | 🟡 | `docs/AI_USAGE_LOG.csv` (inkl. was nicht funktioniert hat), `docs/CHANGELOG_MATTEO.md`, laufend bis 28.11. | Log hat seit 4.12. die Spalte `person` und einheitliche Werkzeugnamen (Test `tests/test_docs_integrity.py`). Offen: Einträge von Robin (Kevins Einträge zur Konzeptpräsentation sind seit 9.12. drin); `docs/AI_REFLECTION.md` in eigenen Worten (#26; Fakten und Leitfragen in `presentation/KI_REFLEXION_VORLAGE.md`) |
| 9 | Material auf Moodle | 🟡 | `src/export_data.py` (datierter, geprüfter Export, friert seit CC-13 alle Zeitpläne ein); Export vom 3.12. erstellt (`exports/aircraft-data-20261203T215757080231Z.zip`) | Berichtsversion mit Outputs und HTML (`src/build_report.py`) und Paketbau mit Notebooks, Grafiken, Tabellen und `REPRODUCE.md` stehen (4.12., Testpaket 113 MB). Moodle-Limit geklärt (29.12.: 100 MB pro Datei), Export schreibt zwei ZIPs, keine Mail an Herrn Gellrich nötig. Offen: finales Paket nach Interpretation, Probelauf durch Nicht-Autor (#25, #29) |

### Bonus (6 Punkte)

| # | Kriterium | Stand | Was noch fehlt |
|---|---|---|---|
| 1 | Kreativität | ✅ | Zerlegung der Grundgeschwindigkeit in Flugzeug + Wind (Modell D bringt den grössten Gewinn), eigene Typecode-Kategorien (CC-7), Leakage-Demo (CC-9), Sensitivität der Schwellen und des Puffers (CC-12), Tagesprofile im k-Means (CC-11). Muss im Video sichtbar erklärt werden. |
| 2 | PostgreSQL o. ä. (kein SQLite) mit Joins/Aggregationen | ✅ | Umgesetzt (CC-3 ✅: `src/postgres_mirror.py`, Notebook 04, Zeilenzahlen SQLite = PostgreSQL am 3.12.). **Bestätigt:** Herr Gellrich hat per Mail bis 28.11. geschrieben, dass der Mirror zusätzlich zu SQLite als Bonus zählt (Entscheid in `docs/DECISIONS.md`, Mail-Datum von Matteo nachzutragen; #10). |
| 3 | Geografische Daten visualisiert | ✅ | Folium-Karte und Windkarte (CC-2 ✅). Optional: Residuen-Karte (#17). |
| 4 | Chi², ANOVA oder Korrelation mit p-Wert | ✅ | Spearman steht. Seit 28.11. (CC-4 ✅): Kruskal-Wallis über Zonen innerhalb von Höhenbändern (Holm, ε²) und Chi² Kategorie × Zone (Cramér's V), je eine Zeile pro Flugzeug. |
| 5 | k-Means zusätzlich | ✅ | Seit 28.11. (CC-11 ✅): standardisierte Merkmale auf Punktebene (Höhe, Speed, vertical_rate) und Profile pro Flugzeug und Tag (5 Merkmale), k = 2–6 mit Inertia und Silhouette, Kreuztabellen mit Kategorie, Zone und Flugphase. Interpretation durch die Gruppe offen. |
| 6 | Öffentliches GitHub-Repo | 🟡 | Repo ist öffentlich; Publishing-Check ✅ (CC-6, `docs/PUBLISHING_CHECK.md`: keine Geheimnisse oder Daten in der Historie), README mit macOS-Setup und «Data sources and terms». Lizenz MIT seit 29.12. (`LICENSE`). Offen: URL auf die Folien (#24, #51); README-Status am 3.12. aktualisiert. |

### Video (7 Punkte)

Länge = 3 Personen × 5 Min. = **15 Minuten**. Alle sprechen, KI-Reflexion ist ein eigenes Kriterium, Code nur zeigen, wenn er etwas erklärt. Das ist reine Vorbereitungsarbeit und kommt bei den Issues dran.

## 3. Bereits umgesetzt

**4. Dezember 2026 (Abgabevorbereitung, Phasen A–F)**

- **A:** KI-Log mit Spalte `person` und einheitlichen Werkzeugnamen, Test dafür; private Sammler-IP aus der Doku entfernt (`<collector-ip>`); `.env.example` nicht gelesen (Zugriff gesperrt), Matteo prüft von Hand.
- **B:** Grafiken abgabereif (`src/plot_style.py`: englische Titel, Achsen, Quellenzeile; Karten als PNG über headless Chrome); neue Übersichtsgrafik der Integration (`src/integration_overview.py`); Notebooks 01–04 neu gelaufen, Tabellen unverändert.
- **C:** Berichtsversion `src/build_report.py` (`outputs/report/`, nicht in Git); Export mit Notebooks, HTML, Grafiken, Tabellen und `REPRODUCE.md` (macOS und Windows); Testpaket 113 MB.
- **D:** Widersprüche in README, COLLABORATION, DECISIONS, FINAL_CHECKLIST und Notebook-Kopfzellen bereinigt; Offline-Test für `rebuild_unbuffered`.
- **E:** fünf Vorlagen für die Gruppe in `presentation/` (Entscheide, Interpretationsentwurf, KI-Reflexion, Schlussfolien, Video-Skript).
- **F:** `docs/EVIDENCE_MATRIX.md` neu mit Notebook-Zellen und Grafiken, Pfadprüfung `src/check_evidence.py` mit Test; Statusübersicht ausserhalb des Repos.
- Tests: 138/138 grün.

**3. Dezember 2026**

- **Sammlung abgeschlossen:** Fenster 2 (28.11.–2.12.) mit 1'152 von 1'152 Slots; beide Fenster zusammen 4'184 von 4'194 gültigen Slots (99.76 %), ca. 14.5 saubere Tage. Sammel-Mac-Job pausiert, alle Rohdaten lokal; `rsync`-Panne beim Manifest dokumentiert (`docs/COLLECTION.md`).
- **Wind für alle 20 Sammeltage** geholt (Match 100 %); `prepare.py` mit beiden Fenstern (235'450 Beobachtungen, 8'747 Flugzeuge, 17 UTC-Daten, Typ-Join 88.8 %), neue Spalte `collection_window` und Audit-Tabelle `collection_window_audit`.
- **PostgreSQL-Mirror** neu gebaut (alle 14 Tabellen gleich wie SQLite); **PostgreSQL-Bonus bestätigt** (Mail Herr Gellrich bis 28.11.).
- **Notebooks 01–04 und Präsentationsgrafiken neu** auf beiden Fenstern, ohne Fehler; **Export** vom 3.12. erstellt; `docs/RESULTS_PRELIMINARY.md` neu mit Abschnitt «Changes vs. window 1 only»; Folien-Werte B1–B15 in `presentation/KONZEPT_OFFENE_PUNKTE.md` bereitgestellt.
- README-Status, `FINAL_CHECKLIST.md` und `EVIDENCE_MATRIX.md` nachgeführt.
- Tests: 116/116 grün.

**28. November 2026**

- **CC-13:** zwei Sammelfenster, Schlafphase 23.11. 08:00 bis 26.11. 18:30 UTC ausgeschlossen (85 Snapshots), Abdeckung pro Fenster; Fenster 1 hat 99.7 % der gültigen Slots.
- **Erster Lauf auf echten Daten** (Fenster 1, 171'566 Beobachtungen, 7'613 Flugzeuge, 12 Tage): Notebooks 01–04 ohne Fehler; Zahlen mit Quellen in `docs/RESULTS_PRELIMINARY.md`.
- **CC-4** (Kruskal-Wallis pro Höhenband, Chi² Kategorie × Zone), **CC-11** (k-Means auf Punkten und Tagesprofilen), **CC-12** (Sensitivität Schwellen und Puffer), **CC-5** (Mac-Setup, Lockfile mit Markern), **CC-6** (Publishing-Check).
- Tests: 114/114 grün.

**12. November 2026**

- **Hauptsammlung gestartet** auf dem alten MacBook (macOS Monterey 12.7.6): 12.11. 19:30 bis 26.11. 19:30, alle 5 Minuten, 14 Tage (#47). Erster Check: 9 Snapshots, 0 Fehler.
- **Kartenausschnitt vergrössert** auf 45.6–48.2 °N, 5.2–10.6 °E. Vorher lag Genf 24 km vom Westrand, vom Ring 30–60 km um Genf waren nur 68 % abgedeckt (#52, `DECISIONS.md`).
- **Projekt-Review** gegen das Bewertungsraster (`docs/REVIEW_2026-11-12.md`), alle Punkte als Issues bzw. Kommentare erfasst (#47–#52).
- CC-2 (EDA Wind und Typ) und CC-3 (PostgreSQL) am 11.11. erledigt.

**11. November 2026**


- **Winddaten als dritte Quelle** (`src/weather.py`, `docs/WEATHER.md`): stündlicher Modellwind auf 11 Druckstufen, Rohdaten mit Manifest, zeilenerhaltender Join, Rückenwind/Seitenwind/geschätzte Fluggeschwindigkeit. Erster echter Test: 124/124 Beobachtungen gematcht, Jetstream ~53 m/s auf 9–11 km.
- **Vertikale Interpolation** statt nächster Stufe: Anteil mit >500 m Höhenabstand von 22 % auf 3 % gesenkt; 150 hPa ergänzt den Rest nach einem erneuten `fetch`.
- **Modell D** in `src/model_comparison.py` (Raum + Kategorie + Wind) mit Prüfung gegen Ziel-Leakage (`airspeed_est_ms` ist aus der Zielvariable berechnet und darf nie Feature sein).
- **Mac-Sammler** und Setup für das MacBook.
- `.DS_Store` in `.gitignore` aufgenommen.
- Tests: 31/31 grün.

Was ich am bestehenden Code geprüft und **für gut befunden** habe: Leakage-Schutz in den Modellen, Mindestgrenze von 7 Tagen vor jeder Evaluation, getrennte Splits (spätere Tage / andere Flugzeuge), skaliertes k-Means mit Silhouette, Spearman mit einer Beobachtung pro Flugzeug, Audits bei jedem Join, Checksummen und Export. Das ist methodisch deutlich sauberer als die 5.5er-Referenzarbeit.

## 4. Grösste Risiken

1. **Ausfall des Sammel-Macs.** Jeder Tag ohne Snapshots fehlt für immer. Täglicher Status-Check, Lücken mit Grund notieren (#4).
2. **Flugzeugkategorie ist zu grob.** Die heutige Zuordnung über die ICAO-Beschreibung macht aus A320, B777 und Citation dieselbe Kategorie, die ADS-B-Kategorie ist fast immer 0. Mario hat die Kategorie ausdrücklich verlangt → CC-7 jetzt.
3. **Metadaten-Datei fehlt auf dem Mac** und ist vom November 2024; Abdeckung im Pilot nur ~67 %. → CC-7 lädt sie neu und dokumentiert die Version.
4. **Die Forschungsfrage wird noch nicht direkt getestet** (kein Interaktionstest near/far, kein Flughafenvergleich). → CC-8 vor dem 19.11.
5. **Interpretation unter Zeitdruck.** Sammlung bis 26.11., Analyse bis 30.11. Interpretation als feste Phase in KW 48 (#23), Notebooks parallel als Bericht schreiben (#48).
6. ✅ **erledigt (Mail bis 28.11.):** ~~PostgreSQL-Bonus unsicher, bis Mario antwortet (#10)~~. Mario hat bestätigt, dass der Mirror zusätzlich zu SQLite zählt.
7. **Hypothese 1 hängt am Puffer um die Nachbarflughäfen** (CC-12, vorläufig): mit Puffer ist die Interaktion unter 3'000 m negativ (Folie 11 erwartete positiv), ohne Puffer etwa 0. Das muss in der Interpretation und im Video offen gezeigt werden.
8. ✅ **erledigt 29.12.:** ~~Split «spätere Tage»~~: Training Fenster 1, Test Fenster 2; Vergleich nur Fenster 1 als Sensitivität.

## 5. Aufträge für Claude Code

So verwenden: in VS Code Claude Code öffnen, den Auftrag als Prompt einfügen. **Immer nur einer gleichzeitig, und nicht parallel zu einer Cowork-Session an denselben Dateien arbeiten.** **Reihenfolge ab 12.11.:** CC-7 jetzt → CC-10 → CC-8 und CC-9 bis 19.11. → CC-1, CC-4, CC-11 bis 26.11. → CC-12 → CC-5 und CC-6 im Dezember. Jeder Auftrag endet mit grünen Tests, Eintrag in `docs/CHANGELOG_MATTEO.md` und `docs/AI_USAGE_LOG.csv` und einem Commit auf `matteo/Data-Analytics-Aviation` (kein Push ohne dein OK).

Die Notebooks verweigern Modelle bei weniger als 7 Sammeltagen. Bis dahin Notebook-Änderungen nur so weit testen, wie es mit dem Pilot geht, und die Sperre **nicht** entfernen.

### CC-1 · Wind und Kategorie in die Modellkette (Notebook 02) — passt zu #18 · ✅ mit CC-9 erledigt 17.11. (Wind-Join per SQL in Notebook 02, Modell D, RMSE-Grafik pro Modell × Zone × Split)

> Lies `docs/ROADMAP_5.5.md` (Abschnitt CC-1), `docs/WEATHER.md` und `src/model_comparison.py`. Erweitere die letzte Code-Zelle von `notebooks/02_models.ipynb`: Lade zusätzlich `SELECT icao24, time_position, tailwind_ms, crosswind_ms FROM observation_wind` (nur wenn die Tabelle existiert) und hänge die Spalten mit einem `one_to_one`-Merge auf `(icao24, time_position)` an dieselben Train/Test-Frames wie die Kategorie, mit denselben Zeilen-Asserts. `compare_models` erkennt die Windspalten selbst und rechnet dann Modell D. Ergänze eine Markdown-Zelle, die A→B→C→D als Frage formuliert: «Wie viel erklären Raum, Flugzeugtyp und Wind jeweils zusätzlich?» Füge eine Grafik hinzu: RMSE pro Modell und Zone (near/far) für beide Splits. Verwende **nie** `airspeed_est_ms` als Feature. Teste die Zelle mit einem kleinen synthetischen Datensatz über 8 Tage in einem neuen Unit-Test, nicht mit echten Daten.

### CC-2 · EDA um Wind und Kategorie erweitern (Notebook 01) — passt zu #16, #17 · ✅ erledigt 11.11.

> Erweitere `notebooks/01_data_and_eda.ipynb` um einen Abschnitt «Wind und Flugzeugtyp», der `observations_with_wind` und `observations_enriched` per SQL liest: (1) Tabelle Windgeschwindigkeit und Rückenwind nach Höhenband und Zone; (2) Grafik Grundgeschwindigkeit vs. geschätzte Fluggeschwindigkeit (`airspeed_est_ms`) über der Höhe, nur beschreibend; (3) Verteilung des Rückenwinds nach Flugrichtung (Ost vs. West, aus `true_track`); (4) Anteil Beobachtungen pro Flugzeugkategorie und Zone inkl. `unknown/other`; (5) Folium-Karte: Windpfeile des Rasters für eine gewählte Stunde über die Beobachtungen gelegt. Jede Grafik mit Achsen in Einheiten, Titel und Legende, gespeichert unter `outputs/figures/`. Füge nach jedem Block eine Markdown-Zelle mit Interpretations-Platzhalter für die Gruppe ein. Die Wind-Audit-Tabelle (`weather_integration_audit`) gehört in den Datenqualitätsteil.

### CC-3 · PostgreSQL-Bonus — passt zu #22 · ✅ erledigt 11.11.

> Ziel: Bonuskriterium «PostgreSQL mit Joins und Aggregationen aus Python», zusätzlich zu SQLite (SQLite bleibt Pflicht). Installiere lokal PostgreSQL (`brew install postgresql@16`, `brew services start postgresql@16`). Erstelle `src/postgres_mirror.py`: liest die Tabellen aus `data/processed/aircraft.sqlite` und schreibt sie mit expliziten Typen, Primärschlüsseln (`observations(icao24,time_position)`, `airports(ident)`, `aircraft_metadata(icao24)`, `observation_wind(icao24,time_position)`) und Fremdschlüsseln (`observations.airport_ident → airports.ident`, `observation_wind → observations`) in eine Datenbank `aviation`. Verbindung über die Umgebungsvariable `DATABASE_URL`, nie Passwörter im Code. Füge `psycopg[binary]` und `sqlalchemy` zu `requirements.txt` hinzu. Neues Notebook `notebooks/04_postgresql.ipynb` mit mindestens drei SQL-Abfragen aus Python: Join Beobachtungen–Flughäfen–Wind, Aggregation nach Zone und Höhenband, Fensterfunktion (z. B. Rang der schnellsten Flugzeuge pro Flughafen). Zeige, dass die Zeilenzahlen mit SQLite übereinstimmen. Dokumentiere Installation und Start in `docs/POSTGRESQL.md`. Tests: Typ- und Schlüssel-Mapping offline testen, ohne laufenden Server.

### CC-4 · Statistische Tests robuster machen (Notebook 03) — passt zu #20 · ✅ erledigt 28.11. (`src/group_tests.py`, Abschnitt in Notebook 03, auf Fenster 1 gelaufen, Zahlen in `docs/RESULTS_PRELIMINARY.md`)

> Ergänze `notebooks/03_statistics_and_clusters.ipynb` um (1) Kruskal-Wallis-Test der Grundgeschwindigkeit über near/middle/far **innerhalb** jedes Höhenbands mit genügend Daten (eine Beobachtung pro Flugzeug und Band, Mindestgrösse pro Gruppe 20), mit H-Statistik, p-Wert, n pro Gruppe und Effektgrösse (epsilon²); (2) Chi²-Unabhängigkeitstest Flugzeugkategorie × Zone (eine Zeile pro Flugzeug, Kategorien mit erwarteter Häufigkeit < 5 zusammenfassen), mit Cramér's V. Beide Tests mit Annahmen und Hinweis auf multiples Testen (Holm-Korrektur über die Höhenbänder). Keine Tests zwischen Variablen, die aus derselben Grösse abgeleitet sind (z. B. Speed-Bins vs. Speed-Cluster). Ergebnisse als CSV in `outputs/tables/`.

### CC-5 · Mac-Reproduzierbarkeit — passt zu #25 · ✅ erledigt 28.11. (README «Local setup (macOS)», Lockfile mit Umgebungsmarkern, mit frischer venv auf macOS geprüft; Windows-Gegenprobe offen)

> Die README beschreibt nur Windows. Ergänze einen Abschnitt «Local setup (macOS)» mit `python3.13 -m venv .venv`, Installation aus `requirements-lock.txt` mit `pywinpty` ausgeschlossen (siehe Phase 0 in `docs/CHANGELOG_MATTEO.md`) und den Befehlen `src/weather.py fetch` und `src/prepare.py`. Kläre die offene Frage aus Phase 0: plattformabhängige Pakete (`pywinpty`, `appnope`, `pexpect`, `ptyprocess`) mit Umgebungsmarkern ins Lockfile aufnehmen, sodass dieselbe Datei auf Windows und macOS installiert. Prüfe mit einer frischen venv.

### CC-6 · Publishing-Check — passt zu #24, #51 · ✅ erledigt 28.11. (`docs/PUBLISHING_CHECK.md`: keine Zugangsdaten oder Daten in der Historie; E-Mail-Adressen in Commits und private IP des Sammlers gemeldet; Lizenz MIT vorgeschlagen, Entscheid offen; README «Data sources and terms»)

> Das Repo ist bereits öffentlich. Prüfe es deshalb sofort: Suche in der gesamten Git-Historie nach Zugangsdaten, Tokens, E-Mail-Adressen und privaten Pfaden (`git log -p`, z. B. mit `gitleaks`, falls installiert) und liste Funde auf, ohne die Historie umzuschreiben. Prüfe, dass `data/`, `outputs/`, `exports/` und `.DS_Store` ignoriert werden und keine solche Datei in der Historie liegt. Schlage eine Lizenz und einen kurzen Abschnitt «Data sources and terms» für die README vor (OpenSky, OurAirports, Open-Meteo CC BY 4.0). Ergebnis als Bericht `docs/PUBLISHING_CHECK.md`.

### CC-7 · Flugzeugkategorie über Typecode + Filter alter Ausschnitt — passt zu #12, #52 · ✅ erledigt 12.11. (84e3547)

> Ausführlicher Auftrag: `Prompt/Claude_Code_Prompt_CC-7_Kategorie.md` (ausserhalb des Repos). Kurz: aktuelle OpenSky-Metadaten laden und als neue gepinnte Version dokumentieren; eigene Tabelle `data/reference/typecode_category.csv` mit den Kategorien Kurzstrecke, Regionaljet, Langstrecke, Turboprop, Business-Jet, Sonstige, Unbekannt; Reihenfolge Typecode → ICAO-Beschreibung → Unbekannt; ADS-B-Kategorie nur als Kreuzcheck; nicht gemappte Typecodes mit Anzahl; in `prepare.py` Snapshots mit altem Kartenausschnitt ausschliessen und im Audit zählen. Schema vor dem Blick auf Resultate in `DECISIONS.md` einfrieren.

### CC-8 · Forschungsfrage direkt testen: OLS mit Interaktionen — passt zu #19 · ✅ erledigt 17.11. (Code und Tests; Auswertung nach dem 26.11.) · **28.11.: erstmals auf echten Daten (Fenster 1) gelaufen; 3.12.: neu mit beiden Fenstern, Zahlen vorläufig in `docs/RESULTS_PRELIMINARY.md`**

> In Notebook 03 (oder 02) eine OLS-Regression mit `statsmodels`: `velocity ~ altitude_km + I(altitude_km**2) + C(zone) * altitude_km + C(airport)` mit cluster-robusten Standardfehlern nach `icao24` (`cov_type="cluster"`). Der Koeffizient `altitude_km:C(zone)[T.near]` mit p-Wert beantwortet Teilfrage 1. Zweite Variante mit `C(airport) * altitude_km` für ZRH vs. GVA vs. BSL, dritte mit `C(aircraft_category) * altitude_km`. Koeffiziententabelle und Steigung pro Zone mit 95-%-Konfidenzintervall, in m/s und km/h. `statsmodels` in `requirements.txt` und Lockfile. Test auf synthetischen Daten mit bekannter Interaktion.

### CC-9 · Modellform, Koeffizienten, Leakage-Demo, Fehlergrafik — passt zu #18 · ✅ erledigt 17.11. (Code und Tests; Auswertung nach dem 26.11.) · **28.11.: erstmals auf echten Daten (Fenster 1) gelaufen; 3.12.: neu mit beiden Fenstern, Zahlen vorläufig in `docs/RESULTS_PRELIMINARY.md`**

> In `src/model_comparison.py` und Notebook 02: Modell A nicht-linear (Polynom 2. Grades oder `SplineTransformer`), `latitude`/`longitude` nicht als lineare Features (höchstens im Random Forest). Koeffiziententabelle der linearen Modelle (standardisiert und in Originaleinheiten). Leakage-Demo: dieselben Features einmal mit zufälligem Split (`random_state=42`), klar als «Demonstration, nicht Ergebnis» bezeichnet, gegen Split nach Tag und nach Flugzeug. Ergebnisgrafik: RMSE nach Modell (0, A–D) × Zone × Split, optional Bootstrap-Konfidenzintervall nach Flugzeug. R² nicht zwischen near und far vergleichen. Die 7-Tage-Sperre bleibt.

### CC-10 · Aufbereitung: Höhe, Plausibilität, weitere Flughäfen, Flugphase — passt zu #13 · ✅ erledigt 17.11. (Schwellen und Puffer als Vorschlag in `DECISIONS.md`, Gruppe muss bestätigen)

> In `src/prepare.py`, jede Stufe mit Zeile in `integration_audit`: `altitude_m` aus `geo_altitude`, sonst `baro_altitude`, plus `altitude_source`; Plausibilitätsfilter mit Schwellen in `config.json` (Höhe −300 bis 15'500 m, Speed 0–350 m/s, |vertical_rate| ≤ 40 m/s, fehlende Steigrate nicht filtern); Puffer um weitere Verkehrsflughäfen im Ausschnitt (mindestens LIMC, LIME, EDNY, LSZB, LSZA, LSGS, EDSB; Liste in `config.json`) mit Modus `exclude` oder `own_zone`, ohne die Zuordnung zu ZRH/GVA/BSL zu ändern; Spalte `airport` (ZRH/GVA/BSL); Spalte `flight_phase` (climb/level/descent, Schwelle ±2.5 m/s in `config.json`). EDA-Tabelle «ausgeschlossene Zeilen pro Grund». Tests für jede Stufe.

### CC-11 · k-Means aussagekräftiger — passt zu #21 · ✅ erledigt 28.11. (`src/clusters.py`, Punkte und Profile pro Flugzeug und Tag, auf Fenster 1 gelaufen, Zahlen in `docs/RESULTS_PRELIMINARY.md`)

> In Notebook 03: Merkmale `altitude_m`, `velocity`, `vertical_rate` (standardisiert, auf Punktebene) bzw. Profil pro Flugzeug und Tag (Median-Höhe, Median-Speed, Median |vertical_rate|, Anteil near, Median-Distanz). k = 2–6 mit Inertia und Silhouette (feste Stichprobe). Cluster mit Kategorie und Zone kreuztabellieren und vorsichtig als Flugphasen bzw. Flugzeugtypen beschreiben.

### CC-12 · Sensitivität der Zonenschwellen — passt zu #50 · ✅ erledigt 28.11. (`src/sensitivity.py`, Abschnitt in Notebook 03, 6 Varianten auf Fenster 1, Zahlen in `docs/RESULTS_PRELIMINARY.md`; Interpretationssatz durch die Gruppe offen)

> Kern-Effekt near vs. far (Interaktionskoeffizient aus CC-8 oder Median-Differenz pro Höhenband) für 20/50, 30/60 und 40/80 km sowie mit und ohne Puffer um weitere Flughäfen (CC-10). Kleine Tabelle mit Effekt, Konfidenzintervall und n. Hauptschwellen 30/60 km bleiben, wie in `DECISIONS.md` eingefroren.

## 6. Später, mit den Issues

Nicht-Code-Arbeit, als Issues geplant: Sammlung überwachen und einfrieren (#4, #15), Daten teilen (#14), Wind für alle Sammeltage holen nach dem 26.11. (#22), Konzeptpräsentation am 15.12. (Kevin, #6–#9, #11; offene Punkte und Platzhalter nach Sammelende: `presentation/KONZEPT_OFFENE_PUNKTE.md`), Fragen an Mario (#10; die PostgreSQL-Frage ist beantwortet, siehe Bonus 2), Interpretation (#23), Notebooks als Bericht (#48), Walkthrough (#49), KI-Reflexion (#26), Repo aufräumen (#51), Video und Moodle (#27–#29).

## 7. Was nach dem 2.12. noch zu tun ist

Stand 3.12.2026 (Schritte 1–6 erledigt, siehe Haken). Reihenfolge einhalten; jeder Schritt baut auf dem vorherigen auf. Alles bis Schritt 6 ist Neu-Rechnen ohne neue Methodik.

1. ✅ **erledigt 3.12.2026** – **Fenster 2 holen** (Matteo, nach 2.12. 15:00 UTC): letzte Prüfung am Sammel-Mac (`scripts/collection_mac.sh status`, Snapshots pro Tag, «Entering Sleep»), Zeile im `COLLECTION_LOG.md`, dann `rsync` von `data/raw/` auf den Analyse-Mac (im macOS-Terminal). Startzeit von Fenster 2 im Manifest prüfen (erster Snapshot vs. `start_utc` 15:00 in `config.json`).
2. ✅ **erledigt 3.12.2026** – **Wind 28.11.–2.12.** holen: `python src/weather.py fetch`.
3. ✅ **erledigt 3.12.2026** – **`python src/prepare.py`**: Audit prüfen (Ausschluss Schlafphase, Fenster, Typ-Join, Wind-Match); dann `python src/postgres_mirror.py`.
4. ✅ **erledigt 3.12.2026** – **Alle Notebooks 01–04 neu** (frische Ausgabe, Outputs vor jedem Commit leeren) und **`python src/presentation_figures.py`** (Abdeckung beider Fenster, Zahlen B1–B15).
5. ✅ **Export erstellt 3.12.2026** (`exports/aircraft-data-20261203T215757080231Z.zip`), Hochladen in den Gruppenordner offen (Matteo) – **Daten einfrieren:** `python src/export_data.py`, Paket in den geschützten Gruppenordner (#14, #15).
6. ✅ **erledigt 3.12.2026** – **`docs/RESULTS_PRELIMINARY.md` neu** mit beiden Fenstern (oder durch `RESULTS.md` ersetzen) und die Unterschiede zu Fenster 1 nennen.
7. **Entscheide der Gruppe vorher bzw. jetzt** (alle «Proposed» in `DECISIONS.md` und `CHANGELOG_MATTEO.md`): zwei Fenster + Ausschluss, Split «spätere Tage» (Test = Fenster 2 und/oder Split in Fenster 1), Schwellen/Puffer/Knick (CC-10, CC-8), Entscheide aus CC-4 und CC-11, Analysetag für die explorative Korrelation, Lizenz.
8. **Interpretation durch die Gruppe** (#23): Platzhalter in den Notebooks 02 und 03 füllen (Hypothese 1 inkl. Puffer-Abhängigkeit, Hypothese 2, Leakage-Demo, Gruppentests, Cluster, Sensitivität); DRAFT-Texte aus `RESULTS_PRELIMINARY.md` prüfen, nicht übernehmen.
9. 🟡 **Werte berechnet 3.12.2026** (Eintrag in die PowerPoint durch Matteo offen) – **Folien-Platzhalter B1–B15** in `presentation/KONZEPT_OFFENE_PUNKTE.md` aus `outputs/tables/presentation_numbers.csv` und den neuen Grafiken füllen (Konzeptpräsentation 15.12.).
10. **Restliche Punkte:** (README-Status oben ✅ erledigt 3.12.2026) Windows-Probelauf des Lockfiles (Kevin/Robin), KI-Reflexion (#26), Notebooks als Bericht (#48), Walkthrough (#49), Moodle-Paket (#25, #29), Video (#27, #28).
11. ✅ **erledigt 29.12.2026** – **Gruppenentscheide** auf Basis von `presentation/GRUPPENENTSCHEIDE_2026-12.md` (Split #61, Spearman-Tag, Forschungsfrage, «Proposed»-Einträge, Lizenz, Randeffekt, Rollen); danach im Code: Split anpassen und Tabellen neu rechnen, falls entschieden.
12. **Interpretation in die Notebooks** (Platzhalterzellen, eigene Worte, Entwurf `presentation/INTERPRETATION_ENTWURF.md` nur als Vorlage), danach `python src/build_report.py` und finales Export-Paket (`python src/export_data.py`), `python src/check_evidence.py --generated`.
13. **Folien, KI-Reflexion und Video** nach den Vorlagen in `presentation/` (`KI_REFLEXION_VORLAGE.md`, `SCHLUSSFOLIEN_GLIEDERUNG.md`, `VIDEO_SKRIPT_ENTWURF.md`); Abgabe 10.1.2027.
