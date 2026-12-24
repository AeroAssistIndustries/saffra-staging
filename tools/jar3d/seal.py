"""Saffra cap seal: holographic tamper-evident label with a unique QR code. usage: seal.py  (writes the PDF and the 3D textures)"""
import segno,io,math,sys
from playwright.sync_api import sync_playwright
sys.argv=[sys.argv[0],'none']; import importlib.util
sp=importlib.util.spec_from_file_location('m4','/home/claude/labels/make5.py'); m4=importlib.util.module_from_spec(sp); sp.loader.exec_module(m4)
SK,F=m4.SK,m4.F
BASE='https://aeroassistindustries.github.io/saffra-staging/verify/?c='
U=10            # svg units per mm
HW,TL=20,29   # width and height (mm). Top half on the back of the cap, lower half on the jar.
QS=15.5         # QR size incl. quiet zone (mm)
def qr(data,x,y,size):
    q=segno.make(data,error='m',boost_error=False); m=q.matrix; n=len(m); b=2; s=size/(n+2*b)
    r="".join(f'<rect x="{x+(c+b)*s:.3f}" y="{y+(rw+b)*s:.3f}" width="{s+.02:.3f}" height="{s+.02:.3f}"/>' for rw,row in enumerate(m) for c,v in enumerate(row) if v)
    return r,n,s
def shape(): r=2.2*U; w=HW*U; h=TL*U; return f"M{r},0 L{w-r},0 Q{w},0 {w},{r} L{w},{h-r} Q{w},{h} {w-r},{h} L{r},{h} Q0,{h} 0,{h-r} L0,{r} Q0,0 {r},0 Z"
SEAM=20.6
def seal(p,layer,code):
    c=HW/2*U; ink=p['ink']; parts=(code or 'XXX-XXXXX-XXXXXX').split('-'); qx=(HW-QS)/2*U; qy=4.3*U
    rects,n,s=qr(BASE+code,qx,qy,QS*U)
    holo=f'''<defs><linearGradient id="h{layer}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffb3e4"/><stop offset=".14" stop-color="#b79bff"/><stop offset=".28" stop-color="#6fd8ff"/><stop offset=".42" stop-color="#9dffc9"/><stop offset=".56" stop-color="#ffee80"/><stop offset=".7" stop-color="#ffa878"/><stop offset=".84" stop-color="#ff74c6"/><stop offset="1" stop-color="#a98fff"/></linearGradient>
<pattern id="mt{layer}" width="60" height="22" patternUnits="userSpaceOnUse" patternTransform="rotate(-28)"><text x="0" y="9" font-family="DM" font-weight="700" font-size="7.5" fill="#fff" opacity=".55" letter-spacing="1">SAFFRA</text><text x="30" y="20" font-family="DM" font-weight="700" font-size="7.5" fill="#fff" opacity=".55" letter-spacing="1">GENUINE</text></pattern>
<clipPath id="die{layer}"><path d="{shape()}"/></clipPath></defs>'''
    sub=f'<g clip-path="url(#die{layer})"><rect width="{HW*U}" height="{TL*U}" fill="url(#h{layer})"/><rect width="{HW*U}" height="{TL*U}" fill="url(#mt{layer})"/></g>' if layer in('prev','tex') else ''
    white=f'<rect x="{qx}" y="{qy}" width="{QS*U}" height="{QS*U}" rx="8"/><rect x="{c-84}" y="{21.9*U}" width="168" height="58" rx="6"/>'
    var=f'<g fill="#000">{rects}</g><g font-family="ui-monospace,DejaVu Sans Mono,monospace" font-weight="700" font-size="21" text-anchor="middle" fill="#000"><text x="{c}" y="{24.3*U}">{parts[0]}-{parts[1]}</text><text x="{c}" y="{26.9*U}">{parts[2]}</text></g>'
    static=f'''<g fill="{ink}" text-anchor="middle" font-family="DM"><text x="{c}" y="{3.1*U}" font-weight="800" font-size="13.5" letter-spacing="2.6">AUTHENTIC SAFFRA</text></g>'''
    cuts=f'<g stroke="#e6007e" stroke-width="2" fill="none">'+"".join(f'<path d="M0,{y*U} l34,10 M{HW*U},{y*U} l-34,10"/>' for y in (20.9,))+f'<path d="M0,{SEAM*U} L{HW*U},{SEAM*U}" stroke-dasharray="3 5" stroke-width="1.2"/></g>'
    die=f'<path d="{shape()}" fill="none" stroke="#00a0e0" stroke-width="2" stroke-dasharray="8 6"/>'
    body={'prev':sub+f'<g fill="#fff">{white}</g>'+var+static+die+cuts,
          'tex':sub+f'<g fill="#fff">{white}</g>'+var+static,
          'art':static,'white':f'<g fill="#000">{white}</g>','var':f'<g fill="none" stroke="#bbb" stroke-width="1.5">{white}</g>'+var+die,'die':die+cuts}[layer]
    return f'<svg class="seal" viewBox="0 0 {HW*U} {TL*U}" xmlns="http://www.w3.org/2000/svg">{holo}{body}</svg>',n,s/U
FONT=f'''@font-face{{font-family:Bod;src:url(file://{F}/bodoni-moda-latin-wght-normal.woff2);font-weight:100 900}}@font-face{{font-family:DM;src:url(file://{F}/dm-sans-latin-wght-normal.woff2);font-weight:100 1000}}'''
def pdf(b):
    her,him=SK['her'],SK['him']; _,n,s=seal(her,'prev',her['demo'])
    cell=lambda p,layer,cap,w="1.5in":f'<figure><div style="width:{w}">{seal(p,layer,p["demo"])[0]}</div><figcaption>{cap}</figcaption></figure>'
    html=f'''<!doctype html><meta charset=utf-8><style>{FONT}@page{{size:11in 8.5in;margin:0}}*{{box-sizing:border-box}}body{{margin:0;font:9pt/1.4 DM;color:#1E1A1D}}
.pg{{width:11in;height:8.5in;padding:.5in .6in;page-break-after:always;position:relative}}h1{{font:600 22pt/1.1 Bod;margin:0 0 4pt;color:#4c112d}}h2{{font:800 7.5pt DM;letter-spacing:.16em;text-transform:uppercase;color:#4c112d;margin:14pt 0 5pt}}
.sub{{color:#555;margin:0 0 12pt;max-width:7.4in}}.row{{display:flex;gap:.34in;align-items:flex-start}}figure{{margin:0;text-align:center}}figcaption{{font:700 6.5pt DM;letter-spacing:.1em;text-transform:uppercase;margin-top:6pt;color:#555;max-width:1.9in}}
svg.seal{{display:block;width:100%;height:auto}}table{{border-collapse:collapse;width:100%;font-size:8.4pt}}td{{border-top:.5pt solid #cbb;padding:3.2pt 6pt 3.2pt 0;vertical-align:top}}td:first-child{{font-weight:700;width:1.55in}}
.two{{display:grid;grid-template-columns:4.1in 1fr;gap:.4in}}.act{{width:{HW}mm}}.ft{{position:absolute;left:.6in;right:.6in;bottom:.3in;font-size:6.5pt;color:#777;display:flex;justify-content:space-between}}code{{font:8pt ui-monospace,monospace}}</style>
<div class="pg"><h1>Saffra cap seal</h1><p class="sub">A holographic, tamper-evident seal that sits on the back of the jar, across the seam between cap and body. Each seal carries its own QR code and serial. One design for both products; only the code changes.</p>
<div class="row">{cell(her,'prev','Preview, For Her sample code')}{cell(him,'prev','Preview, For Him sample code')}{cell(her,'art','Plate 1: ink (static)')}{cell(her,'white','Plate 2: opaque white (black = white ink)')}{cell(her,'var','Plate 3: variable data, black')}</div>
<div class="ft"><span>Saffra LLC · Cap seal artwork · Page 1 of 2</span><span>Blue dashes = die line. Magenta = security slits. Previews are enlarged; actual size is on page 2.</span></div></div>
<div class="pg"><h1>Seal specification</h1><div class="two"><div><h2>Actual size</h2><div class="row" style="gap:.3in"><div class="act">{seal(her,'prev',her['demo'])[0]}</div><div class="act">{seal(her,'die','')[0] if False else seal(her,'var',her['demo'])[0]}</div></div>
<h2>How it sits</h2><p style="margin:0">The top half, with the QR code, goes on the back face of the cap. The short lower part, with the code, goes on the back of the jar and stops above the Supplement Facts box. The dotted magenta line sits on the seam. Lifting the cap tears the seal at the slits. Apply after capping and induction sealing, with the cap squared to the jar.</p>
<h2>Variable data file</h2><p style="margin:0">One row per seal in a CSV: <code>serial, code, url, product, lot, best_by</code>. The QR encodes the <code>url</code> column. The two text lines are the <code>code</code> column, split at the second dash. Codes are supplied by Saffra per batch and must not be reused or reprinted.</p></div>
<div><h2>Build</h2><table>
<tr><td>Size</td><td>{HW} × {TL} mm, 2.2 mm corner radius. The seam between cap and jar falls {SEAM} mm from the top.</td></tr>
<tr><td>Face stock</td><td>Tamper-evident holographic film, destructible or VOID-release, about 2 mil. Seamless rainbow or a stock "genuine" pattern; a custom Saffra pattern is an upgrade.</td></tr>
<tr><td>Adhesive</td><td>Permanent acrylic, for polypropylene caps and PET, service to refrigerator temperature</td></tr>
<tr><td>Security slits</td><td>One pair of angled slits just below the seam (magenta), 3.5 mm long, so the seal cannot be lifted in one piece</td></tr>
<tr><td>Print</td><td>Opaque white under the QR and the code panel, then black. Static ink in the product ink colour or black.</td></tr>
<tr><td>QR code</td><td>{QS} mm square including a 2-module quiet zone on white. Error correction M. Module size at least 0.33 mm. Sample shown is {n} modules at {s:.2f} mm.</td></tr>
<tr><td>Code text</td><td>Two lines, monospace bold, 2.1 mm tall capitals, black on white</td></tr>
<tr><td>Verification</td><td>Printer scans 1 in 100 seals against the CSV and reports any misread or duplicate</td></tr>
<tr><td>Delivery</td><td>Rolls for hand or machine application, one across, in serial order, with the first and last serial on each roll label</td></tr>
<tr><td>Waste</td><td>Spoiled or unused seals are destroyed and their serials reported, so they can be switched off</td></tr>
<tr><td>Quantity</td><td>One per bottle plus 3% overage, per batch</td></tr></table></div></div>
<div class="ft"><span>Saffra LLC · Cap seal specification · Page 2 of 2</span><span>Sample codes shown open the staging check page. Live codes are issued per batch.</span></div></div>'''
    open('seal.html','w').write(html); pg=b.new_page(); pg.goto('file:///home/claude/labels/seal.html'); pg.wait_for_timeout(600)
    pg.pdf(path='Saffra-Cap-Seal.pdf',width='11in',height='8.5in',print_background=True); pg.close(); print('seal pdf; QR',n,'modules',round(s,3),'mm')
def tex(b):
    pg=b.new_page(viewport={"width":200,"height":290},device_scale_factor=3)
    for k,p in SK.items():
        open(f'_seal_{k}.html','w').write(f'<!doctype html><meta charset=utf-8><style>{FONT}html,body{{margin:0;background:transparent}}svg{{display:block;width:200px;height:290px}}</style>{seal(p,"tex",p["demo"])[0]}')
        pg.goto(f'file:///home/claude/labels/_seal_{k}.html'); pg.wait_for_timeout(300); pg.screenshot(path=f'/home/claude/jar3d/tex/seal-{k}.png',omit_background=True); from PIL import Image; Image.open(f'/home/claude/jar3d/tex/seal-{k}.png').save(f'/home/claude/jar3d/tex/seal-{k}.webp',quality=92,method=4)
    pg.close()
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome'); pdf(b); tex(b); b.close()
