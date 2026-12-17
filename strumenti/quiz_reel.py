import json, sys, subprocess, math, wave, struct, random
from pathlib import Path
from playwright.sync_api import sync_playwright
REPO = Path('/home/claude/sommelier-da-divano'); A = (REPO / 'assets').as_uri(); F = REPO / 'uscita' / '_extra'
R = [  # (nome, sotto, prezzo €, foto) x2 ; indice del più caro
 (('Dom Pérignon', 'Champagne · Francia', 285, 'dom-perignon'), ('Cristal', 'Champagne · Francia', 350, 'cristal'), 1),
 (('Sassicaia', 'Bolgheri · Italia', 265, 'sassicaia'), ('Opus One', 'Napa Valley · USA', 445, 'opus-one'), 1),
 (('Château Margaux', 'Bordeaux · Francia', 650, 'margaux'), ('Masseto', 'Toscana · Italia', 865, 'masseto'), 1),
 (('Pétrus', 'Pomerol · Francia', 5100, 'petrus'), ('Romanée-Conti', 'Borgogna · Francia', 21700, 'romanee-conti'), 1),
]
# alterna la posizione del vincente per non renderlo prevedibile
SWAP = [False, True, False, True]
FATTI = ['Nato nel 1876 per lo zar Alessandro II', 'Nato dall’unione di Mondavi e Rothschild',
         'Merlot in purezza, dalla costa toscana', 'Costa più di 4 Pétrus messi insieme']
HOOK = 2.9; INTRO = 0.6; CONTA = 5.0; RIV = 2.6; FINE = 3.6
ROUND = INTRO + CONTA + RIV
TOT = HOOK + ROUND * len(R) + FINE
FPS = 30
def eur(v): return f'{v:,}'.replace(',', '.') + ' €'
rounds = []
for i, (a, b, w) in enumerate(R):
    if SWAP[i]: a, b, w = b, a, 1 - w
    rounds.append(dict(a=a, b=b, w=w, t0=HOOK + i * ROUND))
def lato(r, k, pos, fatto=''):
    n, s, p, f = r['a'] if k == 0 else r['b']
    return f'''<div class="lato {pos}" id="L{pos}{r['i']}">
      <div class="pola"><img src="{((REPO / 'foto-ufficiali' / (f + '.jpg')) if (REPO / 'foto-ufficiali' / (f + '.jpg')).exists() else (F / (f + '.jpg'))).as_uri()}"></div>
      <div class="txt"><div class="nome">{n}</div><div class="sub">{s}</div>
      <div class="prezzo" data-v="{p}">{eur(p)}</div>{f'<div class="fatto">{fatto}</div>' if fatto else ''}</div>
      <div class="timbro">PIÙ CARO!</div></div>'''
blocchi = ''
for i, r in enumerate(rounds):
    r['i'] = i
    blocchi += f'<div class="rnd" id="r{i}" data-t0="{r["t0"]}" data-w="{r["w"]}">' + lato(r, 0, 'su', FATTI[i] if r['w'] == 0 else '') + lato(r, 1, 'giu', FATTI[i] if r['w'] == 1 else '') + (f'<div class="num fin">Round finale 😱</div>' if i == len(R) - 1 else f'<div class="num">Round {i+1}/{len(R)}</div>') + '</div>'
html = f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:CB;src:url({A}/fonts/caveatbrush.ttf)}}
@font-face{{font-family:DM;src:url({A}/fonts/dmsans.ttf);font-weight:100 1000}}
*{{margin:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;background:url({A}/paper.jpg) center/cover;font-family:DM;color:#8A1820}}
#top{{position:absolute;left:0;right:0;top:0;height:960px;background:#8A1820}}
#top::after{{content:"";position:absolute;inset:0;background:url({A}/paper.jpg) center/cover;mix-blend-mode:multiply;opacity:.35}}
.hand{{font-family:CB}}
#tit{{position:absolute;left:0;right:0;top:150px;text-align:center;color:#F4EBDD;font:400 96px CB;z-index:5}}
.rnd{{position:absolute;inset:0;opacity:0}}
.num{{position:absolute;right:70px;top:275px;color:#F4EBDD;font:400 46px CB;opacity:.85;z-index:5}}
.lato{{position:absolute;left:0;right:0;height:960px}}
.lato.su{{top:0;color:#F4EBDD}} .lato.giu{{top:960px;color:#8A1820}}
.pola{{position:absolute;left:80px;width:400px;background:#fff;padding:18px 18px 64px;box-shadow:0 26px 44px rgba(40,10,10,.35)}}
.su .pola{{top:350px;transform:rotate(-3deg)}} .giu .pola{{top:90px;transform:rotate(2.5deg)}}
.pola img{{display:block;width:100%;height:440px;object-fit:cover;object-position:50% 45%}}
.txt{{position:absolute;left:530px;right:60px}}
.su .txt{{top:430px}} .giu .txt{{top:150px}}
.nome{{font:400 104px/0.98 CB}}
.sub{{font:500 38px DM;margin-top:14px;opacity:.85}}
.prezzo{{font:400 112px CB;margin-top:26px;white-space:nowrap;opacity:0;transform-origin:0 60%}}
.su .prezzo{{color:#F4EBDD}}
.fatto{{font:500 40px/1.25 DM;margin-top:16px;max-width:470px;opacity:0}}
.num.fin{{font-size:56px;opacity:1;color:#F2C46B}}
.mini{{position:absolute;width:250px;background:#fff;padding:12px 12px 40px;box-shadow:0 18px 30px rgba(40,10,10,.3)}}
.mini img{{display:block;width:100%;height:300px;object-fit:cover}}
#fine .score{{margin-top:34px;font:400 64px/1.25 CB;text-align:left}}
#fine .score b{{display:inline-block;min-width:150px;font-weight:400;color:#F4EBDD;background:#8A1820;border-radius:16px;padding:0 16px 6px;margin-right:22px;text-align:center}}
.timbro{{position:absolute;left:150px;font:400 86px CB;padding:0 30px 10px;border-radius:20px;opacity:0;z-index:4;white-space:nowrap}}
.su .fatto{{font:500 40px/1.25 DM;margin-top:16px;max-width:470px;opacity:0}}
.num.fin{{font-size:56px;opacity:1;color:#F2C46B}}
.mini{{position:absolute;width:250px;background:#fff;padding:12px 12px 40px;box-shadow:0 18px 30px rgba(40,10,10,.3)}}
.mini img{{display:block;width:100%;height:300px;object-fit:cover}}
#fine .score{{margin-top:34px;font:400 64px/1.25 CB;text-align:left}}
#fine .score b{{display:inline-block;min-width:150px;font-weight:400;color:#F4EBDD;background:#8A1820;border-radius:16px;padding:0 16px 6px;margin-right:22px;text-align:center}}
.timbro{{top:770px;left:60px;background:#F4EBDD;color:#8A1820}} .giu .fatto{{font:500 40px/1.25 DM;margin-top:16px;max-width:470px;opacity:0}}
.num.fin{{font-size:56px;opacity:1;color:#F2C46B}}
.mini{{position:absolute;width:250px;background:#fff;padding:12px 12px 40px;box-shadow:0 18px 30px rgba(40,10,10,.3)}}
.mini img{{display:block;width:100%;height:300px;object-fit:cover}}
#fine .score{{margin-top:34px;font:400 64px/1.25 CB;text-align:left}}
#fine .score b{{display:inline-block;min-width:150px;font-weight:400;color:#F4EBDD;background:#8A1820;border-radius:16px;padding:0 16px 6px;margin-right:22px;text-align:center}}
.timbro{{top:520px;background:#8A1820;color:#F4EBDD}}
#cerchio{{position:absolute;left:540px;top:960px;width:250px;height:250px;margin:-125px;border-radius:50%;background:#F4EBDD;border:10px solid #8A1820;z-index:10;display:flex;align-items:center;justify-content:center;font:400 150px CB;color:#8A1820;box-shadow:0 14px 30px rgba(40,10,10,.35)}}
#anello{{position:absolute;left:540px;top:960px;width:290px;height:290px;margin:-145px;z-index:11}}
#hook{{position:absolute;inset:0;z-index:20;display:flex;flex-direction:column;align-items:center;justify-content:center;background:url({A}/paper.jpg) center/cover;text-align:center;padding:0 80px}}
#hook h1{{font:400 150px/1 CB}} #hook p{{font:500 50px DM;margin-top:40px}}

#fine{{position:absolute;inset:0;z-index:20;display:flex;flex-direction:column;align-items:center;justify-content:center;background:url({A}/paper.jpg) center/cover;text-align:center;padding:0 80px;opacity:0}}
#fine h1{{font:400 130px/1.02 CB}} #fine p{{font:500 52px DM;margin-top:30px}} #fine img{{width:600px;margin-top:30px}}
#fine .pill{{display:inline-block;margin-top:40px;font:400 64px CB;color:#F4EBDD;background:#8A1820;border-radius:999px;padding:4px 44px 14px}}
.hd{{position:absolute;right:70px;top:80px;font:400 40px CB;color:#F4EBDD;opacity:.8;z-index:6}}
</style></head><body>
<div id="top"></div>
<div id="tit">Quale costa di più?</div><div class="hd">@sommelierdadivano</div>
{blocchi}
<svg id="anello" viewBox="0 0 100 100"><circle id="arc" cx="50" cy="50" r="46" fill="none" stroke="#F4EBDD" stroke-width="5" stroke-linecap="round" transform="rotate(-90 50 50)" pathLength="100" stroke-dasharray="100" stroke-dashoffset="0"/></svg>
<div id="cerchio">VS</div>
<div id="hook"><h1>Quale costa<br>di più?</h1><p>4 round · l’ultimo è quasi impossibile</p><div style="position:relative;width:920px;height:560px">{''.join(f'<div class="mini" data-i="{k}"><img src="{((REPO / "foto-ufficiali" / (f + ".jpg")) if (REPO / "foto-ufficiali" / (f + ".jpg")).exists() else (F / (f + ".jpg"))).as_uri()}"></div>' for k, f in enumerate(['sassicaia', 'masseto', 'romanee-conti', 'opus-one', 'petrus']))}</div></div>
<div id="fine"><h1>Quante ne hai<br>indovinate?</h1><div class="score"><b>4/4</b>Sommelier vero 🍷<br><b>2-3</b>Sommelier da divano 🛋️<br><b>0-1</b>Serve un ripasso 📚</div><p>Scrivi il tuo punteggio nei commenti 👇</p><span class="pill">Segui @sommelierdadivano</span></div>
<script>
const R={json.dumps([dict(t0=r['t0'], w=r['w']) for r in rounds])},HOOK={HOOK},INTRO={INTRO},CONTA={CONTA},RIV={RIV},TOT={TOT};
const cl=x=>Math.max(0,Math.min(1,x)),eo=x=>1-Math.pow(1-x,3),eb=x=>{{const c=2;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)}};
const $=id=>document.getElementById(id);
const fmt=v=>Math.round(v).toString().replace(/\\B(?=(\\d{{3}})+(?!\\d))/g,'.')+' €';
window.render=function(t){{
  // apertura
  const h=$('hook');h.style.opacity=t<HOOK-0.3?1:1-cl((t-(HOOK-0.3))/0.3);
  h.querySelector('h1').style.transform=`scale(${{0.7+0.3*eb(cl(t/0.45))}})`;
  h.querySelectorAll('.mini').forEach(m=>{{const k=+m.dataset.i,p=eb(cl((t-0.2-k*0.12)/0.4));const ang=(k-2)*11;
    m.style.left=`${{335+(k-2)*150}}px`;m.style.top=`${{110+Math.abs(k-2)*35}}px`;m.style.opacity=p>0?1:0;
    m.style.transform=`translateY(${{(1-p)*700}}px) rotate(${{ang*p}}deg) scale(${{0.8+0.2*p}})`;}});
  let cerchio='VS', arco=0, cs=1, urg=false;
  R.forEach((r,i)=>{{
    const el=$('r'+i), d=t-r.t0, on=d>=0&&d<INTRO+CONTA+RIV;
    el.style.opacity=on?1:0; if(!on)return;
    const out=cl((d-(INTRO+CONTA+RIV-0.3))/0.3);
    ['su','giu'].forEach((p,k)=>{{
      const L=$('L'+p+i); const dir=k?1:-1;
      const ent=eb(cl(d/0.5));
      L.style.transform=`translateX(${{(1-ent)*dir*1100 + out*dir*-1100}}px)`;
      const rv=d-(INTRO+CONTA), win=(r.w===k);
      const pr=L.querySelector('.prezzo'), tb=L.querySelector('.timbro'), pol=L.querySelector('.pola');
      if(rv>0){{const p2=cl(rv/0.25);pr.style.opacity=1;pr.style.transform=`scale(${{0.5+0.5*eb(p2)}})`;
        pr.textContent=fmt(+pr.dataset.v*eo(cl(rv/0.7)));
        if(win){{const p3=cl((rv-0.7)/0.22);tb.style.opacity=p3>0?1:0;const fa=L.querySelector('.fatto');if(fa){{const p4=cl((rv-1.0)/0.35);fa.style.opacity=p4;fa.style.transform=`translateY(${{(1-eo(p4))*20}}px)`;}}tb.style.transform=`rotate(-8deg) scale(${{2.4-1.4*eo(p3)}})`;pol.style.filter='none';
          L.style.transform+=` scale(${{1+0.04*Math.sin(cl((rv-0.7)/0.4)*Math.PI)}})`;}}
        else{{pol.style.filter=`grayscale(${{cl((rv-0.7)/0.3)}})`;L.style.opacity=1-0.45*cl((rv-0.7)/0.3);tb.style.opacity=0;}}
      }}else{{pr.style.opacity=0;tb.style.opacity=0;pol.style.filter='none';L.style.opacity=1;}}
    }});
    const c=d-INTRO;
    if(c>=0&&c<CONTA){{cerchio=String(5-Math.floor(c));arco=c/CONTA;const f=c%1;urg=c>=3;cs=1+(urg?0.32:0.18)*Math.exp(-f*7);}}
    else if(c>=CONTA){{cerchio='!';arco=1;cs=1+0.25*Math.exp(-(c-CONTA)*6);}}
    else{{cerchio='VS';cs=eb(cl(d/0.4));}}
  }});
  if(t<HOOK||t>TOT-{FINE}){{cerchio='';}}
  const ce=$('cerchio');ce.textContent=cerchio;ce.style.fontSize=cerchio==='VS'?'100px':'150px';ce.style.background=urg?'#8A1820':'#F4EBDD';ce.style.color=urg?'#F4EBDD':'#8A1820';ce.style.borderColor=urg?'#F4EBDD':'#8A1820';ce.style.transform=`scale(${{cerchio?cs:0}})`;
  $('arc').setAttribute('stroke-dashoffset',arco*100);$('anello').style.opacity=(cerchio&&cerchio!=='VS')?1:0;
  const tf=t-(TOT-{FINE});const fi=$('fine');fi.style.opacity=cl(tf/0.3);
  fi.querySelector('h1').style.transform=`scale(${{0.7+0.3*eb(cl(tf/0.45))}})`;
  fi.querySelector('.score').style.transform=`translateY(${{(1-eo(cl((tf-0.2)/0.5)))*600}}px)`;
}};
</script></body></html>'''
Path('q.html').write_text(html, encoding='utf-8')
# effetti sonori: tic ogni secondo, ding alla rivelazione, whoosh all'entrata
SR = 44100; N = int(SR * TOT); buf = [0.0] * N; rnd = random.Random(5)
def add(t0, dur, fn, v):
    i0 = int(t0 * SR)
    for k in range(int(dur * SR)):
        if 0 <= i0 + k < N: buf[i0 + k] += v * fn(k / SR)
for r in rounds:
    add(r['t0'] - 0.05, 0.4, lambda x: rnd.uniform(-1, 1) * math.sin(math.pi * x / 0.4) ** 2, 0.18)
    for s in range(5):
        tt = r['t0'] + INTRO + s
        add(tt, 0.08, lambda x: (math.sin(2*math.pi*(1800 if s < 4 else 2200)*x)) * math.exp(-x * 60), 0.35 + s * 0.05)
    tr = r['t0'] + INTRO + CONTA
    add(tr, 1.2, lambda x: (math.sin(2*math.pi*1046*x) + .6*math.sin(2*math.pi*1568*x) + .3*math.sin(2*math.pi*2093*x)) * math.exp(-x * 4), 0.35)
    add(tr + 0.7, 0.35, lambda x: (math.sin(2*math.pi*(70+60*math.exp(-x*15))*x)) * math.exp(-x * 9), 0.6)
add(0.05, 0.35, lambda x: math.sin(2*math.pi*(400+1200*x)*x) * math.exp(-x * 8), 0.3)
add(TOT - FINE, 0.4, lambda x: rnd.uniform(-1, 1) * math.sin(math.pi * x / 0.4) ** 2, 0.2)
m = max(abs(v) for v in buf) or 1
with wave.open('sfx.wav', 'w') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(b''.join(struct.pack('<h', int(v / m * 0.8 * 32767)) for v in buf))
prove = [float(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 else None
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1920})
    pg.goto(Path('q.html').resolve().as_uri()); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
    if prove:
        for t in prove:
            pg.evaluate(f'render({t})'); pg.screenshot(path=f'p-{t:05.2f}.jpg', type='jpeg', quality=85)
    else:
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', str(FPS), '-i', '-', '-i', 'sfx.wav',
              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-shortest', '-movflags', '+faststart', 'quiz.tmp.mp4'], stdin=subprocess.PIPE)
        for f in range(int(TOT * FPS)):
            pg.evaluate(f'render({f / FPS})'); ff.stdin.write(pg.screenshot(type='jpeg', quality=92))
        ff.stdin.close(); ff.wait(); Path('quiz.tmp.mp4').rename('quiz.mp4')
    b.close()
print('durata', TOT)
