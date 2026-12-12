// Threat Vector's shared wormhole maps server (build queue 089, delivery 1a; Project doc roadmap/shared-maps-1a-plan.md). A Cloudflare Worker:
// the routes, CORS for this environment's own origin only, the ticket; a MapRoom Durable Object per map (a thin shell around core/room.mjs)
// and one Directory (core/directory.mjs). No Cloudflare imports, so Node's tests load this file with a fake env (test/worker.test.mjs).
// Nothing here logs: no token, ticket, name or id ever reaches a log line (the plan's section 6).
import {eveCheck, ticketMake, ticketRead, jti, TICKET_MS} from './core/auth.mjs';
import {Room} from './core/room.mjs';
import {roleOf} from './core/acl.mjs';
import {mapName, forVer, PROTO} from './core/rules.mjs';
import {dirInit, dirPut, dirDrop, dirMine, MAP_ID_RX} from './core/directory.mjs';

export const SSO_HOST = 'https://login.eveonline.com';
export const SSO_META = SSO_HOST + '/.well-known/oauth-authorization-server';
export const AFF_URL = 'https://esi.evetech.net/latest/characters/affiliation/?datasource=tranquility';   // the page's own (index.html ~24601)
export const ESI_UA = 'Threat Vector (https://threatvector.space; threatvectorapp@gmail.com)', ESI_COMPAT = '2025-08-26';   // the page's ESI_UA / ESI_COMPAT
export const BODY_MAX = 10000, RECHECK_MS = 3600e3, KEYS_MS = 3600e3, AFF_MAX = 1000;
const CLOSE_GONE = 4003, CLOSE_DELETED = 4004, CLOSE_BAD = 4000;
// the two things Node can't make (a WebSocket pair, a 101 answer): swapped for fakes in the tests
export const R = {
  pair(){ const p = new WebSocketPair(); return [p[0], p[1]]; },
  upgraded(client){ return new Response(null, {status: 101, webSocket: client, headers: {'Sec-WebSocket-Protocol': 'tv1'}}); },
};
function corsHeaders(env){ return {'Access-Control-Allow-Origin': env.ORIGIN, 'Vary': 'Origin'}; }
function json(env, status, o){ return new Response(JSON.stringify(o), {status, headers: {...corsHeaders(env), 'Content-Type': 'application/json', 'Cache-Control': 'no-store'}}); }
async function bodyOf(req){
  const t = await req.text(); if(t.length > BODY_MAX) return null;
  try{ const o = JSON.parse(t); return o && typeof o === 'object' && !Array.isArray(o) ? o : null; }catch(e){ return null; }
}
export function creators(env){ return new Set(String(env.CREATORS || '').split(/[\s,]+/).map(Number).filter(n => Number.isInteger(n) && n > 0)); }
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
// ESI's public affiliation lookup: Map char -> {corp, alliance}, or null when ESI doesn't answer (the caller fails closed)
export async function affiliation(chars){
  const ids = [...new Set(chars)].filter(n => Number.isInteger(n) && n > 0).slice(0, AFF_MAX); if(!ids.length) return new Map();
  try{
    const r = await fetch(AFF_URL, {method: 'POST', headers: {'Content-Type': 'application/json', 'User-Agent': ESI_UA, 'X-Compatibility-Date': ESI_COMPAT}, body: JSON.stringify(ids)});
    if(!r.ok) return null;
    const a = await r.json(); if(!Array.isArray(a)) return null;
    const out = new Map();
    for(const x of a) if(x && Number.isInteger(x.character_id)) out.set(x.character_id, {corp: Number.isInteger(x.corporation_id) ? x.corporation_id : 0, alliance: Number.isInteger(x.alliance_id) ? x.alliance_id : 0});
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
    const b = await bodyOf(req); if(!b) return json(env, 400, {err: 'bad-body'});
    if(path === '/auth'){
      let jwks; try{ jwks = await jwksGet(false, now); }catch(e){ return json(env, 502, {err: 'sso-unreachable'}); }
      let v = await eveCheck(b.token, jwks, env.CLIENT_ID, now);
      if(v.err === 'unknown-key'){ try{ jwks = await jwksGet(true, now); v = await eveCheck(b.token, jwks, env.CLIENT_ID, now); }catch(e){ return json(env, 502, {err: 'sso-unreachable'}); } }
      if(v.err) return json(env, 401, {err: v.err});
      const aff = await affiliation([v.char]), af = (aff && aff.get(v.char)) || {corp: 0, alliance: 0};   // ESI down: character entries only (fail closed)
      const body = {char: v.char, name: v.name, corp: af.corp, alliance: af.alliance, exp: now + TICKET_MS, jti: jti()};
      return json(env, 200, {ticket: await ticketMake(env.TICKET_SECRET, body), char: body.char, name: body.name, corp: body.corp, alliance: body.alliance, exp: body.exp, creator: creators(env).has(v.char)});
    }
    const tk = await ticketRead(env.TICKET_SECRET, b.ticket, now);
    if(!tk) return json(env, 401, {err: 'bad-ticket'});
    if(path === '/maps'){
      if(!creators(env).has(tk.char)) return json(env, 403, {err: 'not-a-creator'});
      const name = mapName(b.name); if(!name) return json(env, 400, {err: 'bad-name'});
      const id = env.MAPS.newUniqueId(), r = await innerJson(env.MAPS.get(id), '/create', {name, char: tk.char});
      return r.status === 200 ? json(env, 200, {id: id.toString()}) : json(env, 500, {err: 'create-failed'});
    }
    if(path === '/maps/mine'){
      const r = await innerJson(dirStub(env), '/mine', {char: tk.char, corp: tk.corp, alliance: tk.alliance});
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
  }
  save(ws){ try{ ws.serializeAttachment(this.room.state(ws)); }catch(e){ } }
  // 095 (D14): each socket gets the message in its own wire version (forVer), written once per version in use
  toAll(o){ const by = new Map(); for(const [ws, s] of this.room.socks){ const v = s.ver || PROTO; if(!by.has(v)) by.set(v, JSON.stringify(forVer(v, o))); try{ ws.send(by.get(v)); }catch(e){ } } }
  toMgr(o){ for(const [ws, s] of this.room.socks) if(s.role === 'admin' || s.role === 'manager') send(ws, o); }
  toMe(ws, o){ const s = this.room.socks.get(ws); send(ws, forVer(s && s.ver || PROTO, o)); }
  async dirPut(){ await dirStub(this.env).fetch(inner('/put', {map: this.ctx.id.toString(), name: this.room.meta.name, acl: this.room.acl})); }
  // what a recheck found: closed sockets told why, changed roles told, the rest's attachments kept; who's on and pilots here again if anyone left
  applyRecheck(out){
    let left = false;
    for(const [ws, what, v] of out){
      if(what === 'close'){ send(ws, {t: 'err', e: v}); shut(ws, CLOSE_GONE, v); left = true; }
      else if(what === 'role'){ send(ws, {t: 'role', role: v}); this.save(ws); }
      else this.save(ws);
    }
    if(left){ this.toAll({t: 'who', who: this.room.who()}); this.toAll({t: 'here', here: this.room.here()}); }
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
      if(await this.ctx.storage.getAlarm() === null) await this.ctx.storage.setAlarm(now + RECHECK_MS);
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
      if(roleOf(this.room.acl, tk) !== 'admin') return out(403, {err: 'admin-only'});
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
    if(r.save) this.save(ws);
    if(r.recheck) this.applyRecheck(this.room.recheck(null));
    if(r.all) this.toAll(r.all);
    if(r.mgr) this.toMgr(r.mgr);
    if(r.dir) await this.dirPut();
    if(r.close){ this.room.leave(ws); shut(ws, CLOSE_BAD, r.me && r.me.e || 'closed'); this.toAll({t: 'who', who: this.room.who()}); }
  }
  async webSocketClose(ws){
    const l = this.room.leave(ws);
    shut(ws, 1000, 'closed');
    if(l){ this.toAll(l.all); this.toAll(l.here); }
  }
  async webSocketError(ws){ return this.webSocketClose(ws); }
  // the hourly re-check while sockets are open: fresh corporations and alliances from ESI, every socket's role again
  async alarm(){
    if(!this.room.socks.size) return;   // nobody connected: no alarm until the next join
    const aff = await affiliation(this.room.chars());
    if(aff) this.applyRecheck(this.room.recheck(aff));
    if(this.room.socks.size) await this.ctx.storage.setAlarm(Date.now() + RECHECK_MS);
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
    return out(404, {err: 'not-found'});
  }
}
