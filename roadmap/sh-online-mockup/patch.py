"""Online / offline on a shared map's pill, panel and Maps list: the page change as text swaps on a copy of index.html (prototype).

Usage: python3 -I patch.py <index.html from main> <out.html>
Each swap must match exactly once (the build session re-finds them on its own main).
Built in build queue 108 (v2026.12.14.2); the unknown line's wording is D9's (the owner at the build review).
"""
import sys
src, out = sys.argv[1:3]
h = open(src, encoding='utf-8').read()

def swap(old, new):
    global h
    n = h.count(old)
    assert n == 1, f'{n} matches for: {old[:70]}'
    h = h.replace(old, new)

# CSS: a logged-off or unknown pilot's portrait dimmed, as 092's pilot rows dim theirs (.55)
swap('.sh-pr.sh-dim .sh-av, .sh-pr.sh-dim .sh-pn{opacity:.55;}',
     '.sh-pr.sh-dim .sh-av, .sh-pr.sh-dim .sh-pn, .sh-av.sh-avoff{opacity:.55;}')

# portraits: an entry marked off is dimmed
swap("function shAvsHtml(a){ return a.map(x => shAvHtml('char', x.id, x.name)).join(''); }",
     "function shAvsHtml(a){ return a.map(x => shAvHtml('char', x.id, x.name, x.off ? 'sh-avoff' : '')).join(''); }")

# the split: who's on the map (the server's `who`) by EVE's online state in its pilots here (`here`, 092): online only when EVE says so
swap("function shNames(a){",
     "function shOnSplit(m){\n"
     "  const h = new Map((m.here || []).map(x => [x.id, x])), on = [], off = [];\n"
     "  for(const w of m.who || []){ const x = h.get(w.id); if(x && x.on === true) on.push(w); else off.push({...w, off: true, unk: !(x && x.on === false)}); }\n"
     "  return {on, off, all: on.concat(off)};   // online first, then the rest dimmed\n"
     "}\n"
     "// \"3 online, 6 offline\" (a zero offline left out); short on a phone: \"3 on · 6 off\"\n"
     "function shOnText(s, short){ const a = s.on.length, b = s.off.length; return short ? (b ? `${a} on · ${b} off` : `${a} on`) : (b ? `${a} online, ${b} offline` : `${a} online`); }\n"
     "function shOnPillHtml(m, live, s){   // the pill's words: offline or a Viewer as before, else the split (full words; short on a phone)\n"
     "  const st = !live ? 'Offline, read-only' : m.role === 'viewer' ? 'Viewer, read-only' : ''; if(st) return escapeHtml(st);\n"
     "  return `<span class=\"mys-use-long\">${escapeHtml(shOnText(s, false))}</span><span class=\"mys-use-short\">${escapeHtml(shOnText(s, true))}</span>`;\n"
     "}\n"
     "function shNames(a){")

# the pill
swap("  const st = !live ? 'Offline, read-only' : m.role === 'viewer' ? 'Viewer, read-only' : m.who.length + ' on';\n"
     "  return shMapBtnHtml(m, live) + `<button type=\"button\" class=\"${escapeHtml(live ? 'wh-whob' : 'wh-whob off')}\" data-wh-pop=\"live\" aria-expanded=\"false\" title=\"${escapeHtml('Who’s on ' + m.name + ', and its access list')}\">${shFacesHtml(m.who, 3)}<span>${escapeHtml(st)}</span></button>`;",
     "  const s = shOnSplit(m);\n"
     "  return shMapBtnHtml(m, live) + `<button type=\"button\" class=\"${escapeHtml(live ? 'wh-whob' : 'wh-whob off')}\" data-wh-pop=\"live\" aria-expanded=\"false\" title=\"${escapeHtml('Who’s on ' + m.name + ', and its access list')}\">${shFacesHtml(s.all, 3)}<span>${shOnPillHtml(m, live, s)}</span></button>`;")

# the Maps list
swap("${live ? ` ${m.who.length} on now` : ''}`, live ? m.who : null); }",
     "${live ? ' ' + shOnText(shOnSplit(m), false) : ''}`, live ? shOnSplit(m).all : null); }")

# the panel: Online and Offline rows (status unknown named under Offline)
swap("(live && m.who.length ? `<div class=\"sh-sec\"><div class=\"sh-h\">On now</div><div class=\"sh-on\">${shFacesHtml(m.who)}<span>${escapeHtml(shNames(m.who))}</span></div></div>` : '')",
     "(live && m.who.length ? shOnSecHtml(shOnSplit(m)) : '')")
swap("// the map's panel (D2):",
     "function shOnRowHtml(t, a){ return a.length ? `<div class=\"sh-h\">${escapeHtml(t)}</div><div class=\"sh-on\">${shFacesHtml(a)}<span>${escapeHtml(shNames(a))}</span></div>` : ''; }\n"
     "function shOnSecHtml(s){\n"
     "  const unk = s.off.filter(x => x.unk);\n"
     "  return `<div class=\"sh-sec\">${shOnRowHtml('Online', s.on)}${shOnRowHtml('Offline', s.off)}${shOnUnkHtml(unk)}</div>`;\n"
     "}\n"
     "function shOnUnkHtml(unk){ return unk.length ? `<div class=\"wh-note\">${escapeHtml('Status unknown: ' + shNames(unk) + ' (not tracked, logged off with the location kept private, or EVE hasn’t answered lately)')}</div>` : ''; }\n"
     "// the map's panel (D2):")

open(out, 'w', encoding='utf-8').write(h)
print('patched', out)
