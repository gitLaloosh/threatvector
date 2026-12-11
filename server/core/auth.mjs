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
async function verifySig(h, jwk, sig, data){
  if(h.alg === 'RS256' && jwk.kty === 'RSA'){
    const key = await crypto.subtle.importKey('jwk', {kty: 'RSA', n: jwk.n, e: jwk.e, ext: true}, {name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-256'}, false, ['verify']);
    return crypto.subtle.verify('RSASSA-PKCS1-v1_5', key, sig, data);
  }
  if(h.alg === 'ES256' && jwk.kty === 'EC' && jwk.crv === 'P-256'){
    const key = await crypto.subtle.importKey('jwk', {kty: 'EC', crv: 'P-256', x: jwk.x, y: jwk.y, ext: true}, {name: 'ECDSA', namedCurve: 'P-256'}, false, ['verify']);
    return crypto.subtle.verify({name: 'ECDSA', hash: 'SHA-256'}, key, sig, data);   // JWS ES256 is raw r||s, as Web Crypto wants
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
// the server's ticket: {char, name, corp, alliance, exp, jti} signed with HMAC-SHA256 (the secret lives in Cloudflare, never in the repo).
// Life 120 s; single use where it opens a socket or deletes a map (the map's object remembers its jti until it expires).
export const TICKET_MS = 120e3;
export async function ticketMake(secret, body){
  const key = await crypto.subtle.importKey('raw', u8(secret), {name: 'HMAC', hash: 'SHA-256'}, false, ['sign']);
  const p = enc(u8(JSON.stringify(body))); return p + '.' + enc(await crypto.subtle.sign('HMAC', key, u8(p)));
}
export async function ticketRead(secret, t, now){
  if(typeof t !== 'string' || t.length > 2048 || !/^[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$/.test(t)) return null;
  const [p, s] = t.split('.');
  const key = await crypto.subtle.importKey('raw', u8(secret), {name: 'HMAC', hash: 'SHA-256'}, false, ['verify']);
  let ok = false; try{ ok = await crypto.subtle.verify('HMAC', key, b64u(s), u8(p)); }catch(e){ ok = false; }
  if(!ok) return null;
  let b; try{ b = JSON.parse(new TextDecoder().decode(b64u(p))); }catch(e){ return null; }
  return b && Number.isInteger(b.char) && typeof b.jti === 'string' && b.exp > now && b.exp <= now + TICKET_MS + 5e3 ? b : null;
}
export function jti(){ const a = new Uint8Array(16); crypto.getRandomValues(a); return enc(a); }
