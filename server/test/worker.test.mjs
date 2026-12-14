// The Worker's checks (build queue 089, plan section 9 case 9 and the flows the hand test repeats): worker.mjs with a fake env, fake Durable
// Object namespaces on node:sqlite, fake WebSockets and a stand-in for CCP's login and ESI. Never a live call.
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync, readdirSync} from 'node:fs';
import {ticketMake} from '../core/auth.mjs';
import {J1, J2, ORIGIN, keyset, token} from './helpers.mjs';
import {world, claims} from './world.mjs';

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
  await W.say(id, a, {t: 'hello', v: 2}); assert.equal(a.last('snap').role, 'admin');
  const again = await W.sock(id, ta); assert.deepEqual(again.closed, [4003, 'ticket-used'], 'a ticket opens one socket');
  const m = await W.sock(id, (await W.auth(9002)).ticket); assert.deepEqual(m.last('err'), {t: 'err', e: 'not-on-list'}); assert.equal(m.closed[0], 4003);
  await W.say(id, a, {t: 'acl', kind: 'alliance', id: 99000001, role: 'member'});
  assert.equal(a.last('acl').acl.length, 2, 'Admins get the new list');
  const m2 = await W.sock(id, (await W.auth(9002)).ticket); assert.equal(m2.closed, null);
  await W.say(id, m2, {t: 'hello', v: 2}); assert.equal(m2.last('snap').role, 'member');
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
  await W.say(id, a, {t: 'acl', kind: 'char', id: 7777, role: 'member'});
  // 107: 7777 is proven on both sockets (two devices tracking one character) and shared by each hello; the merged list goes out on a timer
  const a7 = await W.sock(id, (await W.auths([9001, 7777])).ticket), b = await W.sock(id, (await W.auths([9002, 7777])).ticket);
  await W.say(id, a7, {t: 'hello', v: 3, share: [9001, 7777]}); await W.say(id, b, {t: 'hello', v: 3, share: [9002, 7777]});
  const P = (x) => ({id: 7777, name: 'Mk Pilot 7777', sys: J1, ...x}), seen = () => W.room(id).room.here().find(x => x.id === 7777);
  let now = Date.now();
  await W.say(id, a7, {t: 'here', pilots: [P({on: true, at: now - 1000})]});
  assert.deepEqual([b.last('here').here[0].on, b.last('here').here[0].at], [true, now - 1000], 'on and at reach everyone');
  await W.say(id, a7, {t: 'here', pilots: [P({on: false})]});
  assert.equal(seen().on, false, 'a boolean on false is kept');
  const drop = async (x, what) => { await W.say(id, a7, {t: 'here', pilots: [P(x)]}); const e = seen(); assert.ok(e && e.sys === J1, what + ': the pilot is kept'); return e; };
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
  await W.say(id, a7, {t: 'here', pilots: [P({at: now - 1000, on: true, sys: J1})]});
  await W.say(id, b, {t: 'here', pilots: [P({at: now - 5000, sys: J2})]});
  assert.deepEqual([seen().sys, W.room(id).room.here().filter(x => x.id === 7777).length], [J1, 1], 'the older at loses though it came last; one place per pilot');
  await W.say(id, b, {t: 'here', pilots: [P({sys: J2})]});
  assert.equal(seen().sys, J1, 'an entry without at loses to one with it');
  await W.say(id, b, {t: 'here', pilots: [P({at: now - 500, sys: J2})]});
  assert.equal(seen().sys, J2, 'the newer at wins');
  // the same at: the entry that knows on wins, in either order
  await W.say(id, a7, {t: 'here', pilots: [P({at: now - 200, on: true, sys: J1})]});
  await W.say(id, b, {t: 'here', pilots: [P({at: now - 200, sys: J2})]});
  assert.deepEqual([seen().sys, seen().on], [J1, true], 'a tie goes to the entry with on (it came first)');
  await W.say(id, b, {t: 'here', pilots: [P({at: now - 200, on: true, sys: J2})]});
  assert.equal(seen().sys, J2, 'both know on: the later, as before 092');
  await W.say(id, b, {t: 'here', pilots: [P({at: now - 200, sys: J2})]});
  await W.say(id, a7, {t: 'here', pilots: [P({at: now - 200, on: true, sys: J1})]});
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
  W.env.MAPS.wake(id); W.room(id).room.rk = Date.now() - 1; await W.room(id).alarm();   // 107: the re-check's time (rk) is due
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

test('flows (107, P3): each socket gets its own wire version: proto 2 without ship or you, also after a sleep; proto 1 refused', async () => {
  const W = await world();
  const id = (await (await W.call('/maps', {ticket: (await W.auth(9001)).ticket, name: 'Test'})).json()).id;
  const a = await W.sock(id, (await W.auths([9001])).ticket);
  await W.say(id, a, {t: 'acl', kind: 'alliance', id: 99000001, role: 'member'});
  const o = await W.sock(id, (await W.auth(9002)).ticket);
  await W.say(id, a, {t: 'hello', v: 3, share: [9001]}); await W.say(id, o, {t: 'hello', v: 2});
  assert.deepEqual(a.last('snap').you, [9001], 'proto 3 is told who it shows');
  assert.equal('you' in o.last('snap'), false, 'proto 2 never sees you');
  await W.say(id, a, {t: 'ops', id: 1, ops: [{op: 'sys+', id: J1}]});
  await W.say(id, a, {t: 'here', pilots: [{id: 9001, sys: J1, ship: 587, at: Date.now() - 1000}]});
  assert.equal(a.last('here').here[0].ship, 587, 'proto 3 gets the ship');
  assert.deepEqual(Object.keys(o.last('here').here[0]).sort(), ['at', 'id', 'name', 'sys'], 'proto 2: no ship');
  assert.equal(o.last('here').here[0].name, 'Mk Pilot 9001', 'the name is the proven one');
  W.env.MAPS.wake(id);
  await W.say(id, a, {t: 'here', pilots: [{id: 9001, sys: J1, ship: 588, at: Date.now()}]});
  assert.equal(a.last('here').here[0].ship, 588); assert.equal('ship' in o.last('here').here[0], false, 'after a sleep the socket keeps its version');
  const v1 = await W.sock(id, (await W.auth(9002)).ticket);
  await W.say(id, v1, {t: 'hello', v: 1});
  assert.equal(v1.last('err').e, 'old-version'); assert.equal(v1.closed[0], 4000);
});

// ---- Build queue 107 (delivery 4a; Project doc roadmap/characters-d4a-plan.md section 9, cases S1-S18): several characters per socket ----
import {affiliation, HERE_FLUSH_MS} from '../worker.mjs';
import {ticketRead} from '../core/auth.mjs';
import {proto2Script} from './proto2_script.mjs';
async function mapWith(W, acl = []){   // a map made by 9001 (Admin) with these list entries
  const id = (await (await W.call('/maps', {ticket: (await W.auth(9001)).ticket, name: 'Test'})).json()).id;
  const a = await W.sock(id, (await W.auth(9001)).ticket); await W.say(id, a, {t: 'hello', v: 3, share: [9001]});
  for(const e of acl) await W.say(id, a, {t: 'acl', ...e});
  return {id, a};
}
const ids = (L) => L.map(x => x.id);

test('S1, S2. /auth with several tokens: the good ones in own, the bad ones by place; the selected one must pass; {token} still works', async () => {
  const W = await world();
  const t = await Promise.all([9001, 9002, 9003].map(c => token(W.K, claims(c))));
  const r = await (await W.call('/auth', {tokens: [t[0], t[1], 'nonsense', t[2]]})).json();
  assert.deepEqual(r.own, [9001, 9002, 9003]); assert.deepEqual(r.bad, [2]); assert.equal(r.char, 9001);
  const tk = await ticketRead(W.env.TICKET_SECRET, r.ticket, Date.now());
  assert.deepEqual(tk.own.map(o => [o.char, o.corp]), [[9001, 98000099], [9002, 98000001], [9003, 98000002]], 'each with its own corporation, one affiliation call');
  assert.equal((await W.call('/auth', {tokens: ['x', t[1]]})).status, 401, 'the selected one failing refuses the whole /auth');
  assert.equal((await W.call('/auth', {tokens: ['x', 'y']})).status, 401, 'all bad: 401');
  assert.equal((await W.call('/auth', {tokens: Array(21).fill(t[0])})).status, 400, 'more than 20');
  assert.deepEqual((await (await W.call('/auth', {tokens: [t[0], t[0], t[1]]})).json()).own, [9001, 9002], 'one character once');
  const one = await W.auth(9002); assert.deepEqual(one.own, [9002], 'S2: {token} (a protocol-2 page) is a list of one');
  assert.deepEqual((await ticketRead(W.env.TICKET_SECRET, one.ticket, Date.now())).own.map(o => o.char), [9002]);
});

test('S3. a ticket with 20 characters and 37-character names fits the cap and reads back', async () => {
  const W = await world(), chars = Array.from({length: 20}, (_, i) => 2112000000 + i);
  for(const c of chars) W.net.aff.set(c, [98000001, 99000001]);
  const T = await Promise.all(chars.map(c => token(W.K, claims(c, {name: 'M'.repeat(37)}))));
  const r = await (await W.call('/auth', {tokens: T})).json();
  assert.equal(r.own.length, 20); assert.ok(r.ticket.length <= 4096, `ticket ${r.ticket.length} characters`); assert.ok(r.ticket.length > 2048, 'past the old cap');
  assert.equal((await ticketRead(W.env.TICKET_SECRET, r.ticket, Date.now())).own.length, 20);
});

test('S4, S5, S6. hello share: only listed, unblocked characters show (G1, H2); refusals say why; sharing none shows the first', async () => {
  const W = await world();
  const {id, a} = await mapWith(W, [{kind: 'char', id: 9002, role: 'member'}, {kind: 'char', id: 9003, role: 'blocked'}]);
  W.net.aff.set(9004, [98000077, 0]);
  const s = await W.sock(id, (await W.auths([9002, 9004, 9003])).ticket);   // 9002 Member, 9004 not on the list, 9003 Blocked
  await W.say(id, s, {t: 'hello', v: 3, share: [9002, 9004, 9003]});
  assert.deepEqual(s.last('snap').you, [9002]); assert.deepEqual(ids(a.last('who').who), [9001, 9002], 'S4: the unlisted and the Blocked in nobody\'s message');
  assert.ok(!JSON.stringify(a.sent).includes('9004') && !JSON.stringify(a.sent).includes('Mk Pilot 9003'), 'never named to others');
  assert.equal(s.closed, null, 'S5 (G1): one Blocked, another listed: still joins');
  const b = await W.sock(id, (await W.auths([9002, 9003])).ticket);
  await W.say(id, b, {t: 'hello', v: 3, share: [9003]}); assert.deepEqual(b.closed, [4003, 'blocked'], 'every shared one Blocked: blocked');
  const n = await W.sock(id, (await W.auths([9002, 9004])).ticket);
  await W.say(id, n, {t: 'hello', v: 3, share: [9004]}); assert.deepEqual(n.closed, [4003, 'not-on-list'], 'none listed: not-on-list');
  const e = await W.sock(id, (await W.auths([9002, 9004])).ticket);
  await W.say(id, e, {t: 'hello', v: 3, share: []}); assert.deepEqual(e.last('snap').you, [9002], 'S6: sharing none shows the first, as before 107');
  const f = await W.sock(id, (await W.auths([9004, 9002])).ticket);
  await W.say(id, f, {t: 'hello', v: 3, share: []}); assert.deepEqual(f.closed, [4003, 'not-on-list'], 'sharing none, the first not listed: refused (the page shows its card)');
  const g = await W.sock(id, (await W.auths([9004, 9002])).ticket);
  assert.equal((await W.say(id, g, {t: 'ops', id: 1, ops: [{op: 'sys+', id: J1}]})).e, 'hello-first', 'a socket showing nobody may only say hello');
  assert.deepEqual((await W.sock(id, (await W.auths([9003, 9004])).ticket)).closed, [4003, 'blocked'], 'no character may join: refused at the socket, as before');
});

test('S7, S8. each shown character has its own role: an untracked Admin brings its rights (J1); a Viewer is listed but not tracked', async () => {
  const W = await world();
  const {id, a} = await mapWith(W, [{kind: 'char', id: 9002, role: 'member'}, {kind: 'char', id: 9003, role: 'admin'}, {kind: 'char', id: 9004, role: 'viewer'}]);
  W.net.aff.set(9004, [98000077, 0]);
  const s = await W.sock(id, (await W.auths([9002, 9003, 9004])).ticket);
  await W.say(id, s, {t: 'hello', v: 3, share: [9002, 9003, 9004]});
  assert.equal(s.last('snap').role, 'admin', 'S7: the best of its shown roles'); assert.ok(s.last('snap').acl, 'the list comes with it');
  assert.equal((await W.say(id, s, {t: 'acl', kind: 'char', id: 9010, role: 'manager'})).t, 'acl', 'S7: it may set a Manager');
  assert.deepEqual(ids(a.last('who').who), [9001, 9002, 9003, 9004], 'every shown one in who, Viewer too');
  await W.say(id, s, {t: 'here', pilots: [{id: 9002, sys: J1}, {id: 9004, sys: J2}]});
  assert.deepEqual(ids(W.room(id).room.here()), [9002], 'S8: the Viewer\'s place dropped, the Member beside it tracked; the untracked Admin sends none');
  const v = await W.sock(id, (await W.auths([9004])).ticket); await W.say(id, v, {t: 'hello', v: 3, share: [9004]});
  assert.equal((await W.say(id, v, {t: 'here', pilots: [{id: 9004, sys: J1}]})).e, 'viewer', 'a socket with only a Viewer: refused as before');
});

test('S9. pilots here: only this socket\'s shown characters, under the name they were proven with', async () => {
  const W = await world();
  const {id, a} = await mapWith(W, [{kind: 'corp', id: 98000001, role: 'member'}]);
  await W.say(id, a, {t: 'here', pilots: [{id: 9001, name: 'Someone Else', sys: J1}, {id: 9002, name: 'Mk Pilot 9002', sys: J2}]});
  assert.deepEqual(W.room(id).room.here(), [{id: 9001, name: 'Mk Pilot 9001', sys: J1}]);
});

test('S10. who and pilots here come out in id order, whatever order members joined in (P1)', async () => {
  const W = await world();
  W.net.aff.set(9007, [98000001, 0]); W.net.aff.set(9005, [98000001, 0]);
  const {id, a} = await mapWith(W, [{kind: 'corp', id: 98000001, role: 'member'}]);
  const x = await W.sock(id, (await W.auths([9007, 9002])).ticket); await W.say(id, x, {t: 'hello', v: 3, share: [9007, 9002]});
  const y = await W.sock(id, (await W.auths([9005])).ticket); await W.say(id, y, {t: 'hello', v: 3, share: [9005]});
  assert.deepEqual(ids(a.last('who').who), [9001, 9002, 9005, 9007]);
  await W.say(id, x, {t: 'here', pilots: [{id: 9007, sys: J1}, {id: 9002, sys: J1}]}); await W.say(id, y, {t: 'here', pilots: [{id: 9005, sys: J1}]});
  await W.say(id, a, {t: 'here', pilots: [{id: 9001, sys: J1}]});
  assert.deepEqual(ids(W.room(id).room.here()), [9001, 9002, 9005, 9007]);
});

test('S11. pilots here go out at once, then at most every 5 s on the map\'s alarm, never with setTimeout (H4)', async () => {
  const W = await world();
  const {id, a} = await mapWith(W, [{kind: 'char', id: 9002, role: 'member'}]);
  const real = Date.now, st = W.env.MAPS.objs.get(id).ctx.storage, rk = W.room(id).room.rk;
  const timers = []; const sT = globalThis.setTimeout, sI = globalThis.setInterval;
  globalThis.setTimeout = (...x) => { timers.push(x); return sT(...x); }; globalThis.setInterval = (...x) => { timers.push(x); return sI(...x); };
  let T = real(); Date.now = () => T;
  try{
    const m = await W.sock(id, (await W.auth(9002)).ticket); await W.say(id, m, {t: 'hello', v: 3, share: [9002]});
    const n0 = m.sent.filter(x => x.t === 'here').length;
    await W.say(id, a, {t: 'here', pilots: [{id: 9001, sys: J1}]});
    assert.equal(m.sent.filter(x => x.t === 'here').length, n0 + 1, 'the first goes at once');
    T += 1000; await W.say(id, a, {t: 'here', pilots: [{id: 9001, sys: J2}]});
    T += 1000; await W.say(id, m, {t: 'here', pilots: [{id: 9002, sys: J2}]});
    assert.equal(m.sent.filter(x => x.t === 'here').length, n0 + 1, 'the next two wait');
    assert.equal(st.alarm, W.room(id).hereAt + HERE_FLUSH_MS, 'the alarm at last send + 5 s');
    T += 3000; await W.room(id).alarm();
    const last = m.last('here').here; assert.deepEqual(last.map(x => [x.id, x.sys]), [[9001, J2], [9002, J2]], 'one send with both');
    assert.equal(m.sent.filter(x => x.t === 'here').length, n0 + 2);
    assert.equal(st.alarm, rk, 'then the hourly re-check is back on the alarm');
    assert.equal(timers.length, 0, 'no setTimeout or setInterval');
    T += 6000; await W.say(id, a, {t: 'here', pilots: [{id: 9001, sys: J1}]});
    assert.equal(m.sent.filter(x => x.t === 'here').length, n0 + 3, '5 s or more after the last send: at once');
  }finally{ Date.now = real; globalThis.setTimeout = sT; globalThis.setInterval = sI; }
});

test('S12. the re-check per character: one leaving the list leaves who and pilots here, the socket stays; kept through a sleep (P4)', async () => {
  const W = await world();
  W.net.aff.set(9004, [98000001, 0]);
  const {id, a} = await mapWith(W, [{kind: 'corp', id: 98000001, role: 'member'}]);
  const s = await W.sock(id, (await W.auths([9002, 9004])).ticket); await W.say(id, s, {t: 'hello', v: 3, share: [9002, 9004]});
  await W.say(id, s, {t: 'here', pilots: [{id: 9002, sys: J1}, {id: 9004, sys: J1}]});
  W.net.aff.set(9004, [98000555, 0]);
  W.room(id).room.rk = Date.now() - 1; await W.room(id).alarm();
  assert.equal(s.closed, null, 'the socket stays: 9002 is still listed');
  assert.deepEqual(ids(a.last('who').who), [9001, 9002]); assert.deepEqual(ids(W.room(id).room.here()), [9002]);
  assert.deepEqual(s.att.shown, [9002], 'the attachment was saved');
  W.env.MAPS.wake(id);
  assert.deepEqual(ids(W.room(id).room.who()), [9001, 9002], 'after a sleep 9004 stays out');
  W.net.aff.set(9002, [98000555, 0]); W.room(id).room.rk = Date.now() - 1; await W.room(id).alarm();
  assert.deepEqual(s.closed, [4003, 'not-on-list'], 'none left: closed with why');
});

test('S13. the re-check asks ESI 1,000 ids a call (P8)', async () => {
  const calls = []; const f0 = globalThis.fetch;
  globalThis.fetch = async (u, init) => { const L = JSON.parse(init.body); calls.push(L.length); return Response.json(L.map(id => ({character_id: id, corporation_id: 98000001}))); };
  try{
    const m = await affiliation(Array.from({length: 1001}, (_, i) => 9000000 + i));
    assert.deepEqual(calls, [1000, 1]); assert.equal(m.size, 1001); assert.equal(m.get(9001000).corp, 98000001, 'the 1,001st has its corporation');
  }finally{ globalThis.fetch = f0; }
});

test('S14. /delete and /maps read every proven character (P5)', async () => {
  const W = await world();
  const {id} = await mapWith(W, [{kind: 'char', id: 9003, role: 'admin'}]);
  assert.equal((await W.call(`/maps/${id}/delete`, {ticket: (await W.auths([9002])).ticket})).status, 403);
  assert.equal((await W.call(`/maps/${id}/delete`, {ticket: (await W.auths([9002, 9003])).ticket})).status, 200, 'the second character is Admin');
  const r = await W.call('/maps', {ticket: (await W.auths([9002, 9005])).ticket, name: 'By the second'}); assert.equal(r.status, 200, 'the second character is in CREATORS');
  const mid = (await r.json()).id, s = await W.sock(mid, (await W.auths([9005])).ticket); await W.say(mid, s, {t: 'hello', v: 3, share: [9005]});
  assert.equal(s.last('snap').role, 'admin', 'the creator character is the Admin');
  assert.deepEqual((await (await W.call('/maps/mine', {ticket: (await W.auths([9002, 9005])).ticket})).json()).map(x => x.id), [mid], '/maps/mine over every proven character');
});

test('S15. a protocol-2 socket receives exactly what main e50c2b2\'s server sent it for the same messages (P3)', async () => {
  const want = JSON.parse(readFileSync(new URL('./proto2_e50c2b2.json', import.meta.url), 'utf8'));
  assert.deepEqual(await proto2Script(await world(), {v: 2, ship: false}), want, 'beside a proto-2 page');
  assert.deepEqual(await proto2Script(await world(), {v: 3, ship: true}), want, 'beside a proto-3 page sending its ship');
});

test('S16, S17. `you` goes only to its own socket; own never in storage or a message to others', async () => {
  const W = await world();
  const {id, a} = await mapWith(W, [{kind: 'char', id: 9002, role: 'member'}]);
  const n = a.sent.length;
  const s = await W.sock(id, (await W.auths([9002, 9003])).ticket); await W.say(id, s, {t: 'hello', v: 3, share: [9002, 9003]});
  assert.deepEqual(s.last('snap').you, [9002]);
  assert.ok(a.sent.length > n && a.sent.slice(n).every(m => !('you' in m)), 'S16: nobody else gets you');
  assert.ok(!JSON.stringify(a.sent).includes('9003'), 'S17: an unshown character is never named to others');
  await W.say(id, s, {t: 'ops', id: 1, ops: [{op: 'sys+', id: J1}]});
  const db = W.env.MAPS.objs.get(id).ctx.db;
  const dump = db.prepare("SELECT name FROM sqlite_master WHERE type = 'table'").all().map(t => JSON.stringify(db.prepare(`SELECT * FROM "${t.name}"`).all())).join();
  assert.ok(!dump.includes('9003') && !dump.includes('Mk Pilot 9002') && !dump.includes('"own"'), 'S17: own never in storage');
});

test('S18. a pilot\'s ship: a type id kept; anything else dropped, the pilot kept', async () => {
  const W = await world();
  const {id, a} = await mapWith(W);
  for(const [ship, keep] of [[587, true], ['587', false], [0, false], [587.5, false], [-1, false], [2 ** 31, false]]){
    await W.say(id, a, {t: 'here', pilots: [{id: 9001, sys: J1, ship}]});
    const p = W.room(id).room.here()[0]; assert.equal(p.sys, J1); assert.equal(p.ship, keep ? ship : undefined, String(ship));
  }
});
