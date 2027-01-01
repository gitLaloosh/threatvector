"""Intel on a bad connection (v2026.12.17.2, build queue 101; roadmap/r2z2-rules-plan.md; LESSON #202).

    PYFA_SRC=/path/to/pyfa python3 -I tools/page_checks/intel_bad_connection_check.py [index.html]   -> 'FAILURES: N' (must be 0)
    ONLY=reader | page: one part only

zKillboard's rules for its live feed (R2Z2; setup/r2z2/AGENTS.md at 7af57ea, 2026-12-14): too many "not found" answers or reads of
sequence.json block the address; back off further on repeated 404s; time limits on every read; failed reads back off; don't skip forward.
The owner's numbers (2026-12-12): at most 8 a minute, 15 s then 30 s between asks in a quiet spell, sequence.json after 5 quiet minutes, one
look 5 numbers ahead. Made-up feeds only: nothing here reaches zKillboard or ESI.

1. The reader: the page's own code (the R2Z2 constants, itKfNew, itSleep to itKillPump), lifted out by name and run in Node on a stand-in
   clock against a made-up feed, half an hour in a second or so. In every case: at most 8 "not found" answers in any minute, sequence.json never
   twice in a minute, no kill lost. And:
   * a start reads what was published before it as history (no alert), also the kills sequence.json's number is behind by, and never says
     "kill feed is behind" for it;
   * 25 numbers missing in a row, 20 unreadable files in a row: read past, 8 a minute; one unreadable file: only that one;
   * a quiet spell: 6 s between asks, 15 s after a minute, 30 s after five, sequence.json after five; nothing read past;
   * a gap at the live end: read past after a minute by the look ahead, not before; the connection dropping right after it loses nothing;
   * a connection that hangs, an answer that stalls halfway: the reader carries on, asking for one at a time until something answers; one that drops during the read-back or for ten
     minutes live: nothing lost, few requests, and "can't be read" (INTEL-06) within 9 minutes;
   * Intel off and on three times in half a minute: one sequence.json; no note about the page's own waiting.
2. The page, its ESI limits shortened (30 s to 6 s, 60 s to 9 s): every request left hanging while a report waits for a pilot's name: the ages
   in the Feed move on meanwhile; the pass ends at the limit; the strip, the gauge, the Feed note and the status line say ESI isn't
   answering, not that it is down; a chat line written after the connection is back is read; ESI failing at once still reads "down";
   a slow answer inside the limit isn't cut; an answer that stalls halfway ends at the second limit; no page errors.
Mutants of both must fail their case.
"""
import sys, os, re, json, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
HTML = os.path.abspath(next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(HERE, '..', '..', 'index.html')))
PAGE = open(HTML, encoding='utf-8').read()
ONLY = os.environ.get('ONLY', '')
fails = 0
def check(ok, msg):
    global fails
    print(('OK   ' if ok else 'FAIL ') + msg, flush=True); fails += not ok

# ---- 1. the reader on a stand-in clock ----
SIM = r'''
const T0 = Date.UTC(2026, 11, 12, 20, 0, 3); let NOW = T0, TID = 0; const TM = [];
Date.now = () => NOW;
globalThis.setTimeout = (f, ms) => { const id = ++TID; TM.push({t: NOW + Math.max(0, +ms || 0), id, f}); return id; };
globalThis.clearTimeout = (id) => { const i = TM.findIndex(x => x.id === id); if(i >= 0) TM.splice(i, 1); };
Math.random = () => 0.9;   // the page's jitter, the same every run
globalThis.Worker = undefined; const store = {};
globalThis.localStorage = {getItem: k => k in store ? store[k] : null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; }};
Object.defineProperty(globalThis, 'navigator', {value: {onLine: true}, configurable: true});
function itRender(){} function bgPaint(){} function bgR2Note(){} function withCode(s, c){ return s + ' (' + c + ')'; } function escapeHtml(s){ return String(s); }
function itClock(t){ return '' + t; } function itAgo(t){ return Math.round((NOW - t) / 1000) + ' s'; } function esiDownNow(){ return false; }
const inPause = (ms) => (SC.pause || []).some(b => ms >= T0 + b[0] * 60000 && ms < T0 + b[1] * 60000); function itInJ(){ return inPause(NOW); }   // build queue 113: in a wormhole
const GOT = []; async function itKills(got){ if(itInJ()) return;   // as the page's: with no system of yours nothing is kept
  for(const g of got) GOT.push({n: g.rec.sequence_id, at: NOW, history: g.history, up: g.rec.uploaded_at * 1000}); }
const it = {on: true, gen: 1, names: true, kf: null, kfNote: '', r2stop: null};
/*PAGE*/
const SC = JSON.parse(process.argv[2]), PUB = [], BASE = 5000000;   // PUB[i]: when number BASE + i is published (null: never, a gap)
let t = T0 - 180 * 60000, rnd = 12345; const rand = () => { rnd = (rnd * 1103515245 + 12345) % 2147483648; return rnd / 2147483648; };
while(t < T0 + SC.minutes * 60000){ t += (60000 / SC.rate) * (0.5 + rand()); const m = (t - T0) / 60000; if(!(SC.quiet && m > SC.quiet[0] && m < SC.quiet[1])) PUB.push(t); }
for(const g of SC.gaps || []){ const i = PUB.findIndex(x => x > T0 + g.at * 60000); for(let k = 0; k < g.len; k++) PUB[i + k] = null; }
const head = (ms) => { let h = -1; for(let i = 0; i < PUB.length; i++){ if(PUB[i] === null) continue; if(PUB[i] <= ms) h = i; else break; } return h; };
const hi = head(T0), base0 = hi - (SC.lag || 0);
const ptr = (ms) => { const h = head(ms); return BASE + (h < base0 ? h : base0 + Math.floor((h - base0) / 51) * 51); };   // sequence.json: behind by `lag` at the start, then in steps of 51
const LOG = [], bad = (ms) => (SC.bad || []).find(b => ms >= T0 + b.from * 60000 && ms < T0 + b.to * 60000), LAT = 80;
globalThis.fetch = (url, init) => new Promise((res, rej) => {
  const p = url.replace(IT_R2Z2, ''), sent = NOW, b = bad(sent), sig = init && init.signal, num = /(\d+)\.json$/.exec(p);
  const hang = (f) => { if(sig) sig.addEventListener('abort', () => f(new Error('aborted'))); };
  if(b && b.kind === 'hang'){ LOG.push({t: sent, p, st: 'hang'}); hang(rej); return; }
  setTimeout(() => {
    if((b && b.kind === 'net') || (num && (SC.badfiles || []).includes(+num[1] - BASE - hi))){ LOG.push({t: sent, p, st: 'net'}); rej(new TypeError('Failed to fetch')); return; }
    let st = 404, body = '';
    if(p.endsWith('sequence.json')){ st = 200; body = JSON.stringify({sequence: ptr(sent)}); }
    else { const n = +num[1], q = PUB[n - BASE]; if(q != null && q <= sent){ st = 200; body = JSON.stringify({killmail_id: n, sequence_id: n, uploaded_at: q / 1000, esi: {killmail_time: new Date(q - 20000).toISOString()}, zkb: {}}); } }
    const stall = b && b.kind === 'stall' && st === 200;   // the answer begins, the rest never comes
    LOG.push({t: sent, p, st: stall ? 'stall' : st});
    const text = () => stall ? new Promise((_, rj) => hang(rj)) : Promise.resolve(body);
    res({status: st, ok: st === 200, text, json: async () => JSON.parse(await text())});
  }, LAT);
});
globalThis.AbortController = class { constructor(){ const L = []; this.signal = {addEventListener: (e, f) => L.push(f)}; this.abort = () => L.forEach(f => f()); } };
(async () => {
  it.kf = itKfNew(); let headAt = null, behind = 0, downAt = null; const notes = new Set();
  const tick = () => { setTimeout(tick, 2000); itKillPump(); if(it.kf.head && headAt === null) headAt = NOW; if(itFeedDown() && downAt === null) downAt = NOW; if(itFeedBehind()) behind += 2; if(it.kfNote) notes.add(it.kfNote.slice(0, 90)); };
  tick();
  for(const m of SC.restarts || []) setTimeout(() => { it.gen++; it.kf = itKfNew(); itKillPump(); }, m * 60000);   // Intel off and on
  const END = T0 + SC.minutes * 60000;
  for(;;){ await new Promise(r => setImmediate(r)); await new Promise(r => setImmediate(r)); TM.sort((a, b) => a.t - b.t || a.id - b.id); const x = TM.shift(); if(!x || x.t > END) break; NOW = Math.max(NOW, x.t); x.f(); }
  const sec = (x) => Math.round((x - T0) / 1000), roll = (ts) => { let m = 0, j = 0; for(let i = 0; i < ts.length; i++){ while(ts[i] - ts[j] >= 60000) j++; m = Math.max(m, i - j + 1); } return m; };
  const seqT = LOG.filter(x => x.p.endsWith('sequence.json')).map(x => x.t), got = new Map(); for(const g of GOT) if(!got.has(g.n)) got.set(g.n, g);
  let lost = 0; for(let i = Math.max(0, base0 + 1 - (SC.from === undefined ? 240 : SC.from)); i < PUB.length; i++) if(PUB[i] !== null && PUB[i] < END - (SC.tail || 120) * 1000 && !got.has(BASE + i)) lost++;
  const d = GOT.filter(g => g.up > T0 + (SC.after || 120) * 1000).map(g => (g.at - g.up) / 1000).sort((a, b) => a - b), gi = PUB.findIndex(x => x === null);
  let gapS = null; if(gi >= 0 && SC.gaps[0].at > 0){ const ask = LOG.find(x => x.p === `/ephemeral/${BASE + gi}.json`), g = GOT.find(g => g.n > BASE + gi); if(ask && g) gapS = Math.round((g.at - ask.t) / 1000); }
  const inP = LOG.filter(x => inPause(x.t - 3000) && inPause(x.t)).length, liveP = GOT.filter(g => !g.history && inPause(g.up)).length;   // asked while paused (past an answer under way); its kills counted as new
  const inB = (SC.bad || []).map(b => LOG.filter(x => x.t >= T0 + b.from * 60000 && x.t < T0 + b.to * 60000).length);
  const q = []; if(SC.quiet){ const a = LOG.filter(x => x.st === 404 && x.t > T0 + SC.quiet[0] * 60000 && x.t < T0 + SC.quiet[1] * 60000).map(x => x.t); for(let i = 1; i < a.length; i++) q.push([sec(a[i]) - SC.quiet[0] * 60, Math.round((a[i] - a[i - 1]) / 1000)]); }
  console.log(JSON.stringify({w404: roll(LOG.filter(x => x.st === 404).map(x => x.t)), wMiss: roll(LOG.filter(x => x.st !== 200).map(x => x.t)), head: headAt && sec(headAt), oldNew: GOT.filter(g => !g.history && g.up < T0).length,
    live: GOT.filter(g => !g.history).length, behind, down: downAt && sec(downAt), lost, skipped: it.kf.skipped, seqAt: seqT.map(sec), seqGap: seqT.length > 1 ? Math.round(Math.min(...seqT.slice(1).map((x, i) => x - seqT[i])) / 1000) : 999,
    p50: +(d[d.length >> 1] || 0).toFixed(1), p95: +(d[Math.floor(d.length * .95)] || 0).toFixed(1), gapS, inB, inP, liveP, first: SC.pause ? GOT.filter(g => g.at > T0 + SC.pause[0][1] * 60000).length : 0, q, notes: [...notes], reqs: LOG.length}));
})();
'''
def lift(page):
    s = page
    try:
        a, b = s.index('const IT_R2Z2'), s.index('const IT_FEED_TYPES')
        k = re.search(r'function itKfNew\(\)\s*\{.*?\};?\s*\}', s, re.S).group(0)
        c, d = s.index('let itSleepW'), s.index('function itShipOf(')
    except (ValueError, AttributeError) as e:
        print(f'FAIL the reader isn\'t where it was in the page ({e}): update lift()\nFAILURES: 1'); sys.exit(1)
    return s[a:b] + '\n' + k + '\n' + re.sub(r'let itSleepW\s*=\s*null', 'let itSleepW = undefined', s[c:d], count=1)   # no Worker here: itSleep on the stand-in clock
def sim(page, sc):
    with tempfile.TemporaryDirectory() as td:
        f = os.path.join(td, 's.js'); open(f, 'w', encoding='utf-8').write(SIM.replace('/*PAGE*/', lift(page)))
        r = subprocess.run(['node', f, json.dumps(sc)], capture_output=True, text=True, timeout=240)
    if not r.stdout.strip(): raise RuntimeError(r.stderr.strip()[-300:] or 'no answer')
    return json.loads(r.stdout.strip().splitlines()[-1])
def always(r, out, miss=False):
    if r['w404'] > 8: out.append(f"{r['w404']} \"not found\" answers in a minute (at most 8)")
    if miss and r['wMiss'] > 8: out.append(f"{r['wMiss']} \"not found\" or failed reads in a minute (at most 8)")
    if r['seqGap'] < 59: out.append(f"sequence.json twice within {r['seqGap']} s (at least a minute apart)")
    if any('under a minute' in n for n in r['notes']): out.append(f"a note about the page's own waiting: {r['notes']}")
    return out
def R(sc, test, miss=False, lost=0):
    def run(page):
        r = sim(page, sc); out = always(r, [], miss)
        if lost is not None and r['lost'] != lost: out.append(f"{r['lost']} published kills never read (want {lost})")
        test(r, out); return out
    return run
def t_start(r, out):
    if r['oldNew']: out.append(f"{r['oldNew']} kills published before Intel was switched on counted as new (they set off alerts)")
    if r['behind']: out.append(f"\"kill feed is behind\" for {r['behind']} s after a start")
    if not r['head'] or r['head'] > 75: out.append(f"live after {r['head']} s (want about a minute)")
    if not r['live']: out.append('no kill after the start counted as new')
def t_steady(r, out):
    if r['p50'] > 7 or r['p95'] > 15: out.append(f"live kills shown {r['p50']} s / {r['p95']} s after they are published (p50 / p95; want 7 / 15)")
    if len(r['seqAt']) != 1: out.append(f"sequence.json at {r['seqAt']} (want once)")
def t_quiet(r, out):
    q = r['q']; early, mid, late = [g for t, g in q if t < 60], [g for t, g in q if 100 < t < 270], [g for t, g in q if t > 360]
    if not (early and max(early) <= 9 and mid and min(mid) >= 15 and max(mid) <= 18 and late and min(late) >= 30 and max(late) <= 36): out.append(f'between asks: {sorted(set(early))} s at first, {sorted(set(mid))} s after a minute, {sorted(set(late))} s after five (want 6-9, 15-18, 30-36)')
    s = [x for x in r['seqAt'] if x > 10]
    if not s or s[0] < 120 + 285 or len(s) > 3 or any(b - a < 290 for a, b in zip(s, s[1:])): out.append(f"sequence.json at {r['seqAt']} s (want the start, then five minutes into the quiet spell, then five apart)")
def t_gap(r, out):
    if r['gapS'] is None or not 60 <= r['gapS'] <= 150: out.append(f"the kill after the gap read {r['gapS']} s after the gap was met (want 60 to 150)")
def t_bad(n, down=None):
    def f(r, out):
        if r['inB'][0] > n: out.append(f"{r['inB'][0]} requests while nothing could be read (at most {n})")
        if r['skipped']: out.append(f"{r['skipped']} published kills read past as gaps")
        if down and (not r['down'] or r['down'] > down): out.append(f"\"can't be read\" (INTEL-06) at {r['down']} s (want by {down})")
    return f
def t_files(n, head):
    def f(r, out):
        if r['skipped'] != n: out.append(f"{r['skipped']} files read past (want {n})")
        if not r['head'] or r['head'] > head: out.append(f"live after {r['head']} s (want by {head})")
    return f
def t_pause(r, out):   # 113 (D7, E4): nothing asked while in a wormhole, then read on, its kills as history, and live again
    if r['inP']: out.append(f"{r['inP']} requests while paused in a wormhole")
    if r['liveP']: out.append(f"{r['liveP']} kills from while you were in the wormhole counted as new (they set off alerts)")
    if r['behind'] or r['down'] or r['notes']: out.append(f"called behind for {r['behind']} s, down {r['down']}, notes {r['notes']}")
    if not r['live']: out.append('no kill counted as new afterwards')
def none(r, out): pass
C = {
    'a start, 15 kills a minute, sequence.json 40 behind': R({'minutes': 8, 'rate': 15, 'lag': 40}, t_start),
    'a start, 4 kills a minute, sequence.json 30 behind': R({'minutes': 10, 'rate': 4, 'lag': 30}, t_start),
    'a start on a slow night': R({'minutes': 12, 'rate': 2, 'lag': 0}, none),
    'a steady half hour': R({'minutes': 30, 'rate': 12, 'lag': 10}, t_steady),
    '25 numbers missing in a row': R({'minutes': 8, 'rate': 12, 'lag': 10, 'gaps': [{'at': -8, 'len': 25}]}, none),
    'five minutes in a wormhole': R({'minutes': 16, 'rate': 12, 'lag': 10, 'pause': [[4, 9]]}, t_pause),
    'in and out of a wormhole every 30 s': R({'minutes': 14, 'rate': 12, 'lag': 10, 'pause': [[4, 4.5], [5, 5.5], [6, 6.5], [7, 7.5]]}, t_pause),
    'in just after a read was sent, again and again': R({'minutes': 12, 'rate': 15, 'lag': 10, 'pause': [[3 + (i * 6000 + 50) / 60000, 3 + (i * 6000 + 1000) / 60000] for i in range(60)]}, none),
    'into a wormhole while kills are being read': R({'minutes': 10, 'rate': 15, 'lag': 60, 'from': 100, 'pause': [[0.05 + i * 0.1, 0.08 + i * 0.1] for i in range(12)]}, t_pause),
    '40 minutes in a wormhole, only the last 240 read': R({'minutes': 56, 'rate': 12, 'lag': 10, 'pause': [[4, 44]], 'tail': 600}, lambda r, out: t_pause(r, out) or (230 <= r['first'] <= 400 or out.append(f"{r['first']} kills read after it (want about the last 240 and the new ones)")), lost=None),
    'a quiet spell': R({'minutes': 18, 'rate': 12, 'lag': 10, 'quiet': [2, 15], 'tail': 180}, t_quiet),
    'a gap at the live end': R({'minutes': 12, 'rate': 12, 'lag': 10, 'gaps': [{'at': 3, 'len': 3}]}, t_gap),
    'a gap, then the connection drops': R({'minutes': 20, 'rate': 12, 'lag': 10, 'gaps': [{'at': 2, 'len': 3}], 'bad': [{'from': 3.4, 'to': 5, 'kind': 'net'}]}, none),
    'the connection hangs for 3 minutes': R({'minutes': 20, 'rate': 12, 'lag': 10, 'bad': [{'from': 5, 'to': 8, 'kind': 'hang'}]}, t_bad(8), miss=True),
    'answers that stall halfway for 3 minutes': R({'minutes': 20, 'rate': 12, 'lag': 10, 'bad': [{'from': 5, 'to': 8, 'kind': 'stall'}]}, t_bad(12), miss=True),
    'it hangs during the read-back': R({'minutes': 14, 'rate': 12, 'lag': 20, 'bad': [{'from': 0.1, 'to': 4, 'kind': 'hang'}]}, t_bad(45)),
    'it drops during the read-back': R({'minutes': 14, 'rate': 12, 'lag': 20, 'bad': [{'from': 0.1, 'to': 3, 'kind': 'net'}]}, t_bad(20), miss=True),
    'it drops for 10 minutes, live': R({'minutes': 30, 'rate': 12, 'lag': 10, 'bad': [{'from': 5, 'to': 15, 'kind': 'net'}]}, t_bad(20, 300 + 540), miss=True),
    'one unreadable file': R({'minutes': 6, 'rate': 12, 'lag': 10, 'badfiles': [-100]}, t_files(1, 90), miss=True, lost=1),
    '20 unreadable files in a row': R({'minutes': 14, 'rate': 12, 'lag': 10, 'badfiles': list(range(-100, -80))}, t_files(20, 480), miss=True, lost=20),
    'Intel off and on 3 times in 30 s': R({'minutes': 10, 'rate': 12, 'lag': 10, 'restarts': [2, 2.25, 2.5]}, lambda r, out: len([x for x in r['seqAt'] if 115 <= x < 178]) == 1 or out.append(f"sequence.json at {r['seqAt']} s (want one for the three)")),
    'nothing readable from the start, off and on': R({'minutes': 12, 'rate': 12, 'lag': 10, 'bad': [{'from': 0, 'to': 1.5, 'kind': 'net'}], 'restarts': [0.3], 'from': 0, 'after': 300}, lambda r, out: r['notes'] and out.append(f"notes {r['notes']} (want none: INTEL-06 is the strip's)"), miss=True),
}
MUT1 = [
    ('the read-back past sequence.json\'s number', 'a start on a slow night', 'Math.min(IT_KILL_PER_TICK_BACK, kf.target - from + 1)', 'IT_KILL_PER_TICK_BACK'),
    ('kills still caught up on counted as new', 'a start, 15 kills a minute, sequence.json 40 behind', 'got.push({rec, history: !kf.head, n: kf.seq})', 'got.push({rec, history: false, n: kf.seq})'),
    ('live at sequence.json\'s number', 'a start, 4 kills a minute, sequence.json 30 behind', 'const mw = itR2MissWait(); if(mw){ kf.waitUntil = Date.now() + mw; break; }   // 101: any read may find nothing', 'kf.head = true; const mw = itR2MissWait(); if(mw){ kf.waitUntil = Date.now() + mw; break; }'),
    ('the kill reader running in a wormhole (113)', 'five minutes in a wormhole', 'if(itInJ()){ if(!kf.paused){ kf.paused = true; bgPaint(); } return; }', ''),
    ('kills from the wormhole counted as new (113)', 'five minutes in a wormhole', 'kf.paused = false; kf.head = false; kf.lastGot = Date.now(); kf.stuckAt = 0;', 'kf.paused = false; kf.lastGot = Date.now(); kf.stuckAt = 0;'),
    ('a batch read on the way in lost (113)', 'into a wormhole while kills are being read', "        if(itInJ()) return;", ''),
    ('a new kill read on the way in lost (113)', 'in just after a read was sent, again and again', "if(itInJ()) kf.seq = Math.min(kf.seq, got[0].n); else await itKills", "await itKills"),
    ('everything since read, not the last 240 (113)', '40 minutes in a wormhole, only the last 240 read', 'if(gen !== it.gen) return;\n      if(s + 1 - IT_KILL_BACK > kf.seq) kf.seq = s + 1 - IT_KILL_BACK;\n      kf.paused', 'if(gen !== it.gen) return;\n      kf.paused'),
    ('the count not checked inside a batch', '25 numbers missing in a row', 'if(path !== IT_R2_SEQ && itR2MissWait()) return IT_R2_HALT;', ''),
    ('failed reads not counted', '20 unreadable files in a row', 'catch(e){ itR2Miss.push(Date.now());', 'catch(e){'),
    ('a whole batch sent again into a dead connection', 'it hangs during the read-back', 'one = itR2FailAt > itR2ReadAt && !kf.skipMode;', 'one = false;'),
    ('a failing sequence.json on top of the eight', 'it drops during the read-back', 'const full = itR2FailAt > itR2ReadAt && !it.kf.skipMode ? itR2MissWait() : 0;', 'const full = 0;'),
    ('a run of unreadable files asked again with no room', '20 unreadable files in a row', 'if(!kf.skipMode || itR2MissRoom() >= net.length){', 'if(true){'),
    ('quiet counted from sequence.json\'s read', 'a steady half hour', 'const quiet = Date.now() - kf.lastGot,', 'const quiet = Date.now() - kf.seqAt,'),
    ('sequence.json after one quiet minute', 'a quiet spell', 'const IT_KILL_RESEQ_MS = 5 * 60000;', 'const IT_KILL_RESEQ_MS = 60000;'),
    ('always 6 s between asks', 'a quiet spell', 'IT_KILL_WAIT1_MS = 15000;', 'IT_KILL_WAIT1_MS = 6000;'),
    ('the look ahead reads past without a later kill', 'a quiet spell', 'if(ahead && ahead !== IT_R2_NET && ahead !== IT_R2_HALT) kf.target', 'kf.target'),
    ('no look ahead', 'a gap at the live end', 'IT_KILL_PEEK_MS = 60000;', 'IT_KILL_PEEK_MS = 6000000;'),
    ('a failed read read past as a gap', 'a gap, then the connection drops', 'if(!net && kf.seq <= kf.target){', 'if(kf.seq <= kf.target){'),
    ('no time limit', 'the connection hangs for 3 minutes', 'const IT_R2_TIMEOUT_MS = 20000;', 'const IT_R2_TIMEOUT_MS = 20000000;'),
    ('the body read outside the time limit', 'answers that stall halfway for 3 minutes', "body = a.ok ? await a.text() : '';", "body = '';", 'json: async () => JSON.parse(body)', 'json: () => a.json()'),
    ('the kept sequence.json answer taken as "it reads now"', 'it drops during the read-back', 'if(!itR2SeqWait()) await itKillSeq();', 'if(true){ await itKillSeq(); itR2ReadAt = Date.now(); }'),
    ('waits that overshoot the five minutes', 'it drops for 10 minutes, live', ', due > IT_KILL_WAIT_MS ? due : Infinity);', ', Infinity);'),
    ('the minute kept per start of Intel', 'Intel off and on 3 times in 30 s', 'function itR2SeqWait(){ return itR2Seq ?', 'function itR2SeqWait(){ return itR2Seq && it.kf.seqAt ?'),
    ('the page\'s own waiting counted as a failure', 'nothing readable from the start, off and on', 'else if(e.floor) kf.waitUntil = e.floor;', ''),
]
def part1():
    for name, fn in C.items():
        try: o = fn(PAGE)
        except Exception as e: o = [f'error: {str(e)[:300]}']
        check(not o, f'{name}: {o if o else "as planned"}')
    for name, case, *sw in MUT1:
        pg, miss = PAGE, [a for a in sw[::2] if PAGE.count(a) != 1]
        if miss: check(False, f'mutant "{name}": its text is in the page once ({[PAGE.count(a) for a in miss]})'); continue
        for a, b in zip(sw[::2], sw[1::2]): pg = pg.replace(a, b, 1)
        try: o = C[case](pg)
        except Exception as e: o = [f'error: {str(e)[:120]}']
        check(bool(o) and not o[0].startswith('error'), f'mutant "{name}" fails its case ({str(o[:1])[:170]})')

# ---- 2. the page, its requests left hanging ----
LIMITS = [('ESI_TIMEOUT_MS = 30000, ESI_BODY_MS = 60000', 'ESI_TIMEOUT_MS = 6000, ESI_BODY_MS = 9000'), ('IT_AGE_SLOW_MS = 30000', 'IT_AGE_SLOW_MS = 1500')]
def part2():
    sys.path.insert(0, HERE); from off_downtime import off_downtime
    page = PAGE
    for a, b in LIMITS:
        if page.count(a) != 1: check(False, f'the page has {a!r} to shorten ({page.count(a)})'); return
        page = page.replace(a, b)
    page, _ = off_downtime(page)
    src = open(os.path.join(HERE, 'intel_check.py'), encoding='utf-8').read()
    src = src[:src.index('with sync_playwright() as p:')]
    src = src.replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE), 1)
    ns = {'__file__': os.path.join(HERE, 'intel_check.py'), '__name__': 'intel_check_prefix'}
    exec(compile(src, 'intel_check.py', 'exec'), ns)
    W, line, tick, M = ns['W'], ns['line'], ns['tick'], ns['M']
    td = tempfile.mkdtemp(prefix='badconn'); n = [0]
    def put(text): n[0] += 1; f = os.path.join(td, f'p{n[0]}.html'); open(f, 'w', encoding='utf-8').write(text); return f
    net = {'mode': 'ok', 'status': 0}
    STALL = "(() => { const f = window.fetch; window.fetch = function(u, o){ if(!window.__stall || !String(u).includes(window.__stall)) return f.apply(this, arguments); const s = o && o.signal; return Promise.resolve(new Response(new ReadableStream({start(c){ c.enqueue(new TextEncoder().encode('[{')); if(s) s.addEventListener('abort', () => c.error(s.reason)); }}), {status: 200, headers: {'content-type': 'application/json'}})); }; })();"
    def any_req(r):
        if '/status/' in r.request.url: net['status'] += 1
        if net['mode'] == 'hang': net.setdefault('held', []).append(r); return   # never answered
        if net['mode'] == 'fail': return r.abort('failed')
        return r.fallback()
    def open_page(b, text, errs):
        ctx = b.new_context(bypass_csp=True, viewport={'width': 1440, 'height': 1000}); ctx.on('page', lambda pg: pg.on('pageerror', lambda e: errs.append(str(e))))
        ctx.add_init_script(ns['FS']); ctx.add_init_script(STALL); ns['route'](ctx); ctx.route(re.compile(r'https://(esi\.evetech\.net|r2z2\.zkillboard\.com)/.*'), any_req)
        net.update(mode='ok', status=0, held=[]); pg = ctx.new_page(); f = 'file://' + put(text); pg.goto(f)
        pg.evaluate("(s) => { localStorage.setItem('dscanSide', JSON.stringify(s)); localStorage.setItem('dscanIntel', JSON.stringify({channels: ['region.intel'], me: 95000001, range: 3, killRange: 3, sound: false, notify: false, forget: 15, hideFriendly: true})); }", ns['SIDE'])
        pg.reload(); pg.wait_for_timeout(400); ns['setup_logs'](pg); pg.eval_on_selector('#tabBtnIntel', 'b => b.click()'); ns['it_folder'](pg); pg.wait_for_timeout(300); pg.click('#intelSw')
        pg.wait_for_function("() => it.on && it.names && !it.busy && it.feed.length > 0", timeout=30000); pg.wait_for_timeout(500); return ctx, pg
    import time
    AGE = "() => { const r = [...document.querySelectorAll('#itFeedList .it-fd')].find(x => x.textContent.includes('Kirra Longtail')); return r ? r.textContent.match(/\\d+ ?(s|min)( \\d+ ?s)?/g).join('|') : ''; }"
    SAY = "() => { bgPaintNow(); itRender(true); return {strip: document.getElementById('sysStrip').innerText, gauge: document.getElementById('bgSegs').innerText.replace(/\\s+/g, ' '), feed: (document.querySelector('#intelPanel [data-it-why]') || {}).innerText || '', st: (() => { const d = document.createElement('div'); d.innerHTML = itStatusHtml(); return d.textContent; })()}; }"
    def hung(b, text, errs):   # a report waits for a pilot's name that never comes
        out = []; ctx, pg = open_page(b, text, errs)
        net['mode'] = 'hang'; W(pg, ns['F_INTEL'], line(time.time(), 'Scout Alt', 'T5ZI-S Corvin Morrow loki'))
        try: pg.wait_for_function("() => it.busy && window.performance", timeout=6000); pg.wait_for_timeout(1000)
        except Exception: pass
        d0 = pg.evaluate("() => [it.busy, it.drawNow]"); pg.wait_for_timeout(3600); d1 = pg.evaluate("() => [it.busy, it.drawNow]")
        if not (d0[0] and d1[0]): out.append(f'the pass was not waiting ({d0[0]}, {d1[0]}): the case tests nothing')
        if d1[1] - d0[1] < 1400: out.append(f'the ages were not drawn again while a lookup hung ({d1[1] - d0[1]} ms between two looks 3.6 s apart)')
        try: pg.wait_for_function("() => !it.busy || it.feed.some(e => (e.raw || '').includes('Corvin Morrow'))", timeout=9000)
        except Exception: out.append('the pass still waiting 13 s after the connection hung (the limit is 6 s here)')
        try: pg.wait_for_function("() => esiDownNow()", timeout=9000)
        except Exception: out.append('nothing said about ESI')
        s = pg.evaluate(SAY)
        if s['strip'] != "EVE's ESI isn't answering. It may be down, or your connection may be bad. Checking every minute.": out.append(f"the strip: {s['strip']!r}")
        if 'ESI no answer' not in s['gauge']: out.append(f"the gauge: {s['gauge']!r}")
        if s['feed'] != "No new kills: EVE's ESI isn't answering. It may be down, or your connection may be bad.": out.append(f"the Feed note: {s['feed']!r}")
        if "kills: EVE's ESI isn't answering" not in s['st']: out.append(f"the status line: {s['st']!r}")
        net['mode'] = 'ok'
        W(pg, ns['F_INTEL'], line(time.time(), 'Scout Alt', '8WA-Z6 Marrek Ketter sabre'))
        try: pg.wait_for_function("() => it.feed.some(e => (e.raw || '').includes('8WA-Z6 Marrek Ketter'))", timeout=20000)
        except Exception: out.append('a chat line written after the connection came back was not read within 20 s')
        ctx.close(); return out
    def down(b, text, errs):   # ESI failing at once: "down", as before
        out = []; ctx, pg = open_page(b, text, errs); net['mode'] = 'fail'; k = net['status']
        pg.evaluate("() => { resolveNamesToIds(['Nobody Here Yet']).catch(() => 0); }")
        try: pg.wait_for_function("() => esiDownNow()", timeout=8000)
        except Exception: out.append('nothing said about ESI')
        s = pg.evaluate(SAY)
        if not s['strip'].startswith("EVE's ESI is down (maintenance).") or 'ESI down' not in s['gauge']: out.append(f"ESI failing at once: {s['strip']!r}, {s['gauge']!r} (want \"is down\")")
        if net['status'] - k != 1: out.append(f"{net['status'] - k} /status/ asked (want one)")
        ctx.close(); return out
    def slow(b, text, errs):   # an answer inside the limit; one that stalls halfway
        out = []; ctx, pg = open_page(b, text, errs)
        pg.evaluate("() => { const f = window.fetch; window.fetch = async function(u, o){ if(!String(u).includes('/slow/')) return f.apply(this, arguments); await new Promise((r, j) => { setTimeout(r, 4000); if(o && o.signal) o.signal.addEventListener('abort', () => j(o.signal.reason)); }); return new Response('[1]', {status: 200}); }; }")
        r = pg.evaluate("async () => { try{ return await (await esiFetch(ESI + '/slow/', undefined, 'status')).json(); }catch(e){ return String(e); } }")
        if r != [1]: out.append(f'an answer after 4 s of 6: {r!r}')
        r = pg.evaluate("""async () => { window.__stall = '/stalled/'; const t = Date.now(), k = {};
          const a = await Promise.race([esiFetch(ESI + '/stalled/', undefined, 'status').then(x => x.json()).then(() => 'read', e => String(e && e.message)), new Promise(r => setTimeout(() => r('still waiting'), 13000))]); window.__stall = ''; return [a, Date.now() - t]; }""")
        if r[0] in ('read', 'still waiting') or not 8500 <= r[1] <= 11500: out.append(f'an answer that stalls halfway: {r} (want it given up at 9 s)')
        ctx.close(); return out
    P = {'every request left hanging': hung, 'ESI failing at once': down, 'a slow answer, a stalled one': slow}
    MUT2 = [
        ('no time limit on ESI', hung, 'ac ? stop(ESI_TIMEOUT_MS,', 'false ? stop(ESI_TIMEOUT_MS,'),
        ('the ages drawn only at a pass\'s end', hung, 'if(slow && it.drawNow', 'if(false && it.drawNow'),
        ('your own connection called ESI down', hung, 'function esiSilent(){ return esiDownNow() && esiDown.slow; }', 'function esiSilent(){ return false; }'),
        ('ESI down never said', down, 'function esiSilent(){ return esiDownNow() && esiDown.slow; }', 'function esiSilent(){ return esiDownNow(); }'),
        ('no limit on the whole answer', slow, 'if(ac) stop(ESI_BODY_MS', 'if(false) stop(ESI_BODY_MS'),
        ('the limit far too short', slow, 'ESI_TIMEOUT_MS = 6000,', 'ESI_TIMEOUT_MS = 2000,'),
    ]
    with ns['sync_playwright']() as p:
        b = p.chromium.launch(); errs = []
        for name, fn in P.items():
            try: o = fn(b, page, errs)
            except Exception as e: o = [f'error: {str(e)[:400]}']
            check(not o, f'{name}: {o if o else "as planned"}')
        check(not errs, f'no page errors {errs[:3]}')
        for name, fn, a, bb in MUT2:
            if page.count(a) != 1: check(False, f'mutant "{name}": its text is in the page once ({page.count(a)})'); continue
            try: o = fn(b, page.replace(a, bb, 1), [])
            except Exception as e: o = [f'error: {str(e)[:120]}']
            check(bool(o) and not o[0].startswith('error'), f'mutant "{name}" fails its case ({str(o[:1])[:200]})')
        b.close()
if ONLY != 'page': part1()
if ONLY != 'reader': part2()
print(f'\nFAILURES: {fails}')
sys.exit(1 if fails else 0)
