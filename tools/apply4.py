#!/usr/bin/env python3
"""One-time patch: stock round bottle copy, cap seal, and the verify page."""
import sys,re,json
P=sys.argv[1]; s=open(P).read(); assert 'v-verify' not in s,'already applied'
def rep(a,b):
    global s
    assert a in s,a[:70]; s=s.replace(a,b)
def sub(pat,b,flags=re.S):
    global s
    s,n=re.subn(pat,lambda m:b,s,count=1,flags=flags); assert n,pat[:60]
rep('alt="Rendering of two Saffra jars: For Her in rose chrome, For Him in steel chrome, each a square jar with a metallic lid and an iridescent planet on a clean label"','alt="Two Saffra bottles: For Her with a lavender chrome label, For Him with a blue chrome label, each with a silver cap and a holographic seal"')
rep('alt="Rendering of the Saffra For Her jar in rose chrome"','alt="The Saffra For Her bottle with its lavender chrome label"')
rep('alt="Rendering of the Saffra For Him jar in steel chrome"','alt="The Saffra For Him bottle with its blue chrome label"')
rep('alt="The Saffra for her jar: a square chrome jar with a holographic planet on the label"','alt="The Saffra for her bottle: a chrome label with a holographic planet, and a holographic seal over the silver cap"')
rep('A square jar in liquid chrome, with a holographic planet on the front and every dose printed on the back. Spin it and check for yourself.','A liquid chrome label with a holographic planet on the front, every dose printed on the back, and a seal on the cap that only your jar has. Spin it and check for yourself.')
sub(r'<ul class="j3-list">.*?</ul>','''<ul class="j3-list">
          <li><em>01</em><div><b>A planet on every label</b><span>A holographic planet with an orbit line that runs all the way around the bottle.</span></div></li>
          <li><em>02</em><div><b>Nothing hidden</b><span>All seven ingredients and their amounts, on the back panel, in plain type.</span></div></li>
          <li><em>03</em><div><b>A seal only your jar has</b><span>Every cap carries a holographic seal with its own code. <a href="#verify">Scan it to check your jar is real.</a></span></div></li>
          <li><em>04</em><div><b>Sealed twice</b><span>Foil under the cap keeps sixty gummies fresh. The seal over it shows if anyone opened it first.</span></div></li>
        </ul>''')
sub(r'<div class="j3-shots">.*?</div>\n  </div>\n</section>','''<div class="j3-shots">
      <figure><img src="img/lid-top.webp" width="1600" height="1600" alt="The bottle seen from above: a round holographic seal with a QR code on the silver cap, its tail running down onto the shoulder" loading="lazy"><figcaption>A code no other jar has<small>Scan the seal on the cap to check yours.</small></figcaption></figure>
      <figure><img src="img/open-him.webp" width="1200" height="1760" alt="The for him bottle with its cap lifted, showing the foil seal over the neck" loading="lazy"><figcaption>Sealed twice<small>Foil under the cap, a holographic seal over it.</small></figcaption></figure>
      <figure class="wide"><img src="img/set.jpg" width="2400" height="1800" alt="The for her and for him bottles side by side" loading="lazy"><figcaption>Made as a pair<small>Lavender for her. Blue for him. One shelf.</small></figcaption></figure>
    </div>
  </div>
</section>''')
rep('.j3-list span{font-size:15px;color:var(--muted)}','.j3-list span{font-size:15px;color:var(--muted)}.j3-list span a{color:#A7C9CC}')
rep('One jar of each in a keepsake box.','One jar of each, boxed together.')
rep('One seamless capsule shape with no paper label. For Her: a square rose chrome jar with a metallic lid. For Him: a square steel chrome jar with a metallic lid. The label is kept clean: an iridescent foil planet, the wordmark and one line of type in dark ink. Doses sit on the front of both. The For Two box is deep wine black with the wordmark and band in holographic foil.','A standard round supplement bottle in white, with a silver cap. The wow is the label: silver chrome film with a holographic foil planet, an orbit line that runs around the bottle, and a colour fade at the base, lavender for her and blue for him. Type is dark ink and kept clean. Every cap carries a holographic seal with its own QR code.')
s,n=re.subn(r'(src="img/duo\.webp"[^>]*?)width="\d+" height="\d+"',lambda m:m.group(1)+'width="%s" height="%s"'%tuple(sys.argv[2:4]),s); assert n
rep('alt="The Saffra For Her and For Him jars side by side, a ring of light around their caps"','alt="The Saffra For Her and For Him bottles side by side, each with a holographic seal on its cap"')
rep('alt="The For Her and For Him jars with their caps lifted, showing the foil seals" style','alt="The For Her and For Him bottles with their caps lifted, showing the foil seals" style')
# verify view
DEMO=json.load(open(sys.argv[4]))
CSS='''
/* verify */
body[data-view="verify"] #v-verify{display:block}
.vf{max-width:820px}.vf h1{font-size:clamp(40px,6.4vw,68px);line-height:1.02;margin:10px 0 16px}.vf h1 i{font-style:italic;background:linear-gradient(90deg,#A7C9CC,#D5B5D8);-webkit-background-clip:text;background-clip:text;color:transparent}
.vf .lead{color:var(--muted);max-width:56ch;margin-bottom:26px}
.vf-form label{display:block;font-size:12.5px;letter-spacing:.16em;text-transform:uppercase;font-weight:650;color:var(--saffron);margin-bottom:8px}
.vf-row{display:flex;gap:10px;flex-wrap:wrap}.vf-row input{flex:1 1 260px;min-width:0;padding:16px 20px;border-radius:999px;border:1px solid var(--plum-3);background:rgba(0,0,0,.22);color:var(--cream);font:600 18px/1.2 ui-monospace,SFMono-Regular,Menlo,monospace;letter-spacing:.08em;text-transform:uppercase}
.vf-row input::placeholder{color:rgba(197,185,201,.5)}.vf-help{font-size:14px;color:var(--muted);margin:8px 0 0}
.vf-out{margin-top:26px;border-radius:26px;padding:26px;display:grid;grid-template-columns:auto 1fr;gap:20px;align-items:start;background:rgba(255,255,255,.05);box-shadow:inset 0 0 0 1px rgba(255,255,255,.12);animation:vfin .5s cubic-bezier(.16,.84,.24,1)}
.vf-out[hidden]{display:none}@keyframes vfin{from{opacity:0;transform:translateY(10px)}}
.vf-badge{width:84px;height:84px;border-radius:50%;display:grid;place-items:center;background:conic-gradient(from 210deg,#ffb3e4,#b79bff,#6fd8ff,#9dffc9,#ffee80,#ffa878,#ff74c6,#ffb3e4);box-shadow:0 0 0 6px rgba(255,255,255,.08),0 14px 34px -10px rgba(213,181,216,.7);animation:vfspin 9s linear infinite}
.vf-badge svg{width:44px;height:44px;stroke:#2a0716;stroke-width:3.2;fill:none;stroke-linecap:round;stroke-linejoin:round;animation:vfspin 9s linear infinite reverse}
@keyframes vfspin{to{transform:rotate(360deg)}}
.vf-out.warn .vf-badge{background:#F0A91E;animation:none}.vf-out.bad .vf-badge{background:#D9573B;animation:none}.vf-out.warn .vf-badge svg,.vf-out.bad .vf-badge svg{animation:none}
.vf-out h2{font-size:clamp(26px,4vw,36px);margin:2px 0 6px}.vf-out p{margin:0;color:#e3dbe6;font-size:16.5px}.vf-out a{color:#A7C9CC}
.vf-form{display:block;text-align:left;max-width:600px}.vf-form label{text-align:left}
.vf-facts{display:grid;grid-template-columns:1.1fr .8fr .8fr 1.5fr;gap:10px;margin:16px 0 0;padding:0;list-style:none}
.vf-facts li{border-radius:14px;padding:10px 14px;background:rgba(0,0,0,.2)}.vf-facts small{display:block;font-size:11.5px;letter-spacing:.14em;text-transform:uppercase;color:var(--muted)}.vf-facts b{font-family:var(--display);font-weight:500;font-size:18px}.vf-facts b.mono{font:600 13.5px/1.7 ui-monospace,Menlo,monospace;white-space:nowrap}
.vf-how{display:grid;grid-template-columns:1fr 1.1fr;gap:34px;align-items:center;margin-top:56px}.vf-how figure{margin:0;border-radius:26px;overflow:hidden;background:radial-gradient(110% 80% at 50% 70%,#6b1840,#2a0919 70%);box-shadow:inset 0 0 0 1px rgba(255,255,255,.07)}
.vf-how img{display:block;width:100%;height:auto;padding:6%}.vf-how ol{margin:0;padding:0;list-style:none;display:grid;gap:0;counter-reset:v}
.vf-how li{counter-increment:v;display:grid;grid-template-columns:34px 1fr;gap:14px;padding:15px 0;border-top:1px solid rgba(255,255,255,.1)}.vf-how li::before{content:"0" counter(v);font-family:var(--display);font-size:15px;color:#A7C9CC;padding-top:3px}
.vf-how b{display:block;font-family:var(--display);font-weight:500;font-size:19px;line-height:1.2}.vf-how span{font-size:15px;color:var(--muted)}
.vf h2.q{font-size:26px;margin:52px 0 10px}.vf .qa p{font-size:16.5px;color:#e3dbe6;margin:0 0 12px}.vf .qa b{color:var(--cream)}
@media(max-width:700px){.vf-facts{grid-template-columns:1fr 1fr}.vf-facts li:last-child,.vf-facts li:first-child{grid-column:span 2}.vf-out{grid-template-columns:1fr;padding:20px}.vf-badge{width:64px;height:64px}.vf-badge svg{width:34px;height:34px}.vf-how{grid-template-columns:1fr;gap:20px;margin-top:40px}.vf-row .btn{flex:1 1 100%}}
@media(prefers-reduced-motion:reduce){.vf-badge,.vf-badge svg,.vf-out{animation:none}}
'''
rep('\n/* 3D jar */',CSS+'\n/* 3D jar */')
MAIN='''<main id="v-verify">
  <section class="pdp"><div class="wrap vf">
    <p class="eyebrow">Authenticity</p>
    <h1>Is your jar <i>the real one?</i></h1>
    <p class="lead">Every Saffra bottle has a holographic seal on the cap with a code no other bottle has. Scan the seal with your phone camera, or type the code here.</p>
    <form id="vf-form" class="vf-form" novalidate>
      <label for="vf-code">Code from your seal</label>
      <div class="vf-row"><input id="vf-code" name="c" type="text" autocapitalize="characters" autocomplete="off" spellcheck="false" maxlength="20" placeholder="S01-N036H-TGW5HD" aria-describedby="vf-help"><button class="btn" type="submit">Check my jar</button></div>
      <p class="vf-help" id="vf-help">Three groups of letters and numbers, printed on the seal under the QR code.</p>
    </form>
    <div id="vf-out" class="vf-out" role="status" aria-live="polite" hidden></div>
    <div class="vf-how">
      <figure><img src="img/lid-top.webp" width="1600" height="1600" alt="The holographic seal on the cap of a Saffra bottle, with its QR code and the code printed on the tail" loading="lazy"></figure>
      <ol>
        <li><div><b>Find the seal</b><span>It is the round holographic sticker on top of the cap. Its tail runs down onto the bottle and should be unbroken when your jar arrives.</span></div></li>
        <li><div><b>Scan it</b><span>Point your phone camera at the QR code and tap the link. No app needed.</span></div></li>
        <li><div><b>Read the answer</b><span>You will see which formula it is, its lot and best-by date, and whether the code has been scanned before.</span></div></li>
      </ol>
    </div>
    <div class="qa">
      <h2 class="q">Good to know</h2>
      <p><b>What does "scanned before" mean?</b> A real code can be scanned more than once, by you or your partner. If a brand-new jar shows many scans from other people, the seal may have been copied. Do not take the gummies, and <a href="#ask">tell us where you bought it</a>.</p>
      <p><b>What if the code is not found?</b> Check each character and try again. The code never uses the letters I, L, O or U. If it still does not match, it is not a code we issued.</p>
      <p><b>What do you record when I scan?</b> The code, the time, the kind of device and, when the network gives it, the country and state. No name and no exact location. See our <a href="#privacy">privacy policy</a>.</p>
    </div>
  </div></section>
</main>

'''
rep('<main id="v-accessibility">',MAIN+'<main id="v-accessibility">')
rep("'shipping','accessibility',","'shipping','accessibility','verify',")
rep('<a href="#ask">Ask us</a></div>','<a href="#ask">Ask us</a><a href="#verify">Verify your jar</a></div>')
JS='''
/* verify a seal code */
(function(){
  var f=document.getElementById('vf-form'); if(!f)return;
  var inp=document.getElementById('vf-code'),out=document.getElementById('vf-out');
  var DEMO=__DEMO__;
  function esc(t){return String(t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function norm(c){c=(c||'').toUpperCase().replace(/O/g,'0').replace(/[IL]/g,'1').replace(/[^0-9A-Z]/g,'');return c.length===14?c.slice(0,3)+'-'+c.slice(3,8)+'-'+c.slice(8):c;}
  function day(d){var p=String(d||'').split('-');if(p.length<3)return d;return ['January','February','March','April','May','June','July','August','September','October','November','December'][+p[1]-1]+' '+(+p[2])+', '+p[0];}
  function month(d){var p=String(d||'').split('-');return p.length>1?['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][+p[1]-1]+' '+p[0]:d;}
  var TICK='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',BANG='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v9M12 18.5v.5"/></svg>',CROSS='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>';
  function show(cls,icon,h,p,r){out.className='vf-out'+(cls?' '+cls:'');
    var facts=r?'<ul class="vf-facts"><li><small>Formula</small><b>Saffra for '+esc(r.product)+'</b></li><li><small>Lot</small><b>'+esc(r.lot)+'</b></li><li><small>Best by</small><b>'+esc(month(r.best_by))+'</b></li><li><small>Code</small><b class="mono">'+esc(r.code)+'</b></li></ul>':'';
    out.innerHTML='<div class="vf-badge">'+icon+'</div><div><h2>'+h+'</h2><p>'+p+'</p>'+facts+'</div>';out.hidden=false;
    if(out.scrollIntoView&&window.innerWidth<700)out.scrollIntoView({block:'nearest',behavior:'smooth'});}
  function lookup(code){
    var api=document.documentElement.getAttribute('data-api');
    if(api)return fetch((document.documentElement.hasAttribute('data-page')?'../':'')+api.replace('submit.php','verify.php')+'?c='+encodeURIComponent(code),{cache:'no-store'}).then(function(r){return r.json();});
    return new Promise(function(res){setTimeout(function(){var d=DEMO[code];if(!d)return res({status:'unknown'});
      var o={n:0,first:new Date().toISOString().slice(0,10)};try{var k='saffra-vf-'+code;o=JSON.parse(localStorage.getItem(k)||'null')||o;o.n++;localStorage.setItem(k,JSON.stringify(o));}catch(e){o.n=1;}
      res({status:'genuine',flag:o.n===1?'first':'yours',code:code,product:d[0],lot:d[1],best_by:d[2],scans:o.n,first_scan:o.first});},450);});
  }
  function run(raw){
    var code=norm(raw); inp.value=code;
    if(!/^[0-9A-Z]{3}-[0-9A-Z]{5}-[0-9A-Z]{6}$/.test(code)){show('bad',CROSS,'That code is not complete.','A Saffra code has 14 letters and numbers in three groups, like S01-N036H-TGW5HD. Check the seal and type it again.');return;}
    show('',TICK,'Checking...','One moment.');out.setAttribute('aria-busy','true');
    lookup(code).then(function(r){out.removeAttribute('aria-busy');
      if(r.status==='genuine'){
        if(r.flag==='first')show('',TICK,'Genuine Saffra.','This is the first time this seal has been scanned. Enjoy it.',r);
        else if(r.flag==='yours')show('',TICK,'Genuine Saffra.','You have checked this jar before. It was first scanned on '+esc(day(r.first_scan))+'.',r);
        else if(r.flag==='repeat')show('',TICK,'Genuine Saffra.','This seal has been scanned '+(+r.scans)+' times, first on '+esc(day(r.first_scan))+'. That is normal if you or your partner checked it before.',r);
        else show('warn',BANG,'This code has been scanned a lot.','It is a real Saffra code, but it has been scanned '+(+r.scans)+' times since '+esc(day(r.first_scan))+'. If you just opened a new jar, the seal may be a copy. Do not take the gummies, and <a href="'+(document.documentElement.hasAttribute('data-pages')?(document.documentElement.hasAttribute('data-page')?'../':'')+'ask/':'#ask')+'">tell us where you bought it</a>.',r);
      }else if(r.status==='void')show('bad',CROSS,'This seal was never put on a jar.','This code belongs to a seal we cancelled. Do not take the gummies, and tell us where you bought it.');
      else if(r.status==='unknown')show('bad',CROSS,'We do not know this code.','Check each character and try again. If it still does not match, this is not a code we issued. Do not take the gummies, and tell us where you bought it.');
      else show('warn',BANG,'We could not check right now.','Please try again in a minute.');
    }).catch(function(){out.removeAttribute('aria-busy');show('warn',BANG,'We could not check right now.','Please try again in a minute.');});
  }
  f.addEventListener('submit',function(e){e.preventDefault();run(inp.value);});
  var c=new URLSearchParams(location.search).get('c'); if(c&&(document.body.getAttribute('data-view')==='verify'||location.hash==='#verify'))run(c);
})();
'''.replace('__DEMO__',json.dumps(DEMO,separators=(',',':')))
i=s.rindex('</script>'); s=s[:i]+JS+s[i:]
open(P,'w').write(s); print('applied')
