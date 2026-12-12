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
  ['ES256 accepted with an RSA key', 'core/auth.mjs', "if(h.alg === 'RS256' && jwk.kty === 'RSA'){", "if((h.alg === 'RS256' || h.alg === 'ES256') && jwk.kty === 'RSA'){"],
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
  ['095: no translation for proto 1', 'core/rules.mjs', "if(!(ver < PROTO) || !m || typeof m !== 'object') return m;", 'return m;'],
  ['095: a new value rounded down for proto 1 (< 16 h read as EOL)', 'core/rules.mjs', "lt16h: 'lt1d', lt2d", "lt16h: 'eol', lt2d"],
  ['095: lt kept for proto 1', 'core/rules.mjs', 'const o = {...f}; delete o.lt;', 'const o = {...f};'],
  ['095: every socket sent the same version', 'worker.mjs', 'const v = s.ver || PROTO;', 'const v = PROTO;'],
  ['095 (D16): a life without a time keeps the old lt', 'core/map.mjs', "if(o.f && o.f.life !== undefined && o.f.lt === undefined) o.f = {...o.f, lt: ''};", ''],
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
