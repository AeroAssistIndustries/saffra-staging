"""End-to-end test of the real form handler (PHP) with the connected build.

Start it first, from the repo folder:
    mkdir -p /tmp/saffra-live/src /tmp/saffra-live/public
    cp src/index.html 404.html sw.js manifest.webmanifest /tmp/saffra-live/src/ && cp -r img fonts /tmp/saffra-live/src/
    SAFFRA_SRC=/tmp/saffra-live/src python3 tools/build_pages.py https://staging.example/ /tmp/saffra-live/public api
    php -S 127.0.0.1:8770 -t /tmp/saffra-live/public
Submissions land in /tmp/saffra-live/saffra-data/*.csv. Delete that folder between runs: the handler
limits each visitor to 6 sends per 10 minutes.
"""
import asyncio, csv, glob, os
from playwright.async_api import async_playwright
B='http://127.0.0.1:8770/'; STORE='/tmp/saffra-live/saffra-data'
res=[]
def ok(n,c,e=''): res.append((n,bool(c),str(e)))
def rows(kind):
    p=f'{STORE}/{kind}.csv'
    return list(csv.reader(open(p,encoding='utf-8'))) if os.path.exists(p) else []
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx=await b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True); pg=await ctx.new_page(); errs=[]
        pg.on('pageerror',lambda e: errs.append(str(e)))
        # 1. waitlist with a reserved bag
        await pg.goto(B+'her/'); await pg.wait_for_timeout(400)
        await pg.evaluate("document.querySelector('#v-her [data-add]').click()"); await pg.wait_for_timeout(300)
        await pg.click('#bagitems .nudge [data-add="him"]'); await pg.wait_for_timeout(200)
        await pg.click('#bagreserve'); await pg.wait_for_timeout(700)
        await pg.fill('#email','not-an-email'); await pg.click('#waitform button[type=submit]'); await pg.wait_for_timeout(200)
        ok('waitlist: bad email is stopped before sending','valid email' in await pg.evaluate("document.getElementById('waitmsg').textContent") and not rows('waitlist'))
        await pg.fill('#email','pat@example.com'); await pg.click('#waitform button[type=submit]'); await pg.wait_for_timeout(900)
        m=await pg.evaluate("document.getElementById('waitmsg').textContent")
        ok('waitlist: joins and confirms the bag','on the list' in m and 'noted your bag' in m,m)
        r=rows('waitlist'); row=r[-1] if r else []
        ok('waitlist: saved with email, interest and bag',len(r)==1 and row[2]=='pat@example.com' and any(c=='interest: two' for c in row) and any(c=='bagnote: 1 x Saffra for her, 1 x Saffra for him, $64 a month' for c in row),row)
        ok('waitlist: honeypot field is not stored',not any(c.startswith('website') for c in row),row)
        ok('waitlist: shows what to do next',await pg.evaluate("!document.getElementById('waitnext').hidden"))
        ok('waitlist: form is cleared but the reserved bag line is kept in step',await pg.evaluate("document.getElementById('email').value")=='' and await pg.evaluate("document.getElementById('bagnote').value")=='1 x Saffra for her, 1 x Saffra for him, $64 a month')
        # 2. ask
        await pg.goto(B+'ask/'); await pg.wait_for_timeout(400)
        await pg.click('#askform button[type=submit]'); await pg.wait_for_timeout(200)
        ok('ask: empty question is stopped','Type a question' in await pg.evaluate("document.getElementById('askmsg').textContent"))
        await pg.fill('#askq','Can I take it with coffee? =cmd()'); await pg.click('#askform button[type=submit]'); await pg.wait_for_timeout(900)
        ok('ask: sends','with the team' in await pg.evaluate("document.getElementById('askmsg').textContent"),await pg.evaluate("document.getElementById('askmsg').textContent"))
        r=rows('ask'); ok('ask: saved',len(r)==1 and any('Can I take it with coffee' in c for c in r[-1]),r[-1] if r else '')
        # 3. creators
        await pg.goto(B+'creators/'); await pg.wait_for_timeout(400)
        await pg.fill('#cname','Jo'); await pg.fill('#chandle','@jo'); await pg.click('#creatorform button[type=submit]'); await pg.wait_for_timeout(900)
        ok('creators: sends','Thank you' in await pg.evaluate("document.getElementById('creatormsg').textContent"),await pg.evaluate("document.getElementById('creatormsg').textContent"))
        r=rows('creator'); ok('creators: saved',len(r)==1 and any(c=='cname: Jo' for c in r[-1]),r[-1] if r else '')
        # 4. waitlist without a bag, from the home page
        ctx2=await b.new_context(viewport={'width':1280,'height':800}); p2=await ctx2.new_page()
        await p2.goto(B+'#waitlist'); await p2.wait_for_timeout(500)
        await p2.select_option('#interest','unsure'); await p2.fill('#email','sam@example.com'); await p2.click('#waitform button[type=submit]'); await p2.wait_for_timeout(900)
        m=await p2.evaluate("document.getElementById('waitmsg').textContent"); r=rows('waitlist')
        ok('waitlist without a bag',('on the list' in m) and ('noted your bag' not in m) and len(r)==2 and any(c=='interest: unsure' for c in r[-1]) and any(c=='bagnote: ' for c in r[-1]),r[-1] if r else m)
        # 5. a bot that fills the hidden field is accepted but not stored
        import urllib.request, urllib.parse, json
        def post(d):
            try:
                q=urllib.request.Request(B+'api/submit.php',data=urllib.parse.urlencode(d).encode(),method='POST'); return json.loads(urllib.request.urlopen(q).read())
            except urllib.error.HTTPError as e: return json.loads(e.read())
        j=post({'kind':'waitlist','email':'bot@example.com','website':'http://spam'}); ok('bots: hidden field filled -> not stored',j.get('ok') and len(rows('waitlist'))==2,j)
        j=post({'kind':'waitlist','email':'nope'}); ok('server also rejects a bad email',not j.get('ok') and len(rows('waitlist'))==2,j)
        j=post({'kind':'other','email':'a@b.co'}); ok('server rejects an unknown form',not j.get('ok'),j)
        # rate limit: 6 per 10 minutes per visitor (4 real ones + 2 above counted; keep posting until refused)
        n=0; last={}
        for i in range(8):
            last=post({'kind':'ask','askq':'ping %d'%i}); n+=1
            if not last.get('ok'): break
        ok('rate limit stops a flood','Too many' in last.get('message',''),(n,last))
        ok('no script errors',not errs,errs[:3])
        await b.close()
    bad=[r for r in res if not r[1]]
    for n,c,e in res:
        if not c: print('FAIL '+n+'  -> '+e)
    print(len(res)-len(bad),'of',len(res),'passed')
    print('stored files:',sorted(os.path.basename(f) for f in glob.glob(STORE+'/*.csv')))
asyncio.run(main())
