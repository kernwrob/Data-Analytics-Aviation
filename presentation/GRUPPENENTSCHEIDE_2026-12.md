# Gruppenentscheide Dezember 2026

Vorlage zum gemeinsamen Entscheiden (Kevin, Matteo, Robin). Stand 4. Dezember 2026, Daten: beide Sammelfenster (235'450 Beobachtungen, 8'747 Flugzeuge, 17 UTC-Daten). **Die Empfehlungen sind Vorschläge von Claude Code, keine Entscheide.** Jeder Entscheid wird danach in `docs/DECISIONS.md` eingetragen (mit Datum und «acknowledged by the group»). Schwellen, die in `docs/DECISIONS.md` eingefroren sind, werden nicht verschoben, weil wir die Resultate gesehen haben: das ist bei jedem Punkt unten mitgedacht.

Reihenfolge nach Dringlichkeit: Entscheid 1 und 3 bestimmen, wie die Interpretation geschrieben wird (vorher entscheiden). Die Zahlen in Entscheid 1 und 2 sind mit dem Code im Repo gerechnet, ohne ihn zu ändern (Skripte im Scratchpad der Sitzung, nicht im Repo).

| # | Entscheid | Dringlichkeit | Empfehlung |
|---|---|---|---|
| 1 | Split «spätere Tage» (#61) | vor der Interpretation | Option 3: Training Fenster 1, Test Fenster 2 |
| 2 | Analysetag der Spearman-Korrelation | vor der Interpretation | Option B: alle Tage zeigen |
| 3 | Endgültige Forschungsfrage und Wortlaut der Hypothesen | vor der Interpretation | Frage wie auf Folie 4, Hypothesen unverändert, Ausgang offen berichten |
| 4 | Alle «Proposed»-Einträge in `DECISIONS.md` | vor der Schlussabgabe | alle bestätigen |
| 5 | Lizenz und Copyright-Namen | vor der Schlussabgabe | MIT |
| 6 | Randeffekt 14:59:49 | optional | nichts ändern, dokumentieren |
| 7 | Rollen, Namen, Sprache, Moodle | vor dem Video | siehe unten |

---

## 1. Split «spätere Tage» (#61)

**Ausgangslage.** `split_by_date` (`src/model_comparison.py`) nimmt die ersten 70 % der Daten als Training. Mit 17 Daten ergibt das Training 12.–22.11. und Test 23.11. plus 28.11.–2.12., also zu 97 % Fenster 2. Zwischen 23.11. 08:00 und 28.11. liegt die ausgeschlossene Schlafphase (Fenster 1 endet effektiv am 23.11.).

**Optionen (alle gerechnet, RMSE in km/h über alle Zonen, Test mit denselben Modellen 0, A–D und RF):**

| Option | Training | Test | Zeilen Train / Test | Flugzeuge im Test (davon schon im Training) | Anteil Fenster 2 im Test |
|---|---|---|---|---|---|
| 1 Wie heute: 70 % der 17 Daten | 12.–22.11. (11 Daten) | 23.11. + 28.11.–2.12. (6 Daten) | 169'254 / 66'196 | 5'086 (76.7 %) | 96.5 % |
| 2 Nur Fenster 1 (wie am 28.11.): 70 % der 12 Daten | 12.–19.11. (8 Daten) | 20.–23.11. (4 Daten) | 118'834 / 52'732 | 4'394 (75.6 %) | 0 % |
| 3 Training Fenster 1, Test Fenster 2 | 12.–23.11. (12 Daten) | 28.11.–2.12. (5 Daten) | 171'566 / 63'884 | 4'952 (77.1 %) | 100 % |
| 4 70 % innerhalb jedes Fensters | 12.–19.11. + 28.–30.11. | 20.–23.11. + 1.–2.12. | 157'372 / 78'078 | 5'619 (78.3 %) | 32.5 % |

| Modell (RMSE km/h) | Option 1 | Option 2 | Option 3 | Option 4 |
|---|---|---|---|---|
| 0: Mittelwert | 241.5 | 232.9 | 243.2 | 241.4 |
| A: Höhe mit Knick | 99.5 | 104.9 | 100.0 | 105.5 |
| B: + Zone, Flughafen, Distanz, Flugphase | 91.4 | 100.6 | 91.8 | 99.3 |
| C: + Flugzeugkategorie | 82.0 | 93.5 | 82.3 | 90.9 |
| D: + Wind | 69.5 | 60.4 | 70.0 | 65.8 |
| RF | 79.5 | 84.9 | 79.8 | 84.4 |
| **Wind-Gewinn C → D** | **−12.5** | **−33.1** | **−12.3** | **−25.1** |
| D nur Zone near / middle / far | 64.0 / 62.9 / 73.9 | 58.2 / 56.8 / 62.7 | 63.9 / 63.2 / 74.5 | 61.9 / 61.1 / 69.1 |

(Quelle: Skript `split_options.py` im Scratchpad der Sitzung vom 4.12.2026; Option 1 und 2 stimmen mit `docs/RESULTS_PRELIMINARY.md` überein.)

**Was die Tabelle zeigt.** Option 1 und 3 liefern praktisch dieselben Zahlen, weil Option 1 schon fast nur Fenster 2 testet. Sobald Fenster 2 im Test ist, schrumpft der Wind-Gewinn von etwa −33 auf etwa −12 km/h (bei Option 4 mit einem Drittel Fenster 2 dazwischen: −25). Die Ursache haben wir nicht untersucht; eine Verschiebung der Wetterlage oder des Verkehrs zwischen den Fenstern ist eine Vermutung, kein Befund. Option 4 mischt Fenster 2 in das Training und Fenster 1 in den Test, das widerspricht der Idee «Training früher, Test später»; deshalb nicht empfohlen.

| Option | Folgen für die Aussage | Aufwand (Code) |
|---|---|---|
| 1 Wie heute lassen | Der Name «spätere Tage» ist irreführend (de facto «Fenster 2»); ein Dozent kann das nachrechnen | 0 |
| 2 Nur Fenster 1 | Alte Zahlen bleiben (Wind −33.1), aber Fenster 2 (4'952 Flugzeuge, 27 % der Daten) wird nie getestet; das wirkt, als hätten wir Daten weggeworfen | ca. 1 h (kleine Anpassung, Test, Notebook neu laufen lassen, `RESULTS_PRELIMINARY.md`) |
| 3 Training Fenster 1, Test Fenster 2 | Ehrlich benannt: «Test = späteres, komplett getrenntes Fenster mit 5 Tagen Abstand»; Zahlen fast gleich wie heute (Modell D 70.0 statt 69.5); Wind-Gewinn −12.3 | ca. 1 h (neue Funktion `split_by_window`, Test, Notebook 02, Doku) |

**Empfehlung: Option 3.** Sie ist die einfachste zu erklärende zeitliche Trennung (alles aus Fenster 1 trainiert, alles aus Fenster 2 getestet), verwendet alle Daten und ändert die Zahlen kaum. Option 2 als Sensitivität im Anhang nennen («mit Test nur in Fenster 1 ist der Wind-Gewinn grösser, −33.1 statt −12.3: die Aussage über den Wind hängt vom Testzeitraum ab»). Das Ergebnis darf nicht zurechtgebogen werden: beide Zahlen gehören in die Interpretation.

Entscheid der Gruppe: Option 3 (Training Fenster 1, Test Fenster 2), Option 2 als Vergleich nennen  Datum: 29.12.2026 (Matteo mit Vollmacht für die Gruppe)

---

## 2. Analysetag der Spearman-Korrelation (Bonus 4)

**Ausgangslage.** Notebook 03 (Zelle 11) rechnet Spearman (Höhe gegen Geschwindigkeit, eine früheste Position pro Flugzeug) an einem Tag: dem zweiten beobachteten UTC-Datum (13.11.), eine Regel aus der Pilotphase. Der Analysetag ist in `DECISIONS.md` «Pending», und ein einzelner Tag lädt zum Vorwurf ein, einen Tag für einen gewünschten p-Wert gewählt zu haben.

**Gerechnet für alle 17 Tage (Spearman ρ, eine Position pro Flugzeug und Tag, mindestens 20 Flugzeuge):**

| Zone | Minimum | Median | Maximum | Tag 13.11. (heutige Regel) |
|---|---|---|---|---|
| near | 0.905 (30.11.) | 0.922 | 0.945 (28.11.) | 0.933 (n = 267) |
| far | 0.587 (28.11.) | 0.708 | 0.835 (14.11.) | 0.757 (n = 1'631) |

(Quelle: Skript `more_numbers.py` im Scratchpad der Sitzung; jeder Tag hat in beiden Zonen mindestens 96 Flugzeuge.)

| Option | Folgen | Aufwand |
|---|---|---|
| A Regel behalten (2. Datum, 13.11.) | Zahlen ändern sich nicht; Regel ist deterministisch und vor den Resultaten festgelegt, aber der Tag ist beliebig | 0 |
| B Alle Tage zeigen (Tabelle pro Tag, dazu Minimum/Median/Maximum), kein Einzeltag | Keine Auswahl, kein p-Hacking-Vorwurf; Aussage bleibt gleich (near 0.91–0.95, far 0.59–0.84) | ca. 0.5 h (Zelle 11, Tabelle, `DECISIONS.md`) |
| C Alle Tage gepoolt (eine Position pro Flugzeug und Tag, ein ρ) | Ein einziges ρ, aber dasselbe Flugzeug zählt an mehreren Tagen (Abhängigkeit) | ca. 0.5 h |

**Empfehlung: Option B.** Der Tag spielt für die Aussage keine Rolle (Streuung von near 0.04, von far 0.25), also kostet die Transparenz nichts. Wichtig: die Regel wird jetzt festgelegt und danach nicht mehr geändert. Der Kommentar bleibt: zwei getrennte p-Werte testen nicht, ob sich near und far unterscheiden (das tut Hypothese 1).

Entscheid der Gruppe: Option B (alle 17 Tage zeigen)  Datum: 29.12.2026 (Matteo mit Vollmacht für die Gruppe)

---

## 3. Endgültige Forschungsfrage und Hypothesen

**Ausgangslage.** Folie 4 der Konzeptpräsentation (von Herrn Gellrich akzeptiert): «Wie unterscheidet sich der Zusammenhang zwischen Flughöhe und Geschwindigkeit in Flughafennähe und im Streckenflug, und verbessert zusätzlicher Kontext (Ort, Flugzeugtyp, Wind) die Vorhersage für ungesehene Tage und Flugzeuge?» mit drei Teilfragen (Vergleich, Modell, Evaluation). In `DECISIONS.md` steht «Pending». Die Hypothesen auf Folie 10 stimmen teilweise nicht mit den Resultaten überein (Details in `INTERPRETATION_ENTWURF.md`): nahe den Flughäfen ist die Steigung unter 3'000 m **kleiner**, nicht grösser; den grössten Sprung bringt der Wind, nicht der Ort; der Zufallssplit überschätzt die Güte nicht.

| Option | Folgen | Aufwand |
|---|---|---|
| A Frage und Hypothesen wörtlich einfrieren, Resultate offen als «nicht bestätigt» berichten | Glaubwürdig (Erwartung vor den Daten, Ergebnis ehrlich); ein Teil der Hypothesen ist falsch, das wird gesagt | 0.5 h Text |
| B Hypothesen nach den Resultaten umschreiben | Wirkt wie Anpassen an das Ergebnis; Dozent sieht es im Vergleich mit Folie 10 | 0.5 h Text, aber riskant |
| C Frage behalten, aber die Hauptfrage auf eine Richtung-neutrale Form kürzen («wie unterscheidet sich …» ist schon neutral) und nur die Hypothesen als «Erwartung» kennzeichnen | wie A, mit klarer Trennung Frage / Erwartung / Befund | 0.5 h Text |

**Empfehlung: Option C (= A mit klarer Gliederung).** Frage und Teilfragen unverändert in `DECISIONS.md` eintragen («frozen on <Datum>, as on slide 4 of the concept presentation»); die Hypothesen als ursprüngliche Erwartung stehen lassen und im Resultatteil Punkt für Punkt «bestätigt / nicht bestätigt / teilweise» schreiben. Ein offen berichtetes «nicht bestätigt» ist bei der Bewertung kein Nachteil; ein nachträglich umgeschriebenes Ziel schon.

Entscheid der Gruppe: Option C (Frage und Hypothesen unverändert; im Resultatteil bestätigt / teilweise / nicht bestätigt)  Datum: 29.12.2026 (Matteo mit Vollmacht für die Gruppe)

---

## 4. «Proposed»-Einträge in `docs/DECISIONS.md`

Alle sind von Matteo vorgeschlagen und vor der Sichtung der Hauptdaten festgelegt (Daten laut Log: nur lokale Testsnapshots). Standard: bestätigen. Wenn jemand etwas ändern will, dann nur mit Begründung ohne Bezug auf das Ergebnis und mit Neuberechnung aller Zahlen.

| Datum | Entscheid | Was passiert bei einer Änderung | Empfehlung | Entscheid der Gruppe |
|---|---|---|---|---|
| 12.11. | Typecode-Kategorien (7 Kategorien inkl. «Unbekannt», Daten vom 2025-08 fixiert) | Kategorienliste ändern = Modell C/D, Chi², Kruskal-Wallis, k-Means neu | bestätigen | bestätigt 29.12.2026 |
| 12.11. | Ausschnitt vergrössert (45.6–48.2 °N, 5.2–10.6 °E), Snapshots mit altem Ausschnitt ausgeschlossen (11) | zurück zum alten Ausschnitt wäre eine Datenverschlechterung | bestätigen | bestätigt 29.12.2026 |
| 17.11. | Bereinigungsreihenfolge und Plausibilitätsschwellen (Höhe −300…15'500 m, Speed 0…350 m/s, Steigrate ≤ 40 m/s), Flugphase ±2.5 m/s | wenige Zeilen betroffen (Höhe 2, Speed 3, Steigrate 29 Zeilen) | bestätigen | bestätigt 29.12.2026 |
| 17.11. | **Puffer** um 10 Nachbarflughäfen (15 km, bis 3'000 m über dem Flughafen, inkl. LSZR und EDJA) | **Entscheidet das Vorzeichen von Hypothese 1 unter 3'000 m** (mit Puffer −13.0, ohne +1.9, beide in Notebook 03 gerechnet); Entfernen des Puffers nach den Resultaten wäre nicht vertretbar | bestätigen und beide Varianten zeigen (Sensitivität) | bestätigt 29.12.2026 |
| 17.11. | Modellspezifikation: Knick bei 3'000 m, Flugphase als Kontrolle, OLS mit cluster-robusten SE, Modelle 0/A–D/RF auf allen drei Zonen | Das Residuenprofil ist nicht flach (siehe `INTERPRETATION_ENTWURF.md`); ein zweiter Knick ist nur nach der Form des Profils, nie nach p-Werten erlaubt | bestätigen, zweiten Knick nicht einführen; als Einschränkung nennen | bestätigt 29.12.2026 |
| 28.11. | Zwei Fenster, Ausschluss 23.11. 08:00 bis 26.11. 18:30 UTC (Schlafphase des Sammel-Macs) | Alternative «nur Fenster 1» siehe Entscheid 1 Option 2; verliert 27 % der Daten | bestätigen | bestätigt 29.12.2026 |
| 28.11. | Gruppentests: eine zufällige Position pro Flugzeug und Band, Zone mit den meisten Positionen, «Unbekannt» ausgelassen (CC-4) | Änderung = Kruskal-Wallis und Chi² neu | bestätigen | bestätigt 29.12.2026 |
| 28.11. | k-Means: k mit höchster Silhouette (bei Gleichstand kleineres k), Profile mit mindestens 3 Positionen (CC-11) | k = 3 (Punkte) und 4 (Profile); alle k stehen in den CSV | bestätigen | bestätigt 29.12.2026 |
| 17.11. (in allen Resultaten verwendet) | Schwellen 30/60 km und 60 s Frische | Sensitivität 20/50 und 40/80 km ist in Notebook 03 | bestätigen | bestätigt 29.12.2026 |
| 22.10. | ADS-B-Kategorie nur als Kontrolle, nicht als Variable | – | bestätigen | bestätigt 29.12.2026 |

Nach der Bestätigung: in `DECISIONS.md` «Proposed, to be acknowledged by the group» ersetzen durch «Acknowledged by the group on <Datum>».

---

## 5. Lizenz und Copyright-Namen (Bonus 6)

**Ausgangslage.** Das Repo ist öffentlich, hat aber keine `LICENSE` (GitHub zeigt keine Lizenz). Vorschlag MIT steht in `docs/PUBLISHING_CHECK.md`. Entscheiden darf Robin als Repo-Owner, mit Zustimmung der Gruppe. Die Daten sind nicht im Repo; OpenSky-Daten und die Flugzeug-Datenbank unterliegen eigenen Bedingungen, das ändert keine Code-Lizenz.

| Option | Folgen | Aufwand |
|---|---|---|
| A MIT | Kurz, üblich, erlaubt Wiederverwendung mit Namensnennung; GitHub erkennt die Lizenz | 0.25 h (Datei `LICENSE` nach Entscheid) |
| B Apache-2.0 | Zusätzlich Patentklausel; für ein Studienprojekt unnötig lang | 0.25 h |
| C Keine Lizenz | Rechtlich «alle Rechte vorbehalten»: niemand darf den Code wiederverwenden, obwohl das Repo öffentlich ist; für den Bonus «öffentlich» reicht es, wirkt aber unfertig | 0 |

**Empfehlung: A, MIT.** Die Dokumentation und die Grafiken brauchen keine eigene Lizenz (der MIT-Hinweis genügt).

**Copyright-Zeile:** «Copyright (c) 2026 ____________ (Kevin), ____________ (Matteo), ____________ (Robin)». Alternativen: nur die Vornamen, oder neutral «the project authors (ZHAW Data Analytics, group 36)». Namen, die in einer öffentlichen Datei stehen, bleiben sichtbar; die Schreibweise muss mit Folie 1 übereinstimmen (siehe 7).

Entscheid der Gruppe (Lizenz): MIT  Copyright-Zeile: «Copyright (c) 2026 the project authors (ZHAW Data Analytics, group 36)»  Datum: 29.12.2026 (Matteo mit Vollmacht für die Gruppe)

Hinweis zur Datenschutz-Seite (aus `PUBLISHING_CHECK.md`): in 37 Commits steht eine private Gmail-Adresse, in 1 Commit eine ZHAW-Adresse. Künftig die GitHub-No-Reply-Adresse einstellen (`git config user.email "<id>+<login>@users.noreply.github.com"`); die Historie wird nicht umgeschrieben.

---

## 6. Randeffekt: erster Snapshot von Fenster 2 (14:59:49)

**Ausgangslage.** Der Snapshot wurde am 28.11. um 15:00:00 UTC angefragt, OpenSky stempelt ihn mit 14:59:49 (1795877989). `prepare.py` ordnet nach diesem Stempel zu, deshalb liegt er vor `start_utc` und fällt weg: 4'183 statt 4'184 Snapshots. Betroffen: 173 Rohzeilen, 120 bereinigte Beobachtungen (62 far, 29 middle, 29 near), also 0.05 % von 235'450 (gerechnet mit `prepare.read_states` und `clean_and_join` auf dieser einen Datei, ohne Repo-Änderung).

| Option | Folgen | Aufwand |
|---|---|---|
| A Nichts ändern, im Text erwähnen | Keine Zahl ändert sich; die Abdeckungstabelle (nach Anfragezeit, 4'184) und `prepare.py` (nach Stempel, 4'183) unterscheiden sich um genau diesen Snapshot, das ist dokumentiert | 0 |
| B Zuordnung nach Anfragezeit statt OpenSky-Stempel | Methodenänderung an der Fensterregel; +120 Beobachtungen, alle Resultate ändern sich minimal (3. Nachkommastelle und später), alles neu rechnen und alle Zahlen in Doku und Folien nachführen | ca. 2 h plus Folgearbeiten |
| C `start_utc` von Fenster 2 auf 14:59:00 setzen | Gleiche Wirkung wie B, einfacher; aber ein Schwellenwert wird nach den Resultaten bewegt | ca. 1.5 h plus Folgearbeiten |

**Empfehlung: A.** Der Gewinn (0.05 %) steht in keinem Verhältnis zur Gefahr, bei jeder Zahl «warum anders als gestern?» erklären zu müssen. Im Methodenteil ein Satz genügt.

Entscheid der Gruppe: A (nichts ändern, dokumentieren)  Datum: 29.12.2026 (Matteo mit Vollmacht für die Gruppe)

---

## 7. Rollen, Namen, Sprache, Moodle

| Punkt | Optionen | Empfehlung |
|---|---|---|
| **Namen** | Schreibweise «Hou Yün Chiu» (Folie 1, `KONZEPT_OFFENE_PUNKTE.md` Teil C) mit Kevin klären; volle Namen aller drei auf Titelfolie, README und Copyright | Eine Schreibweise festlegen und überall gleich verwenden |
| **Gruppennummer** | 36 mit der Moodle-Anmeldung abgleichen | prüfen |
| **Sprache Schlussfolien und Video** | Deutsch oder Englisch | Deutsch (Konzeptfolien deutsch, freies Sprechen fällt leichter); Notebooks, Code und Grafiken bleiben englisch (Hinweis auf der Methodenfolie: «Grafikbeschriftungen englisch»); die Präsentationsgrafiken `title_map.png` und `altitude_speed_kmh.png` sind deutsch |
| **Wer spricht was (3 × 5 Min.)** | nach Inhalt: Person A Einleitung, Daten und Integration; Person B Methoden und Modelle; Person C Resultate, Schlussfolgerungen, KI-Reflexion (siehe `VIDEO_SKRIPT_ENTWURF.md`) | Rollen nach Wissen, nicht nach Alphabet; jede Person muss auch die Fragen aus `VIDEO_OUTLINE.md` beantworten können |
| **Beitragsnachweis** | Git zeigt 50 Commits von `mat058`, 1 von `robba`, 0 von Kevin | Gruppe klärt intern, wie Kevins und Robins Beiträge dokumentiert werden (KI-Log `person`, Changelog, Issue-Kommentare); nicht im Repo beschönigen |
| **Moodle-Paket** | Upload-Limit unbekannt; OpenSky-Rohdaten und Flugzeug-Datenbank im Zip? | Mail an Herrn Gellrich (Entwurf in `Projekt_Status_2026-12-04.md`); Grössen: Gesamtpaket 113 MB, ohne OpenSky-Rohdaten und Metadaten ca. 77 MB, ohne SQLite ca. 57 MB |
| **Windows-Probelauf** | `requirements-lock.txt` durch Kevin oder Robin testen | vor der Abgabe |

Entscheide der Gruppe (29.12.2026, Matteo mit Vollmacht für die Gruppe): Schlussfolien und Video auf **Englisch** (statt der Empfehlung Deutsch). Rollen: Kevin Einleitung, Fazit, KI-Reflexion; Matteo Daten, Methoden; Robin Resultate, Grenzen. Zusätzlich: die 74 Beobachtungen über 9'000 m und unter 150 km/h werden nicht gefiltert, sondern als Einschränkung genannt. Noch offen: Schreibweise der Namen, Gruppennummer prüfen, Beitragsnachweis, Moodle-Limit, Windows-Probelauf.

---

*Hinweis zur Arbeitsweise:* Diese Datei trifft keine Entscheidungen und ändert weder Code noch Ergebnisse. Nach den Entscheiden folgen die Code-Schritte (Split, Spearman, Lizenz-Datei, Interpretation in die Notebooks, finales Export-Paket); sie stehen in `Projekt_Status_2026-12-04.md`.
