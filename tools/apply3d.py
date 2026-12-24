#!/usr/bin/env python3
"""One-time patch: adds the 3D jar section, product-page 3D stage and new image sizes to src/index.html."""
import sys,re
from PIL import Image
P=sys.argv[1]; IMG=sys.argv[2]
s=open(P).read()
assert 'data-j3d' not in s,'already applied'
def rep(a,b,n=1):
    global s
    assert a in s,a[:70]; s=s.replace(a,b) if n==0 else s.replace(a,b,n)
rep('src="img/bottle-her.webp" width="840" height="1232"','src="img/bottle-her.webp" width="1200" height="1760"',0)
rep('src="img/bottle-him.webp" width="840" height="1232"','src="img/bottle-him.webp" width="1200" height="1760"',0)
dw,dh=Image.open(IMG+'/duo.webp').size
s,n=re.subn(r'(src="img/duo\.webp"[^>]*?)width="1400" height="1232"',lambda m:m.group(1)+f'width="{dw}" height="{dh}"',s); assert n
s,n=re.subn(r'(src="img/(?:set|duo-dark)\.jpg") width="1600" height="1200"',r'\1 width="2400" height="1800"',s); assert n
rep('alt="Rendering of the Saffra for Two gift box beside the For Her and For Him jars"','alt="The Saffra For Her and For Him jars side by side, a ring of light around their caps"')
rep('alt="Rendering of the For Her and For Him jars" style','alt="The For Her and For Him jars with their caps lifted, showing the foil seals" style')
rep('alt="Rendering of the For Two gift box with both jars"','alt="The For Her and For Him jars side by side"')
CSS='''
/* 3D jar */
.j3{padding:84px 0 40px;position:relative;overflow:hidden}
.j3-grid{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr);gap:56px;align-items:center}
.j3-stage{position:relative;aspect-ratio:1/1.12;border-radius:32px;overflow:hidden;isolation:isolate;background:radial-gradient(120% 90% at 50% 62%,#7a1c48 0%,#3a0d24 46%,#1d0612 100%);box-shadow:0 40px 90px -40px rgba(0,0,0,.75),inset 0 0 0 1px rgba(255,255,255,.08)}
.j3-stage::before{content:"";position:absolute;inset:-30%;z-index:0;background:conic-gradient(from 0deg at 50% 55%,rgba(213,181,216,.0),rgba(213,181,216,.34),rgba(167,201,204,.0),rgba(167,201,204,.30),rgba(213,181,216,.0));filter:blur(60px);animation:j3aur 26s linear infinite}
.j3-stage::after{content:"";position:absolute;inset:0;z-index:0;opacity:.7;background-image:radial-gradient(1.2px 1.2px at 12% 18%,#fff 50%,transparent 51%),radial-gradient(1px 1px at 28% 9%,#fff 50%,transparent 51%),radial-gradient(1.4px 1.4px at 44% 22%,#e6d3ea 50%,transparent 51%),radial-gradient(1px 1px at 61% 12%,#fff 50%,transparent 51%),radial-gradient(1.3px 1.3px at 78% 20%,#bfe3e8 50%,transparent 51%),radial-gradient(1px 1px at 90% 8%,#fff 50%,transparent 51%),radial-gradient(1px 1px at 7% 42%,#fff 50%,transparent 51%),radial-gradient(1.2px 1.2px at 94% 38%,#fff 50%,transparent 51%),radial-gradient(1px 1px at 18% 64%,#e6d3ea 50%,transparent 51%),radial-gradient(1px 1px at 86% 60%,#fff 50%,transparent 51%),radial-gradient(1px 1px at 36% 5%,#fff 50%,transparent 51%),radial-gradient(1.2px 1.2px at 70% 4%,#fff 50%,transparent 51%);animation:j3tw 5s ease-in-out infinite alternate}
@keyframes j3aur{to{transform:rotate(360deg)}}@keyframes j3tw{from{opacity:.35}to{opacity:.8}}
.j3-poster,.j3-canvas{position:absolute;inset:0;z-index:1}
.j3-poster{width:100%;height:100%;object-fit:contain;padding:5% 12%;transition:opacity .6s}
.j3-canvas{opacity:0;transition:opacity .7s}
.live>.j3-canvas{opacity:1}.live>.j3-poster{opacity:0;pointer-events:none}
.j3-hint{position:absolute;z-index:2;left:50%;bottom:16px;transform:translateX(-50%);margin:0;font-size:12px;letter-spacing:.16em;text-transform:uppercase;color:rgba(239,233,241,.72);background:rgba(20,5,13,.45);backdrop-filter:blur(6px);padding:7px 14px;border-radius:999px;display:none;align-items:center;gap:8px;pointer-events:none;white-space:nowrap}
.live>.j3-hint{display:inline-flex}.j3-hint svg{width:16px;height:16px}
.j3-badge{position:absolute;z-index:2;left:16px;top:16px;font-size:11px;font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:#1E1A1D;background:linear-gradient(90deg,#A7C9CC,#D5B5D8);padding:5px 11px;border-radius:999px}
.j3-copy h2 i{font-style:italic;background:linear-gradient(90deg,#A7C9CC,#D5B5D8);-webkit-background-clip:text;background-clip:text;color:transparent}
.j3-copy .lead{color:var(--muted);margin:14px 0 22px;max-width:46ch}
.j3-seg{display:inline-flex;padding:4px;border-radius:999px;background:rgba(0,0,0,.28);box-shadow:inset 0 0 0 1px rgba(255,255,255,.1);margin-bottom:16px}
.j3-seg button{font:inherit;font-size:15px;font-weight:650;border:0;background:transparent;color:var(--muted);padding:10px 22px;border-radius:999px;cursor:pointer;min-height:42px}
.j3-seg button[aria-pressed="true"]{background:linear-gradient(90deg,#A7C9CC,#D5B5D8);color:#1E1A1D}
.j3-faces{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 22px}
.j3-faces button{font:inherit;font-size:14px;font-weight:600;color:var(--cream);background:transparent;border:1px solid rgba(255,255,255,.2);padding:9px 15px;border-radius:999px;cursor:pointer;min-height:40px;transition:border-color .15s,background .15s}
.j3-faces button:hover,.j3-faces button[aria-pressed="true"]{border-color:#D5B5D8;background:rgba(213,181,216,.12)}
.j3-list{list-style:none;margin:0;padding:0;display:grid;gap:0}
.j3-list li{display:grid;grid-template-columns:34px 1fr;gap:14px;padding:15px 0;border-top:1px solid rgba(255,255,255,.1);align-items:start}
.j3-list b{display:block;font-family:var(--display);font-weight:500;font-size:19px;line-height:1.2}
.j3-list span{font-size:15px;color:var(--muted)}
.j3-list em{font-style:normal;font-family:var(--display);font-size:15px;color:#A7C9CC;padding-top:3px}
.j3-shots{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-top:56px}
.j3-shots figure{margin:0;position:relative;border-radius:24px;overflow:hidden;aspect-ratio:4/5;background:radial-gradient(110% 80% at 50% 70%,#6b1840,#2a0919 70%);box-shadow:inset 0 0 0 1px rgba(255,255,255,.07)}
.j3-shots img{width:100%;height:100%;object-fit:contain;padding:9% 9% 20%;transition:transform .8s cubic-bezier(.16,.84,.24,1)}
.j3-shots figure:hover img{transform:scale(1.06) rotate(-1.2deg)}
.j3-shots figure.wide img{object-fit:cover;padding:0}
.j3-shots figcaption{position:absolute;left:0;right:0;bottom:0;padding:38px 20px 18px;background:linear-gradient(transparent,rgba(20,5,13,.86));font-family:var(--display);font-size:20px;line-height:1.2}
.j3-shots figcaption small{display:block;font-family:var(--body);font-size:13.5px;color:var(--muted);margin-top:4px}
.nogl .j3-canvas,.nogl .j3-hint{display:none}
@media(max-width:900px){.j3{padding:56px 0 24px}.j3-grid{grid-template-columns:1fr;gap:28px}.j3-stage{aspect-ratio:1/1.08;border-radius:26px}.j3-shots{grid-template-columns:1fr;gap:14px;margin-top:36px}.j3-shots figure{aspect-ratio:5/4}.j3-shots img{padding:6% 20% 16%}}
@media(prefers-reduced-motion:reduce){.j3-stage::before,.j3-stage::after{animation:none}}
/* product page stage in 3D */
.pdp .stage.her,.pdp .stage.him{position:relative;overflow:hidden;isolation:isolate;box-shadow:inset 0 0 0 1px rgba(255,255,255,.08)}
.pdp .stage.her{background:radial-gradient(110% 85% at 50% 62%,#7a1c48 0%,#3a0d24 50%,#1d0612 100%)}
.pdp .stage.him{background:radial-gradient(110% 85% at 50% 62%,#27485a 0%,#1a1c33 52%,#0f0a18 100%)}
.pdp .gal .stage[data-j3d]{position:relative;top:0}
.pdp .stage>img{position:relative;z-index:1;transition:opacity .5s}
.pdp .stage.live:not(.shot)>img{opacity:0}
.pdp .stage.shot>.j3-canvas,.pdp .stage.shot>.j3-hint{display:none}
.thumbs{flex-wrap:wrap}
@media(max-width:480px){.gal .thumbs{gap:8px}.gal .thumbs button{width:54px;height:54px}}
.thumbs button.t3d{color:var(--cream);font:700 13px/1 var(--body);letter-spacing:.08em;display:grid;place-items:center;gap:0}
.thumbs button.t3d svg{width:26px;height:26px}
'''
rep('.usa{display:flex',CSS+'.usa{display:flex')
HAND='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12a8 3.2 0 1 0 16 0"/><path d="M17.5 9.2 20 12l-3 2"/><path d="M12 4v9"/></svg>'
SEC=f'''
<section class="j3" id="jar" data-j3scope>
  <div class="wrap">
    <div class="j3-grid">
      <div class="j3-stage" data-j3d data-variant="her">
        <span class="j3-badge">3D</span>
        <img class="j3-poster" src="img/bottle-her.webp" width="1200" height="1760" alt="The Saffra for her jar: a square chrome jar with a holographic planet on the label" loading="lazy">
        <div class="j3-canvas" role="img" aria-label="A 3D model of the Saffra jar that you can drag to spin"></div>
        <p class="j3-hint">{HAND}Drag to spin</p>
      </div>
      <div class="j3-copy">
        <p class="eyebrow">The jar</p>
        <h2>Turn it over. <i>Read everything.</i></h2>
        <p class="lead">A square jar in liquid chrome, with a holographic planet on the front and every dose printed on the back. Spin it and check for yourself.</p>
        <div class="j3-seg" role="group" aria-label="Choose a formula"><button type="button" data-j3v="her" aria-pressed="true">For her</button><button type="button" data-j3v="him" aria-pressed="false">For him</button></div>
        <div class="j3-faces" role="group" aria-label="Turn the jar"><button type="button" data-j3f="0">Front</button><button type="button" data-j3f="1">How to take it</button><button type="button" data-j3f="2">Supplement Facts</button><button type="button" data-j3f="3">Fine print</button><button type="button" data-j3lid aria-pressed="false">Lift the lid</button></div>
        <ul class="j3-list">
          <li><em>01</em><div><b>Square, on purpose</b><span>It stands straight on a nightstand and sits flat in a drawer.</span></div></li>
          <li><em>02</em><div><b>A planet on every jar</b><span>A holographic seal with an orbit line that runs all the way around the label.</span></div></li>
          <li><em>03</em><div><b>Nothing hidden</b><span>All seven ingredients and their amounts, on the back panel, in plain type.</span></div></li>
          <li><em>04</em><div><b>Sealed under the cap</b><span>A foil seal keeps sixty gummies fresh until you open them.</span></div></li>
        </ul>
      </div>
    </div>
    <div class="j3-shots">
      <figure><img src="img/lid-top.webp" width="1600" height="1600" alt="The jar seen from above: a planet and its ring raised on the chrome cap" loading="lazy"><figcaption>A planet on the cap<small>Raised in the metal, so you can find it in the dark.</small></figcaption></figure>
      <figure><img src="img/open-him.webp" width="1200" height="1760" alt="The for him jar with its cap lifted, showing the foil seal over the neck" loading="lazy"><figcaption>Sealed until you open it<small>Foil under the cap, threads that close tight.</small></figcaption></figure>
      <figure class="wide"><img src="img/set.jpg" width="2400" height="1800" alt="The for her and for him jars side by side" loading="lazy"><figcaption>Made as a pair<small>Lavender for her. Blue for him. One shelf.</small></figcaption></figure>
    </div>
  </div>
</section>
'''
rep('\n<section id="quality" style="padding:56px 0">',SEC+'\n<section id="quality" style="padding:56px 0">')
for k in('her','him'):
    old=f'<div class="gal"><div class="stage {k}"><img src="img/bottle-{k}.webp" width="1200" height="1760" alt="Saffra for {k} jar"></div><div class="thumbs" role="group" aria-label="Product images"><button type="button" data-shot="img/bottle-{k}.webp" aria-pressed="true" aria-label="Show the jar"><img src="img/bottle-{k}.webp" alt="" loading="lazy"></button>'
    new=f'<div class="gal" data-j3scope><div class="stage {k}" data-j3d data-variant="{k}"><img src="img/bottle-{k}.webp" width="1200" height="1760" alt="Saffra for {k} jar"><div class="j3-canvas" role="img" aria-label="A 3D model of the Saffra for {k} jar that you can drag to spin"></div><p class="j3-hint">{HAND}Drag to spin</p></div><div class="thumbs" role="group" aria-label="Product images"><button type="button" class="t3d" data-shot3d aria-pressed="true" aria-label="Spin the jar in 3D"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" aria-hidden="true"><path d="M12 3 20 7.5v9L12 21l-8-4.5v-9z"/><path d="M4 7.5 12 12l8-4.5M12 12v9"/></svg>3D</button><button type="button" data-shot="img/bottle-{k}.webp" aria-pressed="false" aria-label="Show the jar"><img src="img/bottle-{k}.webp" alt="" loading="lazy"></button><button type="button" data-shot="img/open-{k}.webp" aria-pressed="false" aria-label="Show the jar with its cap lifted"><img src="img/open-{k}.webp" alt="" loading="lazy"></button>'
    rep(old,new)
old="var t=e.target.closest&&e.target.closest('[data-shot]'); if(t){var g=t.closest('.gal');g.querySelector('.stage img').src=t.getAttribute('data-shot');g.querySelectorAll('[data-shot]').forEach(function(b){b.setAttribute('aria-pressed',b===t);});}"
new="var t=e.target.closest&&e.target.closest('[data-shot],[data-shot3d]'); if(t){var g=t.closest('.gal'),st=g.querySelector('.stage');if(t.hasAttribute('data-shot')){st.querySelector('img').src=t.getAttribute('data-shot');st.classList.add('shot');}else{st.classList.remove('shot');}g.querySelectorAll('[data-shot],[data-shot3d]').forEach(function(b){b.setAttribute('aria-pressed',b===t);});}"
rep(old,new)
JS='''
/* 3D jar viewer: loads only when a stage scrolls into view */
(function(){
  var els=[].slice.call(document.querySelectorAll('[data-j3d]')); if(!els.length||!('IntersectionObserver' in window))return;
  var mod; function load(){return mod||(mod=import(new URL('img/jar3d.js',document.baseURI).href));}
  function gl(){try{var c=document.createElement('canvas');return !!(c.getContext('webgl2')||c.getContext('webgl'));}catch(e){return false;}}
  var rm=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
  function start(el){ if(el._j3)return el._j3; if(!gl()){el.classList.add('nogl');return el._j3=Promise.reject();}
    return el._j3=load().then(function(m){return m.mount(el.querySelector('.j3-canvas'),{variant:el.getAttribute('data-variant'),base:'img/',tex:innerWidth<700?1600:2560,auto:!rm,float:!rm});}).then(function(api){el.classList.add('live');return api;});
  }
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){io.unobserve(e.target);start(e.target).catch(function(){e.target.classList.add('nogl');});}});},{rootMargin:'250px'});
  els.forEach(function(el){io.observe(el);el.addEventListener('pointerdown',function(){var t=el.querySelector('.j3-hint');if(t)t.style.display='none';},{once:true});});
  document.addEventListener('click',function(e){
    var b=e.target.closest&&e.target.closest('[data-j3v],[data-j3f],[data-j3lid]'); if(!b)return;
    var sc=b.closest('[data-j3scope]'),el=sc&&sc.querySelector('[data-j3d]'); if(!el)return;
    var v=b.getAttribute('data-j3v');
    if(v){sc.querySelectorAll('[data-j3v]').forEach(function(x){x.setAttribute('aria-pressed',x===b);});el.setAttribute('data-variant',v);var p=el.querySelector('.j3-poster');if(p)p.src='img/bottle-'+v+'.webp';}
    if(b.hasAttribute('data-j3f'))sc.querySelectorAll('[data-j3f]').forEach(function(x){x.setAttribute('aria-pressed',x===b);});
    start(el).then(function(api){
      if(v){api.variant(v);sc.querySelectorAll('[data-j3f]').forEach(function(x){x.removeAttribute('aria-pressed');});}
      else if(b.hasAttribute('data-j3f'))api.face(+b.getAttribute('data-j3f'));
      else{var on=b.getAttribute('aria-pressed')!=='true';b.setAttribute('aria-pressed',on);b.textContent=on?'Close the lid':'Lift the lid';api.lid(on);}
    }).catch(function(){});
  });
})();
'''
i=s.rindex('</script>'); s=s[:i]+JS+s[i:]
open(P,'w').write(s); print('applied')
