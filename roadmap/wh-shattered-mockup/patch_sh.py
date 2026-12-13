"""Shattered systems mockup: patches 099's prototype (claude/roadmap/wh-map-look-mockup/looks.js) into looks_sh.js.
Usage: python3 -I patch_sh.py looks.js looks_sh.js
Each change is a string the prototype has exactly once (the script stops if it doesn't). Needs shatter.js loaded first (mkShattered, mkSmallOnly, mkShLine)."""
import sys
src, out = sys.argv[1:]
s = open(src, encoding='utf-8').read()
P = [
  # 1. the card: shattered C1-C6 drawn as the specials (purple bar, purple class word; far out a purple tile). The owner: "Purple bar (Recommended)"
  ("spc = !k && ['c13', 'th', 'dr'].includes(cl)",
   "spc = !k && (['c13', 'th', 'dr'].includes(cl) || window.mkShattered(n))"),
  # 2. a connection touching a C13 with no size set is drawn as small (the owner: "Yes" to a default S)
  ("const lw = {small: 1.5, medium: 2.5, large: 3.5, xl: 5}[l.size] || 2.5",
   "const lw = {small: 1.5, medium: 2.5, large: 3.5, xl: 5}[l.size || (window.mkSmallOnly(l) ? 'small' : '')] || 2.5"),
  # 3. the gauge's letter: a faint S for that default (as 099's default life is faint)
  ("const t = SIZE_T[m.l.size] || '?'; c.font = `800 ${(t.length > 1 ? 7.5 : 8.5) * k}px ${font}`; c.fillStyle = C.text; c.textAlign = 'center'; c.fillText(t, x, y + 3 * k);",
   "const dS = !m.l.size && window.mkSmallOnly(m.l), t = SIZE_T[m.l.size] || (dS ? 'S' : '?'); c.font = `800 ${(t.length > 1 ? 7.5 : 8.5) * k}px ${font}`; c.fillStyle = C.text; c.textAlign = 'center'; if(dS) c.globalAlpha = GA * 0.5; c.fillText(t, x, y + 3 * k); c.globalAlpha = GA;"),
  # 4. the system's hover card: "C4 · shattered" and one dim line of what it means
  ("row(k ? 'Security' : 'Class', escapeHtml(k ? whSecTxt(n) : whClsName(whCls(n))))",
   "row(k ? 'Security' : 'Class', k ? escapeHtml(whSecTxt(n)) : escapeHtml(whClsName(whCls(n)) + (window.mkShattered(n) ? ' · shattered' : '')) + (window.mkShattered(n) ? `<br><span style=\"color:var(--text-dim)\">${escapeHtml(window.mkShLine(n))}</span>` : ''))"),
  # 5. the gauge's hover card: where the default size comes from
  ("row('Size', escapeHtml(SIZE_W[l.size] || 'not set'))",
   "row('Size', l.size || !window.mkSmallOnly(l) ? escapeHtml(SIZE_W[l.size] || 'not set') : 'Small (frigate)<br><span style=\"color:var(--text-dim)\">default: every hole in or out of a C13 is small-ship</span>')"),
  # 6. the mockup's Key: what purple and the faint S mean (the page's ⓘ legend line, as the plan would word it)
  ("document.body.appendChild(kp); key.onclick",
   "kp.insertAdjacentHTML('beforeend', '<div class=\"sh-pilh\" style=\"margin-top:8px\">Purple and shattered (this mockup)</div>' + [['Purple bar', 'C13, Thera, Drifter and shattered C1–C6 systems: special rules (the class word says which)'], ['Shattered', 'no structures anyone can anchor; an extra k-space static; ice and rich ore. C13: frigates and destroyers only'], ['Faint S', 'a connection to a C13 with no size set: every hole in or out of a C13 is small-ship']].map(([a, b]) => `<div class=\"sh-pr\"><span style=\"color:var(--text-dim);min-width:96px\">${a}</span><span>${b}</span></div>`).join(''));\n  document.body.appendChild(kp); key.onclick"),
]
for a, b in P:
    n = s.count(a)
    assert n == 1, (n, a[:80])
    s = s.replace(a, b)
s = s.replace('// Wormholes map look mockup, round 2:', '// PATCHED by patch_sh.py for the shattered systems mockup (6 changes, marked by window.mkShattered / mkSmallOnly / mkShLine).\n// Wormholes map look mockup, round 2:', 1)
open(out, 'w', encoding='utf-8').write(s); print('wrote', out, len(P), 'changes')
