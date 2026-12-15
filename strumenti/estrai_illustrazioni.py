import cv2, numpy as np, json, os
from PIL import Image
K = {'1-oggetti': 31, '2-degustazione': 31, '3-territorio': 31, '4-cultura': 13, '5-personaggio': 9, '6-mancanti': 51}
NOMI = {
 '1-oggetti': 'calice cavatappi grappolo botte colline bottiglia decanter brindisi formaggio libro-aperto foglia macchia tappo mano-calice personaggio-divano'.split(),
 '2-degustazione': 'tannini aromi profumi colore degustazione struttura _scintille _label acidita corpo persistenza'.split(),
 '3-territorio': 'vigneti cantina botti+territorio vitigni paesaggi'.split(),
 '4-cultura': 'etichetta-barolo _ _ libri-vino _ busto-classico calice-luce nobile-settecento botte-cavalletto cavatappi-vintage pergamena'.split(),
 '5-personaggio': 'pers-brindisi pers-legge pers-pensa+pers-stelle pers-versa pers-relax pers-scrive pers-sorpreso pers-annusa pers-ok pers-dorme'.split(),
}
OUT = 'assets/illustrazioni'
def ink(im):
    g = im[..., 1].astype(int); r = im[..., 2].astype(int)
    return (g < 175) & (r - g > 45)
def alpha(crop):
    # trasparenza: quanto il pixel si allontana dalla carta verso l'inchiostro
    g = crop[..., 1].astype(float)
    a = np.clip((205 - g) / (205 - 60), 0, 1)
    a[a < .12] = 0
    return (a * 255).astype(np.uint8)
def taglia_label(m):
    """togli la scritta sotto il disegno: ultimo buco orizzontale nella metà bassa"""
    rows = m.sum(1) > 0; h = len(rows); best = None; run = 0
    for y in range(int(h * .5), h):
        run = run + 1 if not rows[y] else 0
        if run >= 6: best = y - run + 1
    return best
def spezza(m, axis):
    prof = m.sum(axis); n = len(prof); a, b = int(n * .42), int(n * .62)
    return a + int(np.argmin(prof[a:b]))
meta = {}
for sheet, nomi in NOMI.items():
    im = cv2.imread(f'{OUT}/sorgenti/{sheet}.png'); M = ink(im).astype(np.uint8)
    dil = cv2.dilate(M * 255, np.ones((K[sheet],) * 2, np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(dil)
    comps = [(i, tuple(int(v) for v in st[i][:4])) for i in range(1, n) if st[i][4] > 6000]
    comps.sort(key=lambda c: (round((c[1][1] + c[1][3] / 2) / 300), c[1][0]))
    for (ci, (x, y, w, h)), nome in zip(comps, nomi):
        if nome.startswith('_'): continue
        inside = [j for j, (xx, yy, ww, hh) in ((j, tuple(st[j][:4])) for j in range(1, n)) if xx >= x and yy >= y and xx + ww <= x + w and yy + hh <= y + h]
        sel = np.isin(lab[y:y+h, x:x+w], inside)
        if nome == 'acidita':  # aggiungi le scintille staccate
            for j, (xx, yy, ww, hh) in ((j, tuple(st[j][:4])) for j in range(1, n)):
                if abs(xx - x) < 60 and yy < y + 10 and yy + hh > y - 60 and j not in inside and st[j][4] < 9000:
                    y2 = min(y, yy); h += y - y2; y = y2; sel = np.isin(lab[y:y+h, x:x+w], inside + [j]); inside.append(j)
        m = M[y:y+h, x:x+w] * sel
        parti = [(nome, x, y, w, h, m)]
        if '+' in nome:
            a, b = nome.split('+')
            if sheet == '3-territorio':
                cut = spezza(m, 1); parti = [(a, x, y, w, cut, m[:cut]), (b, x, y + cut, w, h - cut, m[cut:])]
            else:
                cut = spezza(m, 0); parti = [(a, x, y, cut, h, m[:, :cut]), (b, x + cut, y, w - cut, h, m[:, cut:])]
        for nm, px, py, pw, ph, pm in parti:
            if sheet in ('2-degustazione', '3-territorio'):
                t = taglia_label(pm)
                if t: pm = pm[:t]; ph = t
            ys, xs = np.nonzero(pm)
            x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
            pad = 6
            X0, Y0 = max(px + x0 - pad, 0), max(py + y0 - pad, 0)
            X1, Y1 = min(px + x1 + pad, im.shape[1]), min(py + y1 + pad, im.shape[0])
            crop = im[Y0:Y1, X0:X1]
            keep = cv2.dilate(np.pad(pm, pad)[y0:y1 + 2 * pad, x0:x1 + 2 * pad].astype(np.uint8), np.ones((9, 9), np.uint8))[:Y1 - Y0, :X1 - X0]
            a = alpha(crop) * (keep > 0)
            rgba = np.dstack([np.full(a.shape, 0x20), np.full(a.shape, 0x18), np.full(a.shape, 0x8A), a]).astype(np.uint8)  # BGRA bordeaux
            cv2.imwrite(f'{OUT}/{nm}.png', rgba)
            meta[nm] = {'foglio': sheet, 'w': int(X1 - X0), 'h': int(Y1 - Y0)}
json.dump(meta, open(f'{OUT}/elenco.json', 'w'), indent=1, ensure_ascii=False)
print(len(meta), sorted(meta))
