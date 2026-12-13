"""Delivery 3 mockup: what the page shows once EVE is read for every saved character (online, system, ship), on a copy of index.html.

Only the drawing: chLiveOf() stands in for the reader (the build's chTrk engine fills ch.live); mock_d3.js fills it with made-up values.
Usage: python3 -I patch_d3.py <index.html (main 729837a)> patched.html
"""
import sys
src, out = sys.argv[1:3]
s = open(src, encoding='utf-8').read()


def rep(old, new):
    global s
    c = s.count(old)
    assert c == 1, f'{c} matches for: {old[:90]}'
    s = s.replace(old, new)


# 1. what the reader knows, and the row's line from it (every saved character, not only the selected one)
start = s.index('function chRowLine(c, sel, T, m){')
end = s.index('function chBtnHtml(b){', start)
rep(s[start:end], r'''// Delivery 3: what the reader knows of each saved character, {on, onAt, sys, sysAt, ship, shipName}; filled by the tab that reads EVE and
// heard by the others (the mockup fills ch.live itself)
function chLiveOf(id){ return ch.live ? ch.live.get(id) || null : null; }
function chDt(){ const d = sysDowntime(Date.now()); return !!(d && d.k === 'now'); }   // EVE's daily downtime: nothing is read, nothing is known
function chLiveLine(L){   // [its words, its colour] from what's known, or null (not read: the switch off, no permission, not asked yet)
  if(!L || typeof L.on !== 'boolean') return null;
  if(chDt()) return ['Status unknown (EVE downtime)', 'dim'];
  if(!L.on) return ['Logged off' + (L.sys ? ` · last seen in ${whName(L.sys)}` : ''), 'dim'];
  const p = ['Online']; if(L.sys) p.push(whName(L.sys)); if(L.shipName) p.push(L.shipName);
  return [p.join(' · '), 'good'];
}
function chOnline(id){ const L = chLiveOf(id); return !!(L && L.on === true && !chDt()); }
// {t: its line, s: its colour, b: its button (built by chBtnHtml)} for a row
function chRowLine(c, sel, T, m){
  const t = sh.trk && sh.trk.get(c.id), at = T.has(c.id) ? ' · tracked' : '';
  if(!c.saved) return {t: 'Local log only' + (T.has(c.id) ? (t && t.last ? ` · tracked, in ${whName(t.last)}` : ' · tracked') : ''), s: 'dim', b: ['add', c.id, 'Log in']};
  if(c.st === 'login') return {t: 'EVE ended this login', s: 'warn', b: ['relog', c.id, 'Log in']};
  if(c.id === sel && m.pend.length) return {t: 'Needs EVE’s OK for a feature that’s on' + at, s: 'warn', b: ['eve-go', 0, 'Continue to EVE']};
  const L = chLiveLine(chLiveOf(c.id)), b = c.id === sel ? null : ['use', c.id, 'Select'];
  if(L) return {t: L[0] + at, s: L[1], b};
  return {t: (c.id === sel ? 'Logged in' : 'Saved in this browser') + at, s: c.id === sel ? 'lit' : 'dim', b};
}
''')

# 2. the heading's count: online too
rep("escapeHtml(`${saved.length} saved · ${[...T].filter(id => rows.some(c => c.id === id)).length} tracked`)",
    "escapeHtml(`${saved.length} saved · ${saved.filter(c => chOnline(c.id)).length} online · ${[...T].filter(id => rows.some(c => c.id === id)).length} tracked`)")

# 3. the switcher: online characters first, with where they are
rep("const items = chList().map(c => ({label: c.name, sub: chStWord(c), on: c.id === sel, act: () => chUse(c.id)}));",
    "const items = chList().slice().sort((a, b) => chOnline(b.id) - chOnline(a.id)).map(c => ({label: c.name, sub: chStWord(c) || chSwWhere(c.id), on: c.id === sel, act: () => chUse(c.id)}));")
rep("function chStWord(c){", "function chSwWhere(id){ const L = chLiveOf(id); return chOnline(id) ? (L.sys ? `online · ${whName(L.sys)}` : 'online') : ''; }\nfunction chStWord(c){")

# 4. your tracked pilots: EVE's reading when it's newer than the Local log's; online from the reader for every saved character; the ship
#    (own map only: shHereOut lists its fields, so the ship isn't sent)
start = s.index('function shOnNow(id){')
end = s.index('// what goes to the shared map:', start)
rep(s[start:end], r'''function shOnNow(id){ if(chDt()) return null; const L = chLiveOf(id); return L && typeof L.on === 'boolean' && Date.now() - L.onAt < SH_ON_FRESH_MS ? L.on : null; }
function shMyPilots(){ return [...shTrack()].map(id => { const t = sh.trk && sh.trk.get(id), L = chLiveOf(id), lt = t && t.t > 0 ? t.t : 0, e = !!(L && L.sys && L.sysAt > lt);
  return {id, name: (t && t.name) || (chOf(id) || {}).name || ((it.chars && it.chars.get(id)) || {}).name || '', sys: e ? L.sys : t ? t.last : null, on: shOnNow(id), at: Math.round(e ? L.sysAt : lt) || 0, ship: L && L.on && !chDt() ? L.shipName || '' : ''}; }).filter(x => x.sys); }
''')
rep("return `<div class=\"sh-pr${escapeHtml(st ? ' sh-dim' : '')}\">${shAvHtml('char', x.id, x.name)}<span class=\"sh-pn\">${escapeHtml(x.name || 'a pilot')}</span>${shPstHtml(st)}</div>`; }).join(''); }",
    "return `<div class=\"sh-pr${escapeHtml(st ? ' sh-dim' : '')}\">${shAvHtml('char', x.id, x.name)}<span class=\"sh-pn\">${escapeHtml(x.name || 'a pilot')}</span>${shPstHtml(st || x.ship || '')}</div>`; }).join(''); }")

open(out, 'w', encoding='utf-8').write(s)
print('patched', out)
