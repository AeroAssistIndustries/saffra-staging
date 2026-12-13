import sys, asyncio, os, json, re
from playwright.async_api import async_playwright
base=sys.argv[1]; root=sys.argv[2]
pages=['home']+sorted(d for d in os.listdir(root) if d not in ('src','tools','img','fonts') and os.path.isfile(f'{root}/{d}/index.html'))
JS=r'''
() => {
  const vis=e=>{const r=e.getBoundingClientRect();const s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'&&s.display!=='none'};
  const out={};
  out.h1=[...document.querySelectorAll('h1')].filter(vis).map(h=>h.textContent.trim().slice(0,60));
  out.sw=document.documentElement.scrollWidth; out.cw=document.documentElement.clientWidth;
  out.height=document.documentElement.scrollHeight;
  // elements wider than viewport
  const over=[];
  for(const e of document.querySelectorAll('body *')){ if(!vis(e)) continue; const r=e.getBoundingClientRect(); if(r.right>innerWidth+2 && r.left<innerWidth && r.width<innerWidth*3){ let p=e,clip=false; while(p&&p!==document.body){const s=getComputedStyle(p); if(/(auto|scroll|hidden|clip)/.test(s.overflowX)){clip=true;break} p=p.parentElement} if(!clip) over.push((e.tagName+'.'+(e.className&&e.className.baseVal===undefined?e.className:'')).slice(0,50)+' r='+Math.round(r.right)); } }
  out.over=over.slice(0,6);
  out.noalt=[...document.querySelectorAll('img')].filter(i=>!i.hasAttribute('alt')).map(i=>i.src.slice(-40));
  // small tap targets (visible links/buttons)
  const small=[];
  for(const e of document.querySelectorAll('a,button,input,select,summary')){ if(!vis(e)) continue; const r=e.getBoundingClientRect(); if((r.height<30||r.width<30) && !(e.tagName==='A' && getComputedStyle(e).display==='inline')) small.push((e.tagName+' "'+(e.getAttribute('aria-label')||e.textContent||'').trim().slice(0,24)+'" '+Math.round(r.width)+'x'+Math.round(r.height))); }
  out.small=small.slice(0,8); out.smalln=small.length;
  out.links=[...new Set([...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href')))];
  out.ids=[...document.querySelectorAll('[id]')].map(e=>e.id);
  out.title=document.title; out.desc=(document.querySelector('meta[name=description]')||{}).content||'';
  out.unnamed=[...document.querySelectorAll('button,a')].filter(e=>vis(e)&&!(e.textContent||'').trim()&&!e.getAttribute('aria-label')&&!e.getAttribute('title')).map(e=>e.outerHTML.slice(0,70));
  return out;
}'''
async def main():
    res={}
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        for w,h in ((390,844),(1280,800)):
            ctx=await b.new_context(viewport={'width':w,'height':h},is_mobile=w<600,has_touch=w<600)
            pg=await ctx.new_page(); errs=[]
            pg.on('console',lambda m: errs.append(m.text) if m.type=='error' and 'ERR_TUNNEL' not in m.text and 'Failed to load resource' not in m.text else None)
            pg.on('pageerror',lambda e: errs.append('PAGEERR '+str(e)))
            for name in pages:
                errs.clear()
                await pg.goto(base+('' if name=='home' else name+'/'),wait_until='load'); await pg.wait_for_timeout(350)
                r=await pg.evaluate(JS); r['errs']=list(errs); res[(name,w)]=r
            await ctx.close()
        await b.close()
    # report
    allpages=set(pages)
    for (name,w),r in res.items():
        issues=[]
        if len(r['h1'])!=1: issues.append('h1 count %d %s'%(len(r['h1']),r['h1']))
        if r['sw']>r['cw']+1: issues.append('overflow sw=%d cw=%d'%(r['sw'],r['cw']))
        if r['over']: issues.append('wide: '+'; '.join(r['over']))
        if r['noalt']: issues.append('noalt: %s'%r['noalt'][:3])
        if r['errs']: issues.append('errs: %s'%r['errs'][:3])
        if r['unnamed']: issues.append('unnamed: %s'%r['unnamed'][:3])
        if w<600 and r['smalln']: issues.append('small taps %d: %s'%(r['smalln'],r['small'][:5]))
        if w>600:
            t=r['title']; d=r['desc']
            if len(t)>65: issues.append('title len %d'%len(t))
            if len(d)>165 or len(d)<70: issues.append('desc len %d'%len(d))
            # links
            pre='' if name=='home' else '../'
            for hrf in r['links']:
                if hrf.startswith(('http','mailto:','tel:','sms:','data:','javascript')): continue
                if hrf.startswith('#'):
                    if len(hrf)>1 and hrf[1:] not in r['ids']: issues.append('missing anchor '+hrf)
                    continue
                path=hrf.split('#')[0].split('?')[0]
                tgt=os.path.normpath(os.path.join(root,'' if name=='home' else name,path))
                if not (os.path.isfile(tgt) or os.path.isfile(os.path.join(tgt,'index.html'))): issues.append('broken link '+hrf)
        print('%-16s %4d h=%6d %s'%(name,w,r['height'],' | '.join(issues) if issues else 'ok'))
asyncio.run(main())
