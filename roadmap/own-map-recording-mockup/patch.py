"""Prototype: Intel paused in a wormhole, and your own map not recording while a shared map is in front.
Text swaps on index.html at main beff8b4 (v2026.12.16.2), each anchor exactly once.
Usage: python3 -I patch.py <index.html> <out.html>"""
import sys
src, out = sys.argv[1:3]
h = open(src, encoding='utf-8').read()
def sw(a, b, n=1):
    global h
    c = h.count(a); assert c == n, (c, a[:110]); h = h.replace(a, b)

# ---- A. Intel in a wormhole: no system of yours to count from, with Intel on or off (110's whole-galaxy view)
sw("function whIntelSys(){ if(itWhAside || !whS || !whInJ()) return undefined; return whEntry(); }",
   "function whIntelSys(){ return itWhAside || !whS || !whInJ() ? undefined : null; }   // in a wormhole: nothing to count from (whatever any map says)")
a = h.index("// D14: in a hole Intel counts from the k-space system"); b = h.index("function whIntelSys(){"); h = h[:a] + h[b:]   # whEntry goes
sw("function itMapNoYou(){ if(it.on) return false; const my", "function itMapNoYou(){ const my")
sw("function itNoSysJ(){ return typeof whIntelSys === 'function' && whIntelSys() === null ? `You’re in ${whName(whState().last)} and where you came in isn’t known (link it on the Wormholes tab)` : ''; }",
   "function itInJ(){ return typeof whIntelSys === 'function' && whIntelSys() === null; }\nfunction itNoSysJ(){ return itInJ() ? `You’re in ${whName(whState().last)}, a wormhole` : ''; }")
sw("function itNoSysWarnHtml(){ return it.on && it.me && !itMySys() ?",
   "function itNoSysWarnHtml(){ if(it.on && itInJ()) return `<div class=\"it-sub\">${escapeHtml(itNoSysJ())}: alerts, ${escapeHtml(cardName('itnear'))}, jump counts and new kills are paused until you’re back in k-space. Your channels are still read.</div>`; return it.on && it.me && !itMySys() ?")
sw("  const j = itNoSysJ(); if(j) return {t: `you${j.slice(3)}`, go: false};\n",
   "  const j = itNoSysJ(); if(j) return {t: `you${j.slice(3)}`, go: false, j: true};\n  if(it.on){ const t = itNoSysText(); return {t: t.charAt(0).toLowerCase() + t.slice(1), go: false}; }\n")
a = h.index(" if(whIntelSys() !== undefined){ const e = whEntry();"); b = h.index(" return `around you, ${itMapReach()} jumps", a); h = h[:a] + h[b:]
# greyed controls and their panel
sw("  return itm.noYou && (k === 'jumps' || k === 'near' || k === 'paths') ? 'loc' : '';",
   "  if(k === 'ny' && itInJ()) return 'loc';\n  return itm.noYou && (k === 'jumps' || k === 'near' || k === 'paths') ? 'loc' : '';")
sw(": 'needs your system, from your EVE login (press for how)'}`; }", ": itInJ() ? 'paused in a wormhole' : 'needs your system, from your EVE login (press for how)'}`; }")
sw("  if(need === 'loc'){ const w = itNoSysWhy(); return p(", "  if(need === 'loc' && itInJ()) return p(`${itNoSysJ()}, so there are no jumps to count.`) + p('It comes back by itself once you’re in k-space.');\n  if(need === 'loc'){ const w = itNoSysWhy(); return p(")
sw("function itNearShown(){ return !!it.set.nearShown && !itOffCard(); }", "function itNearShown(){ return !!it.set.nearShown && !itOffCard() && !itInJ(); }")
sw("function itNearListHtml(){ if(itOffCard()) return '';", "function itNearListHtml(){ if(itOffCard() || itInJ()) return '';")
# the Feed's Distance and nearest-first need your system
sw("  if(f.dist) L = L.filter(", "  if(f.dist && !itInJ()) L = L.filter(")
# the lamp
sw("  sum = sum || itNearSum();\n  return sum.in ?", "  if(itInJ()) return 'jsp';\n  sum = sum || itNearSum();\n  return sum.in ?")
sw("  return {s: s === 'clear' ? 'lit'", "  if(s === 'jsp') return {s: 'lit', t: 'Wormhole', n: ''};\n  return {s: s === 'clear' ? 'lit'")
sw("  if(s === 'clear') return `On, nothing", "  if(s === 'jsp') return `On, alerts paused: you’re in a wormhole${far}`;\n  if(s === 'clear') return `On, nothing")
sw("  const from = gl ? `${itSysName(gl)}, your game location (EVE)`", "  const from = itInJ() ? 'nothing while you’re in a wormhole' : gl ? `${itSysName(gl)}, your game location (EVE)`")
# the kill reader waits (nothing is in range of nowhere); the page's own catch-up reads on from where it stopped
sw("  if(!it.on || !kf || kf.busy || !it.names) return;\n", "  if(!it.on || !kf || kf.busy || !it.names || itInJ()) return;\n")
sw("function itKillStatus(){\n  const kf = it.kf;\n", "function itKillStatus(){\n  const kf = it.kf;\n  if(itInJ()) return ' · kills: paused in a wormhole';\n")

# paused: no alert-range legend, no Distance or nearest-first, no word about a silent kill feed
sw("    + (it.on ? `<span><i class=\"dot\"></i>within your alert range", "    + (it.on && you ? `<span><i class=\"dot\"></i>within your alert range")
sw("sel = (k, opts) => `<select data-it-f=\"${k}\">${opts.map(([v, l]) => `<option value=\"${v}\"${String(f[k]) === String(v) ? ' selected' : ''}>${l}</option>`).join('')}</select>`;",
   "jw = itInJ(), sel = (k, opts) => `<select data-it-f=\"${k}\"${itOnHtml(jw && k !== 'types', 'disabled')} title=\"${escapeHtml(jw && k !== 'types' ? 'Paused in a wormhole: there are no jumps to count' : '')}\">${opts.map(([v, l]) => `<option value=\"${v}\"${String(f[k]) === String(v) ? ' selected' : ''}>${l}</option>`).join('')}</select>`;")
sw("  if(!it.on) return '';\n  if(esiDownNow()){ const dt", "  if(!it.on || itInJ()) return '';\n  if(esiDownNow()){ const dt")
sw("  if(it.err || it.kfNote || itR2Stopped() || itFeedDown()) return 'broken';\n", "  if(it.err || (!itInJ() && (it.kfNote || itR2Stopped() || itFeedDown()))) return 'broken';\n")

# ---- B. your own map records while a shared map is in front only with the switch on
sw("const WH_GRID = 24,", """const WH_REC_KEY = 'tvWhRecOwn', SH_FRONT_KEY = 'tvWhFront';
let whRecV;   // off until turned on, in this browser only
function whRecOwn(){ if(whRecV === undefined){ try{ whRecV = JSON.parse(localStorage.getItem(WH_REC_KEY) || 'false') === true; }catch(e){ whRecV = false; } } return whRecV; }
function whRecSet(v){ whRecV = !!v; try{ localStorage.setItem(WH_REC_KEY, JSON.stringify(!!v)); }catch(e){ /* this visit only */ } }
function shOwnOff(){ return !!(sh && sh.front && !sh.swap && !whRecOwn()); }
const WH_GRID = 24,""")
sw("  if(sh && sh.front && !sh.swap){ shOnOwn(() => whSeen(id, t, docked, who, cut)); whMark(); whPaint(true); return; }",
   "  const off = shOwnOff();   // your system is followed; no map is written here (a tracked character's jump goes to the shared map by shTrkJump)\n  if(sh && sh.front && !sh.swap && !off){ shOnOwn(() => whSeen(id, t, docked, who, cut)); whMark(); whPaint(true); return; }")
sw("&& !docked){ whAddSys(prev, t); whAddSys(id, t); whAddLink(prev, id, t); whSave(); if(!had && S.st.sys[id]) S.showNew = [id, prev]; if(j !== jp)",
   "&& !docked){ if(!off){ whAddSys(prev, t); whAddSys(id, t); whAddLink(prev, id, t); whSave(); if(!had && S.st.sys[id]) S.showNew = [id, prev]; } else if(!shTrack().has(who)) shMiss(who); if(j !== jp)")
sw("  else if(j && whAddSys(id, t)) whSave();", "  else if(j && !off && whAddSys(id, t)) whSave();")
sw("  const hm = whHomeOne(); if(hm)", "  const hm = off ? '' : whHomeOne(); if(hm)")
sw("else if(e.cut && !e.docked && whIsJ(e.sys)) shOnOwn(", "else if(e.cut && !e.docked && whIsJ(e.sys) && !shOwnOff()) shOnOwn(")
sw("""  shOnOwn(() => { whAddSys(a, t); whAddSys(b, t); whAddLink(a, b, t); whSave(); });
  const m = shFront(); if(m && !shRo(m) && shShownHere(m, id)){ whAddSys(a, t); whAddSys(b, t); whAddLink(a, b, t); whSave(); }
""", """  const off = shOwnOff();
  if(!off) shOnOwn(() => { whAddSys(a, t); whAddSys(b, t); whAddLink(a, b, t); whSave(); });
  const m = shFront(); if(!m) return;
  if(shRo(m) || !shShownHere(m, id)){ if(off) shMiss(id); return; }
  const had = !!whS.st.sys[b];
  whAddSys(a, t); whAddSys(b, t); whAddLink(a, b, t); whSave(); if(!had && whS.st.sys[b]) whS.showNew = [b, a]; shMissOff();
""")
sw("// a tracked character's jump (D19, D20):", """// a jump that went to no map (the shared one couldn't take it, your own doesn't record): one line that stays until it's closed, a jump is
// saved or the map changes; toasts go over it and it comes back
function shMiss(id){
  const m = shFront(); if(!m) return;
  const nm = (chOf(id) || {}).name || ((it.chars && it.chars.get(id)) || {}).name || 'your character';
  const why = m.conn !== 'live' ? `${m.name} is offline` : m.role === 'viewer' ? `you’re a Viewer on ${m.name}` : !chOf(id) ? `${nm} has no EVE login here (your profile’s Characters tab)` : !shTrack().has(id) ? `${nm} isn’t tracked (your profile’s Characters tab)` : `${nm} isn’t on ${m.name} (Change, in its panel)`;
  const k = sh.miss && sh.miss.map === m.id ? sh.miss.n : 0; sh.miss = {map: m.id, n: k + 1, why}; shMissPaint();
}
function shMissOff(){ if(sh.miss){ sh.miss = null; shMissPaint(); } }
function shMissHtml(){ const x = sh.miss; return x && x.map === sh.front ? `<span>${escapeHtml(`${x.n === 1 ? 'A jump wasn’t saved' : `${x.n} jumps weren’t saved`}: ${x.why}.`)}</span><button type="button" class="x-close" data-sh-miss aria-label="Close" title="Close">×</button>` : ''; }
function shMissPaint(){ const m = whS && whS.el && whS.el.querySelector('.wh-msg.sh-miss'); if(m) m.innerHTML = shMissHtml(); }
// a tracked character's jump (D19, D20):""")
sw("""    + `<div class="wh-msg" role="status"></div><div class="wh-menu wh-hmenu\"""", """    + `<div class="wh-msg" role="status"></div><div class="wh-msg sh-miss" role="status"></div><div class="wh-menu wh-hmenu\"""")
sw("  .wh-msg:empty{display:none;}", "  .wh-msg:empty{display:none;}\n  .wh-msg.sh-miss{display:flex; align-items:center; gap:10px; pointer-events:auto; border-color:var(--amber); z-index:6;} .wh-msg.sh-miss:empty, .wh-msg:not(:empty) + .sh-miss{display:none;}")
# the switch, in Wormholes settings > Map
sw("""    + `<div class="wh-sub">Pilots</div><label class="wh-lz"><input type="checkbox" class="mys-sw" role="switch" data-wh-sw="pilall">""",
   """    + `<label class="wh-lz"><input type="checkbox" class="mys-sw" role="switch" data-wh-sw="recown"> Record jumps on my own map too</label><div class="wh-note">While a shared map is in front. Off: only the shared map gets them.</div>`
    + `<div class="wh-sub">Pilots</div><label class="wh-lz"><input type="checkbox" class="mys-sw" role="switch" data-wh-sw="pilall">""")
sw("""if(sn && sn !== document.activeElement) sn.checked = whSnapOn();   // 095 (D20)""", """if(sn && sn !== document.activeElement) sn.checked = whSnapOn();   // 095 (D20)
  const ro = el.querySelector('[data-wh-sw="recown"]'); if(ro && ro !== document.activeElement) ro.checked = whRecOwn();""")
sw("    if(f.dataset.whSw === 'pilall'){", "    if(f.dataset.whSw === 'recown'){ whRecSet(f.checked); if(f.checked) shMissOff(); return; }\n    if(f.dataset.whSw === 'pilall'){")

# ---- C. the page opens on the map that was in front last
sw("  if(id) shConnect(shFront());\n  whPaint(true); shPaint();\n", "  whPut(SH_FRONT_KEY, {v: 1, id}); shMissOff();\n  if(id) shConnect(shFront());\n  whPaint(true); shPaint();\n")
sw("// ---- the clicks (from whWire's click listener, before its own)", """// the map in front last in this browser, when it's still one of yours and a character is logged in (else a shared map can only be read)
function shFrontOpen(){
  const o = whJson(SH_FRONT_KEY), id = o && SH_ID_RX.test(o.id || '') ? o.id : ''; if(!id || sh.front || !chList().length) return;
  const x = shList().maps.find(m => m.id === id); if(x){ shMap(id, x.name); shSwitch(id); }
}
// ---- the clicks (from whWire's click listener, before its own)""")
sw("  shLinkOpen(); addEventListener('hashchange', shLinkOpen); shTrackArm();", "  shLinkOpen(); addEventListener('hashchange', shLinkOpen); shFrontOpen(); shTrackArm();")
sw("function shClick(ev){\n", "function shClick(ev){\n  if(ev.target.closest && ev.target.closest('[data-sh-miss]')){ shMissOff(); return true; }\n")
open(out, 'w', encoding='utf-8').write(h); print('patched', len(h))
