"""Trova la foto per un post.

1. Se il post parla di un vino preciso (colonna "vino") e in foto-ufficiali/ c'è
   un file con quel nome (es. sassicaia.jpg), usa quella: sono le foto mandate dalle cantine.
2. Se il post parla di un vino preciso, cerca foto vere di quel vino su Wikimedia Commons
   (solo licenze libere) e cita autore e licenza sotto la foto. Se non ne trova, niente foto:
   meglio il disegno che una foto non correlata.
3. Se il post non parla di un vino preciso, cerca su Pixabay (licenza gratuita anche per uso commerciale) con le parole
   della colonna "foto_cerca", tiene solo foto verticali grandi e sceglie la più apprezzata
   che non è già stata usata.
"""
import json, os, pathlib, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
UFFICIALI = ROOT / 'foto-ufficiali'
USATE = ROOT / 'uscita' / 'foto-usate.json'
UA = {'User-Agent': 'SommelierDaDivanoBot/1.0 (+https://github.com/andremiglio/sommelier-da-divano)'}
import html as _html, re as _re


def _usate():
    try:
        return set(json.loads(USATE.read_text()))
    except Exception:
        return set()


def _segna(pid):
    s = _usate(); s.add(pid)
    USATE.parent.mkdir(parents=True, exist_ok=True)
    USATE.write_text(json.dumps(sorted(s)))


def ufficiale(vino):
    """Tutte le foto autorizzate di quel vino: vino.png, vino-2.jpg, vino-3.png …, in quest'ordine."""
    if not vino:
        return None
    trovate = []
    for f in UFFICIALI.glob('*'):
        if f.suffix.lower() not in ('.jpg', '.jpeg', '.png', '.webp'):
            continue
        stem = f.stem.lower()
        if stem == vino:
            ordine = 1
        elif stem.startswith(vino + '-') and stem[len(vino) + 1:].isdigit():
            ordine = int(stem[len(vino) + 1:])
        else:
            continue
        nota = f.with_suffix('.txt')
        cred = nota.read_text(encoding='utf-8').strip() if nota.exists() else ''
        trovate.append((ordine, dict(path=str(f), credito=cred, fonte='ufficiale')))
    if not trovate:
        return None
    trovate.sort(key=lambda x: x[0])
    prima = trovate[0][1]
    prima['altre'] = [t[1] for t in trovate[1:]]
    return prima


def pixabay(query, dest, key=None):
    key = key or os.environ.get('PIXABAY_KEY')
    if not query or not key:
        return None
    params = dict(key=key, q=query, image_type='photo', orientation='vertical', min_width=1000,
                  min_height=1250, safesearch='true', order='popular', per_page=40, lang='en')
    url = 'https://pixabay.com/api/?' + urllib.parse.urlencode(params)
    data = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30))
    hits = [h for h in data.get('hits', []) if str(h['id']) not in _usate()]
    if not hits:
        return None
    # prima la pertinenza: quante parole della ricerca compaiono nei tag della foto
    parole = [w for w in query.lower().split() if len(w) > 2]
    match = lambda h: sum(1 for w in parole if w in h.get('tags', '').lower())
    top = max(match(h) for h in hits)
    hits = [h for h in hits if match(h) == top]
    best = max(hits, key=lambda h: h.get('likes', 0) * 3 + h.get('downloads', 0) / 50 + h.get('collections', 0))
    img = urllib.request.urlopen(urllib.request.Request(best['largeImageURL'], headers=UA), timeout=60).read()
    pathlib.Path(dest).write_bytes(img)
    _segna(str(best['id']))
    return dict(path=str(dest), credito=f'Foto: {best["user"]} su Pixabay', fonte='pixabay', id=best['id'])


LICENZE = ('cc0', 'public domain', 'pd', 'cc by', 'cc-by', 'fal', 'free art')


def _testo(h):
    return _re.sub(r'\s+', ' ', _html.unescape(_re.sub(r'<[^>]+>', '', h or ''))).strip()


def wikimedia(soggetto, dest):
    import unicodedata as _u
    piatto = lambda t: ''.join(c for c in _u.normalize('NFD', t) if _u.category(c) != 'Mn')
    q = soggetto.replace('-', ' ')
    params = dict(action='query', format='json', generator='search', gsrsearch=f'{q} filetype:bitmap',
                  gsrnamespace=6, gsrlimit=30, prop='imageinfo', iiprop='url|size|extmetadata', iiurlwidth=1600)
    url = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(params)
    import time
    for tentativo in range(4):  # la ricerca di Wikimedia a volte risponde "troppo occupata": riprova con calma
        data = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30))
        if 'too-busy' not in str(data.get('error', {}).get('code', '')):
            break
        time.sleep(15 * (tentativo + 1))
    parole = [piatto(w) for w in q.lower().split() if len(w) > 2]
    cand = []
    pages = list((data.get('query', {}).get('pages') or {}).values())
    diag = dict(risultati=len(pages), scartate_licenza=0, scartate_piccole=0, non_pertinenti=0, esempi=[])
    for pg in pages:
        ii = (pg.get('imageinfo') or [{}])[0]
        meta = ii.get('extmetadata', {})
        lic = _testo(meta.get('LicenseShortName', {}).get('value', ''))
        diag['esempi'].append(f"{pg.get('title','')[:50]} | {lic} | {ii.get('width')}x{ii.get('height')}")
        if not lic or not any(lic.lower().startswith(x) for x in LICENZE):
            diag['scartate_licenza'] += 1; continue
        w, h = ii.get('width', 0), ii.get('height', 0)
        if min(w, h) < 700:
            diag['scartate_piccole'] += 1; continue
        titolo = piatto(pg.get('title', '').lower())
        desc = piatto(_testo(meta.get('ImageDescription', {}).get('value', '')).lower())
        trova_p = lambda p, t: _re.search(r'(?<![a-z])' + _re.escape(p) + r'(?![a-z])', t) is not None
        pert = sum(2 for p in parole if trova_p(p, titolo)) + sum(1 for p in parole if trova_p(p, desc))
        if pert == 0:
            diag['non_pertinenti'] += 1; continue
        punti = pert * 10 + (4 if h >= w else 0) + min(w * h / 1e6, 8)
        autore = _testo(meta.get('Artist', {}).get('value', '')) or 'autore sconosciuto'
        cand.append((punti, ii.get('thumburl') or ii['url'], autore[:60], lic, pg.get('title', '')))
    if not cand:
        diag['esempi'] = diag['esempi'][:6]
        raise LookupError(f'nessuna foto libera di "{soggetto}" su Wikimedia: {json.dumps(diag, ensure_ascii=False)} {str(data)[:200] if not pages else ""}')
    cand.sort(reverse=True)
    _, src, autore, lic, titolo = cand[0]
    pathlib.Path(dest).write_bytes(urllib.request.urlopen(urllib.request.Request(src, headers=UA), timeout=60).read())
    return dict(path=str(dest), credito=f'Foto: {autore}, {lic}, via Wikimedia Commons', fonte='wikimedia', file=titolo, vino=soggetto)


def wikimedia_file(titolo, dest):
    """Scarica un file preciso di Wikimedia Commons, solo se la licenza è libera."""
    import time
    titolo = titolo.strip()
    if not titolo.lower().startswith('file:'):
        titolo = 'File:' + titolo
    params = dict(action='query', format='json', titles=titolo, prop='imageinfo',
                  iiprop='url|size|extmetadata', iiurlwidth=1600)
    url = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(params)
    for tentativo in range(4):
        try:
            data = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30))
            break
        except Exception:
            if tentativo == 3:
                raise
            time.sleep(10 * (tentativo + 1))
    pg = next(iter((data.get('query', {}).get('pages') or {}).values()), {})
    ii = (pg.get('imageinfo') or [None])[0]
    if not ii:
        raise LookupError(f'file non trovato su Wikimedia: {titolo}')
    meta = ii.get('extmetadata', {})
    lic = _testo(meta.get('LicenseShortName', {}).get('value', ''))
    if not lic or not any(lic.lower().startswith(x) for x in LICENZE):
        raise LookupError(f'licenza non libera ({lic or "sconosciuta"}): {titolo}')
    autore = (_testo(meta.get('Artist', {}).get('value', '')) or 'autore sconosciuto')[:60]
    src = ii.get('thumburl') or ii['url']
    for tentativo in range(4):
        try:
            pathlib.Path(dest).write_bytes(urllib.request.urlopen(urllib.request.Request(src, headers=UA), timeout=60).read())
            break
        except Exception:
            if tentativo == 3:
                raise
            time.sleep(10 * (tentativo + 1))
    return dict(path=str(dest), credito=f'Foto: {autore}, {lic}, via Wikimedia Commons', fonte='wikimedia', file=pg.get('title', titolo))


def scarica(spec, dest, key=None):
    """spec: «wiki:Nome file.jpg», «uff:nome» (foto-ufficiali) oppure «cerca:parole» / parole (Pixabay)."""
    spec = spec.strip()
    if spec.lower().startswith('wiki:'):
        return wikimedia_file(spec[5:], dest)
    if spec.lower().startswith('uff:'):
        u = ufficiale(spec[4:].strip())
        if not u:
            raise LookupError(f'nessuna foto ufficiale «{spec[4:].strip()}»')
        return u
    if spec.lower().startswith('cerca:'):
        spec = spec[6:]
    return pixabay(spec.strip(), dest, key)


def trova(post, cartella):
    dest = pathlib.Path(cartella) / 'foto.jpg'
    if post['foto'].lower().startswith(('wiki:', 'uff:')):   # foto di copertina scelta a mano
        return scarica(post['foto'], dest)
    if post['vino']:
        return ufficiale(post['vino']) or wikimedia(post['vino'], dest)
    return pixabay(post['foto'], dest)
