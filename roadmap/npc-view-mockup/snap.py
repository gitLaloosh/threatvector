"""The NPC view mockup: checks + pictures at 1440 and 390 px, under the page's own CSP where noted (ESI from CCP's data, tools/page_checks/esi_from_sde.py).
    REPO=<repo> PYFA_SRC=<Pyfa> python3 -I snap.py npc_view_mockup.html shots"""
import sys, os, json, re
REPO = os.environ['REPO']; sys.path.insert(0, os.path.join(REPO, 'tools', 'page_checks'))
from esi_from_sde import route_all
from playwright.sync_api import sync_playwright
import pyfa_sde as S
M, OUT = os.path.abspath(sys.argv[1]), sys.argv[2]; os.makedirs(OUT, exist_ok=True); fails = []
def ok(c, msg):
    print(('ok   ' if c else 'FAIL ') + msg)
    if not c: fails.append(msg)
READ = "async id => { const t = await getType(id), g = await getGroup(t.group_id), m = (t.dogma_attributes || []).find(x => x.attribute_id === 507); return npcRead(t, g, m && m.value > 0 ? await getType(m.value) : null); }"
SHOW = {'seraphim': 24130, 'damavik': 48086, 'drifter': 34495, 'tower': 30460, 'guardian': 30199, 'savage': 10027, 'concord': 3863}
with sync_playwright() as pw:
    br = pw.chromium.launch()
    c = br.new_context(viewport={'width': 1440, 'height': 900}); pg = c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if 'Content Security' in m.text else None)
    route_all(pg); pg.goto('file://' + M); pg.wait_for_timeout(1500)
    ok(not errs, f'the mockup runs under its own CSP: {errs[:2]}'); c.close()
    for W, H in ((1440, 900), (1024, 768), (390, 844)):
        t = str(W); c = br.new_context(viewport={'width': W, 'height': H}, bypass_csp=True, is_mobile=W < 700, has_touch=W < 700); pg = c.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); route_all(pg); pg.goto('file://' + M); pg.wait_for_timeout(900)
        pg.evaluate("() => switchTab('wh')"); pg.wait_for_timeout(500); pg.click('[data-wh-pop="sites"]'); pg.wait_for_timeout(300)
        pg.click('[data-wh-cs-cls="c5"]'); pg.click('[data-wh-cs-site="Core Garrison"]'); pg.click('[data-wh-cs-view="trig"]'); pg.wait_for_timeout(300)
        pg.wait_for_function("() => !whCs.fitBusy", timeout=120000)
        n = pg.locator('.wh-cs-ol button[data-npc]').count(); ok(n == pg.locator('.wh-cs-ol li').count() and n > 3, f'{t}: every wave row names a button ({n})')
        pg.evaluate("() => { const p = document.querySelector('.wh-pop[data-pop=sites]'); if(innerWidth < 700) p.scrollTop = 260; }"); pg.screenshot(path=f'{OUT}/{t}_1_waves.png')
        b = pg.locator('.wh-cs-ol button[data-npc="30196"], .wh-cs-ol button[data-npc]').first; nm = b.inner_text(); b.click(); pg.wait_for_selector('.npc-v .firepower-strip, .npc-v .cc-closed'); pg.wait_for_timeout(200)
        ok(nm in pg.inner_text('.npc-h') and pg.is_visible('.wh-pop[data-pop="sites"]'), f'{t}: {nm} opens over the guide, which stays')
        pg.screenshot(path=f'{OUT}/{t}_2_open.png')
        bx = pg.evaluate("() => { const r = document.querySelector('.npc-v').getBoundingClientRect(); return [r.left, r.right, r.top, r.bottom, innerWidth, innerHeight, document.querySelector('.npc-v').scrollWidth - document.querySelector('.npc-v').clientWidth, document.documentElement.scrollWidth - innerWidth]; }")
        ok(bx[0] >= 0 and bx[1] <= bx[4] and bx[2] >= 0 and bx[3] <= bx[5] and bx[6] <= 0 and bx[7] <= 0, f'{t}: inside the window, no sideways scroll {bx}')
        pg.click('.npc-h summary.info-btn'); pg.wait_for_timeout(150); pg.screenshot(path=f'{OUT}/{t}_3_info.png'); pg.keyboard.press('Escape'); ok(pg.is_visible('.npc-v') and not pg.is_visible('.npc-v .info-body'), f'{t}: Escape shuts the info panel first')
        pg.keyboard.press('Escape'); ok(not pg.is_visible('.npc-v') and pg.is_visible('.wh-pop[data-pop="sites"]') and pg.evaluate("() => document.activeElement.dataset.npc") is not None, f'{t}: Escape closes it, the guide stays, focus back on the name')
        b.click(); pg.wait_for_timeout(300); pg.locator('.wh-cs-h').first.dispatch_event('pointerdown') ; ok(not pg.is_visible('.npc-v') and pg.is_visible('.wh-pop[data-pop="sites"]'), f'{t}: a press on the guide closes it, the guide stays')
        if W < 700:
            b.click(); pg.wait_for_timeout(300)
            sm = pg.evaluate("() => [...document.querySelectorAll('.npc-v button, .wh-cs-ol button')].filter(b => b.offsetParent && b.getBoundingClientRect().height < 44).map(b => b.className + ':' + b.textContent.trim().slice(0, 20) + ':' + Math.round(b.getBoundingClientRect().height))"); print('     under 44 px:', sm)
            for k in pg.locator('.npc-v .cc-closed .cc-toggle').all_inner_texts(): print('     closed:', k)
            while pg.locator('.npc-v .cc-closed .cc-toggle').count(): pg.locator('.npc-v .cc-closed .cc-toggle').first.click()
            pg.evaluate("() => { document.querySelector('.npc-v').style.maxHeight = 'none'; }"); pg.set_viewport_size({'width': W, 'height': 2300}); pg.wait_for_timeout(200); pg.screenshot(path=f'{OUT}/{t}_4_all.png'); pg.set_viewport_size({'width': W, 'height': H})
        if pg.is_visible('.npc-v'): pg.keyboard.press('Escape')
        pg.click('[data-wh-cs-view="site"]'); pg.wait_for_timeout(200); esc = pg.locator('.wh-cs-ul button[data-npc]').count(); ok(esc >= 1, f'{t}: the escalation line links {esc}')
        ok(not errs, f'{t}: page errors {errs[:2]}')
        if W == 1440:
            for nm, i in SHOW.items():
                pg.evaluate('([i, n]) => { const b = document.createElement("button"); b.textContent = n; npcOpen(i, b); }', [i, S.name(str(i))]); pg.wait_for_timeout(350); pg.screenshot(path=f'{OUT}/npc_{nm}.png')
            d = json.load(open(REPO + '/data/wh-sites.json')); bad = []
            for s in d['ships']:
                r = pg.evaluate(f'async id => {{ const N = await ({READ})(id); return [N.dt, N.dps, N.L, N.repA, N.ew.map(x => x.name + (x.chance || ""))] }}', s['id'])
                if [round(x) for x in r[0]] != s['dt'] or abs(round(r[1]) - s['dps']) > 1 or abs(r[3] - s['rep']) > .6 or [round(l[0]) for l in r[2]] != [l[0] for l in s['L']]: bad.append(s['n'])
                e = ' '.join(r[4]); want = [('Stasis web', s['web']), ('Energy neutralizer', s['neut']), ('Remote armor', s['rr']), ('Warp scrambler', s['scr'] == 2), ('Warp disruptor', s['scr'] == 1)]
                bad += [f"{s['n']}: {k}" for k, v in want if bool(v) != (k in e)]
            ok(not bad, f'the 33 Sleepers equal the guide’s data file {bad[:4]}')
            L = [int(x) for x in S.types if S.cat(x) == 11 and S.td.get(x, {}).get('dogmaAttributes')]
            r = pg.evaluate("""async L => { const bad = []; let n = 0, most = 0, mostN = ''; for(const id of L){ const N = await (""" + READ + """)(id); npcV.N = N; npcV.id = id; npcV.f.cardOpen = {}; let h; try{ h = npcHeadHtml() + npcBodyHtml(); }catch(e){ bad.push(id + ' ' + e.message); continue; } n++; if(N.ew.length > most){ most = N.ew.length; mostN = N.n; }
              const d = document.createElement('div'); d.innerHTML = h; d.querySelectorAll('.info-body').forEach(x => x.remove()); if(/NaN|undefined|Infinity|null/.test(d.textContent)) bad.push(id + ' ' + N.n + ' ' + d.textContent.match(/.{0,30}(NaN|undefined|Infinity|null).{0,20}/)[0]); } return [n, bad.length, bad.slice(0, 12), most, mostN]; }""", L)
            e = pg.evaluate("() => { npcV.N = npcRead({type_id: 1, name: 'X'}, null, null); return npcBodyHtml(); }"); ok('no stats' in e and 'resist' not in e, 'a type with no stats says so')
            q = pg.evaluate('async L => { const o = []; for(const id of L){ npcV.N = await ('+READ+')(id); npcV.f.cardOpen = {}; const d = document.createElement("div"); d.innerHTML = npcBodyHtml(); o.push((d.textContent.match(/won’t shoot drones under \\d+ m/) || [""])[0]); } return o; }', [24130, 10027, 30196]); ok(q == ['won’t shoot drones under 100 m', 'won’t shoot drones under 50 m', ''], f'drones it ignores, only where CCP says so {q}')
            z = pg.evaluate("() => { const d = document.createElement('div'), T = 'one on grid brings 6× A <b>, then 4× A <b>, then 2× B.'; d.innerHTML = npcLinkTxt(T, [{n: 'A <b>', id: 1}, {n: 'B', id: 2}, {n: 'A <b>', id: 1}]); return [d.textContent === T, [...d.querySelectorAll('button')].map(b => b.dataset.npc).join()]; }"); ok(z == [True, '1,1,2'], f'a ship named twice in a sentence: two buttons, the text unchanged {z}')
            ok(r[1] == 0, f'every NPC type draws with no NaN, undefined or error: {r}')
        c.close()
    # the other places that name an NPC: Last Kill's attackers (a structure and a player stay text) and D-Scan's Not ships line
    for W in (1440, 390):
        c = br.new_context(viewport={'width': W, 'height': 900}, bypass_csp=True, is_mobile=W < 700, has_touch=W < 700); pg = c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); route_all(pg)
        pg.route(re.compile(r'.*/universe/names/.*'), lambda r: r.fulfill(status=200, content_type='application/json', body=json.dumps([{'id': i, 'name': S.name(str(i)) if str(i) in S.types else f'Pilot {i}', 'category': 'inventory_type' if str(i) in S.types else 'character'} for i in json.loads(r.request.post_data)])))
        pg.goto('file://' + M); pg.wait_for_timeout(900)
        r = pg.evaluate("async () => { const d = document.createElement('div'); await renderOtherAttackers({attackers: [{ship_type_id: 30196, damage_done: 9, final_blow: true}, {ship_type_id: 35832, damage_done: 5}, {character_id: 90000001, ship_type_id: 587, damage_done: 3}]}, 1, d); return [...d.querySelectorAll('.lk-att-ship')].map(x => [x.textContent, !!x.querySelector('button[data-npc]')]); }")
        ok(r == [['Sleepless Sentinel', True], ['Astrahus', False], ['Rifter', False]], f'{W}: Last Kill links the NPC only {r}')
        pg.evaluate("() => { switchTab('dscan'); }"); pg.fill('#dscanInput', '30196\tSleepless Sentinel\tSleepless Sentinel\t24 km\n30196\tSleepless Sentinel\tSleepless Sentinel\t30 km\n587\tX\tRifter\t12 km\n30215\tEmergent Sentinel\tEmergent Sentinel\t9 km\n35832\tHome\tAstrahus\t2 AU'); pg.evaluate('() => runAnalysis()'); pg.wait_for_timeout(2500)
        f = pg.evaluate("() => { const e = [...document.querySelectorAll('.sr-foot > div')].find(x => x.textContent.startsWith('Not ships')); return e ? [e.textContent, [...e.querySelectorAll('button[data-npc]')].map(b => b.textContent)] : null; }"); ok(f and f[1] == ['Sleepless Sentinel', 'Emergent Sentinel'], f'{W}: D-Scan links its NPCs {f}')
        pg.evaluate("() => document.querySelector('.sr-foot button[data-npc]').scrollIntoView({block: 'center'})"); pg.screenshot(path=f'{OUT}/{W}_5_dscan.png'); pg.locator('.sr-foot button[data-npc]').first.click(); pg.wait_for_timeout(400); ok('Sleepless Sentinel' in pg.inner_text('.npc-h'), f'{W}: and it opens'); ok(not errs, f'{W}: page errors {errs[:2]}'); c.close()
    # a failure says so and is tried once
    c = br.new_context(viewport={'width': 1440, 'height': 900}, bypass_csp=True); pg = c.new_page(); route_all(pg); n = [0]
    def dead(route): n[0] += 1; route.fulfill(status=503, body='{}')
    pg.goto('file://' + M); pg.wait_for_timeout(900); pg.route(re.compile(r'https://esi\.evetech\.net/.*types/30196.*'), dead); k = n[0]
    pg.evaluate('() => npcOpen(30196, null)'); pg.wait_for_timeout(2500); ok('(ESI-0' in pg.inner_text('.npc-b'), f'a failed read says so: {pg.inner_text(".npc-b")!r}, {n[0] - k} request(s)'); pg.screenshot(path=f'{OUT}/err.png'); c.close()
    br.close()
print('FAILED:' if fails else 'all passed', *fails, sep='\n  ')
