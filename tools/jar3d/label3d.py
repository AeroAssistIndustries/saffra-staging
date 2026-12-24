import sys,math,random
sys.path.insert(0,'/home/claude/labels')
src=open('/home/claude/labels/make.py').read()
ns={};exec(src[:src.index("def label(")],ns)
SK,facts,F=ns['SK'],ns['facts'],ns['F']
SK['him']['pop']='#1d5f7a';SK['him']['ink']='#0d1622';SK['her']['pop']='#a3186a'
from playwright.sync_api import sync_playwright
from PIL import Image
import re
def clean(h): return re.sub(r'<span class="ph">(.*?)</span>',lambda m:'<span class="phx">'+('0' if len(m.group(1))<3 else '')+'</span>',h)
PX,PY=1.25,.84
def orbit():
    pts=[]
    for i in range(0,401):
        x=i/40; y=PY+.40*math.sin(2*math.pi*(x-PX)/10)
        pts.append(f"{x*96:.1f},{y*96:.1f}")
    return "M"+" L".join(pts)
random.seed(7)
STARS="".join(f'<circle cx="{random.uniform(0,960):.1f}" cy="{random.uniform(8,150):.1f}" r="{random.choice([.5,.6,.8,1.1]):.1f}"/>' for _ in range(90))
def spark(x,y,s): return f'<path d="M{x},{y-s} Q{x},{y} {x+s},{y} Q{x},{y} {x},{y+s} Q{x},{y} {x-s},{y} Q{x},{y} {x},{y-s}Z"/>'
SP=spark(196,52,7)+spark(52,118,4.5)+spark(330,36,4)+spark(610,60,5)+spark(880,44,4.5)
def html(p,layer):
    o=orbit()
    return f'''<!doctype html><meta charset=utf-8><style>
@font-face{{font-family:Bod;src:url(file://{F}/bodoni-moda-latin-wght-normal.woff2);font-weight:100 900}}
@font-face{{font-family:Bod;font-style:italic;src:url(file://{F}/bodoni-moda-latin-wght-italic.woff2);font-weight:100 900}}
@font-face{{font-family:DM;src:url(file://{F}/dm-sans-latin-wght-normal.woff2);font-weight:100 1000}}
*{{box-sizing:border-box}}html,body{{margin:0;background:transparent}}
.lab{{position:relative;width:10in;height:3.5in;overflow:hidden;color:{p['ink']};font-family:DM;--pop:{p['pop']}}}
.panel{{position:absolute;top:0;height:3.5in;width:2.5in;padding:.17in .18in}}
.front{{left:0;text-align:center}}.a{{left:2.5in}}.back{{left:5in;padding:.16in .12in}}.b{{left:7.5in}}
svg.fx{{position:absolute;left:0;top:0;width:10in;height:3.5in}}
.wm{{position:absolute;left:0;right:0;top:1.42in;font:600 44pt/1 Bod;letter-spacing:-.035em}}
.who{{position:absolute;left:0;right:0;top:2.02in;font:italic 500 18pt/1 Bod;color:var(--pop)}}
.id{{position:absolute;left:0;right:0;top:2.5in;font:600 6pt/1.5 DM;letter-spacing:.24em}}.id b{{display:block;font:800 10pt/1.3 DM;letter-spacing:.14em}}
.net{{position:absolute;left:0;right:0;top:3.04in;font:800 13pt/1 DM;letter-spacing:.1em}}
.side p{{font:400 6pt/1.36 DM;margin:0 0 .055in}}.side b{{font-weight:800;letter-spacing:.12em;font-size:6pt}}
.tag{{font:italic 500 15pt/1 Bod;color:var(--pop);margin:0 0 .06in}}.side p.lead{{font-size:6.8pt;font-weight:600}}
.side p.give{{font:italic 500 7.4pt/1.25 Bod}}
.fda{{border:.6pt solid currentColor;padding:.05in .06in;font:700 8.8pt/1.22 Arial,"Liberation Sans",sans-serif;margin:.08in 0}}
.side p.dist{{font:400 8.8pt/1.25 Arial,"Liberation Sans",sans-serif}}.side p.dist b{{letter-spacing:0;font-size:8.8pt}}
.row{{display:flex;gap:.08in;position:absolute;left:.18in;right:.18in;bottom:.18in}}
.upc{{width:1.32in;height:.9in;background:#fff;border:.5pt solid #000;display:flex;align-items:flex-end;justify-content:center;padding:.08in}}
.upc i{{display:block;width:100%;height:100%;background:repeating-linear-gradient(90deg,#000 0 1.1px,#fff 1.1px 2.4px,#000 2.4px 4.6px,#fff 4.6px 5.6px,#000 5.6px 6.4px,#fff 6.4px 8.8px)}}
.lot{{flex:1;border:.5pt solid currentColor;font:700 5pt/1.3 DM;letter-spacing:.14em;padding:.05in}}
.sf{{position:relative;border:1pt solid #000;padding:.04in .05in;font-family:Arial,"Liberation Sans",Helvetica,sans-serif;color:#000;background:#fff}}
.sf .t{{font-weight:900;font-size:14.5pt;line-height:1;letter-spacing:-.01em}}.sf .s{{font-size:6.5pt;line-height:1.25}}
.bar{{background:#000;margin:.02in 0}}.b7{{height:5pt}}.b4{{height:3pt}}.b2{{height:1pt}}
.sf table{{width:100%;border-collapse:collapse;font-size:6pt;line-height:1.12}}.sf td{{border-top:.4pt solid #000;padding:.012in 0;vertical-align:top}}
.sf td.n{{text-align:right;white-space:nowrap;padding-left:.04in}}.sf .in{{padding-left:.08in}}.sf .in2{{padding-left:.16in}}.sf .fn{{font-size:6pt;line-height:1.15}}
.phx{{display:inline-block;width:.9em;height:.55em;background:currentColor;opacity:.25}}
.oi{{font:400 8.8pt/1.25 Arial,"Liberation Sans",sans-serif}}
/* layers */
.foil,.white{{background:#000}}
.foil .panel,.white .panel{{visibility:hidden}}
.white .back{{visibility:visible}}.white .sf{{background:#fff;border-color:#fff}}.white .sf *{{visibility:hidden}}
.white .b .upc{{visibility:visible;border-color:#fff}}.white .upc i{{visibility:hidden}}
.art .fo{{display:none}}.foil .ar,.white .ar,.white .fo{{display:none}}
</style><div class="lab {layer}">
<svg class="fx" viewBox="0 0 960 336"><defs><clipPath id="pc"><circle cx="{PX*96}" cy="{PY*96}" r="37"/></clipPath>
<radialGradient id="sh" cx=".3" cy=".28" r=".85"><stop offset=".45" stop-color="{p['ink']}" stop-opacity="0"/><stop offset="1" stop-color="{p['ink']}" stop-opacity=".62"/></radialGradient></defs>
<g class="fo" fill="#fff"><path d="{o}" fill="none" stroke="#fff" stroke-width="1.5"/><circle cx="{PX*96}" cy="{PY*96}" r="37"/>{STARS}{SP}
</g>
<g class="ar"><circle cx="{PX*96}" cy="{PY*96}" r="37" fill="url(#sh)"/><path d="{o}" fill="none" stroke="{p['ink']}" stroke-width="1.7" clip-path="url(#pc)"/></g></svg>
<div class="panel front"><div class="wm">saffra</div><div class="who">{p['who']}</div>
<div class="id">DAILY INTIMACY GUMMIES · N° {p['no']}<b>DIETARY SUPPLEMENT</b></div><div class="net">60 GUMMIES</div></div>
<div class="panel side a"><div style="height:1.2in"></div><div class="tag">{p['tag']}</div><p class="lead">{p['line']}</p>
<p><b>SUGGESTED USE</b><br>Take two (2) gummies daily: one in the morning, one in the evening.</p>
<p><b>WARNING</b><br>Do not use if you are pregnant, nursing or trying to conceive. Not for anyone under 18. Talk to your doctor before use if you take medication or have a medical condition. Contains fenugreek, a legume. Keep out of reach of children.</p>
<p class="give">We give 10% of every sale to organizations supporting survivors of sexual abuse and trafficking.</p></div>
<div class="panel back">{clean(facts(p))}</div>
<div class="panel side b"><div style="height:.5in"></div>
<div class="fda">*These statements have not been evaluated by the Food and Drug Administration. This product is not intended to diagnose, treat, cure, or prevent any disease.</div>
<p class="dist"><b>Distributed by</b> Saffra LLC</p>
<div class="row"><div class="upc"><i></i></div><div class="lot">LOT<br><br>BEST BY</div></div></div></div>'''
S=3200/960
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome');pg=b.new_page(viewport={"width":960,"height":336},device_scale_factor=S)
    for k,p in SK.items():
        for layer in('art','foil','white'):
            open(f'/home/claude/jar3d/tex/_{k}_{layer}.html','w').write(html(p,layer))
            pg.goto(f'file:///home/claude/jar3d/tex/_{k}_{layer}.html');pg.evaluate("document.fonts.ready");pg.wait_for_timeout(300)
            pg.screenshot(path=f'/home/claude/jar3d/tex/_{k}_{layer}.png',omit_background=(layer=='art'),clip=dict(x=0,y=0,width=960,height=336))
        art=Image.open(f'tex/_{k}_art.png').convert('RGBA');print(art.size)
        art.save(f'tex/label-{k}.webp',quality=90,method=4)
        f=Image.open(f'tex/_{k}_foil.png').convert('L');w=Image.open(f'tex/_{k}_white.png').convert('L')
        Image.merge('RGB',(f,w,Image.new('L',f.size,0))).save(f'tex/mask-{k}.webp',quality=92,method=4)
    b.close()
