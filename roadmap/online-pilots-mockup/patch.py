"""Delivery 1 prototype (online-only pilots): applies the proposed page changes to a copy of index.html (main c517008).

Usage: python3 -I patch.py <index.html> <out.html>
Each replacement must match exactly once, so a drifted page fails loudly.
"""
import sys
src, out = sys.argv[1:3]
s = open(src, encoding='utf-8').read()

def rep(old, new):
    global s
    n = s.count(old)
    assert n == 1, f'{n} matches for: {old[:80]!r}'
    s = s.replace(old, new)

# 1. CSS: a logged-off or unknown row is dimmed and says so (colour tokens only)
rep(".sh-pils{display:flex; flex-direction:column; margin-bottom:6px;}",
    ".sh-pils{display:flex; flex-direction:column; margin-bottom:6px;}\n"
    "  .sh-pr.sh-dim .sh-av, .sh-pr.sh-dim .sh-pn{opacity:.55;} .sh-pst{color:var(--text-faint); font-size:11px; white-space:nowrap;}   /* D1: logged off / status unknown */")

# 2. Which pilots show, the row look, the hover heading
rep("function shPilotsAt(id){ const m = shFront(); return (m ? m.here : shMyPilots()).filter(x => x.sys === id); }",
    "const SH_PIL_ALL_KEY = 'tvWhPilAll', SH_ON_FRESH_MS = 180000;   // D1: show logged-off and unknown pilots too (off: online only)\n"
    "function shPilAll(){ if(sh.pilAll === undefined){ try{ sh.pilAll = JSON.parse(localStorage.getItem(SH_PIL_ALL_KEY) || 'false') === true; }catch(e){ sh.pilAll = false; } } return sh.pilAll; }\n"
    "function shPilAllSet(v){ sh.pilAll = !!v; try{ localStorage.setItem(SH_PIL_ALL_KEY, JSON.stringify(!!v)); }catch(e){ /* this visit only */ } }\n"
    "// every pilot in a system (online first), or only those EVE says are online (the default)\n"
    "function shPilotsIn(id){ const m = shFront(); return (m ? m.here : shMyPilots()).filter(x => x.sys === id).sort((a, b) => (b.on === true) - (a.on === true)); }\n"
    "function shPilotsAt(id){ const L = shPilotsIn(id); return shPilAll() ? L : L.filter(x => x.on === true); }")
rep("function shPilRowsHtml(L){ return L.map(x => `<div class=\"sh-pr\">${shAvHtml('char', x.id, x.name)}<span class=\"sh-pn\">${escapeHtml(x.name || 'a pilot')}</span></div>`).join(''); }",
    "function shPilRowsHtml(L){ return L.map(x => { const st = x.on === true ? '' : x.on === false ? 'logged off' : 'status unknown';\n"
    "  return `<div class=\"sh-pr${st ? ' sh-dim' : ''}\">${shAvHtml('char', x.id, x.name)}<span class=\"sh-pn\">${escapeHtml(x.name || 'a pilot')}</span>${st ? `<span class=\"sh-pst\">${escapeHtml(st)}</span>` : ''}</div>`; }).join(''); }\n"
    "function shPilCountTxt(L){ const on = L.filter(x => x.on === true).length; return `${L.length} pilot${L.length === 1 ? '' : 's'}${on < L.length ? ` · ${on} online` : ''}`; }")
rep("pop.innerHTML = `<div class=\"sh-pilh\">${escapeHtml(`${whName(n)} · ${L.length} pilot${L.length === 1 ? '' : 's'}`)}</div>",
    "pop.innerHTML = `<div class=\"sh-pilh\">${escapeHtml(`${whName(n)} · ${shPilCountTxt(L)}`)}</div>")
rep("`<div class=\"wh-sub\">${escapeHtml(`Pilots here · ${L.length}`)}</div>",
    "`<div class=\"wh-sub\">${escapeHtml(`Pilots here · ${shPilCountTxt(L)}`)}</div>")

# 3. The switch in Wormholes settings, under its own heading (the page's wh-lz switch row, data-wh-sw)
rep("`<div class=\"wh-sub\">Map</div><button type=\"button\" data-wh-z=\"arr\">Rearrange as a tree</button>",
    "`<div class=\"wh-sub\">Map</div><button type=\"button\" data-wh-z=\"arr\">Rearrange as a tree</button>")
rep("dropping where you moved them; locked systems stay where they are.</div></div>`",
    "dropping where you moved them; locked systems stay where they are.</div>`\n"
    "    + `<div class=\"wh-sub\">Pilots</div><div data-wh-pilset>${shPilSetHtml()}</div></div>`")
rep("function shPilSecHtml(n){",
    "function shPilSetHtml(){\n"
    "  const meOff = sso.who && shTrack().has(sso.who.id) && !ssoOn.show;   // your logged-in pilot has no online state without the online check\n"
    "  return `<label class=\"wh-lz\"><input type=\"checkbox\" class=\"mys-sw\" role=\"switch\" data-wh-sw=\"pilall\"${shPilAll() ? ' checked' : ''}> Show logged-off pilots</label>`\n"
    "    + `<div class=\"wh-note\">${escapeHtml('Off: only pilots EVE says are online. Pilots tracked only by their Local log count as unknown.')}</div>`\n"
    "    + (meOff ? `<div class=\"wh-note\">${escapeHtml(`${sso.who.name} shows as online once Show when I'm online in EVE is on (your profile's EVE tab).`)}</div>` : '');\n"
    "}\n"
    "function shPilSecHtml(n){")
rep("    if(f.dataset.whSw === 'lazy'){",
    "    if(f.dataset.whSw === 'pilall'){ shPilAllSet(f.checked); whS.drawKey = ''; whPaint(true); if(whS.pn !== undefined && typeof whPnRedraw === 'function') whPnRedraw('[data-wh-sw=\"pilall\"]'); return; }   // D1\n"
    "    if(f.dataset.whSw === 'lazy'){")

open(out, 'w', encoding='utf-8').write(s)
print('patched', out)
