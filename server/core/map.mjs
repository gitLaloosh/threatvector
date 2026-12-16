// One shared map's state (build queue 089, from the research prototype). The server numbers every change on arrival (never the members'
// clocks) and applies it per field, last to arrive wins. Removals are explicit ops and leave a removal record so an edit made against an older
// copy can't bring the item back; only an explicit add ("sys+" / "link+") does. The snapshot holds no authors (DLA 9.5).
import {SYS_MAX, LINK_MAX, SIG_ROWS, SIG_TOTAL, SYS_F, LINK_F, END_F, SIG_F, POS_F, BM_SYS, BM_MS, sysOk, sigIdOk, bmRows, fields} from './rules.mjs';
export const lk = (a, b) => a < b ? `${a}-${b}` : `${b}-${a}`;
export const GONE_MS = 72 * 3600e3;   // removal records kept 72 h (panel review)
export function blank(){ return {seq: 0, sys: {}, links: {}, sigs: {}, ends: {}, pos: {}, bms: {}, gone: {}}; }
function sigCount(S){ let n = 0; for(const r of Object.values(S.sigs)) n += Object.keys(r).length; return n; }
// 095 (D16): a life written without when it was set clears the old time (a proto-1 page never sends one), so a stale time never counts down a new value
function lifeLt(o){ if(o.f && o.f.life !== undefined && o.f.lt === undefined) o.f = {...o.f, lt: ''}; return o; }
function put(o, f){ for(const [k, v] of Object.entries(f)) if(v === '') delete o[k]; else o[k] = v; }   // '' clears: the clear travels
// apply one op (already shape-checked by check()) to S; returns the op as stored and sent on, or an error string. now: the server's clock.
export function apply(S, op, now){
  const g = (k) => S.gone[k] && now - S.gone[k] < GONE_MS;
  S.pos = S.pos || {}; S.bms = S.bms || {};
  switch(op.op){
    case 'sys+': {   // add a system (a jump, or + Add): brings back a removed one
      if(!S.sys[op.id]){ if(Object.keys(S.sys).length >= SYS_MAX) return 'map-full'; S.sys[op.id] = {}; }
      delete S.gone['s' + op.id];
      if(op.f) put(S.sys[op.id], op.f);
      return op;
    }
    case 'sys': {   // edit fields of a system that exists; an edit to a removed or unknown one is dropped
      if(!S.sys[op.id] || g('s' + op.id)) return 'no-such-system';
      put(S.sys[op.id], op.f);
      return op;
    }
    case 'pos': {   // where a system sits and its lock (the owner, Q5: "Share it")
      if(!S.sys[op.id] || g('s' + op.id)) return 'no-such-system';
      const p = (S.pos[op.id] = S.pos[op.id] || {});
      put(p, Object.fromEntries(['at', 'lock'].filter(k => k in op).map(k => [k, op[k]])));
      if(!Object.keys(p).length) delete S.pos[op.id];
      return op;
    }
    case 'sys-': {   // remove a system, its connections, signatures, ends and place
      if(!S.sys[op.id]) return 'no-such-system';
      delete S.sys[op.id]; delete S.sigs[op.id]; delete S.pos[op.id]; delete S.bms[op.id]; S.gone['s' + op.id] = now;
      for(const k of Object.keys(S.links)){ const [a, b] = k.split('-').map(Number); if(a === op.id || b === op.id){ delete S.links[k]; delete S.ends[k]; S.gone['l' + k] = now; } }
      return op;
    }
    case 'link+': {   // add a connection between two systems on the map (a jump adds both systems first, in the same message)
      if(!S.sys[op.a] || !S.sys[op.b]) return 'no-such-system';
      const k = lk(op.a, op.b);
      if(!S.links[k]){ if(Object.keys(S.links).length >= LINK_MAX) return 'map-full'; S.links[k] = {}; }
      delete S.gone['l' + k];
      if(op.f) put(S.links[k], op.f);
      return op;
    }
    case 'link': {
      const k = lk(op.a, op.b);
      if(!S.links[k] || g('l' + k)) return 'no-such-link';
      put(S.links[k], op.f);
      return op;
    }
    case 'link-': {
      const k = lk(op.a, op.b);
      if(!S.links[k]) return 'no-such-link';
      delete S.links[k]; delete S.ends[k]; S.gone['l' + k] = now;
      return op;
    }
    case 'end': {   // one end's own signature ID and type (the page's tvWhEnds)
      const k = lk(op.a, op.b);
      if(!S.links[k] || (op.at !== op.a && op.at !== op.b)) return 'no-such-link';
      const e = ((S.ends[k] = S.ends[k] || {})[op.at] = S.ends[k][op.at] || {});
      put(e, op.f);
      return op;
    }
    case 'sig': {   // one Probe Scanner row in a system
      if(!S.sys[op.sys]) return 'no-such-system';
      const rows = (S.sigs[op.sys] = S.sigs[op.sys] || {});
      if(!rows[op.id]){ if(Object.keys(rows).length >= SIG_ROWS || sigCount(S) >= SIG_TOTAL) return 'map-full'; rows[op.id] = {}; }
      put(rows[op.id], op.f);
      return op;
    }
    case 'sig-': {
      if(!S.sigs[op.sys] || !S.sigs[op.sys][op.id]) return 'no-such-sig';
      delete S.sigs[op.sys][op.id];
      return op;
    }
    case 'bm': {   // 111: a system's bookmarks, the whole list (N3, the owner: "Their paste replaces it (Recommended)")
      if(!S.sys[op.sys]) return 'no-such-system';
      // stamped with the server's clock; an undo sends back the time of the list it restores (op.t), so an old list doesn't become a fresh one
      const t = op.t !== undefined && op.t <= now ? op.t : now;
      if(now - t >= BM_MS) return 'too-old';
      bmOld(S, now);
      if(!S.bms[op.sys] && Object.keys(S.bms).length >= BM_SYS) return 'map-full';
      S.bms[op.sys] = {t, rows: op.rows};
      return {...op, t};
    }
    case 'bm-': {
      if(!S.bms[op.sys]) return 'no-such-list';
      delete S.bms[op.sys];
      return op;
    }
    case 'clear': {   // Remove all (Admin only: checked by the caller); the snapshot before it is kept for Restore
      for(const id of Object.keys(S.sys)) S.gone['s' + id] = now;
      for(const k of Object.keys(S.links)) S.gone['l' + k] = now;
      S.sys = {}; S.links = {}; S.sigs = {}; S.ends = {}; S.pos = {}; S.bms = {};
      return op;
    }
  }
  return 'bad-op';
}
// shape check of an incoming op (before roles): known op, known ids, known fields with allowed values; anything else refused whole
export function check(op){
  if(!op || typeof op !== 'object' || Array.isArray(op)) return null;
  const n = (x) => Number.isInteger(x) && sysOk(x);
  const opt = (f, spec) => f === undefined ? {} : (fields(f, spec) ? {f: fields(f, spec)} : null);
  switch(op.op){
    case 'sys+': { if(!n(op.id)) return null; const o = opt(op.f, SYS_F); return o && {op: 'sys+', id: op.id, ...o}; }
    case 'sys': return n(op.id) && fields(op.f, SYS_F) ? {op: 'sys', id: op.id, f: fields(op.f, SYS_F)} : null;
    case 'pos': {   // {op: 'pos', id, at?, lock?} (plan 1b's wire shape): at least one of the two, nothing else
      if(!n(op.id) || Object.keys(op).some(k => !['op', 'id', 'at', 'lock'].includes(k))) return null;
      const f = fields(Object.fromEntries(['at', 'lock'].filter(k => op[k] !== undefined).map(k => [k, op[k]])), POS_F);
      return f && {op: 'pos', id: op.id, ...f};
    }
    case 'sys-': return n(op.id) ? {op: 'sys-', id: op.id} : null;
    case 'link+': { if(!n(op.a) || !n(op.b) || op.a === op.b) return null; const o = opt(op.f, LINK_F); return o && {op: 'link+', a: op.a, b: op.b, ...lifeLt(o)}; }
    case 'link': return n(op.a) && n(op.b) && op.a !== op.b && fields(op.f, LINK_F) ? {op: 'link', a: op.a, b: op.b, ...lifeLt({f: fields(op.f, LINK_F)})} : null;
    case 'link-': return n(op.a) && n(op.b) && op.a !== op.b ? {op: 'link-', a: op.a, b: op.b} : null;
    case 'end': return n(op.a) && n(op.b) && op.a !== op.b && n(op.at) && fields(op.f, END_F) ? {op: 'end', a: op.a, b: op.b, at: op.at, f: fields(op.f, END_F)} : null;
    case 'sig': return n(op.sys) && sigIdOk(op.id) && fields(op.f, SIG_F) ? {op: 'sig', sys: op.sys, id: op.id, f: fields(op.f, SIG_F)} : null;
    case 'sig-': return n(op.sys) && sigIdOk(op.id) ? {op: 'sig-', sys: op.sys, id: op.id} : null;
    case 'bm': {   // {op: 'bm', sys, rows, t?}
      if(!n(op.sys) || Object.keys(op).some(k => !['op', 'sys', 'rows', 't'].includes(k)) || (op.t !== undefined && !(Number.isInteger(op.t) && op.t > 0))) return null;
      const rows = bmRows(op.rows); return rows && {op: 'bm', sys: op.sys, rows, ...(op.t !== undefined ? {t: op.t} : {})};
    }
    case 'bm-': return n(op.sys) ? {op: 'bm-', sys: op.sys} : null;
    case 'clear': return {op: 'clear'};
  }
  return null;
}
// which role an op needs (Viewer: none; Member: the chain, labels, notes and layout; Admin: Remove all). Access-list changes: acl.mjs.
export const needs = (op) => op.op === 'clear' ? 'admin' : 'member';
export function bmOld(S, now){ for(const [k, b] of Object.entries(S.bms || {})) if(now - b.t >= BM_MS) delete S.bms[k]; }   // 111 (N1): past 24 hours
export function sweep(S, now){ bmOld(S, now); for(const [k, t] of Object.entries(S.gone)) if(now - t >= GONE_MS) delete S.gone[k]; }
