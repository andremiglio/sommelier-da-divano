"""Scarica foto extra da Wikimedia (es. per i Reel) elencate in strumenti/scarica.txt.

Formato di ogni riga:  nome | File di Commons.jpg | alternativa.jpg (facoltativa)
Le foto finiscono in uscita/_extra/<nome>.jpg, con i crediti in crediti.json.
Si scaricano solo file con licenza libera; quelle già presenti non si riscaricano.
"""
import json, pathlib
from robot.foto import wikimedia_file

RADICE = pathlib.Path(__file__).resolve().parent.parent
LISTA = RADICE / 'strumenti' / 'scarica.txt'
OUT = RADICE / 'uscita' / '_extra'


def scarica_extra():
    if not LISTA.exists():
        return
    OUT.mkdir(parents=True, exist_ok=True)
    cred_f = OUT / 'crediti.json'
    cred = json.loads(cred_f.read_text()) if cred_f.exists() else {}
    for riga in LISTA.read_text(encoding='utf-8').splitlines():
        parti = [p.strip() for p in riga.split('|') if p.strip()]
        if len(parti) < 2 or riga.lstrip().startswith('#'):
            continue
        nome, titoli = parti[0], parti[1:]
        dest = OUT / f'{nome}.jpg'
        if dest.exists() and nome in cred:
            continue
        errori = []
        for t in titoli:
            try:
                r = wikimedia_file(t, dest)
                cred[nome] = dict(credito=r['credito'], file=r['file'])
                break
            except Exception as e:
                errori.append(f'{t}: {e}')
        else:
            cred[nome] = dict(errore=errori)
        cred_f.write_text(json.dumps(cred, ensure_ascii=False, indent=2))
    print('Foto extra:', {k: ('ok' if 'credito' in v else 'ERRORE') for k, v in cred.items()})
