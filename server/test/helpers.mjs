// Test helpers (build queue 089): made-up characters and ids only ("Mk Pilot …", characters 9001+, corporations 98000001+), keys made per
// run, and stand-ins for what Cloudflare gives a Worker: SQLite storage (node:sqlite), WebSockets, Durable Object namespaces.
import {DatabaseSync} from 'node:sqlite';
export const NOW = 1765400000000, J1 = 31000005, J2 = 31000007, K1 = 30000142;
export const CLIENT = 'test-client', ORIGIN = 'http://localhost:8000';
// storage as the core wants it ({exec, all, run}) and as Cloudflare gives it (ctx.storage.sql.exec → a cursor with toArray())
export function coreSql(db = new DatabaseSync(':memory:')){ return {db, exec: (q) => db.exec(q), all: (q, ...p) => db.prepare(q).all(...p), run: (q, ...p) => db.prepare(q).run(...p)}; }
export function cfSql(db){ return {exec: (q, ...p) => { const st = db.prepare(q); const rows = /^\s*(SELECT|PRAGMA)/i.test(q) ? st.all(...p) : (st.run(...p), []); return {toArray: () => rows}; }}; }
const b64u = (o) => Buffer.from(typeof o === 'string' ? o : JSON.stringify(o)).toString('base64url');
// EVE-like keys and tokens: one RSA key (RS256) and one P-256 key (ES256), as CCP's JWKS publishes them
export async function keyset(){
  const rsa = await crypto.subtle.generateKey({name: 'RSASSA-PKCS1-v1_5', modulusLength: 2048, publicExponent: new Uint8Array([1, 0, 1]), hash: 'SHA-256'}, true, ['sign', 'verify']);
  const ec = await crypto.subtle.generateKey({name: 'ECDSA', namedCurve: 'P-256'}, true, ['sign', 'verify']);
  const jr = await crypto.subtle.exportKey('jwk', rsa.publicKey), je = await crypto.subtle.exportKey('jwk', ec.publicKey);
  return {rsa, ec, jwks: {keys: [{kid: 'JWT-Signature-Key', kty: 'RSA', alg: 'RS256', n: jr.n, e: jr.e}, {kid: 'JWT-Signature-Key-EC', kty: 'EC', crv: 'P-256', alg: 'ES256', x: je.x, y: je.y}]}};
}
export function claims(char, extra = {}){ return {iss: 'https://login.eveonline.com', aud: [CLIENT, 'EVE Online'], exp: Math.floor(NOW / 1000) + 900, sub: 'CHARACTER:EVE:' + char, name: 'Mk Pilot ' + char, ...extra}; }
export async function token(K, c, {alg = 'RS256', kid, key} = {}){   // key: which key really signs ('rsa' | 'ec'; by alg unless given)
  const h = b64u({alg, kid: kid || (alg === 'ES256' ? 'JWT-Signature-Key-EC' : 'JWT-Signature-Key'), typ: 'JWT'}), p = b64u(c), data = new TextEncoder().encode(h + '.' + p);
  const sig = (key || (alg === 'ES256' ? 'ec' : 'rsa')) === 'ec' ? await crypto.subtle.sign({name: 'ECDSA', hash: 'SHA-256'}, K.ec.privateKey, data) : await crypto.subtle.sign('RSASSA-PKCS1-v1_5', K.rsa.privateKey, data);
  return h + '.' + p + '.' + Buffer.from(sig).toString('base64url');
}
// a WebSocket end as the Worker sees it
export class FakeWS {
  constructor(){ this.sent = []; this.closed = null; this.att = null; this.accepted = false; }
  send(x){ if(this.closed) throw new Error('closed'); this.sent.push(JSON.parse(x)); }
  close(code, why){ this.closed = this.closed || [code, why]; }
  accept(){ this.accepted = true; }
  serializeAttachment(o){ const s = JSON.stringify(o); if(s.length > 16384) throw new Error('attachment too big'); this.att = JSON.parse(s); }
  deserializeAttachment(){ return this.att; }
  last(t){ for(let i = this.sent.length - 1; i >= 0; i--) if(!t || this.sent[i].t === t) return this.sent[i]; return null; }
}
// a Durable Object namespace: one instance per id, each with its own SQLite storage; wake() makes a fresh instance on the same storage and
// sockets (what Cloudflare does after hibernation)
export class FakeNS {
  constructor(Cls, env){ this.Cls = Cls; this.env = env; this.objs = new Map(); this.made = new Set(); this.gets = 0; }
  newUniqueId(){ const a = new Uint8Array(32); crypto.getRandomValues(a); const s = Buffer.from(a).toString('hex'); this.made.add(s); return {toString: () => s}; }
  idFromName(n){ const s = Buffer.from(n.padEnd(32, '.').slice(0, 32)).toString('hex'); this.made.add(s); return {toString: () => s}; }
  idFromString(s){ if(!this.made.has(s)) throw new TypeError('Invalid Durable Object ID'); return {toString: () => s}; }
  ctxOf(s){
    const db = new DatabaseSync(':memory:'), socks = new Set();
    const ctx = {id: {toString: () => s}, db, socks,
      storage: {sql: cfSql(db), alarm: null,
        async getAlarm(){ return this.alarm; }, async setAlarm(t){ this.alarm = t; }, async deleteAlarm(){ this.alarm = null; },
        async deleteAll(){ for(const r of db.prepare("SELECT name FROM sqlite_master WHERE type = 'table'").all()) db.exec(`DROP TABLE "${r.name}"`); this.alarm = null; }},
      acceptWebSocket(ws){ ws.accepted = true; socks.add(ws); },
      getWebSockets(){ return [...socks].filter(ws => !ws.closed); }};
    return ctx;
  }
  inst(s){ let o = this.objs.get(s); if(!o){ const ctx = this.ctxOf(s); o = {ctx, obj: new this.Cls(ctx, this.env)}; this.objs.set(s, o); } return o; }
  get(id){ this.gets++; const s = id.toString(); return {fetch: (req) => this.inst(s).obj.fetch(req)}; }
  wake(s){ const o = this.objs.get(s); o.obj = new this.Cls(o.ctx, this.env); return o.obj; }
}
// CCP's and ESI's answers for a test (fetch stand-in); aff: Map char -> [corp, alliance]; esiDown: no answer
export function fakeNet(K, state){
  return async (url, init) => {
    const u = String(url);
    state.calls = (state.calls || 0) + 1;
    if(u === 'https://login.eveonline.com/.well-known/oauth-authorization-server') return Response.json({jwks_uri: 'https://login.eveonline.com/oauth/jwks'});
    if(u === 'https://login.eveonline.com/oauth/jwks'){ state.jwksReads = (state.jwksReads || 0) + 1; return Response.json(state.jwks || K.jwks); }
    if(u.startsWith('https://esi.evetech.net/latest/characters/affiliation/')){
      state.ua = init && init.headers && init.headers['User-Agent'];
      if(state.esiDown) return new Response('', {status: 503});
      const ids = JSON.parse(init.body);
      return Response.json(ids.map(id => { const a = (state.aff && state.aff.get(id)) || [98000099, 0]; return {character_id: id, corporation_id: a[0], ...(a[1] ? {alliance_id: a[1]} : {})}; }));
    }
    throw new Error('unexpected fetch ' + u);
  };
}
