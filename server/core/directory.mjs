// Your maps (build queue 089, plan section 4a; the owner, Q4: "if they log in with a character and it's on an access list, show the map as an
// option"): one table, entry (kind, id, map, name), holding every access-list entry that isn't Blocked and the map it lets in. A map's object
// replaces its rows after every list change and drops them when the map is deleted. Storage is any {exec, all, run}.
import {KINDS} from './acl.mjs';
import {mapName} from './rules.mjs';
export const MINE_MAX = 100;
export const MAP_ID_RX = /^[0-9a-f]{64}$/;
export function dirInit(sql){
  sql.exec('CREATE TABLE IF NOT EXISTS entry (kind TEXT NOT NULL, id INTEGER NOT NULL, map TEXT NOT NULL, name TEXT NOT NULL)');
  sql.exec('CREATE INDEX IF NOT EXISTS entry_who ON entry (kind, id)');
  sql.exec('CREATE INDEX IF NOT EXISTS entry_map ON entry (map)');
}
export function dirPut(sql, map, name, acl){
  if(!MAP_ID_RX.test(map) || !Array.isArray(acl)) return false;
  const nm = mapName(name) || 'Shared map';
  sql.run('DELETE FROM entry WHERE map = ?', map);
  for(const e of acl) if(e && KINDS.includes(e.kind) && Number.isInteger(e.id) && e.id > 0 && e.role !== 'blocked') sql.run('INSERT INTO entry (kind, id, map, name) VALUES (?, ?, ?, ?)', e.kind, e.id, map, nm);
  return true;
}
export function dirDrop(sql, map){ if(MAP_ID_RX.test(map)) sql.run('DELETE FROM entry WHERE map = ?', map); return true; }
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
