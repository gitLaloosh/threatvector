"""Connection line menu prototype: applies the proposed page changes to a copy of index.html (main 58583c7, v2026.12.12.1).

Usage: python3 -I patch.py <index.html> <out.html>
Each replacement must match exactly once, so a drifted page fails loudly.
"""
import sys
src, out = sys.argv[1:3]
s = open(src, encoding='utf-8').read()

def rep(old, new):
    global s
    n = s.count(old)
    assert n == 1, f'{n} matches for: {old[:90]!r}'
    s = s.replace(old, new)

# 0. Life: seven values (the owner, 2026-12-12: "All seven", "Everywhere life shows"); old codes kept (lt1h, eol, lt1d)
rep("const IT_WH_RANK = {life: ['lt1d', 'eol', 'lt1h'],",
    "const IT_WH_RANK = {life: ['lt2d', 'lt1d', 'lt16h', 'lt12h', 'lt4h5', 'eol', 'lt1h'],")
rep("const IT_WH_INFO_TXT = {life: {lt1d: ['<1 day', 'Less than 1 day of life remaining'], eol: ['EOL <4h', 'End of life: less than 4 hours remaining'], lt1h: ['<1h', 'Less than 1 hour of life remaining']},",
    "const IT_WH_INFO_TXT = {life: {lt2d: ['<48h', 'Less than 48 hours of life remaining (the 48 h holes: B041, B520, C391, U319)'], lt1d: ['<24h', 'Less than 24 hours of life remaining'], "
    "lt16h: ['<16h', 'Less than 16 hours of life remaining'], lt12h: ['<12h', 'Less than 12 hours of life remaining'], lt4h5: ['<4.5h', 'Less than 4.5 hours of life remaining (a fresh small hole)'], "
    "eol: ['EOL <4h', 'End of life: less than 4 hours remaining'], lt1h: ['<1h', 'Less than 1 hour of life remaining']},")
# the place a link is read back keeps when its life was set (the count-down)
rep("life: inf('life', l.life), mass: inf('mass', l.mass), size: inf('size', l.size), dr: l.dr === true || undefined});",
    "life: inf('life', l.life), lt: inf('life', l.life) && Number.isFinite(l.lt) && l.lt > 0 ? l.lt : undefined, mass: inf('mass', l.mass), size: inf('size', l.size), dr: l.dr === true || undefined});")

# 1. CSS: the line menu reuses the system menu (.wh-smenu, .wh-mi, .wh-mh) and the Mass panel's one-tap rows (.wh-lnk + .dmg-seg.hm-seg)
rep(".wh-mg1{display:flex;",
    ".wh-lnm .wh-lnk{padding:2px 2px 6px;} .wh-lnm .wh-lnk:not(:has(> span:not(.dmg-seg))){margin-top:-4px;} .wh-lnm .wh-lnk .dmg-seg{margin-top:0;} .wh-lnm .dmg-seg button{min-width:0; padding:0 4px;} .wh-lnm .wh-mh{display:flex; align-items:flex-start; gap:4px;} .wh-lnm .wh-mh > span{flex:1 1 auto; min-width:0;} .wh-lnm .wh-mh .x-close{margin:-4px -6px 0 0;} .wh-lnm .wh-mh small{display:block; font:400 11px var(--sans); color:var(--text-dim);} .wh-lnm [data-wh-ln=\"dr\"]{--wh-st:var(--it-wh);}   /* D3: the line menu's rows; Drifter in the map's Drifter colour */\n"
    "  .wh-mg1{display:flex;")

# 2. Drawing: a look per life value (D5), the Drifter mark (D5), the line under an open menu highlighted (D6)
rep("""    c.lineWidth = {small: 1, medium: 2, large: 3, xl: 4}[l.size] || 2; c.setLineDash(l.life === 'eol' || l.life === 'lt1h' ? [6, 4] : []);
    c.beginPath(); c.moveTo(a.x, a.y);
    if(Math.abs(b.y - a.y) > Math.abs(b.x - a.x)) c.bezierCurveTo(a.x, (a.y + b.y) / 2, b.x, (a.y + b.y) / 2, b.x, b.y); else c.bezierCurveTo((a.x + b.x) / 2, a.y, (a.x + b.x) / 2, b.y, b.x, b.y);
    c.stroke(); c.setLineDash([]);   // 059: no text on the lines any more; each end's ID is its mark (whEndMarks)""",
"""    const lw = {small: 1, medium: 2, large: 3, xl: 4}[l.size] || 2, path = () => { c.beginPath(); c.moveTo(a.x, a.y);
      if(Math.abs(b.y - a.y) > Math.abs(b.x - a.x)) c.bezierCurveTo(a.x, (a.y + b.y) / 2, b.x, (a.y + b.y) / 2, b.x, b.y); else c.bezierCurveTo((a.x + b.x) / 2, a.y, (a.x + b.x) / 2, b.y, b.x, b.y); };
    if(S.lnMenu === whLinkKey(l.a, l.b)){ const sc = c.strokeStyle; c.save(); c.strokeStyle = C.lo; c.globalAlpha = 0.35; c.lineWidth = lw + 8; c.lineCap = 'round'; path(); c.stroke(); c.restore(); c.strokeStyle = sc; }   // D6: the line being edited
    const lf = whLifeNow(l.life, l.lt); c.lineWidth = lf === 'lt1h' ? Math.max(lw, 3) : lw; c.setLineDash(WH_LN_DASH[lf] || []); c.lineCap = lf === 'lt1h' ? 'round' : 'butt';   // D5: solid, long dashes, short dashes, dots (at least 3 wide, or a small hole's dots vanish)
    path(); c.stroke(); c.setLineDash([]); c.lineCap = 'butt';   // 059: no text on the lines any more; each end's ID is its mark (whEndMarks)
    if(l.dr){ const q = whCurve(a, b)(0.5), r = Math.max(6, 5 / M.cam.s); c.fillStyle = C.sp; c.strokeStyle = C.bg; c.lineWidth = 1.5; c.beginPath(); c.moveTo(q.x, q.y - r); c.lineTo(q.x + r, q.y); c.lineTo(q.x, q.y + r); c.lineTo(q.x - r, q.y); c.closePath(); c.fill(); c.stroke(); }   // D5: a Drifter hole""")

# 3. Hit-testing a line, the menu, its actions
rep("function whMenuClose(back){\n  const m = whS && whS.el && whS.el.querySelector('.wh-smenu'); if(!m || m.hidden) return false;\n  m.hidden = true; whS.menu = null;",
"""// ---- the connection line's menu (right-click a line, hold on a phone): life, mass, size, Drifter, Remove; the Mass icon and × in the heading (D1-D4)
const WH_LN_DASH = {lt1d: [14, 6], lt16h: [14, 6], lt12h: [14, 6], lt4h5: [6, 5], eol: [6, 5], lt1h: [0.1, 6]};   // D5 (grouped, the owner: "Grouped into four"): dots < 1 h; short dashes < 4 / 4.5 h; long dashes < 12-24 h; solid < 48 h or not set
const WH_LIFE_H = {lt1h: 1, eol: 4, lt4h5: 4.5, lt12h: 12, lt16h: 16, lt1d: 24, lt2d: 48};   // hours each value means at most
// D9 (the owner: "Count down from when set"): the value now, from what was set and when (l.lt); set with no time (older data, Intel's words): as set
const WH_LIFE_UP = ['lt1h', 'eol', 'lt4h5', 'lt12h', 'lt16h', 'lt1d', 'lt2d'];   // shortest first
function whLifeNow(life, lt, now = Date.now()){
  const H = WH_LIFE_H[life]; if(!H || !lt) return life || '';
  const left = H - (now - lt) / 3.6e6; return WH_LIFE_UP.find(k => WH_LIFE_H[k] >= left) || 'lt1h';   // never more than it was set as; past its time: < 1 h
}
function whLifeLeft(life, lt, now = Date.now()){ const H = WH_LIFE_H[life]; return H && lt ? H - (now - lt) / 3.6e6 : null; }   // hours left at most; null when not counted
const WH_LN_HIT = {mouse: 8, touch: 14};   // D2: how near a line counts, in screen pixels; boxes are tested first
function whLinkAt(q, tol){   // the connection whose drawn curve passes nearest to screen point q, within tol px; null when none
  const S = whS, M = S.M; if(!M) return null; let best = null, bd = tol;
  const scr = (p) => ({x: (p.x - M.cam.x) * M.cam.s, y: (p.y - M.cam.y) * M.cam.s}), ctr = (n) => { const p = M.P.get(n); return {x: p.x + WH_NW / 2, y: p.y + WH_NH / 2}; };
  for(const l of S.st.links){
    if(!M.P.has(l.a) || !M.P.has(l.b)) continue;
    const f = whCurve(ctr(l.a), ctr(l.b)); let p0 = scr(f(0));
    for(let i = 1; i <= 32; i++){
      const p1 = scr(f(i / 32)), dx = p1.x - p0.x, dy = p1.y - p0.y, L = dx * dx + dy * dy, t = L ? Math.max(0, Math.min(1, ((q.x - p0.x) * dx + (q.y - p0.y) * dy) / L)) : 0;
      const d = Math.hypot(q.x - p0.x - t * dx, q.y - p0.y - t * dy); if(d < bd){ bd = d; best = l; } p0 = p1;
    }
  }
  return best;
}
function whLnOf(k){ return whS.st.links.find(l => whLinkKey(l.a, l.b) === k) || null; }
function whLnLabHtml(t){ return t ? `<span>${escapeHtml(t)}</span>` : ''; }   // a row's label (the second life row has none)
function whLnSegHtml(k, lab, opts, cur, ro, aria){   // one row of one-tap choices: the Mass panel's look (.wh-lnk, .dmg-seg.hm-seg)
  return `<div class="wh-lnk" role="group" aria-label="${escapeHtml(aria || lab)}">${whLnLabHtml(lab)}<span class="dmg-seg hm-seg">`
    + opts.map(([v, t, tip, cm]) => `<button type="button" class="${escapeHtml(cm ? 'hm-c ' + cm : '')}" data-wh-ln="${escapeHtml(k + ':' + v)}" aria-pressed="${escapeHtml(String((cur || '') === v))}" title="${escapeHtml(tip)}" aria-disabled="${escapeHtml(String(ro))}">${hmDotHtml(cm)}${escapeHtml(t)}</button>`).join('')
    + '</span></div>';
}
function whLnLifeHtml(l, ro){   // D9: two rows of four, longest first; what's pressed is the value now; the label says when it was set if it has moved down
  const I = IT_WH_INFO_TXT.life, now = whLifeNow(l.life, l.lt), left = whLifeLeft(l.life, l.lt), b = ([v, t]) => [v, t, v ? I[v][1] : 'Not set: fresh, or not known'];
  const note = l.lt && l.life && now !== l.life ? ` · set ${whAge(l.lt)} ago as ${I[l.life][0]}${left <= 0 ? ', likely gone' : ''}` : '';
  return whLnSegHtml('life', 'Life' + note, [['', 'Not set'], ['lt2d', '< 48 h'], ['lt1d', '< 24 h'], ['lt16h', '< 16 h']].map(b), now, ro, 'Life')
    + whLnSegHtml('life', '', [['lt12h', '< 12 h'], ['lt4h5', '< 4.5 h'], ['eol', 'EOL'], ['lt1h', '< 1 h']].map(b), now, ro, 'Life, shorter');
}
function whLnMenuHtml(l){
  const I = IT_WH_INFO_TXT, fm = shFront(), ro = !!(fm && shRo(fm)), ea = whEnd(l, l.a), eb = whEnd(l, l.b), id = (e) => e && e.sig ? ` ${e.sig}${e.type ? ' ' + e.type : ''}` : '';
  return `<div class="wh-mh" role="none"><span>${escapeHtml(`${whName(l.a)} ↔ ${whName(l.b)}`)}<small>${escapeHtml(`${whName(l.a)}:${id(ea) || ' no ID'} · ${whName(l.b)}:${id(eb) || ' no ID'}`)}</small></span>`
    + `<button type="button" class="wh-lib" data-wh-ln="mass-panel" title="Crit or roll this hole (the Mass panel)" aria-label="Crit or roll this hole">${WH_MASS_SVG}</button>`
    + `<button type="button" class="x-close" data-wh-ln="close" aria-label="Close" title="Close (Esc)">×</button></div>`
    + (ro ? `<div class="wh-mnote" role="none">${escapeHtml(shRoText(fm))}</div>` : '')
    + whLnLifeHtml(l, ro)
    + whLnSegHtml('mass', 'Mass', [['stable', '> 50%', I.mass.stable[1], 'cm0'], ['reduced', '< 50%', I.mass.reduced[1], 'cm1'], ['critical', '< 10%', I.mass.critical[1], 'cm2']], l.mass, ro)
    + whLnSegHtml('size', 'Ship size', [['small', 'S', I.size.small[1]], ['medium', 'M', I.size.medium[1]], ['large', 'L', I.size.large[1]], ['xl', 'XL', I.size.xl[1]]], l.size, ro)
    + `<button type="button" class="wh-mi" role="menuitemcheckbox" aria-checked="${escapeHtml(String(!!l.dr))}" data-wh-ln="dr" aria-disabled="${escapeHtml(String(ro))}"><i class="wh-sw" aria-hidden="true"></i>Drifter hole</button>`
    + `<button type="button" class="wh-mi wh-mdel" role="menuitem" data-wh-ln="rm" aria-disabled="${escapeHtml(String(ro))}">Remove the connection</button>`;
}
function whLnMenuOpen(l, x, y){
  const S = whS; whHereClose(); whPopClose(); whMenuClose(false);
  const m = S.el.querySelector('.wh-smenu'); S.lnMenu = whLinkKey(l.a, l.b);
  m.innerHTML = whLnMenuHtml(l); m.classList.add('wh-lnm'); m.setAttribute('aria-label', `Connection ${whName(l.a)} to ${whName(l.b)}: life, mass, size`); m.hidden = false; m.scrollTop = 0;
  whMenuPlace(m, x, y); S.drawKey = ''; whPaint(true);
  const f = m.querySelector('.dmg-seg [aria-pressed="true"]') || m.querySelector('.dmg-seg button'); if(f) f.focus({preventScroll: true});
}
function whLnAct(act, btn){
  const S = whS, l = S.lnMenu && whLnOf(S.lnMenu), m = S.el.querySelector('.wh-smenu'); if(!l){ whMenuClose(true); return; }
  const [k, v] = act.split(':'), nm = `${whName(l.a)} ↔ ${whName(l.b)}`, fm = shFront();
  if(k === 'close'){ whMenuClose(true); return; }   // the owner (2026-12-12): "dont forget the x for closing this popup"
  if(k === 'mass-panel'){ const fo = whFocus(), n = fo === l.a || fo === l.b ? fo : l.a; whMenuClose(false); whSelect(n); S.hmWant = l; whPop('mass'); return; }
  if(btn && btn.getAttribute('aria-disabled') === 'true'){ whMsg(shRoText(fm), true); return; }
  if(k === 'rm'){ const it0 = m.querySelector('[data-wh-ln="rm"]'); it0.outerHTML = whAskHtml(`Remove the connection ${nm}?`, [['ln-yes', 'Remove'], ['ln-no', 'Cancel']]); whAskFocus(m); whMenuReplace(m); return; }
  if(k === 'dr'){ if(l.dr) delete l.dr; else l.dr = true; }
  else if(k === 'life'){ const was = whLifeNow(l.life, l.lt); if(v && v !== was){ l.life = v; l.lt = Date.now(); } else { l.life = ''; delete l.lt; } }   // D9: set now, counted down from here; pressing the one shown again clears it
  else if(k === 'mass' || k === 'size'){ const was = l[k] || ''; if(v && v !== was) l[k] = v; else l[k] = ''; }   // pressing the chosen one again clears it (unknown)
  l.u = Date.now(); whSave(); whEndSave(); S.drawKey = ''; whPaint(true); if(typeof itMapRefresh === 'function') itMapRefresh(true);
  const fk = btn && btn.dataset.whLn; m.innerHTML = whLnMenuHtml(l); const f = fk && [...m.querySelectorAll('[data-wh-ln]')].find(e => e.dataset.whLn === fk); if(f) f.focus({preventScroll: true});
  const I = IT_WH_INFO_TXT; whMsg(k === 'dr' ? `${nm}: ${l.dr ? 'Drifter hole' : 'not a Drifter hole'}.` : `${nm}: ${k} ${l[k] && I[k][l[k]] ? I[k][l[k]][0] : 'not set'}.`);
}
function whMenuClose(back){
  const m = whS && whS.el && whS.el.querySelector('.wh-smenu'); if(!m || m.hidden) return false;
  m.hidden = true; whS.menu = null; m.classList.remove('wh-lnm'); if(whS.lnMenu){ whS.lnMenu = null; whS.drawKey = ''; whPaint(true); }""")

# 4. Keyboard: arrows reach the rows' buttons too
rep("items = [...m.querySelectorAll('button.wh-mi, input')]", "items = [...m.querySelectorAll('button.wh-mi, input, .dmg-seg button')]")

# 5. Clicks, the remove question
rep("    if(d.whM){ whMenuAct(d.whM); return; }", "    if(d.whM){ whMenuAct(d.whM); return; }\n    if(d.whLn){ whLnAct(d.whLn, b); return; }")
rep("  if(a === 'm-yes' || a === 'm-no'){",
    "  if(a === 'ln-yes' || a === 'ln-no'){ const k = S.lnMenu; whMenuClose(true); if(a === 'ln-yes' && k) whLinksDel(new Set([k]), whLnOf(k) ? whLnOf(k).a : null); return; }   // D4\n"
    "  if(a === 'm-yes' || a === 'm-no'){")

# 6. Right-click and press-and-hold on a line (boxes first)
rep("if(hit !== null) whMenuOpen(hit, q.x, q.y); else whHereOpen(q.x, q.y); });",
    "if(hit !== null) whMenuOpen(hit, q.x, q.y); else { const l = whLinkAt(q, WH_LN_HIT.mouse); if(l) whLnMenuOpen(l, q.x, q.y); else whHereOpen(q.x, q.y); } });")
rep("M.drag = null; M.ptrs.clear(); M.lpOpen = true; whHereOpen(q.x, q.y); } }, 550); }   // press and hold on empty space",
    "M.drag = null; M.ptrs.clear(); M.lpOpen = true; const l = whLinkAt(q, WH_LN_HIT.touch); if(l) whLnMenuOpen(l, q.x, q.y); else whHereOpen(q.x, q.y); } }, 550); }   // press and hold on empty space")

# 7. Mass… opens the Mass panel on this hole
rep("  H.pick = false;   // 085: \"Pick a hole\" lasts while the panel stays open (the build review)\n"
    "  if(H.pl && H.run && (!H.run.link || keys.includes(H.run.link))){ hmPaint(); return; }",
    "  H.pick = false;   // 085: \"Pick a hole\" lasts while the panel stays open (the build review)\n"
    "  const want = whS.hmWant && ls.includes(whS.hmWant) ? whS.hmWant : null, wk = want ? whLinkKey(want.a, want.b) : null; whS.hmWant = null;   // D4: Mass… from a line's menu\n"
    "  if(H.pl && H.run && (wk ? H.run.link === wk : !H.run.link || keys.includes(H.run.link))){ hmPaint(); return; }")
rep("const r = hmRunsRead().filter(x => !x.done && !x.shut && keys.includes(x.link))",
    "const r = hmRunsRead().filter(x => !x.done && !x.shut && (wk ? x.link === wk : keys.includes(x.link)))")
rep("  else if(!H.pl || !ls.includes(H.link)){ H.link = ls.find(l => hmLinkType(l, n).code) || ls[0] || null;",
    "  else if(!H.pl || !ls.includes(H.link) || (want && H.link !== want)){ H.link = want || ls.find(l => hmLinkType(l, n).code) || ls[0] || null;")

open(out, 'w', encoding='utf-8').write(s)
print('patched', out)
