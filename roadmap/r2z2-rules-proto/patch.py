#!/usr/bin/env python3
"""patch.py: the R2Z2 reader fix, applied to a copy of index.html (research prototype; the build writes its own).

Rebuilt 2026-12-12 (research session) from backlog-11's description of the 2026-12-08 prototype, against main 2b4241b, and
brought in line with zKillboard's R2Z2 client rules as changed on 2026-12-12 (setup/r2z2/AGENTS.md at 6450bfd).

Usage: python3 -I patch.py <index.html> <out.html> [--cap N] [--quiet A,B|none] [--reseq MIN] [--peek] [--no-floor]
  --cap N      at most N misses (404s and unreadable answers) in any 60 s, page-wide (default 8)
  --quiet A,B  after a 404 at the live edge wait A s once no kill came for a minute, B s after 5 minutes (default 15,30)
  --reseq MIN  sequence.json while live at most every MIN minutes (default 5)
  --peek       when stuck on a number for a minute, look once 5 numbers ahead (the 2026-12-08 prototype's gap handling)
Changes, all in the reader (itR2Fetch, itKillSeq, itKillPump) and its constants:
  1. the read-back stops at sequence.json's number; past it the reader goes one at a time (live);
  2. a page-wide miss count: at most --cap 404s or unreadable answers in any 60 s (zKillboard: never more than 11 a minute);
  3. quiet waits after a 404: 6 s, 15 s after a minute without a kill, 30 s after five;
  4. sequence.json while live at most every --reseq minutes, and never two reads within 60 s by any path (zKillboard: block at
     more than 10 in a UTC minute; "no more often than once every few minutes");
  5. every R2Z2 read has a 20 s time limit (zKillboard: "Set connection and response timeouts"); a read that runs out is a failed read;
  6. live reads that fail in a row back off: 30 s, 60 s, ... at most 5 min, with jitter (zKillboard: "bounded exponential backoff and jitter").
"""
import argparse

def sub(s, old, new, count=1):
    n = s.count(old)
    if n != count: raise SystemExit(f'patch: expected {count} of {old[:80]!r}, found {n}')
    return s.replace(old, new)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('out')
    ap.add_argument('--cap', type=int, default=8); ap.add_argument('--quiet', default='15,30'); ap.add_argument('--reseq', type=float, default=5)
    ap.add_argument('--peek', action='store_true'); ap.add_argument('--no-floor', action='store_true')
    a = ap.parse_args()
    s = open(a.src, encoding='utf-8').read()
    q1, q2 = (6, 6) if a.quiet == 'none' else map(int, a.quiet.split(','))

    # ---- constants ----
    s = sub(s, "const IT_KILL_RESEQ_MS = 60000;", f"const IT_KILL_RESEQ_MS = {int(a.reseq * 60000)};")
    s = sub(s, "const IT_KILL_SLOW_MS = 5 * 60000;", "const IT_KILL_SLOW_MS = 5 * 60000;" + f"""
// R2Z2 client rules (zKillboard setup/r2z2/AGENTS.md, 6450bfd, 2026-12-12): never more than 11 404s a minute per address; more than
// 10 sequence.json reads in a UTC minute blocks the address for an hour; time limits on every read; failed reads back off with jitter
const IT_R2_MISS_MAX = {a.cap}, IT_R2_MISS_WIN_MS = 60000;   // at most this many 404s or unreadable answers in any 60 s, page-wide
const IT_R2_SEQ_FLOOR_MS = {0 if a.no_floor else 60000};               // never two sequence.json reads within this, by any path
const IT_R2_TIMEOUT_MS = 20000;                // a read with no whole answer in 20 s is a failed read
const IT_KILL_QUIET1_MS = 60000, IT_KILL_WAIT1_MS = {q1 * 1000};   // no kill for a minute: after a 404 wait this long
const IT_KILL_QUIET2_MS = 5 * 60000, IT_KILL_WAIT2_MS = {q2 * 1000}; // no kill for five
const IT_KILL_NET_MAX_MS = 5 * 60000;         // live reads failing in a row: 30 s, 60 s, ... at most this
const IT_KILL_PEEK = {5 if a.peek else 0};                      // stuck a minute on one number: look this many ahead once (0: never)""")

    # ---- itR2Fetch: time limit, whole answer read inside it, misses counted ----
    s = sub(s, "let itR2Times = [];", "let itR2Times = [], itR2Miss = [], itR2SeqLast = null;\n"
        "function itR2MissAdd(){ itR2Miss.push(Date.now()); }\n"
        "function itR2MissWait(){   // ms until another miss is allowed (0: now)\n"
        "  const now = Date.now(); while(itR2Miss.length && now - itR2Miss[0] >= IT_R2_MISS_WIN_MS) itR2Miss.shift();\n"
        "  return itR2Miss.length < IT_R2_MISS_MAX ? 0 : itR2Miss[0] + IT_R2_MISS_WIN_MS - now + 50;\n"
        "}")
    s = sub(s, """  let r;
  try{ r = await fetch(`${IT_R2Z2}${path}`); }
  catch(e){ if(kf && !kf.head && !kf.skipMode && !kf.retrying) kf.halt = true; return IT_R2_NET; }""",
"""  let r;
  const ac = typeof AbortController === 'function' ? new AbortController() : null;
  const tmo = ac ? setTimeout(() => ac.abort(), IT_R2_TIMEOUT_MS) : 0;
  try{
    const a = await fetch(`${IT_R2Z2}${path}`, ac ? {signal: ac.signal} : undefined);
    const body = a.ok ? await a.text() : '';   // the whole answer inside the time limit
    r = {status: a.status, ok: a.ok, json: async () => JSON.parse(body)};
  }
  catch(e){ itR2MissAdd(); if(kf && !kf.head && !kf.skipMode && !kf.retrying) kf.halt = true; return IT_R2_NET; }
  finally{ if(tmo) clearTimeout(tmo); }
  if(r.status === 404) itR2MissAdd();""")

    # ---- itKillSeq: the floor ----
    s = sub(s, """async function itKillSeq(){   // zKillboard's newest number (sequence.json); kept as kf.target, with when it was read
  const r = await itR2Fetch('/ephemeral/sequence.json');""",
"""async function itKillSeq(){   // zKillboard's newest number (sequence.json); kept as kf.target, with when it was read
  if(itR2SeqLast && Date.now() - itR2SeqLast.at < IT_R2_SEQ_FLOOR_MS){   // asked under a minute ago (any path, any start): not again
    if(itR2SeqLast.ok){ if(itR2SeqLast.s > it.kf.target) it.kf.target = itR2SeqLast.s; it.kf.seqAt = itR2SeqLast.at; return itR2SeqLast.s; }   // its answer
    const x = new Error('sequence.json asked under a minute ago'); x.floor = itR2SeqLast.at + IT_R2_SEQ_FLOOR_MS; throw x;   // that one failed: wait, nothing counted
  }
  itR2SeqLast = {at: Date.now(), ok: false, s: 0};   // counted when sent, whatever comes back
  const r = await itR2Fetch('/ephemeral/sequence.json');""")
    s = sub(s, """  const s = Number((await r.json()).sequence) || 0;
  it.kf.seqAt = Date.now();""", """  const s = Number((await r.json()).sequence) || 0;
  it.kf.seqAt = Date.now(); itR2SeqLast = {at: itR2SeqLast.at, ok: true, s};""")

    # ---- read-back: never past sequence.json's number ----
    s = sub(s, """        const from = kf.seq, part = [];
        let recs = await Promise.all(Array.from({length: IT_KILL_PER_TICK_BACK}, (_, i) => gen === it.gen ? itKillGet(from + i) : null));""",
"""        const from = kf.seq, part = [], len = Math.min(IT_KILL_PER_TICK_BACK, kf.target - from + 1);
        if(len <= 0){ kf.head = true; kf.netRun = 0; break; }   // up to sequence.json's number: live from here, one at a time
        const bw = itR2MissWait(); if(bw){ kf.waitUntil = Date.now() + bw; break; }   // gaps used up the cap: the next batch waits
        let recs = await Promise.all(Array.from({length: len}, (_, i) => gen === it.gen ? itKillGet(from + i) : null));""")

    # ---- live: the miss cap, quiet waits, failed reads backing off, the optional look ahead ----
    s = sub(s, """      for(let n = 0; n < IT_KILL_PER_TICK && gen === it.gen; n++){
        let rec = await itKillGet(kf.seq);
        if(rec === IT_R2_NET) rec = null;   // live, one at a time: a read that failed is "not there yet" (LESSON #89), asked again in 6 s at the earliest
        if(rec){ got.push({rec, history: false}); itFeedNote(rec); kf.seq++; kf.lastGot = Date.now(); kf.allSkip = 0; continue; }""",
"""      for(let n = 0; n < IT_KILL_PER_TICK && gen === it.gen; n++){
        const mw = itR2MissWait();   // any read may 404: within the cap
        if(mw){ kf.waitUntil = Date.now() + mw; break; }
        let rec = await itKillGet(kf.seq);
        const net = rec === IT_R2_NET;
        if(net) rec = null;   // live, one at a time: a read that failed is "not there yet" (LESSON #89)
        if(rec){ got.push({rec, history: false}); itFeedNote(rec); kf.seq++; kf.lastGot = Date.now(); kf.allSkip = 0; kf.netRun = 0; kf.stuck = 0; continue; }
        if(net){ kf.netRun = (kf.netRun || 0) + 1; if(kf.netRun >= 3){ kf.waitUntil = Date.now() + Math.min(IT_KILL_NET_MAX_MS, 30000 * 2 ** (kf.netRun - 3)) * (0.8 + 0.4 * Math.random()); break; } }
        else kf.netRun = 0;
        if(!kf.stuck || kf.stuck.n !== kf.seq) kf.stuck = {n: kf.seq, at: Date.now(), peeked: false};
        if(IT_KILL_PEEK && kf.seq > kf.target && !kf.stuck.peeked && Date.now() - kf.stuck.at >= 60000 && !itR2MissWait()){
          kf.stuck.peeked = true;   // stuck a minute: is a later one there? then this one is a gap
          const ahead = await itKillGet(kf.seq + IT_KILL_PEEK);
          if(gen !== it.gen) return;
          if(ahead && ahead !== IT_R2_NET && ahead !== IT_R2_HALT){ kf.target = Math.max(kf.target, kf.seq + IT_KILL_PEEK); }
        }""")
    s = sub(s, """        kf.waitUntil = Date.now() + IT_KILL_WAIT_MS; break;   // not there yet ("too soon"): the same number again in 6 s""",
"""        const quiet = Date.now() - kf.lastGot;
        kf.waitUntil = Date.now() + (quiet >= IT_KILL_QUIET2_MS ? IT_KILL_WAIT2_MS : quiet >= IT_KILL_QUIET1_MS ? IT_KILL_WAIT1_MS : IT_KILL_WAIT_MS); break;   // not there yet: the same number again""")
    s = sub(s, """    if(e.r2stop){ kf.waitUntil = itR2Stopped() || Date.now() + IT_R2_STOP_MS; it.kfNote = itR2StopNote(); }   // v2026.10.30.3: an hour, said once, nothing sent
    else {""", """    if(e.r2stop){ kf.waitUntil = itR2Stopped() || Date.now() + IT_R2_STOP_MS; it.kfNote = itR2StopNote(); }   // v2026.10.30.3: an hour, said once, nothing sent
    else if(e.floor){ kf.waitUntil = e.floor; }   // sequence.json's minute floor: wait for it, no failure counted
    else {""")
    open(a.out, 'w', encoding='utf-8').write(s)
    print(f'patched -> {a.out} (cap {a.cap}, quiet {q1},{q2} s, sequence.json every {a.reseq} min, peek {"5" if a.peek else "off"})')

if __name__ == '__main__':
    main()
