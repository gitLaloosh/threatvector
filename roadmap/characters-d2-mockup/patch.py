"""The proposed delivery 2 changes (saved logins, the Characters tab, the switcher, the four bug fixes) on a copy of index.html (main 58583c7).
A working guide for the build, not the build: each replacement must match exactly once.

Usage: python3 -I patch.py <index.html> <out.html>   (d2_store.js and d2_ui.js beside this file)
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
src, out = sys.argv[1], sys.argv[2]
h = open(src, encoding='utf-8').read()
STORE = open(os.path.join(HERE, 'd2_store.js'), encoding='utf-8').read()
UI = open(os.path.join(HERE, 'd2_ui.js'), encoding='utf-8').read()


def rep(old, new, label):
    global h
    n = h.count(old)
    assert n == 1, f'{label}: {n} matches'
    h = h.replace(old, new)


def rep_rx(rx, new, label):
    global h
    m = list(re.finditer(rx, h, re.S))
    assert len(m) == 1, f'{label}: {len(m)} matches'
    h = h[:m[0].start()] + new + h[m[0].end():]


# ---- CSS: the switcher lamp, the permission list, the rows' tickers ----
rep('  .sso-perms a{margin-left:4px;}', '  .sso-perms a{margin-left:4px; color:var(--cyan);}', 'perms link')   # found 2026-12-12: the link drew in the browser's own blue on the dark panel
rep('  .sh-chs{display:flex; flex-direction:column;}\n',
    '  .sh-chs{display:flex; flex-direction:column;}\n'
    '  button.pf-lamp.pf-sw{width:24px; flex:none; padding:0; align-items:center; justify-content:center; color:var(--text-dim);} button.pf-lamp.pf-sw[hidden]{display:none;}   /* delivery 2: the switcher beside the Pilot lamp */\n'
    '  @media (max-width:599px){ button.pf-lamp.pf-sw{width:44px;} }\n'
    '  .ch-perms{display:grid; grid-template-columns:repeat(auto-fill, minmax(170px, 1fr)); gap:2px 12px; margin:4px 0 2px;} .ch-perms label{display:flex; align-items:center; gap:8px; min-height:32px; font:12.5px var(--sans); color:var(--text);}\n'
    '  @media (max-width:599px){ .ch-perms label{min-height:44px;} }\n'
    '  .ch-bar{display:flex; align-items:center; gap:8px; padding:8px 4px 0; border-top:1px solid var(--line);} .ch-bar .sh-revall{margin-left:auto;} .ch-lost{padding:6px 4px 0;}   /* delivery 2: one bar under the rows */\n'
    '  .ch-addp{padding:8px 4px 0; border-top:1px solid var(--line);} .ch-addp .pp-lede{margin-bottom:4px;} .ch-addh{margin-bottom:2px; font:12.5px var(--sans); color:var(--text-dim);} .ch-addh b{font-size:13px; font-weight:600; color:var(--heading);} .ch-addp.ch-for{margin-left:44px; padding-top:0; border-top:0; padding-bottom:4px;} .ch-go{display:flex; flex-wrap:wrap; align-items:center; gap:8px 12px; margin:6px 0 10px;} .ch-go .sso-sub{order:3; flex-basis:100%; margin-top:0;} .ch-go [data-sso="add-no"]{margin-left:auto;}\n'
    '  .ch-tk{font-weight:400; color:var(--text-dim); font-size:11.5px;} .sh-ch .ch-nox{flex:none; width:28px;} .sh-ch .sh-mn .pp-fs{white-space:nowrap; overflow:hidden; text-overflow:ellipsis;}\n'
    '  @media (max-width:599px){ .sh-ch{flex-wrap:wrap;} .sh-ch .sh-mn{flex-basis:calc(100% - 92px);} .sh-ch .ch-nox{width:44px;} .sh-ch button.wh-lib{min-height:44px; width:44px;} .sh-ch .sh-tr{margin-left:auto;} }\n', 'css')

# ---- the header: the switcher, after the Pilot lamp ----
rep('        <button type="button" class="pf-lamp pf-fitl" id="profileFitL"',
    '        <button type="button" class="pf-lamp pf-sw" id="profileSw" aria-haspopup="menu" aria-expanded="false" aria-label="Switch character" title="Switch character" hidden></button>\n'
    '        <button type="button" class="pf-lamp pf-fitl" id="profileFitL"', 'header')

# ---- constants: the ship type permission (D5; the owner 2026-12-12: "Yes, ask now (Recommended)") ----
rep("const SSO_WP = 'esi-ui.write_waypoint.v1';\n",
    "const SSO_WP = 'esi-ui.write_waypoint.v1';\nconst SSO_SHIP = 'esi-location.read_ship_type.v1';   // delivery 2 (D5): asked with every character, read from delivery 3\n", 'ship')
rep("[SSO_WP]: 'Waypoints'};", "[SSO_WP]: 'Waypoints', [SSO_SHIP]: 'Ship type'};", 'names')
rep("PF_TAB_NAME = {eve: 'EVE',", "PF_TAB_NAME = {eve: 'Characters',", 'tab name')
rep("const SSO_FROM = ['loc', 'online', 'stand', 'eve', 'wp'];", "const SSO_FROM = ['loc', 'online', 'stand', 'eve', 'wp', 'add'];   // delivery 2: 'add', Add character and Log in again", 'from')

# ---- ssoStart: exact = ask for these only (Add character: another character's permissions aren't this one's) ----
rep('async function ssoStart(want, from){', 'async function ssoStart(want, from, exact){', 'start sig')
rep("  const scopes = [...new Set([...ssoWant(), ...(sso.scp || []), ...(want || [])])].filter(x => SSO_SCOPE_NAMES[x]);",
    "  const scopes = [...new Set(exact ? want || [] : [...ssoWant(), ...(sso.scp || []), ...(want || [])])].filter(x => SSO_SCOPE_NAMES[x]);", 'start scopes')

# ---- ssoKeep: into the store; nothing revoked (bug 3) ----
rep_rx(r'// A checked token kept: the access token in memory.*?\nfunction ssoKeep\(t, v\)\{.*?\n\}\n',
       '''// A checked token kept for its character in this browser's store (every tab); nothing is revoked here (2026-12-11 bug 3: adding a
// second character used to end the first). The selected one also in this tab's memory. Returns whether it's the selected one now.
async function ssoKeep(t, v){
  await chLock(v.id, () => chPut(v.id, {rt: t.refresh_token, at: t.access_token, exp: v.exp}));
  const isNew = !chOf(v.id), c = chSet(v.id, {name: v.name, st: 'ok', scp: v.scp});
  if(!c) throw codedError('SSO-09', `This browser keeps up to ${CH_MAX} characters. Remove one first.`);
  const pick = (side.rec.pilot && side.rec.pilot.id === v.id) || chList().length === 1;   // the owner: "Only the first (Recommended)"; a login again stays selected
  if(pick){ sso.access = t.access_token; sso.exp = v.exp; sso.scp = v.scp; sso.fails = 0; sso.renewAt = 0; sso.renewErr = ''; sso.lost = false; sso.who = {id: v.id, name: v.name}; }
  else ch.note = {id: v.id, text: isNew ? `Added ${v.name}.` : `${v.name} is logged in again.`};
  return pick;
}
''', 'keep')

# ---- ssoLost: marked "log in again", nothing revoked (bug 1) ----
rep_rx(r'function ssoLost\(text\)\{.*?\n  ssoEnd\(\);.*?\n',
       '''function ssoLost(text){   // EVE ended this character's login: marked to log in again; nothing is revoked (2026-12-11 bug 1: the stored
  const who = sso.who; sso.lost = true;   // token may be another tab's fresh one). 032/054: lost before the drop, so Intel's You stays put
  if(who) chSet(who.id, {st: 'login'});
  ssoDrop();
''', 'lost')

# ---- ssoRenew: under the character's Web Lock, from the store ----
rep_rx(r'async function ssoRenew\(\)\{.*?\n\}\n(?=// Back from EVE)',
       '''async function ssoRenew(){
  const cid = ssoClientId(), who = sso.who;
  if(!cid || !who) throw ssoLost();
  if(ch.migP) await ch.migP;
  return chLock(who.id, async () => {
    let rec = await chGet(who.id);
    if(!rec) throw ssoLost();
    if(sso.who !== who) throw codedError('SSO-06', 'This tab switched character meanwhile.');
    if(rec.at && rec.exp - Date.now() > SSO_EARLY_MS){ sso.access = rec.at; sso.exp = rec.exp; return rec.at; }   // another tab renewed it a moment ago
    let m, r, t;
    for(let k = 0; ; k++){
      try{
        m = await ssoMeta();
        r = await ssoFetch(m.token_endpoint, {method: 'POST', headers: {'Content-Type': 'application/x-www-form-urlencoded'},
          body: new URLSearchParams({grant_type: 'refresh_token', refresh_token: rec.rt, client_id: cid}).toString()});
      }catch(e){ throw ssoWait(0, "CCP's login couldn't be reached to renew the login."); }
      if(r.status === 429){ const ra = Number(r.headers.get('retry-after')); throw ssoWait(1000 * (ra > 0 ? ra : 60), "CCP's login asked the page to wait before renewing the login."); }
      try{ t = await ssoJson(r); }catch(e){ throw ssoWait(0, `CCP's login answered ${Number(r.status)} to the renewal.`); }
      if(r.ok) break;
      if(t && t.error === 'invalid_grant'){ const now = k ? null : await chGet(who.id); if(now && now.rt !== rec.rt){ rec = now; continue; } throw ssoLost(); }   // the panel: a newer token stored meanwhile: once more with it
      throw ssoWait(0, `CCP's login answered ${Number(r.status)} to the renewal.`);
    }
    if(!t || typeof t.access_token !== 'string') throw ssoWait(0, `CCP's login answered ${Number(r.status)} without a token.`);
    const rt = typeof t.refresh_token === 'string' && t.refresh_token ? t.refresh_token : rec.rt;
    if(rt !== rec.rt) await chPut(who.id, {rt});   // first, before anything can fail ("may not be the same"; the owner's hand test 2026-12-12: it was)
    let v;
    try{ v = await ssoVerify(t.access_token, m, cid); }
    catch(e){ if(errorCodeOf(e) === 'SSO-04') throw ssoLost("The renewed login from EVE didn't check out. Log in again to go on."); throw ssoWait(0, "CCP's login keys couldn't be read to check the renewal."); }
    if(v.id !== who.id) throw ssoLost('EVE renewed the login for another character. Log in again to go on.');
    await chPut(who.id, {rt, at: t.access_token, exp: v.exp});
    if(v.scp.join(' ') !== (chOf(who.id) || {scp: []}).scp.join(' ')) chSet(who.id, {scp: v.scp});
    if(sso.who !== who){ if(sso.who && sso.access && sso.exp - Date.now() > SSO_EARLY_MS) return sso.access; throw codedError('SSO-06', 'This tab switched character meanwhile.'); }
    sso.access = t.access_token; sso.exp = v.exp; sso.scp = v.scp; sso.fails = 0; sso.renewAt = 0; sso.renewErr = '';
    renderSidePanel();
    return sso.access;
  });
}
''', 'renew')

# ---- ssoFinish: kept in the store; only the first character is selected; Add character turns no feature on ----
rep("  const from = pendOk && SSO_FROM.includes(pend.from) ? pend.from : '', want = pendOk && Array.isArray(pend.want) ? pend.want.filter(x => SSO_SCOPE_NAMES[x]) : [];",
    "  const from = pendOk && SSO_FROM.includes(pend.from) ? pend.from : '', want = pendOk && Array.isArray(pend.want) && pend.from !== 'add' ? pend.want.filter(x => SSO_SCOPE_NAMES[x]) : [];   // delivery 2: Add character turns no feature on", 'finish want')
rep("    ssoKeep(t, who);   // the access token in memory only; sent only to ESI, by esiFetch\n    if(!had || had.id !== who.id){",
    "    const pick = await ssoKeep(t, who);   // the access token in memory only; sent only to ESI, by esiFetch\n    if(pick && (!had || had.id !== who.id)){", 'finish keep')
rep('    if(!had) ssoEnd(); else sso.busy = false;', '    if(!had) ssoDrop(); else sso.busy = false;', 'finish catch')

# ---- ssoEnd -> ssoDrop (memory only, nothing revoked); Log out -> remove the selected character ----
rep_rx(r'// Ends the login in this tab: the keys go.*?\nfunction ssoEnd\(\)\{.*?\n\}\n',
       '''// This tab stops using the selected character's login (memory only): the stored login stays and nothing is revoked (delivery 2)
function ssoDrop(){
  sso.who = null; sso.access = null; sso.busy = false; sso.exp = 0; sso.scp = null; sso.fails = 0; sso.renewAt = 0; sso.renewErr = '';
  ssoOnPump(); ssoOnPaint();   // 029: no login, no online check and nothing on the portrait
  sideEveDrop();   // 030: no login, no EVE standings: the typed lists again
}
''', 'end')
rep_rx(r'function ssoLogout\(\)\{.*?\n\}\n',
       "function ssoLogout(){ const p = side.rec.pilot, c = p && chOf(p.id); if(c) chRemove(c.id); }   // delivery 2: Remove on the selected character's row\n", 'logout')

# ---- ssoInit: the old tab login moves into the store; the selected character from the list ----
rep_rx(r"  let who = null;\n  try\{ who = JSON\.parse\(ssoGet\(SSO_WHO\) \|\| 'null'\); \}catch\(e\)\{ who = null; \}\n.*?else ssoDel\(SSO_WHO, SSO_REFRESH, SSO_TAB\);\n",
       '''  let who = null;
  try{ who = JSON.parse(ssoGet(SSO_WHO) || 'null'); }catch(e){ who = null; }
  const rt0 = ssoGet(SSO_REFRESH);
  // delivery 2: a login this tab kept before (sessionStorage) moves into this browser's store once (one already stored wins), then goes
  if(who && Number.isInteger(who.id) && who.id > 0 && typeof who.name === 'string' && who.name && who.name.length <= EVE_NAME_MAX && rt0 && ssoClientId()) chMigrate(who, rt0);
  ssoDel(SSO_WHO, SSO_REFRESH, SSO_TAB);
  { // the selected character is Your pilot when it's stored here; nothing is fetched
    const p = side.rec.pilot, c = p && ssoClientId() ? chOf(p.id) || (ch.migP && who.id === p.id ? {id: who.id, name: who.name, st: 'ok', scp: []} : null) : null;
    if(c && c.st === 'login') sso.lost = true; else if(c){ sso.who = {id: c.id, name: c.name}; sso.scp = c.scp.length ? c.scp.slice() : null; }
  }
''', 'init')

# ---- the EVE tab's buttons: Add character, its trip, Select, Log in again ----
rep("    if(k === 'login' || k === 'eve-go' || k === 'on-again' || k === 'st-again') ssoStart(ssoWant(), 'eve'); else if(k === 'logout') ssoLogout();",
    "    if(k === 'login' || k === 'eve-go' || k === 'on-again' || k === 'st-again') ssoStart(ssoWant(), 'eve'); else if(k === 'logout') ssoLogout();\n"
    "    else if(k === 'add' || k === 'relog'){   // delivery 2: the permission list first (D4), for a row's character or any; a saved one's starts as it was\n"
    "      const id = Number(b.dataset.id) || 0, c = k === 'relog' ? chOf(id) : null, had = c ? c.scp.filter(s => CH_PERMS.includes(s)) : [];\n"
    "      ch.ask = 'add'; ch.for = id; ch.note = null; ch.pick = had.length ? new Set(had) : null; renderEveTab();\n"
    "      const g = document.querySelector('#eveTab [data-sso=\"add-go\"]'); if(g){ try{ g.scrollIntoView({block: 'nearest'}); }catch(err){ } g.focus({preventScroll: true}); }\n"
    "    }\n"
    "    else if(k === 'add-no'){ ch.ask = ''; ch.for = 0; ch.pick = null; renderEveTab(); }\n"
    "    else if(k === 'add-go') ssoStart([...(ch.pick || new Set(CH_PERMS))], 'add', true);\n"
    "    else if(k === 'use') chUse(Number(b.dataset.id));", 'clicks')

# ---- another tab changed Your pilot: follow it (bug 2) ----
rep_rx(r"  // Another tab typed or cleared the pilot \(side\.rec is shared\).*?\n  \}\);\n",
       '''  // Another tab picked another character, typed or cleared the pilot (side.rec is shared): this tab follows; nothing is revoked (bug 2)
  window.addEventListener('storage', (e) => {
    if(e.key === CH_IDX || e.key === null) ch.idx = null;
    if(e.key !== SIDE_KEY && e.key !== null){ if(e.key === CH_IDX){ chFollow(); chSwPaint(); } return; }
    const rec = sideRead();
    if(sso.who && rec.pilot && rec.pilot.id === sso.who.id && e.key !== null){ side.rec = rec; renderSidePanel(); return; }
    side.rec = rec; side.sug = null; sa.evidence = null; side.msg.pilot = null;
    chFollow(); renderSideChip(); if(sa.last) saRender();
  });
''', 'storage')

# ---- the store, in place of the duplicate-tab check (ssoTabInit is in d2_store.js) ----
rep_rx(r'// 028: a duplicated tab may start with a copy.*?\nfunction ssoTabInit\(\)\{.*?\n\}\n(?=// ---- v2026\.11\.09\.1)', STORE, 'store')

# ---- the Characters tab: shCharsHtml and shCharsWire ----
rep_rx(r"// the EVE tab's Your characters section \(D15\), above its EVE connection section\nfunction shCharsHtml\(\)\{.*?\nshCharsWire\(\);\n", UI, 'ui')

# ---- the EVE features section, under the characters ----
rep_rx(r'function eveConnHtml\(\)\{.*?\n\}\n(?=function renderEveTab)',
       '''function eveConnHtml(){   // delivery 2: what the selected character's login is used for (logging in is Add character, above)
  const m = pfModel();
  return `<div class="pp-sh">EVE features<span class="pp-sub">${escapeHtml(sso.who ? 'for ' + sso.who.name : m.lost ? 'login ended' : 'no character selected')}</span></div>
    <p class="pp-lede">What your selected character's EVE login is used for, in this browser.</p>${ssoPermsHtml()}${ssoNoteHtml()}${eveFeatsHtml(m)}${eveGoHtml(m)}`;
}
''', 'conn')

# ---- the shared menu: a dim word after a label, a ticked item (the switcher) ----
rep("function ctxMenuItemsHtml(o){ return o.items.map((it, k) => `<button type=\"button\" role=\"menuitem\" data-ctx-i=\"${Number(k)}\" title=\"${escapeHtml(it.title || it.label)}\">${escapeHtml(it.label)}</button>`).join(''); }",
    "function ctxMenuItemsHtml(o){ return o.items.map((it, k) => `<button type=\"button\" role=\"${escapeHtml('on' in it ? 'menuitemradio' : 'menuitem')}\"${ctxMenuOnHtml(it)} data-ctx-i=\"${Number(k)}\" title=\"${escapeHtml(it.title || it.label)}\">${escapeHtml((it.on ? '✓ ' : '') + it.label)}${ctxMenuSubHtml(it)}</button>`).join(''); }\n"
    "function ctxMenuOnHtml(it){ return 'on' in it ? ` aria-checked=\"${escapeHtml(String(!!it.on))}\"` : ''; }   // delivery 2: the switcher's ticked character\n"
    "function ctxMenuSubHtml(it){ return it.sub ? ` <span>${escapeHtml(it.sub)}</span>` : ''; }", 'menu')

# ---- the header: the switcher shown with a saved character; its press ----
rep("  if(pf.av !== avKey){ pf.av = avKey; document.getElementById('profileAv').innerHTML = profileAvHtml(r, 64); }",
    "  if(pf.av !== avKey){ pf.av = avKey; document.getElementById('profileAv').innerHTML = profileAvHtml(r, 64); }\n  pfTry(() => chSwPaint(), 0);   // delivery 2", 'render')
rep("  box.addEventListener('click', (e) => {\n    const b = e.target.closest('[data-pf-go]');",
    "  box.addEventListener('click', (e) => {\n    const sw = e.target.closest('#profileSw'); if(sw){ chSwOpen(sw); return; }   // delivery 2: the switcher\n    const b = e.target.closest('[data-pf-go]');", 'sw click')

# ---- info text: side#sso rewritten (it said "the login is for this tab" and that there's no server) ----
rep_rx(r' "side#sso": \[\n.*?\n \],\n', """ "side#sso": [
  "Logging in with EVE saves a character in this browser: every Threat Vector tab uses it until you remove it. The selected one is Your pilot; switch with ▾ beside your portrait.",
  "**Permissions:** Add character lists them all ticked; untick what that character shouldn't give. EVE shows them on its page and asks once, all or nothing.",
  "[How long it lasts] Until you remove it or EVE ends it (then: Log in on its row). Its keys stay in this browser, encrypted. Only the map server sees your login, once per connection, to check who you are.",
  "[Remove and Revoke all] Withdraws the character's permission at CCP, which logs it out on every device and browser. It doesn't sign you out of EVE's own website. A character on another EVE account: press Switch user on EVE's page."
 ],
""", 'info sso')

# ---- opening the Characters tab checks the other saved characters (once an hour each; the owner, 2026-12-12) ----
rep("  if(k === 'eve') renderEveTab();\n  else if(k === 'pilot') renderSidePanel();", "  if(k === 'eve'){ renderEveTab(); pfTry(() => chCheckAll(), 0); }\n  else if(k === 'pilot') renderSidePanel();", 'check pane')
rep("  renderProfile(); renderEveTab(); renderSidePanel(); renderMyShipPanel(); renderIntelPane(); pfTabsPaint(); profileFit();", "  renderProfile(); renderEveTab(); renderSidePanel(); renderMyShipPanel(); renderIntelPane(); pfTabsPaint(); profileFit();\n  if(pf.tab === 'eve') pfTry(() => chCheckAll(), 0);   // delivery 2", 'check open')

# ---- one look for removing (E10, E14): the trash button everywhere a row is removed, like the icon buttons beside it; red only on a confirm's button ----
rep("button.wh-lib.dl:not(:disabled){color:var(--danger); border-color:color-mix(in srgb, var(--danger) 60%, transparent);}", "", 'no red trash')
rep("button.sh-revall{color:var(--danger);}", "", 'no red revoke all')
rep("""`<button type="button" class="x-close" data-hm-rm="${Number(i)}" aria-label="${escapeHtml('Remove ' + lab.toLowerCase())}" title="Remove">×</button>`""",
    """`<button type="button" class="wh-lib dl" data-hm-rm="${Number(i)}" aria-label="${escapeHtml('Remove ' + lab.toLowerCase())}" title="Remove">${whLIconHtml('del')}</button>`""", 'mass row')
rep(".hm-ship .x-close{grid-column:4; position:static;}", ".hm-ship [data-hm-rm]{grid-column:4;}", 'mass css')
rep("  .hm-ship .hm-m, .hm-ship .wh-lnk{grid-column:1/-1;}   /* 078: the Finisher chip (D7) */",
    "  .hm-ship .hm-m, .hm-ship .wh-lnk{grid-column:1/-1;}   /* 078: the Finisher chip (D7) */\n  @media (max-width:599px){ .hm-ship{grid-template-columns:minmax(0, 1fr) minmax(0, 1fr);} .hm-ship .dmg-chip{grid-column:1; justify-self:start;} .hm-ship [data-hm-rm]{grid-column:2; justify-self:end;} .hm-ship > select, .hm-ship > input{min-width:0; width:100%; box-sizing:border-box;} }   /* a phone: the hull on its own line, Finisher and delete under it */", 'mass phone')
rep("""`<button type="button" class="x-close" data-sh-rm="${escapeHtml(k)}" aria-label="${escapeHtml('Take ' + shNm(e) + ' off the list')}" title="Take off the list">×</button>`""",
    """`<button type="button" class="wh-lib dl" data-sh-rm="${escapeHtml(k)}" aria-label="${escapeHtml('Take ' + shNm(e) + ' off the list')}" title="Take off the list">${whLIconHtml('del')}</button>`""", 'acl row')

open(out, 'w', encoding='utf-8').write(h)
print('patched', out)
