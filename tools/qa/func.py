import asyncio, json
from playwright.async_api import async_playwright
B='http://localhost:8765/'
async def main():
    res=[]
    def ok(name,cond,extra=''): res.append((name,bool(cond),extra)); 
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        # ---------- phone
        ctx=await b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True); pg=await ctx.new_page(); errs=[]
        pg.on('pageerror',lambda e: errs.append(str(e)))
        pg.on('console',lambda m: errs.append(m.text) if m.type=='error' and 'Failed to load resource' not in m.text else None)
        await pg.goto(B); await pg.wait_for_timeout(500); await pg.evaluate("document.documentElement.style.scrollBehavior='auto'")
        # swipe rows
        r=await pg.evaluate("""()=>{const q=s=>document.querySelector('#site '+s);return ['.perks','.disc','.ings','.docs','.stages','.tiles'].map(s=>{const e=q(s);const d=e.nextElementSibling;return [s,e.scrollWidth>e.clientWidth,d&&d.className,d&&!d.hidden,d&&d.children.length===e.children.length,e.getAttribute('tabindex'),e.getAttribute('aria-label')]})}""")
        ok('rows scroll + dots',all(x[1] and x[2]=='rowdots' and x[3] and x[4] and x[5]=='0' for x in r),json.dumps(r)[:300])
        await pg.evaluate("document.querySelector('#site .perks').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(200)
        await pg.evaluate("document.querySelector('#site .perks').scrollTo({left:10000})"); await pg.wait_for_timeout(500)
        d=await pg.evaluate("[...document.querySelector('#site .perks').nextElementSibling.children].map(x=>x.className)")
        ok('dots follow scroll (last on)',d[-1]=='on' and d.count('on')==1,str(d))
        await pg.evaluate("document.querySelector('#site .perks').scrollTo({left:0})"); await pg.wait_for_timeout(500)
        d=await pg.evaluate("[...document.querySelector('#site .perks').nextElementSibling.children].map(x=>x.className)")
        ok('dots follow scroll (first on)',d[0]=='on' and d.count('on')==1,str(d))
        ok('no page overflow',await pg.evaluate("document.documentElement.scrollWidth<=document.documentElement.clientWidth"))
        # waitlist bar dismiss
        await pg.evaluate("window.scrollTo(0,3000)"); await pg.wait_for_timeout(500)
        ok('bar shows',await pg.evaluate("document.getElementById('wlbar').classList.contains('show')"))
        tt=await pg.evaluate("getComputedStyle(document.querySelector('.totop')).bottom"); ok('totop lifted above bar',tt=='84px',tt)
        await pg.click('#wlbar .x'); await pg.wait_for_timeout(500)
        ok('bar dismissed',not await pg.evaluate("document.getElementById('wlbar').classList.contains('show')"))
        await pg.goto(B+'journal/'); await pg.wait_for_timeout(400); await pg.evaluate("document.documentElement.style.scrollBehavior='auto';window.scrollTo(0,1500)"); await pg.wait_for_timeout(500)
        ok('bar stays dismissed on next page',not await pg.evaluate("document.getElementById('wlbar').classList.contains('show')"))
        # journal filter (phone)
        await pg.evaluate("window.scrollTo(0,0)")
        await pg.click('#jfilter .chip[data-cat="Rituals"]'); await pg.wait_for_timeout(200)
        n=await pg.evaluate("[...document.querySelectorAll('#v-journal .posts .post')].filter(p=>!p.hidden && p.getBoundingClientRect().height>0).length")
        ok('filter Rituals shows 4',n==4,str(n))
        await pg.click('#jfilter .chip[data-cat=""]'); await pg.wait_for_timeout(200)
        n=await pg.evaluate("[...document.querySelectorAll('#v-journal .posts .post')].filter(p=>!p.hidden).length"); ok('filter All shows 9',n==9,str(n))
        ok('phone: no script errors',not errs,str(errs[:3]))
        await ctx.close()
        # waitlist submit hides bar for good (fresh context)
        ctx=await b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True); pg=await ctx.new_page()
        await pg.goto(B+'#waitlist'); await pg.wait_for_timeout(500)
        await pg.fill('#email','test@example.com'); await pg.click('#waitform button[type=submit], #waitform .btn'); await pg.wait_for_timeout(600)
        msg=await pg.evaluate("document.getElementById('waitmsg').textContent"); ok('waitlist form still answers',len(msg)>10,msg[:70])
        await pg.evaluate("document.documentElement.style.scrollBehavior='auto';window.scrollTo(0,3000)"); await pg.wait_for_timeout(500)
        ok('bar hidden after joining',not await pg.evaluate("document.getElementById('wlbar').classList.contains('show')"))
        await ctx.close()
        # ---------- desktop
        ctx=await b.new_context(viewport={'width':1280,'height':800}); pg=await ctx.new_page(); errs=[]
        pg.on('pageerror',lambda e: errs.append(str(e)))
        pg.on('console',lambda m: errs.append(m.text) if m.type=='error' and 'Failed to load resource' not in m.text else None)
        await pg.goto(B); await pg.wait_for_timeout(500); await pg.evaluate("document.documentElement.style.scrollBehavior='auto'")
        r=await pg.evaluate("""()=>['.perks','.disc','.ings','.docs','.stages','.tiles'].map(s=>{const e=document.querySelector('#site '+s);const d=e.nextElementSibling;return [e.hasAttribute('tabindex'),getComputedStyle(d).display]})""")
        ok('desktop: rows are plain grids, dots hidden',all((not x[0]) and x[1]=='none' for x in r),str(r))
        ok('desktop: bar not displayed',await pg.evaluate("getComputedStyle(document.getElementById('wlbar')).display")=='none')
        ys=await pg.evaluate("[...document.querySelectorAll('#site .tiles .tile')].map(t=>Math.round(t.getBoundingClientRect().top))"); ok('tiles on one row',len(set(ys))==1,str(ys))
        # sticky faq aside
        await pg.evaluate("document.querySelector('#faqlist details:nth-of-type(9)').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(300)
        t=await pg.evaluate("Math.round(document.querySelector('.faqmore').getBoundingClientRect().top)"); ok('faq aside sticks in view',0<t<400,str(t))
        # search finds new article
        await pg.evaluate("window.scrollTo(0,0)"); await pg.click('#srchbtn'); await pg.fill('#srchq','date night'); await pg.wait_for_timeout(300)
        t=await pg.evaluate("document.getElementById('srchres').textContent"); ok('search finds date night article','planned in five minutes' in t,t[:80])
        await pg.keyboard.press('Escape')
        # faq taste answer
        t=await pg.evaluate("[...document.querySelectorAll('#faqlist details')].find(d=>/taste/.test(d.textContent)).textContent"); ok('taste answer updated','note of honey flavor' in t)
        # regression: price toggle, bag, quiz, faq search
        await pg.click('#t-one'); p1=await pg.evaluate("document.querySelector('#shop [data-sub]').textContent"); ok('price toggle',('44' in p1),p1)
        await pg.click('#t-sub')
        await pg.evaluate("document.querySelector('#shop [data-add=\"two\"]').click()"); await pg.wait_for_timeout(400)
        t=await pg.evaluate("document.getElementById('bagfoot').textContent"); ok('bag set price','$64' in t,t[-60:])
        await pg.click('#bagx')
        await pg.fill('#faqq','vegan'); await pg.wait_for_timeout(200)
        n=await pg.evaluate("[...document.querySelectorAll('#faqlist details')].filter(d=>d.getBoundingClientRect().height>0).length"); ok('faq search filters',0<n<12,str(n))
        ok('home desktop: no script errors',not errs,str(errs[:3])); errs.clear()
        await pg.goto(B+'quiz/'); await pg.wait_for_timeout(400)
        for sel in ['[data-v="me"]','[data-v="her"]','[data-v="desire"]','[data-v="none"]']:
            await pg.click('#qbody '+sel); await pg.wait_for_timeout(150)
        await pg.click('#qnext'); await pg.wait_for_timeout(150); await pg.click('#qbody [data-v="sub"]'); await pg.wait_for_timeout(300)
        t=await pg.evaluate("document.getElementById('qbody').textContent"); ok('quiz reaches a result','Saffra for her' in t and '$36' in t,t[:80])
        # articles
        for a in ('read-mismatch','read-datenight'):
            await pg.goto(B+a+'/'); await pg.wait_for_timeout(400)
            k=await pg.evaluate("document.querySelector('[data-keep=\"%s\"]').children.length"%a); ok(a+' keep reading has 2',k==2,str(k))
            t=await pg.title(); ok(a+' title',t.endswith('| Saffra Journal'),t)
            c=await pg.evaluate("document.querySelector('link[rel=canonical]').href"); ok(a+' canonical',c.endswith('/'+a+'/'),c)
            links=await pg.evaluate("[...document.querySelectorAll('#v-%s .article a')].map(x=>x.getAttribute('href'))"%a); ok(a+' links are real pages',all(l.startswith('../') for l in links),str(links))
        await pg.goto(B+'play/'); await pg.wait_for_timeout(400)
        t1=await pg.evaluate("document.querySelector('#v-play .deckcard').textContent"); await pg.evaluate("[...document.querySelectorAll('#v-play button')].find(b=>/Next card/.test(b.textContent)).click()"); await pg.wait_for_timeout(200)
        t2=await pg.evaluate("document.querySelector('#v-play .deckcard').textContent"); ok('play: next card',t1!=t2)
        await pg.goto(B+'app/'); await pg.wait_for_timeout(500)
        ok('app page renders',await pg.evaluate("document.querySelector('#v-app').getBoundingClientRect().height>500"))
        ok('other pages: no script errors',not errs,str(errs[:3]))
        # sitemap has new pages
        import urllib.request
        sm=urllib.request.urlopen(B+'sitemap.xml').read().decode(); ok('sitemap lists new articles','read-mismatch/' in sm and 'read-datenight/' in sm)
        await ctx.close(); await b.close()
    bad=[r for r in res if not r[1]]
    for n,c,e in res: print(('PASS ' if c else 'FAIL ')+n+(('  -> '+e) if (not c and e) else ''))
    print(len(res)-len(bad),'of',len(res),'passed')
asyncio.run(main())
