# KI-Reflexion: Vorlage (Pflicht 8, Video-Kriterium 6)

**Zweck.** `docs/AI_REFLECTION.md` entsteht **aus den Antworten von Kevin, Matteo und Robin** in den Feldern unten, in eigenen Worten. Dieses Blatt liefert nur die belegbaren Fakten aus `docs/AI_USAGE_LOG.csv` und die Leitfragen. Es enthält **keine Meinungen** der drei Personen: Die Felder bleiben leer, bis jede Person sie selbst ausfüllt. Eine Reflexion, die nicht ehrlich ist, wird bei der Bewertung schlechter beurteilt als eine mit klar benannten Nachteilen.

Wichtig:
- KI-Nutzung bei den **Folien, dem Video-Skript und der Interpretation** gehört ebenfalls ins Log (`docs/AI_USAGE_LOG.csv`, Spalte `person`, eine Zeile pro Aufgabe). Bisher ist die KI-Nutzung bei den Konzeptfolien nicht erfasst.
- Kevin und Robin haben bisher **keine** Einträge. Wer KI benutzt hat, trägt es nach (auch ChatGPT, Copilot, Übersetzer); wer keine benutzt hat, schreibt das in sein Feld.
- Das Log ist die Datenbasis, die Reflexion die Auswertung: Zahlen in der Reflexion müssen zum Log passen.

## 1. Fakten aus dem Log (Stand vor dem Auftrag vom 4.12.2026)

Quelle: `docs/AI_USAGE_LOG.csv`, 33 Einträge vom 1.10. bis 3.12.2026, **alle von Matteo** (Spalte `person` seit dem 4.12.). Die Zahlen in der Tabelle wurden mit einem Skript aus dem Log gezählt, nicht aus der Erinnerung. Seither kamen Einträge vom 4.12. dazu (diese Aufgabe); vor dem Abgleich neu zählen.

| Werkzeug (`tool_model`) | Einträge | Wofür (Aufgaben im Log) |
|---|---|---|
| Claude Code (Opus 5.5) | 14 | Aufgaben CC-2 bis CC-13 vom 11.–28.11.: EDA Wind/Typ, PostgreSQL-Mirror, Typecode-Kategorien, Bereinigung, OLS-Test, Modellkette, Gruppentests, k-Means, Sensitivität, zwei Sammelfenster, Publishing-Check |
| Claude Code (Sonnet 5.5) | 7 | Phasen A–G vom 3.12.: Abschluss der Sammlung, Wind, `prepare.py`, Notebooks, Export, Doku, PR |
| ChatGPT Codex | 6 | 1.–13.10.: Review, lokale Einrichtung, Pilot, Handover, Neuorientierung, Flughafen-Review |
| Claude Cowork (Opus 5.5 bzw. Modell nicht erfasst) | 4 | 11.–12.11.: Sammler auf dem Mac, Wind, Ausschnitt |
| Claude Code (Modell nicht erfasst) | 2 | 22.10.: Mac-Einrichtung, Collector-Fix `extended=1` |

Spalte `problem_or_limitation` ist bei allen 33 Einträgen gefüllt; `human_verification` beschreibt, was von Hand geprüft wurde (Tests, Plan vor der Umsetzung, Sichtkontrolle der Grafiken).

## 2. Konkrete Fehlschläge und wie sie korrigiert wurden (alle aus dem Log, mit Datum)

| # | Datum | Was nicht funktioniert hat | Wie es korrigiert wurde | Log-Eintrag |
|---|---|---|---|---|
| 1 | 11.11.2026 | Die KI nahm für den Wind zuerst den **nächstgelegenen Druckniveau-Wert** statt zu interpolieren; die Schwäche zeigte sich erst im Check mit echten Daten pro Höhenband | Vertikale Interpolation über 11 Druckstufen, Test mit von Hand gerechneten Fällen, Datenbank neu gebaut und Höhenbänder vorher/nachher verglichen | «Wind interpolation and model D» |
| 2 | 11.11.2026 | Der erste Entwurf der Windanalyse teilte die Flugrichtung in **0–180° / 180–360°** ein, und die Windrichtungs-Konvention war nicht festgelegt | Matteo korrigierte auf Sektoren (Ost, West, Nord/Süd) und Pfeile in Richtung `wind_dir_deg + 180` | «EDA wind and aircraft type» |
| 3 | 11.11.2026 | Grafiken zeichneten **gerade Linien über Höhenbänder mit zu wenigen Flugzeugen**; aufgefallen erst beim Vergleich mit einer ähnlichen Grafik | Bänder mit weniger als 5 Flugzeugen werden nicht gezeichnet (Lücke statt irreführender Linie), Test mit ausgedünntem Band | «Fix sparse-band lines in notebook 01 block 2» |
| 4 | 17.11.2026 | Die Kreisnäherung mit cos(Breite) lag auf 60 km um bis zu **117 m** daneben; die CSV schrieb Zählwerte als 2.0; «column» ist in PostgreSQL ein reserviertes Wort (Mirror schlug fehl) | Genaue Grosskreis-Formel, Typen korrigiert, Spalte umbenannt, Mutationstest mit zwei absichtlichen Fehlern | «CC-10: cleaning stages and presentation figures» |
| 5 | 28.11.2026 | Der Notebook-Text zur Leakage-Demo behauptete einen deutlich kleineren Fehler des Zufallssplits, **was die echten Daten widerlegten**; drei gerundete Zahlen im ersten Entwurf der Resultate waren falsch | Neutraler Text, Zahlen per Skript aus den Tabellen extrahiert und nachgeprüft | «Phase B: notebooks 01-04 on window-1 data» |
| 6 | 28.11.2026 | Der globale **ruff-format-Hook** formatierte beim ersten Edit die ganze `prepare.py` (588 Zeilen) um; die erste Abdeckungsversion zählte 12 Slots für ein noch nicht begonnenes Fenster und nur 58 statt 85 ausgeschlossene Snapshots | Datei wiederhergestellt, Python-Dateien per Skript geändert, Zählung korrigiert | «CC-13: two collection windows» |
| 7 | 3.12.2026 | Die erste Abdeckung von Fenster 1 (3'042 von 3'042) war **falsch**, weil der Filter auf den aktuellen Ausschnitt fehlte | Mit dem Filter 3'032 von 3'042, in Phase D korrigiert | «Phase A: document the end of the collection» |
| 8 | 4.12.2026 | Das erste Layout der Übersichtsgrafik hatte **überlappende Texte** (`wrap=True` bricht nicht um, wenn Spalten nebeneinanderstehen) | Manueller Umbruch, nach Ansicht der PNG-Datei korrigiert | «Phase B: report-ready figures» |

Weitere im Log belegte Grenzen, die man nennen kann: Die KI konnte das Netzwerk der Sandbox nicht nutzen und hat Skripte nur simuliert getestet (11.11.); sie schlug zuerst Werkzeug-Befehle vor, die auf macOS bash 3.2 nicht liefen (12.11.); sie kann Gruppenentscheide nicht treffen und hat Schwellen als «Proposed» markiert, bis die Gruppe sie bestätigt.

## 3. Leitfragen pro Person

Jede Person beantwortet **in eigenen Worten** (5–10 Sätze pro Frage reichen), mit konkreten Beispielen. Keine Antworten für andere schreiben. Fehlt etwas, schreibt die Person «nicht genutzt» oder «weiss ich nicht»: das ist besser als etwas zu erfinden.

### Kevin

| Frage | Antwort |
|---|---|
| Wofür habe ich KI benutzt (Werkzeug, Aufgabe, ungefähr wie oft)? | ______________________________ |
| Was war der konkrete Vorteil (Zeit, Verständnis, Qualität)? | ______________________________ |
| Was war der Nachteil oder das Risiko? | ______________________________ |
| Wo hat es nicht funktioniert oder war falsch? Wie habe ich es bemerkt und korrigiert? | ______________________________ |
| Was musste ich selbst verstehen, weil die KI es nicht ersetzen konnte? | ______________________________ |
| Was würde ich beim nächsten Mal anders machen? | ______________________________ |
| Habe ich meine KI-Nutzung im Log eingetragen? (Datum der Einträge) | ______________________________ |

### Matteo

| Frage | Antwort |
|---|---|
| Wofür habe ich KI benutzt (Werkzeug, Aufgabe, ungefähr wie oft)? (Fakten: Abschnitt 1) | ______________________________ |
| Was war der konkrete Vorteil (Zeit, Verständnis, Qualität)? | ______________________________ |
| Was war der Nachteil oder das Risiko? | ______________________________ |
| Wo hat es nicht funktioniert oder war falsch? Wie habe ich es bemerkt und korrigiert? (Beispiele: Abschnitt 2) | ______________________________ |
| Was musste ich selbst verstehen, weil die KI es nicht ersetzen konnte? | ______________________________ |
| Was würde ich beim nächsten Mal anders machen? | ______________________________ |
| Habe ich die Fakten in Abschnitt 1 und 2 gegen das Log geprüft? | ______________________________ |

### Robin

| Frage | Antwort |
|---|---|
| Wofür habe ich KI benutzt (Werkzeug, Aufgabe, ungefähr wie oft)? | ______________________________ |
| Was war der konkrete Vorteil (Zeit, Verständnis, Qualität)? | ______________________________ |
| Was war der Nachteil oder das Risiko? | ______________________________ |
| Wo hat es nicht funktioniert oder war falsch? Wie habe ich es bemerkt und korrigiert? | ______________________________ |
| Was musste ich selbst verstehen, weil die KI es nicht ersetzen konnte? | ______________________________ |
| Was würde ich beim nächsten Mal anders machen? | ______________________________ |
| Habe ich meine KI-Nutzung im Log eingetragen? (Datum der Einträge) | ______________________________ |

## 4. Gemeinsame Fragen (eine Antwort der Gruppe)

| Frage | Antwort der Gruppe |
|---|---|
| Wie haben wir KI-Ergebnisse überprüft (Tests, Plan vor Umsetzung, Sichtkontrolle, Nachrechnen)? | ______________________________ |
| Was haben wir bewusst nicht der KI überlassen (Entscheide, Interpretation, Forschungsfrage)? | ______________________________ |
| Was würden wir einer Gruppe empfehlen, die mit KI ein ähnliches Projekt macht? | ______________________________ |

## 5. Vom Fakt zur Reflexion (Ablauf)

1. Jede Person füllt ihre Tabelle aus (unabhängig von den anderen).
2. Die Gruppe trägt fehlende Log-Einträge nach und zählt die Zahlen in Abschnitt 1 neu.
3. Die Gruppe schreibt `docs/AI_REFLECTION.md` aus den Antworten (Gliederung: Werkzeuge und Nutzung, Vorteile, Nachteile und Fehlschläge mit Beispielen aus Abschnitt 2, was wir selbst verstanden haben, Empfehlung). Kurz bleiben, ehrlich bleiben.
4. Der Videoteil «KI-Reflexion» (3 Minuten, siehe `VIDEO_SKRIPT_ENTWURF.md`) zeigt einen konkreten Vorher/Nachher-Fall (z. B. Fehlschlag 1 oder 5) und einen Ausschnitt aus dem Log.
5. `docs/EVIDENCE_MATRIX.md` (Pflicht 8) verweist auf `docs/AI_REFLECTION.md`; die Datei existiert erst nach Schritt 3 (die Prüfung der Matrix markiert sie bis dahin als offen).
