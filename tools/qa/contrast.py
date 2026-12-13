import sys, asyncio, os, json
from playwright.async_api import async_playwright
JS=r'''
() => {
  function parse(c){const m=c.match(/rgba?\(([^)]+)\)/); if(!m) return null; const p=m[1].split(',').map(x=>parseFloat(x)); return {r:p[0],g:p[1],b:p[2],a:p.length>3?p[3]:1};}
  function lum(c){const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(c.r)+.7152*f(c.g)+.0722*f(c.b);}
  function over(top,bot){const a=top.a;return {r:top.r*a+bot.r*(1-a),g:top.g*a+bot.g*(1-a),b:top.b*a+bot.b*(1-a),a:1};}
  const out=[]; const seen=new Set();
  const walker=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
  let n; while(n=walker.nextNode()){
    const t=n.nodeValue.trim(); if(t.length<2) continue; const e=n.parentElement; if(!e||seen.has(e)) continue; seen.add(e);
    const r=e.getBoundingClientRect(); if(r.width<2||r.height<2) continue; const cs=getComputedStyle(e); if(cs.visibility==='hidden'||cs.display==='none'||parseFloat(cs.opacity)<.5) continue;
    if(e.closest('[aria-hidden=true],.sr,.hs,.ticker')) continue;
    let fg=parse(cs.color); if(!fg) continue; if(cs.webkitBackgroundClip==='text'||cs.backgroundClip==='text') continue;
    // background: walk up, composite; bail if a gradient/image is hit
    let layers=[],p=e,grad=false,hid=false;
    while(p&&p.nodeType===1){const s=getComputedStyle(p); if(s.display==='none'){hid=true;break}
      if(s.backgroundImage&&s.backgroundImage!=='none'){grad=true;break}
      const b=parse(s.backgroundColor); if(b&&b.a>0){layers.push(b); if(b.a>=1) break;} p=p.parentElement;}
    if(hid||grad) continue;
    let bg={r:76,g:17,b:45,a:1}; for(let i=layers.length-1;i>=0;i--) bg=over(layers[i],bg);
    if(e.closest('.photo')) continue;
    const f=over(fg,bg); const L1=lum(f),L2=lum(bg); const cr=(Math.max(L1,L2)+.05)/(Math.min(L1,L2)+.05);
    const size=parseFloat(cs.fontSize), bold=parseInt(cs.fontWeight)>=700; const large=size>=24||(size>=18.66&&bold);
    if(cr<(large?3:4.5)) out.push({t:t.slice(0,40),cr:+cr.toFixed(2),size,cls:(e.tagName+'.'+(typeof e.className==='string'?e.className:'')).slice(0,40),fg:cs.color,bg:`rgb(${Math.round(bg.r)},${Math.round(bg.g)},${Math.round(bg.b)})`});
  }
  return out;
}'''
async def main():
    root=sys.argv[1]; pages=['home']+sorted(d for d in os.listdir(root) if d not in ('src','tools','img','fonts') and os.path.isfile(f'{root}/{d}/index.html'))
    agg={}
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx=await b.new_context(viewport={'width':1280,'height':800},reduced_motion='reduce'); pg=await ctx.new_page()
        for name in pages:
            await pg.goto('http://localhost:8765/'+('' if name=='home' else name+'/'),wait_until='load'); await pg.wait_for_timeout(300)
            for r in await pg.evaluate(JS):
                k=(r['cls'],r['fg'],r['bg']); agg.setdefault(k,[r,set()])[1].add(name)
        await b.close()
    for k,(r,pgs) in sorted(agg.items(),key=lambda x:x[1][0]['cr']):
        print('%.2f  %-38s %spx fg=%s bg=%s  "%s"  [%s]'%(r['cr'],r['cls'],r['size'],r['fg'],r['bg'],r['t'],','.join(sorted(pgs))[:60]))
asyncio.run(main())
