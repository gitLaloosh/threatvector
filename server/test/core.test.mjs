// The core's checks (build queue 089, plan section 9 cases 1-8a and 4a): node --test "server/test/*.test.mjs". Made-up characters and ids only.
import test from 'node:test';
import assert from 'node:assert/strict';
import {DatabaseSync} from 'node:sqlite';
import {blank, apply, check} from '../core/map.mjs';
import {roleOf, setEntry} from '../core/acl.mjs';
import {eveCheck, ticketMake, ticketRead, charOf} from '../core/auth.mjs';
import {Room, COMPACT} from '../core/room.mjs';
import {dirInit, dirPut, dirDrop, dirMine} from '../core/directory.mjs';
import {mapName} from '../core/rules.mjs';
import {NOW, J1, J2, K1, CLIENT, coreSql, keyset, claims, token} from './helpers.mjs';

const send = (room, sock, m, now = NOW) => room.msg(sock, JSON.stringify(m), now);
function mkRoom(db = new DatabaseSync(':memory:')){
  const r = new Room(coreSql(db)); r.create('Test', 9001, NOW); setEntry(r.acl, 'admin', {kind: 'corp', id: 98000001, role: 'member'}); r.put('acl', r.acl); return [r, db];
}
const tk = (char, corp, extra = {}) => ({char, name: 'Mk Pilot ' + char, corp, alliance: 0, exp: NOW + 120e3, jti: 'j' + char + '-' + Math.random(), ...extra});

test('1. per field, last to arrive wins; a clear travels', () => {
  const S = blank();
  apply(S, check({op: 'sys+', id: J1}), NOW); apply(S, check({op: 'sys+', id: J2}), NOW);
  apply(S, check({op: 'link+', a: J1, b: J2}), NOW);
  apply(S, check({op: 'link', a: J2, b: J1, f: {mass: 'reduced'}}), NOW);
  apply(S, check({op: 'link', a: J1, b: J2, f: {life: 'eol'}}), NOW);   // another member, another field: both kept
  assert.deepEqual(S.links[`${J1}-${J2}`], {mass: 'reduced', life: 'eol'});
  apply(S, check({op: 'link', a: J1, b: J2, f: {mass: ''}}), NOW);
  assert.deepEqual(S.links[`${J1}-${J2}`], {life: 'eol'}, 'emptying a field travels');
  apply(S, check({op: 'sys', id: J1, f: {notes: 'first'}}), NOW); apply(S, check({op: 'sys', id: J1, f: {notes: 'second'}}), NOW);
  assert.equal(S.sys[J1].notes, 'second');
  apply(S, check({op: 'sys', id: J1, f: {notes: ''}}), NOW);
  assert.equal('notes' in S.sys[J1], false, 'a cleared note travels');
});

test('2. a removal sticks against an old edit; only an explicit add brings it back', () => {
  const S = blank(); apply(S, check({op: 'sys+', id: J1}), NOW); apply(S, check({op: 'sys+', id: J2}), NOW); apply(S, check({op: 'link+', a: J1, b: J2}), NOW);
  apply(S, check({op: 'pos', id: J2, at: [10, 20], lock: true}), NOW);
  apply(S, check({op: 'sys-', id: J2}), NOW);
  assert.equal(Object.keys(S.links).length, 0, 'its connections go with it');
  assert.equal(S.pos[J2], undefined, 'its place goes with it');
  assert.equal(apply(S, check({op: 'sys', id: J2, f: {cls: 'c3'}}), NOW + 1000), 'no-such-system');
  assert.equal(apply(S, check({op: 'pos', id: J2, at: [1, 1]}), NOW + 1000), 'no-such-system');
  assert.equal(S.sys[J2], undefined);
  apply(S, check({op: 'sys+', id: J2}), NOW + 2000);
  assert.ok(S.sys[J2], 'a jump into it adds it again');
});

test('3. shape checks: unknown fields, bad values and non-map systems refused; status, tag, notes, who and pos accepted', () => {
  assert.equal(check({op: 'sys', id: J1, f: {color: 'red'}}), null, 'an unknown field');
  assert.equal(check({op: 'link', a: J1, b: J2, f: {mass: 'half'}}), null);
  assert.equal(check({op: 'sys+', id: 32000001}), null, 'abyssal / void ids are not map systems');
  assert.equal(check({op: 'sys+', id: J1, f: {cls: 'c9'}}), null, 'a bad field on an add refuses the add');
  assert.equal(check({op: 'sig', sys: J1, id: 'ABC-12', f: {nm: 'x'}}), null);
  assert.equal(check({op: 'sys', id: J1, f: {statics: 'd382 n110'}}).f.statics, 'D382 N110');
  assert.equal(check({op: 'sys', id: J1, f: {statics: 'D382 N110 C140 A239 X877'}}), null, 'four statics at most');
  // the owner's Q5 fields
  assert.equal(check({op: 'sys', id: J1, f: {st: 'home'}}).f.st, 'home');
  assert.equal(check({op: 'sys', id: J1, f: {st: 'enemy'}}), null, 'a status not in WH_ST');
  assert.equal(check({op: 'sys', id: J1, f: {tag: 'Staging'}}).f.tag, 'Staging');
  assert.equal(check({op: 'sys', id: J1, f: {tag: 'NINECHARS'}}), null, 'a tag past 8 characters');
  assert.equal(check({op: 'sys', id: J1, f: {notes: 'x'.repeat(400)}}).f.notes.length, 400);
  assert.equal(check({op: 'sys', id: J1, f: {notes: 'x'.repeat(401)}}), null, 'notes past 400');
  assert.equal(check({op: 'sys', id: J1, f: {notes: 'line one\nline two'}}).f.notes, 'line one\nline two', 'notes keep their line breaks');
  assert.equal(check({op: 'sys', id: J1, f: {who: 'y'.repeat(41)}}), null, 'who past 40');
  assert.equal(check({op: 'sys', id: J1, f: {who: 'Mk Pilot 9002 and friends'}}).f.who, 'Mk Pilot 9002 and friends');
  assert.deepEqual(check({op: 'pos', id: J1, at: [120, -40], lock: true}), {op: 'pos', id: J1, at: [120, -40], lock: true});
  assert.equal(check({op: 'pos', id: J1, at: [1.5, 2]}), null, 'a position not two whole numbers');
  assert.equal(check({op: 'pos', id: J1, at: [1, 2, 3]}), null);
  assert.equal(check({op: 'pos', id: J1, lock: 'yes'}), null);
  assert.equal(check({op: 'pos', id: J1}), null, 'nothing to set');
  assert.equal(check({op: 'pos', id: J1, at: [1, 2], f: {}}), null, 'unknown keys on a pos');
  assert.equal(check({op: 'pos', id: J1, lock: ''}).lock, '', 'unlock travels as a clear');
  assert.equal(mapName('  Home   chain '), 'Home chain'); assert.equal(mapName(''), null); assert.equal(mapName('x'.repeat(33)), null);
});

test('4. roles: blocked wins; highest otherwise; corps never Admin or Manager; the last Admin stays', () => {
  const acl = [{kind: 'char', id: 9001, role: 'admin'}, {kind: 'corp', id: 98000001, role: 'member'}, {kind: 'char', id: 9002, role: 'blocked'}, {kind: 'alliance', id: 99000001, role: 'viewer'}];
  assert.equal(roleOf(acl, {char: 9002, corp: 98000001}), 'blocked', 'a blocked spy inside an allowed corp');
  assert.equal(roleOf(acl, {char: 9003, corp: 98000001, alliance: 99000001}), 'member');
  assert.equal(roleOf(acl, {char: 9004, corp: 98000002, alliance: 99000001}), 'viewer');
  assert.equal(roleOf(acl, {char: 9005, corp: 98000002}), null);
  assert.equal(roleOf(acl, {char: 9005, corp: 0, alliance: 0}), null, 'no corporation (ESI down): only character entries');
  assert.equal(setEntry(acl, 'admin', {kind: 'corp', id: 98000001, role: 'manager'}), 'char-only');
  assert.equal(setEntry(acl, 'manager', {kind: 'char', id: 9006, role: 'admin'}), 'admin-only');
  assert.equal(setEntry(acl, 'manager', {kind: 'char', id: 9001, role: 'blocked'}), 'admin-only', 'a Manager can\'t touch an Admin');
  assert.equal(setEntry(acl, 'manager', {kind: 'char', id: 9006, role: 'viewer'}), true);
  assert.equal(setEntry(acl, 'member', {kind: 'char', id: 9007, role: 'viewer'}), 'no-right');
  assert.equal(setEntry(acl, 'admin', {kind: 'char', id: 9001, role: null}), 'last-admin');
  assert.equal(setEntry(acl, 'admin', {kind: 'char', id: 9001, role: 'member'}), 'last-admin');
});

test('5. EVE token: RS256 and ES256 signatures, audience, expiry, both sub forms; the ticket', async () => {
  const K = await keyset();
  assert.deepEqual(await eveCheck(await token(K, claims(9001)), K.jwks, CLIENT, NOW), {char: 9001, name: 'Mk Pilot 9001'});
  assert.equal((await eveCheck(await token(K, claims(9001), {alg: 'ES256'}), K.jwks, CLIENT, NOW)).char, 9001, 'ES256 with the P-256 key');
  assert.equal((await eveCheck(await token(K, claims(9001), {alg: 'ES256', kid: 'JWT-Signature-Key'}), K.jwks, CLIENT, NOW)).err, 'bad-signature', 'ES256 naming the RSA key');
  assert.equal((await eveCheck(await token(K, claims(9001), {alg: 'RS256', kid: 'JWT-Signature-Key-EC'}), K.jwks, CLIENT, NOW)).err, 'bad-signature', 'RS256 naming the EC key');
  assert.equal((await eveCheck(await token(K, claims(9001), {alg: 'ES256', kid: 'JWT-Signature-Key', key: 'rsa'}), K.jwks, CLIENT, NOW)).err, 'bad-signature', 'labelled ES256, signed with the RSA key');
  assert.equal((await eveCheck(await token(K, claims(9001)), K.jwks, CLIENT, NOW)).err, undefined);
  const hs = Buffer.from(JSON.stringify({alg: 'HS256', kid: 'JWT-Signature-Key'})).toString('base64url') + '.' + Buffer.from(JSON.stringify(claims(9001))).toString('base64url') + '.AAAA';
  assert.equal((await eveCheck(hs, K.jwks, CLIENT, NOW)).err, 'bad-alg');
  assert.equal((await eveCheck(await token(K, claims(9001, {sub: 'EVE:CHARACTER:9001'})), K.jwks, CLIENT, NOW)).char, 9001);
  assert.equal((await eveCheck(await token(K, claims(9001)), K.jwks, 'live-client', NOW)).err, 'bad-audience', 'the test login is refused by the live server');
  assert.equal((await eveCheck(await token(K, claims(9001, {aud: [CLIENT]})), K.jwks, CLIENT, NOW)).err, 'bad-audience', '"EVE Online" missing');
  assert.equal((await eveCheck(await token(K, claims(9001, {iss: 'https://login.example.com'})), K.jwks, CLIENT, NOW)).err, 'bad-issuer');
  assert.equal((await eveCheck(await token(K, claims(9001, {exp: NOW / 1000 - 1})), K.jwks, CLIENT, NOW)).err, 'expired');
  assert.equal((await eveCheck(await token(K, claims(9001), {kid: 'other'}), K.jwks, CLIENT, NOW)).err, 'unknown-key');
  const t = await token(K, claims(9001)), bad = t.slice(0, -4) + (t.endsWith('AAAA') ? 'BBBB' : 'AAAA');
  assert.equal((await eveCheck(bad, K.jwks, CLIENT, NOW)).err, 'bad-signature');
  assert.equal(charOf('CHARACTER:EVE:abc'), null);
  const tt = await ticketMake('s3cret', {char: 9001, exp: NOW + 120e3, jti: 'x'});
  assert.equal((await ticketRead('s3cret', tt, NOW)).char, 9001);
  assert.equal(await ticketRead('other', tt, NOW), null);
  assert.equal(await ticketRead('s3cret', tt, NOW + 121e3), null, 'an expired ticket');
  assert.equal(await ticketRead('s3cret', await ticketMake('s3cret', {char: 9001, exp: NOW + 3600e3, jti: 'x'}), NOW), null, 'a ticket longer than 120 s');
});

test('6. a room: join by role, single-use ticket, Viewer read only, numbered changes, catch-up or snapshot, Admin-only Remove all and Restore', () => {
  const [r, db] = mkRoom();
  const a = {}, m = {}, v = {}, x = {};
  assert.equal(r.join(a, tk(9001, 98000099), NOW).role, 'admin');
  assert.equal(r.join(m, tk(9002, 98000001), NOW).role, 'member', 'member through the corporation entry');
  assert.equal(r.join(x, tk(9003, 98000099), NOW).err, 'not-on-list');
  send(r, a, {t: 'acl', kind: 'char', id: 9004, role: 'viewer'}); const t1 = tk(9004, 98000099); assert.equal(r.join(v, t1, NOW).role, 'viewer');
  assert.equal(r.join({}, t1, NOW).err, 'ticket-used', 'a ticket opens one socket');
  assert.equal(send(r, v, {t: 'ops', id: 1, ops: [{op: 'sys+', id: J1}]}).me.e, 'viewer');
  assert.equal(send(r, v, {t: 'ops', id: 1, ops: [{op: 'pos', id: J1, at: [1, 1]}]}).me.e, 'viewer', 'a Viewer\'s pos refused');
  const o = send(r, m, {t: 'ops', id: 1, ops: [{op: 'sys+', id: J1}, {op: 'sys+', id: J2}, {op: 'link+', a: J1, b: J2}]});
  assert.equal(o.me.seq, 1); assert.equal(o.all.ops.length, 3);
  const q = send(r, m, {t: 'ops', id: 2, ops: [{op: 'sys', id: J1, f: {st: 'warning', tag: 'Camp', notes: 'two gates', who: 'Mk Pilot 9010'}}, {op: 'pos', id: J1, at: [40, 80], lock: true}]});
  assert.equal(q.me.seq, 2, 'status, tag, notes, who and pos from a Member');
  assert.deepEqual(r.view().pos[J1], {at: [40, 80], lock: true});
  assert.equal(send(r, m, {t: 'ops', id: 3, ops: [{op: 'clear'}]}).me.e, 'admin-only');
  assert.equal(send(r, m, {t: 'ops', id: 3, ops: [{op: 'sys+', id: J1}, {op: 'sys', id: J1, f: {who: 'z'.repeat(41)}}]}).me.e, 'bad-op', 'a bad op refuses the whole message');
  send(r, m, {t: 'ops', id: 4, ops: [{op: 'link', a: J1, b: J2, f: {mass: 'critical'}}]});
  const c = send(r, v, {t: 'hello', v: 2, since: 2});
  assert.equal(c.me.t, 'catchup'); assert.equal(c.me.logs.length, 1); assert.equal(c.me.acl, undefined, 'the list goes to Admins and Managers only');
  assert.equal(send(r, a, {t: 'hello', v: 2}).me.acl.length, 3);
  assert.equal(send(r, v, {t: 'hello', v: 2, since: 3}).me.logs.length, 0, 'up to date: an empty catch-up');
  assert.equal(send(r, v, {t: 'hello', v: 2}).me.t, 'snap');
  assert.equal(send(r, v, {t: 'hello', v: 1}).me.e, 'old-version', '107: proto 1 (pages before v2026.12.12.3) refused');
  const old = send(r, v, {t: 'hello', v: 9}); assert.equal(old.me.e, 'old-version'); assert.equal(old.close, true);
  send(r, a, {t: 'ops', id: 5, ops: [{op: 'clear'}]});
  assert.equal(Object.keys(r.S.sys).length, 0); assert.equal(Object.keys(r.S.pos).length, 0);
  assert.equal(send(r, m, {t: 'restore'}).me.e, 'admin-only');
  const back = send(r, a, {t: 'restore'});
  assert.equal(Object.keys(back.all.map.sys).length, 2, 'Restore brings the map back'); assert.equal(back.all.map.links[`${J1}-${J2}`].mass, 'critical');
  assert.equal(back.all.map.sys[J1].tag, 'Camp');
  // a fresh object on the same storage (a wake after hibernation) sees the same map, and still refuses a ticket already used
  const r2 = new Room(coreSql(db)); assert.equal(Object.keys(r2.S.sys).length, 2); assert.equal(r2.S.seq, r.S.seq); assert.equal(r2.meta.name, 'Test');
  assert.equal(r2.join({}, t1, NOW).err, 'ticket-used', 'single use survives a sleep');
});

test('7. the re-check closes a pilot who left the corporation; a list change closes the ones it removes; the change rate is capped', () => {
  const [r] = mkRoom(); const a = {}, m = {}, m2 = {};
  r.join(a, tk(9001, 1), NOW); r.join(m, tk(9002, 98000001), NOW); r.join(m2, tk(9003, 98000001), NOW);
  const big = Array.from({length: 200}, (_, i) => ({op: 'sys+', id: 31000100 + i}));
  assert.equal(send(r, m, {t: 'ops', id: 1, ops: big}).me.seq, 1);
  assert.equal(send(r, m, {t: 'ops', id: 2, ops: big.slice(0, 50)}).me.e, 'slow-down');
  assert.ok(send(r, m, {t: 'ops', id: 3, ops: big.slice(0, 50)}, NOW + 61e3).me.seq, 'the window moves on');
  const out = r.recheck(new Map([[9002, {corp: 98000555, alliance: 0}]]));
  assert.deepEqual(out.filter(o => o[1] === 'close').map(o => o[0]), [m]);
  const res = send(r, a, {t: 'acl', kind: 'char', id: 9003, role: 'blocked'});
  assert.equal(res.recheck, true); assert.equal(res.dir, true);
  assert.deepEqual(r.recheck(null).map(o => [o[0], o[1], o[2]]), [[m2, 'close', 'blocked']]);
  for(let i = 0; i < 240; i++) send(r, a, {t: 'here', pilots: []}, NOW + 200e3);
  assert.equal(send(r, a, {t: 'acl', kind: 'char', id: 9009, role: 'viewer'}, NOW + 200e3).me.e, 'slow-down', 'list changes count against the cap');
});

test('8. waking reads the snapshot plus at most COMPACT log rows', () => {
  const [r, db] = mkRoom(); const a = {}; r.join(a, tk(9001, 1), NOW);
  for(let i = 0; i < COMPACT + 30; i++) send(r, a, {t: 'ops', id: i, ops: [{op: 'sys+', id: 31000200 + (i % 50)}]}, NOW + i * 1000);
  const rows = db.prepare('SELECT COUNT(*) AS n FROM log WHERE seq > ?').get(JSON.parse(db.prepare("SELECT v FROM kv WHERE k = 'snap'").get().v).seq).n;
  assert.ok(rows <= COMPACT, `log rows to replay on wake: ${rows}`);
  const r2 = new Room(coreSql(db)); assert.deepEqual(r2.view(), r.view());
});

test('8a. pilots here are passed on, never stored, gone when the member leaves; Viewers are not tracked; only map systems', () => {
  const [r, db] = mkRoom(); const a = {}, v = {};
  r.join(a, tk(9001, 1), NOW); setEntry(r.acl, 'admin', {kind: 'char', id: 9004, role: 'viewer'}); r.join(v, tk(9004, 1), NOW);
  const o = send(r, a, {t: 'here', pilots: [{id: 9001, name: 'Mk Pilot 9001', sys: J1}, {id: 9002, name: 'Mk Pilot 9002', sys: K1}]});
  assert.equal(o.here, true, 'the Worker sends the merged list on its timer (107, H4)'); assert.equal(o.save, true, 'kept in the socket\'s attachment');
  assert.deepEqual(r.here().map(x => x.id), [9001], '107: a pilot this socket doesn\'t show (9002, not proven by its ticket) is dropped');
  assert.equal(send(r, v, {t: 'here', pilots: [{id: 9004, name: 'x', sys: J1}]}).me.e, 'viewer');
  assert.equal(send(r, a, {t: 'here', pilots: [{id: 9001, name: 'x', sys: 32000001}]}).me.e, 'bad-here', 'only map systems');
  assert.equal(send(r, a, {t: 'here', pilots: Array.from({length: 51}, (_, i) => ({id: 9100 + i, name: 'x', sys: J1}))}).me.e, 'bad-here', '50 at most');
  const all = db.prepare("SELECT group_concat(v) AS v FROM kv").get().v + db.prepare("SELECT group_concat(ops) AS v FROM log").get().v;
  assert.ok(!String(all).includes('Mk Pilot 9002'), 'not in storage or the change log');
  assert.equal(r.leave(a).here, true, 'the leaver had pilots: a send is due'); assert.equal(r.here().length, 0, 'gone when the member leaves');
});

const BMR = [{sig: 'BEX', to: 'ls', type: 'A239'}, {sig: 'FAY', to: 'c1-3', type: 'K162'}, {sig: 'HOP', to: 'ns', type: ''}, {sig: 'KIP', to: '', type: 'K162'}];
test('111. bookmarks: a list a system, replaced whole, stamped by the server; gone with its system, Remove all and after 24 hours', () => {
  const S = blank(), H = 3600e3; apply(S, check({op: 'sys+', id: J1}), NOW);
  assert.deepEqual(apply(S, check({op: 'bm', sys: J1, rows: BMR}), NOW), {op: 'bm', sys: J1, rows: BMR, t: NOW}, 'sent on with the server\'s time');
  apply(S, check({op: 'bm', sys: J1, rows: BMR.slice(0, 1)}), NOW + H);
  assert.deepEqual(S.bms[J1], {t: NOW + H, rows: BMR.slice(0, 1)}, 'the next paste replaces it');
  apply(S, check({op: 'bm', sys: J1, rows: BMR, t: NOW}), NOW + 2 * H);
  assert.equal(S.bms[J1].t, NOW, 'an undo keeps the time of the list it brings back');
  apply(S, check({op: 'bm', sys: J1, rows: BMR, t: NOW + 99 * H}), NOW + 2 * H);
  assert.equal(S.bms[J1].t, NOW + 2 * H, 'never a time ahead of the server');
  assert.equal(apply(S, check({op: 'bm', sys: J1, rows: BMR, t: NOW - 23 * H}), NOW + 2 * H), 'too-old');
  assert.equal(apply(S, check({op: 'bm', sys: J2, rows: BMR}), NOW), 'no-such-system');
  assert.deepEqual(apply(S, check({op: 'bm-', sys: J1}), NOW), {op: 'bm-', sys: J1}); assert.equal(S.bms[J1], undefined);
  assert.equal(apply(S, check({op: 'bm-', sys: J1}), NOW), 'no-such-list');
  apply(S, check({op: 'bm', sys: J1, rows: BMR}), NOW); apply(S, check({op: 'sys-', id: J1}), NOW); assert.deepEqual(S.bms, {}, 'removed with its system');
  apply(S, check({op: 'sys+', id: J1}), NOW); apply(S, check({op: 'bm', sys: J1, rows: BMR}), NOW); apply(S, check({op: 'clear'}), NOW); assert.deepEqual(S.bms, {}, 'Remove all');
  const F = blank(); for(let i = 0; i <= 200; i++){ apply(F, check({op: 'sys+', id: 31000001 + i}), NOW); const r = apply(F, check({op: 'bm', sys: 31000001 + i, rows: BMR}), NOW); assert.equal(r === 'map-full', i === 200, 'system ' + (i + 1)); }
  assert.equal(apply(F, check({op: 'bm', sys: 31000001, rows: BMR}), NOW).t, NOW, 'a full map still takes a new paste for a system it has');
  assert.notEqual(apply(F, check({op: 'bm', sys: 31000201, rows: BMR}), NOW + 24 * H), 'map-full', 'lists past 24 hours make room');
});

test('111. bookmarks: anything that isn\'t letters, a destination and a type is refused whole', () => {
  const ok = {sig: 'ABC', to: 'c2', type: 'D382'}, no = (rows, extra = {}) => check({op: 'bm', sys: J1, rows, ...extra});
  assert.ok(no([ok]));
  for(const [what, rows] of [['4 letters', [{...ok, sig: 'ABCD'}]], ['lower case', [{...ok, sig: 'abc'}]], ['an unknown destination', [{...ok, to: 'c7'}]], ['a bad type', [{...ok, type: 'D38'}]], ['the label', [{...ok, label: '.2 ABC C2'}]],
    ['neither destination nor type', [{sig: 'ABC', to: '', type: ''}]], ['one bad among good', [ok, {...ok, sig: 'X'}]], ['the same letters twice', [ok, ok]], ['nothing', []], ['51', Array.from({length: 51}, (_, i) => ({...ok, sig: 'A' + String.fromCharCode(65 + i % 26) + String.fromCharCode(65 + (i / 26 | 0))}))], ['no list', 'ABC']])
    assert.equal(no(rows), null, what);
  assert.equal(no([ok], {note: 'x'}), null, 'an unknown part'); assert.equal(no([ok], {t: 'now'}), null, 'a time that isn\'t one'); assert.equal(check({op: 'bm', sys: 1, rows: [ok]}), null, 'not a map system');
});

test('111. bookmarks on a map: kept through a sleep with their time, refused from a Viewer, never handed out after 24 hours', () => {
  const [r, db] = mkRoom(), H = 3600e3, a = {}, v = {}; setEntry(r.acl, 'admin', {kind: 'char', id: 9003, role: 'viewer'}); r.put('acl', r.acl);
  r.join(a, tk(9001, 0), NOW); send(r, a, {t: 'hello', v: 3}); r.join(v, tk(9003, 0), NOW); send(r, v, {t: 'hello', v: 3});
  assert.equal('bms' in send(r, a, {t: 'hello', v: 3}).me.map, false, 'no list: the map\'s answer is what it was');
  send(r, a, {t: 'ops', id: 1, ops: [{op: 'sys+', id: J1}]});
  assert.equal(send(r, v, {t: 'ops', id: 1, ops: [{op: 'bm', sys: J1, rows: BMR}]}).me.e, 'viewer');
  assert.equal(send(r, a, {t: 'ops', id: 2, ops: [{op: 'bm', sys: J1, rows: BMR}]}).all.ops[0].t, NOW);
  const w = new Room(coreSql(db)), b = {}; assert.deepEqual(w.S.bms[J1], {t: NOW, rows: BMR}, 'after a sleep, with its own time');
  w.join(b, tk(9001, 0), NOW + 23 * H); assert.deepEqual(send(w, b, {t: 'hello', v: 3}, NOW + 23 * H).me.map.bms[J1].t, NOW);
  const c = {}; w.join(c, tk(9001, 0), NOW + 24 * H); assert.equal('bms' in send(w, c, {t: 'hello', v: 3}, NOW + 24 * H).me.map, false, 'a quiet map, a day later');
});

test('4a. the directory: a list change updates it, Blocked isn\'t listed, removing an entry or deleting the map drops it', () => {
  const s = coreSql(); dirInit(s);
  const A = 'a'.repeat(64), B = 'b'.repeat(64);
  dirPut(s, A, 'Home chain', [{kind: 'char', id: 9001, role: 'admin'}, {kind: 'corp', id: 98000001, role: 'member'}, {kind: 'char', id: 9002, role: 'blocked'}]);
  dirPut(s, B, 'Other', [{kind: 'char', id: 9001, role: 'admin'}, {kind: 'alliance', id: 99000001, role: 'viewer'}]);
  assert.deepEqual(dirMine(s, {char: 9001, corp: 0, alliance: 0}).map(x => x.id).sort(), [A, B]);
  assert.deepEqual(dirMine(s, {char: 9003, corp: 98000001, alliance: 99000001}).map(x => x.name).sort(), ['Home chain', 'Other']);
  assert.deepEqual(dirMine(s, {char: 9002, corp: 98000099, alliance: 0}), [], 'a Blocked entry isn\'t listed');
  dirPut(s, A, 'Home chain', [{kind: 'char', id: 9001, role: 'admin'}]);
  assert.deepEqual(dirMine(s, {char: 9003, corp: 98000001, alliance: 0}), [], 'removed from the list, gone from mine');
  dirDrop(s, B);
  assert.deepEqual(dirMine(s, {char: 9001, corp: 0, alliance: 0}).map(x => x.id), [A], 'a deleted map is dropped');
  assert.equal(dirPut(s, 'not-an-id', 'x', []), false);
});

test('9. build queue 095: seven life values and `lt`; a life without a time clears it (107: proto 1 refused)', async () => {
  const {PROTO} = await import('../core/rules.mjs');
  assert.equal(PROTO, 3, '107');
  for(const v of ['lt2d', 'lt1d', 'lt16h', 'lt12h', 'lt4h5', 'eol', 'lt1h']) assert.equal(check({op: 'link', a: J1, b: J2, f: {life: v, lt: NOW}}).f.life, v, v);
  assert.equal(check({op: 'link', a: J1, b: J2, f: {life: 'lt3h'}}), null, 'an unknown life value');
  assert.equal(check({op: 'link', a: J1, b: J2, f: {life: 'lt16h', lt: Date.now()}}).f.lt > 0, true, 'lt kept');
  assert.equal(check({op: 'link', a: J1, b: J2, f: {life: 'lt16h', lt: Date.now() + 600e3}}), null, 'lt past the 2-minute slack refused');
  assert.equal(check({op: 'link', a: J1, b: J2, f: {life: 'lt16h', lt: 1.5}}), null, 'lt not a whole number refused');
  assert.equal(check({op: 'link', a: J1, b: J2, f: {life: 'eol'}}).f.lt, '', 'D16: a life with no time clears the stored one');
  assert.equal(check({op: 'link', a: J1, b: J2, f: {mass: 'critical'}}).f.lt, undefined, 'no life, lt untouched');
  const S = blank();
  apply(S, check({op: 'sys+', id: J1}), NOW); apply(S, check({op: 'sys+', id: J2}), NOW); apply(S, check({op: 'link+', a: J1, b: J2}), NOW);
  apply(S, check({op: 'link', a: J1, b: J2, f: {life: 'lt16h', lt: NOW}}), NOW);
  assert.deepEqual(S.links[`${J1}-${J2}`], {life: 'lt16h', lt: NOW});
  apply(S, check({op: 'link', a: J1, b: J2, f: {life: 'eol'}}), NOW);
  assert.deepEqual(S.links[`${J1}-${J2}`], {life: 'eol'}, 'D16: the old time is gone with a life set without one');
  // 107: proto 1 is refused at hello (pages before v2026.12.12.3), so its translation went; a life without a time still clears lt
  const [r] = mkRoom(), a = {};
  r.join(a, tk(9001, 98000099), NOW);
  assert.equal(send(r, a, {t: 'hello', v: 1}).me.e, 'old-version');
  send(r, a, {t: 'hello', v: 2});
  send(r, a, {t: 'ops', id: 1, ops: [{op: 'sys+', id: J1}, {op: 'sys+', id: J2}, {op: 'link+', a: J1, b: J2, f: {life: 'lt16h', lt: NOW}}]});
  assert.equal(r.view().links[`${J1}-${J2}`].lt, NOW, 'the stored map keeps lt');
  const old = send(r, a, {t: 'ops', id: 2, ops: [{op: 'link', a: J1, b: J2, f: {life: 'eol'}}]});
  assert.deepEqual(r.view().links[`${J1}-${J2}`], {life: 'eol'}, 'D16: a life with no time clears lt on the server');
  assert.deepEqual(old.all.ops[0].f, {life: 'eol', lt: ''}, 'and every tab is told to clear it');
});
