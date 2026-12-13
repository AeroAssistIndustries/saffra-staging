"""Feature tests for the functions round: quiz, bag, waitlist carry, search, app backup, games."""
import asyncio, json, os, sys, tempfile
from playwright.async_api import async_playwright

B = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8765/'
SHOTS = os.environ.get('SHOTS')
res = []


def ok(name, cond, extra=''):
    res.append((name, bool(cond), str(extra)))


async def quiz(pg, picks, plan='sub'):
    await pg.goto(B + 'quiz/'); await pg.wait_for_timeout(350)
    if await pg.evaluate("!!document.getElementById('qagain')"):
        await pg.click('#qagain'); await pg.wait_for_timeout(120)
    for sel in picks:
        if sel == 'NEXT':
            await pg.click('#qnext')
        else:
            await pg.click('#qbody [data-v="%s"]' % sel)
        await pg.wait_for_timeout(110)
    await pg.click('#qbody [data-v="%s"]' % plan); await pg.wait_for_timeout(300)
    return await pg.evaluate("document.getElementById('qbody').innerText")


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, accept_downloads=True)
        pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'Failed to load resource' not in m.text else None)

        # ---------------- quiz
        await pg.goto(B + 'quiz/'); await pg.wait_for_timeout(350)
        ok('quiz shows the step', 'STEP 1 OF 5' in (await pg.evaluate("document.getElementById('qbody').innerText")).upper())
        t = await quiz(pg, ['me', 'her', 'desire', 'none', 'NEXT'], 'one')
        ok('quiz: one-time result', '$44 one-time' in t and 'Add to bag' in t, t[:120])
        ok('quiz: plan sets the price mode', await pg.evaluate("document.getElementById('t-one').getAttribute('aria-pressed')") == 'true')
        ok('quiz: plan is remembered', await pg.evaluate("localStorage.getItem('saffra-mode')") == 'one')
        await pg.click('#qbody [data-add]'); await pg.wait_for_timeout(350)
        f = await pg.evaluate("document.getElementById('bagfoot').innerText")
        ok('quiz -> bag uses the same plan', '$44' in f and 'a month' not in f.split('Total')[-1], f[-90:])
        if SHOTS: await pg.screenshot(path=SHOTS + '/bag-one.jpg', type='jpeg', quality=75)
        await pg.click('#bagx')
        # remembered on return
        await pg.goto(B + 'quiz/'); await pg.wait_for_timeout(350)
        t = await pg.evaluate("document.getElementById('qbody').innerText")
        ok('quiz: result is remembered', 'Saffra for her' in t and 'YOUR MATCH' in t.upper(), t[:80])
        await pg.click('#qback'); await pg.wait_for_timeout(150)
        ok('quiz: back from a remembered result', 'How would you like it' in await pg.evaluate("document.getElementById('qbody').innerText"))
        # mode not forced back on reload after the user changes it elsewhere
        await pg.evaluate("localStorage.setItem('saffra-mode','sub')")
        await pg.goto(B + 'quiz/'); await pg.wait_for_timeout(350)
        ok('quiz: a remembered result does not override the price mode', await pg.evaluate("document.getElementById('t-sub').getAttribute('aria-pressed')") == 'true')
        # safety
        t = await quiz(pg, ['me', 'her', 'desire', 'preg', 'NEXT'])
        ok('quiz: pregnant -> no jar offered', 'not the right fit' in t and 'Add to bag' not in t and 'pregnant' in t, t[:160])
        if SHOTS: await pg.screenshot(path=SHOTS + '/quiz-stop.jpg', type='jpeg', quality=75, full_page=True)
        t = await quiz(pg, ['both', 'herhim', 'time', 'legume', 'NEXT'])
        ok('quiz: allergy -> no jar offered, other partner pointed to single jars', 'Add to bag' not in t and 'legume' in t and 'only one of you' in t, t[:200])
        t = await quiz(pg, ['me', 'him', 'energy', 'meds', 'NEXT'])
        ok('quiz: medication -> jar offered with the check-first note', 'Add to bag' in t and 'Check first' in t, t[:160])
        # two for her gets the pair price in the bag
        await pg.evaluate("localStorage.removeItem('saffra-bag')")
        t = await quiz(pg, ['both', 'herher', 'desire', 'none', 'NEXT'])
        ok('quiz: two for her is $64 a month', '$64 a month' in t, t[:120])
        if SHOTS: await pg.screenshot(path=SHOTS + '/quiz-result.jpg', type='jpeg', quality=75, full_page=True)
        await pg.click('#qbody [data-add]'); await pg.wait_for_timeout(350)
        bag = json.loads(await pg.evaluate("localStorage.getItem('saffra-bag')"))
        f = await pg.evaluate("document.getElementById('bagfoot').innerText")
        ok('quiz -> bag adds two for her', bag == {'her': 2, 'him': 0}, bag)
        ok('bag: any two jars get the pair price', '$64 a month' in f and 'You save $8' in f, f[-140:])
        it = await pg.evaluate("document.getElementById('bagitems').innerText")
        ok('bag: line shows the line total', '$72' in it, it[:120])
        if SHOTS: await pg.screenshot(path=SHOTS + '/bag-pair.jpg', type='jpeg', quality=75)
        await pg.click('#bagfoot [data-setmode="one"]'); await pg.wait_for_timeout(200)
        ok('quiz: result price follows the monthly / one-time switch', '$78 one-time' in await pg.evaluate("document.querySelector('#qbody .result').innerText"))
        await pg.click('#bagfoot [data-setmode="sub"]'); await pg.wait_for_timeout(200)
        ok('quiz: result price switches back', '$64 a month' in await pg.evaluate("document.querySelector('#qbody .result').innerText"))

        # ---------------- bag
        await pg.click('#bagfoot [data-setmode="one"]'); await pg.wait_for_timeout(200)
        f = await pg.evaluate("document.getElementById('bagfoot').innerText")
        ok('bag: switch to one-time inside the bag', '$78' in f and await pg.evaluate("document.querySelector('#bagfoot [data-setmode=one]').getAttribute('aria-pressed')") == 'true', f[-90:])
        await pg.click('#bagfoot [data-setmode="sub"]'); await pg.wait_for_timeout(200)
        await pg.click('#bagitems [data-q="her"][data-d="-1"]'); await pg.wait_for_timeout(200)
        it = await pg.evaluate("document.getElementById('bagitems').innerText")
        ok('bag: one jar shows the any-two nudge', 'Any two jars are $64 a month instead of $72' in it, it[-160:])
        ok('bag: focus stays on the minus button', await pg.evaluate("document.activeElement.getAttribute('data-d')") == '-1')
        await pg.click('#bagitems .nudge [data-add="him"]'); await pg.wait_for_timeout(200)
        ok('bag: nudge adds the other jar', json.loads(await pg.evaluate("localStorage.getItem('saffra-bag')")) == {'her': 1, 'him': 1})
        await pg.click('#bagitems .rm[data-q="him"]'); await pg.wait_for_timeout(200)
        ok('bag: remove', json.loads(await pg.evaluate("localStorage.getItem('saffra-bag')")) == {'her': 1, 'him': 0})
        for _ in range(10):
            await pg.click('#bagitems [data-q="her"][data-d="1"]', force=True) if not await pg.evaluate("document.querySelector('#bagitems [data-q=her][data-d=\"1\"]').disabled") else None
        ok('bag: stops at nine', json.loads(await pg.evaluate("localStorage.getItem('saffra-bag')"))['her'] == 9 and await pg.evaluate("document.querySelector('#bagitems [data-q=her][data-d=\"1\"]').disabled"))
        f = await pg.evaluate("document.getElementById('bagfoot').innerText")
        ok('bag: nine jars = four pairs and one', '$292 a month' in f, f[-90:])   # 4*64 + 36
        await pg.click('#bagitems .rm[data-q="her"]'); await pg.wait_for_timeout(200)
        ok('bag: empty state offers the set', await pg.evaluate("!!document.querySelector('#bagitems .empty [data-add=two]')"))
        await pg.click('#bagitems .empty [data-add="two"]'); await pg.wait_for_timeout(200)

        # ---------------- reserve -> waitlist
        await pg.click('#bagreserve'); await pg.wait_for_timeout(900)
        w = await pg.evaluate("({hidden:document.getElementById('waitbag').hidden,text:document.getElementById('waitbag').innerText,field:document.getElementById('bagnote').value,int:document.getElementById('interest').value,view:document.body.getAttribute('data-view'),top:Math.round(document.getElementById('waitlist').getBoundingClientRect().top)})")
        ok('reserve: bag shows above the waitlist form', (not w['hidden']) and '1 x Saffra for her, 1 x Saffra for him, $64 a month' in w['text'], w)
        ok('reserve: bag is carried in the form', w['field'] == '1 x Saffra for her, 1 x Saffra for him, $64 a month' and w['int'] == 'two', w)
        ok('reserve: lands on the waitlist', w['view'] == 'home' and -50 < w['top'] < 500, w)
        if SHOTS: await pg.screenshot(path=SHOTS + '/waitbag.jpg', type='jpeg', quality=75)
        await pg.click('#waitbagedit'); await pg.wait_for_timeout(300)
        ok('reserve: Change reopens the bag', await pg.evaluate("document.body.classList.contains('bagopen')"))
        await pg.click('#bagitems .rm[data-q="him"]'); await pg.wait_for_timeout(200); await pg.click('#bagx')
        ok('reserve: summary follows the bag', '1 x Saffra for her, $36 a month' == await pg.evaluate("document.getElementById('bagnote').value"))
        ok('phone: no script errors', not errs, errs[:3]); errs.clear()
        await ctx.close()

        # ---------------- search (desktop)
        ctx = await b.new_context(viewport={'width': 1280, 'height': 800}, accept_downloads=True)
        pg = await ctx.new_page()
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
        await pg.goto(B); await pg.wait_for_timeout(400)

        async def search(q):
            if not await pg.evaluate("document.body.classList.contains('searching')"):
                await pg.click('#srchbtn')
            await pg.fill('#srchq', q); await pg.wait_for_timeout(120)
            return await pg.evaluate("[...document.querySelectorAll('#srchres li a')].map(a=>a.querySelector('small').textContent+': '+a.querySelector('b').textContent)")
        want = {'refund': 'Shipping, returns', 'accessibility': 'Accessibility', 'tracker': '30-day ritual tracker', 'podcast': 'The Journal', 'privacy lock': 'Privacy lock',
                'brand': 'Brand kit', 'spinner': 'Date night spinner', 'zinc': 'Saffra for him', 'money back': 'Shipping, returns', 'backup': 'Back up or restore', 'returns': 'Shipping, returns',
                'gummies': '', 'date night': 'Date night', 'influencer': 'Creators', 'truth or dare': 'Trivia and truth or dare', 'lab': 'lab tested', 'ship': 'Shipping', 'theanine': 'L-theanine', '$64': 'Saffra for Two', 'cancel': 'cancel'}
        for q, expect in want.items():
            r = await search(q)
            ok('search "%s"' % q, len(r) > 0 and (not expect or any(expect in x for x in r[:3])), r[:3])
        r = await search('xyzzy')
        ok('search: nothing found offers Ask us', len(r) == 1 and 'Ask us' in r[0] and 'Nothing found for "xyzzy"' in await pg.evaluate("document.getElementById('srchhint').textContent"), r)
        await pg.fill('#srchq', 'do you ship to canada'); await pg.wait_for_timeout(120)
        await pg.click('#srchres a[data-ask]'); await pg.wait_for_load_state('load'); await pg.wait_for_timeout(500)
        ok('search: nothing found carries the words to the Ask us form', pg.url.endswith('/ask/') and await pg.evaluate("document.getElementById('askq').value") == 'do you ship to canada', pg.url)
        await pg.goto(B); await pg.wait_for_timeout(300)
        r = await search('fenugreek')
        await pg.keyboard.press('Shift+Tab')
        ok('search: Tab stays inside the search panel', await pg.evaluate("!!document.activeElement.closest('#srchres')"))
        await pg.keyboard.press('Tab')
        ok('search: Tab wraps back to the box', await pg.evaluate("document.activeElement.id") == 'srchq')
        ok('search: highlights the match', await pg.evaluate("document.querySelectorAll('#srchres mark').length") > 0)
        if SHOTS: await pg.screenshot(path=SHOTS + '/search.jpg', type='jpeg', quality=75)
        await pg.keyboard.press('ArrowDown'); await pg.keyboard.press('ArrowDown')
        ok('search: arrow keys move through results', await pg.evaluate("[...document.querySelectorAll('#srchres a')].indexOf(document.activeElement)") == 1)
        await pg.keyboard.press('ArrowUp'); await pg.keyboard.press('ArrowUp')
        ok('search: arrow up returns to the box', await pg.evaluate("document.activeElement.id") == 'srchq')
        # section result on another page lands on the heading
        r = await search('phones in another')
        ok('search finds a section inside an article', any('Phones in another room' in x for x in r), r[:3])
        await pg.keyboard.press('Enter'); await pg.wait_for_load_state('load'); await pg.wait_for_timeout(700)
        st = await pg.evaluate("(()=>{const h=[...document.querySelectorAll('#v-read-datenight h2')].find(x=>/Phones in another room/.test(x.textContent));const r=h.getBoundingClientRect();return {url:location.pathname,top:Math.round(r.top),vh:innerHeight}})()")
        ok('search: Enter opens the first result at the right heading', st['url'].endswith('/read-datenight/') and 100 < st['top'] < st['vh'] - 100, st)
        # game result opens the right tab
        await search('spinner'); await pg.click('#srchres a[data-act="g:spin"]'); await pg.wait_for_load_state('load'); await pg.wait_for_timeout(600)
        ok('search: game result opens that game', pg.url.endswith('/play/') and await pg.evaluate("!document.getElementById('game-spin').hidden && document.getElementById('game-deck').hidden"), pg.url)
        await search('privacy lock'); await pg.click('#srchres a[data-act="ap:me"]'); await pg.wait_for_load_state('load'); await pg.wait_for_timeout(600)
        ok('search: app result opens that tab', pg.url.endswith('/app/') and await pg.evaluate("!document.getElementById('ap-me').hidden"), pg.url)
        # question on the Ask page opens
        await pg.goto(B); await pg.wait_for_timeout(300)
        r = await search('multivitamin');
        ok('search finds a question from a product page', any('multivitamin' in x for x in r), r[:3])
        await pg.click('#srchres a[data-sec]'); await pg.wait_for_load_state('load'); await pg.wait_for_timeout(700)
        ok('search: a question on another page arrives open and in view', await pg.evaluate("[...document.querySelectorAll('main details')].some(d=>{const r=d.getBoundingClientRect();return d.open&&/multivitamin/.test(d.textContent)&&r.top>60&&r.top<innerHeight-80})"), pg.url)
        # same-page section (home)
        await pg.goto(B); await pg.wait_for_timeout(300)
        r = await search('discreet')
        await pg.evaluate("document.documentElement.style.scrollBehavior='auto'")
        ok('search "discreet"', len(r) > 0, r[:3])
        # FAQ answer still opens
        r = await search('vegan'); await pg.click('#srchres a[data-faq]'); await pg.wait_for_timeout(900)
        ok('search: home answer opens', await pg.evaluate("[...document.querySelectorAll('#faqlist details')].some(d=>d.open&&/vegan/i.test(d.textContent))"))
        ok('search: no script errors', not errs, errs[:3]); errs.clear()

        # ---------------- app: backup and restore
        await pg.goto(B + 'app/'); await pg.wait_for_timeout(500)
        await pg.click('[data-flag="am"]'); await pg.click('[data-scale="mood"] [data-n="4"]'); await pg.fill('#ap-notes', 'A good day <b>'); await pg.click('#ap-save'); await pg.wait_for_timeout(150)
        await pg.click('[data-ap="me"]'); await pg.fill('#pf-me', 'Sam'); await pg.fill('#pf-partner', 'Alex'); await pg.click('#pf-save')
        async with pg.expect_download() as d:
            await pg.click('#ap-export')
        path = os.path.join(tempfile.mkdtemp(), 'saffra-together.json'); await (await d.value).save_as(path)
        data = json.load(open(path)); day = list(data['log'].keys())[0]
        ok('app: download holds the check-in', data['profile'].get('me') == 'Sam' and data['log'][day]['mood'] == 4, data['profile'])
        # wipe, then restore
        await pg.click('#ap-wipe'); await pg.click('#ap-wipe'); await pg.wait_for_timeout(150)
        ok('app: delete everything', await pg.evaluate("localStorage.getItem('saffra-log')") is None)
        # tampered backup: extra keys, script in a note, oversized values, bad dates
        data['log']['not-a-date'] = {'am': True}; data['log'][day]['evil'] = '<img src=x onerror=alert(1)>'; data['log'][day]['mood'] = 99
        data['log']['2026-01-05'] = {'pm': 1, 'close': 3, 'note': 'x' * 900}; data['profile']['__proto__x'] = 'y'; data['profile']['me'] = 'S' * 80; data['ideas'] = ['An idea', 5, 'y' * 400]
        json.dump(data, open(path, 'w'))
        await pg.set_input_files('#ap-file', path); await pg.wait_for_timeout(300)
        m = await pg.evaluate("document.getElementById('ap-wiped').textContent")
        ok('app: restore reads the file and asks first', 'Found 2 days' in m and 'Tap again' in await pg.evaluate("document.getElementById('ap-import').textContent"), m)
        ok('app: nothing written before the second tap', await pg.evaluate("localStorage.getItem('saffra-log')") is None)
        await pg.click('#ap-import'); await pg.wait_for_timeout(200)
        log = json.loads(await pg.evaluate("localStorage.getItem('saffra-log')")); prof = json.loads(await pg.evaluate("localStorage.getItem('saffra-profile')")); ideas = json.loads(await pg.evaluate("localStorage.getItem('saffra-favs')"))
        ok('app: restore keeps only clean entries', set(log.keys()) == {day, '2026-01-05'} and 'evil' not in log[day] and log[day]['mood'] == 0 and len(log['2026-01-05']['note']) == 500 and log[day]['note'] == 'A good day <b>', log[day])
        ok('app: restore tidies the profile and ideas', len(prof['me']) == 24 and prof['partner'] == 'Alex' and '__proto__x' not in prof and ideas == ['An idea'], prof)
        ok('app: restore reports back', 'Restored 2 days' in await pg.evaluate("document.getElementById('ap-wiped').textContent"))
        await pg.click('[data-ap="history"]'); await pg.wait_for_timeout(200)
        ok('app: restored note shows as text, not markup', await pg.evaluate("document.querySelectorAll('#ap-noteslist b, #ap-noteslist img').length") == 0 and 'A good day <b>' in await pg.evaluate("document.getElementById('ap-noteslist').innerText"))
        # not a backup
        bad = os.path.join(tempfile.mkdtemp(), 'x.json'); open(bad, 'w').write('{"hello":1}')
        await pg.click('[data-ap="me"]'); await pg.set_input_files('#ap-file', bad); await pg.wait_for_timeout(250)
        ok('app: refuses a file that is not a backup', 'not a Saffra backup' in await pg.evaluate("document.getElementById('ap-wiped').textContent"))
        open(bad, 'w').write('not json at all'); await pg.set_input_files('#ap-file', bad); await pg.wait_for_timeout(250)
        ok('app: refuses a broken file', 'not a Saffra backup' in await pg.evaluate("document.getElementById('ap-wiped').textContent"))
        ok('app: no script errors', not errs, errs[:3]); errs.clear()

        # ---------------- games
        await pg.goto(B + 'play/'); await pg.wait_for_timeout(400)
        ok('games: deck has 15 cards a level', 'of 15' in await pg.evaluate("document.getElementById('deckn').textContent"))
        seen = set()
        for _ in range(15):
            seen.add(await pg.evaluate("document.getElementById('deckq').textContent")); await pg.click('#decknext')
        ok('games: a full pass shows every card once', len(seen) == 15, len(seen))
        await pg.click('#g-know'); qs = set()
        for _ in range(8):
            qs.add(await pg.evaluate("document.getElementById('kq').textContent")); await pg.click('#kyes')
        ok('games: Know me plays 8 different rounds and ends', len(qs) == 8 and 'Final score' in await pg.evaluate("document.getElementById('kturn').textContent"), len(qs))
        await pg.click('#g-tot'); ts = set()
        for _ in range(10):
            ts.add(await pg.evaluate("document.getElementById('totq').textContent")); await pg.click('#totsame')
        ok('games: This or that plays 10 different rounds and ends', len(ts) == 10 and '10 of 10 matched' in await pg.evaluate("document.getElementById('totq').textContent"), len(ts))
        await pg.click('#g-spin'); ok('games: plan button waits for a spin', await pg.evaluate("document.getElementById('spinplan').hidden"))
        await pg.click('#spinbtn'); idea = await pg.evaluate("document.getElementById('spinq').textContent")
        await pg.click('#spinplan'); await pg.wait_for_load_state('load'); await pg.wait_for_timeout(600)
        st = await pg.evaluate("({url:location.pathname,ideas:!document.getElementById('ap-ideas').hidden,what:document.getElementById('dn-what').value,msg:document.getElementById('dn-msg').textContent})")
        ok('games: spinner idea lands in the app planner', st['url'].endswith('/app/') and st['ideas'] and st['what'] == idea[:120] and 'Pick a day' in st['msg'], st)
        await pg.fill('#dn-when', '2030-01-15'); await pg.click('#dn-save'); await pg.click('[data-ap="today"]'); await pg.wait_for_timeout(200)
        ok('games: planned date counts down on Today', await pg.evaluate("!document.getElementById('ap-datecard').hidden && document.getElementById('ap-datewhat').textContent") == idea[:120])
        await pg.reload(); await pg.wait_for_timeout(400)
        ok('games: the idea is used once, not on every visit', await pg.evaluate("!document.getElementById('ap-today').hidden"))
        ok('games: no script errors', not errs, errs[:3])
        await ctx.close(); await b.close()
    bad = [r for r in res if not r[1]]
    for n, c, e in res:
        if not c or '-v' in sys.argv: print(('PASS ' if c else 'FAIL ') + n + (('  -> ' + e) if not c else ''))
    print(len(res) - len(bad), 'of', len(res), 'passed')


asyncio.run(main())
