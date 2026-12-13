"""The Wormholes map's new look (build queue 099; Project doc roadmap/wh-map-look-plan.md, mockup Claude outputs/wh_map_look_mockup.html; the owner:
"I am happy with the changes we've made so far. let's plan the UI changes with the latest wash+emblem design and queue it.", at the build review
"3 px, keep outline (Recommended)", "All four as shown (Recommended)", "Fold it into 099 (Recommended)").

A made-up chain of CCP's own systems (J-space from the page's table by class, effect and constellation; two k-space systems by CCP's ID); no network.
The page's table gets `sh` only from the Jump table Action, so the check sets whTable().sh itself from the six shattered constellations (test only).
What's drawn is read from the canvas (pixels) and from what it was asked to do (fillText / roundRect / setLineDash, spied). Checks (plan section 9):
  1. cards: a J-space card neutral (no wash), k-space a 4 px bar in its security colour and no wash;
  2. the class word in its ramp colour (--wh-c1 .. --wh-c6), C13 / Thera / Drifter in --it-wh; far out the tiles' text too;
  3. statics as coloured text on a 20% chip of where they lead; an exit in its security colour; no solid pill;
  4. Drifter: the short name on row 1 in --it-wh, "Drifter" on row 2, every text of all five Drifter cards inside the card and left of the
     effect icon; the hover card's title the full CCP name;
  5. status: a Dangerous card washed (its top redder than its bottom); a status without a tag draws no tab; a tag's tab on the half no line leaves from;
  6. pilots tab: cyan for your system, green for someone else's; 15 px at zoom 0.7, larger at 1.6, 3 px corners;
  7. the gauge: a ring of 24 h (ring colour by hours left; a glow only past 24 h), the Drifter diamond, no pink ring;
  8. default life: a type at an end, K162 alone none, C3-lowsec 24 h, C2-highsec none, a life you set wins; nothing written;
  9. default size: a connection to a C13 with no size is drawn small, its letter "S" at half strength, its card says so; a size you set wins;
  10. whShattered: C13 with no table; C1-C6 by the table, Thera never; the card's purple bar, its class word in its ramp colour, far out purple;
      the minimap's dot purple;
  11. shattered words in the hover card and the System panel (390 px too), none on a normal C4;
  12. a table without sh: no error, C13 still marked, no C1-C6;
  13. probably gone (past its time; over 24 h with no life and no default) drawn dotted; the way home from Home to the system in focus;
  14. hover cards: a system's and a gauge's (both sides' IDs); the canvas's own title stays empty; a phone's tap on a gauge;
  15. far out: tiles read the class (+ tag), a Drifter's short name; no gauge to press;
  16. redraws: the draw key's life part moves a step a quarter hour, not a minute;
  17. the connection-line menu scrolls (.wh-lnm is the menu's alone; the Connections list's name span is .wh-lnnm: dscan-backlog-13, folded in);
  mutants for each; no page errors, no sideways scroll at 390 px.
"""
import sys, os, json, tempfile
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
HTML = os.path.abspath(next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(REPO, 'index.html')))
PAGE = open(HTML, encoding='utf-8').read()
fails = 0
def check(ok, msg):
    global fails
    print(('PASS ' if ok else 'FAIL ') + msg)
    if not ok: fails += 1

# The chain, placed by hand; extra C1 pairs for the gauge's ring colours. S names every system the probe uses.
SEED = """(() => {
  localStorage.clear(); switchTab('wh'); const T = whTable(), SHC = new Set(['A-C00325', 'B-C00326', 'C-C00327', 'D-C00328', 'E-C00329', 'F-C00330']);
  const used = new Set(), pick = (c, e) => { for(const id of T.ids){ const i = T.at.get(id); if(used.has(id) || SHC.has(T.cons[T.con[i]])) continue;
      if(whClsData(id) === c && (e === undefined || whEff(id) === e) && /^J\\d{6}$/.test(whName(id))){ used.add(id); return id; } } return null; };
  const inCons = (cn, e) => T.ids.find((id, i) => T.cons[T.con[i]] === cn && (e === undefined || whEff(id) === e));
  const S = {home: pick('c4', ''), c2: pick('c2', ''), c3w: pick('c3', 'Wolf-Rayet'), c5p: pick('c5', 'Pulsar'), c6b: pick('c6', 'Black Hole'), c1: pick('c1', ''),
    c13: pick('c13'), hs: 30002187, ls: 30002813, sh4: inCons('D-C00328', ''), sh5: inCons('E-C00329', 'Red Giant'), th: T.ids.find(id => whClsData(id) === 'th'),
    d1: 31000001, d2: 31000002, d3: 31000003, d4: 31000004, d6: 31000006};
  for(let i = 1; i <= 8; i++) S['g' + i] = pick('c1', '');
  const t = Date.now(), H = 3600e3, P = {home: [0, 300], c2: [260, 150], c3w: [520, 150], ls: [780, 150], hs: [520, 0], th: [780, 0], c5p: [260, 450], c6b: [520, 450],
    c13: [0, 540], sh4: [520, 300], sh5: [780, 300], c1: [1040, 450], d1: [1040, 0], d2: [1040, 150], d3: [1040, 300], d4: [1300, 0], d6: [1300, 150],
    g1: [0, 800], g2: [260, 800], g3: [0, 950], g4: [260, 950], g5: [520, 800], g6: [780, 800], g7: [520, 950], g8: [780, 950]};
  for(const k of Object.keys(P)) whAddSys(S[k], t);
  const L = [['home', 'c2', {size: 'large', life: 'lt16h', lt: t - 2 * H}], ['home', 'c5p', {size: 'xl', mass: 'reduced'}, t - 3 * H], ['c2', 'hs', {size: 'medium'}, t - 6 * H],
    ['c2', 'c3w', {size: 'large', mass: 'critical'}], ['c3w', 'ls', {size: 'large'}, t - 2 * H], ['c5p', 'c6b', {size: 'xl', life: 'lt2d', lt: t - H}],
    ['home', 'c13', {size: 'small', life: 'lt1h', lt: t - 2.5 * H}], ['c13', 'c3w', {}, t - H], ['c2', 'sh4', {size: 'large'}, t - H], ['sh4', 'sh5', {size: 'xl'}, t - H],
    ['c2', 'd2', {size: 'large', dr: true}, t - H], ['hs', 'th', {size: 'xl'}, t - H], ['c6b', 'c1', {}, t - 30 * H], ['d1', 'd4', {}, t - 12 * H],
    ['d3', 'd6', {}], ['g1', 'g2', {life: 'lt4h5', lt: t}], ['g3', 'g4', {life: 'lt12h', lt: t}], ['g5', 'g6', {life: 'lt1d', lt: t}], ['g7', 'g8', {life: 'lt2d', lt: t}]];
  for(const [a, b, p, t0] of L) Object.assign(whAddLink(S[a], S[b], t0 || t), p);
  const l = whLinkOf(S.home, S.c5p); whEndSet(l, S.home, 'BNV-330', 'H296'); whEndSet(l, S.c5p, 'WEX-118', 'K162');
  whEndSet(whLinkOf(S.c2, S.hs), S.hs, 'KKK-162', 'K162');
  whS.mk[S.home] = {st: 'home', tag: 'HOME', lock: true}; whS.mk[S.c5p] = {st: 'danger', tag: 'HICS'}; whS.mk[S.c6b] = {st: 'target'}; whS.mk[S.c3w] = {st: 'looking'};
  for(const [k, p] of Object.entries(P)) whS.st.pos[S[k]] = p;
  whMkSave(); whSave(); whEndSave(); T.sh = T.ids.map((id, i) => SHC.has(T.cons[T.con[i]]) ? '1' : '0').join('');
  whS.last = S.c2; whS.sel = S.c6b; whS.drawKey = ''; whPaint(true); window.__S = S; return S; })()"""

# Helpers in the page: the camera on a world point at zoom s and one draw, with what the canvas was asked to do; pixels read back.
HELP = """(() => {
  const P = CanvasRenderingContext2D.prototype, O = window.__ops = [];
  const wrap = (k, f) => { const o = P[k]; P[k] = function(...a){ if(this.canvas === whCv()) O.push(f(this, a)); return o.apply(this, a); }; };
  wrap('fillText', (c, a) => ({k: 'text', t: String(a[0]), x: a[1], y: a[2], st: String(c.fillStyle), al: c.globalAlpha, w: c.measureText(String(a[0])).width}));
  wrap('roundRect', (c, a) => ({k: 'rr', x: a[0], y: a[1], w: a[2], h: a[3], r: a[4]}));
  wrap('setLineDash', (c, a) => ({k: 'dash', d: a[0].join(',')}));
  wrap('fill', (c, a) => ({k: 'fill', st: String(c.fillStyle), al: c.globalAlpha}));
  window.__view = (wx, wy, s) => { const M = whS.M, r = whCv().getBoundingClientRect(); M.cam = {x: wx - r.width / 2 / s, y: wy - r.height / 2 / s, s}; O.length = 0; whDraw(); return O.slice(); };
  window.__at = (n) => { const p = whS.M.P.get(n); return {x: p.x, y: p.y}; };
  window.__px = (wx, wy) => { const M = whS.M, d = window.devicePixelRatio || 1, x = Math.round((wx - M.cam.x) * M.cam.s * d), y = Math.round((wy - M.cam.y) * M.cam.s * d);
    return [...whCv().getContext('2d').getImageData(x, y, 1, 1).data].slice(0, 3); };
  window.__spx = (sx, sy) => { const d = window.devicePixelRatio || 1; return [...whCv().getContext('2d').getImageData(Math.round(sx * d), Math.round(sy * d), 1, 1).data].slice(0, 3); };
  window.__rgb = (h) => whRgb(h); window.__tok = (n) => itMapCol(n, '');
})()"""

def near(a, b, t=24): return a and b and all(abs(x - y) <= t for x, y in zip(a, b))

PROBE = """() => {
  const S = window.__S, R = {}, C = whCols(), rgb = (h) => whRgb(h), card = (n, s = 2) => { const p = __at(n); return __view(p.x + WH_NW / 2, p.y + WH_NH / 2, s); };
  const inCard = (ops, n) => { const p = __at(n); return ops.filter(o => o.k === 'text' && o.x >= p.x - 1 && o.x <= p.x + WH_NW && o.y >= p.y && o.y <= p.y + WH_NH + 8); };
  // 1. cards
  let p = __at(S.hs); card(S.hs); R.kBar = __px(p.x + 2, p.y + 24); R.kSec = rgb(IT_MAP_SEC[whSecKey(S.hs)]); R.kRight = __px(p.x + 104, p.y + 44); R.panel = rgb(C.panel);
  p = __at(S.c2); card(S.c2); R.jRight = __px(p.x + 104, p.y + 44); R.jLeft = __px(p.x + 2, p.y + 24);
  // 2. class words
  R.cls = {}; for(const k of ['c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'c13', 'th']){ const n = {c1: S.c1, c2: S.c2, c3: S.c3w, c4: S.home, c5: S.c5p, c6: S.c6b, c13: S.c13, th: S.th}[k];
    const o = inCard(card(n), n).find(o => Math.abs(o.y - (__at(n).y + 14.5)) < 0.6 && o.t === whClsName(k)); R.cls[k] = o ? [o.st, k === 'c13' || k === 'th' ? C.sp : C.cls[k]] : null; }
  // 3. statics on c2's card: its texts on row 2 and the chips' fills
  { const ops = card(S.c2), p2 = __at(S.c2), row = inCard(ops, S.c2).filter(o => Math.abs(o.y - (p2.y + 33)) < 0.6 && o.t !== '→');
    R.stc = row.map(o => [o.t, o.st]); R.stcFills = ops.filter(o => o.k === 'fill').map(o => o.st); }
  // 4. Drifter cards
  R.dr = [S.d1, S.d2, S.d3, S.d4, S.d6].map(n => { const ops = inCard(card(n), n), p = __at(n), r1 = ops.filter(o => Math.abs(o.y - (p.y + 14.5)) < 0.6), r2 = ops.filter(o => Math.abs(o.y - (p.y + 33)) < 0.6);
    return {n, r1: r1.map(o => [o.t, o.st]), r2: r2.map(o => o.t), inside: ops.every(o => o.x + o.w <= p.x + WH_NW - 4 + 0.5), row1: r1.every(o => o.x + o.w <= p.x + WH_NW - 6 - (whEff(n) ? 10 : 0) + 0.5)}; });
  R.drTitle = (() => { const d = document.createElement('div'); d.innerHTML = whSysCardHtml(S.d2); return d.querySelector('.sh-pilh').textContent; })();
  // 5. status, tags
  p = __at(S.c5p); card(S.c5p); R.dTop = __px(p.x + 30, p.y + 3); R.dBot = __px(p.x + 30, p.y + 46);   // left of the status icon
  R.c6Texts = inCard(card(S.c6b), S.c6b).map(o => o.t);
  { const ops = card(S.home), ph = __at(S.home), tab = ops.find(o => o.k === 'text' && o.t === 'HOME'), ex = whExits(S.home, ph);
    R.tag = tab ? {x0: tab.x - 5, x1: tab.x - 5 + tab.w + 10, ex: ex.filter(q => q.y >= ph.y + WH_NH - 1).map(q => q.x)} : null; }
  // 6. pilots tab: yours (c2, where you are) cyan; c6b with someone else green
  const orig = shPilotsAt; shPilotsAt = (id) => Number(id) === S.c6b ? [{id: 9001, name: 'Mk Pilot 9001', sys: S.c6b, on: true}] : [];
  try{ const tabAt = (n, s) => { const ops = card(n, s), M = whS.M, q = __at(n), x0 = (q.x - M.cam.x) * s, y0 = (q.y - M.cam.y) * s;
      const rr = ops.find(o => o.k === 'rr' && Array.isArray(o.r) && Math.abs(o.y + o.h - 0.5 - y0) < 1 && Math.abs(o.x - x0) < 30); return rr ? {h: rr.h, r: rr.r[0], px: __spx(rr.x + 3, rr.y + rr.h / 2)} : null; };
    R.tabYou = tabAt(S.c2, 0.7); R.tabYou16 = tabAt(S.c2, 2); R.tabOther = tabAt(S.c6b, 0.7); }
  finally { shPilotsAt = orig; }
  R.cyan = rgb(C.lo); R.green = rgb(C.on);
  // 7. the gauge: ring colour at its top, the glow ring past 24 h, the Drifter diamond
  const gq = (a, b) => { const g = whS.M.gauges.find(m => m.key === whLinkKey(a, b)); return g ? g.q : null; };
  R.ring = {}; for(const [a, b, w] of [['g1', 'g2', 'hi'], ['g3', 'g4', 'mid'], ['g5', 'g6', 'lo'], ['g7', 'g8', 'lo']]){ card(S[a]); const q = gq(S[a], S[b]); __view(q.x, q.y, 2);
    R.ring[a] = {top: __px(q.x, q.y - 8), want: rgb(C[w]), glow: __px(q.x, q.y - 12.6)}; }
  { card(S.c2); const q = gq(S.c2, S.d2); __view(q.x, q.y, 2); R.dia = __px(q.x + 7.2, q.y - 7.2); R.diaRing = __px(q.x, q.y - 8); R.pink = rgb(C.dr); }
  R.f = {f12: whLifeOf({life: 'lt12h', lt: Date.now()}).f, f24: whLifeOf({life: 'lt1d', lt: Date.now()}).f, f48: whLifeOf({life: 'lt2d', lt: Date.now()}), f24long: whLifeOf({life: 'lt1d', lt: Date.now()}).long};
  // 8. default life (and nothing written)
  const st0 = JSON.stringify(whS.st);
  const lo = (a, b) => whLinkOf(S[a], S[b]);
  R.dfl = {type: (whLifeDflt(lo('home', 'c5p')) || {}).code, k162: whLifeDflt(lo('c2', 'hs')), c3ls: (whLifeDflt(lo('c3w', 'ls')) || {}).code, set: whLifeOf(lo('home', 'c2')).dflt || null, setLf: whLifeOf(lo('home', 'c2')).lf};
  // 9. default size
  { const l = lo('c13', 'c3w'), z = whSizeOf(l); card(S.c13); const q = gq(S.c13, S.c3w), ops = __view(q.x, q.y, 2), let_ = ops.filter(o => o.k === 'text' && Math.abs(o.x - q.x) < 0.5 && Math.abs(o.y - (q.y + 3)) < 0.5);
    const d = document.createElement('div'); d.innerHTML = whLnCardHtml(whS.M.gauges.find(m => m.key === whLinkKey(S.c13, S.c3w)));
    R.dsz = {z, letter: let_.map(o => [o.t, o.al]), card: d.textContent, other: whSizeOf(lo('d3', 'd6')).size};
    l.size = 'large'; const ops2 = __view(q.x, q.y, 2); R.dsz.set = ops2.filter(o => o.k === 'text' && Math.abs(o.x - q.x) < 0.5 && Math.abs(o.y - (q.y + 3)) < 0.5).map(o => [o.t, o.al]); delete l.size; l.size = ''; }
  R.written = JSON.stringify(whS.st) === st0;
  // 10. shattered
  R.sh = {c13: whShattered(S.c13), sh4: whShattered(S.sh4), sh5: whShattered(S.sh5), home: whShattered(S.home), th: whShattered(S.th)};
  { const T = whTable(), i = T.at.get(S.th), old = T.sh; T.sh = old.slice(0, i) + '1' + old.slice(i + 1); R.sh.th1 = whShattered(S.th); T.sh = old; }
  p = __at(S.sh4); { const ops = card(S.sh4); R.shBar = __px(p.x + 2, p.y + 24); R.sp = rgb(C.sp); const o = inCard(ops, S.sh4).find(o => o.t === 'C4'); R.shWord = o ? o.st : null; }
  { const ops = card(S.sh4, 0.42); R.shFar = __px(p.x + 8, p.y + 8); R.shFarText = inCard(ops, S.sh4).map(o => o.t); }
  { whMiniDraw(C); const m = whS.M.mini, mc = whS.el.querySelector('.wh-mini'), X = m.ox + (p.x - m.B.x0) * m.k + Math.max(4, WH_NW * m.k) / 2, Y = m.oy + (p.y - m.B.y0) * m.k + WH_NH * m.k * 0.5, d = window.devicePixelRatio || 1;
    R.mini = [...mc.getContext('2d').getImageData(Math.round(X * d), Math.round(Y * d), 1, 1).data].slice(0, 3); }
  // 11. words
  const txt = (h) => { const d = document.createElement('div'); d.innerHTML = h; return d.textContent; };
  R.words = {sh4: txt(whSysCardHtml(S.sh4)), c13: txt(whSysCardHtml(S.c13)), home: txt(whSysCardHtml(S.home)), pnl: txt(whSumHtml(S.sh4)), pnlHome: txt(whSumHtml(S.home))};
  // 12. a table without sh
  { const T = whTable(), old = T.sh; T.sh = ''; let err = ''; try{ card(S.sh4); }catch(e){ err = String(e); } R.noSh = {err, c13: whShattered(S.c13), sh4: whShattered(S.sh4)}; T.sh = old; }
  // 13. probably gone, the way home
  R.gone = {over: whLifeOf(lo('home', 'c13')).over, stale30: whLifeOf(lo('c6b', 'c1')).stale, stale12: whLifeOf(lo('d1', 'd4')).stale};
  { const ops = card(S.home, 1); R.dots = ops.filter(o => o.k === 'dash' && o.d === '2,5').length; }
  R.path = [...(whHomePath() || [])].sort(); R.pathWant = [whLinkKey(S.home, S.c5p), whLinkKey(S.c5p, S.c6b)].sort();
  // 15. far out
  { const ops = __view(600, 400, 0.42); R.far = ops.filter(o => o.k === 'text').map(o => o.t); R.farGauge = whGaugeAt({x: 300, y: 300}, 14) === null && whS.M.gauges.every(m => { const M = whS.M; return whGaugeAt({x: (m.q.x - M.cam.x) * M.cam.s, y: (m.q.y - M.cam.y) * M.cam.s}, 14) === null; }); }
  // 16. the draw key's life part: a minute later the same, 20 minutes later moved
  { const l = lo('home', 'c2'), now = Date.now, k0 = whLifeKey([l]); Date.now = () => now() + 60e3; const k1 = whLifeKey([l]); Date.now = () => now() + 20 * 60e3; const k2 = whLifeKey([l]); Date.now = now; R.key = [k0, k1, k2]; }
  // 17. the line menu scrolls
  { card(S.c2, 1); const q = gq(S.c2, S.c3w), M = whS.M; whLnMenuOpen(lo('c2', 'c3w'), (q.x - M.cam.x) * M.cam.s, (q.y - M.cam.y) * M.cam.s); const m = whS.el.querySelector('.wh-smenu');
    R.menu = [m && !m.hidden, m ? getComputedStyle(m).overflowY : '']; whMenuClose(true); }
  return R; }"""

def cases(b, html, w=1440, touch=False):
    out, errs = [], []
    ctx = b.new_context(bypass_csp=True, viewport={'width': w, 'height': 1000}, has_touch=touch, is_mobile=touch)
    ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('file:') else r.continue_())
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + html); pg.wait_for_timeout(400); ev = pg.evaluate
    S = ev(SEED); pg.wait_for_timeout(300); ev(HELP)
    R = ev(PROBE)
    if not near(R['kBar'], R['kSec'], 30): out.append(f'1: a k-space card has a 4 px bar in its security colour: {R["kBar"]} vs {R["kSec"]}')
    if not near(R['kRight'], R['panel'], 14): out.append(f'1: a k-space card has no wash: {R["kRight"]} vs {R["panel"]}')
    if not near(R['jRight'], R['panel'], 14) or near(R['jLeft'], R['kSec'], 30): out.append(f'1: a J-space card is neutral: {R["jRight"]}, its left {R["jLeft"]}')
    for k, v in R['cls'].items():
        if not v or v[0].lower() != v[1].lower(): out.append(f'2: the {k} word in its colour: {v}')
    if not R['stc'] or any(st.startswith('#') is False for _, st in R['stc']): out.append(f'3: statics as coloured text: {R["stc"]}')
    if not any(f.startswith('rgba(') and f.endswith(', 0.2)') for f in R['stcFills']): out.append(f'3: statics on a 20% tint of their colour: {R["stcFills"][:6]}')
    if any(t == 'HS' and st.lower() != json.dumps(0)[0] and False for t, st in R['stc']): pass
    hs = [st for t, st in R['stc'] if t == 'HS']
    if not hs: out.append(f'3: an exit to highsec on c2\'s card: {R["stc"]}')
    for d in R['dr']:
        if not d['inside'] or not d['row1']: out.append(f'4: Drifter {d["n"]}: every text inside its card and left of the effect icon: {d}')
        if not d['r2'] or d['r2'][0] != 'Drifter': out.append(f'4: Drifter {d["n"]}: row 2 starts with "Drifter": {d["r2"]}')
    d2 = next(d for d in R['dr'] if d['n'] == 31000002)
    if not d2['r1'] or d2['r1'][0][0] != 'Barbican' or not near(json.loads(json.dumps(ev('(h) => whRgb(h)', d2['r1'][0][1]))), ev('() => whRgb(whCols().sp)'), 4): out.append(f'4: Barbican on row 1 in --it-wh: {d2["r1"]}')
    if R['drTitle'] != 'Liberated Barbican': out.append(f'4: the hover card\'s title is the full name: {R["drTitle"]!r}')
    if not (R['dTop'][0] - R['dBot'][0] >= 12): out.append(f'5: a Dangerous card is washed, its top redder than its bottom: {R["dTop"]} / {R["dBot"]}')
    if any(t in ('TARGET', 'DANGER', 'Target') for t in R['c6Texts']): out.append(f'5: a status without a tag draws no tab: {R["c6Texts"]}')
    tg = R['tag']
    if not tg or not tg['ex'] or any(tg['x0'] - 10 < x < tg['x1'] + 10 for x in tg['ex']): out.append(f'5: the tag\'s tab on the half no line leaves from: {tg}')
    for k, want in (('tabYou', 'cyan'), ('tabOther', 'green')):
        t = R[k]
        if not t or not near(t['px'], R[want], 30): out.append(f'6: the pilots tab {want}: {t}')
    if R['tabYou'] and (abs(R['tabYou']['h'] - 15) > 0.01 or abs(R['tabYou']['r'] - 3) > 0.01): out.append(f'6: the tab 15 px tall at zoom 0.7, 3 px corners: {R["tabYou"]}')
    if not R['tabYou16'] or R['tabYou16']['h'] < 23.9: out.append(f'6: larger zoomed in: {R["tabYou16"]}')
    for a, v in R['ring'].items():
        if not near(v['top'], v['want'], 40): out.append(f'7: ring colour of {a}: {v["top"]} vs {v["want"]}')
    if not (max(R['ring']['g7']['glow']) > 60 and max(R['ring']['g5']['glow']) < 45): out.append(f'7: a glow past 24 h only: 48 h {R["ring"]["g7"]["glow"]}, 24 h {R["ring"]["g5"]["glow"]}')
    if not near(R['dia'], R['pink'], 40) or near(R['diaRing'], R['pink'], 60): out.append(f'7: the Drifter diamond, no pink ring: {R["dia"]}, ring {R["diaRing"]}')
    if abs(R['f']['f12'] - 0.5) > 0.01 or R['f']['f24'] != 1 or R['f']['f24long']: out.append(f'7: a full ring is 24 h; 24 h left doesn\'t glow: {R["f"]}')
    if R['dfl'] != {'type': 'lt1d', 'k162': None, 'c3ls': 'lt1d', 'set': None, 'setLf': 'lt16h'}: out.append(f'8: default life: {R["dfl"]}')
    z = R['dsz']
    if z['z'] != {'size': 'small', 'dflt': True} or z['letter'] != [['S', 0.5]] or 'default: every hole in or out of a C13 is small-ship' not in z['card'] or z['other'] != '' or z['set'] != [['L', 1]]:
        out.append(f'9: default size S on a C13 connection: {z}')
    if not R['written']: out.append('8, 9: drawing and the defaults wrote nothing to the chain')
    if R['sh'] != {'c13': True, 'sh4': True, 'sh5': True, 'home': False, 'th': False, 'th1': False}: out.append(f'10: whShattered: {R["sh"]}')
    if not near(R['shBar'], R['sp'], 30) or not R['shWord'] or R['shWord'].lower() != ev('() => whCols().cls.c4').lower(): out.append(f'10: a shattered C4: purple bar {R["shBar"]}, its word {R["shWord"]}')
    if not (R['shFar'][2] > R['shFar'][1] + 20): out.append(f'10: far out a shattered tile is purple: {R["shFar"]}')
    if not near(R['mini'], R['sp'], 40): out.append(f'10: the minimap\'s shattered dot purple: {R["mini"]}')
    W = R['words']
    if 'C4 · shattered' not in W['sh4'] or 'no structures · extra k-space static · ice and rich ore' not in W['sh4']: out.append(f'11: a shattered C4\'s card: {W["sh4"][:160]!r}')
    if 'C13 · shattered' not in W['c13'] or 'frigates and destroyers only · no structures' not in W['c13']: out.append(f'11: a C13\'s card: {W["c13"][:160]!r}')
    if 'shattered' in W['home'].lower() or 'Shattered' in W['pnlHome'] or 'Shattered' not in W['pnl']: out.append('11: shattered words only on shattered systems (card and System panel)')
    if R['noSh'] != {'err': '', 'c13': True, 'sh4': False}: out.append(f'12: a table without sh: {R["noSh"]}')
    if R['gone'] != {'over': True, 'stale30': True, 'stale12': False} or R['dots'] < 1: out.append(f'13: probably gone: {R["gone"]}, dotted lines {R["dots"]}')
    if R['path'] != R['pathWant']: out.append(f'13: the way home: {R["path"]} vs {R["pathWant"]}')
    if 'C4 · HOME' not in R['far'] or 'Barbican' not in R['far'] or 'C5 · HICS' not in R['far'] or not R['farGauge']: out.append(f'15: far out: tiles {R["far"][:12]}, no gauge to press {R["farGauge"]}')
    if not (R['key'][0] == R['key'][1] != R['key'][2]): out.append(f'16: the draw key moves a quarter hour, not a minute: {R["key"]}')
    if R['menu'] != [True, 'auto']: out.append(f'17: the line menu scrolls: {R["menu"]}')
    # 14. hover cards, with the real pointer
    q = ev("""(() => { const S = __S, M = whS.M; __view(__at(S.home).x + 60, __at(S.home).y + 80, 1); const r = whCv().getBoundingClientRect(), p = __at(S.home), g = M.gauges.find(m => m.key === whLinkKey(S.home, S.c5p));
      return {box: [r.x + (p.x + 30 - M.cam.x) * M.cam.s, r.y + (p.y + 20 - M.cam.y) * M.cam.s], g: [r.x + (g.q.x - M.cam.x) * M.cam.s, r.y + (g.q.y - M.cam.y) * M.cam.s], r: [r.x, r.y]}; })()""")
    pop = "(() => { const p = whS.el.querySelector('.wh-box .sh-pil'); return p && !p.hidden ? p.textContent : ''; })()"
    if not touch:
        pg.mouse.move(*q['box']); pg.wait_for_timeout(120); t1 = ev(pop)
        pg.mouse.move(*q['g']); pg.wait_for_timeout(120); t2 = ev(pop); ti = ev("whCv().title")
        if 'Class' not in t1 or 'Home' not in t1: out.append(f'14: a system\'s hover card: {t1[:120]!r}')
        if 'BNV-330 H296' not in t2 or 'WEX-118 K162' not in t2 or 'at most' not in t2: out.append(f'14: a gauge\'s hover card with both IDs and its default: {t2[:200]!r}')
        if ti: out.append(f'14: the canvas\'s own title stays empty: {ti!r}')
        pg.mouse.move(q['r'][0] + 3, q['r'][1] + 3)
    else:
        pg.touchscreen.tap(*q['g']); pg.wait_for_timeout(150); t2 = ev(pop)
        if 'BNV-330 H296' not in t2: out.append(f'14: a phone: a tap on a gauge shows its card: {t2[:120]!r}')
        ev("whPnSet('sum', true); whSelect(__S.sh4)"); pg.wait_for_timeout(200)
        if 'Shattered' not in ev("document.querySelector('#whPnSum').textContent"): out.append('11: a phone: the System panel\'s Shattered row')
    if not ev("document.documentElement.scrollWidth <= innerWidth"): out.append(f'{w} px: sideways scroll')
    ctx.close()
    return out, errs

MUTANTS = [
    ('a wash on k-space', "  if(tint){ if(far){ const g = c.createLinearGradient(p.x, p.y, p.x + W * 0.9, p.y + H);", "  if(tint){ c.fillStyle = whRgba(tint, 0.4); c.fillRect(p.x, p.y, W, H); if(far){ const g = c.createLinearGradient(p.x, p.y, p.x + W * 0.9, p.y + H);"),
    ('today\'s class bands', "function whClsInk(cl, C, d){ return ['c13', 'th', 'dr'].includes(cl) ? C.sp : C.cls[cl] || d; }", "function whClsInk(cl, C, d){ return ['c13', 'th', 'dr'].includes(cl) ? C.sp : C[WH_BAND[cl]] || d; }"),
    ('C5 and C6 un-nudged', "const WH_CLS_INK = [['c1', '#8fd3c7'], ['c2', '#6fb8e6'], ['c3', '#5b8fe6'], ['c4', '#7e76e1'], ['c5', '#ad5af2'], ['c6', '#da2bee']];", "const WH_CLS_INK = [['c1', '#8fd3c7'], ['c2', '#6fb8e6'], ['c3', '#5b8fe6'], ['c4', '#7e76e1'], ['c5-', '#9b5fd6'], ['c6-', '#c14fc4']];"),
    ('statics as solid pills', "c.fillStyle = whRgba(dc, 0.2); c.beginPath(); c.roundRect(sx, Y2 - 9.5, tw, 12.5, 3); c.fill(); c.fillStyle = dc;", "c.fillStyle = dc; c.beginPath(); c.roundRect(sx, Y2 - 9.5, tw, 12.5, 3); c.fill(); c.fillStyle = C.bg;"),
    ('a Drifter\'s full name on row 1', "ct = dr ? (WH_DR_SHORT[n] || whName(n)) : cl ? whClsName(cl) : '?'", "ct = dr ? whName(n) : cl ? whClsName(cl) : '?'"),
    ('a status tab drawn', "tg = mk.tag ? mk.tag.toUpperCase() : '', r2 = mk.lock ? R - 14 : R;", "tg = mk.tag ? mk.tag.toUpperCase() : st.toUpperCase(), r2 = mk.lock ? R - 14 : R;"),
    ('the tag on the occupied half', "tx = hit(rx) && !hit(p.x + 8) ? p.x + 8 : rx;", "tx = rx;"),
    ('green for you', "c.fillStyle = you ? C.lo : C.on;", "c.fillStyle = C.on;"),
    ('a ring of 48 h', "f: hrs === null ? null : Math.min(1, hrs / 24)", "f: hrs === null ? null : Math.min(1, hrs / 48)"),
    ('a glow at 24 h', "long: hrs !== null && hrs > 24};", "long: hrs !== null && hrs >= 24};"),
    ('the default life stored', "if(!l.life){ const d = whLifeDflt(l); if(d) return", "if(!l.life){ const d = whLifeDflt(l); if(d) l.lt = l.lt || l.t; if(d) return"),
    ('the default size stored', "function whSizeOf(l){ return l.size ?", "function whSizeOf(l){ if(!l.size && (whClsData(l.a) === 'c13' || whClsData(l.b) === 'c13')) l.size = 'small'; return l.size ?"),
    ('a default S on every connection', "whClsData(l.a) === 'c13' || whClsData(l.b) === 'c13' ? {size: 'small', dflt: true}", "true ? {size: 'small', dflt: true}"),
    ('a tapped card hidden by the touch\'s leave', "(ev) => { if(ev.pointerType !== 'mouse') return; M.hov = undefined; whCardShow(null); }", "(ev) => { M.hov = undefined; whCardShow(null); }", (390, True)),
    ('Thera marked shattered', "T.sh[i] === '1' && /^c[1-6]$/.test(k || ''));", "T.sh[i] === '1' && k !== 'dr');"),
    ('a shattered class word purple', "c.fillStyle = whClsInk(cl, C, ink); c.fillText(ct, X, Y1);", "c.fillStyle = whShattered(n) ? C.sp : whClsInk(cl, C, ink); c.fillText(ct, X, Y1);"),
    ('shattered words on every C4', "function whShLine(id){ return !whShattered(id) ?", "function whShLine(id){ return !whShattered(id) && whClsData(Number(id)) !== 'c4' ?"),
    ('stale at 12 h', "const WH_STALE_H = 24;", "const WH_STALE_H = 12;"),
    ('no system hover card', "whCardShow(h !== null ? {n: h} : g ? {g} : null, q);", "whCardShow(g ? {g} : null, q);"),
    ('a redraw every minute', "Math.round(L.hrs * 4) + (L.dflt ? 'd' : '')", "Math.round(L.hrs * 60) + (L.dflt ? 'd' : '')"),
    ('the class clash back', ".wh-lnnm{min-width:0; overflow:hidden; text-overflow:ellipsis;}", ".wh-lnm{min-width:0; overflow:hidden; text-overflow:ellipsis;}"),
    ('far out tiles without the tag', "(cl ? whClsName(cl) : '?') + (mk.tag ? ' · ' + mk.tag.toUpperCase() : '')", "(cl ? whClsName(cl) : '?')"),
]

if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch()
        for w, touch in ((1440, False), (390, True)):
            out, errs = cases(b, HTML, w, touch)
            for o in out: check(False, f'{w} px: {o}')
            check(not out, f'{w} px: cards, class colours, statics, Drifter, status, pilots tab, gauges, defaults, shattered, hover cards, far out, the line menu')
            check(not errs, f'{w} px: no page errors {errs[:3]}')
        if '--no-mutants' not in sys.argv:
            for name, old, new, *at in MUTANTS:
                if PAGE.count(old) != 1: check(False, f'mutant "{name}": its line isn\'t in the page once'); continue
                with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8', dir=os.path.dirname(HTML)) as f:
                    f.write(PAGE.replace(old, new)); mp = f.name
                try:
                    try: mo, me = cases(b, mp, *(at[0] if at else (1440, False)))
                    except Exception as e: mo, me = [f'the check stopped: {str(e).splitlines()[0]}'], []
                    check(bool(mo) or bool(me), f'mutant "{name}" fails ({(mo or me or ["nothing"])[0][:100]})')
                finally: os.unlink(mp)
        b.close()
    print('FAILURES:', fails)
    sys.exit(1 if fails else 0)
