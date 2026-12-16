"""Legge il piano editoriale (CSV pubblicato dal Google Sheet) e lo trasforma in post.

Ogni riga del foglio è un post. Colonne:
  data, ora, rubrica, stato, titolo, sottotitolo, disegno, timbro, foto_cerca, vino,
  slide_2 … slide_8, caption, note

Nel testo: *parola* esce in bordeaux, _parola_ in ocra.
note: fino a 2 note scritte a mano con freccia sulla copertina, separate da ";"

Le slide si scrivono così (parti separate da " | "):
  testo    | piccolo titolo | titolo | testo
  numero   | piccolo titolo | 60 m | testo
  lista    | piccolo titolo | titolo | voce = valore ; voce = valore
  quiz     | numero | domanda | risposta A | risposta B
  risposte | 1 = risposta ; 2 = risposta | testo finale
  foto     | didascalia
  chiusura | titolo | testo

In fondo a una slide si può aggiungere  | disegno: botte  (o  disegno: nessuno),
oppure  | foto: wiki:Nome file.jpg  /  foto: uff:nome  /  foto: cerca:parole in inglese.
Senza, il robot sceglie il disegno dalle parole della slide.
"""
import csv, hashlib, io, json

SLIDE_COLS = [f'slide_{i}' for i in range(2, 9)]


def _split(cell):
    return [p.strip() for p in cell.split('|')]


def _pairs(cell):
    out = []
    for part in cell.split(';'):
        if '=' in part:
            a, b = part.split('=', 1)
            out.append((a.strip(), b.strip()))
    return out


def parse_slide(cell):
    p = _split(cell)
    dis = next((x.split(':', 1)[1].strip().lower() for x in p if x.lower().startswith('disegno:')), None)
    foto = [x.split(':', 1)[1].strip() for x in p if x.lower().startswith('foto:')]
    p = [x for x in p if not x.lower().startswith(('disegno:', 'foto:'))]
    d = _parse(p)
    if dis is not None:
        d['dis'] = dis
    if foto:
        d['foto_src'] = foto[0]
    return d


def _parse(p):
    kind = p[0].lower()
    g = lambda i: p[i] if len(p) > i else ''
    if kind == 'testo':
        return dict(t='text', kick=g(1), big=g(2), body=g(3))
    if kind == 'numero':
        return dict(t='big', kick=g(1), num=g(2), body=g(3))
    if kind == 'lista':
        return dict(t='list', kick=g(1), big=g(2), rows=_pairs(g(3)))
    if kind == 'quiz':
        return dict(t='quiz', n=g(1), q=g(2), opts=[g(3), g(4)])
    if kind == 'risposte':
        return dict(t='answers', rows=_pairs(g(1)), body=g(2))
    if kind == 'foto':
        return dict(t='photo', cap=g(1))
    if kind == 'chiusura':
        return dict(t='cta', big=g(1), body=g(2))
    raise ValueError(f'Tipo di slide sconosciuto: "{p[0]}"')


def leggi(csv_text):
    rows = list(csv.DictReader(io.StringIO(csv_text)))
    posts, errori = [], []
    for n, r in enumerate(rows, start=2):
        r = {(k or '').strip().lower(): (v or '').strip() for k, v in r.items()}
        if not r.get('data'):
            continue
        try:
            slides = [dict(t='cover', title=r['titolo'], sub=r.get('sottotitolo', ''), ill=r.get('disegno', ''), stamp=r.get('timbro', ''), note=r.get('note', ''))]
            slides += [parse_slide(r[c]) for c in SLIDE_COLS if r.get(c)]
            sig = hashlib.sha1(json.dumps([r.get(k, '') for k in sorted(r)], ensure_ascii=False).encode()).hexdigest()[:12]
            posts.append(dict(riga=n, data=r['data'], ora=r.get('ora') or '18:30', rub=r.get('rubrica', ''),
                              stato=r.get('stato', '').lower(), foto=r.get('foto_cerca', ''), vino=r.get('vino', '').lower(),
                              caption=r.get('caption', ''), slides=slides, firma=sig))
        except Exception as e:  # una riga sbagliata non blocca le altre
            errori.append(f'Riga {n}: {e}')
    return posts, errori
