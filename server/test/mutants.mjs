// Mutants (build queue 089, plan section 9): each is a small break in the server's code that the tests must catch. Copies server/ into a
// temporary folder, breaks one thing, runs the tests there and expects a failure. Run from the repo root: node server/test/mutants.mjs
// (run_checks.py runs it as a fast step). Prints one line per mutant and "MUTANTS: N caught, 0 survived" when every one is caught.
import {cpSync, mkdtempSync, readFileSync, writeFileSync, rmSync, readdirSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
import {tmpdir} from 'node:os';
import {join, dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
const SERVER = join(dirname(fileURLToPath(import.meta.url)), '..');
const MUTANTS = [
  ['Blocked no longer wins', 'core/acl.mjs', "if(e.role === 'blocked') return 'blocked';", "if(e.role === 'blocked') continue;"],
  ["a field cleared with '' not cleared", 'core/map.mjs', "if(v === '') delete o[k]; else o[k] = v;", 'o[k] = v;'],
  ['the aud check removed', 'core/auth.mjs', "if(!aud.includes(clientId) || !aud.includes('EVE Online')) return {err: 'bad-audience'};", ''],
  ['a 401-character note accepted', 'core/rules.mjs', 'NOTES_MAX = 400', 'NOTES_MAX = 401'],
  ["a Viewer's pos accepted", 'core/room.mjs', "if(s.role === 'viewer') return {me: {t: 'err', e: 'viewer', id: m.id}};", ''],
  ['the directory still listing a map after its entry was removed', 'core/directory.mjs', "  sql.run('DELETE FROM entry WHERE map = ?', map);\n  for(", '  for('],
  ['the rate cap removed', 'core/room.mjs', "if(s.win.length + n > OPS_PER_MIN) return false;", ''],
  ['ES256 accepted with an RSA key', 'core/auth.mjs', "if(h.alg === 'RS256' && jwk.kty === 'RSA') return", "if((h.alg === 'RS256' || h.alg === 'ES256') && jwk.kty === 'RSA') return"],
  ['a spent ticket forgotten after a sleep', 'core/room.mjs', "if(this.sql.all('SELECT jti FROM used WHERE jti = ?', tk.jti).length) return false;", "if((this.mem = this.mem || new Set()).has(tk.jti)) return false; this.mem.add(tk.jti);"],
  ['another Origin let through', 'worker.mjs', "if(req.headers.get('Origin') !== env.ORIGIN)", 'if(false)'],
  ['a WebSocket ticket not checked', 'worker.mjs', "if(!tk) return json(env, 401, {err: 'bad-ticket'});   // refused before", "if(false) return json(env, 401, {err: 'bad-ticket'});   // refused before"],
  ['pilots here written to storage', 'core/room.mjs', '      s.here = P;\n', "      s.here = P; this.put('here', P);\n"],
  ['092: a non-boolean on kept', 'core/room.mjs', "if(typeof x.on === 'boolean') p.on = x.on;", 'if(x.on !== undefined) p.on = x.on;'],
  ['092: no clock slack (at must not be ahead at all)', 'core/rules.mjs', 'HERE_AT_AHEAD = 120e3', 'HERE_AT_AHEAD = 0'],
  ['092: too much clock slack', 'core/rules.mjs', 'HERE_AT_AHEAD = 120e3', 'HERE_AT_AHEAD = 600e3'],
  ['092: an at older than an hour kept', 'core/room.mjs', 'x.at > now - HERE_AT_PAST && ', ''],
  ['092: the last sender wins, whatever its at', 'core/room.mjs', "if(!y || at(x) > at(y) || (at(x) === at(y) && !(typeof y.on === 'boolean' && typeof x.on !== 'boolean'))) out.set(x.id, x);", 'out.set(x.id, x);'],
  ['092: a tie to the later, whatever it knows', 'core/room.mjs', "(at(x) === at(y) && !(typeof y.on === 'boolean' && typeof x.on !== 'boolean'))", '(at(x) === at(y))'],
  ['092: a tie to the earlier', 'core/room.mjs', "(at(x) === at(y) && !(typeof y.on === 'boolean' && typeof x.on !== 'boolean'))", "(at(x) === at(y) && typeof x.on === 'boolean' && typeof y.on !== 'boolean')"],
  ['the list sent to a Viewer', 'core/room.mjs', "const mine = s.role === 'admin' || s.role === 'manager' ? this.acl : undefined", 'const mine = this.acl'],
  ['095: lt refused', 'core/rules.mjs', "lt: (v) => v === '' || (Number.isInteger(v) && v > 0 && v <= Date.now() + HERE_AT_AHEAD) ? v : null,", "lt: (v) => v === '' ? v : null,"],
  ['107: no translation for proto 2', 'core/rules.mjs', "if(!(ver < PROTO) || !m || typeof m !== 'object') return m;", 'return m;'],
  ['095: every socket sent the same version', 'worker.mjs', 'const v = s.ver || PROTO;', 'const v = PROTO;'],
  ['095 (D16): a life without a time keeps the old lt', 'core/map.mjs', "if(o.f && o.f.life !== undefined && o.f.lt === undefined) o.f = {...o.f, lt: ''};", ''],
  // 111 (a system's bookmarks)
  ['111: the page\'s clock trusted', 'core/map.mjs', 'op.t !== undefined && op.t <= now ? op.t : now', 'op.t !== undefined ? op.t : now'],
  ['111: an undo made a fresh list', 'core/map.mjs', 'op.t !== undefined && op.t <= now ? op.t : now', 'now'],
  ['111: the label let through', 'core/rules.mjs', ' && Object.keys(r).length === 3', ''],
  ['111: a removed system\'s bookmarks kept', 'core/map.mjs', ' delete S.bms[op.id];', ''],
  ['111: no limit on the systems with a list', 'core/map.mjs', "if(!S.bms[op.sys] && Object.keys(S.bms).length >= BM_SYS) return 'map-full';", ''],
  ['111: a day-old list handed out on a quiet map', 'core/room.mjs', '      bmOld(this.S, now);   // 111', '      // 111'],
  ['111: bms in every answer, a list or not', 'core/room.mjs', '...(Object.keys(bms).length ? {bms} : {})', 'bms'],
  // 096 (the counts, the usage and the caps)
  ["096: no per-character cap", "worker.mjs", "if(c.body.mine >= caps.perChar)", "if(false)"],
  ["096: no server-wide cap", "worker.mjs", "if(c.body.all >= caps.all)", "if(false)"],
  ["096: a Manager entry counts toward the cap", "core/directory.mjs", "e.role === 'admin' ? 'admin' : 'other'", "'admin'"],
  ["096: /admin for anyone", "worker.mjs", "if(!ownOf(tk).some(o => ad.has(o.char))) return", "if(false) return"],
  ["096: /admin by the first character only", "worker.mjs", "if(!ownOf(tk).some(o => ad.has(o.char))) return", "if(!ad.has(tk.char)) return"],
  ["096: stale rows kept", "core/directory.mjs", "  sql.run('DELETE FROM live WHERE at < ?', now - LIVE_STALE_MS);\n", ""],
  ["096: a deleted map still counted", "core/directory.mjs", " sql.run('DELETE FROM live WHERE map = ?', map); } return true; }", " } return true; }"],
  ["096: a leave not told", "worker.mjs", "if(l.here) await this.hereSoon(); await this.live(); }   // 107: who at once", "if(l.here) await this.hereSoon(); }   // 107: who at once"],
  ["096: a hello not told", "worker.mjs", "if(r.recheck || (r.me && (r.me.t === 'snap' || r.me.t === 'catchup'))) await this.live();", "if(r.recheck) await this.live();"],
  ["096: a list change not told", "worker.mjs", "if(r.recheck || (r.me && (r.me.t === 'snap' || r.me.t === 'catchup'))) await this.live();", "if(r.me && (r.me.t === 'snap' || r.me.t === 'catchup')) await this.live();"],
  ["096: told on every turn of the alarm", "worker.mjs", "      await this.live(true);\n    }\n    await this.alarmSet();", "    }\n    await this.live(true);\n    await this.alarmSet();"],
  ["096: the hourly report left out", "worker.mjs", "      await this.live(true);\n", ""],
  ["096: told when nothing changed", "worker.mjs", "if(!hourly && n === this.liveSent) return;", ""],
  ["096: a failed report counted as told", "worker.mjs", "catch(e){ this.liveSent = null; }", "catch(e){ }"],
  ["096: more characters than connections refused", "core/directory.mjs", "pilots > SHARE_MAX * socks", "pilots > socks"],
  ["096: GB-s without the 128 MB", "core/usage.mjs", "/ 1e6 * GB_128", "/ 1e6"],
  ["096: messages counted one to one", "core/usage.mjs", "(g.dimensions.type === 'hibernation' ? WS_PER_REQ : 1)", "1"],
  ["096: storage from the older dataset", "core/usage.mjs", "set: 'durableObjectsSqlStorageGroups'", "set: 'durableObjectsStorageGroups'"],
  ["096: storage of one class only", "core/usage.mjs", "reduce((a, x) => a + x[1], 0)", "reduce((a, x) => Math.max(a, x[1]), 0)"],
  ["096: Cloudflare's words passed on", "core/usage.mjs", "? 'usage-field' : 'usage-refused'", "? b.errors[0].message : 'usage-refused'"],
  ["096: one refused dataset takes all", "core/usage.mjs", "if(got.every(g => !Array.isArray(g)))", "if(got.some(g => !Array.isArray(g)))"],
  // 107 (delivery 4a, plan section 9 S1-S18)
  ['107 S1: a bad token kept', 'worker.mjs', "vs.forEach((v, i) => { if(v.err) bad.push(i); else if(!seen.has(v.char)){", "vs.forEach((v, i) => { if(v.err){ bad.push(i); good.push({char: 9999, name: 'x'}); } else if(!seen.has(v.char)){"],
  ['107 S2: {token} refused', 'worker.mjs', "const L = Array.isArray(b.tokens) ? b.tokens : b.token !== undefined ? [b.token] : null;", "const L = Array.isArray(b.tokens) ? b.tokens : null;"],
  ['107 S3: the ticket cap left at 2,048', 'core/auth.mjs', 'TICKET_LEN = 4096', 'TICKET_LEN = 2048'],
  ['107 S4: an unlisted or Blocked character shown', 'core/room.mjs', 'const ok = want.filter(o => canJoin(o.role));', 'const ok = want;'],
  ['107 S5: refused when any shared one is Blocked', 'core/room.mjs', 'const ok = want.filter(o => canJoin(o.role));', "const ok = want.some(o => o.role === 'blocked') ? [] : want.filter(o => canJoin(o.role));"],
  ['107 S6: sharing none ignores the first', 'core/room.mjs', '      if(!want.length) want = [s.own[0]];\n', ''],
  ['107 S7: the role from the first shown only', 'core/room.mjs', 's.role = S.length ? S.reduce((b, o) => rank(o.role) > rank(b) ? o.role : b, S[0].role) : null;', 's.role = S.length ? S[0].role : null;'],
  ['107 S8: tracked by the socket\'s role, not each character\'s', 'core/room.mjs', 'const mine = new Map(s.own.filter(o => s.shown.includes(o.char) && tracked(o.role))', 'const mine = new Map(s.own.filter(o => s.shown.includes(o.char) && tracked(s.role))'],
  ['107 S9: no ownership check on pilots here', 'core/room.mjs', 'if(!mine.has(x.id)) continue;', ''],
  ['107 S9: the sent name kept', 'core/room.mjs', 'const p = {id: x.id, name: mine.get(x.id), sys: x.sys};', "const p = {id: x.id, name: typeof x.name === 'string' ? x.name : mine.get(x.id), sys: x.sys};"],
  ['107 S10: who in join order', 'core/room.mjs', 'return [...seen].map(([id, name]) => ({id, name})).sort(byId);', 'return [...seen].map(([id, name]) => ({id, name}));'],
  ['107 S10: pilots here in join order', 'core/room.mjs', 'return [...out.values()].sort(byId);', 'return [...out.values()];'],
  ['107 S11: pilots here sent on every message', 'worker.mjs', 'if(this.hereAt === null || now - this.hereAt >= HERE_FLUSH_MS){ this.hereSend(now); return; }', 'this.hereSend(now); return;'],
  ['107 S11: the waiting send on setTimeout', 'worker.mjs', 'this.herePend = true; await this.alarmSet();', 'this.herePend = true; setTimeout(() => this.hereSend(Date.now()), 0);'],
  ['107 S12: a smaller shown set not saved', 'core/room.mjs', "if(gone || (s.here || []).length !== n) out.push([sock, 'shown']);", ''],
  ['107 S13: one affiliation call, cut at 1,000', 'worker.mjs', 'for(let i = 0; i < ids.length; i += AFF_MAX){', 'for(let i = 0; i < Math.min(ids.length, 1); i += AFF_MAX){'],
  ['107 S14: /delete by the first character only', 'worker.mjs', "if(!ownOf(tk).some(o => roleOf(this.room.acl, o) === 'admin'))", "if(roleOf(this.room.acl, tk) !== 'admin')"],
  ['107 S14: /maps by the first character only', 'worker.mjs', 'const by = ownOf(tk).find(o => creators(env).has(o.char));', 'const by = [tk].find(o => creators(env).has(o.char));'],
  ['107 S15: proto 2 sent the ship', 'core/rules.mjs', "if(m.t === 'here') return {...m, here: noShip(m.here)};", ''],
  ['107 S16: you sent to everyone', 'worker.mjs', 'if(r.me) this.toMe(ws, r.me);', "if(r.me){ this.toMe(ws, r.me); if(r.me.you) this.toAll({t: 'who', who: this.room.who(), you: r.me.you}); }"],
  ['107 S17: own stored', 'core/room.mjs', '    this.socks.set(sock, s);\n    return {role: s.role, state: s};', "    this.socks.set(sock, s); this.put('own', own);\n    return {role: s.role, state: s};"],
  ['107 S18: any ship kept', 'core/room.mjs', 'if(shipOk(x.ship)) p.ship = x.ship;', 'if(x.ship !== undefined) p.ship = x.ship;'],
];
let caught = 0, survived = 0;
for(const [what, file, from, to] of MUTANTS){
  const dir = mkdtempSync(join(tmpdir(), 'tv-mutant-'));
  try{
    cpSync(SERVER, dir, {recursive: true});
    const f = join(dir, file), src = readFileSync(f, 'utf8');
    if(!src.includes(from)){ console.log(`MUTANT NOT APPLIED (the code moved): ${what}`); survived++; continue; }
    writeFileSync(f, src.replace(from, to));
    const tests = readdirSync(join(dir, 'test')).filter(n => n.endsWith('.test.mjs')).map(n => join(dir, 'test', n));
    const r = spawnSync(process.execPath, ['--test', '--disable-warning=ExperimentalWarning', ...tests], {encoding: 'utf8', timeout: 120e3});
    if(r.status !== 0){ caught++; console.log(`caught: ${what}`); } else { survived++; console.log(`SURVIVED: ${what}`); }
  }finally{ rmSync(dir, {recursive: true, force: true}); }
}
console.log(`MUTANTS: ${caught} caught, ${survived} survived`);
process.exit(survived ? 1 : 0);
