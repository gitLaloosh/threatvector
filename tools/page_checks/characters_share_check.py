"""Several characters, delivery 4a, the page side (build queue 107; Project doc roadmap/characters-d4a-plan.md section 9, cases C1-C9 and C12;
mockup Claude outputs/characters_d4a_mockup.html). The owner: G1-G10, H1-H5, J1-J2 (the plan's section 2), and at the build review "A" (a map
that refuses your selected character before you've answered for it shows only its card, with one line).

    python3 -I tools/page_checks/characters_share_check.py [index.html]   -> 'FAILURES: N' (must be 0)

The map server is the real one (server/worker.mjs under node, shared_map_check.py's harness and its stand-ins: CCP's login and ESI answered with
keys made for this run). Made-up characters only ("Mk Pilot 9001" ... and "Mk Local Only"); four saved in this browser, each with its own token
from the stand-in, the reader's readings stood in (ch.live). Never a live call. Cases, each with a mutant that must fail it:
  C1  a shared map with no answer comes in front: its panel opens on the card under the live line; hello shares nobody; nothing of yours in
      `here` before an answer (mutant: here sent at once);
  C2  the card lists every saved character whose login works and tracked Local-log-only ones, the selected one first; the Local-log-only one's
      switch is off and says why; an untracked one says it's on the list only, no position (mutant: tracked only);
  C3  Share with a tracked Member, an unlisted one, an untracked Admin and a logged-off one on: hello shares them all; the server shows the
      listed ones (you); here carries the tracked online one only, with its ship's type id (mutant: an untracked character sent with a place);
  C4  Not now: no card on the next visit; Change reopens it as saved (mutant: asked every visit);
  C5  the map's logged-off switch: off, a logged-off character isn't sent; on, it is, with on: false, without reconnecting (mutant: the switch
      ignored);
  C6  a reading in the same system (or a 304) changes nothing: here isn't sent again; a move is (mutant: at = the reading's time);
  C7  a shared character the server left out is "not on this map's list: left out" in On this map as (mutant: you ignored);
  C8  refused after answering (close 4003): no reconnect; the line, Try again and Change what I share (mutant: reconnect);
  C9  as Admin the card sits above the access list; an untracked Admin character shared by an unlisted selected one brings the list (J1)
      (mutant: the card under the list);
  A   the owner's A: refused before answering: only the card, with "Your selected character isn't on this map's list" (mutant: the old line);
  C12 1440 and 390 px: no sideways scroll with the card open; its switches' rows 44 px tall on a phone; no page errors.
"""
import sys, os, re, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
_S = open(os.path.join(HERE, 'shared_map_check.py'), encoding='utf-8').read()
exec(compile(_S[:_S.index('\ndef cases(b):')], 'shared_map_check (its harness)', 'exec'))
from playwright.sync_api import sync_playwright

E = 9007   # a tracked character known only from a Local log (made up)
SEED = """([sel, chars, toks, track, live, E]) => {
  chTrkPump = () => {};   // the reader stood in: its readings are set here
  ch.idx = chars.map(id => ({id, name: 'Mk Pilot ' + id, st: 'ok', scp: []}));
  sso.who = {id: sel, name: 'Mk Pilot ' + sel}; window.__tok = toks[sel]; window.ssoAccess = async () => window.__tok;
  window.chAccess = async (id) => { if(!toks[id]) throw new Error('no token'); return toks[id]; };
  sh.track = new Set(track); sh.auth = null; sh.mine = null;
  it.chars = new Map([[E, {id: E, name: 'Mk Local Only'}]]);
  const now = Date.now(); ch.live.clear();
  for(const [id, L] of live) ch.live.set(id, Object.assign({onAt: now, sysAt: now - 60000, seen: now}, L));
}"""
def seed(pg, sel, chars, track, live):
    toks = {str(c): BR.token(c) for c in chars}
    pg.evaluate(SEED, [sel, chars, toks, track, live, E])
def hellos(pg): return [m for m in map(json.loads, pg.evaluate("__wsSent")) if m.get('t') == 'hello']
def heres(pg): return [m for m in map(json.loads, pg.evaluate("__wsSent")) if m.get('t') == 'here']
def card(pg): return pg.evaluate("() => { const p = document.querySelector('.wh-pop[data-pop=\"live\"]'); return !!p && !p.hidden && !!p.querySelector('[data-sh-shr]'); }")
def rows(pg): return pg.evaluate("() => [...document.querySelectorAll('[data-pop=\"live\"] .sh-chs .sh-ch')].map(r => [r.querySelector('.ch-n').textContent, r.querySelector('.pp-fs').textContent, r.querySelector('[data-sh-shr]').disabled, r.querySelector('[data-sh-shr]').checked])")
def toggle(pg, cid): pg.click(f'[data-sh-shr="{cid}"]'); pg.wait_for_timeout(60)
def new_map(pg, name):
    wh(pg)
    if not pop_open(pg, 'maps'): pg.click('.wh-mapb'); pg.wait_for_timeout(120)
    if not pg.evaluate("!!document.querySelector('[data-sh-name]')"): pg.click('[data-sh="newform"]'); pg.wait_for_timeout(200)
    was = pg.evaluate("sh.front")
    pg.fill('[data-sh-name]', name); pg.click('[data-sh="new"]')
    until(pg, "(w) => !!sh.front && sh.front !== w", 6000, was); live(pg)
    return pg.evaluate("sh.front")

def cases(b, phone=True):
    errs = []
    ctx, pg = page(b, A, errs=errs, h=1300)
    j1, j2 = pg.evaluate("whTable().ids.filter(whIsJ)[10]"), pg.evaluate("whTable().ids.filter(whIsJ)[11]")
    LIVE = [[A, {'on': True, 'sys': j1, 'ship': 587, 'shipName': 'Mk Rifter'}], [B, {'on': True, 'sys': j2, 'ship': 588}],
            [C, {'on': True, 'sys': j1, 'ship': 589}], [D, {'on': False, 'sys': j1}]]
    seed(pg, A, [A, B, C, D], [A, B, D, E], LIVE)
    # ---- C1: no answer yet
    mid = new_map(pg, 'Mk Share test')
    h0 = hellos(pg)
    check(card(pg) and h0 and h0[-1].get('v') == 3 and h0[-1].get('share') == [] and not heres(pg),
          f'C1: a map with no answer opens its panel on the card; hello v3 shares nobody; nothing of yours in here ({h0[-1:] if h0 else None}, {len(heres(pg))} here)')
    pos = pg.evaluate("() => { const L = document.querySelector('[data-pop=\"live\"] .sh-live'), Cd = document.querySelector('[data-pop=\"live\"] [aria-label^=\"What you share\"]'), Ac = document.querySelector('[data-pop=\"live\"] [data-sh=\"addm\"]');"
                      " return [!!L && !!Cd && !!(L.compareDocumentPosition(Cd) & 4), !!Cd && !!Ac && !!(Cd.compareDocumentPosition(Ac) & 4)]; }")
    check(pos == [True, True], f'C9: the card right under the live line and above the access list (an Admin) ({pos})')
    # ---- C2: the rows
    R = rows(pg)
    nm = [r[0] for r in R]
    check(nm == ['Mk Pilot 9001', 'Mk Pilot 9002', 'Mk Pilot 9003', 'Mk Pilot 9004', 'Mk Local Only'] and R[4][2] and 'Local log only' in R[4][1]
          and 'Not tracked' in R[2][1] and not R[2][2] and not any(r[3] for r in R),
          f'C2: every saved character (yours first) and the tracked Local-log-only one, its switch off and saying why; the untracked one on the list only; all off ({R})')
    # the list: 9004 Member, 9003 Admin; 9002 not on it
    pg.evaluate("() => { const m = shFront(); shSend(m, {t: 'acl', kind: 'char', id: %d, role: 'member'}); shSend(m, {t: 'acl', kind: 'char', id: %d, role: 'admin'}); }" % (D, C))
    until(pg, "() => (shFront().acl || []).length >= 3")
    # ---- C3: Share
    n_ws = len(pg.evaluate("__wsArgs"))
    for cid in (A, B, C, D): toggle(pg, cid)
    pg.click('[data-sh="share-go"]'); pg.wait_for_timeout(300); live(pg, 6000)
    until(pg, "() => Array.isArray(shFront().you) && shFront().you.length === 3")
    h1 = hellos(pg)[-1]; you = pg.evaluate("shFront().you"); who = pg.evaluate("shFront().who.map(x => x.id)")
    until(pg, "() => __wsSent.some(x => x.includes('\"t\":\"here\"'))")
    hs = heres(pg)
    sent = hs[-1]['pilots'] if hs else None
    check(len(pg.evaluate("__wsArgs")) == n_ws + 1 and h1.get('share') == [A, B, C, D] and you == [A, C, D] and sorted(who) == [A, C, D]
          and sent == [{'id': A, 'name': 'Mk Pilot 9001', 'sys': j1, 'on': True, 'at': sent[0].get('at') if sent else 0, 'ship': 587}],
          f'C3: Share reconnects sharing all four; the server shows the listed ones; here: the tracked online one only, with its ship ({h1.get("share")}, {you}, {who}, {sent})')
    # ---- C7: On this map as
    t7 = pg.evaluate("(document.querySelector('[data-pop=\"live\"] .sh-you') || {}).textContent || ''")
    check('Mk Pilot 9002 (not on this map’s list: left out)' in t7 and 'Mk Pilot 9003 (no position: not tracked)' in t7 and not card(pg),
          f'C7: On this map as marks the one left out and the untracked one ({t7!r})')
    # ---- C5: the logged-off switch
    n_ws = len(pg.evaluate("__wsArgs")); nh = len(heres(pg))
    pg.click('.sh-you [data-sh="share-edit"]'); pg.wait_for_timeout(120)
    pg.click('[data-sh-shoff]'); pg.click('[data-sh="share-go"]'); pg.wait_for_timeout(300)
    hs = heres(pg); last = hs[-1]['pilots'] if hs else []
    check(len(pg.evaluate("__wsArgs")) == n_ws and len(hs) == nh + 1 and [(x['id'], x.get('on')) for x in last] == [(A, True), (D, False)],
          f'C5: the switch on: the logged-off one sent with on:false, without reconnecting ({[(x["id"], x.get("on")) for x in last]})')
    # ---- C6: an unchanged place isn't sent again; a move is
    nh = len(heres(pg))
    pg.evaluate("() => { const L = ch.live.get(%d); L.seen = Date.now(); L.onAt = Date.now(); shTrackHere(); }" % A); pg.wait_for_timeout(150)
    same = len(heres(pg)) - nh
    pg.evaluate("(j) => { const L = ch.live.get(%d); L.sys = j; L.sysAt = Date.now(); L.seen = Date.now(); shTrackHere(); }" % A, j2); pg.wait_for_timeout(150)
    moved = len(heres(pg)) - nh
    check(same == 0 and moved == 1, f'C6: a reading in the same system sends nothing; a move sends once ({same}, {moved})')
    # ---- C4: Not now, then no card; Change reopens it as saved
    mid2 = new_map(pg, 'Mk Second')
    c4a = card(pg)
    pg.click('[data-sh="share-no"]'); pg.wait_for_timeout(150)
    saved = pg.evaluate("(id) => shShareOf(id)", mid2)
    pg.evaluate("() => whPopClose()"); pg.click('.wh-mapb'); pg.wait_for_timeout(120); pg.click(f'.sh-mapi[data-sh-open="{mid}"]'); live(pg)
    pg.evaluate("() => whPopClose()"); pg.click('.wh-mapb'); pg.wait_for_timeout(120); pg.click(f'.sh-mapi[data-sh-open="{mid2}"]'); live(pg)
    c4b = pop_open(pg, 'live')
    open_pop(pg, 'live'); pg.click('.sh-you [data-sh="share-edit"]'); pg.wait_for_timeout(120)
    R4 = rows(pg)
    check(c4a and saved == {'ids': [], 'off': False} and not c4b and R4 and not any(r[3] for r in R4) and pg.evaluate("document.querySelector('[data-sh=\"share-no\"]').textContent") == 'Cancel',
          f'C4: Not now keeps an empty answer; no card on the next visit; Change reopens it as saved, with Cancel ({c4a}, {saved}, {c4b})')
    pg.click('[data-sh="share-no"]'); pg.wait_for_timeout(100)
    # ---- C8: refused after answering
    pg.evaluate("() => whPopClose()"); pg.click('.wh-mapb'); pg.wait_for_timeout(120); pg.click(f'.sh-mapi[data-sh-open="{mid}"]'); live(pg)
    open_pop(pg, 'live'); pg.click('.sh-you [data-sh="share-edit"]'); pg.wait_for_timeout(120)
    for cid in (A, C, D): toggle(pg, cid)   # only 9002 (not on the list) left on
    pg.click('[data-sh="share-go"]')
    until(pg, "() => shFront().why === 'refused'", 5000)
    n_ws = len(pg.evaluate("__wsArgs")); pg.wait_for_timeout(3000)
    t8 = pg.evaluate("document.querySelector('[data-pop=\"live\"] [data-sh-body]').innerText")
    check(len(pg.evaluate("__wsArgs")) == n_ws and pg.evaluate("shFront().timer") == 0 and 'None of the characters you share here' in t8
          and pg.evaluate("!!document.querySelector('[data-sh=\"retry\"]') && !!document.querySelector('[data-sh-body] [data-sh=\"share-edit\"]')"),
          f'C8: refused: no reconnect; the line, Try again and Change what I share ({t8[:80]!r})')
    pg.click('[data-sh-body] [data-sh="share-edit"]'); pg.wait_for_timeout(120); toggle(pg, A); pg.click('[data-sh="share-go"]'); live(pg, 6000)
    check(pg.evaluate("shFront().conn") == 'live', 'C8: Change what I share, then Share: live again')
    # ---- A and J1: another browser, its selected character not on the list
    errs2 = []
    ctx2, pg2 = page(b, B, errs=errs2, h=1300, url='http://localhost:8000/#whmap=' + mid)
    seed(pg2, B, [B, C], [], [])
    pg2.evaluate("() => shLinkOpen()")
    until(pg2, "() => shFront() && shFront().why === 'refused'", 6000)
    pg2.wait_for_timeout(200)
    ta = pg2.evaluate("() => { const b = document.querySelector('[data-pop=\"live\"] [data-sh-body]'); return b ? b.innerText : ''; }")
    check(card(pg2) and 'Your selected character isn’t on this map’s list' in ta and 'None of the characters' not in ta and not pg2.evaluate("!!document.querySelector('[data-sh=\"retry\"]')"),
          f'A: refused before answering: only the card, with its line ({ta[:90]!r})')
    toggle(pg2, C); pg2.click('[data-sh="share-go"]'); live(pg2, 6000)
    j1r = pg2.evaluate("() => [shFront().role, shFront().you, Array.isArray(shFront().acl)]")
    check(j1r == ['admin', [C], True], f'C9 (J1): an untracked Admin character shared by an unlisted selected one: on the map as Admin, the list shown ({j1r})')
    ctx2.close()
    # ---- C12: layout and errors
    if phone:
        errs3 = []
        ctx3, pg3 = page(b, D, errs=errs3, w=390, h=844, touch=True, url='http://localhost:8000/#whmap=' + mid)
        seed(pg3, D, [D, A], [D], [[D, {'on': True, 'sys': j1}]])
        pg3.evaluate("() => shLinkOpen()"); live(pg3, 6000); until(pg3, "() => !!document.querySelector('[data-sh-shr]')", 3000)
        lay = pg3.evaluate("() => [document.scrollingElement.scrollWidth <= innerWidth + 1, [...document.querySelectorAll('[data-pop=\"live\"] .sh-chs .sh-ch')].map(r => Math.round(r.getBoundingClientRect().height)), card()]".replace('card()', "!!document.querySelector('[data-sh-shr]')"))
        check(lay[0] and lay[2] and lay[1] and min(lay[1]) >= 44, f'C12: 390 px: the card, no sideways scroll, rows at least 44 px ({lay})')
        check(not errs3, f'C12: no page errors at 390 px {errs3[:2]}')
        ctx3.close()
    check(not errs and not errs2, f'C12: no page errors {(errs + errs2)[:2]}')
    ctx.close()

MUTANTS = [
    ('C1: here sent before an answer', [("const e = m && shShareOf(m.id); if(!e || !Array.isArray(m.you)) return [];", "const e = m && shShareOf(m.id); if(!e) return shMyPilots().slice(0, 50).map(x => ({id: x.id, name: x.name.slice(0, 40), sys: x.sys}));")]),
    ('C2: tracked characters only on the card', [("const saved = chList().filter(c => c.st !== 'login').map(", "const saved = chList().filter(c => c.st !== 'login' && shTrack().has(c.id)).map(")]),
    ('C3: an untracked character sent with a place', [("function shMyPilots(){ return [...shTrack()].map(", "function shMyPilots(){ return [...new Set([...shTrack(), ...chList().map(c => c.id)])].map(")]),
    ('C4: asked every visit', [("if(id && !shShareOf(id) && sso.who) shLivePop();", "if(id && sso.who) shLivePop();")]),
    ('C5: the logged-off switch ignored', [("shShownHere(m, x.id) && (x.on !== false || e.off)", "shShownHere(m, x.id) && x.on !== false")]),
    ('C6: at = the reading\'s time', [("at: Math.round(e ? L.sysAt : lt) || 0", "at: Math.round(e ? L.seen : lt) || 0")]),
    ('C7: you ignored', [("why = m.conn === 'live' && you && !you.includes(id) ?", "why = false ?")]),
    ('C8: a refused map reconnects', [("if(code === 4003 || code === 4000){ m.why = code === 4000 ? 'old' : 'refused'; shPaint(); return; }", "if(code === 4000){ m.why = 'old'; shPaint(); return; }"),
                                      ("if(sh.front !== m.id || m.why === 'refused') return;", "if(sh.front !== m.id) return;")]),
    ('C9: the card under the access list', [("return line + (ask ? shShareCardHtml(m, false) : shYouHtml(m)) + (live && m.who.length", "return line + (live && m.who.length"),
                                            ("    + `<div class=\"sh-sec\">${shAccessHtml(m)}</div>`;\n}", "    + `<div class=\"sh-sec\">${shAccessHtml(m)}</div>` + (ask ? shShareCardHtml(m, false) : shYouHtml(m));\n}")]),
    ('A: the old refusal line before an answer', [("  if(m.why === 'refused' && ask) return shShareCardHtml(m, true);\n", "")]),
]

def main():
    global BR, fails
    with sync_playwright() as p:
        b = p.chromium.launch()
        BR = Bridge()
        try: cases(b)
        except Exception as ex: check(False, f'stopped: {str(ex).splitlines()[0][:200]}')
        finally: BR.stop()
        if '--fast' not in sys.argv:
            real = fails
            for name, reps in MUTANTS:
                src = PAGE_SRC
                if any(src.count(o) != 1 for o, _ in reps): print(f'FAIL mutant "{name}": its text is not in the page once'); real += 1; continue
                for o, n in reps: src = src.replace(o, n)
                PAGE[0] = src; fails = 0
                BR = Bridge()
                out = sys.stdout; sys.stdout = open(os.devnull, 'w')
                try:
                    try: cases(b, phone=False)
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
