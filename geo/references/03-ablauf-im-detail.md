# Ablauf im Detail

Inhalt: 1 Vorrang, 2 Fakten, 3 Technik, 4 Fragen, 5 Firmendatei, 6 Auswertung, 7 Maßnahmen, 8 Seitengerüst, 9 Nachmessung, 10 Beweislage

## 1. Vorrang klären

GEO bringt nur etwas, wenn gefunden werden gerade das Problem ist. Drei Fragen vorab:

- Was bremst: zu wenige passende Anfragen, zu wenige Abschlüsse oder die Lieferung? Fehlen Abschlüsse, geht das Gespräch vor. Markenfragen können dann trotzdem helfen, denn sie zeigen, was ein Käufer kurz vor der Unterschrift liest.
- Suchen die Käufer so einen Anbieter überhaupt selbst? In Verkaufsgesprächen nachsehen, wie sie auf die Firma kamen.
- Ist klar, was verkauft wird, an wen und zu welchem Preisrahmen? Ohne das wird keine Seite gut.

Ergebnis in einem Satz: jetzt, später oder nur Technik und Markenfragen.

## 2. Fakten einteilen

Jetzt `anwendungen/<firma>.md` aus der Berichtsvorlage anlegen. Vorrang und Faktenliste kommen gleich hinein, der Rest füllt sich mit jedem Schritt. Vor dem ersten Satz für eine Seite eine Liste anlegen:

| Klasse | Bedeutung |
|---|---|
| freigegeben | Firma hat der öffentlichen Nutzung zugestimmt, Beleg vorhanden |
| offen | wahrscheinlich richtig, Freigabe oder Beleg fehlt. Daneben: wer klärt es |
| gesperrt | vertraulich, falsch, strittig oder von Dritten |

"Steht schon auf der Website" ist noch keine Freigabe. Namen, Zahlen und Zitate von Kunden der Firma sind offen, bis eine Zusage vorliegt.

## 3. Technik prüfen

Nur lesen, nichts ändern. Zuerst, weil eine gesperrte Seite durch keinen Text sichtbar wird.

- [ ] Alle Adressen aus Sitemap und Navigation: Status, Ziel der Weiterleitung, Titel, Canonical
- [ ] **`noindex` auf jeder wichtigen Seite und jeder Unterdomain**, im Quelltext und im Antwortkopf (`X-Robots-Tag`). Landingpages auf Unterdomains sind oft gesperrt, ohne dass es auf der Startseite auffällt
- [ ] robots.txt: Suchcrawler erlaubt? Getrennt von Trainingscrawlern betrachten
- [ ] Seite ohne JavaScript abrufen: Steht der Text im Quelltext?
- [ ] Mit und ohne www, http und https, Unterseiten einzeln
- [ ] Erfundene Adresse aufrufen: Kommt 404 oder fälschlich die Startseite mit 200?
- [ ] **Alte Seiten im Index:** `site:domain` sowie Marke plus Preis, Angebot, alter Produktname suchen, wegen der Messregeln nicht im Browser, in dem gemessen wird. Gefundene alte Seiten weiterleiten oder entfernen lassen
- [ ] Index bei Google, Bing und Brave. Zugang zu Search Console und Bing Webmaster Tools vorhanden?
- [ ] Meldet die Firma eine Änderung als erledigt: live nachprüfen, erst dann in `daten/website-aenderungen.csv` eintragen

`noindex` erklärt nicht alles: Eine fremde Liste mit `noindex` wurde am Messtag trotzdem zitiert, vermutlich aus einem alten Index.

Ist die Website nicht erreichbar oder die Adresse unklar: Technik als offen eintragen, Adresse erfragen, Rest vorbereiten.

```bash
curl -sIL https://beispiel.example/seite
curl -s https://beispiel.example/seite | grep -iE "noindex|<title|canonical"
```

## 4. Fragen finden

1. Mitschnitte von Verkaufsgesprächen, Mails, Formulare: Womit beginnen Käufer? Was fragen sie zu Preis, Dauer, Risiko, Alternativen? Wörtlich notieren, Fundstelle nur im internen Teil.
2. Suchdaten aus der Search Console, falls vorhanden.
3. Rest als Annahme kennzeichnen.

10 bis 20 Ideen sammeln, auf höchstens 12 Kandidaten kürzen, daraus 6 Kernfragen: vor allem Fragen, die zu einem Anbieter führen, dazu Kosten, Vergleich und Einwand. Fragen in den Worten der eigenen Website meiden, sie messen nur, ob die Startseite gelesen wurde. Keine Namen von Kunden der Firma und keine internen Zahlen in Fragen, denn sie gehen an fremde Systeme. Der Name der Firma selbst steht nur in den Markenfragen.

### Aus Käufergesprächen Fragen machen (Mom Test)

Der Mom Test fragt nach dem, was jemand wirklich getan hat. Meinungen und Pläne zählen nicht. So wird aus jeder Antwort Material:

| Frage im Gespräch | Was daraus wird |
|---|---|
| Wann hattest du das Problem zuletzt, was war los? | Musterkunde und lange Frage mit Lage und Kontext |
| Wie hast du nach einer Lösung gesucht, was hast du eingetippt? | Testfragen für die Messung |
| Wen hast du verglichen, wo hast du nachgelesen? | `anbieter` in der Firmendatei und fremde Seiten für Abschnitt 7, Punkt 4 |
| Was hat dich fast abgehalten? | Abschnitt zu Einwänden und Risiko |
| Was hast du bisher dafür bezahlt? | Abschnitt zum Preis |
| Was hat am Ende entschieden? | Kurze Antwort oben auf der Seite |

1. Aus jedem Transkript Fragen, Einwände und Zahlen wörtlich holen, mit Fundstelle. Prüfen, wer gesprochen hat: Nur Sätze des Käufers zählen.
2. Gleiches zusammenlegen und zählen, in wie vielen Gesprächen es vorkommt. Was öfter vorkommt, kommt nach vorn.
3. Für die Messung umformulieren, ohne Namen und interne Zahlen. Ein Mensch wählt aus.
4. Zitate auf der Website nur mit Freigabe. Bis dahin Klasse "offen".

Gibt es keine Käufergespräche, Verkaufsgespräche nehmen und das im Bericht sagen. Was das eigene Team über Käufer erzählt, ist eine Annahme.

Dann zwei Probeläufe je Kandidat und System. Bringt eine Frage weder Quellen noch Anbieter, lohnt dafür kurzfristig keine Seite.

## 5. Firmendatei

`vorlagen/fragen-vorlage.json` nach `daten/firmen/<firma>.json` kopieren.

| Feld | Bedeutung |
|---|---|
| `marken` | Eine oder mehrere. `namen` mit allen Schreibweisen, `personen`, `domains`, `google` für Sprache und Land |
| `nicht_gemeint` | Volle Namen fremder Firmen mit ähnlichem Namen |
| `anbieter` | Bekannte Wettbewerber. Darf leer bleiben, nach dem Lesen ergänzen |
| `fragen` | `kern` 1 zählt zur Messung, 0 ist Reserve und kommt nur in den Proben vor. `marke` nur bei mehreren Marken. Statt `fragen` geht `fragen_quelle` mit dem Pfad zu einer vorhandenen Datei |
| `messungen` | Je Null- und Nachmessung ein Eintrag. `id` beginnt mit Jahr und Monat. Vor der Freigabe den geplanten Tag eintragen und am ersten Messtag anpassen, danach nicht mehr ändern |
| `soll` | Geplante Läufe je System. Was davon fehlt, wird zur Lücke |
| `fragen_mit_seite` | Fragen, zu denen eine Seite kommt. Alle anderen Kernfragen sind Vergleich |
| `ausgeschlossen`, `hinweise` | Laufschlüssel und Grund |
| `luecken` | Grund für einzelne fehlende Läufe, zum Beispiel `"g-K6-7": "Tab abgestürzt"`. Sonst gilt `luecke` des Systems |
| `bewertung` | Gelesenes Urteil, zum Beispiel `"g-K1-3": {"empfohlen": "ja", "grund": "steht in der Auswahl"}` |

## 6. Auswertung

`auswerten --fundstellen`, dann lesen. Danach die drei bis fünf meistzitierten fremden Seiten öffnen und mit der eigenen vergleichen: Titel, Frage beantwortet, Länge, Preis, Belege, Datum. Das erklärt mehr als die eigene Seite allein.

Je Aussage im Bericht kennzeichnen:

- **belegt:** Studie oder Vorgabe eines Anbieters, mit Kürzel aus `02-fachliteratur.md`
- **eigene Beobachtung:** in unseren Läufen oder auf der Website gesehen, mit Zahl und Datum
- **Vermutung:** passt zu den Daten, ist aber nicht geprüft

## 7. Maßnahmen in dieser Reihenfolge

1. Technische Sperren beheben
2. Vorhandene passende Seiten verbessern: Titel, Antwort oben, Preisrahmen. Weniger Arbeit als neue Seiten
3. Zwei bis drei neue Seiten zu Kernfragen mit Quellenplatz
4. Auf fremden Seiten vorkommen: Verzeichnisse, Fachmedien, Podcasts, Partner. Zuerst dort, wo die Systeme in der Messung ihre Quellen holten
5. Herkunft neuer Anfragen erfassen: "Wo haben Sie zuerst gesucht?"

Lassen: llms.txt oder Schema als Hebel verkaufen, sich selbst auf Platz 1 einer Bestenliste setzen, viele fast gleiche Seiten, versteckte Anweisungen an die KI, Datum ohne neuen Inhalt ändern.

Nichts selbst veröffentlichen. Texte für die Website am besten einsprechen und nur glätten.

## 8. Seitengerüst

1. **Titel:** nah an der Frage des Käufers
2. **Kurze Antwort** in den ersten zwei bis drei Sätzen, für sich verständlich
3. **Für wen es passt und für wen nicht:** Branche, Größe, Lage
4. **So läuft es ab:** Schritte, Dauer
5. **Was es kostet:** Preisrahmen und was ihn verändert
6. **Welche Möglichkeiten es gibt:** auch selbst machen und andere Anbieter, fair beschrieben
7. **Belege:** eigene Zahlen und Fälle, nur aus der Klasse "freigegeben"
8. **Wer dahintersteht:** Person, Firma, Ort, Kategorie
9. **Nächster Schritt** und echtes Änderungsdatum

Fehlende Fakten als `[FEHLT: ...]` stehen lassen, nie erfinden.

## 9. Nachmessung

- Rund 8 Wochen nach Veröffentlichung der letzten geplanten Seite. Der Abstand ist ein Arbeitswert, keine Studienzahl.
- Neuer Eintrag unter `messungen`: den Eintrag der Nullmessung kopieren, `id` zum Beispiel `2030-04-nach`, `ausgeschlossen`, `luecken`, `hinweise` und `bewertung` leeren, `laeufe` auf `anwendungen/rohdaten/<firma>/messung-<id>/laeufe.json`. Fragen, `soll` und `fragen_mit_seite` bleiben gleich. Die Rolle "Seite geplant" meint auch nachher die Frage, zu der eine Seite gehört.
- Wurde absichtlich nur ein System gemessen, das andere aus `systeme` und `soll` nehmen. Dann füllt sich die Tabelle nicht mit Lücken, die niemand schließen will. Im Bericht steht, dass es fehlt.
- Liegt schon eine fertige Laufdatei vor, an den Pfad unter `laeufe` kopieren. Danach `pruefen`, `auswerten --fundstellen`, Urteile unter `bewertung`, `tabelle`, `vergleich`.
- Vorher `daten/website-aenderungen.csv` lesen: Was ging wann live, und lagen Läufe der Nullmessung schon nach einer Änderung? Fehlen die neuen Seiten in der Liste, erst live prüfen, das Datum erfragen und nachtragen. Ohne Datum lässt sich eine Änderung keiner Seite zuordnen.
- `python messung/geo.py vergleich daten/firmen/<firma>.json --vor <id> --nach <id>`
- Für die Seite spricht nur, wenn sich die Fragen mit Seite bewegen und die Vergleichsfragen gleich bleiben. Bewegen sich alle, hat sich vermutlich das System geändert.
- Kein deutlicher Unterschied heißt: nicht nachgewiesen. Es heißt nicht: wirkungslos.
- Lag eine Frage schon vorher bei 8 von 8, kann sie nicht mehr steigen und sagt nichts über die neue Seite.
- Ergebnis als neuen Abschnitt "Nachmessung vom <Datum>" im Bericht der Firma ergänzen, die Nullmessung bleibt stehen.

## 10. Beweislage in Kürze

| Aussage | Stand |
|---|---|
| Seite muss für Suchcrawler offen und im Index sein | belegt, stark |
| Seite muss genau die gestellte Frage beantworten | belegt, stark |
| Oft wiederholen, je System getrennt berichten | belegt, stark |
| Preis, klare Gliederung und aktuelle Inhalte helfen beim Zitat | belegt, mittel |
| Vorkommen auf fremden Seiten hängt mit Empfehlungen zusammen | belegt, mittel. Zusammenhang, keine bewiesene Ursache |
| llms.txt und nachgerüstetes Schema bringen mehr Zitate | widerlegt oder ohne Effekt |
| Anbieterfragen lösen fast immer eine Suche aus, Ratgeberfragen bei Google selten | eigene Beobachtung, wenige Fragen, ein Tag |
| Kleine Anbieter fehlen bei offenen Fragen meist | belegt in fremden Tests, passt zu den eigenen Messungen |
| Eine neue Seite bringt uns in die Antworten | Vermutung, bis eine Nachmessung es zeigt |
| GEO bringt Aufträge | nicht belegt, nie versprechen |

Kürzel, Zahlen und Grenzen stehen in `02-fachliteratur.md`, Abschnitte 1 bis 4.
