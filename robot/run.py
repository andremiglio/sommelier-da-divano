"""Il robot: legge il foglio, prepara i caroselli dei prossimi giorni e scrive un manifest per Make.

Uso:  python -m robot.run                  (legge il foglio da SHEET_CSV_URL)
      python -m robot.run piano.csv        (legge un file locale, per le prove)

Variabili d'ambiente:
  SHEET_CSV_URL  link "Pubblica sul web → CSV" del Google Sheet
  PIXABAY_KEY    chiave API di Pixabay
  PUBLIC_BASE    indirizzo pubblico della cartella uscita/ (es. https://raw.githubusercontent.com/<utente>/<repo>/main/uscita)
  GIORNI         quanti giorni in avanti preparare (predefinito 7)
"""
import asyncio, datetime as dt, json, os, pathlib, shutil, sys, urllib.request
from playwright.async_api import async_playwright
from .piano import leggi
from .foto import trova, ufficiale, scarica
from .impagina import impagina, STILE

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'uscita'


def carica_csv():
    if len(sys.argv) > 1:
        return pathlib.Path(sys.argv[1]).read_text(encoding='utf-8')
    url = os.environ['SHEET_CSV_URL']
    return urllib.request.urlopen(url, timeout=30).read().decode('utf-8')


async def main():
    posts, errori = leggi(carica_csv())
    oggi = dt.date.today()
    fino = oggi + dt.timedelta(days=int(os.environ.get('GIORNI', '7')))
    base = os.environ.get('PUBLIC_BASE', '').rstrip('/')
    fatti, saltati = [], []
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={'width': 1080, 'height': 1350})
        for post in posts:
            try:
                giorno = dt.date.fromisoformat(post['data'])
            except ValueError:
                errori.append(f'Riga {post["riga"]}: data "{post["data"]}" non valida (usa AAAA-MM-GG)'); continue
            if post['stato'] != 'approvato' or not (oggi <= giorno <= fino):
                continue
            cartella = OUT / post['data']
            uff = ufficiale(post['vino'])
            post['vino_ufficiale'] = bool(uff)
            if uff:  # se cambiano le foto autorizzate di quel vino, il carosello va rifatto
                import hashlib
                files = [uff] + uff.get('altre', [])
                post['firma'] += hashlib.sha1('|'.join(f"{f['path']}:{os.path.getsize(f['path'])}:{f['credito']}" for f in files).encode()).hexdigest()[:6]
            # se cambia una foto ufficiale usata dentro una slide (foto: uff:...), il carosello va rifatto
            import hashlib as _h
            uffs = [sl['foto_src'][4:].strip() for sl in post['slides'] if sl.get('foto_src', '').lower().startswith('uff:')]
            for nome in uffs:
                u = ufficiale(nome)
                if u:
                    post['firma'] += _h.sha1(f"{u['path']}:{os.path.getsize(u['path'])}".encode()).hexdigest()[:4]
            man = cartella / 'manifest.json'
            if man.exists() and json.loads(man.read_text()).get('firma') == post['firma'] + STILE:
                saltati.append(post['data']); continue          # già pronto e non modificato
            # se il post era già pronto con una foto d'archivio per la stessa ricerca, la riusa
            vecchia = None
            if man.exists() and (cartella / 'foto.jpg').exists():
                fv = json.loads(man.read_text()).get('foto') or {}
                if ((fv.get('fonte') == 'pixabay' and fv.get('cerca') == post['foto'] and not post['vino']) or
                        (fv.get('fonte') == 'wikimedia' and fv.get('vino') == post['vino'] and not post['vino_ufficiale'])):
                    vecchia = (fv, (cartella / 'foto.jpg').read_bytes())
            if cartella.exists():
                shutil.rmtree(cartella)
            cartella.mkdir(parents=True)
            try:
                if vecchia:
                    (cartella / 'foto.jpg').write_bytes(vecchia[1])
                    foto = dict(vecchia[0], path=str(cartella / 'foto.jpg'))
                else:
                    foto = trova(post, cartella)
                    if foto and foto.get('fonte') == 'pixabay':
                        foto['cerca'] = post['foto']
            except Exception as ex:
                foto = None; errori.append(f'{post["data"]}: ricerca foto fallita ({ex})')
            # foto dentro le slide (| foto: ... nel foglio)
            crediti = []
            for k, sl in enumerate(post['slides']):
                if sl.get('foto_src'):
                    try:
                        f = scarica(sl['foto_src'], cartella / f'slide-foto-{k + 2}.jpg')
                        sl['_foto'] = f
                        if f.get('fonte') in ('wikimedia', 'ufficiale') and f.get('credito'):
                            crediti.append(f['credito'])
                    except Exception as ex:
                        errori.append(f'{post["data"]}: foto della slide {k + 2} non trovata ({str(ex)[:160]})')
            # regola: i post su un vino preciso (colonna vino) devono avere la foto della bottiglia in copertina
            if post['vino'] and not foto:
                errori.append(f'{post["data"]}: MANCA LA FOTO DELLA BOTTIGLIA ({post["vino"]}) - carosello non preparato, '
                              f'aggiungi una foto in foto-ufficiali o scrivi wiki:<file> nella colonna foto_cerca')
                shutil.rmtree(cartella)
                continue
            files = await impagina(page, post, cartella, foto)
            # nessuna fonte sulle immagini; nella caption solo dove la licenza lo chiede (Wikimedia) o se c'è il file .txt
            if foto and foto.get('credito') and foto.get('fonte') in ('wikimedia', 'ufficiale'):
                crediti.insert(0, foto['credito'])
            crediti = list(dict.fromkeys(crediti))
            caption = post['caption'] + (('\n\n' + '\n'.join(f'📷 {c}' for c in crediti)) if crediti else '')
            manifest = dict(data=post['data'], ora=post['ora'], riga=post['riga'], firma=post['firma'] + STILE,
                            caption=caption, foto=foto and {k: v for k, v in foto.items() if k != 'path'},
                            immagini=[f'{base}/{post["data"]}/{f}' for f in files])
            # formato pronto per il modulo Instagram di Make (carosello: 2-10 foto)
            manifest['files'] = [dict(media_type='IMAGE', image_url=u) for u in manifest['immagini'][:10]]
            man.write_text(json.dumps(manifest, ensure_ascii=False, indent=2))
            fatti.append(post['data'])
        await browser.close()
    # pulizia: tiene solo le ultime due settimane di caroselli già pubblicati, e toglie i caroselli
    # futuri di date che nel foglio non hanno più un post approvato (es. post spostati di giorno)
    approvati = {p['data'] for p in posts if p.get('stato', 'approvato') == 'approvato'}
    for d in OUT.glob('20*-*-*'):
        try:
            g = dt.date.fromisoformat(d.name)
            if g < oggi - dt.timedelta(days=14) or (g > oggi and d.name not in approvati):
                shutil.rmtree(d)
        except ValueError:
            pass
    (OUT / 'ultimo-giro.json').write_text(json.dumps(dict(quando=dt.datetime.now().isoformat(timespec='minutes'),
                                                           preparati=fatti, gia_pronti=saltati, errori=errori), ensure_ascii=False, indent=2))
    print('Preparati:', fatti or 'nessuno'); print('Già pronti:', saltati or 'nessuno')
    for x in errori:
        print('ATTENZIONE:', x)


if __name__ == '__main__':
    try:
        from robot.extra import scarica_extra
        scarica_extra()
    except Exception as e:
        print('Foto extra non scaricate:', e)
    asyncio.run(main())
