---
name: geo
description: >
  GEO: Wird eine Firma in ChatGPT, Google KI-Modus, Perplexity, Claude oder Gemini gefunden,
  zitiert und empfohlen, und was hilft dagegen, wenn nicht? Führt von der Technikprüfung über Fragenliste und Nullmessung
  bis zu Maßnahmenplan, Seitengerüst und Nachmessung, mit Messwerkzeug und Messtabelle. Verwende IMMER bei:
  GEO, KI-Sichtbarkeit, "werde ich bei ChatGPT gefunden", "warum empfiehlt ChatGPT uns nicht", "was sagt ChatGPT über uns",
  SEO für KI, AEO, LLM-SEO, AI Overviews, Google KI-Modus, llms.txt, Nullmessung, Nachmessung, GEO-Quartalspflege,
  "hat die neue Seite etwas gebracht", "welche Seiten brauchen wir, damit KI uns nennt", "GEO für Firma X", "erklär mir GEO".
  Auch bei Messtabelle, Fragenliste oder Seitengerüst für KI-Suche. Nicht für Werbeanzeigen oder reine Google-Rankings ohne KI-Bezug.
---

# GEO: in KI-Antworten vorkommen

## Einfach erklärt

Früher tippte jemand Wörter in Google und bekam zehn Links. Heute stellt er ChatGPT eine Frage und bekommt eine fertige Antwort, oft mit drei bis fünf Firmennamen. GEO heißt: dafür sorgen, dass die eigene Firma darin vorkommt.

Vier Hürden, jede hat eigene Hebel:

1. **Gefunden:** Die KI kann die Seite überhaupt abrufen.
2. **Gelesen:** Die Seite passt so gut zur Frage, dass die KI sie nimmt.
3. **Zitiert:** Die Seite steht als Quelle unter der Antwort.
4. **Empfohlen:** Die Firma wird im Text als Anbieter vorgeschlagen.

Eine einzelne Abfrage ist Zufall, wie einmal würfeln. Deshalb fragen wir acht Mal und zählen.

**Braucht man eine llms.txt?** Nein. Google braucht sie nicht, und in einer Studie wurden 97 Prozent der vorhandenen Dateien einen Monat lang nie aufgerufen (nur rund 28 Prozent der untersuchten Websites hatten eine, Kürzel P1 und A1).

**Kein Versprechen:** GEO kann dafür sorgen, dass eine Firma öfter vorkommt. Dass daraus Aufträge werden, ist nicht belegt. Das steht so auch in jedem Bericht und Angebot.

## Womit anfangen?

| Anfrage | Einstieg |
|---|---|
| "Erklär mir GEO" oder eine einzelne Frage | Abschnitt oben, Belege aus `references/02-fachliteratur.md`. Kein ganzer Ablauf |
| Neue Firma | Ablauf ab Schritt 1 |
| Bekannte Firma, nächster Schritt | `anwendungen/<firma>.md` und `daten/firmen/<firma>.json` lesen, dort weitermachen |
| "Hat es etwas gebracht?" | Schritt 10 |
| Quartalspflege | `references/04-pflege-im-quartal.md` |
| Tool kaufen, Agentur ersetzen, zued oder Peec | `references/05-werkzeug-oder-agentur.md` |

## Ablauf

Einzelheiten: `references/03-ablauf-im-detail.md`. Schritte 1 bis 5 haben dort dieselbe Nummer, Schritt 6 steht in `messung/`, Schritte 7 bis 10 sind dort die Abschnitte 6 bis 9.

1. **Vorrang klären.** Fehlen passende Anfragen oder eher Abschlüsse? GEO löst nur das erste Problem.
2. **Fakten einteilen:** freigegeben, offen, gesperrt. Vor jedem Text, sonst landet Ungeprüftes auf der Website. Dafür jetzt `anwendungen/<firma>.md` aus `vorlagen/bericht-vorlage.md` anlegen und bei jedem Schritt fortschreiben.
3. **Technik prüfen:** `noindex` je Seite und Unterdomain, alte Seiten im Index, 404, Text ohne JavaScript, robots.txt. Nur lesen, nichts ändern.
4. **Fragen holen,** am besten wörtlich aus Käufer- und Verkaufsgesprächen (Mom-Test-Tabelle in Abschnitt 4). Annahmen als Annahme kennzeichnen.
5. **Firmendatei anlegen:** `vorlagen/fragen-vorlage.json` nach `daten/firmen/<firma>.json`. Vorläufig festlegen, welche Fragen eine Seite bekommen und welche Vergleich bleiben. Endgültig nach den Proben, vor Runde 1.
6. **Probeläufe und Nullmessung,** erst nach Freigabe durch den Nutzer. Vorher `messung/00-messregeln.md` und `messung/01-messlauf.md` lesen.
7. **Auswerten:** Zahlen mit Spanne, Fundstellen lesen, meistzitierte fremde Seiten öffnen und vergleichen.
8. **Maßnahmenplan:** erst Sperren, dann vorhandene Seiten, dann neue Seiten, dann fremde Seiten. Bericht in `anwendungen/<firma>.md` fertigstellen.
9. **Seitengerüste** für zwei bis drei Fragen, bei denen es Quellenplätze gibt. Fehlendes als `[FEHLT: ...]`.
10. **Nachmessung** rund 8 Wochen nach der letzten neuen Seite: gleiche Fragen, gleiche Bedingungen. Vorher `daten/website-aenderungen.csv` lesen, dann `vergleich`.

Ohne Nullmessung gibt es kein Vorher. Deshalb vor dem Umbau von Seiten messen. Eine schwere technische Sperre trotzdem gleich beheben lassen und das Datum notieren.

## Messwerkzeug

Im Skillordner starten, mit `PYTHONIOENCODING=utf-8`. Kein Befehl ruft ChatGPT oder Google auf.

| Befehl | Zweck |
|---|---|
| `python messung/test_geo.py` | Zähler prüfen, vor jeder Messung |
| `python messung/geo.py adressen daten/firmen/<firma>.json` | Offene Läufe mit Adresse |
| `... adressen <firma.json> --proben`, dann `proben <firma.json>` | Probeläufe planen und ansehen |
| `... sammeln <firma.json> <protokoll.jsonl>` | Läufe aus der Messsitzung holen |
| `... pruefen <firma.json>` | Unvollständige Läufe finden |
| `... auswerten <firma.json> --fundstellen` | Zahlen, Spannen, Quellen, Textstellen |
| `... tabelle <firma.json>` | Läufe und Lücken in `daten/messtabelle.csv` |
| `... vergleich <firma.json> --vor <id> --nach <id>` | Null- gegen Nachmessung |

"Empfohlen" entscheidet nie das Skript. Volltext lesen, Urteil mit Grund unter `bewertung` in die Firmendatei.

## Regeln

**Messen**
- Messläufe nur starten, wenn der Nutzer sie für heute freigibt. Eine Anfrage nach Plan oder Auswertung ist keine Freigabe.
- Eine Firma je Tag, ein Tab. VPN, Standort und Anmeldung vorher notieren. Höchstens 24 Läufe je System und Tag, das ist ein Erfahrungswert.
- Bei Sperre, Captcha oder Anmeldezwang aufhören und nichts umgehen.
- Lücken bleiben Lücken und zählen nie als null Treffer.

**Aussagen**
- Jede Aussage ist belegt, eigene Beobachtung oder Vermutung und wird so gekennzeichnet.
- Eigene Messwerte immer mit Zahl der Läufe, Studienzahlen mit Stichprobe. Kein Unterschied ohne `vergleich`.

**Vertraulich**
- Wer mehrere Firmen betreut: Daten getrennt halten und nie in Texte einer anderen Firma übernehmen.
- In diese Datei, in `vorlagen/` und in die allgemeinen Regeln gehören keine Kundennamen, Gesprächsinhalte oder internen Zahlen.
- Keine Namen von Kunden der Firma und keine internen Zahlen in Fragen an ChatGPT oder Google. Der Name der Firma selbst steht nur in den Markenfragen.

**Nach außen**
- Nichts veröffentlichen, verschicken oder an Websites ändern ohne klares Ja.
- Rohdaten und alte Berichte nicht überschreiben. Korrekturen mit Datum ergänzen.
- Deutsch mit echten Umlauten, einfach erklärt. Texte für die Website in den eigenen Worten schreiben oder einsprechen und nur glätten.

## Was liegt wo?

| Pfad | Inhalt | Wann lesen |
|---|---|---|
| `references/02-fachliteratur.md` | Studien mit Beweiskraft, Mythen, offene Fragen. Lang: Abschnitte 1 bis 3 reichen meist | Bei jeder Aussage zur Wirkung |
| `references/03-ablauf-im-detail.md` | Checklisten, Felder der Firmendatei, Seitengerüst | Beim jeweiligen Schritt |
| `references/04-pflege-im-quartal.md` | Pflege | Einmal im Quartal |
| `references/05-werkzeug-oder-agentur.md` | Tool oder Agentur, Preise, Fragen an die Agentur, Testablauf | Vor jedem Kauf oder Agenturwechsel |
| `messung/` | Regeln, Messanleitung, Werkzeug, Test | Vor jeder Messung |
| `vorlagen/` | Fragendatei, Bericht | Neue Firma, Bericht |
| `daten/` | Messtabelle, Website-Änderungen, Firmendateien. Intern | Stand und Nachmessung |
| `anwendungen/` | Bericht und Rohdaten je Firma. Intern | Nur für die Firma, um die es geht |
