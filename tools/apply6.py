#!/usr/bin/env python3
"""One-time speed patch: responsive local images, lazy loading, deferred hero slides,
font fallbacks, paused off-screen animation."""
import re,sys,os
from PIL import Image
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p=os.path.join(root,'src/index.html');s=open(p).read()

# A. smaller image variants
SIZES={'bottle-her.webp':'(max-width:700px) 62vw, 30vw','bottle-him.webp':'(max-width:700px) 62vw, 30vw',
 'duo.webp':'(max-width:900px) 60vw, 34vw','set.jpg':'(max-width:900px) 92vw, 48vw','duo-dark.jpg':'(max-width:900px) 92vw, 48vw',
 'lid-top.webp':'(max-width:900px) 92vw, 32vw','seal-back.webp':'(max-width:900px) 92vw, 32vw',
 'open-her.webp':'(max-width:700px) 62vw, 30vw','open-him.webp':'(max-width:700px) 62vw, 30vw'}
W=(480,900)
dims={}
for n in SIZES:
    im=Image.open(os.path.join(root,'img',n));dims[n]=im.size
    b,e=n.rsplit('.',1)
    for w in W:
        if w>=im.width: continue
        o=os.path.join(root,'img',f'{b}-{w}.{e}')
        r=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
        if e=='webp': r.save(o,'WEBP',quality=82,method=6)
        else: r.convert('RGB').save(o,'JPEG',quality=82,optimize=True,progressive=True)
def img(m):
    t=m.group(0)
    mm=re.search(r'src="img/([a-z-]+\.(?:webp|jpg))"',t)
    if mm and mm.group(1) in SIZES and 'srcset=' not in t:
        n=mm.group(1);b,e=n.rsplit('.',1);fw=dims[n][0]
        ss=', '.join([f'img/{b}-{w}.{e} {w}w' for w in W if w<fw]+[f'img/{n} {fw}w'])
        t=t.replace(mm.group(0),f'{mm.group(0)} srcset="{ss}" sizes="{SIZES[n]}"')
    if 'loading=' not in t and 'fetchpriority=' not in t and "'+" not in t:
        t=t.replace('<img ','<img loading="lazy" decoding="async" ',1)
    return t
s=re.sub(r'<img [^>]*>',img,s)

# C. hero slides after the first: photos wait until needed
a=s.index('<div class="hs-stage">');b=s.index('<div class="hs-nav">',a)
seg=s[a:b];first=seg.index('<div class="hs-slide"',seg.index('hs-slide on'))
rest=re.sub(r'(<div class="ph"><img )([^>]*?)src="([^"]+)" srcset="([^"]+)"',r'\1\2data-src="\3" data-srcset="\4"',seg[first:])
rest=rest.replace(' fetchpriority="high"','')
n=rest.count('data-srcset');assert n>=3,n
s=s[:a]+seg[:first]+rest+s[b:]
old="inert();\ndots.forEach"
assert old in s
s=s.replace(old,"""inert();
function hyd(n){n=(n+sl.length)%sl.length;[].forEach.call(sl[n].querySelectorAll('img[data-src]'),function(i){i.srcset=i.getAttribute('data-srcset')||'';i.src=i.getAttribute('data-src');i.removeAttribute('data-src');i.removeAttribute('data-srcset');});}
function soon(){hyd(cur+1);}
if(document.readyState==='complete')setTimeout(soon,1500);else window.addEventListener('load',function(){setTimeout(soon,1500);});
if('IntersectionObserver' in window){new IntersectionObserver(function(e){hs.classList.toggle('off',!e[0].isIntersecting);}).observe(hs);}
dots.forEach""",1)
old="function go(n){n=(n+sl.length)%sl.length;if(n===cur)return;"
assert old in s
s=s.replace(old,old+"hyd(n);hyd(n+1);hyd(n-1);",1)

# D. fallback fonts sized to match, so text does not jump when the web fonts arrive
FB=sys.argv[1:] or ['113','103.6']
ff='@font-face{font-family:"Bodoni Fallback";src:local("Times New Roman");size-adjust:%s%%}\n@font-face{font-family:"DM Fallback";src:local("Arial"),local("Helvetica");size-adjust:%s%%}\n'%tuple(FB)
i=s.index('@font-face{font-family:"Bodoni Moda"');s=s[:i]+ff+s[i:]
for a,b in (('--display:"Bodoni Moda",','--display:"Bodoni Moda","Bodoni Fallback",'),('--body:"DM Sans",','--body:"DM Sans","DM Fallback",')):
    assert a in s; s=s.replace(a,b)

# G. stop hero animation while it is off screen
css='\n.hs.off *,.hs.off *::before,.hs.off *::after{animation-play-state:paused!important}\n'
i=s.rfind('</style>',0,s.find('<body'));s=s[:i]+css+s[i:]
open(p,'w').write(s);print('ok',n)
