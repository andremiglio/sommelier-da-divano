import cv2, numpy as np, json
meta=json.load(open('assets/illustrazioni/elenco.json'))
CUT = {'acidita':261,'colore':246,'corpo':280,'persistenza':223,'tannini':293,'aromi':334,'degustazione':316,'profumi':300,'cantina':358,'paesaggi':302,'vigneti':352,'vitigni':346,'botti':364}
for n,c in CUT.items():
    p=f'assets/illustrazioni/{n}.png'; im=cv2.imread(p,cv2.IMREAD_UNCHANGED)[:c].copy()
    if n=='vitigni': im[318:, :int(im.shape[1]*.45), 3]=0
    a=im[...,3]>30; ys,xs=np.nonzero(a)
    im=im[max(ys.min()-6,0):ys.max()+7, max(xs.min()-6,0):xs.max()+7]; cv2.imwrite(p,im)
def crop(sheet, nome, x0,y0,x1,y1, pulisci=True):
    im=cv2.imread(f'assets/illustrazioni/sorgenti/{sheet}.png')[y0:y1,x0:x1]
    g=im[...,1].astype(float); r=im[...,2].astype(float)
    a=np.clip((205-g)/145,0,1); a[(a<.12)|((r-g)<30)]=0; a=(a*255).astype(np.uint8)
    if pulisci:
        m=cv2.dilate((a>30).astype(np.uint8),np.ones((7,7),np.uint8)); n,lab,st,_=cv2.connectedComponentsWithStats(m); H,W=a.shape
        for i in range(1,n):
            x,y,w,h,ar=st[i]
            if (x<=3 or y<=3 or x+w>=W-3 or y+h>=H-3) and ar<0.015*W*H: a[lab==i]=0
    ys,xs=np.nonzero(a>30); a=a[max(ys.min()-6,0):ys.max()+7, max(xs.min()-6,0):xs.max()+7]
    out=np.dstack([np.full(a.shape,0x20),np.full(a.shape,0x18),np.full(a.shape,0x8A),a]).astype(np.uint8)
    cv2.imwrite(f'assets/illustrazioni/{nome}.png',out); meta[nome]={'foglio':sheet}
crop('3-territorio','territorio',1070,540,1450,866)
crop('5-personaggio','pers-pensa',808,10,1124,362)
crop('5-personaggio','pers-stelle',1126,10,1536,362)
for nome, r in {'frigo':(25,50,375,510),'mare':(392,110,765,480),'abbazia':(782,90,1185,475),'anelli':(1192,90,1520,455),
                'calendario':(30,550,565,980),'termometro':(568,520,952,975),'prezzo':(1000,530,1520,990)}.items():
    crop('6-mancanti', nome, *r, pulisci=False)
for n in meta:
    im=cv2.imread(f'assets/illustrazioni/{n}.png',cv2.IMREAD_UNCHANGED); meta[n].update(w=int(im.shape[1]),h=int(im.shape[0]))
json.dump(meta,open('assets/illustrazioni/elenco.json','w'),indent=1)
