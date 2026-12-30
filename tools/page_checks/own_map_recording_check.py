"""Where your jumps are recorded, and the map the page opens on (build queue 113; Project doc roadmap/own-map-recording-plan.md, parts B and C; mockup
Claude outputs/own_map_recording_mockup.html). The owner: "we need to give the user the option of not having their local map record new systems while
another map is in front (like a shared map).", "any harm in allowing a shared map to be the default someone loads?"

    python3 -I tools/page_checks/own_map_recording_check.py [index.html]   -> 'FAILURES: N' (must be 0)     (--fast skips the mutants)

The map server is the real one (server/worker.mjs under node: shared_map_check.py's harness and its stand-ins); made-up characters. Cases:
  off     a shared map in front, the switch off (as for everyone at first): k → J, J → J, a first reading in a hole, a late one, a docked one, a tracked
          alt's: tvWhChain and tvWhMarks byte for byte the same; the shared map gets each jump once; your place is followed; the jump you made is shown
  on      the switch on: your own map gets them too; the setting kept after a reload
  own     your own map in front: recorded, whatever the switch says
  missed  a jump the shared map can't take: the line, why (Track off, not shown there, a Viewer, offline, no login), the count, one jump seen by the log
          and by EVE once, a passing message over it, closed, gone with a saved jump, with the switch and with another map; a drawn route named
  open    the page opens on the last map in front, connected, on the tab it would show anyway; your own after your own; not a map you left, nor with no
          saved character; an invite link wins
Mutants, each must fail; no page errors; 390 px: the line and its × (44 px) inside the map, no sideways scroll.
"""
import sys, os, re, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
_S = open(os.path.join(HERE, 'shared_map_check.py'), encoding='utf-8').read()
exec(compile(_S[:_S.index('\ndef cases(b):')], 'shared_map_check (its harness)', 'exec'))
from playwright.sync_api import sync_playwright

SEED = """([sel, chars, toks, track]) => {
  chTrkPump = () => {};
  ch.idx = chars.map(id => ({id, name: 'Mk Pilot ' + id, st: 'ok', scp: []}));
  sso.who = {id: sel, name: 'Mk Pilot ' + sel}; window.__tok = toks[sel]; window.ssoAccess = async () => window.__tok;
  window.chAccess = async (id) => { if(!toks[id]) throw new Error('no token'); return toks[id]; };
  sh.track = new Set(track); sh.auth = null; sh.mine = null; whSpace = () => {};
  window.__t = Date.now() - 600000; window.seen = (id, o = {}) => { window.__t += 5000; whSeen(id, window.__t, o.docked, o.who || sel, o.cut ? window.__t - 5000 : 0); };
}"""
OWNK = "() => ['tvWhChain', 'tvWhMarks'].map(k => localStorage.getItem(k)).join('|')"
QUIET = "() => { document.querySelector('.wh-msg').textContent = ''; }"
MISS = "() => { const e = document.querySelector('.sh-miss'); return e && getComputedStyle(e).display !== 'none' ? e.querySelector('span').textContent : ''; }"
def seed(pg, sel, chars, track): pg.evaluate(SEED, [sel, chars, {str(c): BR.token(c) for c in chars}, track])
def links(pg): return pg.evaluate("() => whS.st.links.map(l => [Math.min(l.a, l.b), Math.max(l.a, l.b)].join('-')).sort()")
def pair(a, b): return f'{min(a, b)}-{max(a, b)}'
def share(pg, ids):   # on the map in front, tracked or not, without the card
    pg.evaluate("(ids) => { const m = shFront(); shShareSet(m.id, ids, false); shClose(m); shConnect(m); }", ids); live(pg, 6000)
    until(pg, "(n) => Array.isArray(shFront().you) && shFront().you.length === n", 5000, len(ids)); pg.evaluate("() => whPopClose()")
def own_links(pg): return [pair(l['a'], l['b']) for l in json.loads(pg.evaluate("localStorage.getItem('tvWhChain')") or '{"links": []}')['links']]

def cases(b, w=1440, parts=('off', 'missed', 'open')):
    errs = []; ph = w < 600; tag = f'{w} px, '
    ctx, pg = page(b, A, w=w, h=844 if ph else 1000, touch=ph, errs=errs); ev = pg.evaluate
    J = ev("whTable().ids.filter(whIsJ).slice(10, 22)"); K = ev("whIdOf('Jita')"); K2 = ev("whIdOf('Amarr')")
    seed(pg, A, [A, B], [A, B]); wh(pg)
    ev("([k, j]) => { seen(k); seen(j); whMk(j).st = 'home'; whMkSave(); }" if ev("typeof whMk === 'function'") else "([k, j]) => { seen(k); seen(j); whS.mk[j] = {st: 'home'}; whMkSave(); }", [K, J[0]])
    check(own_links(pg) == [pair(K, J[0])], tag + f'your own map in front records as before ({own_links(pg)})')
    mid = create(pg, 'Mk Recording'); share(pg, [A]); own = ev(OWNK)
    jump = "([a, b, id]) => { window.__t += 5000; if(id === sso.who.id) whSeen(b, window.__t, false, id); shTrkJump(a, b, window.__t, id); }"   # as the reader does: your place, then the tracked jump
    if 'off' in parts:
        n = len(BR.sent)
        ev(jump, [J[0], J[1], A]); ev(jump, [J[1], J[2], A]); ev("([a, b]) => { shTrkJump(a, b, window.__t + 1, sso.who.id); }", [J[1], J[2]])   # the same jump from the log and from EVE
        live(pg); ln = [pair(o['a'], o['b']) for o in ops_sent(n) if o['op'] == 'link+']
        check(ln == [pair(J[0], J[1]), pair(J[1], J[2])] and links(pg) == sorted(ln), tag + f'off: the shared map gets each jump once ({ln})')
        r = ev("() => [whS.last, whS.sel]"); check(r == [J[2], J[2]], tag + f'off: your place is followed, the new system in focus ({r})')
        ev("(j) => seen(j, {docked: true})", J[3]); ev("(j) => { whYouNew(); seen(j); }", J[4]); ev("(j) => seen(j, {cut: true})", J[5])
        ev("([p, j, id]) => { const now = Date.now(); ch.live.set(id, {id, on: true, sys: p, seen: now - 9000, sysAt: now - 9000, onAt: now}); chLiveApply({id, on: true, sys: j, seen: now, sysAt: now, onAt: now, cut: now - 9000}); }", [J[6], J[7], B])
        ev(jump, [J[6], J[7], B])   # a tracked alt that isn't on the shared map
        check(ev(OWNK) == own, tag + 'off: a docked, a first and a late reading, an alt: tvWhChain and tvWhMarks byte for byte the same')
        ev("() => { sh.miss = null; shMissPaint(); }")
        sw = "() => { const e = document.querySelector('[data-wh-sw=\"recown\"]'); e.checked = !e.checked; e.dispatchEvent(new Event('change', {bubbles: true})); return JSON.parse(localStorage.getItem('tvWhRecOwn')); }"
        check(ev("whRecOwn()") is False and ev(sw) == {'v': 1, 'on': True}, tag + 'the switch starts off; on, it is kept')
        ev("(j) => { whS.last = j; }", J[2]); n = len(BR.sent); ev(jump, [J[2], J[8], A]); live(pg)
        ln = [pair(o['a'], o['b']) for o in ops_sent(n) if o['op'] == 'link+']
        check(pair(J[2], J[8]) in own_links(pg) and ln == [pair(J[2], J[8])], tag + f'on: both maps get it ({ln})')
        ev(sw); own = ev(OWNK)
    if 'missed' in parts:
        ev("(j) => { whS.last = j; sh.missed = new Map(); shMissOff(); }", J[1])
        ev(QUIET); ev("() => sh.track.delete(sso.who.id)"); ev("(j) => { seen(j); seen(j); }", J[2]); t1 = ev(MISS)
        ev("(j) => seen(j)", J[9]); t2 = ev(MISS)
        check('A jump wasn’t saved: Track is off for Mk Pilot 9001' in t1 and '2 jumps weren’t saved: ' in t2 and ev(OWNK) == own, tag + f'Track off: the line, then the count, your own map untouched ({t1!r}, {t2!r})')
        ev("() => { whMsg('passing'); }"); mid_ = ev(MISS); ev("() => { document.querySelector('.wh-msg').textContent = ''; }"); check(mid_ == '' and ev(MISS) == t2, tag + 'a passing message goes over it, and it is back after')
        box = ev("() => { const m = document.querySelector('.sh-miss').getBoundingClientRect(), x = document.querySelector('.wh-box').getBoundingClientRect(), c = document.querySelector('.sh-miss .x-close').getBoundingClientRect(); return [m.left >= x.left && m.right <= x.right && m.bottom <= x.bottom, c.width, document.documentElement.scrollWidth <= innerWidth]; }")
        check(box[0] and box[2] and (not ph or box[1] >= 44), tag + f'the line and its × inside the map ({box})')
        ev("() => { itm.pinned.add(whIdOf('Jita')); shMissPaint(); }"); tr = ev(MISS); ev("() => { itm.pinned.clear(); shMissPaint(); }")
        check('Your drawn route can’t go on' in tr, tag + f'with a route drawn, it says the route can\'t go on ({tr!r})')
        pg.click('.sh-miss .x-close'); ev("([a, b]) => shTrkJump(a, b, Date.now(), 9001)", [J[2], J[9]]); check(ev(MISS) == '', tag + 'its × closes it, and EVE reporting that jump again doesn\'t bring it back')
        ev("() => sh.track.add(sso.who.id)"); ev("([a, b]) => { shTrkJump(a, b, Date.now(), 9002); shTrkJump(a, b, Date.now(), 9002); }", [J[6], J[7]]); t = ev(MISS)
        check('A jump wasn’t saved: Mk Pilot 9002 isn’t shown on Mk Recording' in t, tag + f'an alt not on the map; the log and EVE seeing one jump count once ({t!r})')
        ev(jump, [J[9], J[10], A]); live(pg); t = ev(MISS); check('Mk Pilot 9002' in t and t.startswith('A jump'), tag + f'another character\'s saved jump leaves the line ({t!r})')
        ev("([a, b]) => { sh.track.delete(9001); shMiss(9001, a, b); sh.track.add(9001); }", [J[10], J[11]]); t = ev(MISS); check(t.startswith('2 jumps') and 'Track is off for Mk Pilot 9001' in t, tag + f'two characters\' jumps, the newest reason ({t!r})')
        ev(jump, [J[10], J[11], A]); live(pg); t = ev(MISS); ev("() => shMissOff(9002)"); check(t.startswith('A jump') and 'Mk Pilot 9002' in t and ev(MISS) == '', tag + f'a saved jump takes its own away ({t!r})')
        why = lambda js: ev("([js, a, b]) => { const m = shFront(), k = {role: m.role, conn: m.conn, why: m.why}; shMissOff(); eval(js); shTrkJump(a, b, Date.now(), js.includes('9003') ? 9003 : 9001); Object.assign(m, k); return document.querySelector('.sh-miss').textContent; }", [js, J[10], J[11]])
        T = [why("m.role = 'viewer'"), why("m.conn = 'off'"), why("m.why = 'refused'; m.conn = 'off'"), why("'9003'")]
        check('you’re a Viewer on Mk Recording' in T[0] and 'Mk Recording is offline' in T[1] and 'refused you' in T[2] and 'has no EVE login here' in T[3], tag + f'why: a Viewer, offline, refused, no login ({T})')
        ev("() => { whRecSet(true); }"); ev("() => { const e = document.querySelector('[data-wh-sw=\"recown\"]'); e.checked = true; e.dispatchEvent(new Event('change', {bubbles: true})); }"); q = ev(MISS); ev("() => { whRecSet(false); }")
        ev("([a, b]) => shTrkJump(a, b, Date.now(), 9002)", [J[6], J[7]]); q2 = ev(MISS); ev("() => shSwitch('')"); check(q == '' and q2 and ev(MISS) == '', tag + 'the switch turned on, or another map in front, takes it away'); ev("(id) => shSwitch(id)", mid); live(pg); check(ev(MISS) == '', tag + 'and it is not back with the map')
    if 'open' in parts:
        ch = {'v': 1, 'chars': [{'id': A, 'name': 'Mk Pilot 9001', 'st': 'ok', 'scp': [], 'chk': int(time.time() * 1000)}]}
        ev("(c) => { localStorage.setItem('tvChars', JSON.stringify(c)); localStorage.setItem('dscanSide', JSON.stringify({pilot: {id: 9001, name: 'Mk Pilot 9001'}, friendly: [], hostile: []})); }", ch)
        pg.goto('http://localhost:8000/'); pg.wait_for_timeout(600); r = ev("() => [sh.front, shFront() && shFront().name, whTabNow()]")
        check(r[0] == mid and r[1] == 'Mk Recording' and r[2] != 'wh', tag + f'the page opens on the last map in front, on its usual tab ({r})')
        n = ev("() => [!!sso.who, shFront().conn, shFront().why]"); check(n[1] != 'off' or n[2] not in ('', 'login', 'origin'), tag + f'and connects at load (its login has no token here) ({n})')
        ev("() => { const S = JSON.parse(localStorage.getItem('tvWhShare')); S.maps = {}; localStorage.setItem('tvWhShare', JSON.stringify(S)); }"); pg.goto('http://localhost:8000/'); pg.wait_for_timeout(500); check(ev('sh.front') == mid and not errs, tag + f'a map you never answered for: no error at load ({errs[:2]})')
        r = ev("""async (id) => { shSwitch(''); whPut('tvWhFront', {v: 1, id}); const c0 = shConnect, L = [], r0 = sso.retP; let go; sso.retP = new Promise(f => { go = f; }); shConnect = (m) => { L.push(m.id === id); m.conn = 'off'; m.why = 'login'; };
          try{ shFrontOpen(); const n = L.length; go(); await new Promise(f => setTimeout(f, 30)); return [n, L.length]; }finally{ shConnect = c0; sso.retP = r0; } }""", mid)
        check(r == [1, 2], tag + f'the login finished after the page opened: it connects again ({r})')
        ev("() => shSwitch('')"); pg.goto('http://localhost:8000/'); pg.wait_for_timeout(500); check(ev("sh.front") == '', tag + 'your own map after your own')
        ev("(id) => shSwitch(id)", mid); ev("() => localStorage.setItem('tvChars', JSON.stringify({v: 1, chars: []}))"); pg.goto('http://localhost:8000/'); pg.wait_for_timeout(500)
        check(ev("sh.front") == '', tag + 'no saved character: your own')
        ev("([c, id]) => { localStorage.setItem('tvChars', JSON.stringify(c)); localStorage.setItem('tvWhFront', JSON.stringify({v: 1, id})); const L = JSON.parse(localStorage.getItem('tvWhShList')); window.__L = localStorage.getItem('tvWhShList'); L.maps = []; localStorage.setItem('tvWhShList', JSON.stringify(L)); }", [ch, mid])
        keep = ev("window.__L"); pg.goto('http://localhost:8000/'); pg.wait_for_timeout(500); check(ev("sh.front") == '', tag + 'a map no longer in your list: your own')
        other = 'ab' * 32; ev("([L, id]) => { localStorage.setItem('tvWhShList', L); localStorage.setItem('tvWhFront', JSON.stringify({v: 1, id})); }", [keep, mid]); pg.goto('http://localhost:8000/#whmap=' + other); pg.wait_for_timeout(600)
        check(ev("sh.front") == other, tag + 'an invite link in the address wins')
    check(not errs, tag + f'no page errors {errs[:3]}'); ctx.close()

MUTANTS = [
    ('your own map records behind a shared one', "&& !whRecOwn()); }", "&& false); }", ('off',)),
    ('a jump written to the map in front by your place', "&& !docked){ if(!off){ whAddSys(prev, t);", "&& !docked){ if(true){ whAddSys(prev, t);", ('missed',)),
    ('a late reading adds its system', "&& whIsJ(e.sys) && !shOwnOff()) shOnOwn(", "&& whIsJ(e.sys)) shOnOwn(", ('off',)),
    ('a tracked jump on your own map too', "  if(!off) shOnOwn(() => { whAddSys(a, t);", "  shOnOwn(() => { whAddSys(a, t);", ('off',)),
    ('the new system not in focus', "if(whIsJ(b)) S.sel = b;", "", ('off',)),
    ('the switch does nothing', "{ whRecSet(f.checked); if(f.checked) shMissOff(); return; }", "{ return; }", ('off',)),
    ('no line for an untracked jump', "else if(!shTrack().has(who)) shMiss(who, prev, id);", "", ('missed',)),
    ('one jump counted twice', ".get(id) === key) return;", ".get(id) === 0) return;", ('missed',)),
    ('the line stays after a saved jump', "whAddLink(a, b, t); whSave(); shMissOff(id);", "whAddLink(a, b, t); whSave();", ('missed',)),
    ('the line stays with another map', "whPut('tvWhFront', {v: 1, id}); shMissOff();", "whPut('tvWhFront', {v: 1, id});", ('missed', 'keep')),
    ('another character\'s jump clears the line', "whSave(); shMissOff(id);", "whSave(); shMissOff();", ('missed',)),
    ('no word on the drawn route', "const lost = itInJ() && itm.pinned.size", "const lost = false && itm.pinned.size", ('missed',)),
    ('a Viewer not said', "m.role === 'viewer' ? `you’re a Viewer", "false ? `you’re a Viewer", ('missed',)),
    ('refused not said', "const why = m.why === 'refused' ?", "const why = false ?", ('missed',)),
    ('no EVE login not said', ": !chOf(id) ? `${nm} has no EVE login here", ": false ? `${nm} has no EVE login here", ('missed',)),
    ('not connected after the login', "if(m && m.why === 'login') shConnect(m); }).catch", "}).catch", ('open',)),
    ('a message under the line', ", .wh-msg:not(:empty) + .sh-miss{display:none;}", "{display:none;}", ('missed',)),
    ('always your own map at load', "shFrontOpen(); shTrackArm();", "shTrackArm();", ('open',)),
    ('a shared map with nobody logged in', "|| sh.front || !chList().length) return;", "|| sh.front) return;", ('open',)),
]

def main():
    global BR, fails
    fast = '--fast' in sys.argv
    with sync_playwright() as p:
        b = p.chromium.launch()
        for w in (1440, 390):
            BR = Bridge()
            try: cases(b, w)
            except Exception as ex: check(False, f'{w} px: stopped: {str(ex).splitlines()[0][:200]}')
            finally: BR.stop()
        real = fails
        for name, old, new, parts in ([] if fast else MUTANTS):
            if PAGE_SRC.count(old) != 1: print(f'FAIL mutant "{name}": its text is not in the page once'); real += 1; continue
            PAGE[0] = PAGE_SRC.replace(old, new); fails = 0; BR = Bridge()
            out = sys.stdout; sys.stdout = open(os.devnull, 'w')
            try:
                try: cases(b, 1440, parts)
                except Exception: fails += 1
            finally:
                sys.stdout.close(); sys.stdout = out; BR.stop()
            print(('ok   ' if fails else 'FAIL ') + f'mutant "{name}" fails the check')
            if not fails: real += 1
        fails = real; PAGE[0] = PAGE_SRC
        b.close()
    print(f'FAILURES: {fails}')
    sys.exit(1 if fails else 0)

if __name__ == '__main__':
    main()
