# Illustrazioni a pastello per le copertine (stile del logo)

def L(d, w=9):  # crayon line path
    return f'<path d="{d}" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'

def hatch(x0, y0, x1, y1, step=16, w=6, clip=None):
    s = ''.join(f'<line x1="{x}" y1="{y1}" x2="{x+ (y1-y0)}" y2="{y0}" stroke="currentColor" stroke-width="{w}" stroke-linecap="round"/>' for x in range(x0 - (y1 - y0), x1, step))
    return f'<g clip-path="url(#{clip})">{s}</g>' if clip else s

def ill(name):
    if name == 'thermo':
        return f'''<svg viewBox="0 0 300 540"><defs><clipPath id="tc"><rect x="132" y="170" width="36" height="250"/><circle cx="150" cy="440" r="58"/></clipPath></defs>
{L("M112 400 V70 a38 38 0 0 1 76 0 V400")}{L("M112 400 a70 70 0 1 0 76 0")}{hatch(70,160,230,500,15,6,'tc')}
{''.join(L(f"M206 {80+i*34} h{36 if i%2==0 else 22}",7) for i in range(9))}
<text x="250" y="92" font-family="Caveat Brush" font-size="46" fill="currentColor">22°</text><text x="250" y="296" font-family="Caveat Brush" font-size="46" fill="currentColor">16°</text>
{L("M40 150 l24 14 M30 210 h28 M44 268 l22 -12",7)}</svg>'''
    if name == 'stones':
        return f'''<svg viewBox="0 0 400 540"><defs><clipPath id="bc"><path d="M150 250 c0-50 34-70 34-94 V60 h32 v96 c0 24 34 44 34 94 V488 c0 12-8 18-18 18 H168 c-10 0-18-6-18-18Z"/></clipPath></defs>
{L("M150 250 c0-50 34-70 34-94 V60 h32 v96 c0 24 34 44 34 94 V488 c0 12-8 18-18 18 H168 c-10 0-18-6-18-18Z")}{L("M180 60 h40 v34 h-40Z",8)}
{hatch(140,96,260,280,16,6,'bc')}{L("M166 300 h68 v120 h-68Z",7)}{L("M180 340 h40 M186 362 h28 M190 384 h20",6)}
{L("M20 500 q30-26 60 0 q-30 16 -60 0Z",7)}{L("M270 506 q36-30 72 0 q-36 18 -72 0Z",7)}{L("M330 474 q22-18 44 0 q-22 12 -44 0Z",7)}{L("M84 512 q18-14 36 0",7)}</svg>'''
    if name == 'sea':
        return f'''<svg viewBox="0 0 420 540">{L("M10 70 q50-26 100 0 t100 0 t100 0 t100 0",8)}{L("M30 116 q50-22 100 0 t100 0 t100 0",6)}
<g transform="rotate(-20 220 380)">{L("M196 220 h36 v84 c0 16 32 34 32 74 v124 c0 10-6 16-16 16 h-68 c-10 0-16-6-16-16 V378 c0-40 32-58 32-74Z")}{L("M196 220 h36 v28 h-36",8)}
{L("M168 430 c20 16 40-10 64 4 s44-8 64 6",8)}{L("M176 470 c18-10 34 10 54-2",7)}</g>
{''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="currentColor" stroke-width="6"/>' for x,y,r in [(120,220,16),(92,284,10),(140,330,7),(320,250,12),(342,190,8)])}
{L("M0 528 q70-30 140-6 t140-4 t140 6",8)}</svg>'''
    if name == 'label':
        return f'''<svg viewBox="0 0 440 540">{L("M50 40 h320 v440 h-320Z")}<text x="210" y="138" text-anchor="middle" font-family="Caveat Brush" font-size="62" fill="currentColor">Champagne</text>
{L("M100 166 h220",6)}{L("M120 210 h180 M140 240 h140",6)}<text x="210" y="390" text-anchor="middle" font-family="Caveat Brush" font-size="86" fill="currentColor">RM</text>
<circle cx="214" cy="364" r="92" fill="none" stroke="currentColor" stroke-width="9"/>{L("M282 428 l70 70",14)}</svg>'''
    if name == 'hills':
        cy = ''.join(L(f"M{x} 300 c-14-40-10-110 0-150 c10 40 14 110 0 150",7) + L(f"M{x} 300 v22",7) for x in (300, 340, 372))
        return f'''<svg viewBox="0 0 440 540">{L("M0 330 Q110 230 230 300 T440 270")}{L("M0 420 Q150 340 290 400 T440 380")}
{cy}{''.join(L(f"M{50+i*44} {470+i*2} l{30} -60",6) for i in range(8))}{L("M60 120 q30-30 60 0 M110 160 q24-22 48 0",6)}</svg>'''
    if name == 'coupe':
        star = lambda x, y, s: L(f"M{x} {y-s} V{y+s} M{x-s} {y} H{x+s} M{x-s*.6} {y-s*.6} L{x+s*.6} {y+s*.6} M{x+s*.6} {y-s*.6} L{x-s*.6} {y+s*.6}", 6)
        return f'''<svg viewBox="0 0 420 540"><defs><clipPath id="cc"><path d="M80 220 H340 C340 300 280 336 210 336 C140 336 80 300 80 220Z"/></clipPath></defs>
{L("M70 210 H350 C350 300 284 344 210 344 C136 344 70 300 70 210Z")}{hatch(60,230,360,350,18,6,'cc')}{L("M210 344 V470")}{L("M120 486 q90-26 180 0",9)}
{star(90,90,26)}{star(330,70,18)}{star(360,170,12)}{star(60,200,12)}{star(220,40,12)}
{''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="currentColor" stroke-width="5"/>' for x,y,r in [(180,190,8),(220,168,6),(250,196,9),(200,140,5)])}</svg>'''
    if name == 'quiz':
        return f'''<svg viewBox="0 0 400 540"><defs><clipPath id="qc"><path d="M92 150 H308 C302 236 262 284 200 290 C138 284 98 236 92 150Z"/></clipPath></defs>
{L("M80 40 H320 C330 196 282 292 200 300 C118 292 70 196 80 40Z")}{hatch(70,140,330,300,15,6,'qc')}{L("M200 300 V450")}{L("M110 470 q90-28 180 0")}
<text x="200" y="128" text-anchor="middle" font-family="Caveat Brush" font-size="120" fill="currentColor">?</text></svg>'''
    return ''

