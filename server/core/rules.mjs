// Shared wormhole maps, the server's rules (build queue 089; Project doc roadmap/shared-maps-1a-plan.md, from the research session's prototype).
// Plain JS, no Cloudflare imports, so Node tests it. The values mirror the page's own (index.html at 52b5d2b): WH_SYS_MAX / WH_LINK_MAX,
// WH_CLS_OPT, whStatics, IT_WH_INFO_TXT, WH_ST, WH_TAG_MAX / whTagClean, the signature patterns WH_SIG_RX / WH_SIGP_RX and WH_SG_ROWS,
// a system's `who` (40) and `notes` (400). The page checks everything again on arrival (plan 1b).
// Build queue 095 (v2026.12.12.3): life's seven values and `lt` (IT_WH_INFO_TXT, whLifeNow), PROTO 2, and forVer for a page still on proto 1.
// Build queue 107 (delivery 4a; Project doc roadmap/characters-d4a-plan.md section 4): PROTO 3, hello's `share`, `ship` in pilots here, `you` in
// the hello's answer; a page on proto 2 gets exactly what it got before (forVer), proto 1 is refused (pages before v2026.12.12.3).
export const PROTO = 3;                       // the wire version; the server accepts PROTO and PROTO - 1 (107: 3, several characters per socket)
export const SYS_MAX = 1000, LINK_MAX = 2000, SIG_ROWS = 150, SIG_TOTAL = 10000;
export const MSG_MAX = 65536, OPS_MAX = 200, OPS_PER_MIN = 240, HERE_MAX = 50;
// 107: a socket may carry up to SHARE_MAX of one browser's characters (the page's CH_MAX); a ship is a type id (G8)
export const SHARE_MAX = 20, SHIP_MAX = 2147483647;
export const shipOk = (v) => Number.isInteger(v) && v > 0 && v <= SHIP_MAX;
// 092 (D1): a pilot here may carry `at`, when its place was read (ms): kept only within the last hour and at most 2 minutes past the server's
// clock (the game's log time vs this clock, the owner: "Up to 2 minutes ahead (Recommended)"); else dropped, never refused
export const HERE_AT_PAST = 3600e3, HERE_AT_AHEAD = 120e3;
export const TAG_MAX = 8, NOTES_MAX = 400, WHO_MAX = 40, NAME_MAX = 32, POS_MAX = 1e6;
export const ROLES = ['blocked', 'viewer', 'member', 'manager', 'admin'];   // low to high; in game Admin > Manager > Member > Blocked, + Viewer (the owner: "add viewer")
const CLS = new Set(['c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'c13', 'th', 'dr']);                          // WH_CLS_OPT
const ST = new Set(['home', 'friendly', 'looking', 'warning', 'target', 'danger']);                    // WH_ST
const INFO = {life: new Set(['lt2d', 'lt1d', 'lt16h', 'lt12h', 'lt4h5', 'eol', 'lt1h']),   // 095 (D9): seven; lt1d, eol, lt1h as proto 1 knew them
              mass: new Set(['stable', 'reduced', 'critical']), size: new Set(['small', 'medium', 'large', 'xl'])};   // IT_WH_INFO_TXT
const SIG_RX = /^[A-Z]{3}-\d{3}$/, SIGP_RX = /^[A-Z]{3}(-\d{0,3})?$/, CODE_RX = /^([A-Z]\d{3}|K162)$/;
// k-space 30000000-30999999 and J-space 31000000-31999999 (the page's WH_LO / WH_HI); nothing else (abyssal, void) is a map system
export const sysOk = (id) => Number.isInteger(id) && id >= 30000000 && id < 32000000;
// text from a member: control characters out (notes keep their line breaks), trimmed; refused (null) past its cap, never cut, so nobody's
// words are changed behind their back
const CTRL = /[\u0000-\u0008\u000b-\u001f\u007f]/g, CTRL_NL = /[\u0000-\u001f\u007f]/g;
export function text(v, n, lines){
  if(v === '') return '';
  if(typeof v !== 'string') return null;
  const t = v.replace(lines ? CTRL : CTRL_NL, lines ? '' : ' ').trim();
  return t.length > n ? null : t;
}
export function statics(v){
  if(v === '') return '';
  if(typeof v !== 'string') return null;
  const t = v.toUpperCase().split(/[\s,/]+/).filter(Boolean);
  return t.length <= 4 && t.every(x => /^[A-Z]\d{3}$/.test(x)) ? t.join(' ') : null;
}
// each field's check: returns the clean value, '' to clear it, or null when it's refused (the whole op is refused then)
export const SYS_F = {
  cls: (v) => v === '' || CLS.has(v) ? v : null,
  statics,
  st: (v) => v === '' || ST.has(v) ? v : null,                     // the status shown as the box's border (051)
  tag: (v) => { if(v === '') return ''; const t = text(v, TAG_MAX); return t === null ? null : t || ''; },   // whTagClean's rule, refused past 8
  notes: (v) => text(v, NOTES_MAX, true),
  who: (v) => text(v, WHO_MAX),
};
export const LINK_F = {
  type: (v) => v === '' || (typeof v === 'string' && CODE_RX.test(v)) ? v : null,
  sig: (v) => v === '' || (typeof v === 'string' && SIGP_RX.test(v)) ? v : null,
  life: (v) => v === '' || INFO.life.has(v) ? v : null,
  mass: (v) => v === '' || INFO.mass.has(v) ? v : null,
  size: (v) => v === '' || INFO.size.has(v) ? v : null,
  dr: (v) => v === '' || v === true ? v : null,
  lt: (v) => v === '' || (Number.isInteger(v) && v > 0 && v <= Date.now() + HERE_AT_AHEAD) ? v : null,   // 095 (D10): when life was set (ms), at most the 092 slack ahead
};
// 095 (D14, the owner: "Translate for old tabs (Recommended)") and 107 (P3): each socket gets the messages of its own wire version, one step per
// version, so proto 2 gets exactly what it got before 107: pilots here without `ship`, the hello's answer without `you`. Proto 1 is refused at
// hello (107), so there is no step for it. The message passed in is never changed.
const noShip = (L) => Array.isArray(L) ? L.map(x => { if(!x || typeof x !== 'object' || !('ship' in x)) return x; const {ship: _, ...o} = x; return o; }) : L;
function toV2(m){
  if(m.t === 'here') return {...m, here: noShip(m.here)};
  if(m.t === 'snap' || m.t === 'catchup'){ const {you: _, ...o} = m; if(Array.isArray(o.here)) o.here = noShip(o.here); return o; }
  return m;
}
export function forVer(ver, m){
  if(!(ver < PROTO) || !m || typeof m !== 'object') return m;
  return toV2(m);
}
export const END_F = {sig: LINK_F.sig, type: LINK_F.type, gone: (v) => v === '' || v === true ? v : null};
const sigTxt = (n) => (v) => { if(v === '') return ''; if(typeof v !== 'string') return null; return v.replace(CTRL_NL, ' ').trim().slice(0, n); };
export const SIG_F = {sg: sigTxt(24), grp: sigTxt(24), nm: sigTxt(48),
  pct: (v) => v === '' ? '' : Number.isFinite(v) ? Math.max(0, Math.min(100, v)) : null};
// where a system sits on the map (tvWhChain.pos) and its lock (tvWhMarks): two whole numbers, a lock true; '' clears either
export const POS_F = {
  at: (v) => v === '' || (Array.isArray(v) && v.length === 2 && v.every(x => Number.isInteger(x) && Math.abs(x) <= POS_MAX)) ? v : null,
  lock: (v) => v === '' || v === true ? v : null,
};
// 111 (Project doc roadmap/wh-bookmarks-plan.md section 8): a system's bookmarks, one list a system, replaced whole by the next paste ({op: 'bm'}).
// Only the hole's 3 letters, where it leads and its type: never the label typed in the game. A page that doesn't know the op leaves it out, so
// the wire version stays 3 (the build review). Kept BM_MS from the paste (the owner: "24 hours (Recommended)"), by the server's clock.
export const BM_ROWS = 50, BM_SYS = 200, BM_MS = 24 * 3600e3;
const BM_TO = new Set(['', 'c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'c13', 'c1-3', 'c4-5', 'hs', 'ls', 'ns', 'th', 'po', 'dr']);   // the page's WH_BM_TO
const bmRow = (r) => r && typeof r === 'object' && !Array.isArray(r) && Object.keys(r).length === 3 && typeof r.sig === 'string' && /^[A-Z]{3}$/.test(r.sig)
  && BM_TO.has(r.to) && (r.type === '' || (typeof r.type === 'string' && CODE_RX.test(r.type))) && (r.to || r.type) ? {sig: r.sig, to: r.to, type: r.type} : null;
// the whole list or nothing: one row it doesn't know refuses the paste
export function bmRows(v){
  if(!Array.isArray(v) || !v.length || v.length > BM_ROWS) return null;
  const out = v.map(bmRow);
  return out.every(Boolean) && new Set(out.map(r => r.sig)).size === out.length ? out : null;
}
export const sigIdOk = (v) => typeof v === 'string' && SIG_RX.test(v);
// unknown fields are refused, not dropped
export function fields(f, spec){
  if(!f || typeof f !== 'object' || Array.isArray(f)) return null;
  const out = {}; let n = 0;
  for(const [k, v] of Object.entries(f)){ if(!Object.hasOwn(spec, k)) return null; const c = spec[k](v); if(c === null) return null; out[k] = c; n++; }
  return n ? out : null;
}
// a map's name: 1 to 32 characters, control characters and angle brackets out
export function mapName(v){
  if(typeof v !== 'string') return null;
  const t = v.replace(/[\u0000-\u001f\u007f<>]/g, ' ').replace(/\s+/g, ' ').trim();
  return t.length >= 1 && t.length <= NAME_MAX ? t : null;
}
