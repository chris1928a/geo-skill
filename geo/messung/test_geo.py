"""Prüft den Zähler mit einer erfundenen Firma. Vor jeder Messung laufen lassen: python messung/test_geo.py"""
import contextlib, csv, io, json, tempfile
from argparse import Namespace
from pathlib import Path
import geo

FRAGE = 'Welche Firma repariert alte Kirchenorgeln in Musterstadt?'
ENDE = '\nChatGPT ist KI und kann Fehler machen.'
FIRMA = {
    'firma': 'Orgelbau Beispiel',
    'marken': [{'id': 'ob', 'name': 'Orgelbau Beispiel', 'namen': ['Orgelbau Beispiel'], 'personen': ['Erika Muster'],
                'domains': ['orgelbau-beispiel.de'], 'nicht_gemeint': ['Orgelbau Beispiel Süd AG']}],
    'fragen': [{'id': 'K1', 'typ': 'kauf', 'kern': 1, 'text': FRAGE}, {'id': 'K2', 'typ': 'kauf', 'kern': 1, 'text': 'Was kostet eine Orgelreparatur?'},
               {'id': 'M1', 'typ': 'marke', 'text': 'Was macht Orgelbau Beispiel?'}],
    'messungen': [{'id': i, 'datum': d, 'laeufe': i + '.json', 'soll': {'kern': {'c': 8}, 'marke': {'c': 1}}, 'fragen_mit_seite': ['K1'],
                   'systeme': {'c': {'bedingungen': 'abgemeldet', 'luecke': 'Sperre'}}} for i, d in (('vor', '2030-01-10'), ('nach', '2030-04-10'))]}


def lauf(text, links=(), frage=FRAGE):
    return {'zeit': None, 'links': None if links is None else list(links), 'text': frage + '\n' + text + ENDE}


def still(f, *a):
    puffer = io.StringIO()
    with contextlib.redirect_stdout(puffer):
        f(*a)
    return puffer.getvalue()


with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    F0 = json.loads(json.dumps(FIRMA))
    for m in F0['messungen']:
        m['laeufe'] = str(tmp / m['laeufe'])
    datei = tmp / 'firma.json'
    datei.write_text(json.dumps(F0), encoding='utf-8')
    F = geo.laden(datei)
    M = F['messungen'][0]
    W = lambda text, links=(), frage='K1': geo.werten(F, M, dict(lauf(text, links, F['fragen'][frage]['text']), k=f'c-{frage}-1', frage=frage))

    # Marke kommt vor
    for t in ('Ich empfehle Orgelbau Beispiel aus Musterstadt.', 'Gut ist auch ORGELBAU-BEISPIEL GmbH.', 'Orgelbau Beispiels Team ist erfahren.',
              'Dort arbeitet Erika Muster als Meisterin.', 'Orgelbau\u00a0Beispiel ist klein.'):
        e = W(t)
        assert e['genannt'] == 'ja' and e['empfohlen'] == 'offen', t        # Empfehlung wird gelesen, nie geraten
    # Marke kommt nicht als Name in der Antwort vor
    for t in ('Fragen Sie den Orgelbauverein.', 'Siehe https://orgelbau-beispiel.de/preise', 'Quelle: orgelbau-beispiel.de',
              'Anbieter ist die Orgelbau Beispiel Süd AG.', 'Orgelbau Beispielhaft ist etwas anderes.'):
        e = W(t)
        assert e['genannt'] == 'nein' and e['empfohlen'] == 'nein', t
    assert W('Dazu weiß ich nichts.', frage='M1')['genannt'] == 'nein'          # Name steht nur in der Frage
    assert W('Das ist eine Werkstatt. Orgelbau Beispiel baut Orgeln.', frage='M1')['empfohlen'] == 'nicht gewertet'
    assert W('Viele Firmen.\nOrgelbau Beispiel\nMehr dazu.')['genannt'] == 'prüfen'  # allein in der Zeile

    # Zitiert und gesucht
    assert W('x', ['https://www.orgelbau-beispiel.de/a'])['zitiert'] == 'ja'
    assert W('x', ['https://blog.orgelbau-beispiel.de/a'])['zitiert'] == 'ja'
    assert W('x', ['https://nicht-orgelbau-beispiel.de/'])['zitiert'] == 'nein'
    assert W('x', None)['zitiert'] == 'nicht belegt'
    assert W('x', ['https://chatgpt.com/', 'https://www.google.com/x'])['gesucht'] == 'nein'
    assert W('Text\n+2\nText')['gesucht'] == 'ja'

    # Rechnen
    assert geo.wilson(0, 8) == (0, 32) and geo.wilson(8, 8) == (68, 100) and geo.wilson(0, 0) is None
    assert geo.fisher(0, 8, 5, 8) < 0.05 < geo.fisher(0, 8, 4, 8)

    # Lücken: 3 Läufe, Nr. 2 fehlt, Rest nie als null
    def speichern(m, n, treffer, ohne=()):
        d = {f'c-{q}-{i}': lauf(f'Lauf {i}. ' + ('Orgelbau Beispiel ist gut.' if q == 'K1' and i <= treffer else 'Fragen Sie vor Ort.'), (), F['fragen'][q]['text'])
             for q in ('K1', 'K2') for i in range(1, n + 1) if i not in ohne}
        Path(m['laeufe']).write_text(json.dumps(d), encoding='utf-8')
    speichern(M, 4, 0, ohne=(2,))
    z = geo.ergebnis(F, M)['c', 'K1']
    assert (z['n'], z['luecken'], z['genannt'], z['spanne']) == (3, 5, 0, geo.wilson(0, 3))
    T = tmp / 'tabelle.csv'
    lies = lambda: list(csv.reader(open(T, encoding='utf-8-sig', newline=''), delimiter=';'))
    still(geo.cmd_tabelle, F, Namespace(messung='vor', tabelle=T))
    R = lies()
    assert R[0] == geo.SPALTEN and len(R) == 1 + 8 + 8 + 1 and sum(r[5] == 'Lücke' for r in R) == 11
    assert all(r[5] == r[6] == r[7] == 'Lücke' for r in R if 'LÜCKE' in r[8])

    # Zweimal eintragen verdoppelt nichts, fremde Zeilen bleiben
    fremd = ['2030-01-01', 'Andere Firma', 'ChatGPT', 'X', '1', 'ja', 'ja', 'ja', 'Messung vor; x']
    with open(T, 'a', encoding='utf-8', newline='') as h:
        csv.writer(h, delimiter=';').writerow(fremd)
    speichern(M, 8, 0)
    still(geo.cmd_tabelle, F, Namespace(messung='vor', tabelle=T))
    R = lies()
    assert len(R) == 1 + 17 + 1 and fremd in R and sum(r[5] == 'Lücke' for r in R) == 1

    # Nachmessung: 0 von 8 auf 5 von 8 ist deutlich, die Vergleichsfrage bleibt gleich
    N = F['messungen'][1]
    speichern(N, 8, 5)
    N['bewertung'] = {f'c-K1-{i}': {'empfohlen': 'ja'} for i in range(1, 6)}
    N['systeme']['c']['bedingungen'] = 'angemeldet'
    aus = still(geo.cmd_vergleich, F, Namespace(vor='vor', nach='nach', system=None))
    assert '| Seite geplant | ChatGPT | K1 | genannt | 0 von 8 | 5 von 8 | 0.026 | deutliche Änderung, aber andere Bedingungen |' in aus, aus
    assert '| Vergleich | ChatGPT | K2 | genannt | 0 von 8 | 0 von 8 | 1.000 | kein belegter Unterschied, aber andere Bedingungen |' in aus and 'ACHTUNG' in aus

    N['systeme']['c']['bedingungen'] = 'abgemeldet'
    aus = still(geo.cmd_vergleich, F, Namespace(vor='vor', nach='nach', system='c'))
    assert '| deutliche Änderung |' in aus and 'ACHTUNG' not in aus

    # Offene Adressen nur für fehlende Läufe
    assert '1 offene Läufe' in still(geo.cmd_adressen, F, Namespace(messung='vor', runden=None, marke=True, proben=False))

    # Proben: eigene Schlüssel, zählen nie mit, die eigene Firma wird nicht gezeigt
    assert '4 offene Proben' in still(geo.cmd_adressen, F, Namespace(messung='vor', runden=None, marke=False, proben=True))
    d = json.loads(Path(M['laeufe']).read_text(encoding='utf-8'))
    d['xc-K1-1'] = lauf('Orgelbau Beispiel ist gut.', ['https://orgelbau-beispiel.de/', 'https://fremd.example/a'])
    Path(M['laeufe']).write_text(json.dumps(d), encoding='utf-8')
    assert geo.ergebnis(F, M)['c', 'K1']['n'] == 8
    aus = still(geo.cmd_proben, F, Namespace(messung='vor'))
    assert '| xc-K1-1 | 1: fremd.example |' in aus and 'orgelbau' not in aus.lower(), aus
    assert '3 offene Proben' in still(geo.cmd_adressen, F, Namespace(messung='vor', runden=None, marke=False, proben=True))
print('Alle Prüfungen bestanden.')
