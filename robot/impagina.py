"""Impagina i caroselli nello stile del logo: carta crema, pastello bordeaux, polaroid per le foto."""
import html, pathlib
from PIL import Image
from .disegni import ill

ROOT = pathlib.Path(__file__).resolve().parent.parent
A = (ROOT / 'assets').as_uri()
HANDLE = '@sommelierdadivano'
STILE = '12'  # cambiarlo fa rifare al robot i caroselli già pronti
e = lambda s: html.escape(s or '', quote=False)

CSS = f'''
@font-face{{font-family:"Caveat Brush";src:url({A}/fonts/caveatbrush.ttf)}}
@font-face{{font-family:"Caveat";src:url({A}/fonts/caveat.ttf);font-weight:400 700}}
@font-face{{font-family:"DM Sans";src:url({A}/fonts/dmsans.ttf);font-weight:100 1000}}
*{{box-sizing:border-box;margin:0}}
body{{background:#888;font-family:"DM Sans";--ink:#8A1820;--paper:#F8E9D8}}
.s{{width:1080px;height:1350px;display:flex;flex-direction:column;padding:80px 88px 66px;background:url({A}/paper.jpg) center/cover;color:var(--ink);position:relative;overflow:hidden}}
.s.inv{{background-image:url({A}/paper-ink.jpg);color:var(--paper)}}
.top{{display:flex;justify-content:space-between;align-items:center;position:relative;z-index:2}}
.pill{{font:400 42px "Caveat Brush";border:4px solid currentColor;border-radius:999px;padding:4px 30px 8px;filter:url(#crayon)}}
.main{{flex:1;display:flex;flex-direction:column;justify-content:center;min-height:0;overflow:hidden;padding:20px 0;position:relative;z-index:2}}
.ft{{display:flex;justify-content:space-between;align-items:center;font:400 40px "Caveat Brush";opacity:.85;position:relative;z-index:2}}
.hand{{font-family:"Caveat Brush";font-weight:400;filter:url(#crayon)}}
.title{{font-size:158px;line-height:.92}}
.sub{{font-size:44px;line-height:1.3;opacity:.8;margin-top:30px;max-width:540px}}
.cover .main{{justify-content:flex-start;padding-top:60px}}
.cover.ph .main{{padding-bottom:600px}}
.cover.ph .stamp{{left:auto;right:70px;bottom:600px;font-size:104px;transform:rotate(-12deg);color:#fff;border-color:#fff;mix-blend-mode:normal;text-shadow:0 2px 8px rgba(0,0,0,.35)}}
.cover.ph .sub{{position:absolute;left:88px;bottom:170px;width:330px;font-size:40px;margin:0;z-index:2}}
.ill{{position:absolute;right:60px;bottom:118px;width:420px;height:540px;filter:url(#crayon)}}
.ill svg{{width:100%;height:100%}}
.stamp{{position:absolute;left:92px;bottom:170px;transform:rotate(-9deg);font:400 130px "Caveat Brush";border:9px solid currentColor;border-radius:24px;padding:0 34px 6px;filter:url(#crayon);z-index:3}}
.pola{{position:absolute;background:#fbf7f0;padding:20px 20px 64px;box-shadow:0 22px 44px -14px rgba(70,20,20,.42),0 2px 6px rgba(0,0,0,.12);z-index:1}}
.pola img{{display:block;width:100%;aspect-ratio:4/5;object-fit:cover;filter:saturate(.94) sepia(.05) contrast(1.02)}}
.pola{{padding-bottom:22px}}
.pola .cap{{font:500 38px "Caveat";color:#4a2a2a;text-align:center;margin-top:10px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.pola .cap:empty{{display:none}}
.pola .cred:empty,.cut .cred:empty{{display:none}}
.pola .cred{{font:400 17px/1.3 "DM Sans";color:#7a6a66;text-align:center;margin-top:10px;max-height:46px;overflow:hidden}}
.pola .tape{{position:absolute;width:170px;height:52px;top:-24px;left:50%;margin-left:-85px;background:rgba(236,222,186,.8);transform:rotate(-7deg);box-shadow:0 1px 2px rgba(0,0,0,.1)}}
.cover .pola{{right:66px;bottom:120px;width:500px;transform:rotate(4deg)}}
.pola.wide img{{aspect-ratio:4/3}}
.cut{{position:absolute;z-index:1;display:flex;flex-direction:column;align-items:center}}
.cut img{{display:block;max-width:100%;object-fit:contain;filter:drop-shadow(0 26px 22px rgba(70,20,20,.32)) drop-shadow(0 4px 4px rgba(0,0,0,.18))}}
.cut .cred{{font:400 18px/1.3 "DM Sans";color:#7a5a5a;margin-top:14px;text-align:center;max-width:420px}}
.cut.c-cover{{right:60px;bottom:110px;width:460px;height:860px;justify-content:flex-end}}
.cut.c-cover img{{max-height:820px;transform:rotate(4deg)}}
.cut.c-photo{{left:50%;top:170px;margin-left:-300px;width:600px;height:1040px;justify-content:flex-end}}
.cut.c-photo img{{max-height:960px}}
.cover.phc .main{{padding-bottom:640px}}
.cover.phc .sub{{position:static;width:auto;max-width:540px;margin-top:26px;font-size:40px}}
.cover .pola.combo{{left:84px;right:auto;bottom:150px;width:430px;transform:rotate(-6deg);z-index:0}}
.cover .pola.combo.wide{{width:520px;margin-left:0}}
.cover.phc .stamp{{right:auto;left:120px;bottom:560px}}
.cover .pola.wide{{left:50%;right:auto;margin-left:-420px;width:840px;bottom:130px;transform:rotate(-2deg)}}
.cover.phw .main{{padding-bottom:560px}}
.cover.phw .sub{{position:static;width:auto;max-width:860px;margin-top:26px;font-size:42px}}
.cover.phw .stamp{{right:120px;bottom:500px}}
.photo .pola.wide{{width:900px;margin-left:-450px;top:290px}}
.photo .pola{{left:50%;top:190px;width:760px;margin-left:-380px;transform:rotate(-2.5deg)}}
.photo .main{{visibility:hidden}}
.kick{{font:700 50px "Caveat";margin-bottom:10px;opacity:.9}}
.big{{font-size:124px;line-height:.98}}
.body{{font-size:45px;line-height:1.42;margin-top:36px;opacity:.9;max-width:870px}}
.num{{font-size:330px;line-height:.85}}
.rows{{margin-top:40px;display:grid;gap:6px}}
.row{{position:relative;display:flex;justify-content:space-between;align-items:baseline;gap:30px;padding:26px 4px;font-size:42px;line-height:1.2}}
.row::after{{content:"";position:absolute;left:0;right:0;bottom:0;height:5px;background:currentColor;opacity:.45;border-radius:3px;filter:url(#crayon)}}
.row b{{font:400 62px "Caveat Brush";white-space:nowrap;filter:url(#crayon)}}
.row.k b{{order:-1;min-width:120px}}
.row.k span{{flex:1}}
.qn{{font:700 50px "Caveat";opacity:.85;margin-bottom:6px}}
.opt{{display:flex;align-items:center;gap:30px;padding:24px 6px;font-size:48px;margin-top:10px}}
.opt i{{font:400 54px "Caveat Brush";font-style:normal;width:92px;height:92px;border-radius:50%;display:grid;place-items:center;border:5px solid currentColor;flex:none;filter:url(#crayon)}}
.char{{position:absolute;right:50px;bottom:150px;width:600px}}
.cta .main{{justify-content:flex-start;padding-top:70px}}
.cta .body{{max-width:820px}}
.follow{{margin-top:34px;font:700 52px "Caveat"}}
'''

SVGDEF = '''<svg width="0" height="0" style="position:absolute"><filter id="crayon" x="-5%" y="-5%" width="110%" height="110%">
<feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="3" result="w"/>
<feDisplacementMap in="SourceGraphic" in2="w" scale="5" xChannelSelector="R" yChannelSelector="G" result="d"/>
<feTurbulence type="fractalNoise" baseFrequency="0.6" numOctaves="2" seed="9" result="g"/>
<feColorMatrix in="g" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -1.5 1.72" result="gm"/>
<feComposite in="d" in2="gm" operator="in"/></filter></svg>'''

FIT = '''() => { for (const s of document.querySelectorAll('.s')) { const m = s.querySelector('.main'); const f = s.querySelector('[data-fit]'); if (!f) continue;
  let g = 0; while (m.scrollHeight > m.clientHeight + 1 && g++ < 70) { f.style.fontSize = (parseFloat(getComputedStyle(f).fontSize) * 0.95) + 'px';
    const b = s.querySelector('.main .body'); if (b && g > 18) b.style.fontSize = (parseFloat(getComputedStyle(b).fontSize) * 0.97) + 'px'; } } }'''


def prepara(foto, cartella, nome):
    """Se la foto è un PNG trasparente, o un prodotto su fondo bianco, la rende scontornata."""
    try:
        im = Image.open(foto['path'])
    except Exception:
        return foto
    im = im.convert('RGBA')
    w, h = im.size
    angoli = [im.getpixel(p) for p in ((2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3))]
    trasparente = sum(1 for c in angoli if c[3] < 30) >= 3
    bianco = all(c[3] > 200 and min(c[:3]) > 238 for c in angoli)
    if not (trasparente or bianco):
        return foto
    if bianco:
        from PIL import ImageDraw
        for p in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
            if im.getpixel(p)[3] > 0:
                ImageDraw.floodfill(im, p, (255, 255, 255, 0), thresh=26)
    box = im.getbbox()
    if box:
        im = im.crop(box)
    out = pathlib.Path(cartella) / f'_{nome}.png'
    im.save(out)
    return dict(foto, path=str(out), cut=True)


def e_larga(foto):
    try:
        w, h = Image.open(foto['path']).size
        return w > h * 1.15
    except Exception:
        return False


def scontornata(foto, dove):
    cred = ''  # nessuna fonte sulle immagini
    return f'<div class="cut {dove}"><img src="{pathlib.Path(foto["path"]).as_uri()}"><p class="cred">{e(cred)}</p></div>'


def polaroid(foto, cap=''):
    cred = ''  # nessuna fonte sulle immagini
    larga = ' wide' if e_larga(foto) else ''
    return (f'<div class="pola{larga}"><span class="tape"></span><img src="{pathlib.Path(foto["path"]).as_uri()}">'
            f'<p class="cap">{e(cap)}</p><p class="cred">{e(cred)}</p></div>')


def slide_html(post, s, i, n, foto):
    t = s['t']
    extra, cls = '', t
    if t == 'cover':
        main = f'<h1 class="hand title" data-fit>{e(s["title"])}</h1><p class="sub">{e(s["sub"])}</p>'
        tutte = [foto] + foto.get('altre', []) if foto else []
        cut = next((f for f in tutte if f.get('cut')), None)
        pol = next((f for f in tutte if not f.get('cut')), None)
        if cut and pol:   # bottiglia scontornata + polaroid insieme in copertina
            cls += ' ph phc'
            extra = scontornata(cut, 'c-cover') + polaroid(pol).replace('class="pola', 'class="pola combo', 1)
        elif cut:
            cls += ' ph'
            extra = scontornata(cut, 'c-cover')
        elif foto:
            cls += ' ph' + (' phw' if e_larga(foto) else '')
            extra = polaroid(foto)
        elif s.get('ill'):
            extra = f'<div class="ill">{ill(s["ill"])}</div>'
        if s.get('stamp'):
            extra += f'<div class="stamp">{e(s["stamp"])}</div>'
    elif t == 'text':
        main = f'<p class="kick">{e(s["kick"])}</p><h2 class="hand big" data-fit>{e(s["big"])}</h2><p class="body">{e(s["body"])}</p>'
    elif t == 'big':
        cls += ' inv'
        main = f'<p class="kick">{e(s["kick"])}</p><p class="hand num" data-fit>{e(s["num"])}</p><p class="body">{e(s["body"])}</p>'
    elif t == 'list':
        k = all(len(a) <= 3 for a, _ in s['rows'])
        rows = ''.join((f'<div class="row k"><b>{e(a)}</b><span>{e(b)}</span></div>' if k else f'<div class="row"><span>{e(a)}</span><b>{e(b)}</b></div>') for a, b in s['rows'])
        main = f'<p class="kick">{e(s["kick"])}</p><h2 class="hand big" data-fit>{e(s["big"])}</h2><div class="rows">{rows}</div>'
    elif t == 'quiz':
        opts = ''.join(f'<div class="opt"><i>{l}</i>{e(o)}</div>' for l, o in zip('AB', s['opts']))
        main = f'<p class="qn">Domanda {e(s["n"])}</p><h2 class="hand big" data-fit>{e(s["q"])}</h2>{opts}'
    elif t == 'answers':
        rows = ''.join(f'<div class="row k"><b>{e(a)}</b><span>{e(b)}</span></div>' for a, b in s['rows'])
        main = f'<p class="kick">Le risposte</p><h2 class="hand big" data-fit>Com’è andata?</h2><div class="rows">{rows}</div><p class="body">{e(s["body"])}</p>'
    elif t == 'photo':
        if not foto:
            return ''
        main = ''
        f2 = s.get('foto') or foto
        extra = scontornata(f2, 'c-photo') if f2.get('cut') else polaroid(f2, s.get('cap', ''))
    elif t == 'cta':
        main = f'<h2 class="hand big" data-fit>{e(s["big"])}</h2><p class="body">{e(s["body"])}</p><p class="follow">Segui {HANDLE} per un vino al giorno</p>'
        extra = f'<img class="char" src="{A}/char-cut.png">'
    go = ' →' if i < n else ''
    return (f'<section class="s {cls}"><div class="top"><span class="pill">{e(post["rub"])}</span></div>'
            f'<div class="main">{main}</div><div class="ft"><span>{HANDLE}</span><span>{i}/{n}{go}</span></div>{extra}</section>')


async def impagina(page, post, cartella, foto):
    if foto:
        foto = prepara(foto, cartella, 'foto-1')
        foto['altre'] = [prepara(f, cartella, f'foto-{i+2}') for i, f in enumerate(foto.get('altre', []))]
    slides = [s for s in post['slides'] if s['t'] != 'photo']  # niente slide fatte solo di una foto
    n = len(slides)
    body = ''.join(slide_html(post, s, i + 1, n, foto) for i, s in enumerate(slides))
    doc = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{SVGDEF}{body}</body></html>'
    p = pathlib.Path(cartella) / 'pagina.html'
    p.write_text(doc)
    await page.goto(p.as_uri())
    await page.evaluate('document.fonts.ready')
    await page.wait_for_load_state('networkidle')
    await page.wait_for_timeout(200)
    await page.evaluate(FIT)
    files = []
    for i, el in enumerate(await page.query_selector_all('.s')):
        f = pathlib.Path(cartella) / f'{i+1:02d}.jpg'
        await el.screenshot(path=str(f), type='jpeg', quality=92)
        files.append(f.name)
    p.unlink()
    return files
