"""The System Dossier (build queue 112 parts 1 and 2; Project doc roadmap/system-dossier-plan.md, mockup Claude outputs/system_dossier_mockup_3.html).

    PYFA_SRC=/path/to/pyfa python3 -I tools/page_checks/system_dossier_check.py [index.html]   -> 'FAILURES: N' (must be 0)

The owner: "One page, folding sections (Recommended)", "90 days, last kill, party size (Recommended)", "we do want to include deaths to NPCs in this",
"any way to avoid padding kills from inflating numbers?", "need a lazy load in groups for who died", "change the group dossier for corporations to also
show their alliance", "Group and Pilot dossiers (Recommended)", "Intel, by right-click (Recommended)", at the build review "Split in two (Recommended)",
"Wormholes + Pochven (Recommended)". Stand-ins only (sd_standin.js, sd_data.py: the mockup's made-up kills, never the real zKillboard or ESI).
At 1440 and 390 px:
  * ways in: the system box (a J-name in lower case, a zKillboard link; an unknown name and a #system= link to an unknown ID say SYS-03), the
    Wormholes map's menu, the Intel map's menu, a #system= link in a fresh page, a usual system in the Group dossier, a fight row's system (the name,
    not the row), a right-click on a system's name in Intel (and a press and hold on a phone, also when the list is redrawn under the finger);
  * the folds: opening a system folds Here now, Analyze folds History, the plain line when they differ; an Intel Assess's system is only named
    (no zKillboard request until History is opened);
  * the counts: 90 days; the 64 ships left after the structure out of every count (+N empty), counted with the switch; deaths to NPCs counted, 4
    of them without zKillboard's flag (104's rule decides), a fight of them tagged NPC, filtered by To NPCs, listed as Lost to NPCs, outside "Usual
    party"; Read older first shows the older kills already read; a quiet system's words; ⚙ has no System part and its hours move the strip's line;
  * big battles (part 2, plan 3.1, D17, D18, D25): a 3,000-kill battle with no report ready is one summarized fight from at most 11 pages (one
    report asked, not again within the hour), no ISK on it or under What dies, "At least" its pilots; opened: what the summary is and Read all of it,
    which reads the pages skipped; a report that answers reads the battle whole, stepping back 3 hours (two reports here), each kill trimmed as a
    page's; a 200-kill fight in steady traffic is read whole and the read stops where its people stop (page 12 at most); the Group Analyzer the same, its one page of losses "N+ lost";
  * big lists: the battle's columns stay 420 px and load 40 rows as they are scrolled, a redraw keeps the rows and the place; a busy k-space system
    stops at 1,000 "since", Read older reads page 6, EVE's NPC kills in the past hour (none for J-space); Who's here in a 340 px box; an opened
    hull's pilots in a box;
  * the Group Analyzer: a corporation's alliance in its strip, a press opens it, Back returns; one without an alliance has one line; its empty ships;
    a group opens in its own tab while the system stays; Fit and the Fleet tab and back;
  * the empty-ship rule (kmEmpties) case by case, each sign and each "never", wormholes and Pochven yes, k-space no;
  * no sideways scroll, no page errors; mutants (DS_FAST=1 skips them).
"""
import sys, os, re, json, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from playwright.sync_api import sync_playwright
import sd_data

HTML = os.path.abspath(next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(HERE, '..', '..', 'index.html')))
STANDIN = open(os.path.join(HERE, 'sd_standin.js'), encoding='utf-8').read()
fails = 0
def check(ok, msg):
    global fails
    print(('OK   ' if ok else 'FAIL ') + msg); fails += not ok

def page(b, html, w, hash_=''):
    D = sd_data.data(open(html, encoding='utf-8').read())
    c = b.new_context(bypass_csp=True, viewport={'width': w, 'height': 900}, has_touch=w < 600, is_mobile=w < 600)
    c.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort())
    c.add_init_script(STANDIN.replace('__SDDATA__', json.dumps(D, separators=(',', ':'))))
    g = c.new_page(); errs = []; g.on('pageerror', lambda e: errs.append(str(e)))
    g.goto('file://' + html + hash_); g.wait_for_function('() => typeof sdPaint === "function" && typeof GD_TABS !== "undefined" && !!GD_TABS.dscan', timeout=60000)
    g.evaluate("(h) => { whInJ = () => true; whState(); whS.last = h; sdPaint(); }", D['home'])   # you're in the Home hole
    return c, g, errs, D

def wait_d(g, t=60000): g.wait_for_function("() => { const D = GD_TABS.dscan.gd; return !!D.d && !D.older; }", timeout=t); g.wait_for_timeout(250)
def sd_open(g, sid): g.evaluate("(i) => sdOpen(i)", sid); wait_d(g)

# ---- the main walk: returns {name: bool} so the mutants can ask for one case ----
def main_walk(b, html, w):
    R = {}; c, g, errs, D = page(b, html, w); E = g.evaluate
    def ok(n, v): R[n] = bool(v)
    sd_open(g, D['target'])
    ok('address #system=', E("() => location.hash") == f"#system={D['target']}")
    ok('opening folds Here now, History open', E("() => document.getElementById('sdNowB').hidden && !document.getElementById('sdHistB').hidden"))
    d = E("() => { const d = GD_TABS.dscan.gd.d; return {F: d.F.length, nEmpty: d.nEmpty, npc: d.F.reduce((a, f) => a + f.npc, 0), npcF: d.F.filter(f => f.size === 'npc').length, kills: d.nKills, med: GD_TABS.dscan.gd.d.F.filter(f => f.size === 'npc').length}; }")
    R['_F'] = d['F']
    ok(f"the 64 ships left after the structure are out of every count ({d['nEmpty']})", d['nEmpty'] == sd_data.EMPTIES)
    ok(f"12 deaths to NPCs in 90 days, the unflagged ones by 104's rule ({d['npc']})", d['npc'] == 12)
    ok('NPC fights tagged, filtered by To NPCs, Lost to NPCs in the strip', E("""() => { const n = GD_TABS.dscan.gd.d.F.filter(f => f.size === 'npc').length; document.querySelector('#sdCard [data-gd-mode="npc"]').click();
      const t = document.querySelectorAll('#sdCard .gd-npc').length; document.querySelector('#sdCard [data-gd-mode="all"]').click(); return n > 0 && t === n && /Lost to NPCs/.test(document.getElementById('sdStrip').textContent); }"""))
    ok('+N empty ships in the strip; on the switch they count', E("() => /\\+64 empty ships/.test(document.getElementById('sdStrip').textContent)"))
    n0 = d['kills']; E("() => document.querySelector('#sdCard [data-gd-empty]').click()"); g.wait_for_timeout(800)
    ok('Count empty ships on: 64 more deaths, no +N', E("() => GD_TABS.dscan.gd.d.nKills") == n0 + 64 and not E("() => /empty ships/.test(document.getElementById('sdStrip').textContent)"))
    E("() => document.querySelector('#sdCard [data-gd-empty]').click()"); g.wait_for_timeout(800)
    usual = E("() => { const d = GD_TABS.dscan.gd.d; return [pdMedian(d.F.filter(x => x.size !== 'npc').map(x => x.maxN)), (/Usual party (\\d+)/.exec(document.getElementById('sdStrip').textContent) || [])[1]]; }")
    ok(f'Usual party leaves the NPC fights out {usual}', usual[1] is not None and int(usual[1]) == usual[0])
    n90 = E("() => GD_TABS.dscan.gd.d.F.length"); E("() => document.querySelector('#sdCard [data-gd-older]').click()"); g.wait_for_timeout(900)
    ok('Read older first shows the older kills already read, then goes', E("() => GD_TABS.dscan.gd.d.F.length") > n90 and E("() => !document.querySelector('#sdCard [data-gd-older]')"))
    # ⚙: no System part; its hours move History's line
    E("() => saSetToggle(true)"); g.wait_for_timeout(100)
    ok("⚙ has no System part", E("() => !document.querySelector('#saPop input[name=saSrc], #saPop [data-sa-set=typed]')"))
    g.select_option('#saPop select[data-sa-set="win"]', '72'); g.wait_for_timeout(300)
    ok("⚙'s hours move the strip's Past line", E("() => /Past 72 h/.test(document.getElementById('sdStrip').textContent)"))
    E("() => saSetToggle(false)")
    # a group in its own tab, the system kept
    E("() => document.querySelector('#sdStrip [data-gd-go]').click()"); g.wait_for_timeout(1200)
    ok('a group opens in the Group Analyzer; the system stays open', E(f"() => TL.front === 'group' && !!gd.d && GD_TABS.dscan.gd.g.id === {D['target']}"))
    ok('the Group Analyzer leaves empty ships out too, with its switch', E("() => gd.d.nEmpty > 0 && !!document.querySelector('#groupDossier [data-gd-empty]')"))
    E("() => switchTab('dscan')"); ok('back on the tab: its own address', E("() => location.hash.startsWith('#system=')"))
    # Local pasted about where you are while History shows another system: the plain line; Analyze folds History
    E("() => document.querySelector('[data-sd-sec=\"now\"]').click()"); ok('Here now opens from its heading', E("() => !document.getElementById('sdNowB').hidden"))
    g.fill('#localInput', '\n'.join(p[0] for p in D['pilots'].values() if p[0].endswith('Deep'))); E("() => document.getElementById('analyzeBtn').click()"); g.wait_for_timeout(1500)
    ok('Analyze opens Here now, folds History, says which system is which', E("() => !document.getElementById('sdNowB').hidden && document.getElementById('sdHistB').hidden && /Local and D-Scan are about .*History shows/.test(document.getElementById('sdNowH').textContent)"))
    # Fit and Fleet from a fight
    E("() => { const T = GD_TABS.dscan; sd.hist = true; sdPaint(); T.gd.shownF = 99; T.gd.open = T.gd.d.F.findIndex(f => f.kills.some(k => k.victim.character_id)); T.render(); document.querySelector('#sdCard [data-gd-fit]').click(); }"); g.wait_for_timeout(1200)
    ok('Fit opens the Fit Analyzer', E("() => TL.front === 'fit' && !/Couldn/.test(document.getElementById('fitAnalyzerStatus').textContent)"))
    E("() => { switchTab('dscan'); document.querySelector('#sdCard [data-gd-fleet]').click(); }"); g.wait_for_timeout(1500); ok('Open in the Fleet tab', E("() => TL.front === 'fleet'"))
    ok("the Fleet tab names where it came from: the System Dossier, not the Group Analyzer", E("() => fk.fromCard === 'sysdossier' && /From .*System Dossier/.test(document.getElementById('fleetPanel') ? document.getElementById('fleetPanel').textContent : document.body.textContent)"))
    E("() => document.querySelector('[data-fk-close]').click()"); ok('closing it comes back here', E("() => TL.front === 'dscan'"))
    # the maps' menus
    E("() => switchTab('wh')"); g.wait_for_timeout(400)
    E(f"() => {{ whCenter({D['target']}); whDraw(); const M = whS.M, p = M.P.get({D['target']}), c = M.cam; whMenuOpen({D['target']}, Math.round((p.x + 60 - c.x) * c.s), Math.round((p.y + 30 - c.y) * c.s)); }}")
    E("() => document.querySelector('.wh-smenu [data-wh-m=\"sysd\"]').click()"); g.wait_for_timeout(900)
    ok("the Wormholes map's menu opens it", E(f"() => TL.front === 'dscan' && sd.id === {D['target']}"))
    ok("the Intel map's menu has the item", E(f"async () => {{ await itLoadNames().catch(() => 0); return /data-sd-open=\"{D['exit']}\"/.test(itRpBtnsHtml(itGraphGet().at.get({D['exit']}), false)); }}"))
    # the Group Analyzer: a corporation's alliance; Back; one without an alliance
    E("async () => { await gdOpen({kind: 'corporation', id: 98310001, name: 'Mockup Deepwater'}, null); }"); g.wait_for_timeout(900)
    ok("a corporation shows its alliance, a button; no crumb", E("() => document.querySelectorAll('#gdStrip .gd-orgs .pa-org').length === 2 && /Mockup Hole Society/.test(document.querySelector('#gdStrip .gd-orgs [data-gd-go]').textContent) && document.getElementById('gdCrumb').hidden"))
    E("() => document.querySelector('#gdStrip .gd-orgs [data-gd-go]').click()"); g.wait_for_timeout(1500)
    ok('pressing it opens the alliance, with ‹ Back to the corporation', E("() => gd.g.kind === 'alliance' && !!gd.d && /Back to Mockup Deepwater/.test(document.getElementById('gdCrumb').textContent) && /#alliance=/.test(location.hash)"))
    E("() => document.querySelector('#gdCrumb button').click()"); g.wait_for_timeout(1500); ok('Back returns to the corporation', E("() => gd.g.id === 98310001 && !!gd.d"))
    # a fight row: a press opens and closes it, its arrow is the keyboard's; the system's name opens the dossier, not the row
    ok('a fight row opens by a press', E("() => { document.querySelector('#groupDossier div.gd-frow').click(); return document.querySelectorAll('#groupDossier .pd-kills').length === 1; }"))
    ok('and closes', E("() => { document.querySelector('#groupDossier div.gd-frow').click(); return !document.querySelector('#groupDossier .pd-kills'); }"))
    ok("the row's arrow is a button that opens it from the keys", E("() => { const a = document.querySelector('#groupDossier .pd-rh button[data-gd-f]'); if(!a) return false; a.focus(); a.click(); const o = !!document.querySelector('#groupDossier .pd-kills'); document.querySelector('#groupDossier .pd-rh button[data-gd-f]').click(); return o; }"))
    # 139 (N1 to N4): a usual system's name shows it on its map; off the map in front it has only its menu, which opens its dossier
    NM = '#gdStrip [data-sys-go]'; on = lambda i, v: E("([id, v]) => { if(v) whAddSys(id, Date.now()); else whRemoveSys(id); whSave(); whPaint(); }", [i, v]); T = D['target']
    on(T, True); E("(s) => document.querySelector(s).click()", NM); g.wait_for_timeout(500); ok("a usual system's name, on the map: Wormholes on it, no panel", E("(id) => TL.front === 'wh' && whFocus() === id && !document.querySelector('.wh-pnl:not([hidden])')", T))
    E("() => switchTab('group')"); ok('the dossier is as it was left', E("() => gd.g.id === 98310001 && !!gd.d && !!document.querySelector('#gdStrip [data-sys-go]')"))
    on(T, False); ok('off the map: said so, in place', E("(s) => { const b = document.querySelector(s); return b.getAttribute('aria-disabled') === 'true' && /isn’t on this map/.test(b.title); }", NM)); E("(s) => document.querySelector(s).click()", NM); g.wait_for_timeout(200); ok('and a press does nothing', E("() => TL.front === 'group'"))
    E("(s) => { const b = document.querySelector(s), r = b.getBoundingClientRect(); b.dispatchEvent(new MouseEvent('contextmenu', {bubbles: true, cancelable: true, clientX: r.left + 5, clientY: r.top + 5})); }", NM); g.wait_for_timeout(200)
    ok('its menu: the send items, Favorites, the dossier, no Avoid', E("() => { const t = (document.querySelector('.ctx-menu') || {}).textContent || ''; return /Send destination to EVE/.test(t) && /Add to Favorites/.test(t) && /Open in the System Analyzer/.test(t) && !/Avoid/.test(t); }"))
    E("() => { const b = [...document.querySelectorAll('.ctx-menu button')].pop(); if(b) b.click(); }"); g.wait_for_timeout(900); ok('a usual system opens its dossier from its menu', E("(id) => TL.front === 'dscan' && sd.id === id", T))
    if w >= 600:
        W = "#groupDossier .gd-where [data-sys-go]"; E("() => switchTab('group')"); sid = E("(s) => Number(document.querySelector(s).dataset.sysGo)", W); E("(s) => document.querySelector(s).click()", W); g.wait_for_timeout(300)
        ok("a fight row's system off the map: the press is the row's", E("() => TL.front === 'group' && gd.open !== null"))
        E("() => { gd.open = null; GD_TABS.group.render(); }"); on(sid, True); E("(s) => document.querySelector(s).click()", W); g.wait_for_timeout(400)
        ok("on the map: it goes there, not the row", E("(id) => TL.front === 'wh' && whFocus() === id && gd.open === null", sid)); on(sid, False)
    else:
        ok("a phone: the row's system name isn't a link (the opened fight has the button)", E("() => { switchTab('group'); const a = document.querySelector('#groupDossier .gd-where [data-sys-go]'); return !a || getComputedStyle(a).pointerEvents === 'none'; }"))
    E("async () => { await gdOpen({kind: 'corporation', id: 98320001, name: 'Mockup Night Hunters'}, null); }"); g.wait_for_timeout(900)
    ok('a corporation with no alliance: one line', E("() => document.querySelectorAll('#gdStrip .gd-orgs .pa-org').length === 1"))
    # Intel: a right-click on a system's name
    E("() => switchTab('intel')"); g.wait_for_timeout(600)
    E("() => { const b = document.querySelector('#intelPanel .itx-body'); if(b) b.removeAttribute('inert'); }")
    E("() => { const s = document.querySelector('#intelPanel [data-it-fsys]'); s.scrollIntoView({block: 'center'}); const r = s.getBoundingClientRect(); s.dispatchEvent(new MouseEvent('contextmenu', {bubbles: true, cancelable: true, clientX: r.left + 10, clientY: r.bottom - 2})); }"); g.wait_for_timeout(300)
    ok('Intel: a right-click on a system offers it', E("() => /Open in the System Analyzer/.test((document.querySelector('.ctx-menu') || {}).textContent || '')"))
    E("() => [...document.querySelectorAll('.ctx-menu button')].pop().click()"); g.wait_for_timeout(1200)
    ok('and opens it', E("() => TL.front === 'dscan' && sd.id > 30000000 && !!GD_TABS.dscan.gd.g"))
    E("() => switchTab('intel')"); g.wait_for_timeout(400)
    E("() => { const b = document.querySelector('#intelPanel .itx-body'); if(b) b.removeAttribute('inert'); const s = document.querySelector('#intelPanel [data-it-fsys]'); s.focus(); s.dispatchEvent(new MouseEvent('contextmenu', {bubbles: true, cancelable: true})); }"); g.wait_for_timeout(300)
    ok("Intel: the menu key's menu (no pointer) has it too", E("() => /Open in the System Analyzer/.test((document.querySelector('.ctx-menu') || {}).textContent || '')"))
    E("() => { if(typeof ctxMenuClose === 'function') ctxMenuClose(false); }")
    ok('no sideways scroll', E("() => document.documentElement.scrollWidth <= innerWidth"))
    ok('no page errors ' + '; '.join(errs)[:200], not errs); c.close()
    return R

# ---- links, the box, an Assess, the hold ----
def ways_walk(b, html, w):
    R = {}; ok = lambda n, v: R.__setitem__(n, bool(v))
    D = sd_data.data(open(html, encoding='utf-8').read())
    c, g, errs, _ = page(b, html, w, f"#system={D['target']}"); E = g.evaluate
    g.wait_for_function(f"() => sd.id === {D['target']} && !!GD_TABS.dscan.gd.d", timeout=60000)
    ok('a #system= link opens it in a fresh page', E("() => TL.front === 'dscan' && location.hash.startsWith('#system=')"))
    c.close()
    c, g, errs2, _ = page(b, html, w, '#system=30999999'); E = g.evaluate; g.wait_for_timeout(600)
    ok('a #system= link to an unknown ID: SYS-03, the link kept', E("() => /SYS-03/.test(document.getElementById('sdStatus').textContent) && location.hash === '#system=30999999'"))
    E("() => switchTab('dscan')"); g.fill('#sdIn', D['tname'].lower()); g.press('#sdIn', 'Escape'); E("() => document.getElementById('sdForm').requestSubmit()"); wait_d(g)
    ok('a J-name typed in lower case opens it', E(f"() => sd.id === {D['target']}"))
    g.fill('#sdIn', f"https://zkillboard.com/system/{D['home']}/"); E("() => document.getElementById('sdForm').requestSubmit()"); wait_d(g)
    ok("a zKillboard system link opens it; a quiet system says so", E(f"() => sd.id === {D['home']} && /No deaths in 90 days/.test(document.getElementById('sdStrip').textContent) && /Nothing has died here in the past 90 days/.test(document.getElementById('sdCard').textContent)"))
    g.fill('#sdIn', 'Not A Real System'); E("() => document.getElementById('sdForm').requestSubmit()"); g.wait_for_timeout(400)
    ok('an unknown name: SYS-03', E("() => /SYS-03/.test(document.getElementById('sdStatus').textContent)"))
    # an Intel Assess's system: named, not read, until History is opened
    n0 = E("() => __MK.calls.length"); E(f"() => sdPend({D['side']})"); g.wait_for_timeout(300)
    ok("an Assess's system is named in History, folded, nothing asked", E("() => sd.pend && document.getElementById('sdHistB').hidden && /open to read/.test(document.getElementById('sdHistH').textContent)") and E("() => __MK.calls.length") == n0)
    E("() => document.querySelector('[data-sd-sec=\"hist\"]').click()"); wait_d(g)
    ok('opening History reads it', E(f"() => !sd.pend && GD_TABS.dscan.gd.g.id === {D['side']} && __MK.calls.length > {n0}"))
    if w < 600:   # a press and hold on a system's name, the list redrawn under the finger
        E("() => switchTab('intel')"); g.wait_for_timeout(500)
        E("""() => { const b = document.querySelector('#intelPanel .itx-body'); if(b) b.removeAttribute('inert'); const s = document.querySelector('#intelPanel [data-it-fsys]'); const r = s.getBoundingClientRect();
          s.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true, pointerType: 'touch', clientX: r.left + 5, clientY: r.top + 5, button: 0}));
          s.outerHTML = s.outerHTML; }""")   # the button replaced while the finger is down
        g.wait_for_timeout(700)
        ok('a press and hold on a system name opens its menu, also after a redraw', E("() => /Open in the System Analyzer/.test((document.querySelector('.ctx-menu') || {}).textContent || '')"))
    ok('no page errors ' + '; '.join(errs + errs2)[:200], not (errs + errs2)); c.close()
    return R

# ---- big lists ----
def big_walk(b, html, w):
    R = {}; ok = lambda n, v: R.__setitem__(n, bool(v)); c, g, errs, D = page(b, html, w); E = g.evaluate
    calls = lambda k: [u for u in E("() => __MK.calls.slice()") if k in u]
    # a 3,000-kill battle, no report ready (zKillboard's answer for giants): the newest 1,000 at once, then a summary (112 part 2, plan 3.1, D17)
    sd_open(g, D['side'])
    rel, pg = calls('/related/'), calls('/kills/systemID/')
    ok(f'a battle at the cut: one report asked, not ready ({len(rel)})', len(rel) == 1)
    ok(f'the summary reads at most 11 pages ({len(pg)})', 0 < len(pg) <= 11)
    F = E("() => GD_TABS.dscan.gd.d.F.filter(f => f.sum).map(f => ({n: f.sum.n, k: f.kills.length, miss: f.sum.miss.length}))")
    ok(f'one summarized fight of 3,000 {F}', len(F) == 1 and F[0]['n'] == 3000 and F[0]['k'] < 3000)
    ok('the strip counts 3,000 deaths', E("() => GD_TABS.dscan.gd.d.nKills") == 3000)
    row = E("() => { const r = [...document.querySelectorAll('#sdCard .gd-frow')].find(x => /summary/.test(x.textContent)); return r ? [r.textContent, r.querySelector('.gd-res small').textContent] : ['', '']; }")
    ok(f'its row: 3,000 died, At least N pilots, "summary" in place of ISK {row}', '3,000' in row[0] and 'At least' in row[0] and row[1] == 'summary')
    ok("What dies: no ISK while a summary is counted", not any('·' in t for t in E("() => [...document.querySelectorAll('#sdCard [data-gd-vc] .c')].map(x => x.textContent)")))
    E("() => { const r = [...document.querySelectorAll('#sdCard .gd-frow')].find(x => /summary/.test(x.textContent)) || document.querySelector('#sdCard .gd-frow'); if(r) r.click(); }"); g.wait_for_timeout(200)
    btn = E("() => { const x = document.querySelector('#sdCard [data-sd-whole]'); return x ? x.textContent : ''; }")
    ok(f'opened: what the summary is, Read all of it ({btn})', E("() => /A summary, from/.test((document.querySelector('#sdCard .sd-sum') || {}).textContent || '')") and re.search(r'Read all of it \(\d+ requests?\)', btn))
    ok('Who died says of how many', E("() => /Who died · [\\d,]+ of 3,000/.test(document.querySelector('#sdCard .gd-x3').textContent)"))
    ok("an opened summary's hulls show no ISK", E("() => [...document.querySelectorAll('#sdCard [data-gd-box=l] .gd-hgb .cls')].every(x => x.textContent === '')"))
    E("() => { const h = document.querySelector('#sdCard [data-gd-hall]'); if(h) h.click(); const x = document.querySelector('#sdCard [data-gd-hg^=\"d\"]'); if(x) x.click(); }"); g.wait_for_timeout(200)
    box = lambda k: E(f"() => {{ const x = document.querySelector('#sdCard [data-gd-box={k}]'); return x ? [x.clientHeight, x.scrollHeight, x.querySelectorAll('.gd-l, .gd-pl').length] : [0, 0, 0]; }}")
    l0, p0 = box('l'), box('p'); ok(f'both columns stay 420 px {l0} {p0}', 0 < l0[0] <= 420 and 0 < p0[0] <= 420 and l0[1] > l0[0])
    E("() => { const x = document.querySelector('#sdCard [data-gd-box=l]'); const z = x.querySelector('[data-gd-lz]'); if(z) x.scrollTop = z.offsetTop - 300; }"); g.wait_for_timeout(250); l1 = box('l')
    ok(f'rows load as it is scrolled {l0[2]} -> {l1[2]}', l1[2] > l0[2])
    y = E("() => document.querySelector('#sdCard [data-gd-box=l]').scrollTop"); E("() => GD_TABS.dscan.render()")
    ok('a redraw keeps the rows and the place', box('l')[2] == l1[2] and abs(E("() => document.querySelector('#sdCard [data-gd-box=l]').scrollTop") - y) < 2)
    n0 = len(calls('/kills/systemID/')); miss = F[0]['miss'] if F else 0
    E("() => { const x = document.querySelector('#sdCard [data-sd-whole]'); if(x) x.click(); }")
    try: g.wait_for_function("() => { const d = GD_TABS.dscan.gd.d; return d && !d.F.some(f => f.sum); }", timeout=90000)
    except Exception: pass   # a mutant's page may never get there: its cases below fail instead
    g.wait_for_timeout(300)
    ok(f'Read all of it: the {miss} pages skipped, then no summary', len(calls('/kills/systemID/')) - n0 == miss and E("() => GD_TABS.dscan.gd.d.nKills") == 3000)
    ok('after: its row has ISK again', E("() => [...document.querySelectorAll('#sdCard .gd-frow .gd-res small')].some(x => /\\d[kmbt]$/i.test(x.textContent.trim()))"))
    E("() => { __MK.calls.length = 0; }"); sd_open(g, D['target']); sd_open(g, D['side'])
    ok('opened again within the hour: the report not asked again', not calls('/related/'))
    ok('J-space: no NPC kills line', not E("() => /NPCs killed in the past hour/.test(document.getElementById('sdStrip').textContent)"))
    # a busy k-space system with no battle: stops at 1,000, since when; Read older reads page 6
    sd_open(g, D['exit'])
    ok('a busy k-space system stops at 1,000, since when', E("() => { const D = GD_TABS.dscan.gd; return D.st.pages.length === 5 && D.st.stop === 'pages' && /since/.test(document.getElementById('sdStrip').textContent); }"))
    g.wait_for_timeout(400); ok("k-space: EVE's NPC kills in the past hour", E("() => /NPCs killed in the past hour 412/.test(document.getElementById('sdStrip').textContent)"))
    E("() => { const r = document.querySelector('#sdCard [data-gd-rail]'); if(r && r.offsetParent) r.click(); document.querySelector('#sdCard [data-gd-corps=\"1\"]').click(); }"); g.wait_for_timeout(200)
    r = E("() => { const x = document.querySelector('#sdCard [data-gd-box=rwho]'); return x ? [x.clientHeight, x.querySelectorAll('.gd-row').length] : [0, 0]; }"); ok(f"Who's here: every group, in a 340 px box {r}", 0 < r[0] <= 340 and r[1] > 50)
    E("() => { const T = GD_TABS.dscan; T.gd.view = 'hulls'; T.render(); }"); g.wait_for_timeout(100)
    hv = E("() => { const b = document.querySelector('#sdCard [data-gd-exp]'); if(!b) return [0, 0]; b.click(); const x = document.querySelector('#sdCard [data-gd-box^=h]'); return x ? [x.clientHeight, x.querySelectorAll('.gd-p').length] : [0, 0]; }")
    ok(f"an opened hull's pilots in a box, 40 at a time {hv}", 0 < hv[0] <= 420 and 0 < hv[1] <= 40)
    E("() => { const T = GD_TABS.dscan; T.gd.view = 'fights'; T.render(); }"); k0 = E("() => GD_TABS.dscan.gd.d.nKills"); E("() => document.querySelector('#sdCard [data-gd-older]').click()"); g.wait_for_timeout(1500)
    ok('Read older reads page 6', E("() => GD_TABS.dscan.gd.st.pages.length") == 6 and E("() => GD_TABS.dscan.gd.d.nKills") > k0)
    # a 200-kill fight at the cut in steady traffic: the summary stops where the fight's people stop, never on through the traffic (plan 3.1)
    E("() => { __MK.calls.length = 0; }"); sd_open(g, E("() => __MK.hubB"))
    top = max([int((re.search(r'/page/(\d+)/', u) or [0, 1])[1]) for u in calls('/kills/systemID/')] or [0])
    S = E("() => { const F = GD_TABS.dscan.gd.d.F; return [F.some(f => f.sum), Math.max(...F.map(f => f.kills.length))]; }")
    ok(f'a busy system: the summary stops where its people stop (page {top}, {S})', top <= 12 and not S[0] and 190 <= S[1] <= 260)
    ok('no sideways scroll', E("() => document.documentElement.scrollWidth <= innerWidth")); ok('no page errors ' + '; '.join(errs)[:200], not errs); c.close()
    return R

def report_walk(b, html, w):
    """zKillboard's battle report answers (its own form of each killmail): the battle read whole, stepping back 3 hours at a time (D25)"""
    R = {}; ok = lambda n, v: R.__setitem__(n, bool(v)); c, g, errs, D = page(b, html, w); E = g.evaluate
    calls = lambda k: [u for u in E("() => __MK.calls.slice()") if k in u]
    E("() => { __MK.rep = 'whole'; __MK.calls.length = 0; }"); sd_open(g, D['side'])
    rel, pg = calls('/related/'), calls('/kills/systemID/')
    ok(f'two reports, stepping back to the quiet start ({len(rel)})', len(rel) == 2 and len(set(rel)) == 2)
    ok(f'the battle whole from the reports: 3,000, no summary, {len(pg)} pages', E("() => GD_TABS.dscan.gd.d.nKills") == 3000 and not E("() => GD_TABS.dscan.gd.d.F.some(f => f.sum)") and len(pg) <= 7)
    ok("a report's kill is trimmed as a page's: its pilots, its ship, its ISK", E("() => { const k = GD_TABS.dscan.gd.st.kills.find(x => x.killmail_id === 131000000 - 2999); return !!k && k.tg === 1 && k.mem.length === 40 && k.victim.ship_type_id > 0 && k.zkb.totalValue === 2e8 && k.zkb.hash === 'x2999'; }"))
    ok('its row has ISK', E("() => [...document.querySelectorAll('#sdCard .gd-frow .gd-res small')].some(x => /\\d[kmbt]$/i.test(x.textContent.trim()))"))
    # the Group Analyzer the same (D18): its 3 pages end inside the battle
    E("() => { __MK.grpBattle = true; __MK.rep = 'false'; __MK.calls.length = 0; gdOpen({kind: 'alliance', id: 99330001, name: ''}); }")
    g.wait_for_function("() => { const D = GD_TABS.group.gd; return !!D.d && !D.older && D.g && D.g.id === 99330001; }", timeout=120000); g.wait_for_timeout(300)
    G = E("() => GD_TABS.group.gd.d.F.filter(f => f.sum).map(f => ({n: f.sum.n, l: f.losses.length, more: f.lossMore}))")
    ok(f'the Group Analyzer: a summarized battle when its pages end inside one {G}', len(G) == 1 and G[0]['n'] >= 1000 and calls('/related/'))
    lost = E("() => { const r = [...document.querySelectorAll('#groupDossier .gd-frow')].find(x => /summary/.test(x.textContent)); return r ? r.querySelector('.gd-res').textContent : ''; }")
    ok(f'its losses: one page read, so "N+ lost" ({lost})', re.search(r'\d\+ lost', lost))
    E("() => { __MK.rep = 'whole'; __MK.calls.length = 0; gdOpen({kind: 'alliance', id: 99330001, name: ''}, null, true); }")
    g.wait_for_function("() => { const D = GD_TABS.group.gd; return !!D.d && !D.older && !D.d.F.some(f => f.sum) && D.st && D.st.rep; }", timeout=120000); g.wait_for_timeout(300)
    W = E("() => { const D = GD_TABS.group.gd, f = D.d.F.reduce((a, x) => !a || x.kills.length > a.kills.length ? x : a, null); return {k: f.kills.length, l: f.losses.length, more: f.lossMore}; }")
    ok(f"the report read: the group's own kills and losses whole, no '+' {W}", W['k'] >= 1400 and W['l'] >= 1400 and not W['more'])
    ok('no page errors ' + '; '.join(errs)[:200], not errs); c.close()
    return R

# ---- the empty-ship rule, case by case (made-up trimmed kills) ----
RULE = r"""() => {
  const S = 31000005, K = 30000142, P = (() => { for(const i of itGraphGet().ids) if(sysRegion(i) === IT_MAP_NOLAND.region) return i; return 0; })();
  const T0 = Date.parse('2026-01-01T12:00:00Z'), iso = (m) => new Date(T0 + m * 60000).toISOString();
  let n = 1; const k = (o) => Object.assign({killmail_id: n++, killmail_time: iso(o.m), solar_system_id: o.s || S, victim: {character_id: o.v || 0, corporation_id: 98000001, ship_type_id: o.t || 626}, ids: o.ids || [], mem: o.mem || [[91, 98000009, 1, 99000009]]}, o.x || {});
  const run = (items, ej = kmEjects) => kmEmpties(items, new Set([601, 670 + 1000]), new Set([670]), ej, new Set([35832]));
  const str = (s, m = 0, g = 99000009) => k({m, s, v: 0, t: 35832, x: {str: 1}, mem: [[91, 98000009, 1, g], [92, 98000009, 1, g], [93, 98000009, 1, g]]});
  const out = {};
  const one = (name, items, id, want, ej) => { out[name] = run(items, ej).has(id) === want; };
  let a = k({m: 0, v: 0}); one('no pilot named: empty', [a], a.killmail_id, true);
  a = k({m: 0, v: 7, x: {pad: 1}}); one("zKillboard's padding label: empty", [a], a.killmail_id, true);
  a = k({m: 0, v: 7}); let b2 = k({m: 0.5, v: 7, t: 627}); one('one owner, two ships within 60 s: empty', [a, b2], a.killmail_id, true);
  a = k({m: 0, v: 7}); b2 = k({m: 2, v: 7, t: 627}); one('one owner, two ships 2 min apart: not empty', [a, b2], a.killmail_id, false);
  a = k({m: 0, v: 7, t: 601}); one('a rookie ship: empty', [a], a.killmail_id, true);
  let st = str(S, 0); a = k({m: 30, v: 7}); one('a wormhole, 1 attacker 30 min after a structure by the same group: empty', [st, a], a.killmail_id, true);
  st = str(S, 0); a = k({m: 30, v: 7, mem: [[91, 98000009, 1, 99000009], [92, 98000009, 1, 99000009], [93, 98000009, 1, 99000009]]}); one('3 attackers: not empty', [st, a], a.killmail_id, false);
  st = str(S, 0); a = k({m: 61, v: 7}); one('61 minutes after: not empty', [st, a], a.killmail_id, false);
  st = str(S, 0); a = k({m: 30, v: 7, mem: [[95, 98000010, 1, 99000010]]}); one('another group: not empty', [st, a], a.killmail_id, false);
  st = str(K, 0); a = k({m: 30, v: 7, s: K}); one('k-space after a structure: not empty', [st, a], a.killmail_id, false);
  if(P){ st = str(P, 0); a = k({m: 30, v: 7, s: P}); one('Pochven after a structure: empty', [st, a], a.killmail_id, true); } else out['Pochven after a structure: empty'] = false;
  a = k({m: 0, v: 7}); let pod = k({m: 2, v: 7, t: 670}); one('a capsule lost 2 min after: not empty (with a sign)', [a, pod, k({m: 0.5, v: 7, t: 627})], a.killmail_id, false);
  a = k({m: 0, v: 7}); let shot = k({m: 10, v: 8, ids: [7]}); one('on a kill 10 min after: not empty (with a sign)', [a, shot, k({m: 0.5, v: 7, t: 627})], a.killmail_id, false);
  a = k({m: 0, v: 0, x: {npc: 1}}); one('an NPC death: never empty', [a], a.killmail_id, false);
  a = k({m: 0, v: 0, t: 35832, x: {str: 1}}); one('a structure: never empty', [a], a.killmail_id, false);
  out['trim keeps padding'] = !!gdTrimKill({killmail_id: 1, killmail_time: iso(0), solar_system_id: S, victim: {character_id: 1, ship_type_id: 626}, attackers: [{character_id: 2, ship_type_id: 626, final_blow: true}], zkb: {hash: 'x', totalValue: 1, labels: ['padding']}}, {kind: 'system', id: S}).pad;
  out["an NPC kill without zKillboard's flag: 104's rule"] = !!gdTrimKill({killmail_id: 1, killmail_time: iso(0), solar_system_id: S, victim: {character_id: 1, corporation_id: 98000001, ship_type_id: 626}, attackers: [{faction_id: 500005, ship_type_id: 30201, final_blow: true}], zkb: {hash: 'x', totalValue: 1, labels: []}}, {kind: 'system', id: S}).npc;
  return out;
}"""
def rule_walk(b, html, w):
    c, g, errs, D = page(b, html, w); r = g.evaluate(RULE); r['no page errors'] = not errs; c.close(); return r

MUTANTS = [   # (what, from, to, walk, the case that must fail)
    ('the System copy named as the Group Analyzer', "empty: 'tvGroupEmpty'}, card: 'sysdossier', linkOf:", "empty: 'tvGroupEmpty'}, card: 'gdossier', linkOf:", main_walk, 'the Fleet tab names where it came from'),
    ('a name off the map keeps the row\'s press (139)', "if(t && t.dataset.sysGo && !sysShowable(Number(t.dataset.sysGo))) t = t.closest('div.gd-frow');", '', main_walk, "a fight row's system off the map: the press is the row's"),
    ('3 attackers allowed', 'KE_STR_ATT = 2;', 'KE_STR_ATT = 3;', rule_walk, '3 attackers: not empty'),
    ('61 minutes', 'KE_STR_MS = 60 * 60 * 1000', 'KE_STR_MS = 62 * 60 * 1000', rule_walk, '61 minutes after: not empty'),
    ('another group', ' && [...grp(x.k)].some(g => p.g.has(g))', '', rule_walk, 'another group: not empty'),
    ('k-space too', 'function kmEjects(id){ return whIsJ(id) || sysRegion(id) === IT_MAP_NOLAND.region; }', 'function kmEjects(id){ return true; }', rule_walk, 'k-space after a structure: not empty'),
    ('Pochven left out', 'function kmEjects(id){ return whIsJ(id) || sysRegion(id) === IT_MAP_NOLAND.region; }', 'function kmEjects(id){ return whIsJ(id); }', rule_walk, 'Pochven after a structure: empty'),
    ('the capsule test removed', '(podT.get(x.v) || []).some(t => t >= x.t && t - x.t <= KE_POD_MS) || ', '', rule_walk, 'a capsule lost 2 min after: not empty (with a sign)'),
    ('the 15 min test removed', ' || (shots.get(x.v) || []).some(t => Math.abs(t - x.t) <= KE_SHOT_MS)', '', rule_walk, 'on a kill 10 min after: not empty (with a sign)'),
    ('padding dropped by the trim', "if(l.includes('padding')) o.pad = 1; ", '', rule_walk, 'trim keeps padding'),
    ("NPC by zKillboard's flag only", 'if(kmNpcOf(x)){ o.npc = 1;', 'if(x.zkb && x.zkb.npc){ o.npc = 1;', rule_walk, "an NPC kill without zKillboard's flag: 104's rule"),
    ('fights from attackers only', 'gp: new Set(all && k.victim.character_id ? [...k.ids, k.victim.character_id] : k.ids)', 'gp: new Set(k.ids)', main_walk, '_F'),
    ('90 days ignored', '{kills: s.kills.filter(in90), losses: []}', '{kills: s.kills, losses: []}', main_walk, 'Read older first shows the older kills already read, then goes'),
    ('SD_BATTLE ignored', '    if(!o || o.f.length < SD_BATTLE) return null;', '    return null;', big_walk, 'one summarized fight of 3,000 '),
    ('the people test dropped', '(!ppl || sdShares(got, ppl, sys))', 'true', big_walk, 'a busy system: the summary stops where its people stop '),
    ('an ISK total on a summary', 'if(f.sum) return `<span class="gd-res"><b>', 'if(false) return `<span class="gd-res"><b>', big_walk, 'its row: 3,000 died, At least N pilots, "summary" in place of ISK '),
    ('no step back', 'r < SD_REPORTS; r++, H -= SD_REP_MS)', 'r < SD_REPORTS; r++)', report_walk, 'two reports, stepping back to the quiet start '),
    ("the report's stored date unread", "  if(v && typeof v === 'object') return sdRepTime(", "  if(false) return sdRepTime(", report_walk, 'the battle whole from the reports: 3,000, no summary, '),
    ("the group's losses taken as whole", "f.lossMore = !!(st && st.lossCut", "f.lossMore = !!(false && st.lossCut", report_walk, 'its losses: one page read, so "N+ lost" '),
    ('the hold forgets a system', "  if(fs) return [...root.querySelectorAll('button[data-it-fsys]')].find(x => x.dataset.itFsys === fs) || null;", '', ways_walk, 'a press and hold on a system name opens its menu, also after a redraw'),
]

with sync_playwright() as p:
    b = p.chromium.launch()
    base = {}
    for w in (1440, 390):
        for walk in (main_walk, ways_walk, big_walk, report_walk, rule_walk):
            r = walk(b, HTML, w)
            for n, v in r.items():
                if n.startswith('_'): base[(walk.__name__, w, n)] = v; continue
                check(v, f'{w} {n}')
    if not os.environ.get('DS_FAST'):
        PAGE = open(HTML, encoding='utf-8').read()
        for name, a, bb, walk, case in MUTANTS:
            if PAGE.count(a) != 1: check(False, f'mutant "{name}": its text is in the page ({PAGE.count(a)})'); continue
            with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8', dir=os.path.dirname(HTML)) as f: f.write(PAGE.replace(a, bb)); mp = f.name
            try:
                w = 390 if walk is ways_walk else 1440
                try:
                    r = walk(b, mp, w)
                    if case.startswith('_'): caught = r.get(case) != base.get((walk.__name__, w, case))
                    else: hit = [v for n, v in r.items() if n == case or (case.endswith(' ') and n.startswith(case))]; caught = not hit or not all(hit)
                except Exception as e: caught = True; print('     (the mutant broke the walk:', str(e).splitlines()[0][:100], ')')
                check(caught, f'mutant caught: {name}')
            finally: os.unlink(mp)
    b.close()
print(f'FAILURES: {fails}')
sys.exit(1 if fails else 0)
