"""GEO-Messwerkzeug für alle Firmen. Je Firma genügt eine Fragendatei (Vorlage: vorlagen/fragen-vorlage.json).

  python geo.py adressen   <firma.json> [--messung ID] [--runden 1-4] [--marke | --proben]   Offene Läufe mit Adressen
  python geo.py proben     <firma.json> [--messung ID]                            Quellen und Anbieter der Probeläufe
  python geo.py sammeln    <firma.json> <protokoll.jsonl> [--messung ID]          Läufe aus dem Sitzungsprotokoll holen
  python geo.py pruefen    <firma.json> [--messung ID]                            Ist jeder Lauf vollständig?
  python geo.py auswerten  <firma.json> [--messung ID] [--fundstellen]            Zählen, Spannen, Quellen
  python geo.py tabelle    <firma.json> [--messung ID] [--tabelle PFAD]           Läufe und Lücken in die Messtabelle
  python geo.py vergleich  <firma.json> --vor ID --nach ID [--system g]           Nullmessung gegen Nachmessung

Ohne --messung gilt die letzte Messung in der Datei. Nichts hier ruft ChatGPT oder Google auf.
"""
import argparse, csv, glob, hashlib, json, math, os, re, sys, tempfile
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from urllib.parse import quote, urlparse

SKILL = Path(__file__).resolve().parent.parent
TABELLE = SKILL / 'daten' / 'messtabelle.csv'
SPALTEN = ['Datum', 'Firma', 'System', 'Frage', 'Lauf', 'genannt', 'zitiert', 'empfohlen', 'Bedingungen']
SYSTEME = {'c': 'ChatGPT', 'g': 'Google KI-Modus', 'p': 'Perplexity', 'l': 'Claude', 'm': 'Gemini'}
KEINE_QUELLE = re.compile(r'(^|\.)(google\.[a-z.]+|gstatic\.com|mapbox\.com|openstreetmap\.org|openai\.com|chatgpt\.com|bing\.com)$')
SCHLUESSEL = re.compile(r'([a-z]{1,2})-(.+)-(\d+)')
ENDE = re.compile(r'ChatGPT ist KI|ChatGPT can make mistakes|vorherigen Prompt|previous prompt|Weitere Informationen|Learn more', re.I)


# ---------- Laden ----------

def pfad(p):
    p = Path(p)
    return p if p.is_absolute() else SKILL / p


def laden(datei):
    F = json.loads(Path(datei).read_text(encoding='utf-8'))
    if F.get('fragen_quelle'):
        F['fragen'] = json.loads(pfad(F['fragen_quelle']).read_text(encoding='utf-8'))['fragen']
    fragen = {}
    for f in F['fragen']:
        f['art'] = 'marke' if f.get('typ') == 'marke' else 'kern' if f.get('kern') else 'weitere'
        f.setdefault('marke', F['marken'][0]['id'])
        f.setdefault('google', next((m['google'] for m in F['marken'] if m['id'] == f['marke'] and m.get('google')), 'hl=de&gl=de'))
        if f['id'] in fragen:
            sys.exit(f"Frage {f['id']} steht doppelt in der Fragendatei")
        fragen[f['id']] = f
    F['fragen'] = fragen
    F['marken'] = {m['id']: m for m in F['marken']}
    for f in fragen.values():
        if f['marke'] not in F['marken']:
            sys.exit(f"Frage {f['id']}: Marke {f['marke']} fehlt unter marken")
    return F


def messung(F, mid=None):
    M = F['messungen']
    for m in M:
        if m['id'] == mid or (mid is None and m is M[-1]):
            return m
    sys.exit(f"Messung {mid} gibt es nicht. Vorhanden: {', '.join(m['id'] for m in M)}")


def laeufe(F, M):
    """Gewertete Läufe. Proben (unbekanntes Systemkürzel) und ausgeschlossene Läufe bleiben draußen."""
    p = pfad(M['laeufe'])
    roh = json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}
    gut, proben = {}, []
    for k, r in roh.items():
        m = SCHLUESSEL.fullmatch(k)
        if not m or m[1] not in M['systeme']:
            proben.append(k)
        elif m[2] not in F['fragen']:
            print(f'WARNUNG: {k} gehört zu keiner Frage der Fragendatei, nicht gewertet')
        elif k not in M.get('ausgeschlossen', {}):
            gut[k] = dict(r, k=k, system=m[1], frage=m[2], nr=int(m[3]))
    return gut, proben


# ---------- Zählen ----------

def namensmuster(namen):
    teile = [r'[\s\-\u00ad]*'.join(re.escape(w) for w in re.split(r'[\s\-]+', n) if w) for n in namen if n]
    return re.compile(r'(?<!\w)(?:' + '|'.join(teile) + r")s?(?!\w)", re.I) if teile else None


def ohne_frage(text, frage):
    """Entfernt die Frage überall, wo sie wörtlich steht. ChatGPT zeigt sie einmal, Google bis zu dreimal."""
    worte = re.findall(r'\w+', frage)
    return re.sub(r'\W+'.join(worte) + r'\W?', ' ', text, flags=re.I) if worte else text


def antworttext(r, frage):
    t = re.split(r'\nQUELLEN\n', r.get('text') or '')[0]
    t = ohne_frage(t, frage)
    t = re.sub(r'https?://\S+', ' ', t)
    return re.sub(r'(?<![\w@])(?:[\w-]+\.)+[a-z]{2,10}(?:/\S*)?(?!\w)', ' ', t)     # nackte Domains zählen nicht als Name


def fundstellen(text, muster, ausnahmen=()):
    """Liefert (sicher, unsicher). Unsicher: Der Name steht allein in der Zeile, das kann eine Quellenkarte sein."""
    for a in ausnahmen:
        text = re.sub(re.escape(a), ' ', text, flags=re.I)
    sicher, unsicher = [], []
    for m in muster.finditer(text) if muster else ():
        a, b = text.rfind('\n', 0, m.start()) + 1, text.find('\n', m.end())
        zeile = text[a:b if b >= 0 else None].strip()
        allein = not re.search(r'\w', muster.sub('', zeile))
        (unsicher if allein else sicher).append(text[max(0, m.start() - 70):m.end() + 90].replace('\n', ' ').strip())
    return sicher, unsicher


def host(u):
    return re.sub(r'^www\.', '', (urlparse(u).hostname or '').lower())


def gehoert(u, domains):
    return any(host(u) == d or host(u).endswith('.' + d) for d in domains)


def fremdquellen(links):
    return {host(u) for u in links or [] if host(u) and not KEINE_QUELLE.search(host(u))}


def werten(F, M, r):
    f = F['fragen'][r['frage']]
    marke = F['marken'][f['marke']]
    b = dict(M.get('bewertung', {}).get(r['k'], {}))
    e = {'hinweise': [], 'stellen': [], 'kreuz': []}
    if r.get('text'):
        t = antworttext(r, f['text'])
        s, u = fundstellen(t, namensmuster(marke['namen'] + marke.get('personen', [])), marke.get('nicht_gemeint', []))
        e['genannt'], e['stellen'] = 'ja' if s else 'prüfen' if u else 'nein', s or u
        if not s and u:
            e['hinweise'].append('Name steht nur allein in einer Zeile, Quellenkarte oder Nennung prüfen')
        for mid, m in F['marken'].items():
            if mid != f['marke']:
                s2, u2 = fundstellen(t, namensmuster(m['namen']), m.get('nicht_gemeint', []))
                if s2 or u2:
                    e['kreuz'].append(m['name'])
    else:
        g = r.get('genannt_uebernommen')
        e['genannt'] = 'nicht belegt' if g is None else 'ja' if g else 'nein'
        e['hinweise'].append('kein Volltext, genannt aus der damaligen Lesung übernommen')
    links = r.get('links')
    e['zitiert'] = 'nicht belegt' if links is None else 'ja' if any(gehoert(u, marke['domains']) for u in links) else 'nein'
    e['kanaele'] = [u for u in links or [] if any(k in u for k in marke.get('eigene_kanaele', []))]
    e['quellen'] = fremdquellen(links)
    # sichere Untergrenze: Link vorhanden. Sonst zählt die sichtbare Quellenmarke "+1" oder das gelesene Urteil.
    e['gesucht'] = 'ja' if e['quellen'] or re.search(r'^\+\d+$', r.get('text') or '', re.M) else 'nein'
    for feld in ('genannt', 'zitiert', 'gesucht'):
        if feld in b:
            e[feld] = b[feld]
    e['empfohlen'] = b.get('empfohlen') or ('nicht gewertet' if f['art'] == 'marke' else 'nein' if e['genannt'] == 'nein' else 'offen')
    if b.get('grund'):
        e['hinweise'].append(b['grund'])
    if r['k'] in M.get('hinweise', {}):
        e['hinweise'].append(M['hinweise'][r['k']])
    return e


def wilson(k, n, z=1.96):
    if not n:
        return None
    p, d = k / n, 1 + z * z / n
    m, h = (p + z * z / 2 / n) / d, z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / d
    return round(max(0, m - h) * 100), round(min(1, m + h) * 100)


def fisher(a, n1, b, n2):
    """Zweiseitiger exakter Test: Wie leicht entsteht so ein Unterschied durch Zufall?"""
    N, K = n1 + n2, a + b
    P = lambda x: math.comb(n1, x) * math.comb(n2, K - x) / math.comb(N, K)
    return min(1.0, sum(P(x) for x in range(max(0, K - n2), min(K, n1) + 1) if P(x) <= P(a) * (1 + 1e-9)))


def ergebnis(F, M):
    """Je (System, Frage): Zahlen und Quellen. Lücken stehen getrennt und zählen nie als null."""
    L, _ = laeufe(F, M)
    gruppen = defaultdict(list)
    for k, r in L.items():
        gruppen[r['system'], r['frage']].append((r, werten(F, M, r)))
    out = {}
    for s in M['systeme']:
        for q, f in F['fragen'].items():
            g = gruppen.get((s, q), [])
            soll = soll_laeufe(M, f, s)
            if not g and not soll:
                continue
            z = {'n': len(g), 'soll': soll, 'luecken': len(luecken(F, M, L, s, q)), 'art': f['art'], 'rolle': rolle(M, f)}
            for feld in ('genannt', 'zitiert', 'empfohlen', 'gesucht'):
                z[feld] = sum(e[feld] == 'ja' for _, e in g)
                z[feld + '_offen'] = sum(e[feld] not in ('ja', 'nein') for _, e in g)
            z['mit_link'] = sum(bool(e['quellen']) for _, e in g)
            z['kreuz'] = sum(bool(e['kreuz']) for _, e in g)
            z['spanne'] = wilson(z['genannt'], z['n'] - z['genannt_offen'])
            z['quellen'] = Counter(d for _, e in g for d in e['quellen']).most_common()
            if F.get('anbieter'):
                z['anbieter'] = Counter(a for r, _ in g for a in F['anbieter'] if a.lower() in antworttext(r, f['text']).lower()).most_common()
            z['laeufe'] = g
            out[s, q] = z
    return out


def rolle(M, f):
    if f['art'] == 'marke':
        return 'Markenfrage'
    return 'Seite geplant' if f['id'] in M.get('fragen_mit_seite', []) else 'Vergleich'


def soll_laeufe(M, f, s):
    if M.get('fragen') and f['id'] not in M['fragen']:
        return 0
    return M.get('soll', {}).get(f['art'], {}).get(s, 0)


def luecken(F, M, L, s, q):
    da = {r['nr'] for r in L.values() if (r['system'], r['frage']) == (s, q)}
    return [i for i in range(1, soll_laeufe(M, F['fragen'][q], s) + 1) if i not in da]


# ---------- Befehle ----------

def adresse(s, f):
    s, q = s[-1], quote(f['text'], safe='')                       # xc und xg sind Proben für c und g
    if s == 'c':
        return 'https://chatgpt.com/?q=' + q
    if s == 'g':
        return f"https://www.google.com/search?udm=50&{f['google']}&q={q}"
    return f"Frage von Hand in {SYSTEME.get(s, s)} eingeben: {f['text']}"


def cmd_adressen(F, a):
    M = messung(F, a.messung)
    if a.proben:
        da, n = set(laeufe(F, M)[1]), 0
        for s in M['systeme']:
            for i in (1, 2):
                for q, f in F['fragen'].items():
                    if f['art'] != 'marke' and f'x{s}-{q}-{i}' not in da:
                        n += 1
                        print(f'- x{s}-{q}-{i} | {SYSTEME.get(s, s)} | Probe {i}\n  {adresse(s, f)}')
        return print(f'\n{n} offene Proben. Sie zählen beim Tageslimit mit.')
    art = 'marke' if a.marke else 'kern'
    L, _ = laeufe(F, M)
    von, _, bis = (a.runden or '1-99').partition('-')
    offen = 0
    for s in M['systeme']:
        for i in range(int(von), int(bis or von) + 1):
            for q, f in F['fragen'].items():
                if f['art'] == art and i in luecken(F, M, L, s, q):
                    offen += 1
                    print(f'- {s}-{q}-{i} | {SYSTEME.get(s, s)} | Runde {i}\n  {adresse(s, f)}')
    print(f'\n{offen} offene Läufe. Tageslimit und Abbruchregeln: messung/00-messregeln.md')


def cmd_proben(F, a):
    """Zeigt nur, ob es Quellen und Anbieter gibt. Die eigene Firma bleibt draußen, sonst wählt man die Fragen passend aus."""
    M = messung(F, a.messung)
    p = pfad(M['laeufe'])
    roh = json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}
    eigene = [d for m in F['marken'].values() for d in m['domains']]
    print('| Probe | Quellen | Quellenmarke im Text | bekannte Anbieter im Text |\n|---|---|---|---|')
    for k in sorted(laeufe(F, M)[1]):
        m = SCHLUESSEL.fullmatch(k)
        if not m or m[2] not in F['fragen']:
            continue
        r, f = roh[k], F['fragen'][m[2]]
        q = sorted(fremdquellen([u for u in r.get('links') or [] if not gehoert(u, eigene)]))
        t = antworttext(r, f['text']).lower()
        b = [x for x in F.get('anbieter', []) if x.lower() in t]
        print(f"| {k} | {len(q)}: {', '.join(q[:6])} | {'ja' if re.search(r'^\+\d+$', r.get('text') or '', re.M) else 'nein'} | {', '.join(b) or 'keine aus der Liste'} |")
    print('\nBei "keine aus der Liste" den Text lesen, es können neue Anbieter darin stehen.')


def texte(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, (dict, list)):
        for v in o.values() if isinstance(o, dict) else o:
            yield from texte(v)


def protokoll(p):
    p = Path(p)
    if not p.is_file():
        sys.exit(f'Protokoll fehlt: {p}')
    S = str(p.with_suffix(''))
    for f in [str(p)] + glob.glob(S + '/subagents/**/*.jsonl', recursive=True):
        with open(f, encoding='utf-8', errors='replace') as h:
            for z in h:
                try:
                    o = json.loads(z)
                except ValueError:
                    continue
                if o.get('type') == 'user':                       # nur Werkzeugergebnisse, nicht der eigene Code
                    for s in texte((o.get('message') or {}).get('content')):
                        yield o.get('timestamp'), s
    for f in glob.glob(S + '/tool-results/*'):
        if os.path.isfile(f):
            yield None, Path(f).read_text(encoding='utf-8', errors='replace')


def cmd_sammeln(F, a):
    M, dec = messung(F, a.messung), json.JSONDecoder()
    ziel = pfad(M['laeufe'])
    runs = json.loads(ziel.read_text(encoding='utf-8')) if ziel.exists() else {}
    vorher, uebersprungen = set(runs), {}
    for ts, s in protokoll(a.protokoll):
        for m in re.finditer(r'\{\s*"', s):
            try:
                d, _ = dec.raw_decode(s[m.start():])
            except ValueError:
                continue
            k = str(d.get('k') or d.get('lauf') or '') if isinstance(d, dict) else ''
            t = SCHLUESSEL.fullmatch(k)
            if not t or t[2] not in F['fragen']:
                continue
            # u, l, k gibt der Leser aus messung/01-messlauf.md aus. Die anderen Namen stammen aus älteren Protokollen.
            x = ''.join(d.get('u') or []) or d.get('t') or [v for a in ('zeilen', 'z1', 'z2', 'z3') for v in (d.get(a) or [])]
            x = ('\n'.join(x) if isinstance(x, list) else str(x)).replace(' | ', '\n')
            i = re.search(r'Unterhaltung im KI-Modus|AI Mode conversation', x, re.I)
            x = x[i.start():] if i else x                          # Seitenleiste und Verlauf weglassen
            if len(x) < 700:
                uebersprungen[k] = len(x)
                continue
            if k in runs and len(runs[k].get('text') or '') >= len(x):
                continue
            runs[k] = dict(k=k, zeit=ts or runs.get(k, {}).get('zeit'), n=d.get('n') or d.get('laenge') or len(x), ok=d.get('ok', d.get('stabil')), links=d.get('l') or d.get('links') or [], text=x)
    for k, n in uebersprungen.items():
        if k not in runs:
            print(f'zu kurz, nicht gespeichert: {k} ({n} Zeichen)')
    ziel.parent.mkdir(parents=True, exist_ok=True)
    schreiben(ziel, json.dumps(runs, ensure_ascii=False, indent=1))
    (ziel.parent / 'volltext').mkdir(exist_ok=True)
    for k in runs:
        r = runs[k]
        (ziel.parent / 'volltext' / f'{k}.txt').write_text(f"{k} | {r.get('zeit')}\n\n{r['text']}\n\nQUELLEN\n" + '\n'.join(r.get('links') or []), encoding='utf-8')
    print(f'{len(runs)} Läufe gespeichert, neu: {len(set(runs) - vorher)}. Ziel: {ziel}')
    privat = [k for k, r in runs.items() if re.search(r'Notebooks|KI-Modus-Verlauf|AI Mode history', r['text'], re.I)]
    if privat:
        print('ACHTUNG, privater Verlauf im Text, bitte entfernen:', ', '.join(privat))


def cmd_pruefen(F, a):
    M = messung(F, a.messung)
    L, proben = laeufe(F, M)
    norm, gesehen, schlecht, ohne = (lambda s: re.sub(r'\W+', '', s).lower()), {}, 0, 0
    for k, r in sorted(L.items()):
        t, p = r.get('text'), []
        if not t:
            ohne += 1
            continue
        if norm(F['fragen'][r['frage']]['text']) not in norm(t[:2500]):
            p.append('Frage steht nicht oben oder hat anderen Wortlaut')
        if not ENDE.search(t[-400:]):
            p.append('Ende fehlt: ' + t[-60:].replace('\n', ' '))
        if re.search(r'Onlinesuche läuft|Searching the web', t):
            p.append('Suche lief noch')
        if len(t) < 700:
            p.append(f'nur {len(t)} Zeichen, vermutlich unvollständig')
        h = hashlib.md5(norm(t).encode()).hexdigest()
        if h in gesehen:
            p.append('gleicher Text wie ' + gesehen[h])
        gesehen[h] = k
        if p:
            schlecht += 1
            print(k, '|', '; '.join(p))
    print(f'{len(L)} Läufe, auffällig {schlecht}, ohne Volltext (nicht prüfbar) {ohne}, Proben {len(proben)}, ausgeschlossen {len(M.get("ausgeschlossen", {}))}')


def spanne_text(z):
    return '-' if not z['spanne'] else f"{z['spanne'][0]} bis {z['spanne'][1]} %"


def cmd_auswerten(F, a):
    M = messung(F, a.messung)
    E = ergebnis(F, M)
    print(f"# {F['firma']}, Messung {M['id']}\n")
    print('| System | Frage | Rolle | Läufe | Lücken | gesucht | genannt | zitiert | empfohlen | Spanne genannt |\n|---|---|---|---|---|---|---|---|---|---|')
    for (s, q), z in E.items():
        w = lambda x: f"{z[x]}" + (f" (+{z[x + '_offen']} offen)" if z[x + '_offen'] and not (x == 'empfohlen' and z['art'] == 'marke') else '')
        zahl = [w(x) for x in ('gesucht', 'genannt', 'zitiert')] + ['nicht gewertet' if z['art'] == 'marke' else w('empfohlen')] if z['n'] else ['Lücke'] * 4
        print(f"| {SYSTEME.get(s, s)} | {q} | {z['rolle']} | {z['n']} | {z['luecken']} | " + ' | '.join(zahl) + f' | {spanne_text(z)} |')
    print('\nGesucht: Link oder sichtbare Quellenmarke. Eine Lücke ist kein Nulltreffer.')
    if any(z['kreuz'] for z in E.values()):
        print('Kreuznennungen:', ', '.join(f"{s}-{q}: {z['kreuz']} von {z['n']}" for (s, q), z in E.items() if z['kreuz']))
    print('\n## Quellen und Anbieter je Frage (Zahl der Läufe)')
    for (s, q), z in E.items():
        if z['quellen'] or z.get('anbieter'):
            print(f"- {s}-{q}: " + ', '.join(f'{d} {n}' for d, n in z['quellen'][:12]))
            if z.get('anbieter'):
                print('  im Text: ' + ', '.join(f'{d} {n}' for d, n in z['anbieter'][:12]))
    if a.fundstellen:
        print('\n## Fundstellen zum Nachlesen')
        for z in E.values():
            for r, e in z['laeufe']:
                for t in e['stellen'][:3]:
                    print(f"- {r['k']} [{e['genannt']}, empfohlen: {e['empfohlen']}] ... {t} ...")
    offen = [r['k'] for z in E.values() for r, e in z['laeufe'] if e['genannt'] == 'prüfen' or e['empfohlen'] == 'offen']
    if offen:
        print('\nNoch zu lesen und unter "bewertung" einzutragen:', ', '.join(offen))


def datum(r, M):
    try:
        return datetime.fromisoformat(r['zeit'].replace('Z', '+00:00')).astimezone().date().isoformat()
    except (KeyError, AttributeError, ValueError):
        return M['datum']


def schreiben(ziel, text, enc='utf-8'):
    """Erst neben das Ziel schreiben, dann tauschen. So bleibt bei einem Abbruch die alte Datei heil."""
    fd, tmp = tempfile.mkstemp(dir=str(ziel.parent), suffix='.tmp')
    with os.fdopen(fd, 'w', encoding=enc, newline='') as h:
        h.write(text)
    try:
        os.replace(tmp, ziel)
    except PermissionError:
        os.unlink(tmp)
        sys.exit(f'{ziel.name} ist gesperrt, vermutlich in Excel offen. Schließen und noch einmal starten.')


def zeilen(F, M):
    L, _ = laeufe(F, M)
    for s, bed in M['systeme'].items():
        for q, f in F['fragen'].items():
            basis = [f'Messung {M["id"]}', rolle(M, f), bed.get('bedingungen', '')]
            if s == 'g':
                basis.append(f['google'])
            kopf = [F['marken'][f['marke']]['name'], SYSTEME.get(s, s), f"{q}: {f['text']}"]
            for r in sorted((r for r in L.values() if (r['system'], r['frage']) == (s, q)), key=lambda r: r['nr']):
                e = werten(F, M, r)
                mehr = ['Volltext vorhanden' if r.get('text') else None, 'mit Websuche' if e['gesucht'] == 'ja' else 'keine Suche erkannt']
                mehr += e['hinweise'] + [f'Kreuznennung: {x}' for x in e['kreuz']]
                yield [datum(r, M)] + kopf + [r['nr'], e['genannt'], e['zitiert'], e['empfohlen'], '; '.join(x for x in basis + mehr if x)]
            for i in luecken(F, M, L, s, q):
                grund = M.get('ausgeschlossen', {}).get(f'{s}-{q}-{i}') or M.get('luecken', {}).get(f'{s}-{q}-{i}') or bed.get('luecke', 'nicht gemessen')
                yield [M['datum']] + kopf + [i, 'Lücke', 'Lücke', 'Lücke', '; '.join(x for x in basis + ['LÜCKE: ' + grund] if x)]


def cmd_tabelle(F, a):
    M, ziel = messung(F, a.messung), Path(a.tabelle) if a.tabelle else TABELLE
    alt = []
    if ziel.exists():
        with open(ziel, encoding='utf-8-sig', newline='') as h:
            R = list(csv.reader(h, delimiter=';'))
        if R and R[0] != SPALTEN:
            sys.exit(f'{ziel} hat andere Spalten, nichts geändert')
        alt = R[1:]
    namen, kennung = {m['name'] for m in F['marken'].values()}, f'Messung {M["id"]};'
    bleibt = [z for z in alt if not (z[1] in namen and z[8].startswith(kennung))]
    neu = [[str(x) for x in z] for z in zeilen(F, M)]
    import io
    puffer = io.StringIO()
    csv.writer(puffer, delimiter=';', lineterminator='\r\n').writerows([SPALTEN] + bleibt + neu)
    schreiben(ziel, puffer.getvalue(), 'utf-8-sig')
    l = sum(z[5] == 'Lücke' for z in neu)
    print(f"{F['firma']}: {len(neu) - l} Läufe und {l} Lücken eingetragen, {len(alt) - len(bleibt)} alte Zeilen ersetzt, {len(bleibt)} andere Zeilen unverändert")


def cmd_vergleich(F, a):
    V, N = messung(F, a.vor), messung(F, a.nach)
    ev, en = ergebnis(F, V), ergebnis(F, N)
    print(f"# {F['firma']}: {V['id']} gegen {N['id']}\n")
    anders = set()
    systeme = [s for s in V['systeme'] if a.system in (None, s)]
    for s in list(systeme):
        if not any(z['n'] for (t, _), z in en.items() if t == s):
            print(f'{SYSTEME.get(s, s)}: keine Läufe in {N["id"]}, das ist eine Lücke und kein Ergebnis.')
            systeme.remove(s)
            continue
        x, y = V['systeme'][s].get('bedingungen'), N['systeme'].get(s, {}).get('bedingungen')
        if x != y:
            anders.add(s)
            print(f'ACHTUNG, {SYSTEME.get(s, s)}: Bedingungen nicht gleich. Vorher: {x}. Nachher: {y}')
    print('\n| Gruppe | System | Frage | Maß | vorher | nachher | Zufall | Urteil |\n|---|---|---|---|---|---|---|---|')
    summe = defaultdict(lambda: [0, 0, 0, 0])
    for (s, q), z in ev.items():
        n = en.get((s, q))
        if z['art'] == 'marke' or s not in systeme:
            continue
        # die Einteilung stammt aus der Nullmessung, sonst ließe sie sich nachträglich passend machen
        for mass in ('gesucht', 'genannt', 'zitiert', 'empfohlen'):
            n1, n2 = z['n'] - z[mass + '_offen'], (n['n'] - n[mass + '_offen']) if n else 0
            if not n1 or not n2:
                print(f"| {z['rolle']} | {SYSTEME.get(s, s)} | {q} | {mass} | {z[mass]} von {n1} | {n[mass] if n else 0} von {n2} | - | nicht vergleichbar, Lücke |")
                continue
            p = fisher(z[mass], n1, n[mass], n2)
            urteil = 'deutliche Änderung' if p < 0.05 else 'kein belegter Unterschied'
            urteil += ', aber andere Bedingungen' if s in anders else ''
            print(f"| {z['rolle']} | {SYSTEME.get(s, s)} | {q} | {mass} | {z[mass]} von {n1} | {n[mass]} von {n2} | {p:.3f} | {urteil} |")
            for i, v in enumerate((z[mass], n1, n[mass], n2)):
                summe[SYSTEME.get(s, s), z['rolle'], mass][i] += v
    print('\n## Fragen mit Seite gegen Vergleichsfragen (Summe je System, nur zur Einordnung, die Tabelle oben zeigt, welche Frage es trägt)')
    for (s, g, mass), (a1, n1, a2, n2) in sorted(summe.items()):
        print(f'- {s}, {g}, {mass}: vorher {a1} von {n1}, nachher {a2} von {n2}')
    print('\nZufall unter 0,05 gilt als deutlich. Bei vielen Vergleichen ist einer davon auch mal Glück. '
          'Für die Seite spricht nur, wenn sich die Fragen mit Seite bewegen und die Vergleichsfragen nicht. '
          'Ändert sich "gesucht" bei den Vergleichsfragen, hat sich vermutlich das System selbst geändert.')


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding='utf-8')
    P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    U = P.add_subparsers(dest='befehl', required=True)
    for name in ('adressen', 'proben', 'sammeln', 'pruefen', 'auswerten', 'tabelle', 'vergleich'):
        u = U.add_parser(name)
        u.add_argument('firma')
        if name == 'sammeln':
            u.add_argument('protokoll')
        if name == 'vergleich':
            u.add_argument('--vor', required=True)
            u.add_argument('--nach', required=True)
            u.add_argument('--system')
        else:
            u.add_argument('--messung')
        if name == 'adressen':
            u.add_argument('--runden')
            u.add_argument('--marke', action='store_true')
            u.add_argument('--proben', action='store_true')
        if name == 'auswerten':
            u.add_argument('--fundstellen', action='store_true')
        if name == 'tabelle':
            u.add_argument('--tabelle')
    a = P.parse_args()
    globals()['cmd_' + a.befehl](laden(a.firma), a)


if __name__ == '__main__':
    main()
