// Your maps (build queue 089, plan section 4a; the owner, Q4: "if they log in with a character and it's on an access list, show the map as an
// option"): one table, entry (kind, id, map, name), holding every access-list entry that isn't Blocked and the map it lets in. A map's object
// replaces its rows after every list change and drops them when the map is deleted. Storage is any {exec, all, run}.
import {KINDS} from './acl.mjs';
import {mapName, SHARE_MAX} from './rules.mjs';
export const MINE_MAX = 100;
export const MAP_ID_RX = /^[0-9a-f]{64}$/;
// 096 (roadmap/admin-dash-plan.md, D7): each open map's object says how many sockets and characters it has, as plain numbers, never who. The
// whole count each time, so any report corrects a missed one; 0 sockets drops the row; a row not reported for LIVE_STALE_MS (the hourly
// re-check plus slack) is dropped as gone, which covers a restart that closed sockets without telling the object
export const LIVE_STALE_MS = 75 * 60e3, LIVE_MAX = 100000;
// 096 (D16-D19; the owner: "20 (Recommended)", "Yes, 500 (Recommended)", "No, same caps for everyone (Recommended)"): the most maps one
// character may be an Admin of when it makes one, and the most on the server; the Worker's vars MAPS_PER_CHAR / MAPS_MAX change them
export const CAP_PER_CHAR = 20, CAP_ALL = 500;
export function dirInit(sql){
  sql.exec('CREATE TABLE IF NOT EXISTS entry (kind TEXT NOT NULL, id INTEGER NOT NULL, map TEXT NOT NULL, name TEXT NOT NULL)');
  sql.exec('CREATE INDEX IF NOT EXISTS entry_who ON entry (kind, id)');
  sql.exec('CREATE INDEX IF NOT EXISTS entry_map ON entry (map)');
  sql.exec('CREATE TABLE IF NOT EXISTS live (map TEXT PRIMARY KEY, socks INTEGER NOT NULL, pilots INTEGER NOT NULL, at INTEGER NOT NULL)');
  // the entry's role, for the per-character cap; rows written before this column have none until their map's list next changes
  if(!sql.all('PRAGMA table_info(entry)').some(c => c.name === 'role')) sql.exec('ALTER TABLE entry ADD COLUMN role TEXT');
}
const cnt = (n) => Number.isInteger(n) && n >= 0 && n <= LIVE_MAX;
export function dirLive(sql, map, socks, pilots, now){
  if(typeof map !== 'string' || !MAP_ID_RX.test(map) || !cnt(socks) || !cnt(pilots) || pilots > SHARE_MAX * socks) return false;   // 107: one socket shows up to SHARE_MAX characters
  if(socks === 0) sql.run('DELETE FROM live WHERE map = ?', map);
  else sql.run('INSERT OR REPLACE INTO live (map, socks, pilots, at) VALUES (?, ?, ?, ?)', map, socks, pilots, now);
  return true;
}
// what /admin shows: maps open, sockets and characters on them, maps in all
export function dirStats(sql, now){
  sql.run('DELETE FROM live WHERE at < ?', now - LIVE_STALE_MS);
  const r = sql.all('SELECT COUNT(*) AS n, COALESCE(SUM(socks), 0) AS s, COALESCE(SUM(pilots), 0) AS p FROM live')[0];
  return {live: Number(r.n), socks: Number(r.s), pilots: Number(r.p), maps: mapsAll(sql)};
}
const mapsAll = (sql) => Number(sql.all('SELECT COUNT(DISTINCT map) AS n FROM entry')[0].n);
// what /maps asks before making one: how many maps this character is an Admin of, and how many there are
export function dirCount(sql, char){
  const mine = Number.isInteger(char) && char > 0 ? Number(sql.all("SELECT COUNT(DISTINCT map) AS n FROM entry WHERE kind = 'char' AND id = ? AND role = 'admin'", char)[0].n) : 0;
  return {mine, all: mapsAll(sql)};
}
export function capsOf(env){
  const n = (v, d) => { const x = Number(v); return Number.isInteger(x) && x > 0 ? x : d; };
  return {perChar: n(env && env.MAPS_PER_CHAR, CAP_PER_CHAR), all: n(env && env.MAPS_MAX, CAP_ALL)};
}
export function dirPut(sql, map, name, acl){
  if(!MAP_ID_RX.test(map) || !Array.isArray(acl)) return false;
  const nm = mapName(name) || 'Shared map';
  sql.run('DELETE FROM entry WHERE map = ?', map);
  for(const e of acl) if(e && KINDS.includes(e.kind) && Number.isInteger(e.id) && e.id > 0 && e.role !== 'blocked') sql.run('INSERT INTO entry (kind, id, map, name, role) VALUES (?, ?, ?, ?, ?)', e.kind, e.id, map, nm, e.role === 'admin' ? 'admin' : 'other');
  return true;
}
export function dirDrop(sql, map){ if(MAP_ID_RX.test(map)){ sql.run('DELETE FROM entry WHERE map = ?', map); sql.run('DELETE FROM live WHERE map = ?', map); } return true; }
// who: {char, corp, alliance}, or (107) {own: [{char, corp, alliance}, ...]}: the maps any of them is let into, each once
export function dirMine(sql, who){
  const out = new Map(), L = who && Array.isArray(who.own) && who.own.length ? who.own : [who];
  const q = [];
  for(const o of L) if(o) q.push(['char', o.char], ['corp', o.corp], ['alliance', o.alliance]);
  const seen = new Set();
  for(const [kind, id] of q){
    if(!(Number.isInteger(id) && id > 0) || seen.has(kind + id)) continue;
    seen.add(kind + id);
    for(const r of sql.all('SELECT map, name FROM entry WHERE kind = ? AND id = ?', kind, id)){ if(out.size >= MINE_MAX) break; out.set(r.map, r.name); }
  }
  return [...out].map(([id, name]) => ({id, name}));
}
