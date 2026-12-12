// ---- Saved logins (several characters, delivery 2; Project doc roadmap/characters-d2-plan.md) ----
// Every character logged in with EVE stays in this browser, for all its tabs, until it's removed (the panel, 2026-12-11: "logins kept in
// this browser, shared by all tabs"). Its tokens: IndexedDB `tv-logins`, store `chars` {id, iv, ct}, AES-GCM with a non-extractable key
// in store `key` (tidiness, not protection: a script on this site could still use it; Revoke all deletes the key). A token-free list in
// localStorage `tvChars` {v: 1, chars: [{id, name, st, scp}]} draws the header and the Characters tab at once. st: 'ok', 'login' (EVE
// refused its renewal: log in again), 'scope' (a feature that's on needs a permission it lacks). The selected character is Your pilot
// (dscanSide), as before (the panel: "Selected character per browser").
const CH_DB = 'tv-logins', CH_IDX = 'tvChars', CH_LOCK = 'tv-sso:', CH_MAX = 20;
const CH_PERMS = [SSO_ON, SSO_LOC, SSO_SHIP, SSO_SC, SSO_SA, SSO_WP];   // D4: one trip per character, every permission ticked first
const ch = {idx: null, dbP: null, keyP: null, migP: null, ask: '', for: 0, checking: false, pick: null, rm: 0, note: null, aff: new Map(), affBusy: false};
function chList(){ if(!ch.idx) ch.idx = chIdxRead(); return ch.idx; }
function chIdxRead(){
  let o = null; try{ o = JSON.parse(localStorage.getItem(CH_IDX) || 'null'); }catch(e){ o = null; }
  const a = o && o.v === 1 && Array.isArray(o.chars) ? o.chars : [], seen = new Set();
  return a.filter(c => c && Number.isInteger(c.id) && c.id > 0 && !seen.has(c.id) && seen.add(c.id) && typeof c.name === 'string' && c.name && c.name.length <= EVE_NAME_MAX).slice(0, CH_MAX)
    .map(c => ({id: c.id, name: c.name, st: ['ok', 'login', 'scope'].includes(c.st) ? c.st : 'ok', scp: Array.isArray(c.scp) ? c.scp.filter(x => typeof x === 'string').slice(0, 20) : [], chk: Number.isFinite(c.chk) && c.chk > 0 ? c.chk : 0}));
}
function chIdxSave(){ try{ localStorage.setItem(CH_IDX, JSON.stringify({v: 1, chars: chList()})); }catch(e){ /* this visit only */ } }
function chOf(id){ return chList().find(c => c.id === id) || null; }
function chSet(id, o){
  const L = chList(); let c = chOf(id);
  if(!c){ if(L.length >= CH_MAX) return null; c = {id, name: '', st: 'ok', scp: []}; L.push(c); }
  Object.assign(c, o); chIdxSave(); chPost({chg: id}); return c;
}
function chDb(){
  if(!ch.dbP){
    ch.dbP = new Promise((res, rej) => {
      try{
        const r = indexedDB.open(CH_DB, 1);
        r.onupgradeneeded = () => { const d = r.result; if(!d.objectStoreNames.contains('chars')) d.createObjectStore('chars', {keyPath: 'id'}); if(!d.objectStoreNames.contains('key')) d.createObjectStore('key'); };
        r.onsuccess = () => res(r.result); r.onerror = () => rej(r.error); r.onblocked = () => rej(new Error('blocked'));
      }catch(e){ rej(e); }
    });
    ch.dbP.catch(() => { ch.dbP = null; });
  }
  return ch.dbP;
}
function chTx(store, mode, fn){ return chDb().then(d => new Promise((res, rej) => { const t = d.transaction(store, mode), r = fn(t.objectStore(store)); t.oncomplete = () => res(r && 'result' in r ? r.result : undefined); t.onerror = t.onabort = () => rej(t.error); })); }
function chKey(){
  if(!ch.keyP){
    ch.keyP = chTx('key', 'readonly', s => s.get('k')).then(k => k || crypto.subtle.generateKey({name: 'AES-GCM', length: 256}, false, ['encrypt', 'decrypt'])
      .then(n => chTx('key', 'readwrite', s => s.add(n, 'k')).then(() => n, () => chTx('key', 'readonly', s => s.get('k')))));   // two tabs at once: the first key wins
    ch.keyP.catch(() => { ch.keyP = null; });
  }
  return ch.keyP;
}
// {rt, at, exp} of a character (decrypted), or null
async function chGet(id){
  const r = await chTx('chars', 'readonly', s => s.get(id)).catch(() => null);
  if(!r || !r.iv || !r.ct) return null;
  try{ const k = await chKey(), p = await crypto.subtle.decrypt({name: 'AES-GCM', iv: r.iv}, k, r.ct); const o = JSON.parse(new TextDecoder().decode(p)); return o && typeof o.rt === 'string' && o.rt ? o : null; }catch(e){ return null; }
}
async function chPut(id, o){
  const k = await chKey(), iv = crypto.getRandomValues(new Uint8Array(12));
  const ct = await crypto.subtle.encrypt({name: 'AES-GCM', iv}, k, new TextEncoder().encode(JSON.stringify({rt: String(o.rt), at: typeof o.at === 'string' ? o.at : '', exp: Number(o.exp) || 0})));
  await chTx('chars', 'readwrite', s => s.put({id, iv, ct}));
}
function chDel(id){ return chTx('chars', 'readwrite', s => s.delete(id)).catch(() => {}); }
function chWipe(){ ch.dbP = null; ch.keyP = null; return new Promise(res => { try{ const r = indexedDB.deleteDatabase(CH_DB); r.onsuccess = r.onerror = r.onblocked = () => res(); }catch(e){ res(); } }); }
// One renewal per character across this browser's tabs (a Web Lock per character); without navigator.locks, this tab only
function chLock(id, fn){ const L = typeof navigator !== 'undefined' && navigator.locks && typeof navigator.locks.request === 'function' ? navigator.locks : null; return L ? L.request(CH_LOCK + Number(id), fn) : fn(); }
function chPost(m){ try{ if(sso.bc) sso.bc.postMessage(m); }catch(e){ } }
// A login from before delivery 2 (this tab's sessionStorage): moved into the store once, then forgotten there; one already stored wins
function chMigrate(who, rt){
  ch.migP = chLock(who.id, async () => { if(chOf(who.id) && await chGet(who.id)) return; await chPut(who.id, {rt}); chSet(who.id, {name: who.name, st: 'ok'}); }).catch(() => {});
  return ch.migP;
}
// This tab uses a stored character (the selected one): its name and permissions from the list; the token is read when a feature asks
function chAdopt(c){
  ssoDrop();
  if(c.st === 'login'){ sso.lost = true; return; }
  sso.who = {id: c.id, name: c.name}; sso.scp = c.scp.length ? c.scp.slice() : null; sso.lost = false;
  ssoOn.stop = ''; ssoOn.next = 0; ssoOnPump(); ssoOnHello();
}
// The switcher and the tab's Select: Your pilot becomes this character (every tab follows, through dscanSide), the map in front reconnects as it
async function chUse(id){
  const c = chOf(id); if(!c || (side.rec.pilot && side.rec.pilot.id === id && (sso.who || sso.lost))) return;
  chAdopt(c); ch.note = null;
  side.msg.pilot = {text: 'Looking up your pilot…'}; renderSidePanel();
  try{ await sideSetPilotId(c.id, c.name); }catch(e){ side.msg.pilot = {text: withCode('Error: ' + e.message, errorCodeOf(e)), err: true}; }
  try{ const m = shFront(); if(m && m.ws){ shClose(m); sh.auth = null; shConnect(m); } }catch(e){ }
  renderSidePanel(); renderEveTab();
}
// Another tab changed Your pilot or the list: this tab follows (nothing is revoked; the 2026-12-11 bug 2)
function chFollow(){
  const p = side.rec.pilot, c = p && ssoClientId() ? chOf(p.id) : null;
  if(c && (!sso.who || sso.who.id !== c.id || c.st !== 'ok')) chAdopt(c);
  else if(!c && (sso.who || sso.lost)){ ssoDrop(); sso.lost = false; }
  renderSidePanel(); renderEveTab(); renderProfile();
}
// × on a row: its token revoked at CCP, which ends its login in every browser (the owner's hand test 2026-12-12), its tracking stops; the
// selected one hands Your pilot to the next saved character (the owner: "Next saved character (Recommended)")
async function chRemove(id){
  const rec = await chLock(id, () => chGet(id));
  if(rec) ssoRevoke(rec.rt);
  await chDel(id);
  const L = chList(), k = L.findIndex(c => c.id === id), name = k >= 0 ? L[k].name : '';
  if(k >= 0) L.splice(k, 1); chIdxSave(); chPost({rm: id});
  if(shTrack().has(id)) shTrackSet(id, false);
  if(side.rec.pilot && side.rec.pilot.id === id){
    ssoDrop(); sso.lost = false;
    const nx = L.find(c => c.st === 'ok') || L[0];
    if(nx) await chUse(nx.id); else sideSetPilot('');
  }
  return name;
}
async function chRevokeAll(){
  for(const c of chList().slice()){ const rec = await chLock(c.id, () => chGet(c.id)); if(rec) ssoRevoke(rec.rt); }
  ch.idx = []; chIdxSave(); await chWipe(); chPost({rm: 0});
  shTrack().clear(); sh.trk = new Map(); shTrackSave(); shTrackArm();
  ssoDrop(); sso.lost = false; ssoOnLogout(); itGlLogout(); sideEveLogout(); sideSetPilot('');
}
// Opening the Characters tab checks each saved character that isn't the selected one, at most once an hour (the owner, 2026-12-12:
// "yes" to a check instead of a renew button): one renewal under its lock; EVE refusing it marks it 'login' (nothing revoked); anything
// else (CCP down, 429) leaves it as it was. When it was checked is kept in tvChars (`chk`, a time, no token), so tabs share the hour.
const CH_CHECK_MS = 3600000;
async function chCheck(id, cid){
  return chLock(id, async () => {
    const rec = await chGet(id); if(!rec) return;
    if(rec.at && rec.exp - Date.now() > SSO_EARLY_MS) return;   // renewed a moment ago: it works
    let m, r, t;
    try{
      m = await ssoMeta();
      r = await ssoFetch(m.token_endpoint, {method: 'POST', headers: {'Content-Type': 'application/x-www-form-urlencoded'},
        body: new URLSearchParams({grant_type: 'refresh_token', refresh_token: rec.rt, client_id: cid}).toString()});
      t = await ssoJson(r);
    }catch(e){ return; }
    if(!r.ok){ if(t && t.error === 'invalid_grant'){ const now = await chGet(id); if(!now || now.rt === rec.rt) chSet(id, {st: 'login'}); } return; }
    if(!t || typeof t.access_token !== 'string') return;
    const rt = typeof t.refresh_token === 'string' && t.refresh_token ? t.refresh_token : rec.rt;
    if(rt !== rec.rt) await chPut(id, {rt});
    let v; try{ v = await ssoVerify(t.access_token, m, cid); }catch(e){ return; }
    if(v.id !== id) return;
    await chPut(id, {rt, at: t.access_token, exp: v.exp});
  });
}
function chCheckAll(){
  const cid = ssoClientId(); if(!cid || ch.checking) return;
  const sel = side.rec.pilot ? side.rec.pilot.id : 0, now = Date.now();
  const due = chList().filter(c => c.st === 'ok' && c.id !== sel && !(now - (c.chk || 0) < CH_CHECK_MS));
  if(!due.length) return;
  ch.checking = true;
  for(const c of due) c.chk = now; chIdxSave();
  (async () => { for(const c of due){ await chCheck(c.id, cid).catch(() => {}); } })().finally(() => { ch.checking = false; renderEveTab(); chSwPaint(); });
}
// The switcher (the ▾ beside the Pilot lamp): your saved characters, the selected one ticked, then Add character and Manage characters
function chStWord(c){ return c.st === 'login' ? 'log in again' : c.st === 'scope' ? 'needs EVE’s OK' : ''; }
function chSwOpen(b){
  const sel = side.rec.pilot ? side.rec.pilot.id : 0, r = b.getBoundingClientRect();
  const items = chList().map(c => ({label: c.name, sub: chStWord(c), on: c.id === sel, act: () => chUse(c.id)}));
  items.push({label: 'Add character…', act: () => { ch.ask = 'add'; openProfile('eve'); }}, {label: 'Manage characters…', act: () => openProfile('eve')});
  b.setAttribute('aria-expanded', 'true');
  ctxMenuOpen({name: 'Your characters', items, x: r.left, y: r.bottom + 4, opener: b});
}
function chSwPaint(){ const b = document.getElementById('profileSw'); if(!b) return; const h = !chList().length; if(b.hidden !== h) b.hidden = h; if(!b.firstChild) b.innerHTML = SH_CHEV; }
// BroadcastChannel tv-sso: a character added, changed or removed in another tab (2026-12-12: the duplicate-tab check went with sessionStorage)
function ssoTabInit(){
  if(typeof BroadcastChannel !== 'function') return;
  try{ sso.bc = new BroadcastChannel(SSO_BC); }catch(e){ return; }
  sso.bc.onmessage = (e) => { const m = e && e.data; if(!m || typeof m !== 'object' || !('chg' in m || 'rm' in m)) return; ch.idx = null; chFollow(); chSwPaint(); };
}
