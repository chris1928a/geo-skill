# Messregeln für alle Firmen

Vor dem ersten Lauf lesen. Die Regeln stehen vor der Messung fest und werden danach nicht passend gemacht. Abweichungen kommen mit Datum in die Firmendatei.

## Was gezählt wird

| Wort | Bedeutung | Wer entscheidet |
|---|---|---|
| genannt | Name der Firma oder einer hinterlegten Person steht im Antworttext und meint die Firma. Frage, Links, nackte Domains und reine Quellenkarten zählen nicht | Skript, unklare Fälle meldet es als "prüfen" |
| zitiert | Eine Seite der eigenen Domain samt Unterdomains ist als Quelle verlinkt | Skript |
| empfohlen | Die Firma steht in der Auswahl der Anbieter oder im Schlussrat. Eine Randbemerkung wie "auch X ist möglich" zählt, wird im Grund aber als schwach vermerkt. Nur als Quelle eines Tipps erwähnt zählt nicht | **Mensch oder Claude liest den Volltext**, das Skript rät nie |
| gesucht | Mindestens eine verlinkte Quelle oder eine sichtbare Quellenmarke. Zeigt, ob eine Seite hier überhaupt zitiert werden kann | Skript, bei Zweifel lesen |

- Mögliche Werte: ja, nein, nicht belegt, Lücke. Bei Markenfragen ist "empfohlen" nicht gewertet, weil der Name schon in der Frage steht.
- **Eine Lücke ist kein Nulltreffer.** Fehlende, abgebrochene und gesperrte Läufe stehen als Lücke in der Tabelle und fehlen in jeder Rechnung.
- **0 von 8 heißt 0 bis 32 Prozent.** Die Spanne (Wilson, 95 Prozent) steht immer dabei. Kein "wir sind auf Platz 3".
- Vorher gegen nachher: 0 von 8 auf 5 von 8 ist deutlich. 0 von 8 auf 4 von 8 reicht noch nicht.

## Fragen

- 6 Kernfragen, je 8 Läufe in jedem System. Dazu 3 Markenfragen, je 1 bis 2 Läufe.
- Fragen in den Worten der Käufer, am besten aus Verkaufsgesprächen. Fehlenden Zusammenhang wie Branche und Lage ergänzen, die Wortwahl lassen. Die Herkunft bleibt dann "Gespräch, ergänzt". Herkunft je Frage notieren: Gespräch, Suchdaten oder Annahme. Übersetzte Fragen sind Annahmen.
- **Vor der Messung festlegen:** Welche Fragen bekommen eine Seite, welche bleiben als Vergleich ohne neue Seite (mindestens zwei, möglichst von derselben Art, also Kauffrage zu Kauffrage)? Die Einteilung ist nach den Proben endgültig, vor Runde 1. Zeigt eine Frage mit geplanter Seite in den Proben keine Quellen, die Reserve nehmen. Ohne Vergleich lässt sich eine Änderung am System nicht von einer Wirkung der Seite trennen.
- Je Kandidat zwei Probeläufe je System. Ausgewählt wird nur danach, ob Quellen oder Anbieter vorkommen, nie danach, ob die eigene Firma vorkommt. Proben zählen nicht mit und heißen `xc-K1-1` (ChatGPT) oder `xg-K1-1` (Google). `adressen --proben` listet sie, `proben` zeigt Quellen und Anbieter ohne die eigene Firma.
- Danach wird keine Frage mehr getauscht. Der Wortlaut bleibt auch in der Nachmessung gleich.

## Bedingungen

Vor dem ersten Lauf notieren: Datum, Standort, VPN mit Ausgangsland, angemeldet oder abgemeldet je System, Sprache und Land bei Google (`hl`, `gl`).

- Neue Firma: ChatGPT abgemeldet. Google abgemeldet, wenn es geht.
- Nachmessung: **dieselben Bedingungen wie in der Nullmessung dieser Firma.** Geht das nicht, die Abweichung eintragen. Das Ergebnis ist dann ein Hinweis und kein Nachweis, denn die Bedingung kann den Unterschied allein erklären. Steht im alten Bericht eine andere Planung, gilt diese Regel.
- Kunden im Ausland: Ein deutscher Anschluss zeigt nicht, was sie sehen. Mindestens dazuschreiben.
- Fremde Konten nie an- oder abmelden, VPN nie ohne Rückfrage umstellen.

## Ablauf

1. **Eine Firma je Tag, ein Tab, eine Sitzung.** Misst schon jemand, warten.
2. Rundenweise: jede Runde stellt jede Kernfrage einmal. So hat nach einem Abbruch jede Frage etwa gleich viele Läufe.
3. Je Lauf ein neuer Chat. Kernfragen vor Markenfragen. Bis dahin auch keine Suche nach der Marke in diesem Browser. Die Suche nach alten Seiten aus der Technikprüfung deshalb per Websuche ohne Chrome machen oder nach den Kernfragen.
4. Volltext und Links jedes Laufs speichern, nach jeder Runde.
5. Prüfseite, Captcha, "Anmelden, um fortzufahren" oder Limit: dieses System für heute beenden. Nichts anklicken, nichts umgehen, kein zweiter Versuch am selben Tag. Den Rest als Lücke mit Grund eintragen und einen neuen Tag vorschlagen.

## Wie viele Läufe am Tag?

**Vorsichtige Vorgabe: höchstens 24 Läufe je System und Tag**, also 4 volle Runden mit 6 Fragen. Proben, Fehlversuche, Wiederholungen und Läufe für andere Firmen zählen mit. Für eine komplette Nullmessung vier Tage einplanen: einen für Proben (höchstens 12 Fragen mit je 2 Proben), zwei für Kernfragen, einen für Markenfragen und Reste.

Das ist ein **Erfahrungswert, keine bekannte Grenze der Anbieter**. An einem Testtag kamen Sperren mal nach rund 40 Läufen, mal erst später. Eigene Beobachtungen mit Datum hier ergänzen. Sind an einem Tag doch mehr Läufe entstanden, zählen sie, wenn `pruefen` sie als vollständig zeigt.

## Vor der Auswertung

- `python messung/test_geo.py` muss bestehen. Bei erwarteten null Treffern fällt ein kaputter Zähler sonst niemandem auf.
- `pruefen` laufen lassen, danach je System zwei bis drei Volltexte selbst lesen.
- Jede Fundstelle im Zusammenhang lesen. Gleichnamige fremde Firmen unter `nicht_gemeint` eintragen.
- Privaten Verlauf aus der Seitenleiste vor dem Speichern entfernen.
