// ---- The Characters tab (was the EVE tab; delivery 2, the owner: "\"Characters\", switches below (Recommended)") ----
// Every character saved in this browser first (the selected one on top), then every one with a Local log in Intel's chat-log folder and no
// login (090's Your characters). A row: portrait, name and tickers, its one line (only what's known now, the owner: "Only what's known
// (Recommended)"), Track (D16), and for a saved one Select and × (Remove: revoked at CCP, which ends its login on every device, the owner's
// hand test 2026-12-12). Add character opens the permission list, every permission ticked (D4; CCP's page can't untick, hand test 4).
function chAffLoad(ids){
  const need = ids.filter(id => !ch.aff.has(id)); if(!need.length || ch.affBusy) return;
  ch.affBusy = true;
  saAffiliation(need).then(a => { for(const x of a || []) if(x && x.character_id) ch.aff.set(x.character_id, {c: x.corporation_id, a: x.alliance_id || 0}); })
    .catch(() => { for(const id of need) ch.aff.set(id, null); }).finally(() => { ch.affBusy = false; renderEveTab(); });
}
function chTkHtml(id){ const f = ch.aff.get(id); return f ? ` <span class="ch-tk">${orgTickerHtml('corporation', f.c)}${chAllyTkHtml(f.a)}</span>` : ''; }
function chAllyTkHtml(a){ return a ? ' ' + orgTickerHtml('alliance', a) : ''; }
// {t: its line, s: its colour, b: its button (built by chBtnHtml)} for a row
function chRowLine(c, sel, T, m){
  const t = sh.trk && sh.trk.get(c.id), at = T.has(c.id) ? (t && t.last ? ` · tracked, in ${whName(t.last)}` : ' · tracked') : '';
  if(!c.saved) return {t: 'Local log only' + at, s: 'dim', b: ['add', c.id, 'Log in']};
  if(c.st === 'login') return {t: 'EVE ended this login', s: 'warn', b: ['relog', c.id, 'Log in']};
  if(c.id !== sel) return {t: 'Saved in this browser' + at, s: 'dim', b: ['use', c.id, 'Select']};
  if(m.pend.length) return {t: 'Needs EVE’s OK for a feature that’s on' + at, s: 'warn', b: ['eve-go', 0, 'Continue to EVE']};
  const p = []; if(m.online !== null) p.push(m.online ? 'Online' : 'Logged off'); if(m.locSys) p.push(itSysName(m.locSys));
  return {t: (p.join(' · ') || 'Logged in') + at, s: m.online === true ? 'good' : 'lit', b: null};
}
function chBtnHtml(b){ return b ? `<button type="button" data-sso="${escapeHtml(b[0])}" data-id="${Number(b[1])}">${escapeHtml(b[2])}</button>` : ''; }
function chMeTagHtml(me){ return me ? '<span class="sso-tag">Your pilot</span>' : ''; }
function chRowHtml(c, sel, T, m){
  const L = chRowLine(c, sel, T, m), on = T.has(c.id), me = c.id === sel;
  return `<div class="${escapeHtml('sh-ch' + (me ? ' ch-me' : ''))}"><span class="sh-chav">${shAvHtml('char', c.id, c.name)}</span><span class="sh-mn"><span class="sh-nm">${escapeHtml(c.name || 'a character')}${chTkHtml(c.id)}${chMeTagHtml(me)}</span>`
    + `<span class="pp-fs" data-l="${escapeHtml(L.s)}">${escapeHtml(L.t)}</span></span>${chBtnHtml(ch.ask === 'add' && ch.for === c.id ? null : L.b)}`
    + `<label class="sh-tr"><span>Track</span><input type="checkbox" class="mys-sw" role="switch" data-sh-trk="${Number(c.id)}"${shChkHtml(on)} aria-label="${escapeHtml('Track ' + (c.name || 'this character'))}"></label>`
    + (c.saved ? `<button type="button" class="wh-lib dl" data-chc="rm" data-id="${Number(c.id)}" aria-label="${escapeHtml('Remove ' + c.name)}" title="Remove: logs it out on every device and withdraws its EVE permission">${whLIconHtml('del')}</button>` : '<span class="ch-nox" aria-hidden="true"></span>') + '</div>' + chForBoxHtml(c);   // the page's delete button (the Wormholes lists' Delete selected): × only closes panels
}
// The permission list (D4). For one character (its row's Log in) it opens right under that row, indented under its name, headed
// "Log in: <name>" in the row's own name style, and the row's Log in button steps aside while it's open (the owner, 2026-12-12: "we should
// make it more clear who you're logging in here"); Add character's opens under the rows, headed "Add a character".
function chForOf(){ return ch.for ? chOf(ch.for) || (it && it.chars && it.chars.get(ch.for)) || null : null; }
function chAddHead(c, n){ return c ? [c.st ? 'Log in again:' : 'Log in:', c.name] : [n ? 'Add a character' : 'Log in with EVE', '']; }
function chAddLede(c, n){
  const sw = ' (on another EVE account: Switch user there)';
  if(c && c.st) return `It had the ticked permissions before. On EVE’s page, pick ${c.name}${sw}.`;
  if(c) return `On EVE’s page, pick ${c.name}${sw}. Untick what it shouldn’t give.`;
  return n ? `You pick it on EVE’s page${sw}. Untick what it shouldn’t give (a scout’s contacts, say).` : `It’s saved in this browser; every tab uses it until you remove it. You pick it on EVE’s page${sw}.`;
}
function chCancelHtml(b){ return b ? '<button type="button" data-sso="add-no">Cancel</button>' : ''; }
function chAddBoxHtml(c, n){
  const pick = ch.pick || new Set(CH_PERMS), H = chAddHead(c, n);
  return `<div class="${escapeHtml('ch-addp' + (c ? ' ch-for' : ''))}" role="group" aria-label="${escapeHtml(H.join(' ').trim())}"><div class="ch-addh">${escapeHtml(H[0])} <b>${escapeHtml(H[1])}</b></div><p class="pp-lede">${escapeHtml(chAddLede(c, n))}</p>`
    + `<div class="ch-perms">${shJoinHtml(CH_PERMS, (s) => `<label><input type="checkbox" data-ch-perm="${escapeHtml(s)}"${shChkHtml(pick.has(s))}><span>${escapeHtml(SSO_SCOPE_NAMES[s])}</span></label>`)}</div>`
    + `<div class="ch-go"><button type="button" class="sso-btn" data-sso="add-go"${ssoBtnStateHtml()}><img src="${SSO_BTN_IMG}" alt="Log in with EVE Online" width="270" height="45"></button>`
    + `<span class="sso-sub">${ctxHtml(`EVE asks for ${pick.size} permission${pick.size === 1 ? '' : 's'}`)}${infoBtnHtml('side#sso')}</span>`
    + `${chCancelHtml(n || c)}</div></div>`;
}
function chForBoxHtml(c){ return ch.ask === 'add' && ch.for === c.id ? chAddBoxHtml(c, 1) : ''; }   // under its own row
function chAddHtml(n){ return (n && ch.ask !== 'add') || (ch.for && chForOf()) ? '' : chAddBoxHtml(null, n); }   // closed (or open under a row): nothing here
function chAskHtml(){
  const a = ch.rm, c = a > 0 ? chOf(a) : null; if(!a || (a > 0 && !c)) return '';
  const all = a < 0, title = all ? 'Revoke every login and stop all tracking?' : `Remove ${c.name}?`;
  const txt = all ? 'Every character saved here is logged out on every device and browser, and Threat Vector’s permissions are withdrawn at CCP. All tracking stops, shared maps forget where your characters are, and Your pilot is cleared.'
    : 'Its EVE permission is withdrawn at CCP, which logs it out on every device and browser. Its tracking stops and shared maps forget where it is. You can log in again any time.';
  return `<div class="sh-confirm" role="alertdialog" aria-label="${escapeHtml(title)}"><div class="sh-title">${escapeHtml(title)}</div><div class="wh-note">${escapeHtml(txt)}</div>`
    + `<div class="sh-ca"><button type="button" class="mys-danger" data-chc="yes">${escapeHtml(all ? 'Revoke all' : 'Remove and revoke')}</button><button type="button" data-chc="no">Cancel</button></div></div>`;
}
// one bar under the rows: + Add character on the left (while its list is closed), Revoke all on the right, and under them one dim line
// for a lost computer (the owner, 2026-12-12: "can we clean this up? wasted space, misaligned content")
function chAddBtnHtml(b){ return b ? '<button type="button" data-sso="add">+ Add character</button>' : ''; }
function chBarHtml(n){
  if(!n) return '';
  return `<div class="ch-bar">${chAddBtnHtml(ch.ask !== 'add')}<button type="button" class="mys-quiet sh-revall" data-chc="all">Revoke all…</button></div>`
    + `<div class="wh-note ch-lost">Lost this computer? Remove Threat Vector on <a class="sh-lnk" href="${escapeHtml(SSO_APPS_URL)}">EVE’s site ↗</a> from another device.</div>`;
}
function shCharsHtml(){
  const T = shTrack(), sel = side.rec.pilot ? side.rec.pilot.id : 0, m = pfModel();
  const saved = chList().map(c => Object.assign({saved: true}, c)).sort((a, b) => (b.id === sel) - (a.id === sel));
  const logs = it && it.chars ? [...it.chars.values()].filter(c => !chOf(c.id)).map(c => ({id: c.id, name: c.name})) : [];
  const rows = saved.concat(logs); chAffLoad(rows.map(c => c.id));
  const nt = ch.note ? `<div class="wh-note sh-done" role="status">${escapeHtml(ch.note.text)} ${chBtnHtml(ch.note.id ? ['use', ch.note.id, 'Switch to it'] : null)}</div>` : '';
  const dir = !it || !it.dir ? `<div class="wh-note">${escapeHtml('Characters with a Local log show here once Intel’s chat-log folder is chosen.')} <button type="button" class="sa-link" data-chc="intel">Go to Intel</button></div>` : '';
  return `<div class="pp-sh">Your characters<span class="pp-sub">${escapeHtml(`${saved.length} saved · ${[...T].filter(id => rows.some(c => c.id === id)).length} tracked`)}</span></div>`
    + chAskHtml() + nt + `<div class="sh-chs">${shJoinHtml(rows, (c) => chRowHtml(c, sel, T, m))}</div>` + dir + chAddHtml(saved.length) + chBarHtml(saved.length);
}
function shCharsWire(){
  if(typeof document === 'undefined' || !document.addEventListener) return;   // LESSON #36: stub DOM
  document.addEventListener('change', (e) => {
    const t = e.target; if(!t || !t.dataset || !t.closest('#eveTab')) return;
    if(t.dataset.shTrk){ ch.note = null; shTrackSet(Number(t.dataset.shTrk), t.checked); renderEveTab(); }
    else if(t.dataset.chPerm){ if(!ch.pick) ch.pick = new Set(CH_PERMS); if(t.checked) ch.pick.add(t.dataset.chPerm); else ch.pick.delete(t.dataset.chPerm); renderEveTab(); }
  });
  document.addEventListener('click', (e) => {
    const b = e.target && e.target.closest ? e.target.closest('#eveTab [data-chc]') : null; if(!b) return;
    const a = b.dataset.chc;
    if(a === 'intel'){ if(typeof closeProfile === 'function') closeProfile(); switchTab('intel'); return; }
    if(a === 'rm' || a === 'all'){ ch.rm = a === 'all' ? -1 : Number(b.dataset.id); ch.note = null; renderEveTab(); return; }
    if(a === 'no'){ ch.rm = 0; renderEveTab(); return; }
    if(a === 'yes'){
      const k = ch.rm; ch.rm = 0;
      (k < 0 ? chRevokeAll().then(() => 'Revoked: every character logged out everywhere, its permissions withdrawn, all tracking stopped.')
        : chRemove(k).then(n => `${n || 'The character'} removed: logged out everywhere and its EVE permission withdrawn.`))
        .then(t => { ch.note = {text: t}; const m = shFront(); if(m){ m.hereSent = ''; shTrackHere(); } if(whS && whS.el){ whS.drawKey = ''; whPaint(true); } renderEveTab(); renderProfile(); chSwPaint(); });
    }
  });
}
shCharsWire();
