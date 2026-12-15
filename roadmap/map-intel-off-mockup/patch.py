"""The galaxy map with Intel off (Project doc claude/roadmap/map-intel-off-research.md): the prototype as text swaps on index.html.

Usage: python3 -I patch.py <index.html at main 59c47ec> <out.html>

Each swap's anchor must occur exactly once. What it changes:
  * itGlSys: EVE's location counts with Intel off too (was `it.on && ...`).
  * The setup steps leave the card: they live in Intel's settings only (the gear), numbered with a how-to line and Log Chat to File until
    Intel is set up. The gear is amber while Intel isn't set up (or the folder needs its OK this visit). The card (Intel off) gets the live
    map at the top, then the example.
  * No system of yours (not logged in, no permission): the map shows the whole galaxy with no pin, no "YOU" label, no edge arrow, no
    Center on me, and nothing faded (a stand-in system, IT_OFF_CENTER, only to lay the map out).
  * Filters and Near You's button that need Intel (or your system) are greyed but pressable; a press opens a small panel that says why,
    with Turn Intel on / Set up Intel (opens Intel's settings) (or the EVE settings, or the browser note).
  * Your tracked characters: a cyan diamond and their name, on the map, with Intel on or off.
  * The Intel example drops its map picture: Near You and the Feed side by side; four numbered notes in the example's own order; the map in an unnumbered line under them.
"""
import sys
src, out = sys.argv[1:3]
s = open(src, encoding='utf-8').read()

def sub(a, b):
    global s
    n = s.count(a)
    assert n == 1, f'{n} x {a[:80]!r}'
    s = s.replace(a, b)

NEW = r'''// ---- MOCKUP: the galaxy map with Intel off (Project doc claude/roadmap/map-intel-off-research.md) ----
const IT_OFF_CENTER = 30000142;   // only to lay the map out when no system of yours is known (nothing is drawn for it)
// the setup steps live in Intel's settings only: the gear is amber until a folder and a channel are picked, or while the folder needs its OK
// this visit (025's Allow reading). The owner, 2026-12-14: "intel setup steps are only in settings default. Intel's settings gets the amber
// treatment (if the user has not enabled a log folder for sharing and picked an intel channel) to draw attention to it. completing those steps
// enables the intel switch just like it does now for the initial steps."
function itSetupDue(){ return it.supported && !it.on && !it.other && (!itReady() || (!!it.dir && it.perm === 'prompt')); }
function itGearTitle(){
  if(!itSetupDue()) return 'Intel settings';
  return itReady() ? 'Intel settings: the browser needs your OK to read the chat logs folder this visit' : 'Intel settings: set up Intel here (a chat logs folder and an intel channel)';
}
// the same, once on the card under the intro, with a link that opens the settings (the owner, 2026-12-14: "Also a line under the intro")
function itSetupCardHtml(){
  if(!itSetupDue()) return '';
  const go = '<button type="button" class="sa-link" data-it-act="gear">Intel’s settings</button>';
  return itReady() ? `<div class="it-why">The browser needs your OK to read the chat logs folder this visit: Allow reading in ${go} (the gear).</div>`
    : `<div class="it-why">Set up Intel in ${go} (the gear): a chat logs folder and an intel channel.</div>`;
}
function itSetupLineHtml(){
  if(!it.supported || it.on) return '';
  if(!itReady()) return '<div class="it-why">Pick the chat logs folder (1) and an intel channel (2); then the switch beside the gear turns Intel on.</div>';
  return it.dir && it.perm === 'prompt' ? '<div class="it-why">The browser needs your OK to read the folder this visit: Allow reading (1).</div>' : '';
}
function itMapNoYou(){ return !it.on && !itMySys(); }
function itOffMapHtml(){
  return `<div class="it-top itoff-top"><div class="it-mapcol"><div class="it-h"><h3>${escapeHtml(cardName('itmap'))}</h3><span class="ctx" data-it-mapctx>${escapeHtml(itMapCtx())}</span><span class="it-gtag itoff-tag" title="No intel channel reports or kills on the map while Intel is off">Intel off</span></div>`
    + `<div class="it-mapwrap"><div id="itMapSlot"></div><div class="it-nearcol" id="itNearCol"><div class="it-h"><h3>${escapeHtml(cardName('itnear'))}</h3></div><div id="itNearList"></div><div class="it-more" hidden></div></div></div></div></div>`;
}
function itOffCtx(){
  if(it.on) return '';
  if(itMapNoYou()) return 'the whole galaxy · log in with EVE and turn on Use my game location to see where you are';
  return `around you, ${itMapReach()} jumps · hover a system for its route to you; right-click to send a destination to EVE`;
}
// what a map control needs that isn't there now: 'intel' (it reads your channels) or 'loc' (your system), else ''
function itOffNeed(k){
  if(!it.on && (k === 'reports' || k === 'kills' || k === 'paths' || k === 'ny')) return 'intel';
  if(itMapNoYou() && (k === 'jumps' || k === 'near')) return 'loc';
  return '';
}
function itOffName(k){ if(k === 'ny') return cardName('itnear'); const f = IT_MAP_FILTERS.find(x => x.k === k); return f ? f.name : k; }
function itOffDimPaint(b, k){
  const need = itOffNeed(k), dim = !!need;
  if(b.dataset.t0 === undefined) b.dataset.t0 = b.title || '';
  if(b.classList.contains('itoff-dim') !== dim) b.classList.toggle('itoff-dim', dim);
  const t = dim ? `${itOffName(k)}: ${need === 'intel' ? 'needs Intel, which reads your intel channels (press for how)' : 'needs your system, from your EVE login (press for how)'}` : b.dataset.t0;
  if(b.title !== t) b.title = t;
  if(dim) b.setAttribute('aria-disabled', 'true'); else b.removeAttribute('aria-disabled');
}
const itOff = {el: null, k: '', out: null, key: null};
function itOffNeedOpen(k){
  const need = itOffNeed(k); if(!need) return false;
  if(itOff.k === k && itOff.el && !itOff.el.hidden){ itOffClose(true); return true; }
  itOffShow(k, need); return true;
}
function itOffNeedHtml(k, need){
  const nm = escapeHtml(itOffName(k));
  if(need === 'loc') return `<p><b>${nm}</b> counts from your system. Log in with EVE and turn on <b>Use my game location</b>: the map then follows you, with Intel on or off.</p><button type="button" class="mys-primary" data-itoff-go="eve">Open the EVE settings</button>`;
  const what = k === 'ny' ? 'lists the systems with reports near you' : k === 'paths' ? 'draws the routes from hostiles in your alert range to you' : k === 'kills' ? 'picks out the systems with kills Intel has read' : 'picks out the systems your scouts reported';
  if(!it.supported) return `<p><b>${nm}</b> ${what}. That comes from Intel, which reads your intel channels’ chat logs.</p><p class="itoff-why">${typeof navigator !== 'undefined' && navigator.brave ? 'Brave turns off the folder picker Intel needs: the note above the setup steps says how to turn it on.' : 'Intel needs Chrome or Edge on a computer: this browser can’t read EVE’s chat log folder.'}</p>`;
  const ready = itReady();
  return `<p><b>${nm}</b> ${what}. That comes from Intel, which reads your intel channels’ chat logs.</p>${ready ? '' : '<p class="itoff-why">Set it up in Intel’s settings (the gear): a chat logs folder and an intel channel.</p>'}<button type="button" class="mys-primary" data-itoff-go="${ready ? 'intel' : 'setup'}">${ready ? 'Turn Intel on' : 'Set up Intel'}</button>`;
}
function itOffShow(k, need){
  if(!itm.box) return;
  if(!itOff.el){ itOff.el = document.createElement('div'); itOff.el.className = 'itoff-need'; itOff.el.setAttribute('role', 'dialog'); itOff.el.hidden = true;
    itOff.el.addEventListener('click', (e) => { const go = e.target.closest('[data-itoff-go]'); if(go){ itOffGo(go.dataset.itoffGo); return; } if(e.target.closest('.x-close')) itOffClose(true); }); }
  if(itOff.el.parentNode !== itm.box) itm.box.appendChild(itOff.el);
  itOff.k = k; itOff.el.setAttribute('aria-label', itOffName(k));
  itOff.el.innerHTML = `<button type="button" class="x-close info-close" aria-label="Close" title="Close (Esc)">×</button>${itOffNeedHtml(k, need)}`;
  itOff.el.hidden = false; itOffPlaceIt();
  if(!itOff.out){ itOff.out = (e) => { if(e.type === 'keydown' ? e.key === 'Escape' : !itOff.el.contains(e.target) && !e.target.closest('[data-im-f],[data-it-ny]')) itOffClose(e.type === 'keydown'); };
    document.addEventListener('pointerdown', itOff.out, true); document.addEventListener('keydown', itOff.out, true); }
  const f = itOff.el.querySelector('[data-itoff-go]') || itOff.el.querySelector('.x-close'); if(f) f.focus({preventScroll: true});
}
function itOffPlaceIt(){   // beside the button pressed (the filter column's right, or the rail's left); on a phone, across the map's foot
  const el = itOff.el; if(!el || el.hidden || !itm.box) return;
  const b = itm.box.querySelector(itOff.k === 'ny' ? '[data-it-ny]' : `[data-im-f="${itOff.k}"]`), B = itm.box.getBoundingClientRect();
  el.style.left = el.style.right = el.style.top = el.style.bottom = '';
  if(itMapPhone() || !b || !b.getClientRects().length){ el.classList.add('foot'); return; }
  el.classList.remove('foot');
  const r = b.getBoundingClientRect(), h = el.offsetHeight;
  if(itOff.k === 'ny') el.style.right = `${Math.round(B.right - r.left + 8)}px`; else el.style.left = `${Math.round(r.right - B.left + 8)}px`;
  el.style.top = `${Math.round(Math.max(8, Math.min(B.height - h - 8, r.top - B.top - 4)))}px`;
}
function itOffClose(back){
  if(!itOff.el || itOff.el.hidden) return;
  const k = itOff.k; itOff.el.hidden = true; itOff.k = '';
  if(back && itm.box){ const b = itm.box.querySelector(k === 'ny' ? '[data-it-ny]' : `[data-im-f="${k}"]`); if(b) b.focus({preventScroll: true}); }
}
function itOffGo(what){
  itOffClose(false);
  if(what === 'eve'){ if(typeof openProfile === 'function') openProfile('eve'); return; }
  if(what === 'intel'){ const sw = document.getElementById('intelSw'); if(sw && !sw.disabled) sw.click(); return; }
  it.pop = true; itRender(true);   // 'setup': Intel's settings, open at its steps
  const st = document.querySelector('#intelPanel .it-pop'); if(st){ st.scrollIntoView({block: 'nearest', behavior: 'smooth'}); const c = st.querySelector('.it-box button:not([disabled]), .it-box input:not([disabled])'); if(c) c.focus({preventScroll: true}); }
}
// your tracked characters (not the one you are) where the reader last saw them in k-space: a cyan diamond and the name
function itMapTrkList(){
  if(typeof sh === 'undefined' || !sh) return [];   // before the shared-map part of the script has run
  const g = itGraphGet(), me = sso.who ? sso.who.id : 0, out = [];
  for(const id of shTrack()){
    if(id === me) continue;
    const c = chList().find(x => x.id === id), L = chLiveOf(id); if(!c || !L || !L.sys) continue;
    const i = g.at.get(L.sys); if(i === undefined) continue;
    out.push({i, id, name: c.name, on: chOnline(id)});
  }
  return out;
}
function itMapTrkDraw(c, X, Y, big, r){
  const L = itMapTrkList(); if(!L.length) return;
  const cy = itMapCol('--cyan', '#4fc3d9'); c.save(); c.font = '600 11px system-ui, sans-serif'; c.textBaseline = 'alphabetic';
  for(const t of L){
    const x = X(t.i), y = Y(t.i), s = big ? r + 4 : 7;
    if(x < -40 || y < -20 || x > itm.W + 40 || y > itm.H + 20) continue;
    c.beginPath(); c.moveTo(x, y - s); c.lineTo(x + s, y); c.lineTo(x, y + s); c.lineTo(x - s, y); c.closePath();
    c.lineWidth = 4; c.strokeStyle = '#0c1014'; c.stroke(); c.lineWidth = 2; c.strokeStyle = cy; c.globalAlpha = t.on ? 1 : 0.55; c.stroke();
    const w = c.measureText(t.name).width, lx = x - w / 2, ly = y + s + 14;
    c.fillStyle = 'rgba(12,16,20,.88)'; c.fillRect(lx - 4, ly - 11, w + 8, 15); c.fillStyle = cy; c.fillText(t.name, lx, ly); c.globalAlpha = 1;
  }
  c.restore();
}
// the legend with Intel off: no report rings, gang sizes, alert range, Near You fade or kills; with no system of yours, no pin, route or faint
// entry either. Your tracked characters added (Intel on or off)
function itOffLeg(h){
  if(typeof document === 'undefined' || !document.createElement) return h;
  const d = document.createElement('div'); d.innerHTML = h;
  if(!it.on) for(const e of [...d.children]){ const t = e.textContent.trim();
    if(/^(hostile|neutral|friendly)$/.test(t) || e.classList.contains('sz') || /alert range|kills by who died|^faded: past/.test(t) || (itMapNoYou() && (t === 'you' || /route to you|^faint: past/.test(t)))) e.remove(); }
  if(itMapTrkList().length) d.insertAdjacentHTML('beforeend', '<span><i class="itoff-trkl"></i>your tracked characters</span>');
  return d.innerHTML;
}
function itMapAllView(){   // the whole galaxy in the part no panel covers
  const P = itm.P, n = P.length / 2, pad = 24; let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
  for(let i = 0; i < n; i++){ x0 = Math.min(x0, P[2 * i]); x1 = Math.max(x1, P[2 * i]); y0 = Math.min(y0, P[2 * i + 1]); y1 = Math.max(y1, P[2 * i + 1]); }
  const [fa, fbx] = itMapFree(), cl = itm.fbBox ? Math.max(fa, itm.fbBox[2]) : fa + 56, wf = Math.max(80, fbx - cl);
  const k = Math.min(itm.kMax, Math.max(itm.kMin, Math.min((wf - 2 * pad) / Math.max(1e-6, x1 - x0), (itm.H - 2 * pad) / Math.max(1e-6, y1 - y0))));
  itm.view = {k, tx: (cl + fbx) / 2 - (x0 + x1) / 2 * k, ty: itm.H / 2 - (y0 + y1) / 2 * k};
}
'''

sub("function itGlSys(){ return it.on && itGl.sys && itGlWho()", "function itGlSys(){ return itGl.sys && itGlWho()")
sub("${itNoFsHtml()}${itSettingsHtml(true)}${itExampleHtml()}<div class=\"it-sub\">In EVE: Settings → Chat → <b>Log Chat to File</b> must be on.</div>`;",
    "${itNoFsHtml()}${itSetupCardHtml()}${itOffMapHtml()}${itExampleHtml()}`;   // MOCKUP: the setup steps live in Intel's settings only (the gear, amber until set up)")
# 2. the settings popover opens in the setup state too; numbered, with a how-to line and Log Chat to File, until Intel is set up
sub("const pop = it.pop && !setup ? `<div class=\"it-pop\" role=\"dialog\" aria-label=\"Intel settings\"><div class=\"it-h\"><h3>Intel settings</h3><span class=\"sa-sp\"></span><button type=\"button\" class=\"x-close info-close\" data-it-act=\"gear\" aria-label=\"Close\" title=\"Close (Esc)\">×</button></div>${itSettingsHtml(false)}</div>` : '';",
    "const pop = it.pop ? `<div class=\"it-pop\" role=\"dialog\" aria-label=\"Intel settings\"><div class=\"it-h\"><h3>Intel settings</h3><span class=\"sa-sp\"></span><button type=\"button\" class=\"x-close info-close\" data-it-act=\"gear\" aria-label=\"Close\" title=\"Close (Esc)\">×</button></div>${itSetupLineHtml()}${itSettingsHtml(!itReady())}${itReady() ? '' : '<div class=\"it-sub\">In EVE: Settings → Chat → <b>Log Chat to File</b> must be on.</div>'}</div>` : '';   // MOCKUP")
# 3. the gear in amber while Intel isn't set up (or the folder needs its OK this visit)
sub('<button type="button" class="it-gear" data-it-act="gear" aria-label="Intel settings" title="Intel settings" aria-expanded=',
    '<button type="button" class="it-gear${itSetupDue() ? \' itoff-due\' : \'\'}" data-it-act="gear" aria-label="${escapeHtml(itGearTitle())}" title="${escapeHtml(itGearTitle())}" aria-expanded=')
# 4. the switch's hover points at the gear, not at steps below
sub("return 'Choose the Chatlogs folder (1 below), then tick an intel channel (2), to turn Intel on';", "return 'Set up Intel in its settings (the gear): choose the Chatlogs folder (1), then tick an intel channel (2), to turn Intel on';")
sub("return 'Tick an intel channel (2 below) to turn Intel on';", "return 'Tick an intel channel in Intel’s settings (the gear, 2) to turn Intel on';")

sub("function itRender(force){", NEW + "function itRender(force){")
sub("function itMapCtx(){ if(whIntelSys()", "function itMapCtx(){ const off = itOffCtx(); if(off) return off; if(whIntelSys()")
sub("{ const i = itm.home; if(!big){ c.fillStyle = itMapFcol(i);", "if(!itMapNoYou()){ const i = itm.home; if(!big){ c.fillStyle = itMapFcol(i);")
sub("  itm.fbBox = itm.exFb ? itm.exFb.slice() : null;", "  if(itm.cv.parentNode === itm.box) itMapTrkDraw(c, X, Y, big, r);   // MOCKUP: your tracked characters\n  itm.fbBox = itm.exFb ? itm.exFb.slice() : null;")
sub("  put(itm.home, [{t: `YOU · ${nm(itm.home)}`", "  if(!itMapNoYou()) put(itm.home, [{t: `YOU · ${nm(itm.home)}`")
sub("if(i < 0 || (x >= 6 && x <= W - 6", "if(i < 0 || itMapNoYou() || (x >= 6 && x <= W - 6")
sub("function itMapStartView(){\n", "function itMapStartView(){\n  if(itMapNoYou()) return itMapAllView();   // MOCKUP\n")
sub("  itm.Dg = Dg; itm.jbKey = jb;\n", "  itm.Dg = Dg; itm.jbKey = jb;\n  if(itMapNoYou()){ itm.D = new Int16Array(n).fill(0); itm.Dg = itm.D; }   // MOCKUP: no system of yours: nothing faded\n")
sub("itm.el.querySelector('[data-im-z=\"me\"]').hidden = !!why;", "itm.el.querySelector('[data-im-z=\"me\"]').hidden = !!why || itMapNoYou();")
sub("const T = itMapTable(), msg = itm.el.querySelector('.it-map-msg'), my = itMySys(), g = itGraphGet();",
    "const T = itMapTable(), msg = itm.el.querySelector('.it-map-msg'), my = itMySys() || (itMapNoYou() ? IT_OFF_CENTER : null), g = itGraphGet();   // MOCKUP")
sub("for(const b of fb.querySelectorAll('[data-im-f]')){ const k = b.dataset.imF, on =",
    "for(const b of fb.querySelectorAll('[data-im-f]')){ const k = b.dataset.imF; itOffDimPaint(b, k); const on =")
sub("function itMapFilterSet(k){\n  const f = IT_MAP_FILTERS.find(x => x.k === k); if(!f) return;\n",
    "function itMapFilterSet(k){\n  const f = IT_MAP_FILTERS.find(x => x.k === k); if(!f) return;\n  if(itOffNeedOpen(k)) return;   // MOCKUP: greyed: says what it needs\n")
sub("  const h = `<div class=\"it-map-fl\" title=\"${escapeHtml(itMapFLegTitle())}\">", "  let h = `<div class=\"it-map-fl\" title=\"${escapeHtml(itMapFLegTitle())}\">")
sub("<i class=\"it-mkb n\">neutral</i></span>`;   // 066", "<i class=\"it-mkb n\">neutral</i></span>`;   // 066\n  h = itOffLeg(h);   // MOCKUP")
sub("if(e.target.closest('[data-it-ny]')){ itNearToggle(!itNearShown()); return; }",
    "if(e.target.closest('[data-it-ny]')){ if(itOffNeedOpen('ny')) return; itNearToggle(!itNearShown()); return; }")
sub("  if(b.getAttribute('aria-pressed') !== String(on)) b.setAttribute('aria-pressed', String(on));\n}\n// the owner at the 052 review",
    "  if(b.getAttribute('aria-pressed') !== String(on)) b.setAttribute('aria-pressed', String(on));\n  itOffDimPaint(b, 'ny');   // MOCKUP\n}\n// the owner at the 052 review")
# the example: Near You and the Feed side by side, no map picture (the live map above takes its place)
a = s.index("return `<div class=\"it-top ny-open itx-top\">")
b = s.index("<div class=\"itx-feed\">${itExFeedHtml()}</div></div>`;", a) + len("<div class=\"itx-feed\">${itExFeedHtml()}</div></div>`;")
s = s[:a] + ("return `<div class=\"itoff-ex\"><div class=\"itoff-exn\"><div class=\"it-h\"><h3>${escapeHtml(cardName('itnear'))}</h3><span class=\"ctx\">last ${Number(IT_EXAMPLE.forget)} min, within ${Number(IT_EXAMPLE.nearRange)} jumps</span></div><div class=\"itx-near\">${itExNearHtml()}</div></div>`\n"
             "        + `<div class=\"it-feedcol\"><div class=\"it-h\"><h3>${escapeHtml(cardName('itfeed'))}</h3><span class=\"ctx\">first 5 rows</span></div><div class=\"itx-feed\">${itExFeedHtml()}</div></div></div>`;   // MOCKUP: no map picture") + s[b:]
# the example's notes: four, numbered in the example's own order; the map gets an unnumbered line in the foot (the live map is elsewhere on the card)
sub("  ['The map', 'reports and kills around you; hover one for its route to you.'],\n", "")
sub("function itExMarksHtml(){ return [1, 2, 3, 4, 5].map(", "function itExMarksHtml(){ return [1, 2, 3, 4].map(")
sub("  { const img = f.querySelector('.itx-map img[src]'); at(3, img, 14, img ? img.getBoundingClientRect().height - 14 : 0); }", "  // MOCKUP: no map picture in the example (the live map is on the card)")
sub("  at(4, alerts[1] || alerts[0], 0, 14);", "  at(3, alerts[1] || alerts[0], 0, 14);")
sub("if(kl) at(5, kl, kl.getBoundingClientRect().width + 16, 7); else at(5, null);", "if(kl) at(4, kl, kl.getBoundingClientRect().width + 16, 7); else at(4, null);")
sub('<div class="itx-foot">Your own reports replace this example as soon as the first one arrives.</div>',
    '<div class="itx-foot">With Intel on, these reports and kills are on the map too; hover one for its route to you. Your own reports replace this example as soon as the first one arrives.</div>')
sub("rc = itm.regC, acc = new Map(), mine = T.reg[itm.home];", "rc = itm.regC, acc = new Map(), mine = itMapNoYou() ? -1 : T.reg[itm.home];   // MOCKUP: no region of yours")
sub("const mine = itm.home >= 0 ? T.regions[T.reg[itm.home]] : '', pick", "const mine = itm.home >= 0 && !itMapNoYou() ? T.regions[T.reg[itm.home]] : '', pick")
sub("itm.el.querySelector('[data-im-z=\"me\"]').hidden = !!why || itMapNoYou();", "itm.el.querySelector('[data-im-z=\"me\"]').hidden = !!why || itMapNoYou(); { const rs = itm.el.querySelector('.it-map-rs'); if(rs) rs.hidden = itMapNoYou(); }   // MOCKUP: no Map: within with no system of yours")
CSS = '''
  /* MOCKUP: the galaxy map with Intel off */
  .itoff-top{margin:10px 0 14px;}
  button.it-gear.itoff-due{color:var(--amber); border-color:var(--amber); background:rgba(217,154,60,.10);}
  button.it-gear.itoff-due:hover, button.it-gear.itoff-due[aria-expanded="true"]{color:var(--amber); border-color:var(--amber); background:rgba(217,154,60,.18);}
  .it-pop .it-why{margin:0 0 10px;}
  .itoff-tag{margin-left:8px; background:color-mix(in srgb, var(--text-faint) 22%, transparent); color:var(--text-dim);}
  .it-map-fbtns button.itoff-dim, .it-map-rail button.itoff-dim{opacity:.38; filter:grayscale(1);}
  .it-map-fbtns button.itoff-dim:hover, .it-map-rail button.itoff-dim:hover, .it-map-fbtns button.itoff-dim:focus-visible, .it-map-rail button.itoff-dim:focus-visible{opacity:.75;}
  .itoff-need{position:absolute; z-index:8; width:270px; max-width:calc(100% - 16px); box-sizing:border-box; padding:10px 30px 10px 12px; border:1px solid var(--line); border-radius:6px;
    background:var(--panel); box-shadow:0 6px 20px rgba(0,0,0,.45); font:400 12.5px/1.45 var(--sans); color:var(--text);}
  .itoff-need p{margin:0 0 8px;} .itoff-need .itoff-why{color:var(--text-dim);} .itoff-need .x-close{position:absolute; top:4px; right:4px;}
  .itoff-need.foot{left:8px; right:8px; bottom:8px; width:auto;}
  .itoff-trkl{display:inline-block; width:7px; height:7px; margin:0 6px 0 2px; border:2px solid var(--cyan); transform:rotate(45deg); vertical-align:0;}
  .itoff-ex{display:grid; grid-template-columns:minmax(260px, 340px) 1fr; gap:14px; align-items:start;}
  .itoff-ex .itoff-exn .it-nb{margin-bottom:6px;}
  @media (max-width:899px){ .itoff-ex{grid-template-columns:1fr;} }
  @media (max-width:599px){ .itoff-need button{min-height:44px;} }
'''
sub("  .itx-mk{position:absolute;", CSS + "  .itx-mk{position:absolute;")
open(out, 'w', encoding='utf-8').write(s)
print('wrote', out, len(s))
