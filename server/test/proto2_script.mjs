// Build queue 107, case S15 (plan section 9, P3): a fixed script of messages on a map, read by a socket on wire version 2. On main e50c2b2's
// server (before 107) its answers were recorded into proto2_e50c2b2.json; the new server must send that socket the same bytes, whatever the
// other socket is (107: a proto-3 page sending its ship). The clock is set by the script (Date.now), so times and order are fixed; members
// join in id order (107 sorts `who` and pilots here by id, which the recording's order already was).
// W: the test world (worker.test.mjs's world()); other: {v, ship} for the other socket.
import {J1, J2, NOW} from './helpers.mjs';
export async function proto2Script(W, other){
  const real = Date.now; let T = NOW; Date.now = () => T;
  try{
    const id = (await (await W.call('/maps', {ticket: (await W.auth(9001)).ticket, name: 'Test'})).json()).id;
    const a = await W.sock(id, (await W.auth(9001)).ticket);
    await W.say(id, a, {t: 'hello', ...(other.v >= 3 ? {v: 3, share: [9001]} : {v: other.v})});
    await W.say(id, a, {t: 'acl', kind: 'alliance', id: 99000001, role: 'member'});
    const o = await W.sock(id, (await W.auth(9002)).ticket);
    await W.say(id, o, {t: 'hello', v: 2});
    await W.say(id, a, {t: 'ops', id: 1, ops: [{op: 'sys+', id: J1}, {op: 'sys+', id: J2}, {op: 'link+', a: J1, b: J2, f: {mass: 'reduced', life: 'lt16h', lt: T - 60e3}}]});
    T += 6000;
    const ship = other.ship ? {ship: 587} : {};
    await W.say(id, a, {t: 'here', pilots: [{id: 9001, name: 'Mk Pilot 9001', sys: J1, on: true, at: T - 1000, ...ship}]});
    T += 6000;
    await W.say(id, o, {t: 'here', pilots: [{id: 9002, name: 'Mk Pilot 9002', sys: J2, at: T - 500}]});
    T += 6000;
    await W.say(id, a, {t: 'here', pilots: [{id: 9001, name: 'Mk Pilot 9001', sys: J2, on: true, at: T - 1000, ...ship}]});
    await W.say(id, a, {t: 'ops', id: 2, ops: [{op: 'sys', id: J2, f: {st: 'home', tag: 'Test'}}]});
    await W.say(id, a, {t: 'acl', kind: 'char', id: 9003, role: 'viewer'});
    await W.say(id, o, {t: 'hello', v: 2, since: 1});
    T += 6000;
    await W.room(id).webSocketClose(a, 1000, '', true);
    return o.sent;
  }finally{ Date.now = real; }
}
