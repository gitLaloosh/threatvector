"""python3 -I test.py <abs html>: the mockup's working parts, at 1440 and 390 px."""
import sys
from playwright.sync_api import sync_playwright
bad = []
with sync_playwright() as p:
    b = p.chromium.launch()
    for w in (1440, 390):
        c = b.new_context(bypass_csp=True, viewport={'width': w, 'height': 900}, has_touch=w < 600, is_mobile=w < 600); c.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort())
        g = c.new_page(); errs = []; g.on('pageerror', lambda e: errs.append(str(e))); g.goto('file://' + sys.argv[1]); g.wait_for_function('() => !!document.getElementById("mkBar") && GD_TABS.dscan.gd.d', timeout=60000); g.wait_for_timeout(400)
        def ok(n, v): print(w, 'ok  ' if v else 'FAIL', n); bad.append((w, n)) if not v else None
        E = g.evaluate
        ok('address #system=', E("() => location.hash") == '#system=' + str(E("() => __MK.target")))
        ok('pastes folded, history open', E("() => document.getElementById('sdNowB').hidden && !document.getElementById('sdHistB').hidden"))
        ok('64 empties left out, all planted ones', E("() => GD_TABS.dscan.gd.d.nEmpty") == 64)
        ok('deaths to NPCs counted, named and filterable', E("() => { const d = GD_TABS.dscan.gd.d, n = d.F.filter(f => f.size === 'npc').length; document.querySelector('#sdCard [data-gd-mode=\"npc\"]').click(); const t = document.querySelectorAll('#sdCard .gd-npc').length; document.querySelector('#sdCard [data-gd-mode=\"all\"]').click(); return d.F.reduce((a, f) => a + f.npc, 0) === 12 && n > 0 && t === n && /Lost to NPCs/.test(document.getElementById('sdStrip').textContent); }"))
        n90 = E("() => GD_TABS.dscan.gd.d.F.length")
        E("() => document.querySelector('#sdCard [data-gd-older]').click()"); g.wait_for_timeout(900)
        ok('Read older adds the older fights', E("() => GD_TABS.dscan.gd.d.F.length") > n90)
        ok('Read older goes when nothing is left', E("() => !document.querySelector('#sdCard [data-gd-older]')"))
        E("() => document.querySelector('#sdStrip [data-gd-go]').click()"); g.wait_for_timeout(1200)
        ok('a group opens in the Group Analyzer, the system stays open', E("() => TL.front === 'group' && !!gd.d && GD_TABS.dscan.gd.g.id === __MK.target && /#(corp|alliance)=/.test(location.hash)"))
        ok('the Group Analyzer leaves empties out too', E("() => gd.d.nEmpty > 0 && !!document.querySelector('#groupDossier [data-gd-empty]')"))
        E("() => switchTab('dscan')"); ok('back on the tab: its own address', E("() => location.hash.startsWith('#system=')"))
        g.fill('#sdIn', E("() => whName(__MK.home)")); g.press('#sdIn', 'Enter'); g.wait_for_timeout(300); E("() => { if(sd.id !== __MK.home) document.getElementById('sdForm').requestSubmit(); }"); g.wait_for_timeout(2600)
        ok('typed name opens it; a quiet system says so', E("() => sd.id === __MK.home && /No deaths in 90 days/.test(document.getElementById('sdStrip').textContent) && /Nothing has died/.test(document.getElementById('sdCard').textContent) && !document.querySelector('#sdCard .gd-rail')"))
        E("() => __mkShow('paste')"); g.wait_for_timeout(1500); ok('Analyze opens Here now and folds History', E("() => !document.getElementById('sdNowB').hidden && document.getElementById('sdHistB').hidden"))
        E("() => __mkShow('open')"); g.wait_for_timeout(900); E("() => { const d = GD_TABS.dscan; d.gd.shownF = 99; d.gd.open = d.gd.d.F.findIndex(f => f.nEmpty); d.render(); document.querySelector('#sdCard [data-gd-fit]').click(); }"); g.wait_for_timeout(1200); ok('Fit opens the Fit Analyzer', E("() => TL.front === 'fit' && !/Couldn/.test(document.getElementById('fitAnalyzerStatus').textContent)"))
        E("() => { switchTab('dscan'); document.querySelector('#sdCard [data-gd-fleet]').click(); }"); g.wait_for_timeout(1500); ok('Open in the Fleet tab', E("() => TL.front === 'fleet'"))
        E("() => document.querySelector('[data-fk-close]').click()"); ok('closing it comes back here', E("() => TL.front === 'dscan'"))
        E("async () => { await __mkShow('map'); }"); E("() => document.querySelector('.wh-smenu [data-wh-m=\"sysd\"]').click()"); g.wait_for_timeout(900); ok('the Wormholes menu opens it', E("() => TL.front === 'dscan' && sd.id === __MK.target"))
        ok('the Intel map menu has the item', E("async () => { await itLoadNames().catch(() => 0); return /data-sd-open/.test(itRpBtnsHtml(itGraphGet().at.get(30002053), false)); }"))
        E("async () => { await __mkShow('corp'); }"); g.wait_for_timeout(700)
        ok('a corporation shows its alliance, as a button', E("() => [...document.querySelectorAll('#gdStrip .gd-orgs .pa-org')].length === 2 && /Mockup Hole Society/.test(document.querySelector('#gdStrip .gd-orgs [data-gd-go]').textContent) && document.getElementById('gdCrumb').hidden"))
        E("() => document.querySelector('#gdStrip .gd-orgs [data-gd-go]').click()"); g.wait_for_timeout(1500); ok('pressing it opens the alliance, with a way back', E("() => gd.g.kind === 'alliance' && !!gd.d && /Back to Mockup Deepwater/.test(document.getElementById('gdCrumb').textContent) && /#alliance=/.test(location.hash)"))
        E("() => document.querySelector('#gdCrumb button').click()"); g.wait_for_timeout(1500); ok('back to the corporation', E("() => gd.g.id === 98310001 && !!gd.d"))
        n0 = E("() => { document.querySelector('#groupDossier div.gd-frow').click(); return document.querySelectorAll('#groupDossier .pd-kills').length; }"); ok('a fight row still opens by a press', n0 == 1)
        E("() => document.querySelector('#groupDossier div.gd-frow').click()"); ok('and closes', E("() => !document.querySelector('#groupDossier .pd-kills')"))
        E("() => document.querySelector('#gdStrip [data-sd-open]').click()"); g.wait_for_timeout(900); ok('a usual system opens its dossier', E("() => TL.front === 'dscan' && sd.id === __MK.target"))
        E("() => switchTab('group')"); E("() => document.querySelector('#groupDossier .gd-where [data-sd-open]').click()"); g.wait_for_timeout(900); ok("a fight row's system opens its dossier, not the row", E("() => TL.front === 'dscan' && gd.open === null"))
        E("async () => { await __mkShow('intel'); }"); g.wait_for_timeout(400); ok('Intel: right-click on a system offers it', E("() => /Open in the System Analyzer/.test((document.querySelector('.ctx-menu') || {}).textContent || '')"))
        E("() => [...document.querySelectorAll('.ctx-menu button')].pop().click()"); g.wait_for_timeout(900); ok('and opens it', E("() => TL.front === 'dscan' && !whIsJ(sd.id) && sd.id > 3e7"))
        ok('no sideways scroll', E("() => document.documentElement.scrollWidth <= innerWidth")); ok('no page errors ' + '; '.join(errs)[:200], not errs); c.close()
    b.close()
print(len(bad), 'failed', bad)
