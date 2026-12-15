"""Trova la foto per un post.

1. Se il post parla di un vino preciso (colonna "vino") e in foto-ufficiali/ c'è
   un file con quel nome (es. sassicaia.jpg), usa quella: sono le foto mandate dalle cantine.
2. Altrimenti cerca su Pixabay (licenza gratuita anche per uso commerciale) con le parole
   della colonna "foto_cerca", tiene solo foto verticali grandi e sceglie la più apprezzata
   che non è già stata usata.
"""
import json, os, pathlib, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
UFFICIALI = ROOT / 'foto-ufficiali'
USATE = ROOT / 'uscita' / 'foto-usate.json'
UA = {'User-Agent': 'sommelierdadivano-robot/1.0'}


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
    if not vino:
        return None
    for f in sorted(UFFICIALI.glob('*')):
        if f.stem.lower() == vino and f.suffix.lower() in ('.jpg', '.jpeg', '.png', '.webp'):
            return dict(path=str(f), credito=f'Foto: {f.stem.replace("-", " ").title()} (immagine ufficiale)', fonte='ufficiale')
    return None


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


def trova(post, cartella):
    return ufficiale(post['vino']) or pixabay(post['foto'], pathlib.Path(cartella) / 'foto.jpg')
