// Build queue 096 (roadmap/admin-dash-plan.md): the server's counts and usage for /admin, and the caps on how many maps can be made. Made-up
// characters; stand-ins for Cloudflare's analytics, CCP's login and ESI. Never a live call.
import test from 'node:test';
import assert from 'node:assert/strict';
import {dirInit, dirPut, dirDrop, dirLive, dirStats, dirCount, dirMine, capsOf, LIVE_STALE_MS} from '../core/directory.mjs';
import {usageRead, usageQuery, SETS, LIMITS, GQL_URL} from '../core/usage.mjs';
import {HERE_FLUSH_MS} from '../worker.mjs';
import {PROTO} from '../core/rules.mjs';
import {coreSql, NOW, J1} from './helpers.mjs';
import {world} from './world.mjs';
const A = 'a'.repeat(64), B = 'b'.repeat(64);
const adm = (id) => ({kind: 'char', id, role: 'admin'});

test('096 core: counts per map are whole, 0 drops the row, stale rows go, a deleted map goes, nothing about who', () => {
  const s = coreSql(); dirInit(s);
  dirPut(s, A, 'One', [adm(9001)]); dirPut(s, B, 'Two', [adm(9001)]);
  assert.deepEqual(dirStats(s, NOW), {live: 0, socks: 0, pilots: 0, maps: 2});
  assert.equal(dirLive(s, A, 3, 2, NOW), true); assert.equal(dirLive(s, B, 1, 20, NOW), true, 'one socket may show 20 characters (107)');
  assert.deepEqual(dirStats(s, NOW), {live: 2, socks: 4, pilots: 22, maps: 2});
  dirLive(s, A, 2, 2, NOW + 1000);
  assert.deepEqual(dirStats(s, NOW + 1000), {live: 2, socks: 3, pilots: 22, maps: 2}, 'a report replaces, never adds');
  dirLive(s, B, 0, 0, NOW + 2000);
  assert.deepEqual(dirStats(s, NOW + 2000), {live: 1, socks: 2, pilots: 2, maps: 2}, 'nobody left: the row goes');
  assert.deepEqual(dirStats(s, NOW + 1000 + LIVE_STALE_MS), {live: 1, socks: 2, pilots: 2, maps: 2}, 'still there at 75 minutes');
  assert.deepEqual(dirStats(s, NOW + 1000 + LIVE_STALE_MS + 1), {live: 0, socks: 0, pilots: 0, maps: 2}, 'not reported for longer: gone');
  dirLive(s, A, 1, 1, NOW); dirDrop(s, A);
  assert.equal(s.all('SELECT COUNT(*) AS n FROM live')[0].n, 0, 'a deleted map\'s row goes with it');
  for(const bad of [['x', 1, 1], [A, -1, 0], [A, 1.5, 1], [A, 1, 21], [A, 0, 1], [A, '1', 1]]) assert.equal(dirLive(s, ...bad, NOW), false, JSON.stringify(bad));
  assert.deepEqual(s.all('PRAGMA table_info(live)').map(c => c.name), ['map', 'socks', 'pilots', 'at'], 'no character column');
});

test('096 core: a Directory made by the older server gains the role column once; its old rows still list, and count for nobody\'s cap', () => {
  const s = coreSql();
  s.exec('CREATE TABLE entry (kind TEXT NOT NULL, id INTEGER NOT NULL, map TEXT NOT NULL, name TEXT NOT NULL)');
  s.run('INSERT INTO entry (kind, id, map, name) VALUES (?, ?, ?, ?)', 'char', 9001, A, 'Old');
  dirInit(s); dirInit(s);
  assert.deepEqual(dirMine(s, {char: 9001}), [{id: A, name: 'Old'}]);
  assert.deepEqual(dirCount(s, 9001), {mine: 0, all: 1}, 'no role yet: only the server-wide count has it');
  dirPut(s, A, 'Old', [adm(9001), {kind: 'char', id: 9002, role: 'manager'}]); dirPut(s, B, 'New', [adm(9002), {kind: 'corp', id: 98000001, role: 'member'}]);
  assert.deepEqual(dirCount(s, 9001), {mine: 1, all: 2}, 'its list changed: counted'); assert.deepEqual(dirCount(s, 9002), {mine: 1, all: 2}, 'a Manager entry doesn\'t count');
  s.run('INSERT INTO entry (kind, id, map, name) VALUES (?, ?, ?, ?)', 'char', 9003, B, 'x');   // the older server's own insert still works (going back is safe)
  assert.deepEqual(capsOf({}), {perChar: 20, all: 500}); assert.deepEqual(capsOf({MAPS_PER_CHAR: '5', MAPS_MAX: '40'}), {perChar: 5, all: 40});
  assert.deepEqual(capsOf({MAPS_PER_CHAR: 'x', MAPS_MAX: '-1'}), {perChar: 20, all: 500}, 'a bad var falls back');
});

// a world that counts the reports each map sends to the Directory
async function counted(over = {}){
  const W = await world({ADMINS: '9001', ...over}), get = W.env.DIRECTORY.get.bind(W.env.DIRECTORY);
  W.reports = []; W.dirDown = false;
  W.env.DIRECTORY.get = (id) => { const st = get(id); return {fetch: async (req) => {
    if(new URL(req.url).pathname === '/live'){ W.reports.push(await req.clone().json()); if(W.dirDown) throw new Error('down'); }
    return st.fetch(req);
  }}; };
  W.admin = async (chars, days) => { const r = await W.call('/admin', {ticket: (await W.auths([].concat(chars))).ticket, days}); return {status: r.status, body: await r.json()}; };
  W.now = async () => (await W.admin(9001)).body.now;
  W.join = async (id, chars, share) => { const ws = await W.sock(id, (await W.auths([].concat(chars))).ticket); await W.room(id).webSocketMessage(ws, JSON.stringify({t: 'hello', v: PROTO, share: share || [].concat(chars)})); return ws; };
  return W;
}

test('096 /admin: only for ADMINS (any proven character), never for a forged ticket; /auth says admin', async () => {
  const W = await counted();
  assert.equal((await W.auth(9001)).admin, true); assert.equal((await W.auth(9002)).admin, false);
  assert.equal((await W.auths([9002, 9001])).admin, true, 'the second character is the admin');
  assert.deepEqual(await W.admin(9002), {status: 403, body: {err: 'not-an-admin'}});
  assert.equal((await W.admin([9002, 9001])).status, 200);
  assert.equal((await W.call('/admin', {ticket: 'forged.x'})).status, 401);
  const r = await W.admin(9001);
  assert.deepEqual(r.body, {now: {live: 0, socks: 0, pilots: 0, maps: 0, mapsMax: 500}, usage: {err: 'no-token'}}, 'no Cloudflare token: the counts still come');
  const N = await counted({ADMINS: undefined}); assert.equal((await N.admin(9001)).status, 403, 'no ADMINS set: nobody');
});

test('096 counts: a hello, a leave, a closed member and a refused hello are told once each; unchanged counts aren\'t', async () => {
  const W = await counted(), id = (await (await W.call('/maps', {ticket: (await W.auth(9001)).ticket, name: 'Test'})).json()).id;
  const a = await W.join(id, 9001);
  assert.deepEqual(await W.now(), {live: 1, socks: 1, pilots: 1, maps: 1, mapsMax: 500});
  await W.say(id, a, {t: 'acl', kind: 'char', id: 9002, role: 'member'}); await W.say(id, a, {t: 'acl', kind: 'char', id: 9003, role: 'member'});
  assert.equal(W.reports.length, 1, 'list changes that close nobody say nothing');
  const b = await W.join(id, [9002, 9003]);
  assert.deepEqual(await W.now(), {live: 1, socks: 2, pilots: 3, maps: 1, mapsMax: 500}, 'one connection, two characters');
  const n = W.reports.length;
  await W.say(id, b, {t: 'here', pilots: [{id: 9002, sys: J1}]}); await W.say(id, b, {t: 'ops', id: 1, ops: [{op: 'sys+', id: J1}]});
  assert.equal(W.reports.length, n, 'nothing per message');
  const c = await W.sock(id, (await W.auths([9002, 9001])).ticket); await W.room(id).webSocketMessage(c, JSON.stringify({t: 'hello', v: PROTO, share: [9001]}));
  await W.say(id, a, {t: 'acl', kind: 'char', id: 9002, role: 'blocked'});
  assert.deepEqual((await W.now()), {live: 1, socks: 3, pilots: 2, maps: 1, mapsMax: 500}, 'a Blocked character goes, its connection stays with the other');
  await W.say(id, a, {t: 'acl', kind: 'char', id: 9003, role: null});
  assert.deepEqual(await W.now(), {live: 1, socks: 2, pilots: 1, maps: 1, mapsMax: 500}, 'nobody left on it: closed and told');
  const g = await W.sock(id, (await W.auths([9001, 9002])).ticket); const m = W.reports.length;
  await W.room(id).webSocketMessage(g, JSON.stringify({t: 'hello', v: PROTO, share: [9002]}));
  assert.deepEqual(g.closed && g.closed[0], 4003); assert.deepEqual((await W.now()).socks, 2, 'a refused hello counts nowhere'); assert.ok(W.reports.length <= m + 1);
  W.room(id).liveSent = null; await W.room(id).webSocketClose(c); assert.equal((await W.now()).socks, 1);
  await W.room(id).webSocketClose(a); assert.deepEqual(await W.now(), {live: 0, socks: 0, pilots: 0, maps: 1, mapsMax: 500}, 'the last one out');
});

test('096 counts: the alarm\'s 5-second turns for pilots here tell the Directory nothing; the hourly re-check does, also after a sleep', async () => {
  const W = await counted(), id = (await (await W.call('/maps', {ticket: (await W.auth(9001)).ticket, name: 'Test'})).json()).id;
  const a = await W.join(id, 9001), real = Date.now; let T = real();
  Date.now = () => T;
  try{
    const n = W.reports.length;
    for(let i = 0; i < 40; i++){ await W.say(id, a, {t: 'here', pilots: [{id: 9001, sys: J1 + (i % 2)}]}); T += HERE_FLUSH_MS; await W.room(id).alarm(); }
    assert.equal(W.reports.length, n, '40 turns of the alarm, no report');
    W.env.MAPS.wake(id); W.room(id).room.rkSet(T - 1); await W.room(id).alarm();
    assert.equal(W.reports.length, n + 1, 'the hourly re-check: one');
    assert.deepEqual(W.reports.at(-1), {map: id, socks: 1, pilots: 1});
    W.room(id).room.rkSet(T - 1); await W.room(id).alarm(); assert.equal(W.reports.length, n + 2, 'every hour, changed or not');
  }finally{ Date.now = real; }
});

test('096 counts: the Directory failing never stops a map, and the next change tells it again', async () => {
  const W = await counted(), id = (await (await W.call('/maps', {ticket: (await W.auth(9001)).ticket, name: 'Test'})).json()).id;
  W.dirDown = true;
  const a = await W.join(id, 9001); assert.equal(a.last('snap').role, 'admin', 'joined all the same');
  W.dirDown = false;
  const n = W.reports.length; await W.say(id, a, {t: 'acl', kind: 'char', id: 9002, role: 'member'});
  assert.equal(W.reports.length, n + 1); assert.equal((await W.now()).socks, 1);
  await W.call('/maps/' + id + '/delete', {ticket: (await W.auth(9001)).ticket}); await W.room(id).webSocketClose(a);
  assert.deepEqual(await W.now(), {live: 0, socks: 0, pilots: 0, maps: 0, mapsMax: 500}, 'a deleted map counts nowhere');
});

test('096 caps: Admin of so many maps, so many on the server, admins too; the refusal names the character and the number; deleting makes room', async () => {
  const W = await counted({CREATORS: '9001, 9005', MAPS_PER_CHAR: '2', MAPS_MAX: '3'});
  const make = async (chars, name) => { const r = await W.call('/maps', {ticket: (await W.auths([].concat(chars))).ticket, name}); return [r.status, await r.json()]; };
  const one = await make(9001, 'One'); assert.equal(one[0], 200); assert.equal((await make(9001, 'Two'))[0], 200);
  assert.deepEqual(await make(9001, 'Three'), [403, {err: 'map-cap', max: 2, char: 9001}], 'an admin of the server is capped too');
  assert.deepEqual(await make([9002, 9001], 'Three'), [403, {err: 'map-cap', max: 2, char: 9001}], 'the character that would be its Admin');
  assert.equal((await make(9005, 'Other'))[0], 200);
  assert.deepEqual(await make(9005, 'Fourth'), [403, {err: 'server-full', max: 3}]);
  await W.call('/maps/' + one[1].id + '/delete', {ticket: (await W.auth(9001)).ticket});
  assert.equal((await make(9001, 'Again'))[0], 200, 'deleting one makes room');
});

// Cloudflare's answer for each dataset by name; a string is an HTTP status, {errors} is passed on as it is
const ACCT = '0123456789abcdef0123456789abcdef', ENV = {CF_API_TOKEN: 'tok', CF_ACCOUNT_ID: ACCT}, T0 = Date.parse('2026-12-12T15:30:00Z');
function cf(by, seen = []){
  return async (u, i) => {
    const b = JSON.parse(i.body), s = SETS.find(x => b.query.includes(' rows: ' + x.set + '(')); seen.push({u, b, auth: i.headers.Authorization, set: s.set});
    const a = by[s.set]; if(a instanceof Error) throw a; if(typeof a === 'number') return new Response('x', {status: a});
    return Response.json(Array.isArray(a) ? {data: {viewer: {accounts: [{rows: a}]}}, errors: null} : a === undefined ? {data: {viewer: {accounts: [{rows: []}]}}} : a);
  };
}
// the names written out, not read from SETS: the objects are SQLite-backed, so their storage isn't in durableObjectsStorageGroups (R1)
const WI = 'workersInvocationsAdaptive', DI = 'durableObjectsInvocationsAdaptiveGroups', PE = 'durableObjectsPeriodicGroups', ST = 'durableObjectsSqlStorageGroups';
const row = (date, part, dims = {}) => ({dimensions: {date, ...dims}, ...part});

test('096 usage: each dataset asked on its own; totals per day newest first; messages 20 to 1; storage the newest figure of each class', async () => {
  const seen = [], by = {
    [WI]: [row('2026-12-12', {sum: {requests: 1200}}), row('2026-12-12', {sum: {requests: 300}}), row('2026-12-10', {sum: {requests: 900}})],
    [DI]: [row('2026-12-12', {sum: {requests: 2100}}, {type: 'http'}), row('2026-12-12', {sum: {requests: 3600}}, {type: 'hibernation'}), row('2026-12-12', {sum: {requests: 7}}, {type: 'alarm'})],
    [PE]: [row('2026-12-12', {sum: {activeTime: 3600e6, rowsRead: 5000, rowsWritten: 640}}), row('2026-11-01', {sum: {rowsWritten: 99}})],
    [ST]: [row('2026-12-12', {max: {storedBytes: 2.5e6}}, {namespaceId: 'm'}), row('2026-12-11', {max: {storedBytes: 9e6}}, {namespaceId: 'm'}), row('2026-12-09', {max: {storedBytes: 1e6}}, {namespaceId: 'd'}), row('2026-12-08', {max: {storedBytes: 4e6}}, {namespaceId: 'd'})]};
  const r = await usageRead(ENV, T0, 7, cf(by, seen));
  assert.equal(seen.length, 4); assert.deepEqual(new Set(seen.map(x => x.set)).size, 4);
  for(const x of seen){ assert.equal(x.u, GQL_URL); assert.equal(x.auth, 'Bearer tok'); assert.deepEqual(x.b.variables, {acct: ACCT, from: '2026-12-06', to: '2026-12-12'}); assert.ok(!x.b.query.includes(ACCT), 'the account only as a variable'); }
  assert.equal(r.days.length, 7); assert.equal(r.day, '2026-12-12'); assert.equal(r.msLeft, 8.5 * 3600e3, 'until 00:00 UTC'); assert.deepEqual(r.miss, {});
  assert.deepEqual(r.days[0], {date: '2026-12-12', wreq: 1500, dreq: 2100 + 180 + 7, written: 640, read: 5000, gbs: 450, stored: 3.5e6});
  assert.equal(r.days[2].wreq, 900); assert.equal(r.days[6].date, '2026-12-06'); assert.equal(r.days[6].wreq, 0, 'a quiet day is 0');
  assert.ok(!r.days.some(d => d.written === 99), 'a day outside is ignored'); assert.deepEqual(r.limits, LIMITS);
  assert.equal((await usageRead(ENV, T0, 30, cf(by))).days.length, 30);
  assert.ok(SETS.every(s => !/\$\{/.test(usageQuery(s))));
  assert.equal((await usageRead({CF_API_TOKEN: 'tok\r\n', CF_ACCOUNT_ID: ACCT + '\n'}, T0, 7, cf(by))).days.length, 7, 'a value pasted with a line end');
});

test('096 usage: a dataset Cloudflare refuses leaves out only its own numbers, with a short reason; its words are never passed on', async () => {
  const r = await usageRead(ENV, T0, 7, cf({[WI]: [row('2026-12-12', {sum: {requests: 5}})], [DI]: 500, [PE]: {data: null, errors: [{message: 'unknown field "rowsRead" on account ' + ACCT}]}, [ST]: {data: {}}}));
  assert.equal(r.days[0].wreq, 5); assert.deepEqual(r.miss, {dreq: 'usage-500', written: 'usage-field', read: 'usage-field', gbs: 'usage-field', stored: 'usage-shape'});
  assert.ok(!JSON.stringify(r).includes(ACCT));
  const all = (a) => usageRead(ENV, T0, 7, cf(Object.fromEntries(SETS.map(s => [s.set, a]))));
  assert.deepEqual(await all(403), {err: 'usage-403'}); assert.deepEqual(await all(new TypeError('down')), {err: 'usage-unreachable'});
  assert.deepEqual(await all({data: null, errors: [{message: 'not authorized for that account ' + ACCT}]}), {err: 'usage-refused'});
  assert.deepEqual(await usageRead({CF_API_TOKEN: 'tok', CF_ACCOUNT_ID: 'nope'}, T0, 7, cf({})), {err: 'no-token'}); assert.deepEqual(await usageRead({CF_ACCOUNT_ID: ACCT}, T0, 7, cf({})), {err: 'no-token'});
});

test('096 /admin: 7 days unless 30 is asked; usage beside the counts', async () => {
  const W = await counted(ENV), net = globalThis.fetch, ask = [];
  globalThis.fetch = (u, i) => String(u) === GQL_URL ? cf({}, ask)(u, i) : net(u, i);
  assert.equal((await W.admin(9001, 30)).body.usage.days.length, 30); assert.equal((await W.admin(9001, 365)).body.usage.days.length, 7);
  assert.equal(ask.length, 8, 'four questions a Refresh');
  await W.admin(9002); assert.equal(ask.length, 8, 'nothing asked of Cloudflare for someone else');
});
