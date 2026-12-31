# Pflege einmal im Quartal

Aufwand rund ein halber Tag ohne Messläufe. Kein Automatismus: selbst anstoßen, zum Beispiel mit "GEO-Quartalspflege".

1. **Stand ansehen.** `daten/messtabelle.csv`: Welche Firma hat Lücken? Welche Nachmessung ist fällig? Termine stehen im Bericht der Firma.
2. **Website-Änderungen nachtragen.** Je Firma fragen oder prüfen, was seit dem letzten Mal live ging. Nur eintragen, was live geprüft ist, mit Datum. Geplantes gehört in den Bericht.
3. **Technik kurz prüfen:** `noindex`, 404, wichtigste Seiten, Index. Dauert je Firma wenige Minuten und findet die teuersten Fehler.
4. **Messwerkzeug testen:** `python messung/test_geo.py`. Schlägt er fehl, erst das Werkzeug prüfen.
5. **Nachmessen, wo es dran ist.** Nur nach Freigabe, eine Firma je Tag, nach `messung/00-messregeln.md`.
6. **Literatur auffrischen.** Gibt es neue Vorgaben von Google, OpenAI, Anthropic, Microsoft oder Perplexity zu Suche und Crawlern? Gibt es neue Studien zu B2B oder kleinen Firmen? In `02-fachliteratur.md` ergänzen, mit Datum und Beweiskraft. Alte Aussagen, die nicht mehr stimmen, dort korrigieren.
7. **Regeln nachziehen.** Neue Beobachtungen zu Tageslimits, Sperren oder geändertem Seitenaufbau in `messung/`. Nur eintragen, was gesehen wurde.
8. **Kurzer Bericht im Chat:** Was hat sich je Firma geändert, was ist deutlich, was ist Zufall, was ist als Nächstes dran?

## Tabellen

- `daten/messtabelle.csv`: nie von Hand ändern, das nächste `tabelle` überschreibt es. Urteile gehören in die Firmendatei unter `bewertung`.
- `daten/website-aenderungen.csv`: von Hand gepflegt. Spalten: Datum, Firma, Seite, Änderung, Live geprüft, Betrifft Fragen, Beleg.
- Beide Dateien nutzen Semikolon und öffnen sich in deutschem Excel. Vor dem Schreiben in Excel schließen.
- Beide enthalten Daten mehrerer Firmen und bleiben intern. An eine Firma geht nur ihr eigener Bericht.
