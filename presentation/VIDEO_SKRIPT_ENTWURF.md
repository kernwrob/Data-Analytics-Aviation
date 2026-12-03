# Video-Skript: Entwurf (15 Minuten = 3 × 5)

**Vorschlag, von der Gruppe zu prüfen.** Nur Stichworte, keine ausformulierten Sätze: Die Bewertung verlangt freies Sprechen. Die Blöcke folgen `SCHLUSSFOLIEN_GLIEDERUNG.md` (Foliennummern in Klammern). Wer welchen Block spricht, entscheidet die Gruppe.

Sprecher: **A = ______ · B = ______ · C = ______** (Kevin, Matteo, Robin; Zuordnung offen, Gruppenentscheid 7). Jede Person sollte auch einen Teil aus Methoden und Resultaten sprechen und alle Verständnisfragen beantworten können (siehe unten).

| Block | Zeit | Sprecher | Folien | Inhalt |
|---|---|---|---|---|
| 1 | 0:00–1:30 | A | 1–2 | Einstieg und Frage |
| 2 | 1:30–5:00 | A | 3–5 | Daten, Integration, Bereinigung |
| 3 | 5:00–6:30 | B | 6 | Methoden und Modelle |
| 4 | 6:30–10:00 | B | 7–9 | EDA, Regression, Modellvergleich |
| 5 | 10:00–11:30 | C | 10–11 | Statistik, Cluster, PostgreSQL |
| 6 | 11:30–12:30 | C | 12–13 | Grenzen und Antwort |
| 7 | 12:30–15:00 | C (oder alle drei je 50 s) | 14–15 | KI-Reflexion, Schluss |

Die Zeiten summieren sich zu 5 Minuten pro Person, wenn A Blöcke 1–2, B Blöcke 3–4 und C Blöcke 5–7 spricht. Die Aufteilung ist ein Vorschlag; Ungleichgewicht im Aufwand kann durch Tausch von Block 7 ausgeglichen werden.

## Stichworte pro Block

### Block 1 (0:00–1:30): Einstieg und Frage
- Kontext: Flugzeuge um ZRH, GVA, BSL; warum Nähe zum Flughafen die Geschwindigkeit verändern könnte
- Forschungsfrage (Wortlaut Gruppenentscheid 3)
- Hypothese 1 und 2 in je einem Halbsatz
- Karte zeigen (Folie 1/2), Gebiet kurz erklären

### Block 2 (1:30–5:00): Daten, Integration, Bereinigung
- Eigene Sammlung: OpenSky-API, alle 5 Minuten, zwei Fenster, 20 Tage
- Zahl nennen: Abdeckung 99,76 %, 235'450 Beobachtungen, 8'747 Flugzeuge
- Ehrlich: Schlafperiode des Macs ausgeschlossen, warum
- Vier Quellen, Schlüssel, Join-Typ; Übersichtsgrafik zeigen (Zeilen verloren/gewonnen)
- Typ-Join 88,8 %, Rest «Unbekannt»; Wind 100 % mit Interpolation
- Bereinigung in Stufen: am Boden, ungültig, Puffer um Nachbarflughäfen
- **Live-Demo (30 s, optional):** SQL-Zelle in Notebook 01 zeigen, Zeilen pro Zone

### Block 3 (5:00–6:30): Methoden und Modelle
- Eine Zeile = ein Flugzeug zu einem Zeitpunkt (Wiederholungen derselben Flugzeuge!)
- Warum kein Zufallssplit: Leakage; Splits «spätere Tage» und «ungesehene Flugzeuge»
- Modellkette 0, A–D, Random Forest; RMSE in km/h gegen Basis
- Nie als Merkmal: Geschwindigkeit selbst, `icao24`
- Split-Diagramm zeigen

### Block 4 (6:30–10:00): EDA, Regression, Modellvergleich
- EDA: Wind 9–11 km ≈ 98 km/h, ≈ 12 % der Bodengeschwindigkeit; eine Grafik, eine Aussage
- Regression: Interaktion Höhe × Zone, Steigungen pro Zone zeigen
- Zahlen: unter 3'000 m nah −13,0 km/h pro 1'000 m (KI angeben); nach Entscheid 1 und 2 neu prüfen
- Vorsicht formulieren: Assoziation, nicht Ursache; abhängig vom Puffer
- Modellvergleich: RMSE statt R² zwischen Gruppen, Bootstrap-KI
- Leakage-Demo kurz: Zufallssplit ist nicht deutlich besser; warum das nichts beweist
- **Live-Demo (45 s, optional):** `model_metrics.csv` oder Grafik zeigen und eine Zeile erklären

### Block 5 (10:00–11:30): Statistik, Cluster, PostgreSQL
- Eine Beobachtung pro Flugzeug, damit Tests unabhängig sind
- Kruskal-Wallis mit Holm, ε² klein: Effekt klein erklären
- Chi² Kategorie × Zone, Cramér's V
- k-means nur beschreibend (Silhouette); keine «echten» Flugphasen behaupten
- PostgreSQL: Join, Aggregation, Fensterfunktion; Zeilenzahlen gleich wie SQLite
- **Live-Demo (30 s, optional):** SQL-Zelle in Notebook 04

### Block 6 (11:30–12:30): Grenzen und Antwort
- Drei Grenzen: nur Assoziation; zwei Fenster, 17 Tage; 14,0 % Typ unbekannt
- Antwort auf die Frage in 2–3 Sätzen (Entwurf `INTERPRETATION_ENTWURF.md`, in eigenen Worten)
- Eine Folgefrage / Ausblick

### Block 7 (12:30–15:00): KI-Reflexion und Schluss
- Tools und Nutzung (Zahlen aus dem Log, nach Abgleich)
- Vorher/Nachher-Fall zeigen (z. B. Leakage-Text, der von den Daten widerlegt wurde; oder Druckniveau-Wert statt Interpolation)
- Vorteile und Nachteile, **je Person in eigenen Worten**
- Wie wir geprüft haben: Tests, Plan vor Umsetzung, Nachrechnen
- Schluss: GitHub-URL, Moodle-Material, Dank

## Verständnisfragen, die jede Person beantworten können sollte
- Was bedeutet eine Zeile? Warum diese Quellen? Wie wird der Flughafen zugeordnet? Ist es der tatsächliche Abflughafen?
- Warum dieser Split? Was bedeutet RMSE in km/h? Warum ist «nah» nicht automatisch ursächlich?
- Wo hat die KI etwas Falsches oder Ungeprüftes geliefert, und wie haben wir es geprüft?

## Checkliste für die Aufnahme

Vor der Aufnahme:
- [ ] Foliensatz als PDF final, alle Zahlen aus `outputs/tables/` geprüft, Gruppenentscheide eingetragen
- [ ] Skript-Stichworte pro Person geübt; jeder spricht frei
- [ ] Sprecherreihenfolge und Übergaben abgesprochen
- [ ] Stoppuhr: Probelauf mit Zeit pro Block (Ziel: 15:00, nicht mehr)
- [ ] Notebooks und Datenbank offen, falls Live-Demo (sonst Screenshots als Rückfall)
- [ ] Ruhiger Raum, Headset oder externes Mikrofon, Testaufnahme von 20 s anhören (Ton, Pegel, Nebengeräusche)
- [ ] Benachrichtigungen aus, Bildschirm aufgeräumt, keine privaten Fenster oder Tokens sichtbar (`.env` nicht öffnen)

Nach der Aufnahme:
- [ ] Länge prüfen (maximal 15:00)
- [ ] Ton und Bild an mehreren Stellen kontrollieren
- [ ] Format **mp4**, Dateiname **`video_recording_group_36.mp4`**
- [ ] Grösse prüfen; bei Überschreiten des Moodle-Limits in Teile aufteilen (z. B. `video_recording_group_36_part1.mp4`, `_part2.mp4`) oder neu kodieren, und das Limit vorher bei Herrn Gellrich klären (Mail-Entwurf in der Statusübersicht)
- [ ] Video nicht ins Git-Repository legen
- [ ] KI-Nutzung beim Skript und bei den Folien ins Log (`docs/AI_USAGE_LOG.csv`) eintragen
