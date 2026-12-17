// Threat Vector's shared wormhole maps server (build queue 089, delivery 1a; Project doc roadmap/shared-maps-1a-plan.md). A Cloudflare Worker:
// the routes, CORS for this environment's own origin only, the ticket; a MapRoom Durable Object per map (a thin shell around core/room.mjs)
// and one Directory (core/directory.mjs). No Cloudflare imports, so Node's tests load this file with a fake env (test/worker.test.mjs).
// Nothing here logs: no token, ticket, name or id ever reaches a log line (the plan's section 6).
import {eveCheck, ticketMake, ticketRead, jti, ownOf, TICKET_MS, TOKEN_MAX} from './core/auth.mjs';
import {Room} from './core/room.mjs';
import {roleOf} from './core/acl.mjs';
import {mapName, forVer, PROTO, SHARE_MAX} from './core/rules.mjs';
import {dirInit, dirPut, dirDrop, dirMine, dirLive, dirStats, dirCount, capsOf, MAP_ID_RX} from './core/directory.mjs';
import {usageRead, DAYS_DEFAULT, DAYS_MAX} from './core/usage.mjs';

export const SSO_HOST = 'https://login.eveonline.com';
export const SSO_META = SSO_HOST + '/.well-known/oauth-authorization-server';
export const AFF_URL = 'https://esi.evetech.net/latest/characters/affiliation/?datasource=tranquility';   // the page's own (index.html ~24601)
export const ESI_UA = 'Threat Vector (https://threatvector.space; threatvectorapp@gmail.com)', ESI_COMPAT = '2025-08-26';   // the page's ESI_UA / ESI_COMPAT
export const BODY_MAX = 10000, RECHECK_MS = 3600e3, KEYS_MS = 3600e3, AFF_MAX = 1000;
// 107 (plan section 4): /auth takes a token for each saved character (SHARE_MAX), so its body may be that many tokens; pilots here go to
// everyone at most every HERE_FLUSH_MS (H4), the rest on the map's alarm (never setTimeout: a pending timer keeps the object awake, billed)
export const AUTH_BODY_MAX = SHARE_MAX * TOKEN_MAX + 4096, HERE_FLUSH_MS = 5000;
const CLOSE_GONE = 4003, CLOSE_DELETED = 4004, CLOSE_BAD = 4000;
// the two things Node can't make (a WebSocket pair, a 101 answer): swapped for fakes in the tests
export const R = {
  pair(){ const p = new WebSocketPair(); return [p[0], p[1]]; },
  upgraded(client){ return new Response(null, {status: 101, webSocket: client, headers: {'Sec-WebSocket-Protocol': 'tv1'}}); },
};
function corsHeaders(env){ return {'Access-Control-Allow-Origin': env.ORIGIN, 'Vary': 'Origin'}; }
function json(env, status, o){ return new Response(JSON.stringify(o), {status, headers: {...corsHeaders(env), 'Content-Type': 'application/json', 'Cache-Control': 'no-store'}}); }
async function bodyOf(req, max = BODY_MAX){
  const t = await req.text(); if(t.length > max) return null;
  try{ const o = JSON.parse(t); return o && typeof o === 'object' && !Array.isArray(o) ? o : null; }catch(e){ return null; }
}
const idSet = (v) => new Set(String(v || '').split(/[\s,]+/).map(Number).filter(n => Number.isInteger(n) && n > 0));
export function creators(env){ return idSet(env.CREATORS); }
export function admins(env){ return idSet(env.ADMINS); }   // 096: whose characters may read the server's counts (a secret, like CREATORS)
// CCP's published keys, from the address its metadata names (never hard-coded), kept an hour in this isolate's memory; fetched again once
// when a token names a key the copy lacks (a key change at CCP)
const keys = {jwks: null, at: 0};
export function keysReset(){ keys.jwks = null; keys.at = 0; }
async function jwksGet(force, now){
  if(keys.jwks && !force && now - keys.at < KEYS_MS) return keys.jwks;
  const m = await (await fetch(SSO_META, {headers: {'Accept': 'application/json'}})).json();
  if(!m || typeof m.jwks_uri !== 'string' || !m.jwks_uri.startsWith(SSO_HOST + '/')) throw new Error('jwks');
  const j = await (await fetch(m.jwks_uri, {headers: {'Accept': 'application/json'}})).json();
  if(!j || !Array.isArray(j.keys)) throw new Error('jwks');
  keys.jwks = j; keys.at = now;
  return j;
}
// ESI's public affiliation lookup: Map char -> {corp, alliance}, or null when ESI doesn't answer (the caller fails closed). ESI takes AFF_MAX
// ids a call, so more are asked in chunks (107, P8: before, ids past the first 1,000 kept their old corporation)
export async function affiliation(chars){
  const ids = [...new Set(chars)].filter(n => Number.isInteger(n) && n > 0); if(!ids.length) return new Map();
  const out = new Map();
  try{
    for(let i = 0; i < ids.length; i += AFF_MAX){
      const r = await fetch(AFF_URL, {method: 'POST', headers: {'Content-Type': 'application/json', 'User-Agent': ESI_UA, 'X-Compatibility-Date': ESI_COMPAT}, body: JSON.stringify(ids.slice(i, i + AFF_MAX))});
      if(!r.ok) return null;
      const a = await r.json(); if(!Array.isArray(a)) return null;
      for(const x of a) if(x && Number.isInteger(x.character_id)) out.set(x.character_id, {corp: Number.isInteger(x.corporation_id) ? x.corporation_id : 0, alliance: Number.isInteger(x.alliance_id) ? x.alliance_id : 0});
    }
    return out;
  }catch(e){ return null; }
}
function mapStub(env, id){
  if(typeof id !== 'string' || !MAP_ID_RX.test(id)) return null;
  try{ return env.MAPS.get(env.MAPS.idFromString(id)); }catch(e){ return null; }   // idFromString throws on an id this namespace never made
}
const dirStub = (env) => env.DIRECTORY.get(env.DIRECTORY.idFromName('directory'));
const inner = (path, o) => new Request('https://do' + path, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(o)});
async function innerJson(stub, path, o){ const r = await stub.fetch(inner(path, o)); let b = null; try{ b = await r.json(); }catch(e){ b = null; } return {status: r.status, body: b}; }

export default {
  async fetch(req, env){
    // another origin, or none, is turned away before anything else runs (and before any Durable Object is asked)
    if(req.headers.get('Origin') !== env.ORIGIN) return new Response(JSON.stringify({err: 'origin'}), {status: 403, headers: {'Content-Type': 'application/json'}});
    if(req.method === 'OPTIONS') return new Response(null, {status: 204, headers: {...corsHeaders(env), 'Access-Control-Allow-Methods': 'POST, GET', 'Access-Control-Allow-Headers': 'Content-Type', 'Access-Control-Max-Age': '600'}});
    const url = new URL(req.url), path = url.pathname, now = Date.now();
    let m = /^\/maps\/([0-9a-f]{64})\/ws$/.exec(path);
    if(m){
      if(req.method !== 'GET' || (req.headers.get('Upgrade') || '').toLowerCase() !== 'websocket') return json(env, 426, {err: 'websocket'});
      const pr = (req.headers.get('Sec-WebSocket-Protocol') || '').split(',').map(s => s.trim());
      const t = pr.find(s => s.startsWith('tk.'));
      if(!pr.includes('tv1') || !t) return json(env, 400, {err: 'protocol'});
      const tk = await ticketRead(env.TICKET_SECRET, t.slice(3), now);
      if(!tk) return json(env, 401, {err: 'bad-ticket'});   // refused before the map's object is asked
      const stub = mapStub(env, m[1]); if(!stub) return json(env, 404, {err: 'no-such-map'});
      const h = new Headers(req.headers); h.set('tv-tk', JSON.stringify(tk));   // what the Worker checked; a Durable Object can't be reached from outside
      return stub.fetch(new Request(req, {headers: h}));
    }
    if(req.method !== 'POST') return json(env, 404, {err: 'not-found'});
    const b = await bodyOf(req, path === '/auth' ? AUTH_BODY_MAX : BODY_MAX); if(!b) return json(env, 400, {err: 'bad-body'});
    if(path === '/auth'){
      // 107: {tokens: [selected, ...others]} (up to SHARE_MAX), or {token} (a protocol-2 page) as a list of one. Each is checked; the
      // selected one must pass (the page acts as it), the others are left out when they fail and their places returned in `bad`
      const L = Array.isArray(b.tokens) ? b.tokens : b.token !== undefined ? [b.token] : null;
      if(!L || !L.length || L.length > SHARE_MAX) return json(env, 400, {err: 'bad-body'});
      let jwks; try{ jwks = await jwksGet(false, now); }catch(e){ return json(env, 502, {err: 'sso-unreachable'}); }
      const vs = [];
      for(const t of L){
        let v = await eveCheck(t, jwks, env.CLIENT_ID, now);
        if(v.err === 'unknown-key'){ try{ jwks = await jwksGet(true, now); v = await eveCheck(t, jwks, env.CLIENT_ID, now); }catch(e){ return json(env, 502, {err: 'sso-unreachable'}); } }
        vs.push(v);
      }
      if(vs[0].err) return json(env, 401, {err: vs[0].err});
      const good = [], bad = [], seen = new Set();
      vs.forEach((v, i) => { if(v.err) bad.push(i); else if(!seen.has(v.char)){ seen.add(v.char); good.push(v); } });
      const aff = await affiliation(good.map(v => v.char));   // one call; ESI down: character entries only (fail closed)
      const own = good.map(v => { const af = (aff && aff.get(v.char)) || {corp: 0, alliance: 0}; return {char: v.char, name: v.name, corp: af.corp, alliance: af.alliance}; });
      const f = own[0], body = {char: f.char, name: f.name, corp: f.corp, alliance: f.alliance, own, exp: now + TICKET_MS, jti: jti()}, cr = creators(env), ad = admins(env);
      return json(env, 200, {ticket: await ticketMake(env.TICKET_SECRET, body), char: f.char, name: f.name, corp: f.corp, alliance: f.alliance, exp: body.exp, own: own.map(o => o.char), bad, creator: own.some(o => cr.has(o.char)), admin: own.some(o => ad.has(o.char))});
    }
    const tk = await ticketRead(env.TICKET_SECRET, b.ticket, now);
    if(!tk) return json(env, 401, {err: 'bad-ticket'});
    if(path === '/maps'){
      const by = ownOf(tk).find(o => creators(env).has(o.char));   // 107 (P5): any proven character in CREATORS; it becomes the map's Admin
      if(!by) return json(env, 403, {err: 'not-a-creator'});
      const name = mapName(b.name); if(!name) return json(env, 400, {err: 'bad-name'});
      // 096 (D16-D19): the caps, the same for everyone; `char` says which character is full. A guard, not a lock: two at the same instant may both pass
      const caps = capsOf(env), c = await innerJson(dirStub(env), '/count', {char: by.char});
      if(c.status !== 200 || !c.body) return json(env, 500, {err: 'directory'});
      if(c.body.mine >= caps.perChar) return json(env, 403, {err: 'map-cap', max: caps.perChar, char: by.char});
      if(c.body.all >= caps.all) return json(env, 403, {err: 'server-full', max: caps.all});
      const id = env.MAPS.newUniqueId(), r = await innerJson(env.MAPS.get(id), '/create', {name, char: by.char});
      return r.status === 200 ? json(env, 200, {id: id.toString()}) : json(env, 500, {err: 'create-failed'});
    }
    if(path === '/admin'){   // 096: counts only, nothing about who; the ticket is read, not used up. 7 or 30 days, nothing else
      const ad = admins(env);
      if(!ownOf(tk).some(o => ad.has(o.char))) return json(env, 403, {err: 'not-an-admin'});
      const [r, u] = await Promise.all([innerJson(dirStub(env), '/stats', {}), usageRead(env, now, b.days === DAYS_MAX ? DAYS_MAX : DAYS_DEFAULT, (x, i) => fetch(x, i))]);
      return json(env, 200, {now: r.status === 200 && r.body ? {...r.body, mapsMax: capsOf(env).all} : null, usage: u});
    }
    if(path === '/maps/mine'){
      const r = await innerJson(dirStub(env), '/mine', {own: ownOf(tk)});   // 107: the maps any proven character is let into
      return json(env, r.status === 200 ? 200 : 500, r.status === 200 ? r.body : {err: 'directory'});
    }
    m = /^\/maps\/([0-9a-f]{64})\/delete$/.exec(path);
    if(m){
      const stub = mapStub(env, m[1]); if(!stub) return json(env, 404, {err: 'no-such-map'});
      const r = await innerJson(stub, '/delete', {tk});
      return json(env, r.status, r.body || {err: 'delete-failed'});
    }
    return json(env, 404, {err: 'not-found'});
  },
};

function sqlOf(s){   // ctx.storage.sql as the {exec, all, run} the core uses
  return {exec: (q) => { s.exec(q).toArray(); }, all: (q, ...p) => s.exec(q, ...p).toArray(), run: (q, ...p) => { s.exec(q, ...p).toArray(); }};
}
function send(ws, o){ try{ ws.send(JSON.stringify(o)); }catch(e){ } }
function shut(ws, code, why){ try{ ws.close(code, why); }catch(e){ } }

// One map: its chain, list and log in its own SQLite storage; sockets with hibernation (each socket's state in its attachment)
export class MapRoom {
  constructor(ctx, env){
    this.ctx = ctx; this.env = env; this.room = new Room(sqlOf(ctx.storage.sql));
    for(const ws of ctx.getWebSockets()){ let a = null; try{ a = ws.deserializeAttachment(); }catch(e){ a = null; } this.room.adopt(ws, a); }
    this.liveSent = null;   // 096: the counts last told to the Directory (memory only: after a sleep the next change tells it again)
    this.hereAt = null; this.herePend = false;   // 107: when pilots here last went out, and whether a send waits (memory only: lost in a sleep)
  }
  // 107 (H4): pilots here go to everyone at once when the last send was HERE_FLUSH_MS ago or more, else on the alarm at last send + 5 s
  hereSend(now){ this.herePend = false; this.hereAt = now; this.toAll({t: 'here', here: this.room.here()}); }
  async hereSoon(){
    const now = Date.now();
    if(this.hereAt === null || now - this.hereAt >= HERE_FLUSH_MS){ this.hereSend(now); return; }
    this.herePend = true; await this.alarmSet();
  }
  // one alarm, two jobs: a waiting pilots-here send and the hourly re-check (its time kept in storage, room.rk, so a sleep can't lose it). LESSON #197
  async alarmSet(){
    if(!this.room.socks.size) return;
    const want = Math.min(this.room.rk || Infinity, this.herePend ? this.hereAt + HERE_FLUSH_MS : Infinity);
    if(want === Infinity) return;
    if(await this.ctx.storage.getAlarm() !== want) await this.ctx.storage.setAlarm(want);
  }
  save(ws){ try{ ws.serializeAttachment(this.room.state(ws)); }catch(e){ } }
  // 095 (D14): each socket gets the message in its own wire version (forVer), written once per version in use
  toAll(o){ const by = new Map(); for(const [ws, s] of this.room.socks){ const v = s.ver || PROTO; if(!by.has(v)) by.set(v, JSON.stringify(forVer(v, o))); try{ ws.send(by.get(v)); }catch(e){ } } }
  toMgr(o){ for(const [ws, s] of this.room.socks) if(s.role === 'admin' || s.role === 'manager') send(ws, o); }
  toMe(ws, o){ const s = this.room.socks.get(ws); send(ws, forVer(s && s.ver || PROTO, o)); }
  async dirPut(){ await dirStub(this.env).fetch(inner('/put', {map: this.ctx.id.toString(), name: this.room.meta.name, acl: this.room.acl})); }
  // 096 (D7): tells the Directory this map's counts when they changed, and once an hour while anyone's on (`hourly`), so the row doesn't go
  // stale. Never from the alarm's pilots-here turns, which come as often as every 5 s. The Directory failing never stops the map
  async live(hourly){
    const socks = this.room.socks.size, pilots = this.room.chars().length, n = socks + '/' + pilots;
    if(!hourly && n === this.liveSent) return;
    this.liveSent = n;
    try{ await dirStub(this.env).fetch(inner('/live', {map: this.ctx.id.toString(), socks, pilots})); }catch(e){ this.liveSent = null; }
  }
  // what a recheck found: closed sockets told why, changed roles told, the rest's attachments kept; who's on and pilots here again if anyone left
  async applyRecheck(out){
    let left = false;
    for(const [ws, what, v] of out){
      if(what === 'close'){ send(ws, {t: 'err', e: v}); shut(ws, CLOSE_GONE, v); left = true; }
      else if(what === 'role'){ send(ws, {t: 'role', role: v}); this.save(ws); }
      else if(what === 'shown'){ this.save(ws); left = true; }   // 107 (P4): a character left this socket's shown set: kept through a sleep
      else this.save(ws);
    }
    if(left){ this.toAll({t: 'who', who: this.room.who()}); await this.hereSoon(); }
  }
  async fetch(req){
    const now = Date.now();
    if((req.headers.get('Upgrade') || '').toLowerCase() === 'websocket'){
      let tk = null; try{ tk = JSON.parse(req.headers.get('tv-tk')); }catch(e){ tk = null; }
      const [client, server] = R.pair();
      const j = tk ? this.room.join(server, tk, now) : {err: 'bad-ticket'};
      if(j.err){   // refused: the socket opens only to say why, then closes (the page can show the reason)
        server.accept(); send(server, {t: 'err', e: j.err}); shut(server, CLOSE_GONE, j.err);
        return R.upgraded(client);
      }
      this.ctx.acceptWebSocket(server); this.save(server);
      if(!this.room.rk || this.room.rk <= now) this.room.rkSet(now + RECHECK_MS);
      await this.alarmSet();
      return R.upgraded(client);
    }
    let b = null; try{ b = await req.json(); }catch(e){ b = null; }
    const path = new URL(req.url).pathname, out = (status, o) => new Response(JSON.stringify(o), {status, headers: {'Content-Type': 'application/json'}});
    if(path === '/create'){
      if(!b || !mapName(b.name) || !Number.isInteger(b.char)) return out(400, {err: 'bad-body'});
      if(!this.room.create(mapName(b.name), b.char, now)) return out(409, {err: 'exists'});
      await this.dirPut();
      return out(200, {ok: true});
    }
    if(path === '/delete'){
      const tk = b && b.tk;
      if(!tk || !this.room.made()) return out(404, {err: 'no-such-map'});
      if(!this.room.spend(tk, now)) return out(403, {err: 'ticket-used'});
      if(!ownOf(tk).some(o => roleOf(this.room.acl, o) === 'admin')) return out(403, {err: 'admin-only'});   // 107 (P5): any proven character
      for(const ws of this.room.socks.keys()){ send(ws, {t: 'err', e: 'deleted'}); shut(ws, CLOSE_DELETED, 'deleted'); }
      await this.ctx.storage.deleteAll();   // the map, its list, its log and its alarm
      try{ await this.ctx.storage.deleteAlarm(); }catch(e){ }
      this.room = new Room(sqlOf(this.ctx.storage.sql));
      await dirStub(this.env).fetch(inner('/drop', {map: this.ctx.id.toString()}));
      return out(200, {ok: true});
    }
    return out(404, {err: 'not-found'});
  }
  async webSocketMessage(ws, message){
    if(typeof message !== 'string'){ send(ws, {t: 'err', e: 'bad-json'}); return; }
    const r = this.room.msg(ws, message, Date.now());
    if(r.me) this.toMe(ws, r.me);
    if(r.gone){ this.room.leave(ws); shut(ws, CLOSE_GONE, r.gone); await this.live(); return; }   // 107: a hello that shows nobody: refused with why (H5)
    if(r.save) this.save(ws);
    if(r.recheck) await this.applyRecheck(this.room.recheck(null));
    if(r.all) this.toAll(r.all);
    if(r.mgr) this.toMgr(r.mgr);
    if(r.here) await this.hereSoon();
    if(r.dir) await this.dirPut();
    if(r.recheck || (r.me && (r.me.t === 'snap' || r.me.t === 'catchup'))) await this.live();   // 096: a hello says which characters it shows; a list change may have closed some
    if(r.close){ const l = this.room.leave(ws); shut(ws, CLOSE_BAD, r.me && r.me.e || 'closed'); this.toAll({t: 'who', who: this.room.who()}); if(l && l.here) await this.hereSoon(); await this.live(); }
  }
  async webSocketClose(ws){
    const l = this.room.leave(ws);
    shut(ws, 1000, 'closed');
    if(l){ this.toAll(l.all); if(l.here) await this.hereSoon(); await this.live(); }   // 107: who at once, the leaver's pilots in the next send (H4)
  }
  async webSocketError(ws){ return this.webSocketClose(ws); }
  // the alarm (107: two jobs): a waiting pilots-here send (after a sleep the object can't know, so it sends once), and the hourly re-check
  // while sockets are open, when due: fresh corporations and alliances from ESI, every shown character's role again
  async alarm(){
    if(!this.room.socks.size) return;   // nobody connected: no alarm until the next join
    const now = Date.now();
    if(this.herePend || this.hereAt === null) this.hereSend(now);
    if(!this.room.rk || this.room.rk <= now + 1000){
      const aff = await affiliation(this.room.chars());
      if(aff) await this.applyRecheck(this.room.recheck(aff));
      this.room.rkSet(Date.now() + RECHECK_MS);
      await this.live(true);
    }
    await this.alarmSet();
  }
}

// Your maps: which maps each character, corporation and alliance is listed on (one object for the whole server)
export class Directory {
  constructor(ctx, env){ this.ctx = ctx; this.env = env; this.sql = sqlOf(ctx.storage.sql); dirInit(this.sql); }
  async fetch(req){
    let b = null; try{ b = await req.json(); }catch(e){ b = null; }
    const path = new URL(req.url).pathname, out = (status, o) => new Response(JSON.stringify(o), {status, headers: {'Content-Type': 'application/json'}});
    if(!b) return out(400, {err: 'bad-body'});
    if(path === '/put') return out(dirPut(this.sql, b.map, b.name, b.acl) ? 200 : 400, {ok: true});
    if(path === '/drop') return out(200, {ok: dirDrop(this.sql, b.map)});
    if(path === '/mine') return out(200, dirMine(this.sql, b));
    if(path === '/live') return out(dirLive(this.sql, b.map, b.socks, b.pilots, Date.now()) ? 200 : 400, {ok: true});
    if(path === '/stats') return out(200, dirStats(this.sql, Date.now()));
    if(path === '/count') return out(200, dirCount(this.sql, b.char));
    return out(404, {err: 'not-found'});
  }
}
