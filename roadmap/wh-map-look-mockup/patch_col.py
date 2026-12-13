"""099 + shattered mockup, colour round: patches looks_sh.js (patch_sh.py's output) into looks_col.js.
Usage: python3 -I patch_col.py looks_sh.js looks_col.js
The owner 2026-12-12: "can we also bring back the class specific font colors as well as the colors for the statics? think i like that better than the
pill look", then "Show me both in the mockup" for the class colours (today's bands or the class ramp) and for the statics (coloured text on a faint tint,
or coloured text only), and "Its class colour (Recommended)" for a shattered C1-C6's class word (the purple bar still marks it shattered).
Two switches in the mockup bar: Class colour (Today's / Ramp / Ramp with C5 and C6 nudged / Neutral, 099 as planned) and Statics (Tinted text / Text only / Pills, 099 as planned)."""
import sys
src, out = sys.argv[1:]
s = open(src, encoding='utf-8').read()
P = [
  # the class word's colour: today's bands (C1-C3 cyan, C4-C5 amber, C6 red), the ramp, or 099's neutral ink
  ("const sysCol = (n, C) =>",
   "const RAMP2 = {...RAMP, c5: '#ad5af2', c6: '#da2bee'};   // the ramp nudged (the owner 2026-12-12: \"show me first\"): C5, C6 farther from --it-wh and Drifter pink, contrast >= 4.5 on --panel-2\n  const clsInk = (cl, C, ink) => O.cls === 'band' ? (C[WH_BAND[cl]] || ink) : O.cls === 'ramp' ? (RAMP[cl] || ink) : O.cls === 'rampn' ? (RAMP2[cl] || ink) : ink;   // colour round: the class word's colour\n  const sysCol = (n, C) =>"),
  # row 1: the class word; true specials (C13, Thera, Drifter) stay purple, a shattered C1-C6 takes its class colour (its bar is purple)
  ("c.fillStyle = spc ? C.sp : ink; c.fillText(ct, X, Y1);",
   "c.fillStyle = ['c13', 'th', 'dr'].includes(cl) ? C.sp : clsInk(cl, C, ink); c.fillText(ct, X, Y1);"),
  # row 2: the statics: 099's pills, or coloured text on a faint tint (today's look), or coloured text only
  ("const kk = whStcKind(code), t = code === 'K162' ? 'exit' : itWhDestTxt(code)[0], ks = kk[0] === 's' && kk !== 'sp', col = ks ? IT_MAP_SEC[Number(kk.slice(1))] : C.text, tw = c.measureText(t).width + 9;\n        if(sx + tw > r2) break;\n        c.fillStyle = ks ? col : rgba(C.text, 0.12); c.beginPath(); c.roundRect(sx, Y2 - 9.5, tw, 12.5, 3); c.fill();\n        c.fillStyle = ks ? inkOn(col, C) : C.text; c.fillText(t, sx + 4.5, Y2); sx += tw + 3; }",
   "const kk = whStcKind(code), t = code === 'K162' ? 'exit' : itWhDestTxt(code)[0], ks = kk[0] === 's' && kk !== 'sp', col = ks ? IT_MAP_SEC[Number(kk.slice(1))] : C.text, SS = O.stc || 'pill', dc = ks ? col : kk === 'sp' ? C.sp : clsInk(IT_WH_TYPE[code], C, C.text), tw = c.measureText(t).width + (SS === 'text' ? 0 : 9);\n        if(sx + tw > r2) break;\n        if(SS === 'pill'){ c.fillStyle = ks ? col : rgba(C.text, 0.12); c.beginPath(); c.roundRect(sx, Y2 - 9.5, tw, 12.5, 3); c.fill();\n        c.fillStyle = ks ? inkOn(col, C) : C.text; c.fillText(t, sx + 4.5, Y2); sx += tw + 3; }\n        else { if(SS === 'tint'){ c.fillStyle = rgba(dc, 0.2); c.beginPath(); c.roundRect(sx, Y2 - 9.5, tw, 12.5, 3); c.fill(); } c.fillStyle = dc; c.fillText(t, sx + (SS === 'tint' ? 4.5 : 0), Y2); sx += tw + (SS === 'tint' ? 3 : 6); } }"),
  # far out: a J-space tile's class word in its colour
  ("c.fillStyle = tint && lum(mixHex(tint, C.panel, 0.6)) > 0.2 ? '#0a0d10' : C.text;",
   "c.fillStyle = tint && lum(mixHex(tint, C.panel, 0.6)) > 0.2 ? '#0a0d10' : !k && !tint ? clsInk(cl, C, C.text) : C.text;"),
  # the minimap follows the class colours
  ("whMiniDraw(opt.r3 ? {...C, lo: C.dim, mid: C.dim, hi: C.dim} :",
   "whMiniDraw(opt.r3 && O.cls === 'band' ? C : opt.r3 && O.cls === 'ramp' ? {...C, lo: RAMP.c2, mid: RAMP.c4, hi: RAMP.c6} : opt.r3 && O.cls === 'rampn' ? {...C, lo: RAMP2.c2, mid: RAMP2.c4, hi: RAMP2.c6} : opt.r3 ? {...C, lo: C.dim, mid: C.dim, hi: C.dim} :"),
  # opens on the ramp and tinted statics (the owner's picks 2026-12-12)
  ("dflt: true, st: 'wemb'};", "dflt: true, st: 'wemb', cls: 'rampn', stc: 'tint'};"),
  # the two switches in the mockup's bar
  ("stSel.onchange = () => mkOpt({st: stSel.value}); bar.insertBefore(stSel, key);",
   "stSel.onchange = () => mkOpt({st: stSel.value}); bar.insertBefore(stSel, key);\n"
   "  for(const [k, def, opts] of [['cls', 'rampn', [['band', 'Class colour: Today\\'s'], ['ramp', 'Class colour: Ramp'], ['rampn', 'Class colour: Ramp, C5/C6 nudged'], ['neutral', 'Class colour: Neutral (099)']]], ['stc', 'tint', [['tint', 'Statics: Tinted text'], ['text', 'Statics: Text only'], ['pill', 'Statics: Pills (099)']]]]){\n"
   "    const sel = document.createElement('select'); sel.style.cssText = bs; sel.dataset.mk = k; for(const [v, t] of opts){ const o = document.createElement('option'); o.value = v; o.textContent = t; sel.appendChild(o); }\n"
   "    sel.value = def; sel.onchange = () => mkOpt({[k]: sel.value}); bar.insertBefore(sel, key); }"),
  # Drifter cards (the owner 2026-12-12: "Short name on row 1 (Recommended)"): row 1 the short name pilots use, in purple, + effect icon; row 2 "Drifter → …";
  # the full CCP name stays in the hover card. Keyed by CCP's system ID, never by name.
  ("const ct = cl ? whClsName(cl).replace(' shattered', '') : '?', ink = rgba(C.text, 0.88);",
   "const DRS = {31000001: 'Sentinel', 31000002: 'Barbican', 31000003: 'Vidette', 31000004: 'Conflux', 31000006: 'Redoubt'}, isDr = cl === 'dr', ct = isDr ? (DRS[n] || whName(n)) : cl ? whClsName(cl).replace(' shattered', '') : '?', ink = rgba(C.text, 0.88);"),
  ("const eff = whEff(n), nm = whName(n), room =", "const eff = whEff(n), nm = isDr ? '' : whName(n), room ="),
  ("let sx = X; c.font = `800 9.5px ${font}`; c.fillStyle = C.dim; c.fillText('→', sx, Y2); sx += 12;",
   "let sx = X; if(isDr){ c.font = `600 10px ${font}`; c.fillStyle = C.dim; c.fillText('Drifter', sx, Y2); sx += c.measureText('Drifter').width + 5; } c.font = `800 9.5px ${font}`; c.fillStyle = C.dim; c.fillText('→', sx, Y2); sx += 12;"),
  ("let t = k ? whName(n) : (cl ? whClsName(cl).replace(' shattered', '') : '?')",
   "let t = k ? whName(n) : cl === 'dr' ? ({31000001: 'Sentinel', 31000002: 'Barbican', 31000003: 'Vidette', 31000004: 'Conflux', 31000006: 'Redoubt'}[n] || whName(n)) : (cl ? whClsName(cl).replace(' shattered', '') : '?')"),
  # mockup data: two Drifter systems, so the cards can be seen (a Drifter hole from the C2, one from the C5)
  ("window.mkLifeOf = lifeOf;",
   "window.mkReady.then((S) => { const t = Date.now(); for(const [id, from, p] of [[31000002, 'c2', {size: 'large', dr: true}], [31000001, 'c5p', {size: 'large', dr: true}]]){ whAddSys(id, t); if(S[from]) Object.assign(whAddLink(S[from], id, t - 3600e3), p); } whSave(); whS.drawKey = ''; whPaint(true); whFit(); whPaint(true); });\n  window.mkLifeOf = lifeOf;"),
]
for a, b in P:
    n = s.count(a)
    assert n == 1, (n, a[:90])
    s = s.replace(a, b)
s = s.replace('// PATCHED by patch_sh.py', '// PATCHED by patch_col.py (class colours, statics look, Drifter short names) on top of patch_sh.py', 1)
open(out, 'w', encoding='utf-8').write(s); print('wrote', out, len(P), 'changes')
