"""Intel's pilot chip: its parts and what each does (v2026.11.01.2; mockup Claude outputs/pilot_chip_hover_mockup.html, B2).

    PYFA_SRC=/path/to/pyfa python3 -I tools/page_checks/pilot_chip_check.py [index.html]   -> 'FAILURES: N' (must be 0)

The owner: "Go with B2"; "i would prefer that alliance and corp were not grouped. should be able to filter by either. also remove
the ability to change standing from there. once we move to SSO, standing is set by the corp and alliance". Runs intel_check.py's
start (its made-up Chatlogs folder, ESI and groups; you in 1DQ1-A), then made-up lines and a made-up kill. Checks:
  * a chip's parts in order: the standing (not a button; its tip "Hostile, from your Standings"), the name (a button: the Pilot
    Analyzer), the corporation (a button: its logo and [TICKER]), the alliance (logo and <TICKER>); none for a pilot without one;
  * hover: the whole chip gets an outline and dividers between its parts, only the part under the pointer fills, in white (no cyan);
    keyboard focus on a part does the same;
  * a corporation pressed: a filter chip says [TICKER] (v2026.11.07.1, build queue 010; before, the search box), the Feed shows only lines with that corporation (a kill too), the
    button is pressed, Near You isn't filtered; pressed again, everything; an alliance the same with <TICKER> (both of its
    corporations); a ticker typed in brackets filters the same way; the standing pressed does nothing;
  * the name pressed: the Pilot Analyzer;
  * without hover (a phone; matchMedia stubbed): the first tap shows the parts and does nothing else (kept when the lists redraw), the second does what the part
    says, a tap elsewhere puts the chip back; 390 px: nothing off the page, no name on two lines (the groups go under it);
  * reduced motion: no transitions;
  * the ticker menu (v2026.12.03.2, build queue 076, D16/D17): a right-click on a corporation or alliance opens a menu (role menu, the
    group's name and ticker, "Show only this <kind> in the Feed" and "Open in the Group Analyzer"; the first item focused; inside the
    window) and filters nothing; arrows move, Esc closes with the focus back on the ticker, a press outside or a scroll that moves the
    ticker closes it; its
    first item does what a plain press does (and then reads "Take this filter off the Feed"); "Open in the Group Analyzer" on an
    alliance opens it there (the tab, its name, the address); without hover a 500 ms press and hold opens it and the tap that ends the hold
    does nothing else (no filter, the chip not armed), a short tap still arms the chip, and Android's contextmenu during a hold opens one
    menu, not two;
  * no page errors.
v2026.11.01.1 fails (the chip is one button). v2026.12.03.1 fails the ticker menu (a right-click does nothing).
"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'intel_check.py'), encoding='utf-8').read()
_src = _src[:_src.index('    jumps = pg.evaluate("(names) => Object.fromEntries')]
_src = _src.replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE), 1)
_ns = {'__file__': os.path.join(HERE, 'intel_check.py'), '__name__': 'intel_check_prefix'}
_tail = r'''
    P_RLH, P_BLDF, P_LBT = M.PILOTS[M.pick(98000003)][0], M.PILOTS[M.pick(98000004)][0], M.PILOTS[M.pick(98000013)][0]
    L1 = [f'N-8YET {P_RLH}* loki', f'8WA-Z6 {P_BLDF} sabre', f'T5ZI-S {P_LBT} rifter']
    t0 = time.time() - 120
    W(pg, F_INTEL, ''.join(line(t0 + 10 * i, 'Scout Alt', m) for i, m in enumerate(L1))); tick(pg, 3500)
    # a made-up kill: a Lantern Bay Traders victim (no alliance), two Bloodfin Corp attackers (Crimson Tide Syndicate)
    pg.evaluate("""([a]) => { itAddKill({km: {killmail_id: 9201, killmail_time: new Date(Date.now() - 60000).toISOString(), solar_system_id: 30004762,
        victim: {character_id: 91000045, corporation_id: 98000013, ship_type_id: 587},
        attackers: [1, 2].map(i => ({character_id: a + i, corporation_id: 98000004, alliance_id: 99000003, ship_type_id: 22456, final_blow: i === 0, damage_done: 100}))},
      z: {locationID: 40000001, totalValue: 1e7, attackerCount: 2, hash: 'x', npc: false}, t: Date.now() - 60000}); itRenderLists(); }""", [M.pick(98000004)])   # other Bloodfin pilots than the reported one: one chip per name
    tick(pg, 1500)   # the tickers (ESI, made up) fill in
    pg.evaluate("() => itRenderLists()"); tick(pg, 300)
    PARTS = """(name) => { const c = [...document.querySelectorAll('#itFeedList .it-chip.p')].find(x => x.querySelector('.nm').textContent === name); if(!c) return null;
      return [...c.children].map(s => [s.tagName, s.className, s.textContent.trim(), s.title, s.querySelectorAll('.it-lg').length, s.querySelectorAll('.it-lg.c').length]); }"""
    a = pg.evaluate(PARTS, P_RLH)
    check(a and [x[1] for x in a] == ['it-seg st', 'it-seg nmb', 'it-seg grp co', 'it-seg grp al'] and [x[0] for x in a] == ['SPAN', 'BUTTON', 'BUTTON', 'BUTTON']
          and a[0][3].endswith(', from your Standings') and a[1][2] == P_RLH and f'Open {P_RLH} in the Pilot Analyzer' in a[1][3], f'a chip: standing (not a button, a tip), name, corporation, alliance, as buttons {a}')
    check(a and a[2][2] == '[RLH]' and a[2][4:] == [1, 1] and a[3][2] == '<CRTS>' and a[3][4:] == [1, 0] and a[2][3] == 'Red Ledger Holdings [RLH]. Show only this corporation in the Feed'
          and a[3][3] == 'Crimson Tide Syndicate <CRTS>. Show only this alliance in the Feed' and 'change' not in a[0][3].lower(),
          f'the corporation: its logo (round) and [RLH]; the alliance: its logo and <CRTS>; their tips; nothing about changing the standing {a and a[2:]}')
    b_ = pg.evaluate(PARTS, P_LBT)
    check(b_ and [x[1] for x in b_] == ['it-seg st', 'it-seg nmb', 'it-seg grp co'], f'a pilot without an alliance: no alliance part {b_}')
    # hover: the chip outlined, dividers, only the part under the pointer filled (white)
    sel = lambda nm, k: f"#itFeedList .it-chip.p:has(.nm:text-is('{nm}')) .it-seg.{k}"
    pg.hover(sel(P_RLH, 'co')); tick(pg, 300)
    HOV = """(name) => { const c = [...document.querySelectorAll('#itFeedList .it-chip.p')].find(x => x.querySelector('.nm').textContent === name); const s = [...c.children].map(x => getComputedStyle(x));
      return [getComputedStyle(c).outlineColor, s.map(x => x.backgroundColor), s.map(x => x.boxShadow)]; }"""
    h = pg.evaluate(HOV, P_RLH)
    clear = lambda col: col in ('rgba(0, 0, 0, 0)', 'transparent')
    check(h[0] not in ('rgba(0, 0, 0, 0)',) and clear(h[1][0]) and clear(h[1][1]) and h[1][2].startswith('rgba(255, 255, 255') and clear(h[1][3])
          and all('inset' in x or '1px' in x for x in h[2][1:]), f'hover on the corporation: the chip outlined, dividers, only the corporation filled in white {h}')
    pg.hover(sel(P_RLH, 'st')); tick(pg, 300)
    h2 = pg.evaluate(HOV, P_RLH)
    check(h2[0] not in ('rgba(0, 0, 0, 0)',) and all(clear(x) for x in h2[1]), f'hover on the standing: the chip outlined, no part filled (it does nothing) {h2}')
    pg.mouse.move(5, 5); tick(pg, 300)
    h3 = pg.evaluate(HOV, P_RLH)
    check(h3[0] == 'rgba(0, 0, 0, 0)' and all('none' == x for x in h3[2]), f'at rest: no outline, no dividers {h3}')
    # the keyboard: focus on the name: the chip outlined, the name filled
    pg.evaluate("(name) => [...document.querySelectorAll('#itFeedList .it-chip.p')].find(x => x.querySelector('.nm').textContent === name).querySelector('.nmb').focus()", P_RLH)
    pg.keyboard.press('Shift+Tab'); pg.keyboard.press('Tab'); tick(pg, 300)   # :focus-visible comes with keyboard use
    h4 = pg.evaluate(HOV, P_RLH)
    check(h4[0] != 'rgba(0, 0, 0, 0)' and h4[1][1].startswith('rgba(255, 255, 255') and clear(h4[1][2]), f'keyboard focus on the name: the chip outlined, the name filled {h4}')
    # a corporation pressed: the Feed shows only it; again: everything; Near You never filtered
    # v2026.11.07.1 (build queue 010): a group pressed adds a filter chip under the bar (its ticker), not text in the search box
    ST = """() => [[...document.querySelectorAll('#intelPanel .it-fchips .it-fc .tk')].map(t => t.textContent).join(' '), document.querySelectorAll('#itNearList .it-nb').length,
      [...document.querySelectorAll('#itFeedList .it-fd')].map(r => [r.classList.contains('kill'), ((r.querySelector('.it-raw .raw') || {}).textContent || '')]),
      [...document.querySelectorAll('#itFeedList [data-it-grp][aria-pressed="true"]')].map(b => b.textContent)]"""
    s0 = pg.evaluate(ST)
    pg.click(sel(P_RLH, 'co')); tick(pg, 400)
    s1 = pg.evaluate(ST)
    check(s1[0] == '[RLH]' and s1[1] == s0[1] and [x[1] for x in s1[2]] == [L1[0]] and s1[3] and set(s1[3]) == {'[RLH]'} and len(s0[2]) >= 4,
          f'[RLH] pressed: its chip says [RLH], the Feed only its line, the button pressed, Near You unchanged {s1} (before {len(s0[2])} rows)')
    pg.click(sel(P_RLH, 'co')); tick(pg, 400)
    s2 = pg.evaluate(ST)
    check(s2[0] == '' and len(s2[2]) == len(s0[2]) and not s2[3], f'pressed again: everything {s2[0]!r} {len(s2[2])}')
    pg.click(sel(P_BLDF, 'al')); tick(pg, 400)
    s3 = pg.evaluate(ST)
    check(s3[0] == '<CRTS>' and sorted(x[1] for x in s3[2] if not x[0]) == sorted([L1[0], L1[1]]) and sum(1 for x in s3[2] if x[0]) == 1 and set(s3[3]) == {'<CRTS>'},
          f'<CRTS> pressed: both of its corporations\' lines and the kill its pilots made, not the Lantern Bay line {s3}')
    pg.fill('[data-it-q]', '[bldf]'); tick(pg, 400)
    s4 = pg.evaluate(ST)
    check(sorted(x[1] for x in s4[2] if not x[0]) == [L1[1]] and sum(1 for x in s4[2] if x[0]) == 1 and set(s4[3]) == {'<CRTS>'}, f'[bldf] typed, the <CRTS> chip on: both apply (that corporation exactly, in that alliance); the pressed buttons follow the chips {s4}')
    pg.fill('[data-it-q]', ''); pg.evaluate("() => { it.fl = []; itRender(true); }"); tick(pg, 400)
    q0 = pg.evaluate("() => [[...document.querySelectorAll('#intelPanel .it-fchips .it-fc .tk')].map(t => t.textContent).join(' '), document.getElementById('tabIntel').style.display]")
    pg.click(sel(P_RLH, 'st')); tick(pg, 400)
    q1 = pg.evaluate("() => [[...document.querySelectorAll('#intelPanel .it-fchips .it-fc .tk')].map(t => t.textContent).join(' '), document.getElementById('tabIntel').style.display]")
    check(q0 == q1 == ['', q0[1]], f'the standing pressed: nothing happens {q0} {q1}')
    # build queue 076: the ticker menu
    MENU = """() => { const m = document.querySelector('.ctx-menu'); if(!m) return null; const r = m.getBoundingClientRect();
      return {n: document.querySelectorAll('.ctx-menu').length, role: m.getAttribute('role'), head: (m.querySelector('.it-rp-mh') || {}).textContent || '',
        items: [...m.querySelectorAll('button[role=menuitem]')].map(b => b.textContent), focus: document.activeElement && document.activeElement.closest('.ctx-menu') ? document.activeElement.textContent : '',
        inside: r.left >= 0 && r.top >= 0 && r.right <= innerWidth && r.bottom <= innerHeight, pos: getComputedStyle(m).position}; }"""
    FOC = "() => { const a = document.activeElement; return a && a.dataset ? (a.dataset.itGrp || '') : ''; }"
    FL = "() => [...document.querySelectorAll('#intelPanel .it-fchips .it-fc .tk')].map(t => t.textContent).join(' ')"
    rlh = pg.evaluate("(name) => [...document.querySelectorAll('#itFeedList .it-chip.p')].find(x => x.querySelector('.nm').textContent === name).querySelector('.grp.co').dataset.itGrp", P_RLH)
    pg.click(sel(P_RLH, 'co'), button='right'); tick(pg, 300)
    m1 = pg.evaluate(MENU); f1 = pg.evaluate(FL)
    check(m1 and m1['n'] == 1 and m1['role'] == 'menu' and 'Red Ledger Holdings' in m1['head'] and '[RLH]' in m1['head']
          and m1['items'] == ['Show only this corporation in the Feed', 'Open in the Group Analyzer'] and m1['focus'] == m1['items'][0] and m1['inside'] and m1['pos'] == 'fixed' and f1 == '',
          f'a right-click on [RLH]: a menu with its name and ticker and two items, the first focused, inside the window; nothing filtered {m1} {f1!r}')
    pg.keyboard.press('ArrowDown'); tick(pg, 100)
    m2 = pg.evaluate(MENU)
    pg.keyboard.press('Escape'); tick(pg, 200)
    check(m2 and m2['focus'] == 'Open in the Group Analyzer' and pg.evaluate(MENU) is None and pg.evaluate(FOC) == rlh, f'ArrowDown moves to the next item; Esc closes it, the focus back on [RLH] {m2}')
    pg.click(sel(P_RLH, 'co'), button='right'); tick(pg, 300)
    pg.click('.ctx-menu button[role=menuitem] >> nth=0'); tick(pg, 400)
    f2 = pg.evaluate(FL)
    pg.click(sel(P_RLH, 'co'), button='right'); tick(pg, 300)
    m3 = pg.evaluate(MENU)
    pg.mouse.click(5, 5); tick(pg, 200)
    m4 = pg.evaluate(MENU)
    check(f2 == '[RLH]' and m3 and m3['items'][0] == 'Take this filter off the Feed' and m4 is None,
          f'its first item filters the Feed as a plain press; with the filter on it reads "Take this filter off the Feed"; a press outside closes it {f2!r} {m3} {m4}')
    pg.evaluate("() => { it.fl = []; itRender(true); }"); tick(pg, 300)
    pg.click(sel(P_RLH, 'co'), button='right'); tick(pg, 300)
    pg.evaluate("() => window.dispatchEvent(new Event('scroll'))"); tick(pg, 200)
    sc0 = pg.evaluate(MENU)
    pg.evaluate("() => { document.body.style.paddingTop = '40px'; window.dispatchEvent(new Event('scroll')); }"); tick(pg, 200)
    sc1 = pg.evaluate(MENU); pg.evaluate("() => { document.body.style.paddingTop = ''; ctxMenuClose(false); }")
    check(sc0 is not None and sc1 is None, f'a scroll that leaves its ticker in place keeps it; one that moves the ticker closes it {bool(sc0)} {sc1}')
    # the alliance's "Open in the Group Analyzer" (Near You has no tickers since layout D: its rows show pilot names, an opened row the
    # lines as typed; the menu is the Feed's)
    crts = pg.evaluate("(name) => [...document.querySelectorAll('#itFeedList .it-chip.p')].find(x => x.querySelector('.nm').textContent === name).querySelector('.grp.al').dataset.itGrp", P_BLDF)
    pg.click(sel(P_BLDF, 'al'), button='right'); tick(pg, 300)
    m5 = pg.evaluate(MENU)
    pg.click('.ctx-menu button[role=menuitem] >> nth=1'); tick(pg, 800)
    g5 = pg.evaluate("() => [document.getElementById('tabGroup').style.display !== 'none', gd.g ? `${gd.g.kind}:${gd.g.id}` : '', location.hash, gd.g ? gd.g.name : '']")
    check(m5 and m5['items'] == ['Show only this alliance in the Feed', 'Open in the Group Analyzer'] and g5[:3] == [True, crts, '#' + crts.replace(':', '=')] and g5[3] == 'Crimson Tide Syndicate',
          f'<CRTS>: the alliance\'s menu; "Open in the Group Analyzer" opens it there with its name, the address its link {m5} {g5}')
    pg.evaluate("() => switchTab('intel')"); tick(pg, 500)
    # without hover (a phone): a press and hold opens it; the tap that ends it does nothing else; a short tap still arms the chip
    pg.set_viewport_size({'width': 390, 'height': 900}); pg.evaluate("() => { window.__nh = itNoHover; window.itNoHover = () => true; it.armed = null; itRenderLists(); }"); tick(pg, 300)
    TOUCH = """async ([name, ms, android, swap]) => { let b = [...document.querySelectorAll('#itFeedList .it-chip.p')].find(x => x.querySelector('.nm').textContent === name).querySelector('.grp.co');
      // 099 (dscan-backlog-13, LESSON #115, #195): this case flaked under load with {'open': 0, 'armed': False}: a redraw of Intel's list inside the
      // hold replaced the pressed button and the page's hold gave up (fixed in the page, itGrpHoldFind; the swap case below). Here: press a chip
      // that has stopped moving, as a person does, and for a hold wait for the menu itself (the page's state), not a fixed 650 ms.
      const frame = () => new Promise(r => requestAnimationFrame(() => r()));
      b.scrollIntoView({block: 'center'}); let last = '';
      for(let i = 0; i < 120; i++){ await frame(); const q = b.getBoundingClientRect(), k = q.left + ',' + q.top; if(k === last) break; last = k; }
      const r = b.getBoundingClientRect(), o = {bubbles: true, cancelable: true, pointerType: 'touch', isPrimary: true, clientX: r.left + 4, clientY: r.top + 4};
      b.dispatchEvent(new PointerEvent('pointerdown', o));
      if(swap) setTimeout(() => { const c = b.closest('.it-chip'); c.outerHTML = c.outerHTML; }, 200);   // LESSON #195: the list redrawn under the finger
      if(android){ await new Promise(r => setTimeout(r, 200)); b.dispatchEvent(new MouseEvent('contextmenu', {bubbles: true, cancelable: true, clientX: o.clientX, clientY: o.clientY})); }
      if(ms > IT_GRP_HOLD_MS){ const t0 = performance.now(); while(!document.querySelector('.ctx-menu') && performance.now() - t0 < 5000) await frame(); await frame(); }
      else await new Promise(r => setTimeout(r, ms));
      const n = document.querySelectorAll('.ctx-menu').length;
      if(!b.isConnected) b = document.elementFromPoint(o.clientX, o.clientY).closest('button[data-it-grp]') || b;   // the release lands on what is under the finger now
      b.dispatchEvent(new PointerEvent('pointerup', o)); b.dispatchEvent(new MouseEvent('click', {bubbles: true, cancelable: true, detail: 1, clientX: o.clientX, clientY: o.clientY}));
      await new Promise(r => setTimeout(r, 100));
      const c = b.isConnected ? b.closest('.it-chip') : [...document.querySelectorAll('#itFeedList .it-chip.p')].find(x => x.querySelector('.nm').textContent === name);
      return {open: n, after: document.querySelectorAll('.ctx-menu').length, armed: !!(c && c.classList.contains('armed')), fl: [...document.querySelectorAll('#intelPanel .it-fchips .it-fc .tk')].map(t => t.textContent).join(' ')}; }"""
    t1 = pg.evaluate(TOUCH, [P_RLH, 650, False])
    pg.evaluate("() => ctxMenuClose(false)"); tick(pg, 100)
    t2 = pg.evaluate(TOUCH, [P_RLH, 100, False])
    pg.evaluate("() => { it.armed = null; itRenderLists(); }"); tick(pg, 200)
    t3 = pg.evaluate(TOUCH, [P_RLH, 650, True])
    pg.evaluate("() => ctxMenuClose(false)"); tick(pg, 100)
    pg.evaluate("() => { it.armed = null; document.querySelectorAll('#intelPanel .it-chip.armed').forEach(x => x.classList.remove('armed')); }"); tick(pg, 200)   # t3 left its chip armed
    t4 = pg.evaluate(TOUCH, [P_RLH, 650, False, True])   # LESSON #195: the chip replaced 200 ms into the hold (a redraw): the menu still opens, its tap still eaten
    pg.evaluate("() => ctxMenuClose(false)"); tick(pg, 100)
    check(t4['open'] == 1 and t4['after'] == 1 and not t4['armed'] and t4['fl'] == '', f'without hover: the list redrawn during a hold (a line arrived): the menu still opens on the same chip, its ending tap does nothing else {t4}')
    check(t1['open'] == 1 and t1['after'] == 1 and not t1['armed'] and t1['fl'] == '' and t2['open'] == 0 and t2['armed'] and t2['fl'] == ''
          and t3['open'] == 1 and t3['after'] == 1 and t3['fl'] == '',
          f'without hover: a press and hold opens the menu and its ending tap does nothing else; a short tap arms the chip; Android\'s contextmenu during a hold: one menu {t1} {t2} {t3}')
    pg.evaluate("() => { window.itNoHover = window.__nh; it.armed = null; }"); pg.set_viewport_size({'width': 1440, 'height': 1000}); pg.evaluate("() => itRenderLists()"); tick(pg, 300)
    # reduced motion: no transitions
    pg.emulate_media(reduced_motion='reduce'); tick(pg, 100)
    rm = pg.evaluate("(name) => { const c = [...document.querySelectorAll('#itFeedList .it-chip.p')].find(x => x.querySelector('.nm').textContent === name); return [getComputedStyle(c).transitionDuration, getComputedStyle(c.querySelector('.grp')).transitionDuration]; }", P_RLH)
    pg.emulate_media(reduced_motion='no-preference')
    check(all(set(x.split(', ')) == {'0s'} for x in rm), f'reduced motion: no transitions {rm}')
    # without hover: first tap shows the parts, the second acts, elsewhere puts it back
    pg.set_viewport_size({'width': 390, 'height': 900}); pg.evaluate("() => { window.__nh = itNoHover; window.itNoHover = () => true; itRenderLists(); }"); tick(pg, 300); it_feed(pg); tick(pg, 200)
    pg.click(sel(P_RLH, 'co')); tick(pg, 300)
    p1 = pg.evaluate("(name) => [[...document.querySelectorAll('#intelPanel .it-fchips .it-fc .tk')].map(t => t.textContent).join(' '), [...document.querySelectorAll('#itFeedList .it-chip.p')].find(x => x.querySelector('.nm').textContent === name).classList.contains('armed'), getComputedStyle([...document.querySelectorAll('#itFeedList .it-chip.p')].find(x => x.querySelector('.nm').textContent === name)).outlineColor]", P_RLH)
    pg.evaluate("() => itRenderLists()"); tick(pg, 200)   # the lists redraw as lines arrive: the chip stays shown
    pr = pg.evaluate("(name) => { const c = [...document.querySelectorAll('#itFeedList .it-chip.p')].find(x => x.querySelector('.nm').textContent === name); return [c.classList.contains('armed'), getComputedStyle(c).outlineColor]; }", P_RLH)
    pg.click(sel(P_RLH, 'co')); tick(pg, 400)
    p2 = pg.evaluate("() => [...document.querySelectorAll('#intelPanel .it-fchips .it-fc .tk')].map(t => t.textContent).join(' ')")
    pg.click(sel(P_RLH, 'co')); tick(pg, 400)   # still shown (kept across the redraw): off at once
    pg.click(sel(P_BLDF, 'co')); tick(pg, 200); pg.click('#itFeedList', position={'x': 3, 'y': 3}); tick(pg, 200)
    p3 = pg.evaluate("() => [[...document.querySelectorAll('#intelPanel .it-fchips .it-fc .tk')].map(t => t.textContent).join(' '), document.querySelectorAll('#itFeedList .it-chip.armed').length]")
    ow = pg.evaluate("() => document.documentElement.scrollWidth")
    nh = pg.evaluate("() => Math.max(...[...document.querySelectorAll('#itFeedList .it-chip .nm')].map(n => Math.round(n.getBoundingClientRect().height / (parseFloat(getComputedStyle(n).fontSize) * 1.25))))   // lines (a flex item's text gives one rect however many lines)")
    check(p1[:2] == ['', True] and p1[2] != 'rgba(0, 0, 0, 0)' and pr[0] and pr[1] != 'rgba(0, 0, 0, 0)' and p2 == '[RLH]' and p3 == ['', 0] and ow <= 390 and nh == 1,
          f'without hover: the first tap shows the parts only, the second filters, a tap elsewhere puts it back; 390 px fits, every name on one line (the groups wrap instead) {p1} {pr} {p2!r} {p3} {ow} {nh}')
    pg.evaluate("() => { window.itNoHover = window.__nh; }"); pg.set_viewport_size({'width': 1440, 'height': 1000}); pg.evaluate("() => itRenderLists()"); it_feed(pg); tick(pg, 300)
    # the name: the Pilot Analyzer
    pg.click(sel(P_BLDF, 'nmb')); tick(pg, 800)
    pa = pg.evaluate("() => [document.getElementById('tabPilot').style.display !== 'none', document.getElementById('tabIntel').style.display === 'none']")
    check(pa == [True, True], f'the name: the Pilot Analyzer {pa}')
    check(not errs, f'no page errors {errs[:3]}')
    b.close()
'''
exec(compile(_src + _tail, 'pilot_chip_check.py', 'exec'), _ns)
print(f"FAILURES: {_ns['fails']}")
sys.exit(1 if _ns['fails'] else 0)
