# Prototype for the Mass "Delete this run" bug: reproduces it on main, then tries the fix on a patched copy.
import sys, os
REPO = sys.argv[1]; sys.argv = [sys.argv[0], os.path.join(REPO, 'index.html')]
sys.path.insert(0, os.path.join(REPO, 'tools', 'page_checks'))
import wormhole_mass_check as W
from playwright.sync_api import sync_playwright

SUM_OLD = "[['hm-rs', 'Start over'], ['hm-rs-no', 'Keep going']]) : '');\n}"
SUM_NEW = "[['hm-rs', 'Start over'], ['hm-rs-no', 'Keep going']]) : '')\n    + (H.delAsk && H.run && H.delAsk === H.run.id && !pl.done ? hmRunDelAskHtml(H.run) : '');   // Delete this run asks in the pinned line during a run\n}"
ROW_OLD = "!(r.id === cur && H.pl && H.pl.done) ? hmRunDelAskHtml(r) : ''; }"
ROW_NEW = "!(r.id === cur && H.pl) ? hmRunDelAskHtml(r) : ''; }"
DEL_OLD = "else if(d.hm === 'delcur') H.delAsk = H.run && H.run.id;"
DEL_NEW = "else if(d.hm === 'delcur'){ H.delAsk = H.run && H.run.id; H.rs = false; }"
RS_OLD = "else if(d.hm === 'reset'){ if(H.pl && H.pl.hist.length && !H.pl.done) H.rs = true; else hmReset(); }"
RS_NEW = "else if(d.hm === 'reset'){ if(H.pl && H.pl.hist.length && !H.pl.done){ H.rs = true; H.delAsk = null; } else hmReset(); }"

def asks(pg): return pg.evaluate("() => [...document.querySelectorAll('.hm-pop .wh-ask')].map(e => [e.closest('.hm-sum') ? 'sum' : e.closest('li') ? 'row' : 'other', e.textContent.slice(0, 40)])")

def run(b, html, label):
    out, errs = [], []
    ctx, pg = W.start(b, html, 1440, errs)
    ids = pg.evaluate(W.SEED); pg.evaluate("whPaint(true)"); pg.click('[data-wh-pop="mass"]'); pg.wait_for_timeout(200)
    W.setup_run(pg, ids, 'd', 'crit', ['mf1', 'mf3'])
    for _ in range(2): W.answer(pg)
    rid = pg.evaluate("() => hmState().run.id")
    W.more(pg, 'Delete this run', real=True); a1 = asks(pg)
    W.clk(pg, '.hm-pop [data-wh-ask="hm-del-no"]'); kept = pg.evaluate("(id) => [hmRunsRead().some(r => r.id === id), !!hmState().pl]", rid)
    W.more(pg, 'Start over'); W.more(pg, 'Delete this run'); a2 = asks(pg)
    W.more(pg, 'Start over'); a2b = asks(pg); W.clk(pg, '.hm-pop [data-wh-ask="hm-rs-no"]')
    W.more(pg, 'Saved runs (1)'); W.more(pg, 'Delete this run'); a3 = asks(pg)
    W.clk(pg, '.hm-pop [data-wh-ask="hm-del"]', 400)
    gone = pg.evaluate("(id) => [hmRunsRead().some(r => r.id === id), !!hmState().pl, !!document.querySelector('.hm-pop [data-hm=\"go\"]')]", rid)
    ctx.close()
    print(f'--- {label}'); print(' 1 ask after Delete this run:', a1); print('   Keep it -> run saved, run open:', kept)
    print(' 2 Start over then Delete:', a2, '| then Start over:', a2b); print(' 3 Saved runs open + Delete:', a3)
    print(' 4 Delete -> run saved, run open, setup shown:', gone); print('   page errors:', errs[:3])

with sync_playwright() as p:
    b = p.chromium.launch()
    run(b, W.HTML, 'main (today)')
    page = W.PAGE
    for o, n in ((SUM_OLD, SUM_NEW), (ROW_OLD, ROW_NEW), (DEL_OLD, DEL_NEW), (RS_OLD, RS_NEW)):
        assert page.count(o) == 1, o[:50]; page = page.replace(o, n)
    fp = os.path.join(REPO, '_proto_delrun.html'); open(fp, 'w', encoding='utf-8').write(page)
    try: run(b, fp, 'patched')
    finally: os.unlink(fp)
    b.close()
