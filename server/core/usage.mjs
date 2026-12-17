// The free plan's daily budget, as Cloudflare measures it (build queue 096, roadmap/admin-dash-plan.md D10-D13 and section 0's R1-R3):
// Cloudflare's GraphQL Analytics for the account, today (UTC, so far) and the days before it, totalled per day. Only /admin asks, only when an
// admin presses Refresh; the token (Account Analytics: Read) and the account id are Cloudflare secrets. Each dataset is asked on its own, so
// one that Cloudflare refuses (a field renamed, say) leaves out only its own numbers. Nothing here is kept.
export const GQL_URL = 'https://api.cloudflare.com/client/v4/graphql';
export const DAYS_MAX = 30, DAYS_DEFAULT = 7, ASK_MS = 10e3;   // ASK_MS: one question to Cloudflare may take this long
// the free plan's daily limits, and the one total (stored): https://developers.cloudflare.com/durable-objects/platform/pricing/ and
// https://developers.cloudflare.com/workers/platform/limits/, 2026-12-17
export const LIMITS = {wreq: 100000, dreq: 100000, written: 100000, read: 5000000, gbs: 13000, stored: 5e9};
const DAY_MS = 86400e3, GB_128 = 0.125, WS_PER_REQ = 20;   // 128 MB is what Cloudflare bills an object as; incoming WebSocket messages are billed 20 to 1
export const utcDay = (ms) => new Date(ms).toISOString().slice(0, 10);
const num = (x) => (typeof x === 'number' && Number.isFinite(x) && x >= 0 ? x : 0);
// dataset, what to ask of it, the numbers it gives, and how one of its rows adds to its day
export const SETS = [
  {set: 'workersInvocationsAdaptive', ask: 'dimensions { date } sum { requests }', keys: ['wreq'], add: (d, g) => { d.wreq += num(g.sum && g.sum.requests); }},
  // with hibernation every incoming WebSocket message is its own row of type "hibernation", not yet divided by 20 (R2)
  {set: 'durableObjectsInvocationsAdaptiveGroups', ask: 'dimensions { date type } sum { requests }', keys: ['dreq'],
    add: (d, g) => { d.dreq += num(g.sum && g.sum.requests) / (g.dimensions.type === 'hibernation' ? WS_PER_REQ : 1); }},
  {set: 'durableObjectsPeriodicGroups', ask: 'dimensions { date } sum { activeTime rowsRead rowsWritten }', keys: ['written', 'read', 'gbs'],
    add: (d, g) => { d.written += num(g.sum && g.sum.rowsWritten); d.read += num(g.sum && g.sum.rowsRead); d.gbs += num(g.sum && g.sum.activeTime) / 1e6 * GB_128; }},   // activeTime in microseconds
  // SQLite-backed objects' storage, per class (namespace); durableObjectsStorageGroups holds only the older key-value kind (R1)
  {set: 'durableObjectsSqlStorageGroups', ask: 'dimensions { date namespaceId } max { storedBytes }', keys: ['stored'], add: null},
];
export function usageQuery(s){
  return `query TvUsage($acct: string!, $from: Date!, $to: Date!) { viewer { accounts(filter: {accountTag: $acct}) { rows: ${s.set}(limit: 10000, filter: {date_geq: $from, date_leq: $to}) { ${s.ask} } } } }`;
}
// the days from `from` to `to`, newest first, every number 0
export function blankDays(from, to){
  const out = [];
  for(let t = Date.parse(to + 'T00:00:00Z'); t >= Date.parse(from + 'T00:00:00Z'); t -= DAY_MS) out.push({date: utcDay(t), wreq: 0, dreq: 0, written: 0, read: 0, gbs: 0, stored: 0});
  return out;
}
// one dataset's rows into the days; a row outside them is ignored. Storage is a total, not a day's use: the newest figure of each class, added
// up, on today (a class not measured yet today keeps its last one)
export function usageAdd(days, s, rows){
  const at = new Map(days.map(d => [d.date, d]));
  if(s.add){ for(const g of rows){ const d = at.get(g && g.dimensions && g.dimensions.date); if(d) s.add(d, g); } return; }
  const last = new Map();
  for(const g of rows){
    const D = g && g.dimensions; if(!D || !at.has(D.date)) continue;
    const was = last.get(D.namespaceId), v = num(g.max && g.max.storedBytes);
    if(!was || D.date > was[0]) last.set(D.namespaceId, [D.date, v]); else if(D.date === was[0]) was[1] = Math.max(was[1], v);
  }
  days[0].stored = [...last.values()].reduce((a, x) => a + x[1], 0);
}
// one question: the dataset's rows, or a short reason. Cloudflare's own error text is never passed on (it can name the account)
async function ask(env, s, from, to, fetchFn){
  let r;
  try{ r = await fetchFn(GQL_URL, {method: 'POST', signal: AbortSignal.timeout(ASK_MS), headers: {'Authorization': 'Bearer ' + env.CF_API_TOKEN, 'Content-Type': 'application/json'}, body: JSON.stringify({query: usageQuery(s), variables: {acct: env.CF_ACCOUNT_ID, from, to}})}); }
  catch(e){ return 'usage-unreachable'; }
  if(!r.ok) return 'usage-' + r.status;
  let b = null; try{ b = await r.json(); }catch(e){ b = null; }
  if(b && Array.isArray(b.errors) && b.errors.length) return b.errors.some(e => /unknown (field|arg|type)|cannot query/i.test(String(e && e.message))) ? 'usage-field' : 'usage-refused';
  const a = b && b.data && b.data.viewer && Array.isArray(b.data.viewer.accounts) ? b.data.viewer.accounts[0] : null;
  return a && Array.isArray(a.rows) ? a.rows : 'usage-shape';
}
// {days, limits, day, msLeft, miss}: miss names the numbers Cloudflare didn't give and why; {err} when it gave none. fetchFn: a stand-in in the tests
export async function usageRead(env, now, n = DAYS_DEFAULT, fetchFn = fetch){
  if(!env.CF_API_TOKEN || !/^[0-9a-f]{32}$/.test(String(env.CF_ACCOUNT_ID || '').trim())) return {err: 'no-token'};
  const E = {CF_API_TOKEN: String(env.CF_API_TOKEN).trim(), CF_ACCOUNT_ID: String(env.CF_ACCOUNT_ID).trim()};   // a value pasted with a line end still works
  const to = utcDay(now), from = utcDay(now - (Math.min(Math.max(n, 1), DAYS_MAX) - 1) * DAY_MS), days = blankDays(from, to), miss = {};
  const got = await Promise.all(SETS.map(s => ask(E, s, from, to, fetchFn)));
  got.forEach((g, i) => { if(Array.isArray(g)) usageAdd(days, SETS[i], g); else for(const k of SETS[i].keys) miss[k] = g; });
  if(got.every(g => !Array.isArray(g))) return {err: got[0]};
  for(const d of days){ d.dreq = Math.round(d.dreq); d.gbs = Math.round(d.gbs * 10) / 10; }
  return {days, limits: LIMITS, day: to, msLeft: Date.parse(to + 'T00:00:00Z') + DAY_MS - now, miss};
}
