// The login check and the server's own ticket (build queue 089). Web Crypto only (the same API in Node, browsers and Cloudflare Workers).
// The EVE access token is checked once, by the page's own rule (index.html ssoVerify): the key its kid names from CCP's published keys, RS256
// with an RSA key or ES256 with a P-256 key and nothing else (the owner at the build review: "Match the page: RS256 or ES256"), the issuer,
// the audience (this deployment's client ID and "EVE Online"), the expiry, a character. Never stored, logged or forwarded; the browser then
// uses the server's short-lived ticket.
const b64u = (s) => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/') + '==='.slice((s.length + 3) % 4)), c => c.charCodeAt(0));
const u8 = (s) => new TextEncoder().encode(s);
const enc = (b) => btoa(String.fromCharCode(...new Uint8Array(b))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
export const ISS = ['https://login.eveonline.com', 'login.eveonline.com'];   // the page's SSO_ISS
export const TOKEN_MAX = 8192, NAME_MAX = 37;   // the page's EVE_NAME_MAX
// CHARACTER:EVE:<id> is CCP's form (the page reads only it, and live logins pass); EVE:CHARACTER:<id> is accepted too (harmless)
export function charOf(sub){ const m = /^(?:CHARACTER:EVE|EVE:CHARACTER):(\d{1,12})$/.exec(typeof sub === 'string' ? sub : ''); return m ? Number(m[1]) : null; }
// 107: each of CCP's keys is imported once per isolate (a /auth checks up to 20 tokens, plan section 4), keyed by the key's own numbers, so a
// new key under an old kid is imported afresh
const imported = new Map();
async function keyOf(kind, jwk){
  const id = kind === 'RSA' ? 'R' + jwk.n + '.' + jwk.e : 'E' + jwk.x + '.' + jwk.y;
  let k = imported.get(id);
  if(!k){
    k = kind === 'RSA' ? crypto.subtle.importKey('jwk', {kty: 'RSA', n: jwk.n, e: jwk.e, ext: true}, {name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-256'}, false, ['verify'])
      : crypto.subtle.importKey('jwk', {kty: 'EC', crv: 'P-256', x: jwk.x, y: jwk.y, ext: true}, {name: 'ECDSA', namedCurve: 'P-256'}, false, ['verify']);
    if(imported.size > 16) imported.clear();
    imported.set(id, k);
    k.catch(() => imported.delete(id));
  }
  return k;
}
async function verifySig(h, jwk, sig, data){
  if(h.alg === 'RS256' && jwk.kty === 'RSA') return crypto.subtle.verify('RSASSA-PKCS1-v1_5', await keyOf('RSA', jwk), sig, data);
  if(h.alg === 'ES256' && jwk.kty === 'EC' && jwk.crv === 'P-256'){
    return crypto.subtle.verify({name: 'ECDSA', hash: 'SHA-256'}, await keyOf('EC', jwk), sig, data);   // JWS ES256 is raw r||s, as Web Crypto wants
  }
  return false;   // an algorithm with the other kind of key (or anything else) is refused
}
// jwks: {keys: [...]} as fetched from CCP's jwks_uri (cached by the Worker); clientId: this deployment's (test or live), from its settings
export async function eveCheck(token, jwks, clientId, now){
  if(typeof token !== 'string' || token.length > TOKEN_MAX) return {err: 'bad-token'};
  const p = token.split('.'); if(p.length !== 3) return {err: 'bad-token'};
  let h, c; try{ h = JSON.parse(new TextDecoder().decode(b64u(p[0]))); c = JSON.parse(new TextDecoder().decode(b64u(p[1]))); }catch(e){ return {err: 'bad-token'}; }
  if(!h || !c || (h.alg !== 'RS256' && h.alg !== 'ES256') || typeof h.kid !== 'string') return {err: 'bad-alg'};
  const jwk = ((jwks && jwks.keys) || []).find(k => k && k.kid === h.kid); if(!jwk) return {err: 'unknown-key'};
  let ok = false; try{ ok = await verifySig(h, jwk, b64u(p[2]), u8(p[0] + '.' + p[1])); }catch(e){ ok = false; }
  if(!ok) return {err: 'bad-signature'};
  if(!ISS.includes(c.iss)) return {err: 'bad-issuer'};
  const aud = Array.isArray(c.aud) ? c.aud : [c.aud]; if(!aud.includes(clientId) || !aud.includes('EVE Online')) return {err: 'bad-audience'};
  if(!(typeof c.exp === 'number' && c.exp * 1000 > now)) return {err: 'expired'};
  const id = charOf(c.sub), name = typeof c.name === 'string' ? c.name.trim() : '';
  if(!id || !name || name.length > NAME_MAX) return {err: 'bad-sub'};
  return {char: id, name};
}
// the server's ticket: {char, name, corp, alliance, own, exp, jti} signed with HMAC-SHA256 (the secret lives in Cloudflare, never in the repo).
// Life 120 s; single use where it opens a socket or deletes a map (the map's object remembers its jti until it expires).
// 107: `own` is every character this browser proved in one /auth ([{char, name, corp, alliance}], the selected one first; char/name/corp/
// alliance stay the first's). 20 characters with 37-character names make about 3 KB after base64 (P7): TICKET_LEN.
export const TICKET_MS = 120e3, TICKET_LEN = 4096;
// a ticket's characters: its `own`, or (a ticket without it) the one it names
export function ownOf(tk){
  const ok = (o) => o && Number.isInteger(o.char) && o.char > 0;
  const L = tk && Array.isArray(tk.own) ? tk.own.filter(ok) : [];
  const seen = new Set(), out = [];
  for(const o of L.length ? L : [tk]) if(ok(o) && !seen.has(o.char)){ seen.add(o.char); out.push({char: o.char, name: typeof o.name === 'string' ? o.name : '', corp: Number.isInteger(o.corp) ? o.corp : 0, alliance: Number.isInteger(o.alliance) ? o.alliance : 0}); }
  return out;
}
export async function ticketMake(secret, body){
  const key = await crypto.subtle.importKey('raw', u8(secret), {name: 'HMAC', hash: 'SHA-256'}, false, ['sign']);
  const p = enc(u8(JSON.stringify(body))); return p + '.' + enc(await crypto.subtle.sign('HMAC', key, u8(p)));
}
export async function ticketRead(secret, t, now){
  if(typeof t !== 'string' || t.length > TICKET_LEN || !/^[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$/.test(t)) return null;
  const [p, s] = t.split('.');
  const key = await crypto.subtle.importKey('raw', u8(secret), {name: 'HMAC', hash: 'SHA-256'}, false, ['verify']);
  let ok = false; try{ ok = await crypto.subtle.verify('HMAC', key, b64u(s), u8(p)); }catch(e){ ok = false; }
  if(!ok) return null;
  let b; try{ b = JSON.parse(new TextDecoder().decode(b64u(p))); }catch(e){ return null; }
  return b && Number.isInteger(b.char) && typeof b.jti === 'string' && b.exp > now && b.exp <= now + TICKET_MS + 5e3 ? b : null;
}
export function jti(){ const a = new Uint8Array(16); crypto.getRandomValues(a); return enc(a); }
