"""System dossier prototype, part 2 (2026-12-16, the owner's second question round), applied after patch.py: a big battle summarized (Q6), EVE's
past-hour NPC kills (Q2), system names that open the dossier (Q3), a corporation's alliance in the Group Analyzer (his mockup answer).
Every replacement must match exactly once."""

def patch2(s):
    def rep(old, new, n=1):
        nonlocal s
        c = s.count(old)
        if c != n: raise SystemExit(f'patch2: {c} matches (wanted {n}) for: {old[:110]!r}')
        s = s.replace(old, new)

    # ==== A. a corporation's dossier shows its alliance, as the Pilot Analyzer's side panel does; a press opens it, and a crumb leads back ====
    rep("    let h = `<div class=\"gd-strip\">${paAffOrgHtml(g.kind, g.id, {name: g.name, ticker: g.ticker})}`;\n    if(g.kind === 'corporation' && info.alliance_id) h += `<span class=\"f\">in ${orgTickerHtml('alliance', info.alliance_id)}</span>`;\n",
        "    let h = `<div class=\"gd-strip\"><div class=\"gd-orgs\">${paAffOrgHtml(g.kind, g.id, {name: g.name, ticker: g.ticker})}${f.alli ? paAffOrgHtml('alliance', f.alli.id, f.alli, true) : ''}</div>`;\n")
    rep("    if(gen !== gd.gen) return;\n    if(o){ g.name = o.name || g.name;",
        "    const al = g.kind === 'corporation' && info && info.alliance_id ? await getOrg('alliance', info.alliance_id).catch(() => null) : null;\n    if(gen !== gd.gen) return;\n    if(o){ g.name = o.name || g.name;")
    rep("gd.facts = {info: info || {}, corps:", "gd.facts = {info: info || {}, alli: g.kind === 'corporation' && info && info.alliance_id ? {id: info.alliance_id, name: (al && al.name) || '', ticker: (al && al.ticker) || ''} : null, corps:")
    rep("function gdCrumbHtml(p){ return `In <button type=\"button\" data-gd-back=\"1\">${escapeHtml(p.name || 'the alliance')}</button>`; }",
        "function gdCrumbHtml(p){ return `<button type=\"button\" data-gd-back=\"1\">${escapeHtml(`‹ Back to ${p.name || 'the corporation'}`)}</button>`; }")
    rep("on = !!(p && gd.g && gd.g.kind === 'corporation');", "on = !!(p && gd.g && gd.g.kind === 'alliance' && p.kind === 'corporation');")   # a corporation's own alliance is in its strip now
    rep("    if(ds.gdPilot){ gdToPilot(", "    if(ds.gdGo && cfg.tab === 'group'){ const [kind, id] = ds.gdGo.split(':'); gdOpen({kind, id: Number(id), name: ds.gdNm || ''}, {kind: gd.g.kind, id: gd.g.id, name: gd.g.name}); return; }   // the strip's alliance\n    if(ds.gdPilot){ gdToPilot(")

    # ==== B. a big battle: zKillboard's battle report, else a summary from pages spread over it; Read all of it ====
    rep("  // A system's dossier (D9-D11): its kill list only", """  // What's newest is already drawn; find where the battle at the cut began (pages 10, 20, 40, 80, then halving back) and keep every page read as a
  // sample of it. The build asks /api/related/ first, one request for three hours; the mockup's always answers complete: false, as the two giants did
  function sdRunsOn(list){ const t = list.map(k => Date.parse(k.killmail_time)).sort((a, b) => b - a); return t.findIndex((x, i) => i && t[i - 1] - x > GD_FIGHT_GAP_MS); }   // -1: no quiet half hour in it
  async function sdProbe(s, n){
    const p = await gdPage(s.g, 'kills', n, s.force), have = new Set(s.kills.map(k => k.killmail_id)), got = await gdResolve(p.data, (x) => gdTrimKill(x, s.g));
    s.kills.push(...got.filter(k => !have.has(k.killmail_id))); s.got.add(n);
    return {p, got, cut: sdRunsOn(got), in: p.n === PD_PAGE_N && sdRunsOn(got) < 0};
  }
  async function sdSkim(s, gen, say){
    const big = gdFights(s.kills, [], true).reduce((o, f) => !o || Math.min(...f.map(i => i.t)) < o.t ? {t: Math.min(...f.map(i => i.t)), t1: Math.max(...f.map(i => i.t))} : o, null);
    const day = new Date(big.t), stamp = `${day.toISOString().slice(0, 13).replace(/[-T]/g, '')}00`;
    const rep = await zkbCachedJson(`${ZKB}/related/${s.g.id}/${stamp}/`, false, 'battle report', 'object', {who: cardName('sysan')}).catch(() => null); if(gen !== gd.gen) return null;
    s.report = rep && rep.data && rep.data.complete === false ? 'too big' : 'none';
    let lo = s.at, hi = null, last = null, n = lo;
    while(hi === null && n < 100){ n = Math.min(100, n * 2); say(); const r = await sdProbe(s, n); if(gen !== gd.gen) return null; if(r.in) lo = n; else { hi = n; last = r; } }
    while(hi !== null && hi - lo > 1){ const m = (lo + hi) >> 1; say(); const r = await sdProbe(s, m); if(gen !== gd.gen) return null; if(r.in) lo = m; else { hi = m; last = r; } }
    const tail = last ? last.got.map(k => Date.parse(k.killmail_time)).sort((a, b) => b - a) : [], own = last ? (last.cut < 0 ? tail : tail.slice(0, last.cut)) : [];
    const loT = Math.min(...s.kills.map(k => Date.parse(k.killmail_time)).filter(t => !tail.includes(t)));
    const after = s.kills.filter(k => Date.parse(k.killmail_time) > big.t1).length, t0 = own.length && loT - own[0] <= GD_FIGHT_GAP_MS ? own[own.length - 1] : loT, nOwn = t0 === loT ? 0 : own.length;
    s.at = hi === null ? lo : hi;
    const miss = []; for(let i = 1; i <= s.at; i++) if(!s.got.has(i)) miss.push(i);
    const b = {t0, t1: big.t1, n: lo * PD_PAGE_N - after + nOwn, miss}; if(miss.length) s.bats.push(b);
    return last ? last.p : null;
  }
  // the fights inside a summarized battle's time are one
  function sdJoin(raw){
    const bats = (gd.st && gd.st.bats) || []; if(!bats.length) return raw;
    const out = []; for(const f of raw){ const t = f[0].t, b = bats.find(x => t >= x.t0 - GD_FIGHT_GAP_MS && t <= x.t1); if(!b) out.push(f); else if(b.f) b.f.push(...f); else { b.f = [...f]; out.push(b.f); } }
    for(const b of bats){ if(b.f){ b.f.sort((x, y) => x.t - y.t); b.f.sum = b; } delete b.f; } return out;
  }
  // Read all of it: the pages the summary skipped, at most SD_PAGES_MAX a press
  async function sdWhole(i){
    const s = gd.st, gen = gd.gen, f = gd.d && gd.d.F[i], b = f && f.sum; if(!b || b.busy) return;
    const want = b.miss.slice(0, SD_PAGES_MAX); b.busy = {i: 0, n: want.length}; b.err = ''; gdRender();
    try{ for(const n of want){ await sdProbe(s, n); if(gen !== gd.gen) return; b.miss = b.miss.filter(x => x !== n); b.busy.i++; gdRender(); } }catch(e){ if(gen !== gd.gen) return; b.err = withCode(e.message, errorCodeOf(e)); }
    b.busy = null; if(!b.miss.length) s.bats = s.bats.filter(x => x !== b);
    await gdMake(gen); if(gen !== gd.gen) return; gdRender();
  }
  // A system's dossier (D9-D11): its kill list only""")
    rep("    const s = {g, kills: [], losses: [], pages: [], stop: null, force: !!force};\n    try{\n      while(!s.stop){\n        const p = await gdPage(g, 'kills', s.pages.length + 1, force); if(gen !== gd.gen) return;\n        s.pages.push(p);",
        "    const s = {g, kills: [], losses: [], pages: [], stop: null, force: !!force, at: 0, got: new Set(), bats: []};\n    try{\n      let left = SD_PAGES;\n      while(!s.stop){\n        let p = await gdPage(g, 'kills', ++s.at, force); if(gen !== gd.gen) return; left--; s.got.add(s.at);\n        s.pages.push(p);")
    rep(" : p.big ? 'big' : s.pages.length >= SD_PAGES && !(s.pages.length < SD_PAGES_MAX && sdInBattle(s.kills)) ? 'pages' : null;\n", """ : null;
        if(!s.stop && left <= 0){
          if(s.bats.length || !sdInBattle(s.kills)){ s.stop = 'pages'; break; }
          s.stop = 'pages'; gd.st = s; await gdMake(gen); if(gen !== gd.gen) return; gd.older = true; gdRender(); if(cfg.onOpen) cfg.onOpen(g);   // the newest 1,000 at once, the battle's beginning after
          p = await sdSkim(s, gen, () => setStatus(st, `A big battle goes back further than the newest ${(SD_PAGES * PD_PAGE_N).toLocaleString()} kills: finding where it began…`)); if(gen !== gd.gen) return;
          gd.older = false; left = SD_PAGES;
          s.stop = !p ? 'pages' : p.n < PD_PAGE_N ? 'all' : p.oldest !== null && Date.now() - p.oldest > SD_SPAN_MS ? 'd90' : null;
        }
""")
    rep("        if(!s.stop && s.pages.length > 1) setStatus(st, s.pages.length < SD_PAGES ? `Reading ${g.name}'s kills from zKillboard: page ${s.pages.length + 1}…` : `A big battle goes back further than the newest ${(SD_PAGES * PD_PAGE_N).toLocaleString()} kills: reading the rest, ${s.kills.length.toLocaleString()} so far…`);\n",
        "        if(!s.stop) setStatus(st, `Reading ${g.name}'s kills from zKillboard: page ${s.at + 1}…`);\n")
    rep("      const p = await gdPage(s.g, 'kills', s.pages.length + 1, s.force);\n", "      const p = await gdPage(s.g, 'kills', s.got ? ++s.at : s.pages.length + 1, s.force); if(s.got) s.got.add(s.at);\n")
    rep("const raw = gdFights(allKills, lossesRead, g.kind === 'system');", "const raw = sdJoin(gdFights(allKills, lossesRead, g.kind === 'system'));")
    rep("maxN: 0, nEmpty: 0, ts: [],", "maxN: 0, sum: items.sum || null, nEmpty: 0, ts: [],")
    rep("if(f.ts.length){ f.t0 = Math.min(...f.ts); f.t1 = Math.max(...f.ts); }", "if(f.ts.length && !f.sum){ f.t0 = f.ts.reduce((a, b) => Math.min(a, b)); f.t1 = f.ts.reduce((a, b) => Math.max(a, b)); }")
    rep("nKills: F.reduce((n, f) => n + f.kills.length, 0),", "nKills: F.reduce((n, f) => n + (f.sum ? f.sum.n : f.kills.length), 0), part: F.some(f => f.sum),")
    # its row: how long and how many are known; who and what come from the kills read
    rep("<b>${Number(f.pilots.size)}</b>${escapeHtml(` pilot${f.pilots.size === 1 ? '' : 's'}`)}<span class=\"gd-szt\"", "<b>${escapeHtml(f.sum ? `At least ${f.pilots.size.toLocaleString('en-US')}` : String(f.pilots.size))}</b>${escapeHtml(` pilot${f.pilots.size === 1 ? '' : 's'}`)}<span class=\"gd-szt\"")
    rep("title=\"${escapeHtml(gdNm(hl))}\">${gdIcoHtml(hl, 'sm')}${escapeHtml(`${gdNm(hl)} ${c}`)}</span>`;", "title=\"${escapeHtml(gdNm(hl))}\">${gdIcoHtml(hl, 'sm')}${escapeHtml(`${gdNm(hl)} ${c}${f.sum ? '+' : ''}`)}</span>`;")
    rep("  function gdDiedHtml(f){ return `", "  function gdDiedHtml(f){\n    if(f.sum) return `<span class=\"gd-res\"><b>${escapeHtml(f.sum.n.toLocaleString('en-US'))}</b> died<small title=\"${escapeHtml(sdSumTip(f))}\">summary</small></span>`;\n    return `")
    rep("<small>${escapeHtml(paIsk(f.iskK))}</small>${gdEmptyHtml(f.nEmpty)}</span>`; }", "<small>${escapeHtml(paIsk(f.iskK))}</small>${gdEmptyHtml(f.nEmpty)}</span>`;\n  }\n  function sdSumTip(f){ return `From ${f.kills.length.toLocaleString('en-US')} of its ${f.sum.n.toLocaleString('en-US')} kills, spread over the whole fight. Open it to read the rest.`; }")
    rep("    const by = new Map(), lo = new Map(); for(const k of f.kills){", "    const gp = (m) => { if(!f.sum) return gdTkListHtml(m, 2); let h = ''; for(const [k] of [...m].sort((a, b) => b[1] - a[1]).slice(0, 2)) h += gdTkHtml(k); return h; };\n    const by = new Map(), lo = new Map(); for(const k of f.kills){")
    rep("`<span>kills ${gdTkListHtml(by, 2)}</span>`}<span>lost ${gdTkListHtml(lo, 2)}</span></span>`;", "`<span>kills ${gp(by)}</span>`}<span>lost ${gp(lo)}</span></span>`;")
    # opened: the note and its button; a long list of deaths shows 20 first
    rep("    const fleet = cardName('fleet');\n", """    const fleet = cardName('fleet');
    if(f.sum){
      const b = f.sum, n = Math.min(b.miss.length, SD_PAGES_MAX), left = b.miss.length - n;
      let h = `<p class="sd-sum">${escapeHtml(`A summary, from ${f.kills.length.toLocaleString('en-US')} of ${b.n.toLocaleString('en-US')} kills spread over the fight. More pilots, groups and ships may have been there; the ISK lost isn't known.`)}</p>`;
      h += `<button type="button" data-sd-whole="${Number(i)}"${escapeHtml(b.busy ? ' disabled' : '')}>${gdSpinHtml(b.busy)}${escapeHtml(b.busy ? `Reading ${b.busy.i + 1 > b.busy.n ? b.busy.n : b.busy.i + 1} of ${b.busy.n}…` : `${left ? 'Read more of it' : 'Read all of it'} (${pdPl(n, 'request')})`)}</button>`;
      if(b.err) h += `<p class="gd-msg err">${escapeHtml(b.err)}</p>`;
      return h;
    }
""")
    rep("    if(!gd.d) return;\n    if(ds.gdView){", "    if(!gd.d) return;\n    if(ds.sdWhole){ sdWhole(Number(ds.sdWhole)); return; }\n    if(ds.gdView){")
    rep("gdSys() ? `Who died · ${ls.length}` :", "gdSys() ? (f.sum ? `Who died · ${ls.length.toLocaleString('en-US')} of ${f.sum.n.toLocaleString('en-US')}` : `Who died · ${ls.length.toLocaleString('en-US')}`) :")
    # Who died (and a group's own losses): GD_DEAD_FLAT or fewer as a plain list; more, by hull, closed, each opened a batch at a time (the owner,
    # 2026-12-16: "need a lazy load in groups for who died. large battles are going to be a mess with this layout.", then "set a reasonable max height w/ scrolling or
    # something"): each column is a box GD_BOX px tall at most that scrolls inside, hull headings sticky; a group's rows come GD_BATCH at a time as it's scrolled
    rep("    for(const l of [...ls].sort((a, b) => b.t - a.t)) h += gdLossHtml(l, gdHm(l.t), false);\n", "    h += gdDeadHtml(ls, i);\n")
    rep("  function gdPilotBtnHtml(p, hull){\n", """  function gdDeadHtml(ls, i){
    ls = [...ls].sort((a, b) => b.t - a.t); let h = '';
    if(ls.length <= GD_DEAD_FLAT){ for(const l of ls) h += gdLossHtml(l, gdHm(l.t), false); return h; }
    const by = new Map(); for(const l of ls){ if(!by.has(l.hull)) by.set(l.hull, []); by.get(l.hull).push(l); }
    for(const [hl, xs] of [...by].sort((a, b) => b[1].length - a[1].length)){
      const key = `d${i}:${hl}`, open = gd.hg.has(key), id = `l${i}_${hl}`;
      h += `<div class="gd-hg"><button type="button" class="gd-hgb" data-gd-hg="${escapeHtml(key)}" aria-expanded="${gdTfHtml(open)}" title="${escapeHtml(`${open ? 'Hide' : 'Show'} who lost a ${gdNm(hl)}`)}">${IT_CHEV}${gdIcoHtml(hl, 'lg')}<b>${escapeHtml(gdNm(hl))}</b><span class="cls">${escapeHtml(paIsk(xs.reduce((a, l) => a + (l.value || 0), 0)))}</span><span class="c">${Number(xs.length)}</span></button>`;
      if(open){ h += '<div class="gd-dl">'; h += gdLazyHtml(id, xs, gdDeadRowHtml) + '</div>'; }
      h += '</div>';
    }
    return h;
  }
  function gdDeadRowHtml(l){ return gdLossHtml(l, gdHm(l.t), false, true); }
  // a long list in a box: the first GD_BATCH rows, then as many again each time its end comes near (gdLazyOn, added in place, no redraw)
  function gdLazyHtml(id, xs, rowHtml){
    gd.lz.set(id, {xs, rowHtml}); const n = gd.lzN[id] || GD_BATCH; let h = '';
    for(const x of xs.slice(0, n)) h += rowHtml(x);
    if(xs.length > n) h += `<div class="gd-lz" data-gd-lz="${escapeHtml(id)}">${escapeHtml(`${n.toLocaleString('en-US')} of ${xs.length.toLocaleString('en-US')}: scroll for more`)}</div>`;
    return h;
  }
  function gdLazyOn(box){
    for(const el of box.querySelectorAll('[data-gd-lz]')){
      if(el.offsetTop > box.scrollTop + box.clientHeight + 200 || el.offsetTop < box.scrollTop - 200) continue;
      const id = el.dataset.gdLz, z = gd.lz.get(id); if(!z) continue;
      const n = gd.lzN[id] || GD_BATCH, m = Math.min(z.xs.length, n + GD_BATCH); gd.lzN[id] = m;
      let h = ''; for(const x of z.xs.slice(n, m)) h += z.rowHtml(x);
      el.insertAdjacentHTML('beforebegin', h); fillOrgTickers(el.parentNode); if(m >= z.xs.length) el.remove(); else el.textContent = `${m.toLocaleString('en-US')} of ${z.xs.length.toLocaleString('en-US')}: scroll for more`;
    }
  }
  function gdPilotBtnHtml(p, hull){
""")
    rep("  function gdLossHtml(l, when, sysToo){\n", "  function gdLossHtml(l, when, sysToo, org){   // org: inside a hull's group: whose ship it was, not the hull again\n")
    rep("    h += sysToo ? sysNameHtml(l.sys, gd.d.names.get(l.sys) || '') : escapeHtml(gdNm(l.hull));\n", "    h += org ? (l.gk ? gdTkHtml(l.gk) : '') : sysToo ? sysNameHtml(l.sys, gd.d.names.get(l.sys) || '') : escapeHtml(gdNm(l.hull));\n")
    rep("sys: k.sys, value: k.isk})) : f.losses;", "sys: k.sys, value: k.isk, gk: gdGrpKey(k.victim)})) : f.losses;")
    rep("for(const p of ps.sort((a, b) => gdWho(a).localeCompare(gdWho(b)))) h += gdPilotBtnHtml(p, hl); h += '</div>'; }", "h += gdLazyHtml(`p${i}_${hl}`, ps.sort((a, b) => gdWho(a).localeCompare(gdWho(b))), (x) => gdPilotBtnHtml(x, hl)) + '</div>'; }")
    rep("hg: new Set(), shownF: PD_FIGHTS, allHulls: false, shownP: {}, shownL: {},\n    older: false,", "hg: new Set(), lz: new Map(), lzN: {}, shownF: PD_FIGHTS, allHulls: false, shownP: {}, shownL: {},\n    older: false,")
    rep("      hg: new Set(), shownF: PD_FIGHTS, allHulls: false, shownP: {}, shownL: {}, view: 'fights',", "      hg: new Set(), lz: new Map(), lzN: {}, shownF: PD_FIGHTS, allHulls: false, shownP: {}, shownL: {}, view: 'fights',")
    rep("    h += '</div>';\n    if(f.size === 'npc') h += `<div class=\"gd-r sd-npcs\">", "    h += '</div><div class=\"gd-box\" data-gd-box=\"p\">';\n    if(f.size === 'npc') h += `<div class=\"gd-r sd-npcs\">")
    rep("    h += `</div><div><div class=\"k\">${escapeHtml(gdSys() ?", "    h += `</div></div><div><div class=\"k\">${escapeHtml(gdSys() ?")
    rep("    h += gdDeadHtml(ls, i);\n    if(!ls.length) h +=", "    h += '<div class=\"gd-box\" data-gd-box=\"l\">' + gdDeadHtml(ls, i);\n    if(!ls.length) h +=")
    rep("    return h + `</div><div class=\"gd-go\"><div class=\"k\">The whole fight</div>", "    return h + `</div></div><div class=\"gd-go\"><div class=\"k\">The whole fight</div>")
    # the boxes keep their place through a redraw (LESSON #119); the filter column's opened lists scroll inside too
    rep("    const fk1 = gdFocusKey(card) || gdFocusKey(strip);\n", "    const fk1 = gdFocusKey(card) || gdFocusKey(strip), bx = new Map([...card.querySelectorAll('[data-gd-box]')].map(b => [`${gd.drawn}:${b.dataset.gdBox}`, b.scrollTop])); gd.drawn = gd.open;\n")
    rep("    fillOrgTickers(strip); fillOrgTickers(card);\n", "    fillOrgTickers(strip); fillOrgTickers(card);\n    for(const b of card.querySelectorAll('[data-gd-box]')){ const y = bx.get(`${gd.open}:${b.dataset.gdBox}`); if(y) b.scrollTop = y; b.addEventListener('scroll', () => gdLazyOn(b), {passive: true}); gdLazyOn(b); }\n")
    rep("    if(!shut) h += '<div class=\"gd-rb\">' + bodyHtml(d) + '</div>';", "    const lng = {fleet: gd.allTypes, kill: gd.allVk, who: gd.allCorps, corps: gd.allCorps}[k];\n    if(!shut) h += lng ? `<div class=\"gd-rb lng\" data-gd-box=\"${escapeHtml(`r${k}`)}\">` + bodyHtml(d) + '</div>' : '<div class=\"gd-rb\">' + bodyHtml(d) + '</div>';")
    rep("const GD_SHOWN = 6,", "const GD_DEAD_FLAT = 12, GD_BATCH = 40, GD_SHOWN = 6,")
    rep("<b>${Number(r.f)}</b>${escapeHtml(` · ${r.l}`)} ›</span>", "<b>${Number(r.f)}</b>${escapeHtml(` · ${r.l}${d.part ? '+' : ''}`)} ›</span>")
    rep("for(const r of lose) h += `<span class=\"sd-g\">${gdGoBtnHtml(r.kind, r.id, d.names.get(r.id) || '')}<b>${Number(r.l)}</b></span>`;", "for(const r of lose) h += `<span class=\"sd-g\">${gdGoBtnHtml(r.kind, r.id, d.names.get(r.id) || '')}<b>${escapeHtml(`${r.l}${d.part ? '+' : ''}`)}</b></span>`;")

    # ==== C. k-space: EVE's NPC kills in the past hour (the live map's own list, read when a system's strip needs it) ====
    rep("    h += zkLinkHtml(`https://zkillboard.com/system/${g.id}/`, 'This system');\n", "    if(!J){ const n = sdNpcHour(g.id); if(n !== null) h += `<span class=\"f\" title=\"EVE’s own count of NPCs killed here, about an hour’s worth: somebody is ratting or running missions now\">NPCs killed in the past hour <b>${escapeHtml(n.toLocaleString('en-US'))}</b></span>`; }\n    h += zkLinkHtml(`https://zkillboard.com/system/${g.id}/`, 'This system');\n")
    rep("function sdRecent(d){", """function sdNpcHour(id){   // null: not known (yet); read at most once per EVE's own expiry
  const L = itLv.kills, now = Date.now(); if((!L.d || now >= L.exp) && !L.busy && now >= L.next) itLvRead('kills').then(() => GD_TABS.dscan.render());
  return L.d ? (L.d.get(id) || [0, 0, 0])[2] : null;
}
function sdRecent(d){""")

    # ==== D. a system's name opens its dossier: the Group and Pilot dossiers; Intel by right-click (a press and hold on a phone) ====
    rep("function gdTfHtml(b){", "function sdGoHtml(id, name){ return `<button type=\"button\" class=\"gd-go\" data-sd-open=\"${Number(id)}\" title=\"${escapeHtml(`Open ${name} in the ${cardName('sysan')}`)}\">${sysNameHtml(id, name)}</button>`; }   // a system's name that opens its dossier\nfunction gdTfHtml(b){")
    rep("<b>${sysNameHtml(id, d.names.get(id) || `system ${id}`)}</b>${pdRegionHtml(id)} ${Number(n)}`; });", "<b>${sdGoHtml(id, d.names.get(id) || `system ${id}`)}</b>${pdRegionHtml(id)} ${Number(n)}`; });")
    rep("<b>${sysNameHtml(id, d.sysNames.get(id) || `system ${id}`)}</b>${pdRegionHtml(id)} ${n}`).join(' · ');", "<b>${sdGoHtml(id, d.sysNames.get(id) || `system ${id}`)}</b>${pdRegionHtml(id)} ${n}`).join(' · ');")
    rep("<span class=\"pdk-s\">${k.sys ? sysNameHtml(k.sys, sys) : ''}</span>", "<span class=\"pdk-s\">${k.sys ? sdGoHtml(k.sys, sys) : ''}</span>")
    # a fight row holds a link now, so it can't be a button itself: the row presses as before, the arrow beside it is the keyboard's control
    rep("h += `<button type=\"button\" class=\"gd-frow\" data-gd-f=\"${Number(i)}\" aria-expanded=\"${gdTfHtml(open)}\">${gdWhenHtml(f)}", "h += `<div class=\"gd-frow\" data-gd-f=\"${Number(i)}\">${gdWhenHtml(f)}")
    rep("gdResHtml(f, gdEmptyHtml(f.nEmpty))}</button></div>`;", "gdResHtml(f, gdEmptyHtml(f.nEmpty))}</div></div>`;")
    s = s.replace('button.gd-frow', '.gd-frow')
    rep("if(s0) h += sysNameHtml(s0, gd.d.names.get(s0) || '') + pdRegionHtml(s0);", "if(s0) h += sdGoHtml(s0, gd.d.names.get(s0) || `system ${s0}`) + pdRegionHtml(s0);")
    rep("const t = ev.target.closest('button'); if(t && panel.contains(t)) gdPress(t); });", "const t = ev.target.closest('button, div.gd-frow'); if(t && panel.contains(t)) gdPress(t); });")
    rep("    if(open) h += gdFightXHtml(f, i);\n    h += '</div>'; return h;", "    if(open && !gdSys() && f.sys.size){ const s0 = [...f.sys].sort((a, b) => b[1] - a[1])[0][0]; h += `<div class=\"sd-onph\"><button type=\"button\" data-sd-open=\"${Number(s0)}\">${escapeHtml(`Open ${gd.d.names.get(s0) || 'the system'} in the ${cardName('sysan')} ›`)}</button></div>`; }\n    if(open) h += gdFightXHtml(f, i);\n    h += '</div>'; return h;")
    rep("  const [kind, sid] = String(b.dataset.itGrp || '').split(':'), id = Number(sid), near = !!b.closest('#itNearList');\n  if(!id) return;\n", """  if(b.dataset.itFsys){   // a system's name in Near You or the Feed
    const nm = b.dataset.itFsys, on = b.getAttribute('aria-pressed') === 'true', r = sysFind(nm, 'all');
    ctxMenuOpen({opener: b, x, y, name: nm, sub: typeof r === 'number' ? sysRegion(r) || '' : '', items: [{label: on ? 'Take this filter off the Feed' : `Show only ${nm} in the Feed`, act: () => b.click()},
      ...(typeof r === 'number' ? [{label: `Open in the ${cardName('sysan')}`, act: () => sdOpen(r)}] : [])]}); return;
  }
  const [kind, sid] = String(b.dataset.itGrp || '').split(':'), id = Number(sid), near = !!b.closest('#itNearList');
  if(!id) return;
""")
    rep("e.target.closest('button[data-it-grp]');", "e.target.closest('button[data-it-grp], button[data-it-fsys]');", 2)

    rep("by hull · ${f.pilots.size}`)}`;", "by hull · ${f.pilots.size.toLocaleString('en-US')}`)}`;")

    # ==== styles ====
    rep("  .sd-head{flex-wrap:wrap;}", "  .gd-dl{padding:0 4px 8px 12px;} .gd-dl .gd-lw > img{display:none;} #sdCard .gd-x.gd-x3{grid-template-columns:minmax(0,1fr) minmax(0,1.2fr) minmax(0,.6fr);}\n  @media (max-width:900px){ #sdCard .gd-x.gd-x3{grid-template-columns:minmax(0,1fr);} }\n  .gd-box{position:relative; max-height:420px; overflow-y:auto; overscroll-behavior:auto; padding-right:4px;} .gd-box .gd-hg > button.gd-hgb[aria-expanded=\"true\"]{position:sticky; top:0; z-index:1; background:var(--panel-2);} .gd-lz{grid-column:1 / -1; padding:8px 0; color:var(--text-dim); font:400 11.5px var(--sans);} .gd-rb.lng{position:relative; max-height:340px; overflow-y:auto; overscroll-behavior:auto;} .gd-rb.lng > .sa-cmore{position:sticky; bottom:-6px; background:var(--panel); padding:6px 0;}\n  .gd-orgs{flex:none; max-width:100%; min-width:0;} .gd-orgs button.gd-go.nm{min-width:0;} .sd-sum{margin:0 0 8px !important;} button[data-sd-whole]{white-space:nowrap; padding:6px 10px;} .sd-onph{display:none;} .gd-frow{cursor:pointer;} .gd-where > .gd-go, .pdk-s > .gd-go{font-weight:600;}\n  @media (max-width:599px){ .gd-where > .gd-go{pointer-events:none; min-height:0;} .sd-onph{display:block; padding:8px 0 0 50px;} .sd-onph button{min-height:44px;} .pd-foot .v .gd-go{min-height:44px; vertical-align:middle;} }\n  .sd-head{flex-wrap:wrap;}")
    return s
