// A shared map's access list, after EVE's own lists (the owner: "Map owners can assign roles to members of the list just like in-game access
// lists.", then "add viewer"). Entries: {kind: 'char'|'corp'|'alliance', id, role}. Only characters may be Admin or Manager (as in game);
// corporations and alliances are Member, Viewer or Blocked. A Blocked entry that matches wins over everything (as in game: blocked even
// inside an allowed corporation); otherwise the highest matching role. A map always keeps at least one Admin character.
import {ROLES} from './rules.mjs';
export const KINDS = ['char', 'corp', 'alliance'];
export const ACL_MAX = 500;   // entries on one list
const rank = (r) => ROLES.indexOf(r);
export function roleOf(acl, who){   // who: {char, corp, alliance} (corp and alliance from the server's own ESI lookup, never from the browser)
  let best = null;
  for(const e of acl){
    const hit = (e.kind === 'char' && e.id === who.char) || (e.kind === 'corp' && who.corp && e.id === who.corp) || (e.kind === 'alliance' && who.alliance && e.id === who.alliance);
    if(!hit) continue;
    if(e.role === 'blocked') return 'blocked';
    if(best === null || rank(e.role) > rank(best)) best = e.role;
  }
  return best;   // null: not on the list
}
export const canJoin = (r) => r !== null && r !== 'blocked';
// can `actor` (role) set entry e (new) over old (or add it)? Admins: anything. Managers: Member, Viewer, Blocked entries only, never over an
// Admin or Manager entry (in game: "Can assign the Member and Blocked role, but not to Admins or Managers"). Others: nothing.
export function canSet(actor, e, old){
  if(!KINDS.includes(e.kind) || !Number.isInteger(e.id) || e.id <= 0) return 'bad-entry';
  if(e.role !== null && !ROLES.includes(e.role)) return 'bad-entry';
  if(e.kind !== 'char' && (e.role === 'admin' || e.role === 'manager')) return 'char-only';
  if(actor === 'admin') return true;
  if(actor === 'manager'){
    const low = (r) => r === null || r === 'member' || r === 'viewer' || r === 'blocked';
    return low(e.role) && (!old || low(old.role)) ? true : 'admin-only';
  }
  return 'no-right';
}
// apply {kind, id, role} (role null removes the entry); refuses to leave the map without an Admin character
export function setEntry(acl, actor, e){
  const i = acl.findIndex(x => x.kind === e.kind && x.id === e.id), old = i >= 0 ? acl[i] : null, ok = canSet(actor, e, old);
  if(ok !== true) return ok;
  const next = acl.filter((x, j) => j !== i);
  if(e.role !== null) next.push({kind: e.kind, id: e.id, role: e.role});
  if(next.length > ACL_MAX) return 'list-full';
  if(!next.some(x => x.kind === 'char' && x.role === 'admin')) return 'last-admin';
  acl.length = 0; acl.push(...next);
  return true;
}
