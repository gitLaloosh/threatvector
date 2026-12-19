"""System dossier, deliveries 4 and 5: the prototype patch on the real page (index.html, main dfd5f29, v2026.12.16.1). Every replacement must
match exactly once, so a moved main fails loudly. Used by build.py; also a map of where the build's changes go."""

def patch(s):
    def rep(old, new, n=1):
        nonlocal s
        c = s.count(old)
        if c != n: raise SystemExit(f'patch: {c} matches (wanted {n}) for: {old[:110]!r}')
        s = s.replace(old, new)

    # ---- reading: a system's path, every player on a kill, what the trims keep ----
    rep("function zkbGroupPath(g){ return `${g.kind === 'alliance' ? 'allianceID' : 'corporationID'}/${g.id}`; }",
        "function zkbGroupPath(g){ return `${g.kind === 'system' ? 'systemID' : g.kind === 'alliance' ? 'allianceID' : 'corporationID'}/${g.id}`; }")
    rep("function gdMember(g, a){ return !!a && !!a.character_id && (",
        "function gdMember(g, a){ return !!a && !!a.character_id && (g.kind === 'system' || ")
    rep("(g.kind === 'system' || g.kind === 'alliance' ? a.alliance_id : a.corporation_id) === g.id; }",
        "(g.kind === 'system' || (g.kind === 'alliance' ? a.alliance_id : a.corporation_id) === g.id); }")
    rep("mem.push([a.character_id, a.corporation_id || 0, a.ship_type_id || 0]); } }",
        "mem.push([a.character_id, a.corporation_id || 0, a.ship_type_id || 0, a.alliance_id || 0]); } }")
    rep("wg: Object.fromEntries([...wg].sort((a, b) => b[1] - a[1]).slice(0, GD_WG_MAX)),\n",
        "wg: Object.fromEntries([...wg].sort((a, b) => b[1] - a[1]).slice(0, GD_WG_MAX)), ...kmMarks(x),\n")
    rep("  return {...kmNoZkb(x), tl: 1, attackers: top, na: x.attackers.length, ", "  return {...kmNoZkb(x), tl: 1, attackers: top, na: x.attackers.length, ...kmMarks(x), ")
    rep("function kmNoZkb(x){", """// what the empty-ship rule needs from zKillboard's labels: its padding label, a structure, an NPC kill
function kmMarks(x){ const l = (x.zkb && x.zkb.labels) || [], o = {}; if(l.includes('padding')) o.pad = 1; if(l.includes('cat:65') || l.includes('cat:23')) o.str = 1; if(x.zkb && x.zkb.npc){ o.npc = 1; const b = (x.attackers || []).find(a => a.final_blow && a.ship_type_id) || (x.attackers || []).find(a => a.ship_type_id); if(b) o.npcT = b.ship_type_id; } return o; }
// Ships that probably died with nobody in them (research note 5b): the ids left out of every count. rook / pods: the type ids of rookie ships and
// shuttles, of capsules; wh(id): a wormhole system (only there do a structure's ships stay in space)
const KE_REP_MS = 60 * 1000, KE_POD_MS = 3 * 60 * 1000, KE_SHOT_MS = 15 * 60 * 1000, KE_STR_MS = 60 * 60 * 1000, KE_STR_ATT = 2;
function kmEmpties(items, rook, pods, wh, notShip){
  const L = items.map(k => ({k, t: Date.parse(k.killmail_time), v: k.victim.character_id || 0, ty: k.victim.ship_type_id})), out = new Set();
  const ship = (x) => !pods.has(x.ty) && !x.k.str && !notShip.has(x.ty), shots = new Map(), podT = new Map(), lost = new Map(), put = (m, k, t) => { if(!m.has(k)) m.set(k, []); m.get(k).push(t); };
  for(const x of L){ for(const c of x.k.ids || (x.k.attackers || []).map(a => a.character_id)) put(shots, c, x.t); if(x.v) put(pods.has(x.ty) ? podT : lost, x.v, x.t); }
  const grp = (k) => new Set((k.mem || []).map(m => m[3] || m[1])), strs = L.filter(x => x.k.str).map(x => ({...x, g: grp(x.k)}));
  for(const x of L){
    if(!ship(x) || x.k.npc) continue;
    if(x.v && ((podT.get(x.v) || []).some(t => t >= x.t && t - x.t <= KE_POD_MS) || (shots.get(x.v) || []).some(t => Math.abs(t - x.t) <= KE_SHOT_MS))) continue;   // a pilot was seen
    const again = x.v && (lost.get(x.v) || []).filter(t => Math.abs(t - x.t) <= KE_REP_MS).length > 1;
    const after = wh(x.k.solar_system_id) && (x.k.mem || []).length <= KE_STR_ATT && strs.some(p => x.t >= p.t && x.t - p.t <= KE_STR_MS && [...grp(x.k)].some(g => p.g.has(g)));
    if(!x.v || x.k.pad || again || after || rook.has(x.ty)) out.add(x.k.killmail_id);
  }
  return out;
}
function kmNoZkb(x){""")

    # ---- fights: for a system everyone on a kill links it, the victim too ----
    rep("function gdFights(kills, losses){", "function gdFights(kills, losses, all){   // all: a system's kills (no side): the victim counts as one of its pilots")
    rep("if(k.ids && k.ids.length) items.push({k, gp: new Set(k.ids),", "if((k.ids && k.ids.length) || (all && k.npc)) items.push({k, npcG: all && k.npc ? gdGrpKey(k.victim) : null, gp: new Set(all && k.victim.character_id ? [...k.ids, k.victim.character_id] : k.ids),")
    rep("if(pilots(it, y) || foes(it, y)) return true;", "if(pilots(it, y) || foes(it, y) || (it.npcG && it.npcG === y.npcG)) return true;")
    rep("const raw = gdFights(allKills, lossesRead);", "const raw = gdFights(allKills, lossesRead, g.kind === 'system');")

    # ---- the dossier's state: the empty-ship switch ----
    rep("const GD_SECTIONS = ['view', 'size', 'fleet', 'kill', 'corps'];", "const GD_SECTIONS = ['view', 'size', 'fleet', 'kill', 'corps', 'who'];\nconst SD_SPAN_MS = 90 * 864e5;   // a system's dossier: 90 days (D10)")
    rep("pods: gdLsGet(cfg.keys.pods) === '1',", "pods: gdLsGet(cfg.keys.pods) === '1', emptyOn: gdLsGet(cfg.keys.empty) === '1', rook: new Set(), nship: new Set(),")
    rep("if(t.group_id === GD_POD_GROUP) gd.podIds.add(id); }catch(e){}",
        "if(t.group_id === GD_POD_GROUP) gd.podIds.add(id); if(t.group_id === 237 || t.group_id === 31) gd.rook.add(id); const gr = await getGroup(t.group_id).catch(() => null); if(gr && gr.category_id !== 6) gd.nship.add(id); }catch(e){}")
    rep("    const count = (k) => gd.pods || !isPod(k);", "    const empties = kmEmpties([...allKills, ...lossesRead], gd.rook, gd.podIds, whIsJ, gd.nship), isEmpty = (k) => empties.has(k.killmail_id);\n    const count = (k) => (gd.pods || !isPod(k)) && (gd.emptyOn || !isEmpty(k));")
    rep("        if(!count(k)) continue;\n", "        if(isEmpty(k)) f.nEmpty++;\n        if(!count(k)) continue;\n        f.ts.push(t);\n")
    rep("iskK: 0, iskL: 0, maxN: 0};", "iskK: 0, iskL: 0, maxN: 0, nEmpty: 0, ts: [], npc: 0, npcT: new Map()};")
    rep("const size = pdSize(k.n), v = k.victim,", "const size = k.npc ? 'npc' : pdSize(k.n), v = k.victim,")
    rep("f.maxN = Math.max(f.maxN, k.n); sizes[size]++;", "if(k.npc){ f.npc++; if(k.npcT){ f.npcT.set(k.npcT, (f.npcT.get(k.npcT) || 0) + 1); ids.add(k.npcT); } } f.maxN = Math.max(f.maxN, k.n); sizes[size]++;")
    rep("f.size = f.kills.length ? pdSize(f.maxN)", "f.size = f.npc && f.npc === f.kills.length ? 'npc' : f.kills.length ? pdSize(f.maxN)")
    rep("const GD_SIZE_WORD = {solo: 'solo',", "const GD_SIZE_WORD = {npc: 'NPC', solo: 'solo',")
    rep("      if(!f.kills.length && !f.losses.length) continue;", "      if(f.ts.length){ f.t0 = Math.min(...f.ts); f.t1 = Math.max(...f.ts); }\n      if(!f.kills.length && !f.losses.length) continue;")
    rep("    const nPods = allKills.filter(isPod).length + lossesRead.filter(isPod).length;\n    return {nPods,", """    const nPods = allKills.filter(isPod).length + lossesRead.filter(isPod).length, nEmpty = empties.size;
    // who's here: each group's fights on the kills, and the ships it lost (a system's dossier)
    const who = new Map(), wr = (gk) => { if(!who.has(gk)) who.set(gk, {gk, f: 0, k: 0, l: 0, n: 0, nt: 0}); return who.get(gk); };
    if(g.kind === 'system') for(const f of F){
      const on = new Set(); for(const k of f.kills){ const kk = new Set(k.gks); for(const gk of kk){ wr(gk).k++; on.add(gk); } const vk = gdGrpKey(k.victim); if(vk && !gd.podIds.has(k.victim.ship_type_id)){ const r = wr(vk); r.l++; on.add(vk); if(k.size === 'npc'){ r.n++; r.nt = Math.max(r.nt, k.t); } } }
      for(const gk of on) wr(gk).f++;
    }
    for(const [i, r] of who){ const [kd, id] = i.split(':'); r.kind = kd; r.id = Number(id); }
    { const W2 = [...who.values()].map(r => r.id); if(W2.length) try{ for(const x of await resolveIdsToNames(W2.slice(0, 1000))) names.set(x.id, x.name); }catch(e){ } }
    return {nPods, nEmpty, who: [...who.values()].sort((a, b) => b.f - a.f || b.l - a.l),""")
    rep("f.kills.push({id: k.killmail_id, hash: k.zkb && k.zkb.hash, t, n: k.n, size, victim: v, sys: k.solar_system_id, isk});",
        "f.kills.push({id: k.killmail_id, hash: k.zkb && k.zkb.hash, t, n: k.n, size, victim: v, sys: k.solar_system_id, isk, gks: g.kind === 'system' ? mem.map(m => m[3] ? `alliance:${m[3]}` : m[1] ? `corporation:${m[1]}` : null).filter(Boolean) : []});")

    # ---- opening and reading a system ----
    rep("    const gen = ++gd.gen, st = gdEl('status');\n    g = {kind: g.kind === 'alliance' ?", "    if(g.kind === 'system') return gdOpenSys(g, force);\n    const gen = ++gd.gen, st = gdEl('status');\n    g = {kind: g.kind === 'alliance' ?")
    rep("  // Read older (D5): the next page; built aside and swapped in whole (LESSON #151)\n", """  // the read would stop inside a big battle: the oldest fight read has SD_BATTLE kills or more, so it's read to its start (at most SD_PAGES_MAX pages)
  function sdInBattle(kills){ let o = null; for(const f of gdFights(kills, [], true)) for(const i of f) if(!o || i.t < o.t) o = {t: i.t, n: f.length}; return !!o && o.n >= SD_BATTLE; }
  // how far the counts reach: 90 days, or the oldest kill read when the cap came first
  function sdSpan(d){ return gd.all ? 'among all read' : d.stop === 'pages' || d.stop === 'big' ? `since ${gdDay(d.from)}` : 'in 90 days'; }
  // A system's dossier (D9-D11): its kill list only (a system has no losses of its own), pages until 90 days are covered
  async function gdOpenSys(g, force){
    const gen = ++gd.gen, st = gdEl('status'); g = {kind: 'system', id: Number(g.id), name: whName(Number(g.id))};
    switchTab(cfg.tab);
    gd.g = g; gd.parent = null; gd.st = null; gd.d = null; gd.facts = {}; gd.older = false; gd.all = false; gdFiltersReset();
    tabLinkSet(cfg.tab, cfg.linkOf ? cfg.linkOf(g) : null);
    if(cfg.onOpen) cfg.onOpen(g);
    setStatus(st, `Reading ${g.name}'s kills from zKillboard…`); gdRender();
    const s = {g, kills: [], losses: [], pages: [], stop: null, force: !!force};
    try{
      while(!s.stop){
        const p = await gdPage(g, 'kills', s.pages.length + 1, force); if(gen !== gd.gen) return;
        s.pages.push(p); const have = new Set(s.kills.map(k => k.killmail_id));
        s.kills.push(...(await gdResolve(p.data, (x) => gdTrimKill(x, g))).filter(k => !have.has(k.killmail_id))); if(gen !== gd.gen) return;
        s.stop = p.n < PD_PAGE_N ? 'all' : p.oldest !== null && Date.now() - p.oldest > SD_SPAN_MS ? 'd90' : p.big ? 'big' : s.pages.length >= SD_PAGES && !(s.pages.length < SD_PAGES_MAX && sdInBattle(s.kills)) ? 'pages' : null;
        if(!s.stop && s.pages.length > 1) setStatus(st, s.pages.length < SD_PAGES ? `Reading ${g.name}'s kills from zKillboard: page ${s.pages.length + 1}…` : `A big battle goes back further than the newest ${(SD_PAGES * PD_PAGE_N).toLocaleString()} kills: reading the rest, ${s.kills.length.toLocaleString()} so far…`);
      }
    }catch(e){ if(gen !== gd.gen) return; if(!s.pages.length){ setStatus(st, withCode(e.message, errorCodeOf(e)), true); gdRender(); return; } s.stop = 'err'; s.err = e; }
    gd.st = s; await gdMake(gen); if(gen !== gd.gen) return;
    setStatus(st, ''); gdRender(); if(cfg.onOpen) cfg.onOpen(g);
  }
  // Read older (D5): the next page; built aside and swapped in whole (LESSON #151)
""")
    rep("const SD_SPAN_MS = 90 * 864e5;", "const SD_PAGES = 5, SD_PAGES_MAX = 25, SD_BATTLE = 100, SD_SPAN_MS = 90 * 864e5;")
    rep("    const s = gd.st, g = s.g, cut = pdYearCut(s.kills, s.losses);", "    const s = gd.st, g = s.g, sys = g.kind === 'system', in90 = (k) => Date.now() - Date.parse(k.killmail_time) <= SD_SPAN_MS;\n    const cut = sys ? (gd.all ? {kills: s.kills, losses: []} : {kills: s.kills.filter(in90), losses: []}) : pdYearCut(s.kills, s.losses);")
    rep("    gd.older = true; gdRender();\n    try{\n", """    if(s.g.kind === 'system' && !gd.all){ gd.all = true; if(s.kills.some(k => Date.now() - Date.parse(k.killmail_time) > SD_SPAN_MS)){ await gdMake(gen); gd.shownF = Infinity; gdRender(); return; } }   // the older kills already read, first
    gd.older = true; gdRender();
    try{
""")

    # ---- drawing: a system's words ----
    rep("  function gdWhereHtml(f){\n", "  const gdSys = () => !!gd.g && gd.g.kind === 'system';\n  function gdEmptyHtml(n){ return n && !gd.emptyOn ? `<small class=\"gd-emp\" title=\"${escapeHtml(`${pdPl(n, 'ship')} that probably had nobody in them: not counted`)}\">${escapeHtml(`+${n} empty`)}</small>` : ''; }\n  function gdWhereHtml(f){\n")
    rep("${gdWhenHtml(f)}${gdWhereHtml(f)}${gdSideHtml(f)}${gdVsHtml(f)}${gdResHtml(f)}</button></div>`;", "${gdWhenHtml(f)}${gdSys() ? '' : gdWhereHtml(f)}${gdSideHtml(f)}${gdSys() ? gdByHtml(f) + gdDiedHtml(f) : gdVsHtml(f) + gdResHtml(f, gdEmptyHtml(f.nEmpty))}</button></div>`;")
    rep("function gdResHtml(f){", "function gdResHtml(f, emptyHtml = ''){")
    rep("<small>${escapeHtml(`+${paIsk(f.iskK)} / −${paIsk(f.iskL)}`)}</small></span>`;", "<small>${escapeHtml(`+${paIsk(f.iskK)} / −${paIsk(f.iskL)}`)}</small>${emptyHtml}</span>`;")
    rep("${pdPl(d.nKills, 'kill')}, ${pdPl(d.nLosses, 'loss')}${span}", "${pdPl(d.nKills, 'kill')}, ${pdPl(d.nLosses, 'loss')}${d.nEmpty && !gd.emptyOn ? ` · +${d.nEmpty} empty ship${d.nEmpty === 1 ? '' : 's'}` : ''}${span}")
    rep("  function gdFightXHtml(f, i){\n", """  function gdByHtml(f){
    const by = new Map(), lo = new Map(); for(const k of f.kills){ for(const x of new Set(k.gks)) by.set(x, (by.get(x) || 0) + 1); const v = gdGrpKey(k.victim); if(v) lo.set(v, (lo.get(v) || 0) + 1); }
    return `<span class="gd-vs">${f.size === 'npc' ? '' : `<span>kills ${gdTkListHtml(by, 2)}</span>`}<span>lost ${gdTkListHtml(lo, 2)}</span></span>`;
  }
  function gdDiedHtml(f){ return `<span class="gd-res"><b>${Number(f.kills.length)}</b> died<small>${escapeHtml(paIsk(f.iskK))}</small>${gdEmptyHtml(f.nEmpty)}</span>`; }
  function gdFightXHtml(f, i){
""")
    rep("<div class=\"k\">${escapeHtml(`Their pilots, by hull · ${f.pilots.size}`)}`;", "<div class=\"k\">${escapeHtml(f.size === 'npc' ? 'Killed by' : `${gdSys() ? 'On the kills' : 'Their pilots'}, by hull · ${f.pilots.size}`)}`;")
    rep("    h += `</div><div><div class=\"k\">${escapeHtml(`Their losses here · ${pdPl(f.losses.length, 'fit')}`)}</div>`;",
        "    const ls = gdSys() ? f.kills.map(k => ({id: k.id, t: k.t, pilot: k.victim.character_id, hull: k.victim.ship_type_id, sys: k.sys, value: k.isk})) : f.losses;\n    h += `</div><div><div class=\"k\">${escapeHtml(gdSys() ? `Who died · ${ls.length}` : `Their losses here · ${pdPl(f.losses.length, 'fit')}`)}</div>`;")
    rep("    for(const l of [...f.losses].sort((a, b) => b.t - a.t)) h += gdLossHtml(l, gdHm(l.t), false);\n    if(!f.losses.length) h +=", "    for(const l of [...ls].sort((a, b) => b.t - a.t)) h += gdLossHtml(l, gdHm(l.t), false);\n    if(!ls.length) h +=")
    rep("<span class=\"gd-lw\">${gdIcoHtml(l.hull || 0, 'sm')}${gdPilotBtnHtml(l.pilot, 0)} <span class=\"pd-dim\">`;", "<span class=\"gd-lw\">${gdIcoHtml(l.hull || 0, 'sm')}${l.pilot ? gdPilotBtnHtml(l.pilot, 0) : '<span class=\"pd-dim\">no pilot</span>'} <span class=\"pd-dim\">`;")
    rep("  function gdSideHtml(f){\n", "  function gdSideHtml(f){\n    if(f.size === 'npc') return `<span class=\"gd-side\"><span class=\"txt\"><span class=\"gd-npc\">NPC</span>${gdNpcHtml(f)}</span></span>`;\n")
    rep("  function gdFightXHtml(f, i){\n    const by = new Map();", "  function gdNpcHtml(f){ let h = ''; for(const [t, c] of [...f.npcT].sort((a, b) => b[1] - a[1]).slice(0, 3)) h += `<span class=\"h\">${escapeHtml(`${gdNm(t)}${c > 1 ? ` ×${c}` : ''}`)}</span>`; return h; }\n  function gdFightXHtml(f, i){\n    const by = new Map();")
    rep("    for(const [hl, ps] of groups){\n      const key = `${i}:${hl}`", "    if(f.size === 'npc') h += `<div class=\"gd-r sd-npcs\"><span class=\"gd-npc\">NPC</span>${gdNpcHtml(f)}</div>`;\n    for(const [hl, ps] of groups){\n      const key = `${i}:${hl}`")
    rep("    if(!f.kills.length) return `<p>${escapeHtml(`No kills in this fight", "    if(f.size === 'npc') return `<p>${escapeHtml(`No players on ${f.kills.length === 1 ? 'this kill' : 'these kills'}: nothing to open in the ${fleet} tab.`)}</p>`;\n    if(!f.kills.length) return `<p>${escapeHtml(`No kills in this fight")
    rep("    const cnt = {all: d.F.length, solo: 0, small: 0, fleet: 0};", "    const cnt = {all: d.F.length, npc: 0, solo: 0, small: 0, fleet: 0};")
    rep("for(const [v, l] of [['all', 'All'], ...PD_SIZES]) h +=", "for(const [v, l] of [['all', 'All'], ...PD_SIZES, ...(gdSys() ? [['npc', 'To NPCs']] : [])]) h +=")
    rep("PD_SIZES.find(([v]) => v === gd.mode)[1]]);", "gd.mode === 'npc' ? 'To NPCs' : PD_SIZES.find(([v]) => v === gd.mode)[1]]);")
    # the filter column
    rep("Count capsules <span class=\"pd-dim\">${Number(d.nPods)}</span></label>`;", "Count capsules <span class=\"pd-dim\">${Number(d.nPods)}</span></label>`\n      + `<label class=\"mys-use gd-pods\" title=\"${escapeHtml(`Ships that probably had nobody in them, such as those left floating when a structure dies: ${d.nEmpty} among those read. Off: left out of every count. On: counted.`)}\"><input type=\"checkbox\" class=\"mys-sw\" role=\"switch\" data-gd-empty${escapeHtml(gd.emptyOn ? ' checked' : '')}> Count empty ships <span class=\"pd-dim\">${Number(d.nEmpty)}</span></label>`;")
    rep("gdSecHtml('fleet', 'They bring', d, gdBringHtml) + gdSecHtml('kill', 'They kill', d, gdKillHtml);", "gdSecHtml('fleet', gdSys() ? 'Fleets seen' : 'They bring', d, gdBringHtml) + gdSecHtml('kill', gdSys() ? 'What dies' : 'They kill', d, gdKillHtml);\n    if(gdSys()) h += gdSecHtml('who', \"Who's here\", d, gdWhoHtml);")
    rep("  function gdShowSecHtml(d){\n", """  function gdWhoHtml(d){
    if(!d.who.length) return '<div class="pd-msg pd-dim">Nobody among the kills read.</div>';
    const N = gd.allCorps ? d.who.length : GD_SHOWN, max = d.who[0].f;
    let h = '<div class="gd-mostly pd-dim">fights · ships lost</div>';
    for(const r of d.who.slice(0, N)){ const nm = d.names.get(r.id) || `${r.kind} ${r.id}`;
      h += `<button type="button" class="gd-row" data-gd-go="${escapeHtml(r.gk)}" data-gd-nm="${escapeHtml(nm)}" title="${escapeHtml(`${nm}: in ${pdPl(r.f, 'fight')} here, on ${pdPl(r.k, 'kill')}, ${pdPl(r.l, 'ship')} lost. Opens in the ${cardName('group')}.`)}"><span class="nm">${escapeHtml(nm)}</span>${gdShareHtml(r.f, max)}<span class="c"><b>${Number(r.f)}</b>${escapeHtml(` · ${r.l}`)} ›</span></button>`; }
    return h + gdShowMoreHtml(d.who.length, gd.allCorps, 'data-gd-corps', 'groups');
  }
  function gdShowSecHtml(d){
""")
    rep("      h += 'Mostly flies ';", "      h += escapeHtml(gdSys() ? 'Mostly seen here: ' : 'Mostly flies ');")
    rep("      h += 'Mostly kills ';", "      h += escapeHtml(gdSys() ? 'Mostly dying: ' : 'Mostly kills ');")
    rep("chips.push(['fleet', 'They bring',", "chips.push(['fleet', gdSys() ? 'Fleets seen' : 'They bring',")
    rep("chips.push(['vclass', 'They kill',", "chips.push(['vclass', gdSys() ? 'What dies' : 'They kill',")
    rep("chips.push(['vhull', 'They kill',", "chips.push(['vhull', gdSys() ? 'What dies' : 'They kill',")
    # the strip
    rep("    const g = gd.g, f = gd.facts;\n    if(!g || !f) return '';\n", "    const g = gd.g, f = gd.facts;\n    if(!g || !f) return '';\n    if(g.kind === 'system') return gdSysStripHtml(g);\n")
    rep("  function gdActHtml(d){\n", """  function gdSysStripHtml(g){
    const J = whIsJ(g.id), eff = J ? whEff(g.id) : '', stc = J ? whStcOf(g.id).codes : '', d = gd.d, j = sdJumps(g.id);
    let h = `<div class="gd-strip"><span class="pa-org"><span class="nm">${whNameHtml(g.id)}</span></span><span class="f">${whTagHtml(g.id)}${escapeHtml(eff ? ` ${eff}` : '')}${pdRegionHtml(g.id)}</span>`;
    if(stc) h += `<span class="f sd-stc">Statics ${whStcsHtml(stc)}</span>`;
    if(j) h += `<span class="f">${escapeHtml(j)}</span>`;
    if(d){
      const last = d.F.length ? Math.max(...d.F.map(x => x.t1)) : null, med = pdMedian(d.F.filter(x => x.size !== 'npc').map(x => x.maxN));
      h += d.nKills ? `<span class="f"><b>${escapeHtml(d.nKills.toLocaleString('en-US'))}</b>${escapeHtml(` ${d.nKills === 1 ? 'death' : 'deaths'} ${sdSpan(d)}`)}${gdNpcInHtml(d)}${gdEmptyInHtml(d.nEmpty)}</span>` : `<span class="f">${escapeHtml(gd.all ? 'No deaths read' : 'No deaths in 90 days')}${gdEmptyInHtml(d.nEmpty)}</span>`;
      if(last) h += `<span class="f">Last <b>${escapeHtml(pdAgo(last))}</b> ago</span>`;
      if(med) h += `<span class="f">Usual party <b>${Number(med)}</b></span>`;
      if(saSet.act && d.F.length){ const n = sdRecent(d); h += `<span class="f" title="${escapeHtml(`The hours are set in the ${cardName('sysan')}'s ⚙`)}">Past ${Number(saSet.win)} h <b>${Number(n)}</b>${escapeHtml(n === 1 ? ' death' : ' deaths')}</span>`; }
    } else h += '<span class="f pd-dim"><span class="busy-spin" aria-hidden="true"></span>zKillboard…</span>';
    h += zkLinkHtml(`https://zkillboard.com/system/${g.id}/`, 'This system');
    if(d && d.F.length) h += '<div class="gd-act">' + gdSysActHtml(d) + '</div>';
    return h + '</div>';
  }
  function gdNpcInHtml(d){ const n = d.F.reduce((a, f) => a + f.npc, 0); return n ? `, <b>${Number(n)}</b> to NPCs` : ''; }
  function gdEmptyInHtml(n){ return n && !gd.emptyOn ? ` <span class="pd-dim" title="Ships that probably had nobody in them: not counted">${escapeHtml(`· +${n} empty ship${n === 1 ? '' : 's'}`)}</span>` : ''; }
  function gdSysActHtml(d){
    const hrs = new Array(24).fill(0); for(const f of d.F) hrs[new Date(f.t0).getHours()]++;   // fights, not kills: one brawl is one
    const hmax = Math.max(1, ...hrs), most = d.who.slice(0, 3), lose = [...d.who].filter(r => r.l).sort((a, b) => b.l - a.l).slice(0, 3);
    let h = `<div class="pd-foot"><div><div class="k">${escapeHtml(`Fights by hour, your time (${pdTz()})`)}</div><div class="pd-hours">`;
    hrs.forEach((n, i) => { h += `<i style="height:${Number(n ? Math.max(3, Math.round(n / hmax * 24)) : 1)}px" title="${escapeHtml(`${String(i).padStart(2, '0')}:00–${String((i + 1) % 24).padStart(2, '0')}:00, your time: ${pdPl(n, 'fight')}`)}"></i>`; });
    h += '</div><div class="pd-axis"><span>00</span><span>06</span><span>12</span><span>18</span><span>23</span></div></div><div><div class="k">In the most fights</div><div class="v">';
    for(const r of most) h += `<span class="sd-g">${gdGoBtnHtml(r.kind, r.id, d.names.get(r.id) || '')}<b>${Number(r.f)}</b></span>`;
    h += '</div></div><div><div class="k" title="In a wormhole, often the people who live there">Lost the most ships</div><div class="v">';
    for(const r of lose) h += `<span class="sd-g">${gdGoBtnHtml(r.kind, r.id, d.names.get(r.id) || '')}<b>${Number(r.l)}</b></span>`;
    if(!lose.length) h += gdDashHtml();
    const rat = [...d.who].filter(r => r.n).sort((a, b) => b.n - a.n || b.nt - a.nt).slice(0, 3);
    h += '</div></div><div><div class="k" title="Ships that died to NPCs: somebody runs sites here. None lost doesn&#39;t mean nobody does">Lost to NPCs (ratting)</div><div class="v">';
    for(const r of rat) h += `<span class="sd-g">${gdGoBtnHtml(r.kind, r.id, d.names.get(r.id) || '')}<b>${Number(r.n)}</b><span class="pd-dim">${escapeHtml(`last ${pdAgo(r.nt)} ago`)}</span></span>`;
    if(!rat.length) h += '<span class="pd-dim">None seen</span>';
    return h + '</div></div></div>';
  }
  function gdActHtml(d){
""")
    # the card's heading, columns and Read older
    rep("    const full = `Read from zKillboard until a year back", "    if(gdSys()) return ctxHtml(`${pdPl(d.F.length, 'fight')} · ${pdPl(d.nKills, 'death')}${span}${gd.older ? ' · reading older kills…' : ''}`, '', `zKillboard's kill list for ${gd.g.name}: ${gd.all ? 'everything read so far' : d.stop === 'pages' || d.stop === 'big' ? 'too busy to read 90 days, so the newest kills; Read older goes further' : 'the past 90 days'} (${pdPl(s.pages.length, 'page')} of ${PD_PAGE_N} read). Deaths to NPCs count.`);\n    const full = `Read from zKillboard until a year back")
    rep("    h = '<div class=\"gd-fcols\" aria-hidden=\"true\">", "    h = gdSys() ? '<div class=\"gd-fcols\" aria-hidden=\"true\"><span>When</span><span>On the kills</span><span>Groups</span><span class=\"r\">Ships</span></div>' : '<div class=\"gd-fcols\" aria-hidden=\"true\">")
    rep("    if(d.stop !== 'pages' && d.stop !== 'big') return '';", "    if(gdSys() ? (d.stop === 'all' && (gd.all || !gd.st.kills.some(k => Date.now() - Date.parse(k.killmail_time) > SD_SPAN_MS))) : d.stop !== 'pages' && d.stop !== 'big') return '';")
    rep("<div class=\"pd-head\"><h3>${escapeHtml(cardName('gdossier'))}</h3>", "<div class=\"pd-head\"><h3>${escapeHtml(gdSys() ? 'Fights' : cardName('gdossier'))}</h3>")
    rep("      const v = km.victim, built", "      const v = km.victim, built", 1)
    rep("    const s = gd.st, l = s && s.losses.find(x => x.killmail_id === id), st = document.getElementById('fitAnalyzerStatus');", "    const s = gd.st, l = s && [...s.losses, ...s.kills].find(x => x.killmail_id === id), st = document.getElementById('fitAnalyzerStatus');")
    rep("${copyLinkHtml(cfg.tab)}${infoBtnHtml('gdossier')}</div>`\n", "${copyLinkHtml(cfg.tab)}${infoBtnHtml(gdSys() ? 'sysdossier' : 'gdossier')}</div>`\n")
    rep("  function gdCardHtml(d){\n    return `", "  function gdCardHtml(d){\n    if(gdSys() && !d.F.length) return `<div class=\"pd-head\"><h3>Fights</h3><span class=\"sa-sp\"></span>${gdOlderHtml(d)}${copyLinkHtml(cfg.tab)}${infoBtnHtml('sysdossier')}</div><div class=\"pr-msg pd-msg\">${escapeHtml(`Nothing has died here ${gd.all ? 'as far back as zKillboard’s list goes' : 'in the past 90 days'}.`)}</div>`;\n    return `")
    rep(' "gdossier": "Group Dossier",', ' "gdossier": "Group Dossier",\n "sysdossier": "System Dossier",')
    rep(' "dossier": [\n  "What they fly, from their zKillboard', ''' "sysdossier": [
  "What has died in one system in the past 90 days, from zKillboard, fight by fight. Open a system by name or zKillboard link, or right-click it on a map.",
  "[Who's here] Fights each group was in, then the ships it lost. In a wormhole, the group losing the most ships often lives there. A name opens it in the {card:group}.",
  "[Ratting] Lost to NPCs: who lost ships to them, and when. Nobody listed doesn't mean nobody rats: only deaths show.",
  "[Fights] Kills within 30 minutes that share 2 people (1 when a kill had only 1 or 2), on either side, are one fight. The hours count fights, not deaths.",
  "[Empty ships] Ships probably shot with nobody in them, as when a structure dies, are left out unless Count empty ships is on: no pilot named, zKillboard's padding label, one owner losing two within a minute, rookie ships and shuttles, or in a wormhole, 1 or 2 attackers within an hour of a structure kill. A ship counts if its pilot was seen: a capsule lost right after, or a kill within 15 minutes. It's a guess.",
  "[How far back] 90 days; Read older goes further."
 ],
 "dossier": [
  "What they fly, from their zKillboard''')
    # the switch's press
    rep("if(ev.target.matches('[data-gd-pods]')) gdPodsSet(ev.target.checked); });", "if(ev.target.matches('[data-gd-pods]')) gdPodsSet(ev.target.checked); if(ev.target.matches('[data-gd-empty]')){ gd.emptyOn = ev.target.checked; gdLsSet(cfg.keys.empty, gd.emptyOn ? '1' : '0'); gdPodsSet(gd.pods); } });")
    rep("keys: {pods: GD_PODS_KEY, fold: GD_FOLD_KEY}, card: 'gdossier', linkOf: gdLinkOf});", """keys: {pods: GD_PODS_KEY, fold: GD_FOLD_KEY, empty: 'tvGroupEmpty'}, card: 'gdossier', linkOf: gdLinkOf});
// the Systems tab's copy: a system's dossier (D6's delivery 4)
GD_TABS.dscan = gdDossier({tab: 'dscan', ids: {panel: 'sdBody', status: 'sdStatus', strip: 'sdStrip', card: 'sdCard'},
  keys: {pods: GD_PODS_KEY, fold: 'tvSysFold', empty: 'tvGroupEmpty'}, card: 'gdossier', linkOf: g => g && g.id ? `#system=${g.id}` : null, onOpen: g => sdOpened(g)});
GD_TABS.dscan.init();""")
    rep("    fk1 && 0", "    fk1 && 0", 0)

    # ---- the Systems tab: the system box in the head, two folding sections ----
    rep('<div class="sa-head"><h2 data-card="sysan"></h2><span class="sa-sp"></span>', '<div class="sa-head sd-head"><h2 data-card="sysan"></h2><form class="sd-form" id="sdForm" autocomplete="off"><span class="sys-cb" data-scope="all"><input type="text" id="sdIn" name="sys" placeholder="System, or its zKillboard link" aria-label="System" maxlength="80" spellcheck="false" role="combobox" aria-expanded="false" aria-autocomplete="list"><ul class="it-rp-sug" role="listbox" aria-label="Systems" hidden></ul></span><button type="submit">Open system</button></form><span class="sd-me" id="sdMe"></span><span class="sa-sp"></span>')
    rep('    <div class="sa-inputs">\n      <div class="sa-in"><label for="localInput">', '    <div class="sd-sec" id="sdNow"><div id="sdNowH"></div><div class="sd-bd" id="sdNowB">\n    <div class="sa-inputs">\n      <div class="sa-in"><label for="localInput">')
    rep('''    <div class="sa-act" id="saAct" role="status" aria-live="polite" hidden></div>
    <div class="sa-out" id="saOut"><aside class="card sr-rail" id="scanRail" hidden></aside><div id="saResults"></div></div>
  </section>''', '''    <div class="sa-out" id="saOut"><aside class="card sr-rail" id="scanRail" hidden></aside><div id="saResults"></div></div>
    </div></div>
    <div class="sa-act" id="saAct" hidden style="display:none"></div>
    <div class="sd-sec" id="sdHist"><div id="sdHistH"></div><div class="sd-bd" id="sdHistB">
      <div id="sdBody"><div class="status" id="sdStatus"></div><div class="gd-strip-w" id="sdStrip" hidden></div><div class="card pd-card gd-card" id="sdCard" hidden></div></div></div></div>
  </section>''')
    # the 1-72 h line is about the system History shows (D2)
    rep("async function saActSystem(){\n", "async function saActSystem(){\n  if(typeof sd !== 'undefined' && saMySys()) return {id: saMySys(), name: whName(saMySys()), from: 'me'};   // the rows' counts are about the pasted system\n")

    # ---- the maps' right-click items (delivery 5) ----
    rep("""<button type="button" class="wh-mi" role="menuitem" data-wh-m="copy">Copy the name</button>${whMenuRmHtml(n, m)}`;""",
        """<button type="button" class="wh-mi" role="menuitem" data-wh-m="sysd">Open in the System Analyzer</button><button type="button" class="wh-mi" role="menuitem" data-wh-m="copy">Copy the name</button>${whMenuRmHtml(n, m)}`;""")
    rep("  if(k === 'copy'){ whCopyName(n); return; }\n  if(k === 'pin' ||", "  if(k === 'copy'){ whCopyName(n); return; }\n  if(k === 'sysd'){ whMenuClose(false); sdOpen(n); return; }\n  if(k === 'pin' ||")
    rep("""${escapeHtml(on ? 'Stop avoiding' : 'Avoid this system')}</button>${itHoBtnsHtml(i, inTip)}</div>`;""",
        """${escapeHtml(on ? 'Stop avoiding' : 'Avoid this system')}</button>${itHoBtnsHtml(i, inTip)}<button type="button"${itRpRoleHtml(inTip)} class="it-rp-av" data-sd-open="${Number(gid)}">Open in the System Analyzer</button></div>`;""")

    # ---- styles ----
    rep("  .gd-crumb{font:400 12.5px", """  .sd-head{flex-wrap:wrap;} .sd-form{display:flex; gap:8px; align-items:center; margin:0 0 0 12px; flex:0 1 400px; min-width:0;} .sd-form button{white-space:nowrap;} .sd-me{color:var(--text-dim); font:400 12.5px var(--sans);}
  .sd-me button, .sd-diff button{background:none; border:none; padding:0 2px; min-height:28px; color:var(--cyan); font:600 12.5px var(--sans); letter-spacing:0; cursor:pointer;} .sd-me button:hover, .sd-diff button:hover{text-decoration:underline;}
  .sd-sec{margin-top:14px; padding-top:8px; border-top:1px solid var(--line-soft);} .sd-sec .wh-sech button.wh-sect{font-size:14px; min-height:32px;} .sd-bd[hidden]{display:none;} .sd-diff{margin:6px 0 0; color:var(--amber); font:400 12.5px var(--sans);}
  @media (min-width: 800px){ #sdCard .gd-fcols, #sdCard button.gd-frow{grid-template-columns:86px minmax(0,1.5fr) minmax(0,1fr) 96px;} } .sd-sec .wh-sect{white-space:nowrap; flex:none;} .gd-emp{color:var(--text-dim);} .gd-npc{display:inline-block; padding:0 5px; border-radius:3px; background:var(--tag-fill); color:var(--text-dim); font:600 10.5px/1.6 var(--sans);} .gd-npc + .h{margin-left:8px;} .gd-r.sd-npcs{display:flex;} .sd-stc .wh-sc{margin-left:4px;} .gd-strip .pa-org .nm{font-size:15px;}
  #sdBody .gd-act .pd-foot{grid-template-columns:auto repeat(3, minmax(0,1fr)); gap:8px 24px;} #sdBody .gd-act .pd-foot .v{display:flex; flex-direction:column; align-items:flex-start; gap:2px;} .sd-g{display:inline-flex; align-items:center; gap:6px; max-width:100%; white-space:nowrap;} .sd-g > .gd-go{overflow:hidden; text-overflow:ellipsis;} .sd-g b{font-family:var(--mono);} #sdBody .gd-strip-w{margin-top:6px;} #sdBody .status:empty{display:none;} .gd-rb .gd-pods + .gd-pods{margin-top:6px;}
  .gd-crumb{font:400 12.5px""")
    # the phone's rows: no Where line for a system
    rep("    .gd-fcols{display:none;}", "    .gd-fcols{display:none;} .sd-form{margin:0; flex:1 1 100%; order:5;} .sd-me{order:6; flex-basis:100%;} .sd-form button{min-height:44px;} .sd-me button, .sd-diff button{min-height:44px;} #sdBody .gd-act .pd-foot{grid-template-columns:minmax(0,1fr);} #sdBody .gd-act .pd-foot .v{align-items:stretch;} .sd-g{display:flex;} .sd-g > .gd-go{margin-right:auto;}")

    # ---- the tab's own small state (sd), after the Wormholes tab's block so whS exists ----
    i = s.rindex('</script>')
    s = s[:i] + r"""
// ==== THE SYSTEM DOSSIER'S TAB ==== which system History shows, which section is open (the one just used; the other folds to one line, D4)
const sd = {id: 0, now: true, hist: true};
function sdJumps(id){   // how far, on your map (a hole) or by gates (k-space); '' when not known
  const me = saMySys(); if(me === id) return 'You are here';
  if(whIsJ(id) || (me && whIsJ(me))){
    const st = whS && whS.st; if(!st || !st.sys[id]) return 'Not on your map';
    const home = Object.keys(whS.mk || {}).map(Number).find(n => whS.mk[n].st === 'home'), from = me && st.sys[me] ? me : home; if(!from) return 'On your map';
    const D = new Map([[from, 0]]), q = [from]; while(q.length){ const a = q.shift(); for(const l of st.links){ const b = l.a === a ? l.b : l.b === a ? l.a : 0; if(b && !D.has(b)){ D.set(b, D.get(a) + 1); q.push(b); } } }
    const n = D.get(id); return n === undefined ? 'On your map, not connected' : `${n} jump${n === 1 ? '' : 's'} from ${from === me ? 'you' : 'Home'}`;
  }
  return '';
}
function sdRecent(d){ const cut = Date.now() - saSet.win * 3600000; return d.F.reduce((n, f) => n + f.kills.filter(k => k.t >= cut).length, 0); }
function sdSecHtml(key, title, note, open){
  return `<div class="wh-sech"><button type="button" class="it-whp-xb wh-sect" data-sd-sec="${escapeHtml(key)}" aria-expanded="${escapeHtml(String(open))}" aria-controls="${escapeHtml(key === 'now' ? 'sdNowB' : 'sdHistB')}">${IT_CHEV}<span>${escapeHtml(title)}</span></button><span class="wh-note wh-secn" title="${escapeHtml(note)}">${escapeHtml(note)}</span></div>`;
}
function sdPaint(){
  const me = saMySys(), d = GD_TABS.dscan.gd.d, $ = (i) => document.getElementById(i); if(!$('sdNowH')) return;
  $('sdMe').innerHTML = me ? `You're in ${sdMeHtml(me)}` : '';
  const last = d && d.F.length ? pdAgo(Math.max(...d.F.map(f => f.t1))) : '';
  const hn = !sd.id ? 'Type a system above, or right-click one on a map' : d ? `${whName(sd.id)} · ${pdPl(d.F.length, 'fight')}${d.stop === 'pages' || d.stop === 'big' ? ` since ${gdDay(d.from)}` : ' in 90 days'}${last ? ` · last ${last} ago` : ''}` : `${whName(sd.id)} · reading…`;
  $('sdNowH').innerHTML = sdSecHtml('now', 'Here now', sd.now ? '' : `Paste Local and D-Scan from ${me ? `${whName(me)}, where you are` : 'where you are'}`, sd.now);
  if(sd.now && sd.id && me && sd.id !== me) $('sdNowH').innerHTML += `<div class="sd-diff">${escapeHtml(`Local and D-Scan are about ${whName(me)}, where you are. History shows ${whName(sd.id)}.`)}</div>`;
  $('sdHistH').innerHTML = sdSecHtml('hist', 'History', sd.hist && sd.id ? '' : hn, sd.hist);
  $('sdNowB').hidden = !sd.now; $('sdHistB').hidden = !sd.hist;
}
function sdMeHtml(me){ return sd.id === me ? escapeHtml(whName(me)) : `<button type="button" data-sd-open="${Number(me)}" title="Show its history">${escapeHtml(whName(me))}</button>`; }
function sdOpened(g){ sd.id = g.id; sdPaint(); }
async function sdOpen(id){
  if(whS === null && typeof whState === 'function') whState();
  sd.id = Number(id); sd.hist = true; sd.now = false; document.getElementById('sdIn').value = whName(sd.id);
  sdPaint(); const p = GD_TABS.dscan.open({kind: 'system', id: sd.id}); if(sd.id === saMySys()) saActRun(false); else { saActGen++; sa.act = null; } await p;
}
document.getElementById('sdForm').addEventListener('submit', async (e) => { e.preventDefault(); const v = document.getElementById('sdIn').value.trim(), l = /zkillboard\.com\/system\/(\d+)/i.exec(v); await itLoadNames().catch(() => null); const r = l ? Number(l[1]) : sysFind(v, 'all'); if(typeof r === 'number') sdOpen(r); else setStatus(document.getElementById('sdStatus'), withCode(`“${v}” isn’t a wormhole system or a system with stargates that the page knows`, 'SYS-03'), true); });
document.addEventListener('click', (e) => {
  const b = e.target.closest && e.target.closest('[data-sd-sec]'); if(b){ const k = b.dataset.sdSec; sd[k] = !sd[k]; sdPaint(); const f = document.querySelector(`[data-sd-sec="${k}"]`); if(f) f.focus({preventScroll: true}); return; }
  const o = e.target.closest && e.target.closest('[data-sd-open]'); if(o){ if(typeof itRpMenuClose === 'function') itRpMenuClose(false); sdOpen(Number(o.dataset.sdOpen)); }
});
document.getElementById('analyzeBtn').addEventListener('click', () => { if(sd.id){ sd.now = true; sd.hist = false; sdPaint(); } });   // the section just used is the open one
sdPaint();
""" + s[i:]
    return s
