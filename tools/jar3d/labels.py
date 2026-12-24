"""Saffra wrap labels, single source for print PDFs and the 3D jar textures.
usage: make3.py pdf | tex"""
import sys,math,random
from playwright.sync_api import sync_playwright
src=open('/home/claude/labels/make_v2_backup.py').read()
exec(src[:src.index("with sync_playwright() as pw:")])
SK['her'].update(pop="#a3186a",ink="#2a0716",g1="rgba(214,160,224,.50)",g2="rgba(186,112,204,.82)")
SK['him'].update(pop="#1d5f7a",ink="#0d1622",g1="rgba(140,200,210,.50)",g2="rgba(84,160,178,.82)")
B=12 # bleed in px at 96/in
PX,PY,PR=1.25,.84,37
X0,X1,PW=-.2,2.75,1.45
_D=(PY-.09)/math.sin(math.pi*((PX-X0)/(X1-X0))**PW)**2
def oy(x):   # orbit: a ring round the top of the label that dips through the planet on the front
    if x<=X0 or x>=X1: return .09
    return .09+_D*math.sin(math.pi*((x-X0)/(X1-X0))**PW)**2
def orbit():
    pts=[f"{B+(i/50-.125)*96:.1f},{B+oy(i/50-.125)*96:.1f}" for i in range(0,513)]
    return "M"+" L".join(pts)
random.seed(11); STARS=""
while STARS.count('<circle')<30:
    x,y=random.uniform(.14,2.36),random.uniform(.2,1.3)
    if (x-PX)**2+(y-PY)**2<.52**2 or abs(y-oy(x))<.07: continue
    STARS+=f'<circle cx="{B+x*96:.1f}" cy="{B+y*96:.1f}" r="{random.choice([.8,.9,1.1,1.3])}"/>'
def spark(x,y,s): x,y=B+x*96,B+y*96; return f'<path d="M{x},{y-s} Q{x},{y} {x+s},{y} Q{x},{y} {x},{y+s} Q{x},{y} {x-s},{y} Q{x},{y} {x},{y-s}Z"/>'
SP=spark(2.02,.52,7)+spark(.42,1.12,5)+spark(.5,.36,4.5)
def label(p,layer):
    o=orbit(); cx,cy=B+PX*96,B+PY*96
    return f'''<div class="lab {layer}" style="--ink:{p['ink']};--pop:{p['pop']};--g1:{p['g1']};--g2:{p['g2']}">
<div class="tint"></div>
<svg class="fx" viewBox="0 0 984 360"><defs><clipPath id="pc{layer}"><circle cx="{cx}" cy="{cy}" r="{PR}"/></clipPath>
<radialGradient id="sh{layer}" cx=".3" cy=".28" r=".85"><stop offset=".45" stop-color="{p['ink']}" stop-opacity="0"/><stop offset="1" stop-color="{p['ink']}" stop-opacity=".62"/></radialGradient>
<linearGradient id="ho{layer}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffb3e4"/><stop offset=".16" stop-color="#b79bff"/><stop offset=".32" stop-color="#6fd8ff"/><stop offset=".48" stop-color="#9dffc9"/><stop offset=".64" stop-color="#ffee80"/><stop offset=".8" stop-color="#ffa878"/><stop offset="1" stop-color="#ff74c6"/></linearGradient>
<linearGradient id="hl{layer}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#b79bff"/><stop offset=".2" stop-color="#6fd8ff"/><stop offset=".4" stop-color="#9dffc9"/><stop offset=".6" stop-color="#ffee80"/><stop offset=".8" stop-color="#ff74c6"/><stop offset="1" stop-color="#b79bff"/></linearGradient></defs>
<g class="fo" fill="url(#ho{layer})"><path d="{o}" fill="none" stroke="url(#hl{layer})" stroke-width="1.5"/><circle cx="{cx}" cy="{cy}" r="{PR}"/>{STARS}{SP}</g>
<g class="ar"><circle cx="{cx}" cy="{cy}" r="{PR}" fill="url(#sh{layer})"/><path d="{o}" fill="none" stroke="{p['ink']}" stroke-width="1.7" clip-path="url(#pc{layer})"/></g></svg>
<div class="panel front"><div class="wm">saffra</div><div class="who">{p['who']}</div>
 <div class="id">DAILY INTIMACY GUMMIES · N° {p['no']}<b>DIETARY SUPPLEMENT</b></div><div class="net">60 GUMMIES</div></div>
<div class="panel side a"><div class="tag">{p['tag']}</div><p class="lead">{p['line']}</p>
 <p><b>SUGGESTED USE</b><br>Adults take two (2) gummies daily: one in the morning and one in the evening. Do not exceed two gummies per day.</p>
 <p><b>WARNING</b><br>Do not use if you are pregnant, nursing or trying to conceive. Not for anyone under 18. Talk to your doctor before use if you take medication, including blood thinners, diabetes medication or antidepressants, or have a medical condition. Contains fenugreek, a legume: do not use if you are allergic to peanuts, chickpeas or other legumes. Keep out of reach of children. Do not use if the safety seal is broken or missing.</p>
 <p><b>STORAGE</b><br>Store in a cool, dry place with the lid closed. Gummies may soften in heat.</p><p class="give">We give 10% of every sale to organizations supporting survivors of sexual abuse and trafficking.</p></div>
<div class="panel back">{facts(p)}</div>
<div class="panel side b">{OI}
 <div class="fda">*These statements have not been evaluated by the Food and Drug Administration. This product is not intended to diagnose, treat, cure, or prevent any disease.</div>
 <p class="dist"><b>Distributed by</b> Saffra LLC<br>{PH("Street address, City, AZ ZIP")}<br>{PH("website")} · {PH("phone")}</p>
 <div class="row"><div class="upc">{PH("UPC-A at 85% or larger")}<i></i></div><div class="lot">LOT<br><br>BEST BY</div></div></div>
</div>'''
CSS+='''
.wm{top:1.42in}.who{top:2.02in}.id{top:2.5in}.net{top:3.04in}
svg.fx{position:absolute;left:0;top:0;width:10.25in;height:3.75in}
.tint{background:linear-gradient(180deg,transparent 30%,var(--g1) 70%,var(--g2) 100%)}
.upc i{display:none}
.art .fo{display:none}
.foil svg.fx,.foil .fo,.foil .fo *{visibility:visible}.foil .ar{display:none}.foil .fo{fill:#000}.foil .fo path:first-child{stroke:#000}
.white svg.fx{display:none}
/* texture export for the 3D jar */
.tex .cap,.tex .cm,.tex .trim,.tex .fold{display:none}.tex.sheet{background:transparent}.tex .tint{display:none}
.tex .ph{color:transparent;background:currentColor;opacity:.22;font-size:.6em;border-radius:1px}.tex .ph{color:var(--ink)}
.tex .upc{align-items:flex-end;padding:.08in}.tex .upc .ph{display:none}
.tex .upc i{display:block;width:100%;height:100%;background:repeating-linear-gradient(90deg,#000 0 1.1px,#fff 1.1px 2.4px,#000 2.4px 4.6px,#fff 4.6px 5.6px,#000 5.6px 6.4px,#fff 6.4px 8.8px)}
'''
def doc(body): return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body style="background:transparent">{body}</body></html>'
mode=sys.argv[1] if len(sys.argv)>1 else 'pdf'
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome')
    for k,p in SK.items():
        n="For Her" if k=="her" else "For Him"
        if mode=='pdf':
            cap=f"SAFFRA {n.upper()} · WRAP LABEL 10 x 3.5 in · 0.125 in bleed · "
            h=doc(sheet(p,'prev',cap+"PAGE 1 OF 4 · PREVIEW ON CHROME STOCK (blue dashes = trim and panel folds, magenta = data still needed)")+sheet(p,'art',cap+"PAGE 2 OF 4 · INK ARTWORK (prints on silver metallized film, colour fade included)")+sheet(p,'foil',cap+"PAGE 3 OF 4 · HOLOGRAPHIC FOIL PLATE (black = foil: planet, orbit line, stars)")+sheet(p,'white',cap+"PAGE 4 OF 4 · OPAQUE WHITE INK PLATE (black = white ink under facts panel and barcode)"))
            open(f"{k}.html","w").write(h); pg=b.new_page(); pg.goto(f"file:///home/claude/labels/{k}.html"); pg.wait_for_timeout(600)
            pg.pdf(path=f"Saffra-Label-{n.replace(' ','-')}.pdf",width="11in",height="4.5in",print_background=True)
            # panel content heights, for the fit check
            print(k,pg.evaluate("""()=>{const s=document.querySelector('.sheet');const r=q=>{const p=s.querySelector(q);let m=0;for(const e of p.querySelectorAll('*')){const b=e.getBoundingClientRect();if(b.height&&getComputedStyle(e).position!=='absolute'||e.matches('.net,.row'))m=Math.max(m,b.bottom)}return +((m-p.getBoundingClientRect().top)/96).toFixed(2)};return {front:r('.front'),A:r('.a'),back:r('.back'),B:r('.b')}}"""))
            pg.close()
        else:
            from PIL import Image,ImageOps
            pg=b.new_page(viewport={"width":1056,"height":432},device_scale_factor=3200/960)
            clip=dict(x=48,y=48,width=960,height=336)   # trim box: sheet offset .5in
            for layer in('art','foil','white'):
                h=doc(sheet(p,layer,'').replace('class="sheet"','class="sheet tex"'))
                open(f"_tex_{k}_{layer}.html","w").write(h); pg.goto(f"file:///home/claude/labels/_tex_{k}_{layer}.html"); pg.wait_for_timeout(400)
                pg.screenshot(path=f"_tex_{k}_{layer}.png",omit_background=(layer=='art'),clip=clip)
            Image.open(f"_tex_{k}_art.png").convert('RGBA').save(f"/home/claude/jar3d/tex/label-{k}.webp",quality=90,method=4)
            f=ImageOps.invert(Image.open(f"_tex_{k}_foil.png").convert('L')); w=ImageOps.invert(Image.open(f"_tex_{k}_white.png").convert('L'))
            Image.merge('RGB',(f,w,Image.new('L',f.size,0))).save(f"/home/claude/jar3d/tex/mask-{k}.webp",quality=92,method=4); pg.close()
    b.close()
