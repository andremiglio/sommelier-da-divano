"""Reel verticale 1080x1920 animato nello stile Sommelier da Divano.

Uso:  python -m robot.reel <cartella-uscita>   (es. uscita/2026-12-21)
La pagina HTML ha una funzione render(t) deterministica: per ogni fotogramma
si imposta il tempo, si scatta un JPEG e si manda a ffmpeg.
"""
import json, subprocess, sys, wave, struct, math, random
from pathlib import Path
from playwright.sync_api import sync_playwright

RADICE = Path(__file__).resolve().parent.parent
A = (RADICE / 'assets').as_uri()
FPS = 30

# Copione del reel sul mito della temperatura (poi verrà letto dal foglio)
COPIONE = {
    'rubrica': 'Mito da sfatare',
    'hook': '«Il rosso va servito a temperatura ambiente»',
    'timbro': 'FALSO',
    'hook_sotto': 'O meglio: era vero ai tempi dei nonni.',
    'scene': [
        {'tipo': 'termo', 'kicker': 'Il problema', 'titolo': 'Quale ambiente?',
         'da': 12, 'a': 22, 'etichetta': 'Il tuo salotto', 'range': '20–22 °C',
         'testo': 'A quella temperatura un rosso sa di alcol e perde freschezza.'},
        {'tipo': 'termo', 'kicker': 'La risposta', 'titolo': 'Dalla cantina dei nonni.',
         'da': 22, 'a': 16, 'etichetta': 'La cantina dei nonni', 'range': '15–17 °C',
         'testo': 'Le case sono cambiate. La frase no.'},
        {'tipo': 'lista', 'kicker': 'Quindi, oggi', 'titolo': 'Ogni rosso ha la sua',
         'righe': [['Giovani e leggeri', '14–16 °C'], ['Medio corpo', '16–18 °C'], ['Corposi e invecchiati', '18–20 °C']]},
        {'tipo': 'orologio', 'kicker': 'Bottiglia troppo calda?', 'titolo': 'Qualche minuto in frigo.',
         'minuti': 10, 'testo': 'Nel bicchiere si scalda in fretta. Non è un’eresia, è un trucco.'},
        {'tipo': 'cta', 'titolo': 'Tu come lo servi?', 'testo': 'Scrivilo nei commenti',
         'segui': 'Segui @sommelierdadivano'},
    ],
}

VOF = {
 'lacrime': {
    'vof': True, 'rubrica': 'Vero o falso', 'timbro': 'FALSO',
    'hook': '«Più lacrime nel bicchiere = vino più buono»',
    'hook_sotto': 'Le lacrime dicono altro.',
    'scene': [
        {'tipo': 'ill', 'kicker': 'Cosa sono', 'titolo': 'Alcol che evapora.', 'img': 'calice',
         'testo': 'L’alcol evapora prima dell’acqua e trascina il vino su per il vetro. Poi ricade in gocce.'},
        {'tipo': 'lista', 'kicker': 'Quindi', 'titolo': 'Le lacrime ti dicono…',
         'righe': [['Tante e lente', 'più alcol'], ['Anche nei dolci', 'più zucchero'], ['La qualità?', 'no']]},
        {'tipo': 'ill', 'kicker': 'Per capire se è buono', 'titolo': 'Annusa e assaggia.', 'img': 'pers-annusa',
         'testo': 'Profumi, equilibrio, quanto resta in bocca: è lì che si vede.'},
        {'tipo': 'cta', 'titolo': 'Lo sapevi?', 'testo': 'Mandalo a chi fa roteare il calice con aria esperta',
         'segui': 'Segui @sommelierdadivano'},
    ]},
 'botto': {
    'vof': True, 'rubrica': 'Vero o falso', 'timbro': 'VERO',
    'hook': '«Lo spumante si apre senza il botto»',
    'hook_sotto': 'Il sommelier lo apre con un sospiro.',
    'scene': [
        {'tipo': 'ill', 'kicker': 'Perché', 'titolo': 'Il botto spreca bollicine.', 'img': 'bottiglia',
         'testo': 'Il gas esce tutto insieme e spesso si porta via anche un po’ di vino.'},
        {'tipo': 'lista', 'kicker': 'Come si fa', 'titolo': 'In 3 mosse',
         'righe': [['1. Inclina', 'a 45°'], ['2. Ruota', 'la bottiglia'], ['3. Il tappo', 'esce piano']]},
        {'tipo': 'ill', 'kicker': 'E sempre', 'titolo': 'Il pollice sul tappo.', 'img': 'tappo',
         'testo': 'Dentro ci sono fino a 6 atmosfere di pressione: un tappo libero può fare male.'},
        {'tipo': 'cta', 'titolo': 'Tu col botto o senza?', 'testo': 'Scrivilo nei commenti',
         'segui': 'Segui @sommelierdadivano'},
    ]},
}

DUR = {'ill': 3.6, 'hook': 3.8, 'termo': 3.6, 'lista': 3.6, 'orologio': 3.2, 'cta': 3.4}
TR = 0.35  # durata transizione


def tempi_hook(c):
    """Istanti chiave dell'apertura: fine parole, conto alla rovescia, timbro."""
    n = len(c['hook'].split())
    fine = 0.25 + n * 0.14
    if c.get('vof'):
        conta = [fine + 0.35 + i * 0.6 for i in range(3)]
        stamp = conta[-1] + 0.6
        return {'pol': fine + 0.1, 'conta': conta, 'stamp': stamp, 'durata': stamp + 1.9}
    return {'pol': fine + 0.1, 'conta': [], 'stamp': fine + 0.75, 'durata': DUR['hook']}


def timeline(c):
    t, out = 0.0, []
    for s in [{'tipo': 'hook'}] + c['scene']:
        d = tempi_hook(c)['durata'] if s['tipo'] == 'hook' else DUR[s['tipo']]
        out.append((t, t + d)); t += d
    return out, t


def html(c, foto):
    tl, tot = timeline(c)
    parti = []
    # scena 0: hook
    parole = ''.join(f'<span class="w" data-in="{0.25 + i*0.14:.2f}" data-a="pop">{w}</span> '
                     for i, w in enumerate(c['hook'].split()))
    th = tempi_hook(c)
    t_pol, t_stamp = th['pol'], th['stamp']
    pol = f'''<div class="pola" data-in="{t_pol:.2f}" data-a="drop"><img src="{foto}"></div>''' if foto else ''
    if c.get('vof'):
        conta = ''.join(f'<div class="conta hand" data-in="{t:.2f}" data-out="{t+0.58:.2f}" data-a="pop">{3-i}</div>'
                        for i, t in enumerate(th['conta']))
        dopo = 'pers-ok' if c['timbro'] == 'VERO' else 'pers-sorpreso'
        colore = '#2F5D3A' if c['timbro'] == 'VERO' else '#8A1820'
        parti.append(f'''<section class="sc vof" data-from="{tl[0][0]}" data-to="{tl[0][1]}">
      <div class="pill" data-in="0.05" data-a="pop">Vero o falso?</div>
      <h1 class="hand hook">{parole}</h1>
      <img class="vchar" src="{A}/illustrazioni/pers-pensa.png" data-in="{t_pol:.2f}" data-out="{t_stamp:.2f}" data-a="up">
      <img class="vchar" src="{A}/illustrazioni/{dopo}.png" data-in="{t_stamp:.2f}" data-a="pop">
      {conta}
      <div class="stamp vstamp" style="background:{colore}" data-in="{t_stamp:.2f}" data-a="stamp">{c['timbro']}</div>
      <p class="sotto vsotto" data-in="{t_stamp+0.6:.2f}" data-a="up">{c['hook_sotto']}</p></section>''')
    else:
        parti.append(f'''<section class="sc" data-from="{tl[0][0]}" data-to="{tl[0][1]}">
      <div class="pill" data-in="0.05" data-a="pop">{c['rubrica']}</div>
      <h1 class="hand hook">{parole}</h1>{pol}
      <div class="stamp" data-in="{t_stamp:.2f}" data-a="stamp">{c['timbro']}</div>
      <p class="sotto" data-in="{t_stamp+0.6:.2f}" data-a="up">{c['hook_sotto']}</p></section>''')
    for (a, b), s in zip(tl[1:], c['scene']):
        k = f'<p class="kick hand2" data-in="{a+0.15:.2f}" data-a="up">{s.get("kicker","")}</p>' if s.get('kicker') else ''
        tit = f'<h2 class="hand tit" data-in="{a+0.3:.2f}" data-a="up">{s["titolo"]}</h2>'
        if s['tipo'] == 'termo':
            corpo = f'''<div class="termo-box" data-in="{a+0.45:.2f}" data-a="up">
              <svg class="term" viewBox="0 0 160 640"><g class="crayon">
                <rect x="55" y="20" width="50" height="500" rx="25" fill="none" stroke="currentColor" stroke-width="7"/>
                <circle cx="80" cy="560" r="58" fill="currentColor"/>
                <rect class="merc" data-t0="{a+0.6:.2f}" data-t1="{a+1.9:.2f}" data-da="{s['da']}" data-a2="{s['a']}" x="68" width="24" rx="12" fill="currentColor"/>
                {''.join(f'<line x1="112" x2="{132 if g%5==0 else 124}" y1="{y}" y2="{y}" stroke="currentColor" stroke-width="5"/>' for g in range(10,27) for y in [500-(g-10)*28])}
              </g></svg>
              <div class="termo-lato">
                <div class="gradi hand"><span data-count="{s['da']},{s['a']},{a+0.6:.2f},{a+1.9:.2f}">{s['da']}</span><small>°C</small></div>
                <p class="eti hand2" data-in="{a+1.9:.2f}" data-a="up">{s['etichetta']}: <b>{s['range']}</b></p>
              </div></div>
              <p class="testo" data-in="{a+2.2:.2f}" data-a="up">{s['testo']}</p>'''
        elif s['tipo'] == 'ill':
            corpo = f'''<p class="testo" data-in="{a+0.6:.2f}" data-a="up">{s['testo']}</p>
              <img class="illimg" src="{A}/illustrazioni/{s['img']}.png" data-in="{a+0.9:.2f}" data-a="pop">'''
        elif s['tipo'] == 'lista':
            corpo = '<div class="lista">' + ''.join(
                f'''<div class="riga" data-in="{a+0.7+i*0.45:.2f}" data-a="left"><span>{x}</span><b class="hand">{y}</b>
                <i class="linea" data-in="{a+0.85+i*0.45:.2f}" data-a="draw"></i></div>''' for i, (x, y) in enumerate(s['righe'])) + '</div>'
        elif s['tipo'] == 'orologio':
            corpo = f'''<div class="orol" data-in="{a+0.45:.2f}" data-a="pop"><svg viewBox="0 0 300 300"><g class="crayon">
                <circle cx="150" cy="150" r="120" fill="none" stroke="currentColor" stroke-width="7" opacity=".3"/>
                <circle class="arco" data-t0="{a+0.6:.2f}" data-t1="{a+2.0:.2f}" cx="150" cy="150" r="120" fill="none" stroke="currentColor" stroke-width="16" stroke-linecap="round" transform="rotate(-90 150 150)" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100"/></g></svg>
                <div class="minuti hand"><span data-count="0,{s['minuti']},{a+0.6:.2f},{a+2.0:.2f}">0</span><small>min</small></div></div>
                <p class="testo" data-in="{a+2.0:.2f}" data-a="up">{s['testo']}</p>'''
        else:  # cta
            k = ''
            tit = f'<h2 class="hand tit big" data-in="{a+0.15:.2f}" data-a="pop">{s["titolo"]}</h2>'
            corpo = f'''<p class="testo grande" data-in="{a+0.6:.2f}" data-a="up">{s['testo']} 👇</p>
              <img class="char" src="{A}/char-cut.png" data-in="{a+0.9:.2f}" data-a="right">
              <p class="segui hand2" data-in="{a+1.5:.2f}" data-a="up">{s['segui']}</p>'''
        parti.append(f'<section class="sc {s["tipo"]}" data-from="{a}" data-to="{b}">{k}{tit}{corpo}</section>')

    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:"Caveat Brush";src:url({A}/fonts/caveatbrush.ttf)}}
@font-face{{font-family:"Caveat";src:url({A}/fonts/caveat.ttf);font-weight:400 700}}
@font-face{{font-family:"DM Sans";src:url({A}/fonts/dmsans.ttf);font-weight:100 1000}}
*{{margin:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;background:url({A}/paper.jpg) center/cover;color:#8A1820;font-family:"DM Sans"}}
.hand{{font-family:"Caveat Brush";font-weight:400;filter:url(#crayon)}}
.hand2{{font-family:"Caveat";font-weight:700;filter:url(#crayon)}}
.crayon{{filter:url(#crayon)}}
.sc{{position:absolute;inset:0;padding:300px 96px 380px;display:flex;flex-direction:column;justify-content:center}}
[data-a]{{will-change:transform,opacity}}
.pill{{position:absolute;top:230px;left:96px;font:400 50px "Caveat Brush";border:5px solid currentColor;border-radius:999px;padding:4px 34px 10px;filter:url(#crayon)}}
.hook{{font-size:132px;line-height:1.02;margin-top:40px}}
.w{{display:inline-block}}
.pola{{align-self:flex-end;width:520px;background:#fff;padding:22px 22px 70px;margin-top:40px;box-shadow:0 30px 50px rgba(70,20,20,.28);transform-origin:50% 0}}
.pola img{{display:block;width:100%;aspect-ratio:4/5;object-fit:cover}}
.stamp{{position:absolute;right:150px;top:1060px;font:400 170px "Caveat Brush";color:#fff;border:12px solid #fff;border-radius:30px;padding:0 40px 10px;filter:url(#crayon) drop-shadow(0 6px 10px rgba(0,0,0,.35))}}
.sotto{{position:absolute;left:96px;top:1290px;width:330px;font-size:44px;line-height:1.25}}
.kick{{font-size:64px;margin-bottom:10px}}
.tit{{font-size:120px;line-height:1.0;margin-bottom:40px}}
.tit.big{{font-size:150px}}
.termo-box{{display:flex;align-items:center;gap:56px}}
.term{{width:170px;height:680px;flex:none}}
.gradi{{font-size:250px;line-height:.9}} .gradi small{{font-size:110px;margin-left:8px}}
.eti{{font-size:62px;line-height:1.1;margin-top:24px}} .eti b{{font-family:"Caveat Brush";font-weight:400}}
.testo{{font-size:52px;line-height:1.3;margin-top:50px}}
.testo.grande{{font-size:62px;margin-top:10px}}
.lista{{margin-top:10px}}
.riga{{position:relative;display:flex;justify-content:space-between;align-items:baseline;padding:34px 0}}
.riga span{{font-size:50px}} .riga b{{font-size:92px;white-space:nowrap}}
.linea{{position:absolute;left:0;right:0;bottom:0;height:7px;background:currentColor;opacity:.5;border-radius:4px;transform-origin:0 50%;filter:url(#crayon)}}
.orol{{position:relative;width:560px;height:560px;align-self:center}} .orol svg{{width:100%;height:100%}}
.minuti{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:230px}} .minuti small{{font-size:90px;margin:90px 0 0 10px}}
.char{{width:860px;align-self:flex-end;margin:50px -40px 0 0;filter:url(#crayon)}}
.segui{{font-size:70px;margin-top:30px}}
.bar{{position:absolute;left:96px;right:96px;top:180px;height:8px;border-radius:4px;background:rgba(138,24,32,.15)}}
.bar i{{display:block;height:100%;background:#8A1820;border-radius:4px;transform-origin:0 50%}}
.sc.vof{{justify-content:flex-start;padding-top:330px}}
.vof .hook{{font-size:118px}}
.vchar{{position:absolute;right:70px;top:1010px;width:520px;height:520px;object-fit:contain;filter:url(#crayon)}}
.conta{{position:absolute;left:140px;top:960px;font-size:380px;line-height:1}}
.vstamp{{right:auto;left:80px;top:1090px;color:#F4EBDD;border-color:#F4EBDD;font-size:150px}}
.vsotto{{top:1340px;width:430px;font-size:46px}}
.illimg{{width:600px;height:560px;object-fit:contain;align-self:center;margin-top:30px;filter:url(#crayon)}}
.handle{{position:absolute;right:96px;top:200px;font-size:40px !important;font:400 46px "Caveat Brush";opacity:.85;filter:url(#crayon)}}
</style></head><body>
<svg width="0" height="0" style="position:absolute"><filter id="crayon" x="-5%" y="-5%" width="110%" height="110%">
<feTurbulence id="tb" type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="3" result="w"/>
<feDisplacementMap in="SourceGraphic" in2="w" scale="6" xChannelSelector="R" yChannelSelector="G" result="d"/>
<feTurbulence type="fractalNoise" baseFrequency="0.6" numOctaves="2" seed="9" result="g"/>
<feColorMatrix in="g" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -1.5 1.72" result="gm"/>
<feComposite in="d" in2="gm" operator="in"/></filter></svg>
<div class="bar"><i id="bar"></i></div>
{''.join(parti)}
<div class="handle">@sommelierdadivano</div>
<script>
const TOT={tot}, TR={TR};
const cl=(x)=>Math.max(0,Math.min(1,x));
const eo=(x)=>1-Math.pow(1-x,3);
const eb=(x)=>{{const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2);}};
function anim(el,t){{
  const t0=+el.dataset.in, a=el.dataset.a, p=cl((t-t0)/(a==='stamp'?0.22:a==='draw'?0.6:0.45));
  let tr='',op=1;
  if(a==='pop'){{const k=eb(p);tr=`scale(${{0.4+0.6*k}})`;op=cl(p*3);}}
  else if(a==='up'){{tr=`translateY(${{(1-eo(p))*60}}px)`;op=eo(p);}}
  else if(a==='left'){{tr=`translateX(${{(1-eo(p))*-140}}px)`;op=eo(p);}}
  else if(a==='right'){{tr=`translateX(${{(1-eo(p))*400}}px)`;op=eo(p);}}
  else if(a==='drop'){{const k=eb(p);tr=`translateY(${{(1-k)*-900}}px) rotate(${{4-(1-k)*20}}deg)`;op=cl(p*4);}}
  else if(a==='stamp'){{tr=`rotate(-10deg) scale(${{2.6-1.6*eo(p)}})`;op=cl(p*2);}}
  else if(a==='draw'){{tr=`scaleX(${{eo(p)}})`;op=p>0?1:0;}}
  if(el.dataset.out&&t>=+el.dataset.out)op=0;
  el.style.transform=tr; el.style.opacity=op;
}}
window.render=function(t){{
  document.getElementById('tb').setAttribute('seed', 3+Math.floor(t*8)%4);
  document.getElementById('bar').style.transform=`scaleX(${{cl(t/TOT)}})`;
  for(const s of document.querySelectorAll('.sc')){{
    const a=+s.dataset.from,b=+s.dataset.to;
    if(t<a-0.001||t>b){{s.style.display='none';continue;}}
    s.style.display='flex';
    const e=cl((t-(b-TR))/TR);
    // scossa quando arriva il timbro
    let sh='';
    const st=s.querySelector('[data-a=stamp]');
    if(st){{const d=t-(+st.dataset.in)-0.22; if(d>0&&d<0.3){{const k=(1-d/0.3)*14;sh=` translate(${{Math.sin(d*90)*k}}px,${{Math.cos(d*70)*k}}px)`;}}}}
    s.style.transform=`translateY(${{-eo(e)*120}}px)`+sh; s.style.opacity=1-e;
    for(const el of s.querySelectorAll('[data-in]')) anim(el,t);
    for(const el of s.querySelectorAll('[data-count]')){{const [f,to,t0,t1]=el.dataset.count.split(',').map(Number);el.textContent=Math.round(f+(to-f)*eo(cl((t-t0)/(t1-t0))));}}
    for(const m of s.querySelectorAll('.merc')){{const f=+m.dataset.da,to=+m.dataset.a2,p=eo(cl((t-m.dataset.t0)/(m.dataset.t1-m.dataset.t0)));const g=f+(to-f)*p;const top=500-(g-10)*28;m.setAttribute('y',top);m.setAttribute('height',560-top);}}
    for(const m of s.querySelectorAll('.arco')){{const p=eo(cl((t-m.dataset.t0)/(m.dataset.t1-m.dataset.t0)));m.setAttribute('stroke-dashoffset',100-100*p);}}
  }}
}};
</script></body></html>''', tl, tot


def suoni(tl, tot, c, dest):
    """Effetti sonori sintetizzati: tic sulle parole, colpo sul timbro, fruscio nei cambi scena."""
    sr = 44100
    buf = [0.0] * int(sr * tot)
    rnd = random.Random(7)

    def add(t0, dur, fn, vol):
        i0 = int(t0 * sr)
        for i in range(int(dur * sr)):
            if i0 + i < len(buf):
                buf[i0 + i] += vol * fn(i / sr)

    n = len(c['hook'].split())
    for i in range(n):
        add(0.25 + i * 0.14, 0.06, lambda x: math.sin(2 * math.pi * 1400 * x) * math.exp(-x * 70), 0.18)
    th = tempi_hook(c)
    for t in th['conta']:
        add(t, 0.12, lambda x: math.sin(2 * math.pi * 620 * x) * math.exp(-x * 30), 0.3)
    t_stamp = th['stamp'] + 0.2
    add(t_stamp, 0.35, lambda x: (math.sin(2 * math.pi * 70 * x) + 0.5 * rnd.uniform(-1, 1) * math.exp(-x * 40)) * math.exp(-x * 11), 0.55)
    for a, b in tl[1:]:
        add(a - TR, 0.45, lambda x: rnd.uniform(-1, 1) * math.sin(math.pi * x / 0.45) ** 2, 0.07)
        add(a + 0.3, 0.06, lambda x: math.sin(2 * math.pi * 900 * x) * math.exp(-x * 60), 0.12)
    m = max(1e-6, max(abs(v) for v in buf))
    with wave.open(str(dest), 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(b''.join(struct.pack('<h', int(max(-1, min(1, v / m * 0.8)) * 32767)) for v in buf))


def crea(cartella, copione=COPIONE, anteprime=None):
    cartella = Path(cartella)
    foto = cartella / 'foto.jpg'
    pagina, tl, tot = html(copione, foto.resolve().as_uri() if foto.exists() else None)
    (cartella / '_reel.html').write_text(pagina, encoding='utf-8')
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 1080, 'height': 1920})
        pg.goto((cartella / '_reel.html').resolve().as_uri())
        pg.evaluate('document.fonts.ready')
        if anteprime:
            for t in anteprime:
                pg.evaluate(f'render({t})')
                pg.screenshot(path=str(cartella / f'_prova-{t:05.2f}.jpg'), type='jpeg', quality=90)
            b.close(); return
        tmp = cartella / '_reel-video.tmp.mp4'
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', str(FPS), str(tmp)],
                              stdin=subprocess.PIPE)
        for f in range(int(tot * FPS)):
            pg.evaluate(f'render({f / FPS})')
            ff.stdin.write(pg.screenshot(type='jpeg', quality=92))
        ff.stdin.close(); ff.wait(); b.close()
    wav = cartella / '_suoni.wav'
    suoni(tl, tot, copione, wav)
    fin = cartella / 'reel.tmp.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(tmp), '-i', str(wav), '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '128k', '-ar', '48000', '-shortest', '-movflags', '+faststart', str(fin)], check=True)
    fin.rename(cartella / 'reel.mp4')
    for x in (tmp, wav, cartella / '_reel.html'):
        x.unlink(missing_ok=True)
    return cartella / 'reel.mp4'


if __name__ == '__main__':
    cop = VOF[sys.argv[2]] if len(sys.argv) > 2 else COPIONE
    ant = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
    print(crea(sys.argv[1], cop, ant))
