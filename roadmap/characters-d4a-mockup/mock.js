// Delivery 4a mockup (research session, 2026-12-13): the share card on a shared map, the members list with one entry per character you
// share, a refusal, and Send to in the Intel map's menu. Made-up characters ("Mk …"); CCP's login, ESI, the map server and delivery 3's
// readings (ch.live) stood in: no network, nothing kept. Prototype code: the build reuses the page's own pieces ("Reuse, don't add").
(function(){
  const A = 91000002, B = 91000003, C = 91000004, D = 91000005, E = 91000006, K = 91000020, L = 91000021, MAP = 'a'.repeat(64);
  const ALL = [SSO_ON, SSO_LOC, SSO_SHIP, SSO_SC, SSO_SA, SSO_WP];
  const NM = {[A]: 'Mk Alpha', [B]: 'Mk Bravo', [C]: 'Mk Charlie', [D]: 'Mk Delta', [E]: 'Mk Echo', [K]: 'Mk Kilo', [L]: 'Mk Lima'};
  // stand-ins: the store, ESI, the map server
  const store = new Map();
  chGet = async (id) => store.get(id) || null; chPut = async (id, o) => { store.set(id, o); }; chDel = async (id) => { store.delete(id); }; chWipe = async () => { store.clear(); };
  chLock = (id, fn) => fn(); ssoRevoke = async () => {}; chCheck = async () => {}; ssoClientId = () => 'madeUpClientId';
  saAffiliation = async (ids) => ids.map(id => ({character_id: id, corporation_id: 98000001}));
  getOrg = async () => ({name: 'Mk Industries', ticker: 'MKIND'});
  saIdsToNames = async (ids) => new Map(ids.map(i => [i, 'Mk Industries']));
  shHost = () => 'https://maps.mock.invalid'; shMine = async () => {};
  // J-space systems from the page's own table (nobody in them)
  const T = whTable(), J = []; for(const id of T.at.keys()){ if(J.length >= 3) break; J.push(id); }
  // delivery 3's readings, stood in: on, sys, ship (type name)
  const live = {[A]: {on: true, sys: J[0], ship: 'Stratios'}, [B]: {on: true, sys: J[1], ship: 'Astero'}, [E]: {on: false, sys: J[2], ship: 'Tengu'}};
  // characters: A selected, B and E saved and tracked, C saved but not tracked, D tracked from a Local log only
  it.dir = {entries: async function*(){ }}; it.chars = new Map([[D, {id: D, name: 'Mk Delta', sys: ''}]]);
  sh.track = new Set([A, B, D, E]); sh.trk = new Map();
  // the page's new store (tvWhShare), kept in memory in the mockup
  const SHARE = {};   // mapId -> {ids, off, you}
  // ---- the share card (section 5) and what you share (after answering)
  const sw = (on, attr, label, dis) => `<input type="checkbox" class="mys-sw" role="switch" ${attr}${on ? ' checked' : ''}${dis ? ' disabled' : ''} aria-label="${escapeHtml(label)}">`;
  function lineOf(id){
    if(!chOf(id)) return {t: 'Local log only: log in to share it', s: 'dim', dis: true};
    if(!shTrack().has(id)) return {t: 'Not tracked: on the list only, no position', s: 'dim'};
    const r = live[id]; if(!r) return {t: 'Saved in this browser', s: 'dim'};
    return r.on ? {t: `Online · ${whName(r.sys)} · ${r.ship}`, s: 'good'} : {t: `Logged off · last seen in ${whName(r.sys)}`, s: 'dim'};
  }
  window.mkPick = null;
  function cardHtml(m){
    const cur = SHARE[m.id], pick = mkPick || new Set(cur ? cur.ids : []), off = mkOff !== null ? mkOff : !!(cur && cur.off);
    const sel = ((side.rec && side.rec.pilot) || {}).id, tr = [...new Set([...chList().filter(c => c.st === 'ok').map(c => c.id), ...[...shTrack()].filter(id => !chOf(id))])].sort((a, b) => (b === sel) - (a === sel) || NM[a].localeCompare(NM[b]));
    const rows = tr.map(id => { const Lr = lineOf(id);
      return `<div class="sh-ch"><span class="sh-chav">${shAvHtml('char', id, NM[id])}</span><span class="sh-mn"><span class="sh-nm ch-nm"><span class="ch-n">${escapeHtml(NM[id])}</span>${id === sel ? '<span class="sso-tag">Your pilot</span>' : ''}</span><span class="pp-fs" data-l="${escapeHtml(Lr.s)}">${escapeHtml(Lr.t)}</span></span>`
        + `<label class="sh-tr"><span>On this map</span>${sw(pick.has(id) && !Lr.dis, `data-mk-pick="${id}"`, NM[id] + ' on ' + m.name, Lr.dis)}</label></div>`; }).join('');
    return `<div class="sh-sec mk-share" role="group" aria-label="${escapeHtml('What you share on ' + m.name)}"><div class="sh-h">What you share on ${escapeHtml(m.name)}</div>`
      + `<div class="wh-note">Members see each character you switch on as its own entry, with its role; tracked ones also show their system and ship. Nothing is shared until you choose.</div>`
      + `<div class="sh-chs">${rows}</div>`
      + `<label class="sh-tr mk-off"><span>Show where my logged-off characters were last</span>${sw(off, 'data-mk-off', 'Show where my logged-off characters were last')}</label>`
      + `<div class="sh-ca"><button type="button" class="mys-primary" data-mk-share="save">${cur ? 'Save' : 'Share'}</button><button type="button" data-mk-share="later">${cur ? 'Cancel' : 'Not now'}</button></div></div>`;
  }
  window.mkOff = null;
  function youHtml(m){
    const s = SHARE[m.id]; if(!s) return '';
    const parts = s.ids.length ? s.ids.map(id => escapeHtml(NM[id]) + (!s.you.includes(id) ? ' <span class="d">(not on this map’s list: left out)</span>' : !shTrack().has(id) ? ' <span class="d">(no position: not tracked)</span>' : '')).join(', ') : 'nobody';
    return `<div class="sh-sec"><div class="sh-h">On this map as</div><div class="wh-note mk-you">${parts}${s.ids.length && s.off ? ' · with where logged-off ones were last' : ''} <button type="button" class="sa-link" data-mk-share="change">Change</button></div></div>`;
  }
  const liveHtml0 = shLiveHtml;
  shLiveHtml = (m) => {
    if(sh.ask) return liveHtml0(m);
    if(m.why === 'refused') return `<div class="sh-live off"><i></i>${escapeHtml(m.refused === 'blocked' ? 'Every character you share here is blocked on this map’s list.' : 'None of the characters you share here is on this map’s list: ask one of its Admins or Managers to add one, or share another.')}</div>`
      + `<div class="sh-ca"><button type="button" class="mys-primary" data-mk-share="retry">Try again</button><button type="button" data-mk-share="change">Change what I share</button></div>`;
    const ask = !SHARE[m.id] || mkCard;
    const h = liveHtml0(m);   // the live line, On now, Restore, the access list
    const cut = h.indexOf('<div class="sh-sec">');   // the card (or what you share) right under the live line
    const ins = ask ? cardHtml(m) : youHtml(m);
    return cut < 0 ? h + ins : h.slice(0, cut) + ins + h.slice(cut);
  };
  window.mkCard = false;
  // ---- the map server, stood in: one entry per shared character on the list (B isn't on this map's list), sorted by id
  const ROLE = {[A]: 'member', [C]: 'admin', [E]: 'member', [K]: 'member', [L]: 'manager'}, RANK = ['viewer', 'member', 'manager', 'admin'];
  function serve(m){
    const s = SHARE[m.id], share = s ? s.ids : [];
    const mine = share.length ? share.filter(id => ROLE[id]) : [((side.rec && side.rec.pilot) || {}).id].filter(id => ROLE[id]);
    s && (s.you = mine);
    m.conn = 'live'; m.why = ''; m.role = mine.map(id => ROLE[id]).sort((a, b) => RANK.indexOf(b) - RANK.indexOf(a))[0] || 'member';
    m.acl = Object.entries(ROLE).map(([id, role]) => ({kind: 'char', id: Number(id), role})); for(const id of Object.keys(ROLE)) sh.names.set(Number(id), NM[id]);
    m.who = [...mine, K, L].sort((a, b) => a - b).map(id => ({id, name: NM[id]}));
    m.here = [...mine.filter(id => share.includes(id) && shTrack().has(id) && live[id] && (live[id].on || (s && s.off))).map(id => ({id, name: NM[id], sys: live[id].sys, on: live[id].on, ship: live[id].ship})),
      {id: K, name: 'Mk Kilo', sys: J[0], on: true}, {id: L, name: 'Mk Lima', sys: J[1], on: true}].sort((a, b) => a.id - b.id);
  }
  shConnect = (m) => { if(!m || sh.front !== m.id) return; serve(m); shPaint(); if(whS && whS.el){ whS.drawKey = ''; whPaint(true); } };
  // clicks and switches of the card (mockup only)
  document.addEventListener('change', (e) => {
    const t = e.target; if(!t.matches || !t.matches('[data-mk-pick], [data-mk-off]')) return;
    const m = shFront(); if(!m) return;
    if(t.dataset.mkOff !== undefined) mkOff = t.checked;
    else { if(!mkPick) mkPick = new Set(SHARE[m.id] ? SHARE[m.id].ids : []); if(t.checked) mkPick.add(Number(t.dataset.mkPick)); else mkPick.delete(Number(t.dataset.mkPick)); }
  }, true);
  document.addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('[data-mk-share]'); if(!b) return; e.stopPropagation();
    const m = shFront(); if(!m) return; const a = b.dataset.mkShare;
    if(a === 'save'){ const cur = SHARE[m.id]; SHARE[m.id] = {ids: [...(mkPick || new Set(cur ? cur.ids : []))].sort((x, y) => x - y), off: mkOff !== null ? mkOff : !!(cur && cur.off), you: []}; }
    if(a === 'later'){ if(!SHARE[m.id]) SHARE[m.id] = {ids: [], off: false, you: []}; }
    if(a === 'change'){ mkCard = true; m.why = ''; mkPick = null; mkOff = null; shPaintPops(); return; }
    if(a === 'retry'){ shConnect(m); return; }
    mkCard = false; mkPick = null; mkOff = null; shConnect(m);   // the shown set is fixed at hello: a change reconnects
  }, true);
  // ---- Send to (section 5), drawn with the Intel map menu's own classes: k-space systems from the page's tables
  function sendHtml(to, open){
    const here = 'Hek', there = 'Rens', all = [[A, here, true], [B, here, true], [E, there, true], [C, '', false]];
    const who = to === 'all' ? `All online in ${here} (2)` : NM[to];
    const same = to === 'all' || to === A || to === B;
    const list = open ? `<div class="it-rp-btns mk-tol" role="menu" aria-label="Send to">${all.map(([id, s, on]) => `<button type="button" role="menuitemradio" aria-checked="${id === to}" data-mk-to="${id}"${on ? '' : ' disabled'}>${escapeHtml(NM[id])}${id === to ? ' ✓' : ''} <span>${escapeHtml(on ? (id === A ? `selected · in ${s}` : `in ${s}`) : 'logged off')}</span></button>`).join('')}`
      + `<button type="button" role="menuitemradio" aria-checked="${to === 'all'}" data-mk-to="all">All online in ${here} (2)${to === 'all' ? ' ✓' : ''} <span>EVE’s route only</span></button></div>` : '';
    return `<div class="it-rp-mh"><b>Amamake</b> <span class="d">· 7 jumps from ${escapeHtml(here)}</span></div>`
      + `<div class="mk-to"><span class="d">To:</span><button type="button" class="mk-tob" aria-haspopup="menu" aria-expanded="${open}" data-mk-to="open">${escapeHtml(who)}${SH_CHEV}</button></div>${list}`
      + `<div class="it-rp-btns"><button type="button" role="menuitem">Send destination to EVE <span>(EVE's route)</span></button>`
      + `<button type="button" role="menuitem"${same && to !== 'all' ? '' : ' disabled'}>Send destination to EVE <span>(Threat Vector's route)</span><small>${escapeHtml(same && to !== 'all' ? '7 jumps' : to === 'all' ? 'one destination each: EVE plans every route' : `it starts from ${NM[A]}’s system; ${NM[to]} is in ${there}`)}</small></button>`
      + `<button type="button" role="menuitem" class="it-rp-av">Avoid this system</button></div>`;
  }
  window.mkSend = (to, open) => {
    switchTab('intel'); let m = document.getElementById('mkSend');
    if(!m){ m = document.createElement('div'); m.id = 'mkSend'; m.className = 'it-rp-menu ctx-menu'; m.setAttribute('role', 'menu'); m.setAttribute('aria-label', 'Amamake'); document.body.appendChild(m); }
    m.dataset.to = to; m.innerHTML = sendHtml(to, open); m.hidden = false;
    const w = innerWidth; m.style.left = Math.max(4, Math.min(w - m.offsetWidth - 4, w < 600 ? 4 : 420)) + 'px'; m.style.top = '150px';
  };
  document.addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('#mkSend [data-mk-to]'); if(!b) return;
    const to = b.dataset.mkTo, cur = document.getElementById('mkSend').dataset.to;
    if(to === 'open') mkSend(cur === 'all' ? 'all' : Number(cur), b.getAttribute('aria-expanded') !== 'true');
    else mkSend(to === 'all' ? 'all' : Number(to), false);
  }, true);
  const css = document.createElement('style');
  css.textContent = `.mk-off{justify-content:space-between;} .mk-you .d{color:var(--text-dim);}
    .mk-to{display:flex; align-items:center; gap:8px; padding:4px 8px 6px; border-bottom:1px solid var(--line); margin-bottom:4px;}
    .mk-tob{display:inline-flex; align-items:center; gap:6px; min-height:30px; padding:3px 8px; border:1px solid var(--line); border-radius:4px; background:transparent; color:var(--text); font:600 12px var(--sans); cursor:pointer;}
    .mk-tol{margin:0 0 6px; padding-bottom:4px; border-bottom:1px solid var(--line);}
    @media (max-width:599px){ .mk-tob{min-height:44px;} }`;
  document.head.appendChild(css);
  // ---- seed and scenes
  window.mkSeed = async () => {
    store.clear(); ch.idx = [{id: A, name: 'Mk Alpha', st: 'ok', scp: ALL}, {id: B, name: 'Mk Bravo', st: 'ok', scp: ALL}, {id: C, name: 'Mk Charlie', st: 'ok', scp: ALL}, {id: E, name: 'Mk Echo', st: 'ok', scp: ALL}];
    chIdxSave(); for(const c of ch.idx) store.set(c.id, {rt: 'madeUpRefresh' + c.id});
    await sideSetPilotId(A, 'Mk Alpha'); chAdopt(chOf(A));
    for(const k of Object.keys(SHARE)) delete SHARE[k]; mkCard = false; mkPick = null; mkOff = null;
    const s = document.getElementById('mkSend'); if(s) s.hidden = true;
  };
  window.mkScene = async (n) => {
    await mkSeed(); switchTab('wh');
    if(n === 'admin-card'){ await sideSetPilotId(C, 'Mk Charlie'); chAdopt(chOf(C)); }
    if(!shFront()){ shMap(MAP, 'Mk Home chain'); shOpen(MAP, 'Mk Home chain'); const t = Date.now(); for(const id of J) whAddSys(id, t); whAddLink(J[0], J[1], t); whAddLink(J[1], J[2], t); whSave(); }
    const m = shFront();
    if(n === 'shared'){ SHARE[MAP] = {ids: [A, B, E], off: false, you: []}; }
    if(n === 'refused'){ SHARE[MAP] = {ids: [B], off: false, you: []}; }
    if(n === 'admin-shared'){ SHARE[MAP] = {ids: [A, C], off: false, you: []}; }
    serve(m);
    if(n === 'refused'){ m.why = 'refused'; m.refused = 'not-on-list'; m.who = []; m.here = []; m.conn = 'off'; }
    whS.drawKey = ''; whPaint(true); shPaint(); const P = whS.el.querySelector('.wh-pop[data-pop="live"]'); if(!P || P.hidden) whPop('live'); shPaintPops();
  };
  const bar = document.createElement('div');
  bar.id = 'mkBar';
  bar.setAttribute('style', 'position:fixed; left:8px; bottom:8px; z-index:9999; display:flex; flex-wrap:wrap; gap:4px; max-width:calc(100vw - 16px); padding:6px; background:var(--panel); border:1px solid var(--line); border-radius:6px; font:12px var(--sans);');
  bar.innerHTML = '<b style="align-self:center;color:var(--text-dim)">MOCKUP:</b>';
  for(const [n, f] of [['Share card', () => mkScene('ask')], ['Sharing', () => mkScene('shared')], ['Refused', () => mkScene('refused')], ['Admin: card', () => mkScene('admin-card')], ['Admin: on the map', () => mkScene('admin-shared')], ['Send to', () => { mkSend(A, true); }], ['Send to: Mk Echo', () => { mkSend(E, false); }], ['Send to: all online', () => { mkSend('all', false); }]]){
    const x = document.createElement('button'); x.type = 'button'; x.textContent = n; x.className = 'mk-case'; x.style.cssText = 'padding:4px 8px; min-height:0;'; x.onclick = f; bar.appendChild(x); }
  document.body.appendChild(bar);
  mkScene('ask');
})();
