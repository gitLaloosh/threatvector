// The shared map server for shared_map_check.py (build queue 090): the real Worker (server/worker.mjs) with the stand-ins its own tests use
// (server/test/helpers.mjs: Durable Objects on node:sqlite, fake WebSockets, CCP's login and ESI answered with keys made for this run).
// Never a live call. One JSON object a line on stdin, one answer a line on stdout:
//   {c: 'token', char}                      -> {token}           an EVE-like access token for a made-up character (9001-9004)
//   {c: 'http', method, path, body, origin}  -> {status, headers, body}
//   {c: 'open', sid, path}                  -> {status, proto}   a socket from the page, with the ticket /auth gave last (Playwright's socket
//                                                                 routes don't show the subprotocols; the check reads them in the page)
//   {c: 'msg', sid, data} / {c: 'close', sid}
//   {c: 'state', id}                        -> {map, acl, seq}   the room's copy, for the check to compare with the page's
//   {c: 'env', set}                      -> {}                the Worker's settings (096: ADMINS, the caps, the Cloudflare token); null takes one out
//   {c: 'cf', by}                         -> {}                096: Cloudflare's analytics, made up: {dataset: rows | HTTP status}
//   {c: 'tick'}                             -> {}                nothing but the alarms below (the check sends it while it waits)
// Before every command, each room whose alarm is due gets it, cleared first, as Cloudflare runs a Durable Object's alarm (107: pilots
// here wait for the alarm when they came within 5 s of the last send).
// Every answer carries out: [{sid, msg} | {sid, close: [code, reason]}], what the server sent to the page's sockets since the last answer.
import {createInterface} from 'node:readline';
import worker, {MapRoom, Directory, R, keysReset} from '../../server/worker.mjs';
import {GQL_URL} from '../../server/core/usage.mjs';
import {keyset, claims, token, FakeWS, FakeNS, fakeNet} from '../../server/test/helpers.mjs';

const ORIGIN = 'http://localhost:8000', CLIENT = 'test-client';
keysReset();
const K = await keyset(), net = {aff: new Map([[9001, [98000099, 0]], [9002, [98000001, 99000001]], [9003, [98000002, 0]], [9004, [98000001, 99000001]]])};
const env = {ORIGIN, CLIENT_ID: CLIENT, TICKET_SECRET: 'check-secret-' + Math.random(), CREATORS: '9001'};
env.MAPS = new FakeNS(MapRoom, env); env.DIRECTORY = new FakeNS(Directory, env);
const eveNet = fakeNet(K, net); let cf = {};
globalThis.fetch = async (u, i) => {
  if(String(u) !== GQL_URL) return eveNet(u, i);
  const set = /rows: (\w+)\(/.exec(JSON.parse(i.body).query)[1], a = cf[set];
  return typeof a === 'number' ? new Response('', {status: a}) : Response.json({data: {viewer: {accounts: [{rows: a || []}]}}, errors: null});
};
let out = [];
const socks = new Map(), byWs = new Map();
R.pair = () => {
  const c = new FakeWS(), s = new FakeWS();
  s.send = (x) => { if(s.closed) throw new Error('closed'); const m = JSON.parse(x); if(byWs.has(s)) out.push({sid: byWs.get(s), msg: m}); else (s.sentBefore = s.sentBefore || []).push(m); };
  s.close = (code, why) => { if(s.closed) return; s.closed = [code, why]; out.push({sid: byWs.get(s), close: [code, why || '']}); };
  R.lastServer = s; return [c, s];
};
R.upgraded = (client) => ({status: 101, webSocket: client, server: R.lastServer});
let lastTicket = '';
const room = (id) => { const o = env.MAPS.objs.get(id); return o && o.obj; };

async function alarms(){
  for(const o of env.MAPS.objs.values()){ const st = o.ctx.storage, t = st.alarm; if(t !== null && t <= Date.now()){ st.alarm = null; await o.obj.alarm(); } }
}
async function run(q){
  await alarms();
  if(q.c === 'tick') return {};
  if(q.c === 'env'){ for(const [k, v] of Object.entries(q.set)) if(v === null) delete env[k]; else env[k] = v; return {}; }
  if(q.c === 'cf'){ cf = q.by; return {}; }
  if(q.c === 'token') return {token: await token(K, claims(q.char, {exp: Math.floor(Date.now() / 1000) + 900}))};
  if(q.c === 'http'){
    const h = {}; if(q.origin !== null) h.Origin = q.origin || ORIGIN; if(q.body) h['Content-Type'] = 'application/json';
    const r = await worker.fetch(new Request('https://maps.check' + q.path, {method: q.method, headers: h, body: q.method === 'POST' || q.method === 'PUT' ? q.body || '' : undefined}), env);
    const body = r.body ? await r.text() : '';
    if(q.path === '/auth' && r.status === 200) try{ lastTicket = JSON.parse(body).ticket || ''; }catch(e){ }
    return {status: r.status, headers: Object.fromEntries(r.headers.entries()), body};
  }
  if(q.c === 'open'){
    const proto = q.proto || 'tv1, tk.' + lastTicket;
    const r = await worker.fetch(new Request('https://maps.check' + q.path, {headers: {Origin: ORIGIN, Upgrade: 'websocket', 'Sec-WebSocket-Protocol': proto}}), env);
    if(r.status !== 101) return {status: r.status, proto};
    const ws = r.server, id = (q.path.match(/\/maps\/([0-9a-f]{64})\/ws/) || [])[1];
    byWs.set(ws, q.sid); socks.set(q.sid, {ws, id});
    for(const m of ws.sentBefore || []) out.push({sid: q.sid, msg: m});
    return {status: 101, proto};
  }
  if(q.c === 'msg'){ const s = socks.get(q.sid); if(s && !s.ws.closed) await room(s.id).webSocketMessage(s.ws, q.data); return {}; }
  if(q.c === 'close'){ const s = socks.get(q.sid); if(s && !s.ws.closed){ s.ws.closed = [1000, '']; await room(s.id).webSocketClose(s.ws, 1000, '', true); } return {}; }
  if(q.c === 'state'){ const o = room(q.id); return o ? {map: o.room.S, acl: o.room.acl, seq: o.room.S.seq} : {map: null}; }
  return {err: 'unknown command'};
}
const rl = createInterface({input: process.stdin});
for await (const line of rl){
  let a; try{ a = await run(JSON.parse(line)); }catch(e){ a = {err: String(e && e.stack || e)}; }
  for(let i = 0; i < 8; i++) await new Promise((r) => setImmediate(r));   // what the Worker sends after its own awaits (an ack after storage) goes with this answer
  a.out = out; out = [];
  process.stdout.write(JSON.stringify(a) + '\n');
}
