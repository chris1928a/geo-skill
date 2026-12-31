# Ein Messlauf Schritt für Schritt

Nur starten, wenn der Nutzer die Messung für heute freigegeben hat. Gemessen wird in seinem Chrome (`mcp__claude-in-chrome__*`), nicht über eine Programmierschnittstelle, weil deren Antworten andere Quellen zeigen.

1. `00-messregeln.md` lesen, Bedingungen in die Firmendatei eintragen. Rechnerlast ansehen. Keine fremden Programme beenden, keine fremden Tabs schließen.
2. `python messung/geo.py adressen daten/firmen/<firma>.json --runden 1-4` zeigt Schlüssel und Adressen der offenen Läufe. Markenfragen am Ende mit `--marke`.
3. Einen eigenen Tab öffnen. Je Lauf: Adresse aufrufen, 3-mal 10 Sekunden warten, Leser ausführen. Höchstens drei Läufe je `browser_batch`, sonst gehen Ergebnisse verloren.
4. Gültig ist ein Lauf, wenn `ok` 3 ist, die Frage oben steht, der Schluss da ist ("ChatGPT ist KI", bei Google "Weitere Informationen" oder "vorherigen Prompt") und nirgends "Onlinesuche läuft" steht. Sonst 10 Sekunden warten und nur den Leser noch einmal ausführen. Die Adresse nicht neu laden, das wäre ein weiterer Lauf.
5. Nach jeder Runde sammeln: `python messung/geo.py sammeln daten/firmen/<firma>.json <Pfad zum Sitzungsprotokoll>`. Das Protokoll ist die `.jsonl` der Sitzung, die gemessen hat, unter `~/.claude/projects/`. Vorhandene Läufe bleiben erhalten.
6. `pruefen`, dann `auswerten --fundstellen`. Unklare Läufe lesen und das Urteil unter `bewertung` eintragen, mit Grund.
7. `tabelle` schreibt Läufe und Lücken in `daten/messtabelle.csv`. Ein zweiter Aufruf ersetzt nur die Zeilen derselben Firma und Messung.
8. Eigenen Tab schließen. Stand notieren: Läufe heute, Lücken, Sperren, nächster Schritt.

## Leser

Nur `KEY` ersetzen, zum Beispiel durch `c-K1-1`. Läuft höchstens rund 28 Sekunden, denn längere Schleifen brechen nach 45 Sekunden ab.

```js
const G=location.host!='chatgpt.com',q=s=>[...document.querySelectorAll(s)],T=()=>{const x=(q(G?'[role=main]':'main')[0]||document.body).innerText,i=G?x.search(/Unterhaltung im KI-Modus|AI Mode conv/i):0;return i>0?x.slice(i):x};let a=0,s=0,i=20;while(i--&&s<3){const n=T().length;s=n==a&&n>700&&!q('[data-testid=stop-button]')[0]?s+1:0;a=n;await new Promise(r=>setTimeout(r,1400))}
({k:'KEY',ok:s,n:a,u:T().replace(/\s*\n\s*/g,' | ').match(/.{1,900}/g),l:[...new Set(q('main a[href^=http],[role=main] a[href^=http]').map(e=>e.href.split(/[?#]/)[0]).filter(h=>!/\.google\.|gstatic|openai|chatgpt|mapbox|openstreet/.test(h)))]})
```

Zeigt ChatGPT eine Landkarte und friert der Tab ein: Lauf unter `ausgeschlossen` mit Grund eintragen, Tab schließen, neuen öffnen. Ändert sich der Aufbau der Seiten, liefert der Leser zu kurze Texte. Dann erst den Leser reparieren, vorher nicht weitermessen.

## Schlüssel

`<System>-<Frage>-<Nummer>`: `c` ChatGPT, `g` Google KI-Modus, `p` Perplexity, `l` Claude, `m` Gemini. Ein Kürzel, das in der Firmendatei nicht unter `systeme` steht, gilt als Probe und wird nicht gewertet. Für Perplexity, Claude und Gemini gibt `adressen` nur die Frage aus, der Leser oben ist dort nicht getestet.
