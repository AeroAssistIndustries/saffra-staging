"""Saffra wrap label for the slim square jar (62 x 62 x 110 mm body): 9.0 x 3.9 in, four panels of 2.25 in.
usage: make5.py pdf | tex"""
import sys,math,random,segno,io
from playwright.sync_api import sync_playwright
src=open('/home/claude/labels/make_v2_backup.py').read()
ns={};exec(src[:src.index("def label(")],ns); SK,F=ns['SK'],ns['F']
PH=lambda t:f'<span class="ph">{t}</span>'
SK['her'].update(pop="#a3186a",ink="#2a0716",g1="rgba(214,160,224,.50)",g2="rgba(186,112,204,.82)",demo="S01-N036H-TGW5HD")
SK['him'].update(pop="#1d5f7a",ink="#0d1622",g1="rgba(140,200,210,.50)",g2="rgba(84,160,178,.82)",demo="S02-GB0GW-HMEQWC")
W,H,BL=9.0,3.9,.125            # trim size and bleed, inches
PAN=[('front',0,2.25),('a',2.25,2.25),('back',4.5,2.25),('b',6.75,2.25)]
B=BL*96; PX,PY,PR=1.125,.92,37
VB=f"0 0 {(W+2*BL)*96:.0f} {(H+2*BL)*96:.0f}"
X0,X1,PW=-.2,2.55,1.45
_D=(PY-.085)/math.sin(math.pi*((PX-X0)/(X1-X0))**PW)**2
def oy(x): return .085 if (x<=X0 or x>=X1) else .085+_D*math.sin(math.pi*((x-X0)/(X1-X0))**PW)**2
def orbit(): return "M"+" L".join(f"{B+(i/50-BL)*96:.1f},{B+oy(i/50-BL)*96:.1f}" for i in range(0,int((W+2*BL)*50)+1))
random.seed(11); STARS=""
while STARS.count('<circle')<30:
    x,y=random.uniform(.12,2.13),random.uniform(.2,1.42)
    if (x-PX)**2+(y-PY)**2<.54**2 or abs(y-oy(x))<.07: continue
    STARS+=f'<circle cx="{B+x*96:.1f}" cy="{B+y*96:.1f}" r="{random.choice([.8,.9,1.1,1.3])}"/>'
def spark(x,y,s): x,y=B+x*96,B+y*96; return f'<path d="M{x},{y-s} Q{x},{y} {x+s},{y} Q{x},{y} {x},{y+s} Q{x},{y} {x-s},{y} Q{x},{y} {x},{y-s}Z"/>'
SP=spark(1.86,.5,7)+spark(.36,1.24,5)+spark(.44,.4,4.5)
EM=(6.75+.16+.17, H-.16-.17)   # authenticity emblem centre on side B (inches from trim)
def emblem(cx,cy,r): # planet with a tick: foil
    return f'<circle cx="{cx}" cy="{cy}" r="{r}"/>'
def tick(cx,cy,r,col): return f'<path d="M{cx-r*.42},{cy+r*.02} L{cx-r*.1},{cy+r*.34} L{cx+r*.46},{cy-r*.32}" fill="none" stroke="{col}" stroke-width="{r*.2:.1f}" stroke-linecap="round" stroke-linejoin="round"/>'
def facts(p):
    r="".join(f'<tr><td>{a}</td><td class="n">{b}</td><td class="n">{c}</td></tr>' for a,b,c in p['rows'])
    b="".join(f'<tr><td>{a}</td><td class="n">{q}</td><td class="n">†</td></tr>' for a,q in p['bot'])
    return f'''<div class="sf"><div class="t">Supplement Facts</div><div class="s">Serving Size 2 Gummies</div><div class="s">Servings Per Container 30</div><div class="bar b7"></div>
<table><tr class="h"><td><b>Amount Per Serving</b></td><td></td><td class="n"><b>% Daily Value</b></td></tr>
<tr><td><b>Calories</b></td><td class="n">{PH("XX")}</td><td></td></tr>
<tr><td><b>Total Carbohydrate</b></td><td class="n">{PH("X")} g</td><td class="n">{PH("X")}%**</td></tr>
<tr><td class="in">Total Sugars</td><td class="n">{PH("X")} g</td><td class="n">†</td></tr>
<tr><td class="in2">Includes {PH("X")} g Added Sugars</td><td></td><td class="n">{PH("X")}%**</td></tr>{r}</table><div class="bar b4"></div><table>{b}</table><div class="bar b2"></div>
<div class="fn">** Percent Daily Values are based on a 2,000 calorie diet.<br>† Daily Value not established.</div></div>'''
def label(p,layer):
    o=orbit(); cx,cy=B+PX*96,B+PY*96; ex,ey=B+EM[0]*96,B+EM[1]*96
    pos=lambda n:next(f'left:{BL+x}in;width:{w}in' for k,x,w in PAN if k==n)
    return f'''<div class="lab {layer}" style="--ink:{p['ink']};--pop:{p['pop']};--g1:{p['g1']};--g2:{p['g2']}">
<div class="tint"></div>
<svg class="fx" viewBox="{VB}"><defs><clipPath id="pc{layer}"><circle cx="{cx}" cy="{cy}" r="{PR}"/></clipPath>
<radialGradient id="sh{layer}" cx=".3" cy=".28" r=".85"><stop offset=".45" stop-color="{p['ink']}" stop-opacity="0"/><stop offset="1" stop-color="{p['ink']}" stop-opacity=".62"/></radialGradient>
<linearGradient id="ho{layer}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffb3e4"/><stop offset=".16" stop-color="#b79bff"/><stop offset=".32" stop-color="#6fd8ff"/><stop offset=".48" stop-color="#9dffc9"/><stop offset=".64" stop-color="#ffee80"/><stop offset=".8" stop-color="#ffa878"/><stop offset="1" stop-color="#ff74c6"/></linearGradient>
<linearGradient id="hl{layer}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#b79bff"/><stop offset=".2" stop-color="#6fd8ff"/><stop offset=".4" stop-color="#9dffc9"/><stop offset=".6" stop-color="#ffee80"/><stop offset=".8" stop-color="#ff74c6"/><stop offset="1" stop-color="#b79bff"/></linearGradient></defs>
<g class="fo" fill="url(#ho{layer})"><path d="{o}" fill="none" stroke="url(#hl{layer})" stroke-width="1.5"/><circle cx="{cx}" cy="{cy}" r="{PR}"/>{STARS}{SP}{emblem(ex,ey,15)}</g>
<g class="ar"><circle cx="{cx}" cy="{cy}" r="{PR}" fill="url(#sh{layer})"/><path d="{o}" fill="none" stroke="{p['ink']}" stroke-width="1.7" clip-path="url(#pc{layer})"/>{tick(ex,ey,15,p['ink'])}</g></svg>
<div class="panel front" style="{pos('front')}"><div class="wm">saffra</div><div class="who">{p['who']}</div>
 <div class="id">DAILY INTIMACY GUMMIES · N° {p['no']}<b>DIETARY SUPPLEMENT</b></div><div class="net">60 GUMMIES</div></div>
<div class="panel side a" style="{pos('a')}"><div class="tag">{p['tag']}</div><p class="lead">{p['line']}</p>
 <p><b>SUGGESTED USE</b><br>Adults take two (2) gummies daily: one in the morning and one in the evening. Do not exceed two gummies per day.</p>
 <p><b>WARNING</b><br>Do not use if you are pregnant, nursing or trying to conceive. Not for anyone under 18. Talk to your doctor before use if you take medication, including blood thinners, diabetes medication or antidepressants, or have a medical condition. Contains fenugreek, a legume: do not use if you are allergic to peanuts, chickpeas or other legumes. Keep out of reach of children. Do not use if the safety seal is broken or missing.</p>
 <p><b>STORAGE</b><br>Store in a cool, dry place with the lid closed. Gummies may soften in heat.</p>
 <p class="give">We give 10% of every sale to organizations supporting survivors of sexual abuse and trafficking.</p>
 <div class="lot">LOT AND BEST BY: SEE BASE OF JAR</div></div>
<div class="panel back" style="{pos('back')}">{facts(p)}</div>
<div class="panel side b" style="{pos('b')}"><div class="oi"><b>Other ingredients:</b> {PH("full list from manufacturer")}</div>
 <div class="fda">*These statements have not been evaluated by the Food and Drug Administration. This product is not intended to diagnose, treat, cure, or prevent any disease.</div>
 <p class="dist"><b>Distributed by</b> Saffra LLC<br>{PH("Street address, City, AZ ZIP")}<br>{PH("website")} · {PH("phone")}</p>
 <div class="upc">{PH("UPC-A at 80% or larger")}<i></i></div>
 <div class="auth"><b>AUTHENTIC SAFFRA</b>Every jar has its own code. Scan the seal on the back of the cap to check yours.</div></div>
</div>'''
def sheet(p,layer,title):
    w,h=W+1,H+1
    marks="".join(f'<i class="cm" style="left:{x}in;top:{y}in;width:{a}in;height:{b}in"></i>' for x,y,a,b in [(.5,.1,.004,.2),(.5+W,.1,.004,.2),(.5,h-.3,.004,.2),(.5+W,h-.3,.004,.2),(.1,.5,.2,.004),(.1,.5+H,.2,.004),(w-.3,.5,.2,.004),(w-.3,.5+H,.2,.004)])
    guides='<div class="trim"></div>'+"".join(f'<i class="fold" style="left:{.5+x}in"></i>' for k,x,pw in PAN[1:]) if layer=='prev' else ''
    return f'<section class="sheet"><div class="cap">{title}</div>{marks}<div class="bleed">{label(p,layer)}</div>{guides}</section>'
CSS=f'''@font-face{{font-family:Bod;src:url(file://{F}/bodoni-moda-latin-wght-normal.woff2);font-weight:100 900}}
@font-face{{font-family:Bod;font-style:italic;src:url(file://{F}/bodoni-moda-latin-wght-italic.woff2);font-weight:100 900}}
@font-face{{font-family:DM;src:url(file://{F}/dm-sans-latin-wght-normal.woff2);font-weight:100 1000}}
@page{{size:{W+1}in {H+1}in;margin:0}}*{{box-sizing:border-box}}html,body{{margin:0}}
.sheet{{position:relative;width:{W+1}in;height:{H+1}in;page-break-after:always;overflow:hidden;background:#fff}}
.cap{{position:absolute;left:.5in;top:.03in;font:5.6pt DM;letter-spacing:.05em;color:#555;white-space:nowrap}}
.cm{{position:absolute;background:#000}}
.bleed{{position:absolute;left:.375in;top:.375in;width:{W+2*BL}in;height:{H+2*BL}in;overflow:hidden}}
.trim{{position:absolute;left:.5in;top:.5in;width:{W}in;height:{H}in;border:.6pt dashed #00a0e0}}
.fold{{position:absolute;top:.375in;height:{H+2*BL}in;border-left:.6pt dashed #00a0e0}}
.lab{{position:absolute;inset:0;color:var(--ink);font-family:DM}}
.tint{{position:absolute;inset:0;background:linear-gradient(180deg,transparent 30%,var(--g1) 70%,var(--g2) 100%)}}
.prev{{background:linear-gradient(90deg,#8e90a2,#fff 6%,#c9cbd8 12%,#7c7e90 19%,#f1f1f7 26%,#9da0b3 33%,#fff 41%,#b9bccb 49%,#70727f 56%,#f4f4fa 64%,#a9acbd 72%,#fff 80%,#8e90a2 88%,#e8e9f2 94%,#7c7e90)}}
svg.fx{{position:absolute;left:0;top:0;width:{W+2*BL}in;height:{H+2*BL}in}}
.panel{{position:absolute;top:{BL}in;height:{H}in;padding:.16in .16in}}
.front{{text-align:center}}.back{{padding:.15in .07in}}
.wm{{position:absolute;left:0;right:0;top:1.56in;font:600 40pt/1 Bod;letter-spacing:-.035em}}
.who{{position:absolute;left:0;right:0;top:2.12in;font:italic 500 17pt/1 Bod;color:var(--pop)}}
.id{{position:absolute;left:0;right:0;top:2.68in;font:600 5.4pt/1.5 DM;letter-spacing:.2em}}.id b{{display:block;font:800 10pt/1.3 DM;letter-spacing:.1em}}
.net{{position:absolute;left:0;right:0;top:3.36in;font:800 13pt/1 DM;letter-spacing:.1em}}
.side p{{font:400 6pt/1.33 DM;margin:0 0 .05in}}.side p.lead{{font-size:6.8pt;font-weight:600}}.side b{{font-weight:800;letter-spacing:.12em;font-size:6pt}}
.tag{{font:italic 500 15pt/1 Bod;color:var(--pop);margin:0 0 .06in}}
.side p.give{{font:italic 500 7.2pt/1.25 Bod}}
.fda{{border:.6pt solid currentColor;padding:.04in .05in;font:700 8.8pt/1.16 Arial,"Liberation Sans",sans-serif;margin:.06in 0}}
.side p.dist{{font:400 8.8pt/1.2 Arial,"Liberation Sans",sans-serif}}.side p.dist b{{letter-spacing:0;font-size:8.8pt}}
.oi{{font:400 8.8pt/1.2 Arial,"Liberation Sans",sans-serif}}.oi b{{letter-spacing:0!important;font-size:8.8pt!important}}
.row{{display:flex;gap:.06in;position:absolute;left:.16in;right:.16in;bottom:.16in;align-items:stretch}}
.upc{{position:absolute;left:.16in;bottom:.62in;width:1.18in;height:.82in;text-align:center;padding:0 .06in;background:#fff;border:.5pt solid #000;display:flex;align-items:center;justify-content:center;font-size:5.6pt}}.upc i{{display:none}}
.lot{{position:absolute;left:.16in;bottom:.16in;font:700 5pt/1.35 DM;letter-spacing:.12em}}
.auth{{position:absolute;left:.56in;right:.16in;bottom:.16in;min-height:.34in;font:400 6pt/1.25 DM;display:flex;flex-direction:column;justify-content:center}}.auth b{{display:block;font:800 6pt/1.3 DM;letter-spacing:.14em}}
.sf{{position:relative;border:1pt solid #000;padding:.035in .05in;font-family:Arial,"Liberation Sans",Helvetica,sans-serif;color:#000;background:#fff}}
.sf .t{{font-weight:900;font-size:14pt;line-height:1;letter-spacing:-.01em}}.sf .s{{font-size:6.5pt;line-height:1.25}}
.bar{{background:#000;margin:.016in 0}}.b7{{height:4.5pt}}.b4{{height:2.6pt}}.b2{{height:1pt}}
.sf table{{width:100%;border-collapse:collapse;font-size:6pt;line-height:1.1}}.sf td{{border-top:.4pt solid #000;padding:.85pt 0;vertical-align:top}}
.sf tr.h td,.sf table tr:first-child td{{border-top:0}}.sf .n{{text-align:right;white-space:nowrap;padding-left:2pt}}.sf .in{{padding-left:6pt}}.sf .in2{{padding-left:12pt}}
.fn{{font-size:6pt;line-height:1.15}}
.ph{{color:#e6007e;font-weight:700}}
.art.lab{{background:transparent}}.art .fo{{display:none}}
.foil *,.white *{{visibility:hidden}}.foil .tint,.white .tint{{display:none}}
.foil svg.fx,.foil .fo,.foil .fo *{{visibility:visible}}.foil .ar{{display:none}}.foil .fo{{fill:#000}}.foil .fo path:first-child{{stroke:#000}}
.white svg.fx{{display:none}}.white .upc{{visibility:visible;background:#000;border:0}}.white .upc *{{visibility:hidden}}.white .sf{{visibility:visible;background:#000;border-color:#000}}
.tex .cap,.tex .cm,.tex .trim,.tex .fold{{display:none}}.tex.sheet{{background:transparent}}.tex .tint{{display:none}}
.tex .ph{{color:var(--ink);background:currentColor;opacity:.22;font-size:.6em;border-radius:1px}}
.tex .upc{{align-items:flex-end;padding:.07in}}.tex .upc .ph{{display:none}}
.tex .upc i{{display:block;width:100%;height:100%;background:repeating-linear-gradient(90deg,#000 0 1.1px,#fff 1.1px 2.4px,#000 2.4px 4.6px,#fff 4.6px 5.6px,#000 5.6px 6.4px,#fff 6.4px 8.8px)}}
'''
def doc(body,css=CSS): return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}</style></head><body style="background:transparent">{body}</body></html>'
if __name__=='__main__':
  mode=sys.argv[1] if len(sys.argv)>1 else 'pdf'
  with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome')
    for k,p in SK.items():
        n="For Her" if k=="her" else "For Him"
        if mode=='pdf':
            cap=f"SAFFRA {n.upper()} · WRAP LABEL {W} x {H} in FOR THE SLIM SQUARE JAR · {BL} in bleed · "
            h=doc(sheet(p,'prev',cap+"PAGE 1 OF 4 · PREVIEW ON CHROME STOCK (blue = trim and panel guides, magenta = data still needed)")+sheet(p,'art',cap+"PAGE 2 OF 4 · INK ARTWORK (on silver metallized film, colour fade included)")+sheet(p,'foil',cap+"PAGE 3 OF 4 · HOLOGRAPHIC FOIL PLATE (black = foil)")+sheet(p,'white',cap+"PAGE 4 OF 4 · OPAQUE WHITE PLATE (black = white ink under facts panel and barcode)"))
            open(f"{k}.html","w").write(h); pg=b.new_page(); pg.goto(f"file:///home/claude/labels/{k}.html"); pg.wait_for_timeout(600)
            pg.pdf(path=f"Saffra-Label-{n.replace(' ','-')}.pdf",width=f"{W+1}in",height=f"{H+1}in",print_background=True)
            print(k,pg.evaluate("""()=>{const s=document.querySelector('.sheet');const r=q=>{const p=s.querySelector(q);const t=p.getBoundingClientRect().top;let m=0,flow=0;for(const e of p.querySelectorAll('*')){const b=e.getBoundingClientRect();if(!b.height)continue;const abs=getComputedStyle(e).position==='absolute'||e.closest('.upc,.lot,.auth');m=Math.max(m,b.bottom);if(!abs)flow=Math.max(flow,b.bottom)}const ab=p.querySelector('.upc,.lot,.auth');return {bottom:+((m-t)/96).toFixed(2),flowEnd:+((flow-t)/96).toFixed(2),pinnedTop:ab?+((ab.getBoundingClientRect().top-t)/96).toFixed(2):null}};return {front:r('.front'),A:r('.a'),back:r('.back'),B:r('.b')}}"""))
            pg.close()
        elif mode=='tex':
            from PIL import Image,ImageOps
            TW=3200; pg=b.new_page(viewport={"width":int((W+1)*96)+2,"height":int((H+1)*96)+2},device_scale_factor=TW/(W*96))
            clip=dict(x=48,y=48,width=W*96,height=H*96)
            for layer in('art','foil','white'):
                h=doc(sheet(p,layer,'').replace('class="sheet"','class="sheet tex"'))
                open(f"_tex5_{k}_{layer}.html","w").write(h); pg.goto(f"file:///home/claude/labels/_tex5_{k}_{layer}.html"); pg.wait_for_timeout(400)
                pg.screenshot(path=f"_tex5_{k}_{layer}.png",omit_background=(layer=='art'),clip=clip)
            a=Image.open(f"_tex5_{k}_art.png").convert('RGBA'); print(a.size); a.save(f"/home/claude/jar3d/tex/label-{k}.webp",quality=90,method=4)
            f=ImageOps.invert(Image.open(f"_tex5_{k}_foil.png").convert('L')); w=ImageOps.invert(Image.open(f"_tex5_{k}_white.png").convert('L'))
            Image.merge('RGB',(f,w,Image.new('L',f.size,0))).save(f"/home/claude/jar3d/tex/mask-{k}.webp",quality=92,method=4); pg.close()
    b.close()
