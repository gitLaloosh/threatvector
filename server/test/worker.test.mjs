// The Worker's checks (build queue 089, plan section 9 case 9 and the flows the hand test repeats): worker.mjs with a fake env, fake Durable
// Object namespaces on node:sqlite, fake WebSockets and a stand-in for CCP's login and ESI. Never a live call.
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync, readdirSync} from 'node:fs';
import worker, {MapRoom, Directory, R, keysReset} from '../worker.mjs';
import {ticketMake} from '../core/auth.mjs';
import {J1, J2, CLIENT, ORIGIN, keyset, claims as claimsAt, token, FakeWS, FakeNS, fakeNet} from './helpers.mjs';
const claims = (char, extra = {}) => claimsAt(char, {exp: Math.floor(Date.now() / 1000) + 900, ...extra});   // the Worker reads the real clock

R.pair = () => { const c = new FakeWS(), s = new FakeWS(); return [c, s]; };
R.upgraded = (client) => ({status: 101, webSocket: client, server: R.lastServer});
const pair0 = R.pair; R.pair = () => { const p = pair0(); R.lastServer = p[1]; return p; };

async function world(over = {}){
  keysReset();
  const K = await keyset(), net = {aff: new Map([[9001, [98000099, 0]], [9002, [98000001, 99000001]], [9003, [98000002, 0]]])};
  const env = {ORIGIN, CLIENT_ID: CLIENT, TICKET_SECRET: 'test-secret-' + Math.random(), CREATORS: '9001, 9005', ...over};
  env.MAPS = new FakeNS(MapRoom, env); env.DIRECTORY = new FakeNS(Directory, env);
  globalThis.fetch = fakeNet(K, net);
  const call = (path, body, {origin = ORIGIN, method = 'POST'} = {}) => worker.fetch(new Request('https://maps.example.dev' + path, {method, headers: origin ? {Origin: origin} : {}, body: method === 'POST' ? JSON.stringify(body) : undefined}), env);
  const auth = async (char) => (await call('/auth', {token: await token(K, claims(char))})).json();
  const sock = async (id, ticket, {proto} = {}) => {
    const r = await worker.fetch(new Request(`https://maps.example.dev/maps/${id}/ws`, {headers: {Origin: ORIGIN, Upgrade: 'websocket', 'Sec-WebSocket-Protocol': proto || 'tv1, tk.' + ticket}}), env);
    return r.status === 101 ? r.server : r;
  };
  const room = (id) => env.MAPS.objs.get(id).obj;
  const say = async (id, ws, m) => { await room(id).webSocketMessage(ws, JSON.stringify(m)); return ws.sent[ws.sent.length - 1]; };
  return {K, net, env, call, auth, sock, room, say};
}

test('9. another Origin, or none, is refused with 403 before anything runs; OPTIONS answers for the own origin', async () => {
  const W = await world();
  for(const origin of ['https://evil.example.com', null]){
    const r = await W.call('/auth', {token: 'x'}, {origin});
    assert.equal(r.status, 403); assert.equal(r.headers.get('Access-Control-Allow-Origin'), null);
  }
  assert.equal(W.net.calls || 0, 0, 'nothing asked of CCP or ESI');
  const o = await W.call('/auth', null, {method: 'OPTIONS'});
  assert.equal(o.status, 204); assert.equal(o.headers.get('Access-Control-Allow-Origin'), ORIGIN);
});

test('9. /auth: a checked token gives a ticket with corporation and alliance; ESI down gives corp 0; bad tokens refused', async () => {
  const W = await world();
  const a = await W.auth(9002);
  assert.equal(a.char, 9002); assert.equal(a.corp, 98000001); assert.equal(a.alliance, 99000001); assert.equal(a.creator, false); assert.match(a.ticket, /^[\w-]+\.[\w-]+$/);
  assert.equal(W.net.ua, 'Threat Vector (https://threatvector.space; threatvectorapp@gmail.com)', 'ESI is told who asks');
  assert.equal((await W.auth(9001)).creator, true);
  W.net.esiDown = true;
  const d = await W.auth(9002); assert.equal(d.corp, 0); assert.equal(d.alliance, 0); assert.ok(d.ticket, 'ESI down: a ticket for character entries only');
  W.net.esiDown = false;
  const es = await (await W.call('/auth', {token: await token(W.K, claims(9002), {alg: 'ES256'})})).json(); assert.equal(es.char, 9002, 'ES256 accepted');
  const live = await W.call('/auth', {token: await token(W.K, claims(9002, {aud: ['live-client', 'EVE Online']}))});
  assert.equal(live.status, 401); assert.equal((await live.json()).err, 'bad-audience');
  assert.equal((await W.call('/auth', {token: 'nonsense'})).status, 401);
  assert.equal((await W.call('/auth', 'x'.repeat(20000))).status, 400, 'an oversized body');
});

test('9. /auth reads CCP\'s keys again once when a token names a key the copy lacks', async () => {
  const W = await world();
  await W.auth(9001); assert.equal(W.net.jwksReads, 1);
  await W.auth(9002); assert.equal(W.net.jwksReads, 1, 'kept');
  const K2 = await keyset(); W.net.jwks = {keys: [...W.K.jwks.keys, {...K2.jwks.keys[0], kid: 'JWT-Signature-Key-2'}]};
  const r = await (await W.call('/auth', {token: await token(K2, claims(9003), {kid: 'JWT-Signature-Key-2'})})).json();
  assert.equal(r.char, 9003); assert.equal(W.net.jwksReads, 2);
});

test('9. /maps: refused for a character not in CREATORS; a creator gets an id; tickets are checked', async () => {
  const W = await world();
  const t2 = (await W.auth(9002)).ticket, t1 = (await W.auth(9001)).ticket;
  const no = await W.call('/maps', {ticket: t2, name: 'Test'}); assert.equal(no.status, 403); assert.equal((await no.json()).err, 'not-a-creator');
  assert.equal((await W.call('/maps', {ticket: t1, name: ''})).status, 400);
  assert.equal((await W.call('/maps', {ticket: t1.slice(0, -2) + 'xx', name: 'Test'})).status, 401, 'a forged ticket');
  const old = await ticketMake(W.env.TICKET_SECRET, {char: 9001, name: 'Mk Pilot 9001', corp: 0, alliance: 0, exp: Date.now() - 1, jti: 'z'});
  assert.equal((await W.call('/maps', {ticket: old, name: 'Test'})).status, 401, 'an expired ticket');
  const ok = await (await W.call('/maps', {ticket: t1, name: 'Test'})).json(); assert.match(ok.id, /^[0-9a-f]{64}$/);
  assert.equal((await W.call('/maps', {ticket: t1, name: 'Second'})).status, 200, 'a ticket may make more than one call within its life (single use only for sockets and delete)');
  assert.deepEqual((await (await W.call('/maps/mine', {ticket: t1})).json()).map(x => x.name).sort(), ['Second', 'Test']);
});

test('9. a WebSocket without a good ticket is refused before the map\'s object is asked', async () => {
  const W = await world();
  const id = (await (await W.call('/maps', {ticket: (await W.auth(9001)).ticket, name: 'Test'})).json()).id;
  const before = W.env.MAPS.gets;
  assert.equal((await W.sock(id, 'bad.ticket')).status, 401);
  assert.equal((await W.sock(id, null, {proto: 'tv1'})).status, 400);
  assert.equal((await W.sock(id, null, {proto: 'tk.' + (await W.auth(9001)).ticket})).status, 400, 'tv1 must be offered');
  assert.equal(W.env.MAPS.gets, before, 'the map\'s object was never asked');
  assert.equal((await W.sock('f'.repeat(64), (await W.auth(9001)).ticket)).status, 404, 'an id the namespace never made');
});

test('flows: join by role, refusals say why, ops reach everyone, a sleep keeps sockets and spent tickets, list changes reach the directory', async () => {
  const W = await world();
  const id = (await (await W.call('/maps', {ticket: (await W.auth(9001)).ticket, name: 'Test'})).json()).id;
  const ta = (await W.auth(9001)).ticket, a = await W.sock(id, ta);
  assert.equal(a.accepted, true);
  await W.say(id, a, {t: 'hello', v: 1}); assert.equal(a.last('snap').role, 'admin');
  const again = await W.sock(id, ta); assert.deepEqual(again.closed, [4003, 'ticket-used'], 'a ticket opens one socket');
  const m = await W.sock(id, (await W.auth(9002)).ticket); assert.deepEqual(m.last('err'), {t: 'err', e: 'not-on-list'}); assert.equal(m.closed[0], 4003);
  await W.say(id, a, {t: 'acl', kind: 'alliance', id: 99000001, role: 'member'});
  assert.equal(a.last('acl').acl.length, 2, 'Admins get the new list');
  const m2 = await W.sock(id, (await W.auth(9002)).ticket); assert.equal(m2.closed, null);
  await W.say(id, m2, {t: 'hello', v: 1}); assert.equal(m2.last('snap').role, 'member');
  await W.say(id, m2, {t: 'ops', id: 1, ops: [{op: 'sys+', id: J1}, {op: 'sys+', id: J2}, {op: 'link+', a: J1, b: J2, f: {mass: 'reduced'}}]});
  assert.equal(a.last('ops').seq, 1, 'everyone gets the change');
  // hibernation: a new object on the same storage and sockets
  W.env.MAPS.wake(id);
  assert.equal((await W.say(id, m2, {t: 'ops', id: 2, ops: [{op: 'sys', id: J1, f: {st: 'home'}}]})).seq, 2, 'the member is still known after a sleep');
  assert.equal(W.room(id).room.state(m2).role, 'member');
  assert.deepEqual((await W.sock(id, ta)).closed, [4003, 'ticket-used'], 'a spent ticket stays spent after a sleep');
  const mine = await (await W.call('/maps/mine', {ticket: (await W.auth(9002)).ticket})).json();
  assert.deepEqual(mine.map(x => x.id), [id], 'the alliance entry lists the map');
  await W.say(id, a, {t: 'acl', kind: 'alliance', id: 99000001, role: null});
  assert.deepEqual(m2.closed, [4003, 'not-on-list'], 'removed from the list: closed with the reason');
  assert.deepEqual(await (await W.call('/maps/mine', {ticket: (await W.auth(9002)).ticket})).json(), [], 'and gone from mine');
  assert.deepEqual(a.last('who').who.map(x => x.id), [9001], 'who\'s on follows');
  await W.say(id, a, {t: 'acl', kind: 'char', id: 9003, role: 'blocked'});
  assert.deepEqual(await (await W.call('/maps/mine', {ticket: (await W.auth(9003)).ticket})).json(), [], 'a Blocked entry isn\'t listed');
});

test('flows: Viewers watch only; pilots here pass through the attachment, never storage', async () => {
  const W = await world();
  const id = (await (await W.call('/maps', {ticket: (await W.auth(9001)).ticket, name: 'Test'})).json()).id;
  const a = await W.sock(id, (await W.auth(9001)).ticket);
  await W.say(id, a, {t: 'acl', kind: 'char', id: 9003, role: 'viewer'});
  const v = await W.sock(id, (await W.auth(9003)).ticket);
  assert.equal((await W.say(id, v, {t: 'ops', id: 1, ops: [{op: 'sys+', id: J1}]})).e, 'viewer');
  assert.equal((await W.say(id, v, {t: 'ops', id: 1, ops: [{op: 'pos', id: J1, at: [1, 2]}]})).e, 'viewer');
  await W.say(id, a, {t: 'ops', id: 1, ops: [{op: 'sys+', id: J1}]});
  await W.say(id, a, {t: 'here', pilots: [{id: 9001, name: 'Mk Pilot 9001', sys: J1}]});
  assert.equal(v.last('here').here[0].sys, J1);
  assert.equal(a.att.here[0].id, 9001, 'kept in the socket\'s attachment');
  const db = W.env.MAPS.objs.get(id).ctx.db, dump = JSON.stringify(db.prepare('SELECT * FROM kv').all()) + JSON.stringify(db.prepare('SELECT * FROM log').all());
  assert.ok(!dump.includes('Mk Pilot 9001'), 'never in storage');
  W.env.MAPS.wake(id);
  assert.equal(W.room(id).room.here().length, 1, 'survives a sleep');
  await W.room(id).webSocketClose(a, 1000, '', true);
  assert.equal(v.last('here').here.length, 0, 'gone when the member leaves');
});

test('flows: pilots here carry on and at (092): checked, the newest per pilot, a tie to the one that knows on, never stored', async () => {
  const W = await world();
  const id = (await (await W.call('/maps', {ticket: (await W.auth(9001)).ticket, name: 'Test'})).json()).id;
  const a = await W.sock(id, (await W.auth(9001)).ticket);
  await W.say(id, a, {t: 'acl', kind: 'char', id: 9002, role: 'member'});
  const b = await W.sock(id, (await W.auth(9002)).ticket);
  const P = (x) => ({id: 7777, name: 'Mk Pilot 7777', sys: J1, ...x}), seen = () => W.room(id).room.here().find(x => x.id === 7777);
  let now = Date.now();
  await W.say(id, a, {t: 'here', pilots: [P({on: true, at: now - 1000})]});
  assert.deepEqual([b.last('here').here[0].on, b.last('here').here[0].at], [true, now - 1000], 'on and at reach everyone');
  await W.say(id, a, {t: 'here', pilots: [P({on: false})]});
  assert.equal(seen().on, false, 'a boolean on false is kept');
  const drop = async (x, what) => { await W.say(id, a, {t: 'here', pilots: [P(x)]}); const e = seen(); assert.ok(e && e.sys === J1, what + ': the pilot is kept'); return e; };
  assert.equal((await drop({on: 'yes'}, 'a string on')).on, undefined, 'a string on is dropped, not refused');
  assert.equal((await drop({on: 1}, 'a number on')).on, undefined, 'a number on is dropped');
  now = Date.now();
  assert.equal((await drop({at: now + 3 * 60e3}, 'at 3 minutes ahead')).at, undefined, 'an at more than 2 minutes ahead is dropped');
  const ahead = now + 60e3; assert.equal((await drop({at: ahead}, 'at 1 minute ahead')).at, ahead, 'an at up to 2 minutes ahead is kept (clock slack)');
  assert.equal((await drop({at: Date.now() - 2 * 3600e3}, 'at 2 hours ago')).at, undefined, 'an at older than an hour is dropped');
  assert.equal((await drop({at: Date.now() - 1000.5}, 'a fractional at')).at, undefined, 'a fractional at is dropped');
  assert.equal((await drop({at: String(Date.now())}, 'a string at')).at, undefined, 'a string at is dropped');
  // two sockets, one pilot (two devices tracking one character): the newest at wins whichever sent it last
  now = Date.now();
  await W.say(id, a, {t: 'here', pilots: [P({at: now - 1000, on: true, sys: J1})]});
  await W.say(id, b, {t: 'here', pilots: [P({at: now - 5000, sys: J2})]});
  assert.deepEqual([seen().sys, b.last('here').here.length], [J1, 1], 'the older at loses though it came last; one place per pilot');
  await W.say(id, b, {t: 'here', pilots: [P({sys: J2})]});
  assert.equal(seen().sys, J1, 'an entry without at loses to one with it');
  await W.say(id, b, {t: 'here', pilots: [P({at: now - 500, sys: J2})]});
  assert.equal(seen().sys, J2, 'the newer at wins');
  // the same at: the entry that knows on wins, in either order
  await W.say(id, a, {t: 'here', pilots: [P({at: now - 200, on: true, sys: J1})]});
  await W.say(id, b, {t: 'here', pilots: [P({at: now - 200, sys: J2})]});
  assert.deepEqual([seen().sys, seen().on], [J1, true], 'a tie goes to the entry with on (it came first)');
  await W.say(id, b, {t: 'here', pilots: [P({at: now - 200, on: true, sys: J2})]});
  assert.equal(seen().sys, J2, 'both know on: the later, as before 092');
  await W.say(id, b, {t: 'here', pilots: [P({at: now - 200, sys: J2})]});
  await W.say(id, a, {t: 'here', pilots: [P({at: now - 200, on: true, sys: J1})]});
  assert.equal(seen().sys, J1, 'a tie goes to the entry with on (it came last)');
  await W.say(id, b, {t: 'here', pilots: [P({at: now - 200, on: false, sys: J2})]});
  assert.equal(seen().sys, J2, 'both know on, the later wins');
  const db = W.env.MAPS.objs.get(id).ctx.db, dump = JSON.stringify(db.prepare('SELECT * FROM kv').all()) + JSON.stringify(db.prepare('SELECT * FROM log').all());
  assert.ok(!dump.includes('Mk Pilot 7777') && !dump.includes(String(now - 200)), 'on and at never in storage');
  W.env.MAPS.wake(id);
  assert.deepEqual([seen().sys, seen().at], [J2, now - 200], 'kept through a sleep, in the attachment');
});

test('flows: the hourly re-check closes a pilot who left the corporation; no alarm without sockets', async () => {
  const W = await world();
  const id = (await (await W.call('/maps', {ticket: (await W.auth(9001)).ticket, name: 'Test'})).json()).id;
  const a = await W.sock(id, (await W.auth(9001)).ticket);
  const st = W.env.MAPS.objs.get(id).ctx.storage;
  assert.ok(st.alarm > Date.now() + 3500e3, 'an alarm an hour on while sockets are open');
  await W.say(id, a, {t: 'acl', kind: 'corp', id: 98000001, role: 'member'});
  const m = await W.sock(id, (await W.auth(9002)).ticket); assert.equal(m.closed, null);
  W.net.aff.set(9002, [98000555, 0]);
  W.env.MAPS.wake(id); await W.room(id).alarm();
  assert.deepEqual(m.closed, [4003, 'not-on-list']); assert.equal(a.closed, null);
  assert.ok(st.alarm > Date.now(), 'set again while someone is connected');
  await W.room(id).webSocketClose(a, 1000, '', true); st.alarm = null;
  await W.room(id).alarm(); assert.equal(st.alarm, null, 'nobody connected: not set again');
});

test('flows: delete is for Admins; it closes every socket, empties the object and drops the map from the directory', async () => {
  const W = await world();
  const id = (await (await W.call('/maps', {ticket: (await W.auth(9001)).ticket, name: 'Test'})).json()).id;
  const a = await W.sock(id, (await W.auth(9001)).ticket);
  await W.say(id, a, {t: 'acl', kind: 'char', id: 9002, role: 'manager'});
  await W.say(id, a, {t: 'ops', id: 1, ops: [{op: 'sys+', id: J1}]});
  const no = await W.call(`/maps/${id}/delete`, {ticket: (await W.auth(9002)).ticket}); assert.equal(no.status, 403); assert.equal((await no.json()).err, 'admin-only');
  const t = (await W.auth(9001)).ticket;
  assert.equal((await W.call(`/maps/${id}/delete`, {ticket: t})).status, 200);
  assert.deepEqual(a.closed, [4004, 'deleted']);
  assert.deepEqual(await (await W.call('/maps/mine', {ticket: (await W.auth(9001)).ticket})).json(), []);
  const db = W.env.MAPS.objs.get(id).ctx.db; assert.equal(db.prepare("SELECT COUNT(*) AS n FROM kv").get().n, 0, 'nothing left');
  assert.deepEqual((await W.sock(id, (await W.auth(9001)).ticket)).closed, [4003, 'no-such-map']);
  assert.equal((await W.call(`/maps/${id}/delete`, {ticket: (await W.auth(9001)).ticket})).status, 404);
});

test('nothing in the server logs: no console calls in its source', () => {
  const dir = new URL('..', import.meta.url), files = ['worker.mjs', ...readdirSync(new URL('core/', dir)).map(f => 'core/' + f)];
  for(const f of files) assert.ok(!/\bconsole\s*\./.test(readFileSync(new URL(f, dir), 'utf8')), f);
});

test('flows (095, D14): each socket gets its own wire version; a proto-1 page never sees lt or a life value it doesn\'t know, also after a sleep', async () => {
  const W = await world();
  const id = (await (await W.call('/maps', {ticket: (await W.auth(9001)).ticket, name: 'Test'})).json()).id;
  const a = await W.sock(id, (await W.auth(9001)).ticket);
  await W.say(id, a, {t: 'acl', kind: 'alliance', id: 99000001, role: 'member'});
  const o = await W.sock(id, (await W.auth(9002)).ticket);
  await W.say(id, a, {t: 'hello', v: 2}); await W.say(id, o, {t: 'hello', v: 1});
  const at = Date.now() - 3600e3, k = `${J1}-${J2}`;
  await W.say(id, a, {t: 'ops', id: 1, ops: [{op: 'sys+', id: J1}, {op: 'sys+', id: J2}, {op: 'link+', a: J1, b: J2, f: {life: 'lt16h', lt: at, mass: 'reduced'}}]});
  assert.deepEqual(a.last('ops').ops[2].f, {life: 'lt16h', lt: at, mass: 'reduced'}, 'proto 2 as sent');
  assert.deepEqual(o.last('ops').ops[2].f, {life: 'lt1d', mass: 'reduced'}, 'proto 1: < 16 h read as < 24 h, no lt');
  await W.say(id, o, {t: 'hello', v: 1});
  assert.deepEqual(o.last('snap').map.links[k], {life: 'lt1d', mass: 'reduced'}, 'proto 1 snapshot');
  W.env.MAPS.wake(id);
  await W.say(id, a, {t: 'ops', id: 2, ops: [{op: 'link', a: J1, b: J2, f: {life: 'lt2d', lt: at}}]});
  assert.deepEqual(o.last('ops').ops[0].f, {life: ''}, 'after a sleep the socket keeps its version: < 48 h is "not set" for proto 1');
  assert.deepEqual(a.last('ops').ops[0].f, {life: 'lt2d', lt: at});
  await W.say(id, o, {t: 'ops', id: 3, ops: [{op: 'link', a: J1, b: J2, f: {life: 'eol'}}]});
  assert.deepEqual(a.last('ops').ops[0].f, {life: 'eol', lt: ''}, 'D16: an old tab\'s life clears lt for everyone');
});
