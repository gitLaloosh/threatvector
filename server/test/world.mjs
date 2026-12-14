// The test world for the Worker's checks (moved out of worker.test.mjs by build queue 107, so proto2_script.mjs can run against a recorded
// older server too): worker.mjs with a fake env, fake Durable Object namespaces on node:sqlite, fake WebSockets and a stand-in for CCP's
// login and ESI. Never a live call.
import worker, {MapRoom, Directory, R, keysReset} from '../worker.mjs';
import {CLIENT, ORIGIN, keyset, claims as claimsAt, token, FakeWS, FakeNS, fakeNet} from './helpers.mjs';
export const claims = (char, extra = {}) => claimsAt(char, {exp: Math.floor(Date.now() / 1000) + 900, ...extra});   // the Worker reads the clock

R.pair = () => { const c = new FakeWS(), s = new FakeWS(); return [c, s]; };
R.upgraded = (client) => ({status: 101, webSocket: client, server: R.lastServer});
const pair0 = R.pair; R.pair = () => { const p = pair0(); R.lastServer = p[1]; return p; };

export async function world(over = {}){
  keysReset();
  const K = await keyset(), net = {aff: new Map([[9001, [98000099, 0]], [9002, [98000001, 99000001]], [9003, [98000002, 0]]])};
  const env = {ORIGIN, CLIENT_ID: CLIENT, TICKET_SECRET: 'test-secret-' + Math.random(), CREATORS: '9001, 9005', ...over};
  env.MAPS = new FakeNS(MapRoom, env); env.DIRECTORY = new FakeNS(Directory, env);
  globalThis.fetch = fakeNet(K, net);
  const call = (path, body, {origin = ORIGIN, method = 'POST'} = {}) => worker.fetch(new Request('https://maps.example.dev' + path, {method, headers: origin ? {Origin: origin} : {}, body: method === 'POST' ? JSON.stringify(body) : undefined}), env);
  const auth = async (char) => (await call('/auth', {token: await token(K, claims(char))})).json();
  // 107: one /auth for several characters, the selected one first ({tokens})
  const auths = async (chars) => (await call('/auth', {tokens: await Promise.all(chars.map(c => token(K, claims(c))))})).json();
  const sock = async (id, ticket, {proto} = {}) => {
    const r = await worker.fetch(new Request(`https://maps.example.dev/maps/${id}/ws`, {headers: {Origin: ORIGIN, Upgrade: 'websocket', 'Sec-WebSocket-Protocol': proto || 'tv1, tk.' + ticket}}), env);
    return r.status === 101 ? r.server : r;
  };
  const room = (id) => env.MAPS.objs.get(id).obj;
  const say = async (id, ws, m) => { await room(id).webSocketMessage(ws, JSON.stringify(m)); return ws.sent[ws.sent.length - 1]; };
  return {K, net, env, call, auth, auths, sock, room, say};
}

