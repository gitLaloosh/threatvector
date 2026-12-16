// What one map's Durable Object does with a socket and a message (build queue 089, from the research prototype), minus Cloudflare: storage
// is any object with {exec, all, run} (ctx.storage.sql in Cloudflare through worker.mjs; node:sqlite in the tests). Kept as a snapshot plus a
// short change log compacted every COMPACT changes, so waking up reads at most a few kv rows + COMPACT log rows (Cloudflare counts rows scanned).
// A socket's own state (who, role, pilots here, its rate window) is plain data the Worker keeps in the socket's attachment, so it survives
// the object sleeping; nothing about pilots here is ever written to storage.
// Build queue 107 (delivery 4a; Project doc roadmap/characters-d4a-plan.md section 4): a socket carries every character its browser proved in
// one /auth (the ticket's `own`, each with its own role) and shows on the map those its hello shares (`shown`, fixed at hello): each in `who`
// with its own role, its pilots here only from a shown character that is a Member or more. `own` and `shown` live only in the ticket and the
// socket's attachment (DLA 9.5): never in storage, never in a message except `who`'s shown entries and the socket's own `you`.
import {PROTO, MSG_MAX, OPS_MAX, OPS_PER_MIN, HERE_MAX, HERE_AT_PAST, HERE_AT_AHEAD, SHARE_MAX, sysOk, shipOk} from './rules.mjs';
import {blank, apply, check, needs, sweep, bmOld} from './map.mjs';
import {roleOf, canJoin, setEntry} from './acl.mjs';
import {ownOf} from './auth.mjs';
import {ROLES} from './rules.mjs';
export const COMPACT = 100, LOG_KEEP = 1000, RATE_MS = 60e3;
const name40 = (x) => x.replace(/[\u0000-\u001f\u007f<>]/g, ' ').trim().slice(0, 40);
const rank = (r) => ROLES.indexOf(r);
const tracked = (r) => r === 'member' || r === 'manager' || r === 'admin';   // a Viewer isn't tracked (Wanderer's rule), per character since 107
const byId = (a, b) => a.id - b.id;
// why none of these characters may join (G1): Blocked only when every one on the list is Blocked, else not on the list
export function refusal(L){ const listed = L.filter(o => o.role !== null); return listed.length && listed.every(o => o.role === 'blocked') ? 'blocked' : 'not-on-list'; }
export class Room {
  constructor(sql){ this.sql = sql; this.socks = new Map(); this.load(); }
  load(){
    this.sql.exec('CREATE TABLE IF NOT EXISTS kv (k TEXT PRIMARY KEY, v TEXT)');
    this.sql.exec('CREATE TABLE IF NOT EXISTS log (seq INTEGER PRIMARY KEY, at INTEGER, ops TEXT)');   // author ids are not kept (DLA 9.5)
    this.sql.exec('CREATE TABLE IF NOT EXISTS used (jti TEXT PRIMARY KEY, exp INTEGER)');               // single-use tickets, kept past a sleep
    const kv = Object.fromEntries(this.sql.all('SELECT k, v FROM kv').map(r => [r.k, JSON.parse(r.v)]));
    this.S = Object.assign(blank(), kv.snap || {}); this.acl = kv.acl || []; this.meta = kv.meta || {}; this.prev = kv.prev || null;
    this.rk = Number.isInteger(kv.rk) ? kv.rk : 0;   // 107: when the hourly re-check is due (the alarm also sends pilots here, so it's kept here)
    for(const r of this.sql.all('SELECT seq, at, ops FROM log WHERE seq > ? ORDER BY seq', this.S.seq)){ for(const op of JSON.parse(r.ops)) apply(this.S, op, r.at || Date.now()); this.S.seq = r.seq; }
  }
  put(k, v){ this.sql.run('INSERT OR REPLACE INTO kv (k, v) VALUES (?, ?)', k, JSON.stringify(v)); }
  rkSet(t){ this.rk = t; this.put('rk', t); }
  made(){ return !!this.meta.name; }
  // a new map: its name and its first Admin (the creator); refused when this object already holds a map
  create(name, char, now){
    if(this.made()) return false;
    this.meta = {name, at: now}; this.acl = [{kind: 'char', id: char, role: 'admin'}];
    this.put('meta', this.meta); this.put('acl', this.acl); this.put('snap', this.S);
    return true;
  }
  // a ticket used once (a socket or a delete): remembered until it expires, in storage so a sleep can't forget it
  spend(tk, now){
    this.sql.run('DELETE FROM used WHERE exp <= ?', now);
    if(this.sql.all('SELECT jti FROM used WHERE jti = ?', tk.jti).length) return false;
    this.sql.run('INSERT INTO used (jti, exp) VALUES (?, ?)', tk.jti, tk.exp);
    return true;
  }
  // a socket arrives with a checked ticket (the Worker checked its signature and age)
  // 107: refused here only when none of the ticket's characters may join; until the hello the socket shows its first character if that one
  // may join (a protocol-2 page's hello changes nothing), else nothing and may do nothing but say hello
  join(sock, tk, now){
    if(!this.made()) return {err: 'no-such-map'};
    if(!this.spend(tk, now)) return {err: 'ticket-used'};
    const own = ownOf(tk).map(o => ({...o, name: name40(o.name), role: roleOf(this.acl, o)}));
    if(!own.length) return {err: 'not-on-list'};
    if(!own.some(o => canJoin(o.role))) return {err: refusal(own)};
    const s = {own, shown: [], ver: 0, here: [], win: []};
    this.show(s, canJoin(own[0].role) ? [own[0].char] : []);
    this.socks.set(sock, s);
    return {role: s.role, state: s};
  }
  // the socket's shown characters: who it is on the map (char/name/corp/alliance the first's, as before 107), its role the best of theirs
  // (each of them is in `who`, so no right hides behind another name: P2); pilots here only from the shown that are tracked
  show(s, ids){
    s.shown = ids.slice();
    const S = s.own.filter(o => s.shown.includes(o.char)), f = S[0] || s.own[0];
    Object.assign(s, {char: f.char, name: f.name, corp: f.corp, alliance: f.alliance});
    s.role = S.length ? S.reduce((b, o) => rank(o.role) > rank(b) ? o.role : b, S[0].role) : null;
    const ok = new Set(S.filter(o => tracked(o.role)).map(o => o.char));
    s.here = (s.here || []).filter(x => ok.has(x.id));
  }
  adopt(sock, s){ if(s && Number.isInteger(s.char) && Array.isArray(s.own) && Array.isArray(s.shown)) this.socks.set(sock, Object.assign({here: [], win: [], ver: 0}, s)); }   // after a sleep: from the socket's attachment
  state(sock){ return this.socks.get(sock) || null; }
  rate(s, n, now){ s.win = s.win.filter(t => now - t < RATE_MS); if(s.win.length + n > OPS_PER_MIN) return false; for(let i = 0; i < n; i++) s.win.push(now); return true; }
  // one message from a socket. Returns what to send: me (this socket), all (everyone), mgr (Admins and Managers), and flags for the caller:
  // close (this socket), recheck (every socket's role after a list change), dir (the Directory needs this map's list again), save (this
  // socket's attachment changed).
  msg(sock, raw, now){
    const s = this.socks.get(sock); if(!s) return {me: {t: 'err', e: 'not-joined'}};
    if(typeof raw !== 'string' || raw.length > MSG_MAX) return {me: {t: 'err', e: 'too-big'}};
    let m; try{ m = JSON.parse(raw); }catch(e){ return {me: {t: 'err', e: 'bad-json'}}; }
    if(!m || typeof m !== 'object') return {me: {t: 'err', e: 'bad-json'}};
    if(m.t === 'hello'){
      if(m.v !== PROTO && m.v !== PROTO - 1) return {me: {t: 'err', e: 'old-version', v: PROTO}, close: true};
      s.ver = m.v;
      // 107: who this socket shows, fixed here (G1, H1, H2, J1): the shared characters this ticket proved that may join; sharing none of
      // them, the first as before 107 (a protocol-2 hello shares the first); nobody left: refused with why, no reconnect (H5)
      const ids = m.v >= 3 && Array.isArray(m.share) ? [...new Set(m.share.filter(x => Number.isInteger(x) && x > 0))].slice(0, SHARE_MAX) : [s.own[0].char];
      let want = s.own.filter(o => ids.includes(o.char));
      if(!want.length) want = [s.own[0]];
      const ok = want.filter(o => canJoin(o.role));
      if(!ok.length) return {me: {t: 'err', e: refusal(want)}, gone: refusal(want)};
      bmOld(this.S, now);   // 111: a quiet map is swept only every COMPACT changes, so whoever opens it never gets a list past its 24 hours
      const n = s.here.length;
      this.show(s, ok.map(o => o.char));
      const who = s.here.length !== n;   // pilots here to send again only when the new set dropped some
      const mine = s.role === 'admin' || s.role === 'manager' ? this.acl : undefined, since = Number.isInteger(m.since) ? m.since : -1;
      const first = this.sql.all('SELECT MIN(seq) AS s FROM log')[0].s;
      if(since >= 0 && since <= this.S.seq && (since === this.S.seq || (first !== null && since >= first - 1))){
        const rows = this.sql.all('SELECT seq, ops FROM log WHERE seq > ? ORDER BY seq', since);
        return {me: {t: 'catchup', seq: this.S.seq, role: s.role, logs: rows.map(r => ({seq: r.seq, ops: JSON.parse(r.ops)})), acl: mine, name: this.meta.name, who: this.who(), here: this.here(), you: s.shown.slice()}, all: {t: 'who', who: this.who()}, here: who, save: true};
      }
      return {me: {t: 'snap', seq: this.S.seq, role: s.role, map: this.view(), acl: mine, name: this.meta.name, who: this.who(), here: this.here(), you: s.shown.slice()}, all: {t: 'who', who: this.who()}, here: who, save: true};
    }
    if(!s.shown.length) return {me: {t: 'err', e: 'hello-first', id: m.id}};   // 107: a socket showing nobody yet may only say hello
    if(m.t === 'ops'){
      if(s.role === 'viewer') return {me: {t: 'err', e: 'viewer', id: m.id}};
      if(!Array.isArray(m.ops) || !m.ops.length || m.ops.length > OPS_MAX) return {me: {t: 'err', e: 'bad-ops', id: m.id}};
      const ops = m.ops.map(check);
      if(ops.some(o => !o)) return {me: {t: 'err', e: 'bad-op', id: m.id}};
      if(ops.some(o => needs(o) === 'admin') && s.role !== 'admin') return {me: {t: 'err', e: 'admin-only', id: m.id}};
      if(!this.rate(s, ops.length, now)) return {me: {t: 'err', e: 'slow-down', id: m.id}};
      if(ops.some(o => o.op === 'clear')){ this.prev = {snap: JSON.parse(JSON.stringify(this.S)), at: now}; this.put('prev', this.prev); }
      const done = [], skipped = [];
      for(const o of ops){ const r = apply(this.S, o, now); if(typeof r === 'string') skipped.push([o, r]); else done.push(r); }
      if(!done.length) return {me: {t: 'ack', id: m.id, seq: this.S.seq, skipped}, save: true};
      const seq = ++this.S.seq;
      this.sql.run('INSERT INTO log (seq, at, ops) VALUES (?, ?, ?)', seq, now, JSON.stringify(done));
      if(seq % COMPACT === 0) this.compact(now);
      return {me: {t: 'ack', id: m.id, seq, skipped}, all: {t: 'ops', seq, ops: done}, save: true};
    }
    if(m.t === 'here'){   // where this member's switched-on pilots are now: kept with the socket only (never stored), sent on to everyone
      // 107: only this socket's shown characters that are tracked (a Member or more each: P2), under the name they were proven with; the
      // merged list goes out on the Worker's timer (H4), so the reply only says it changed
      const mine = new Map(s.own.filter(o => s.shown.includes(o.char) && tracked(o.role)).map(o => [o.char, o.name]));
      if(!mine.size) return {me: {t: 'err', e: 'viewer'}};   // as Wanderer: "Viewers can only view maps; they cannot be tracked"
      if(!Array.isArray(m.pilots) || m.pilots.length > HERE_MAX) return {me: {t: 'err', e: 'bad-here'}};
      const P = [];
      for(const x of m.pilots){
        if(!x || !Number.isInteger(x.id) || x.id <= 0 || !sysOk(x.sys) || (x.name !== undefined && typeof x.name !== 'string')) return {me: {t: 'err', e: 'bad-here'}};
        if(!mine.has(x.id)) continue;   // a character this socket doesn't show: dropped (an alt not proven, not shared or not listed: H2)
        const p = {id: x.id, name: mine.get(x.id), sys: x.sys};
        if(typeof x.on === 'boolean') p.on = x.on;   // 092 (D1): online in EVE, when the sender knows; anything else dropped
        if(Number.isInteger(x.at) && x.at > now - HERE_AT_PAST && x.at <= now + HERE_AT_AHEAD) p.at = x.at;   // when its place was read
        if(shipOk(x.ship)) p.ship = x.ship;   // 107 (G8): the ship's type id; anything else dropped
        P.push(p);
      }
      if(!this.rate(s, 1, now)) return {me: {t: 'err', e: 'slow-down'}};
      s.here = P;
      return {here: true, save: true};
    }
    if(m.t === 'acl'){
      if(!this.rate(s, 1, now)) return {me: {t: 'err', e: 'slow-down'}};
      const e = {kind: m.kind, id: m.id, role: m.role === null ? null : m.role}, r = setEntry(this.acl, s.role, e);
      if(r !== true) return {me: {t: 'err', e: r}, save: true};
      this.put('acl', this.acl);
      return {mgr: {t: 'acl', acl: this.acl}, recheck: true, dir: true, save: true};
    }
    if(m.t === 'restore'){
      if(s.role !== 'admin') return {me: {t: 'err', e: 'admin-only'}};
      if(!this.prev) return {me: {t: 'err', e: 'nothing-to-restore'}};
      const seq = this.S.seq + 1; this.S = Object.assign(blank(), this.prev.snap); this.S.seq = seq; bmOld(this.S, now); this.prev = null; this.put('prev', null);
      this.sql.run('DELETE FROM log'); this.compact(now);   // anyone behind gets the snapshot, never a replay across the restore
      return {all: {t: 'snap', seq, map: this.view(), name: this.meta.name, who: this.who(), here: this.here(), restored: true}};
    }
    return {me: {t: 'err', e: 'bad-type'}};
  }
  // every open socket's role again (after a list change, or the hourly re-check with fresh corporations and alliances from ESI)
  // 107: per character. A shown one going Blocked or off the list leaves the socket's shown set (and `who`, and the next pilots here); the
  // socket closes only when none is left (G1). Results: [sock, 'close', why] | [sock, 'role', role] | [sock, 'shown'] (save it, who and
  // pilots here again: P4) | [sock, 'save']. Characters not shown are rechecked at their next hello.
  recheck(aff){   // aff: Map char -> {corp, alliance} from ESI's POST /characters/affiliation/ (or nothing: the list changed)
    const out = [];
    for(const [sock, s] of this.socks){
      if(!s.shown.length) continue;   // waiting for its hello
      for(const o of s.own){ if(aff && aff.has(o.char)) Object.assign(o, aff.get(o.char)); o.role = roleOf(this.acl, o); }
      const S = s.own.filter(o => s.shown.includes(o.char)), keep = S.filter(o => canJoin(o.role));
      if(!keep.length){ this.socks.delete(sock); out.push([sock, 'close', refusal(S)]); continue; }
      const was = s.role, gone = keep.length !== S.length, n = (s.here || []).length;
      this.show(s, keep.map(o => o.char));
      if(s.role !== was) out.push([sock, 'role', s.role]);
      if(gone || (s.here || []).length !== n) out.push([sock, 'shown']);
      else if(s.role === was && aff) out.push([sock, 'save']);
    }
    return out;
  }
  leave(sock){ const s = this.socks.get(sock), had = this.socks.delete(sock); return had ? {all: {t: 'who', who: this.who()}, here: !!(s && s.here && s.here.length)} : null; }
  // the characters every socket shows (the re-check's affiliation lookup; 096's counts)
  chars(){ return [...new Set([...this.socks.values()].flatMap(s => s.shown))]; }
  // one place per pilot (092, D1): two sockets sending the same pilot (two devices tracking one character) keep the newest `at`, an entry without
  // `at` losing to one with it; on the same `at` the one that knows `on` (the owner: "The one with a known state (Recommended)"), else the later
  here(){
    const out = new Map(), at = (x) => Number.isInteger(x.at) ? x.at : -1;
    for(const s of this.socks.values()) for(const x of s.here || []){
      const y = out.get(x.id);
      if(!y || at(x) > at(y) || (at(x) === at(y) && !(typeof y.on === 'boolean' && typeof x.on !== 'boolean'))) out.set(x.id, x);
    }
    return [...out.values()].sort(byId);   // 107 (P1): in id order, so a member's pilots never come out as one run
  }
  // one entry per shown character of every socket, in id order (P1)
  who(){
    const seen = new Map();
    for(const s of this.socks.values()) for(const o of s.own) if(s.shown.includes(o.char)) seen.set(o.char, o.name);
    return [...seen].map(([id, name]) => ({id, name})).sort(byId);
  }
  view(){ const {sys, links, sigs, ends, pos, bms} = this.S; return {sys, links, sigs, ends, pos, ...(Object.keys(bms).length ? {bms} : {})}; }   // 111: bms only with a list in it
  compact(now){
    sweep(this.S, now); this.put('snap', this.S);
    this.sql.run('DELETE FROM log WHERE seq <= ?', this.S.seq - LOG_KEEP);
  }
}
