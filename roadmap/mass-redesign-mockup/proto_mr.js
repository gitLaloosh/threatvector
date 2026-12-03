// Mass panel redesign: four layouts beside today's (MOCKUP bar: Layout). Built on the page's own Mass code: only the drawing changes
// (hmPanelHtml and a few new helpers); the steps, odds, runs and answers are the page's. Tags reuse the Wormholes tags (.it-gtag.whlo / whmid
// / whhi: cyan, amber, red); choices reuse .dmg-seg; the run's extra actions reuse the shared menu (ctxMenuOpen, 076).
window.MR_LAYOUTS = [['F', 'F · Your picks (round 5: gauge)'], ['E', 'E · Two ways, side by side'], ['A', 'A · Step card'], ['B', 'B · Plan first'], ['C', 'C · One instruction'], ['D', 'D · Hole gauge'], ['today', 'Today']];
window.MR_LAYOUT = 'F';   // round 3: the owner's answers (E, gauge at the top, next under each answer, faster whenever it exists, taller phone sheet)
(() => {
  const css = document.createElement('style');
  css.textContent = `
  .mr .mr-plan.hm-now{display:flex; flex-direction:column; gap:8px; padding:0; background:none; border:none; font:inherit;}
  .mr-bar{display:flex; align-items:center; gap:8px; flex-wrap:wrap; justify-content:space-between; padding:6px 8px; background:var(--panel-2, #161c22); border:1px solid var(--line); border-radius:6px; position:sticky; top:-10px; z-index:1; box-shadow:0 -10px 0 var(--panel-2, #161c22);}
  .mr-foot{position:static; box-shadow:none;} .mr-run{font:12px var(--sans); color:var(--text-dim); min-width:0; flex:1 1 180px;} .mr-run b{color:var(--heading); font-weight:700;}
  .mr-acts{display:inline-flex; gap:6px;} .mr-acts button{min-height:30px; padding:0 10px;}
  .mr-stat{display:flex; flex-wrap:wrap; align-items:center; gap:4px 10px; font:12px var(--sans); color:var(--text-dim);} .mr-stat b{color:var(--text); font-weight:600;}
  .mr-stat b.mr-st{color:var(--lc); font-weight:700;} .mr-dot{display:inline-flex; align-items:center; gap:6px; color:var(--lc); font-weight:600;} .mr-dot i{width:8px; height:8px; border-radius:2px; background:var(--lc);}
  .mr .mr-card{--vc:var(--line); font:13px var(--sans); color:var(--text); display:flex; flex-direction:column; gap:6px; padding:10px 12px; background:var(--panel); border:1px solid var(--line); border-left:3px solid var(--vc); border-radius:6px;}
  .mr .mr-card.v-safe{--vc:var(--cyan);} .mr .mr-card.v-slow{--vc:var(--amber);} .mr .mr-card.v-risky{--vc:var(--danger); border-color:color-mix(in srgb, var(--danger) 60%, var(--line)); border-left-color:var(--danger);} .mr .mr-card.v-end{--vc:var(--cyan);} .mr .mr-card.v-endbad{--vc:var(--danger); border-color:color-mix(in srgb, var(--danger) 60%, var(--line)); border-left-color:var(--danger);}
  .mr-top{display:flex; align-items:center; justify-content:space-between; gap:8px; font:12px var(--sans); color:var(--text-dim);} .mr-top .it-gtag{margin-left:0;}
  .mr-do{font:600 18px/1.3 var(--sans); color:var(--heading);} .mr-do .w{color:var(--cyan); font-weight:700; text-transform:uppercase; font-size:15px; letter-spacing:.4px;} .mr-do .w.hot{color:var(--text);}
  .mr-sub{font:12px/1.45 var(--sans); color:var(--text-dim);}
  .mr-why{font:13px/1.45 var(--sans); color:var(--text);} .mr-why.v-risky{color:#f08b7e;} .mr-why.v-slow{color:var(--amber);}
  .mr-wait{font:600 13px var(--sans); color:var(--amber);}
  .mr-alt{align-self:flex-start; text-align:left; font-size:12px; line-height:1.35; padding:6px 10px; min-height:32px;} .mr-alt .d{color:var(--text-dim); font-weight:400;}
  .mr-det{margin:0; padding:6px 0 0 16px; font:12px/1.55 var(--sans); color:var(--text-dim); border-top:1px solid var(--line-soft);} .mr-det[hidden]{display:none;} .mr-detc{padding-left:0; display:flex; flex-direction:column; gap:8px;} .mr-detc[hidden]{display:none;}
  .mr-x{display:inline-flex; align-items:center; gap:6px; align-self:flex-start; background:none; border:none; padding:2px 0; min-height:24px; color:var(--text-dim); font:12px var(--sans); cursor:pointer;} .mr-x:hover{color:var(--text);} .mr-x svg{transition:transform .15s;} .mr-x[aria-expanded="true"] svg{transform:rotate(180deg);}
  .mr-q{font:12px var(--sans); color:var(--text-dim);}
  .mr .hm-ans button{flex-direction:column; align-items:flex-start; gap:2px; padding:6px 10px;} .mr .hm-ans button > span{display:flex; gap:8px; align-items:center;} .mr .hm-ans .nx{font:11px var(--sans); color:var(--text-dim); text-align:left;}
  .mr-hist{margin:0; padding-left:22px; font:12px/1.6 var(--sans); color:var(--text-dim);} .mr-hist[hidden]{display:none;}
  .mr-seg{margin:0;} .mr-seg button{display:flex; flex-direction:column; align-items:flex-start; justify-content:center; gap:1px; padding:6px 10px; text-align:left; line-height:1.3; min-height:44px;} .mr-seg button .s{font-size:11px; color:var(--text-dim); font-weight:400;}
  .mr-seg button.p-safe[aria-pressed="true"]{box-shadow:inset 3px 0 0 var(--cyan);} .mr-seg button.p-fast[aria-pressed="true"]{box-shadow:inset 3px 0 0 var(--danger); background:color-mix(in srgb, var(--danger) 14%, #151b20);}
  .mr-trail{display:flex; flex-wrap:wrap; gap:4px; align-items:center;} .mr-trail span{width:18px; height:18px; border-radius:3px; display:inline-flex; align-items:center; justify-content:center; font:600 10px var(--sans); color:var(--bg); background:var(--lc);} .mr-trail .now{background:none; color:var(--heading); box-shadow:inset 0 0 0 1.5px var(--vc, var(--cyan));}
  .mr .mr-ban{display:flex; flex-direction:column; gap:2px; padding:10px 12px; border-radius:6px; background:color-mix(in srgb, var(--vc) 16%, var(--panel)); border:1px solid color-mix(in srgb, var(--vc) 55%, transparent);}
  .mr-ban.v-safe{--vc:var(--cyan);} .mr-ban.v-slow{--vc:var(--amber);} .mr-ban.v-risky{--vc:var(--danger);} .mr-ban.v-end{--vc:var(--cyan);} .mr-ban.v-endbad{--vc:var(--danger);}
  .mr-ban .k{font:700 12px var(--sans); text-transform:uppercase; letter-spacing:.6px; color:color-mix(in srgb, var(--vc) 80%, var(--heading));} .mr-ban .t{font:13px/1.4 var(--sans); color:var(--text);}
  .mr-big{font:700 24px/1.2 var(--sans); color:var(--heading); padding:4px 2px;} .mr-big .w{display:inline-block; font-size:16px; letter-spacing:.6px; text-transform:uppercase; color:var(--cyan); margin-left:6px;} .mr-big .w.hot{color:var(--text);} .mr-big .s{display:block; font:12px var(--sans); color:var(--text-dim); margin-top:2px;}
  .mr-gauge{display:flex; flex-direction:column; gap:4px; padding-top:2px;} .mr-gauge .tr{position:relative; height:12px; margin:0 0 14px; background:var(--tag-fill); border-radius:3px;} .mr-gauge .tr b{position:absolute; top:0; bottom:0;} .mr-gauge .rg{background:color-mix(in srgb, var(--cyan) 30%, transparent);} .mr-gauge .tp{left:0; background:var(--cyan); border-radius:3px 0 0 3px;} .mr-gauge .rd{background:var(--danger);} .mr-gauge .ln{position:absolute; top:-3px; bottom:-3px; width:0; border-left:1px dashed var(--text-faint);} .mr-gauge .ln span, .mr-gauge .end{position:absolute; top:16px; font:10px var(--sans); color:var(--text-faint); white-space:nowrap; font-style:normal;} .mr-gauge .ln span{left:-8px;} .mr-gauge .end{right:0;} .mr-gl{display:flex; justify-content:space-between; gap:8px; font:11px var(--sans); color:var(--text-dim);} .mr-gl b{color:var(--text); font-weight:600;}
  .mr-lad{display:flex; flex-direction:column; gap:4px;} .mr-lad .zl{display:grid; grid-template-columns:repeat(4, 1fr); margin-left:44px; font:600 11px var(--sans);} .mr-lad .zl span{display:flex; align-items:center; gap:5px; color:var(--lc); padding-left:4px;} .mr-lad .zl i{width:7px; height:7px; border-radius:2px; background:var(--lc);}
  .mr-lad .row{display:flex; align-items:center; gap:8px;} .mr-lad .k{width:36px; font:12px var(--sans); color:var(--text-dim); text-align:right;}
  .mr-lad .tr{position:relative; flex:1; height:16px; border-radius:3px; background:linear-gradient(90deg, color-mix(in srgb, var(--text-dim) 14%, transparent) 0 25%, color-mix(in srgb, var(--danger) 14%, transparent) 25% 50%, color-mix(in srgb, var(--amber) 12%, transparent) 50% 75%, color-mix(in srgb, var(--text) 9%, transparent) 75% 100%);}
  .mr-lad .tr::before{content:''; position:absolute; inset:0; background:linear-gradient(90deg, transparent calc(25% - 1px), var(--panel) calc(25% - 1px) 25%, transparent 25% calc(50% - 1px), var(--panel) calc(50% - 1px) 50%, transparent 50% calc(75% - 1px), var(--panel) calc(75% - 1px) 75%, transparent 75%);}
  .mr-lad .tr b{position:absolute; top:2px; bottom:2px; border-radius:3px;} .mr-lad .now{background:var(--text);} .mr-lad .aft{background:var(--cyan);} .mr-lad .gone{background:var(--danger); display:flex; align-items:center; justify-content:center;} .mr-lad .gone span{font:700 9px/1 var(--sans); text-transform:uppercase; letter-spacing:.5px; color:#fff;}
  .mr-lad .say{font:12px var(--sans); color:var(--text-dim); margin-left:44px;} .mr-lad .say.bad{color:#f08b7e;}
  .mr-g5{display:flex; flex-direction:column; gap:6px; --g-hi:var(--cyan); --g-mid:var(--amber); --g-lo:var(--danger);}
  .mr-g5 .ends, .mr-g5 .row{display:flex; align-items:center; gap:8px;} .mr-g5 .k{width:44px; flex:none; font:12px var(--sans); color:var(--text-dim); text-align:right;}
  .mr-g5 .lab{flex:1; display:grid; grid-template-columns:10fr 40fr 50fr; font:600 11px var(--sans);} .mr-g5 .lab .z{text-align:center; white-space:nowrap;} .mr-g5 .lab .z.lo{text-align:left;} .mr-g5 .lab .z.hi{color:var(--g-hi);} .mr-g5 .lab .z.mid{color:var(--g-mid);} .mr-g5 .lab .z.lo{color:var(--g-lo);}
  .mr-g5 .lab2{flex:1; display:flex; justify-content:space-between; font:11px var(--sans); color:var(--text-faint); margin-top:-2px;}
  .mr-g5 .tr{position:relative; flex:1; height:14px; background:linear-gradient(90deg, color-mix(in srgb, var(--g-lo) 15%, transparent) 0 10%, color-mix(in srgb, var(--g-mid) 13%, transparent) 10% 50%, color-mix(in srgb, var(--g-hi) 13%, transparent) 50% 100%); border-left:2px solid var(--text-dim); border-right:2px solid var(--text-faint);}
  .mr-g5 .tr.cl{border-left-color:var(--danger); box-shadow:-2px 0 0 color-mix(in srgb, var(--danger) 40%, transparent);}
  .mr-g5 .rg{position:absolute; top:0; bottom:0;} .mr-g5 .rg.hi{background:color-mix(in srgb, var(--g-hi) 55%, transparent);} .mr-g5 .rg.mid{background:color-mix(in srgb, var(--g-mid) 55%, transparent);} .mr-g5 .rg.lo{background:color-mix(in srgb, var(--g-lo) 60%, transparent);} .mr-g5 .mk{position:absolute; top:-3px; bottom:-3px; width:2px; margin-left:-1px; background:var(--heading); border-radius:1px;}
  .mr-g5 .say{font:12px var(--sans); color:var(--text-dim); margin-left:52px;} .mr-g5 .say.bad{color:#f08b7e;}
  .mr-r5 .hm-c.cm0{--lc:var(--cyan);} .mr-r5 .mr-set .dmg-seg button.hm-c{color:var(--lc);} .mr-r5 .hm-ans button.hm-c > span:first-child{color:var(--lc);}   /* 5c: the answer words in their status colour (the owner) */ .mr-r5 .mr-dot.cm0{--lc:var(--cyan);}
  @media (min-width:641px){ .mr-r5 .hm-ans{grid-template-columns:repeat(4, minmax(0, 1fr));} }
  .mr-set{display:flex; flex-direction:column; gap:10px;} .mr-lab{font:12px var(--sans); color:var(--text-dim); margin-bottom:4px; display:block;}
  .mr-set .dmg-seg{margin-top:0;} .mr-set .dmg-seg button{min-height:34px; display:inline-flex; align-items:center; justify-content:center; gap:6px;} .mr-set .dmg-seg button i{width:8px; height:8px; border-radius:2px; background:var(--lc); flex:none;}
  .mr-two{display:grid; grid-template-columns:repeat(2, minmax(0, 1fr)); gap:10px;}
  .mr-ship{display:grid; grid-template-columns:minmax(0, 1fr) auto auto; gap:4px 8px; align-items:center;} .mr-ship .m{grid-column:1/-1; font:12px var(--sans); color:var(--text-dim);} .mr-ship .x-close{position:static;}
  .mr-ship .dmg-chip{min-height:32px; padding:0 10px; font-size:12px;}
  .mr-hole{font:12px/1.45 var(--sans); color:var(--text-dim);} .mr-hole b{color:var(--text);}
  .mr-pre{display:flex; align-items:center; gap:8px; flex-wrap:wrap; font:13px var(--sans); color:var(--text);} .mr-pre .it-gtag{margin-left:0;}
  .mr-opth{font:12px var(--sans); color:var(--text-dim);}
  .mr-opts{display:grid; grid-template-columns:repeat(var(--n, 2), minmax(0, 1fr)); gap:8px;}
  .mr button.mr-opt{--vc:var(--line); display:flex; flex-direction:column; align-items:stretch; gap:5px; min-height:0; padding:10px 12px; text-align:left; font:13px/1.35 var(--sans); color:var(--text); background:var(--panel); border:1px solid var(--line); border-top:3px solid var(--vc); border-radius:6px; cursor:pointer; letter-spacing:0; text-transform:none;}
  .mr button.mr-opt.v-safe{--vc:var(--cyan);} .mr button.mr-opt.v-slow{--vc:var(--amber);} .mr button.mr-opt.v-risky{--vc:var(--danger);}
  .mr button.mr-opt:hover, .mr button.mr-opt:focus-visible{background:var(--tag-fill-hover); border-color:var(--accent-edge); border-top-color:var(--vc);}
  .mr button.mr-opt[aria-pressed="true"]{background:color-mix(in srgb, var(--vc) 10%, var(--panel)); border-color:color-mix(in srgb, var(--vc) 70%, var(--line)); cursor:default;}
  .mr-opt .mr-top{font-size:11px;} .mr-opt .pk{font:600 11px var(--sans); color:var(--text-dim);} .mr-opt[aria-pressed="true"] .pk{color:var(--heading);}
  .mr-opt .mr-do{font-size:16px;} .mr-opt .mr-do .w{font-size:13px;}
  .mr-opt .pl{font:12px var(--sans); color:var(--text);} .mr-opt .pl b{font-weight:600;} .mr-opt .rk{font:12px/1.35 var(--sans); color:#f08b7e;} .mr-opt .mr-wait{font-size:12px;}
  .mr-chosen{display:flex; flex-direction:column; gap:6px; padding:8px 10px; border:1px solid var(--line); border-radius:6px; background:var(--panel);}
  @media (max-width:640px){ .wh-pop.mr-tall{max-height:90%;} .mr-opts{grid-template-columns:minmax(0, 1fr);} .wh-pop.mr-tall .mr-opts{grid-template-columns:repeat(var(--n, 2), minmax(0, 1fr)); gap:6px;} .wh-pop.mr-tall .mr-opt{padding:8px;} .wh-pop.mr-tall .mr-opt .mr-sub{display:none;} .wh-pop.mr-tall .mr-opt .mr-do{font-size:15px;} .wh-pop.mr-tall .mr-opt .mr-top{flex-wrap:wrap;} .wh-pop.mr-tall .mr-opt .it-gtag{white-space:normal; max-width:100%;} .mr button.mr-opt{min-height:44px;} }
  @media (max-width:640px){ .mr-two{grid-template-columns:minmax(0, 1fr);} .mr-acts button{min-height:44px;} .mr .hm-ans button{min-height:48px;} .mr-x{min-height:44px;} .mr-alt{min-height:44px;} .mr-do{font-size:17px;} .mr-big{font-size:22px;} .mr-ship .dmg-chip{min-height:44px;} .mr-set .dmg-seg button{min-height:44px;} }
  `;
  document.head.appendChild(css);
  const E = escapeHtml, L = () => window.MR_LAYOUT, X = {det: false, hist: false};   // the mockup's own folds (details, steps so far)
  // ---- the verdict: one word, one line, one alternative
  function slowPv(H, st){ const pv = H.pv; return !!(st && st.fast && pv && (L() === 'F' || pv.cap || pv.thi >= WH_MASS_SLOW_MS)); }   // F: whenever a faster way exists (the owner)
  function isSlow(pv){ return !!(pv && (pv.cap || pv.thi >= WH_MASS_SLOW_MS)); }
  function verdict(pl, st, H, stuck){
    if(stuck) return {k: 'risky', tag: 'No safe step', why: `The next jump ${hmDirWord(pl, st)} would close it with ${hmWho(pl, st)} stuck in ${hmFarSide(pl)}.`};
    if(st.part) return {k: 'safe', tag: 'Part step', why: 'Only the ships that jumped are counted. Show Info, as for any step.'};
    if(st.isFast || st.risk > 0){
      const why = st.stuck > 0 ? `${hmRiskTxt(st.stuck)} it closes with ${hmWho(pl, st)} stuck in ${hmFarSide(pl)}` + (st.col > 0 ? `; ${hmRiskTxt(st.col)} it closes early (everyone home)` : '')
        : `${hmRiskTxt(st.col)} it closes on ${st.lastIn}’s jump in: everyone home, but not crit`;
      const kind = st.stuck > 0 ? 'can strand' : 'can close early';
      return {k: 'risky', tag: L() === 'F' ? `Risky · ${kind}` : st.isFast ? 'Risky · your pick' : 'Risky', why: why.charAt(0).toUpperCase() + why.slice(1) + '.'};
    }
    if(slowPv(H, st) && isSlow(H.pv)) return {k: 'slow', tag: 'Safe · slow', why: `Small trips to stay safe: ${hmPvAllTxt(H.pv)}.`};
    const n = st.g.length, last = n > 1 && hmShare(pl.P, st.m) > 0;
    return {k: 'safe', tag: 'Safe', why: last ? `This can close it, as planned: jump lightest first, ${pl.ships[st.g[n - 1].i].name} last.` : pl.goal === 'roll' && st.home === false ? 'Nobody can be left behind.' : 'This jump can’t close the hole.'};
  }
  function altBtn(pl, st, H, short){
    if(st.isFast){ const s = st.slow, pv = H.pvSafe; return `<button type="button" class="mr-alt" data-hm="safe">Back to the safe way: ${E(hmShortTxt(pl, s))}<span class="d">${E(pv ? ` · ${hmPvTxt(pv)} steps, ${hmPvTimeTxt(pv)}` : '')}</span></button>`; }
    if(slowPv(H, st)){ const f = st.fast, pf = hmPreview(pl, true); return `<button type="button" class="mr-alt" data-hm="fast">Faster: ${E(hmShortTxt(pl, f))}<span class="d">${E(` · ${hmPvTxt(pf)} steps, ${hmPvTimeTxt(pf)} · ${hmRiskShort(f)}`)}</span></button>`; }
    if(st.risk > 0 && st.finAlt) return st.finAlt.map(i => { const q = hmClone(pl); q.free = (pl.free || []).concat([i]); const pv = hmPreview(q); return `<button type="button" class="mr-alt" data-hm="finnow" data-hm-f="${Number(i)}">Safe: send ${E(pl.ships[i].name)} (finisher) instead<span class="d">${E(` · ${hmPvTxt(pv)} steps, ${hmPvTimeTxt(pv)}`)}</span></button>`; }).join('');
    return '';
  }
  // the instruction: who, then the direction and prop as words ("Thorax OUT HOT"; mixed modes name them per ship)
  function doHtml(pl, st, cls){
    const d = hmDirWord(pl, st), one = hmOneMode(st), G = hmGroups(pl, st);
    if(one){ const m = hmModeWord(st.g[0].mo); return `${E(G.map(hmNm).join(', '))} <span class="w">${E(d)}</span> <span class="w hot">${E(m)}</span>`; }
    return `${G.map(e => `${E(hmNm(e))} <span class="d" style="font-size:13px; font-weight:400; color:var(--text-dim)">(${E(hmModesOf(e))})</span>`).join(' + ')} <span class="w">${E(d)}</span>`;
  }
  function subHtml(pl, st){
    const from = st.dir === 'out' ? `${pl.here} → ${pl.there}` : `${pl.there} → ${pl.here}`, how = [...new Set(st.g.map(x => x.mo.k === 'hot' ? `${x.mo.lab} as you jump` : x.mo.k === 'zpme' ? 'ZPME on, prop off' : 'prop module off'))].join(' · ');
    return `${E(how.charAt(0).toUpperCase() + how.slice(1))} · ${E(hmT(st.m))} · ${E(from)}`;
  }
  function waitHtml(pl, st){ return st.wait ? `<div class="mr-wait">${E(`Wait until ${new Date(st.wait).toTimeString().slice(0, 5)}: polarized`)}</div>` : ''; }
  function detailsList(pl, st, H, stuck){
    const li = [];
    li.push(`How: ${[...new Set(st.g.map(x => hmModeHow(x.mo)))].join(' · ')}.`);
    if(!st.part && st.g.length > 1 && hmShare(pl.P, st.m) > 0) li.push(`Order: lightest first, ${pl.ships[st.g[st.g.length - 1].i].name} (${hmModeWord(st.g[st.g.length - 1].mo)}) last.`);
    if(st.wait) li.push(`${hmWho(pl, st)} jumped ${hmDirWord(pl, st)} less than 5 minutes ago: the hole is polarized for them until ${new Date(st.wait).toTimeString().slice(0, 5)}.`);
    if(st.risk > 0 || st.isFast) li.push('Odds: ' + hmRiskWords(pl, st));
    const sf = stuck ? hmSafeTxt(pl, st, true) : st.risk > 0 ? hmSafeTxt(pl, st) : ''; if(sf) li.push(sf);
    if(st.finAlt){ const fr = new Set(pl.free || []); const nm = pl.ships.filter((s, i) => s.fin && !s.lost && !fr.has(i)).map(s => s.name); if(nm.length) li.push(`${nm.join(', ')} (finisher) ${nm.length > 1 ? 'are' : 'is'} kept for the end.`); }
    if(H.pv && !stuck) li.push(`Plan: ${hmPvAllTxt(H.pv)}${H.pv.risky ? ', may need a risky trip' : ''}.`);
    li.push(`Hole: ${pl.H.code}, ${hmT(pl.H.M0)} (±10%), up to ${hmT(pl.H.J)} a jump. Goal: ${pl.goal === 'roll' ? 'roll it' : 'crit it'}, finish in ${pl.fin === 'this' ? pl.here : pl.there}.`);
    return li.map(x => `<li>${E(x)}</li>`).join('');
  }
  const fold = (k, label, n) => `<button type="button" class="mr-x" data-mr-x="${E(k)}" aria-expanded="${E(String(!!X[k]))}">${IT_CHEV}${E(label)}${n !== undefined ? E(` (${n})`) : ''}</button>`;
  function histHtml(pl){ return pl.hist.length ? fold('hist', 'Steps so far', pl.hist.length) + `<ol class="mr-hist"${X.hist ? '' : ' hidden'}>${pl.hist.map(x => `<li><span>${E(x.short)}</span> ${hmSaidHtml(x.obs)}</li>`).join('')}</ol>` : ''; }
  // answers; with next: what comes after each answer, under it (layout B)
  function ansHtml(pl, st, now, next){
    const can = new Set(hmPossibleSays(pl, st));
    return `<div class="hm-ans">${(L() === 'F' ? ['gone', 'critical', 'reduced', 'stable'] : ['stable', 'reduced', 'critical', 'gone']).map(k => {
      let nx = ''; if(next){ if(!can.has(k)) nx = 'not expected'; else { const q = hmClone(pl); hmApply(q, st, k, now + 60e3); const n2 = hmNext(q, now + 60e3); nx = q.done ? ({rolled: 'rolled', crit: 'crit: done', stranded: 'closed: someone stuck', closed: 'closed (not crit)'}[q.done]) : n2 && !n2.none ? `then ${hmShortTxt(q, n2)}${n2.risk > 0 ? ' · risky' : ''}` : 'no safe step'; } }
      return `<button type="button" class="${E('hm-c ' + WH_MASS_CM[k])}" data-hm-say="${E(k)}" title="${E('Show Info says: ' + WH_MASS_SAYS[k])}"><span><i></i>${E(L() === 'F' ? {stable: '> 50%', reduced: '< 50%', critical: '< 10%', gone: 'Gone'}[k] : WH_MASS_SAYS[k])}</span>${nx ? `<span class="nx">${E(nx)}</span>` : ''}</button>`; }).join('')}</div>`;
  }
  function nextHtml(pl, st, now){ const H = hmState(); return `<button type="button" class="mr-x" data-hm="br" aria-expanded="${E(String(H.open))}">${IT_CHEV}What comes next</button><ul class="hm-br"${H.open ? '' : ' hidden'}>${hmBranchesHtml(pl, st, now)}</ul>`; }
  function barHtml(pl, foot){
    const H = hmState(), n = H.run ? H.run.log.length : 0;
    return `<div class="${foot ? 'mr-bar mr-foot' : 'mr-bar'}"><span class="mr-run"><b>${E(pl.H.code)}</b> ${E(`${pl.here} ↔ ${pl.there} · ${pl.goal === 'roll' ? 'Roll' : 'Crit'}, end in ${pl.fin === 'this' ? pl.here : pl.there}`)}</span><span class="mr-acts">`
      + `<button type="button" data-hm="undo"${n ? '' : ' disabled'}>Undo</button><button type="button" data-mr="more" aria-haspopup="menu">More…</button></span>${hmErrHtml()}</div>`
      + (H.rs ? whAskHtml(`Start over? The ${pl.hist.length} step${pl.hist.length === 1 ? '' : 's'} so far are forgotten; the hole starts from what it says now.`, [['hm-rs', 'Start over'], ['hm-rs-no', 'Keep going']]) : '');
  }
  function statHtml(pl, H, stuck){
    const cm = WH_MASS_CM[pl.obs], said = pl.obs === 'fresh' ? 'Fresh' : 'Says ' + WH_MASS_SAYS[pl.obs].toLowerCase();
    if(L() === 'F'){   // round 5d (the owner): "Status: <status with color based on status> Trips Remaining: <N-N> Time: N-N min with polarization"; then "Jumps remaining" (the owner: "sure, your suggestion works.")
      const w = pl.obs === 'fresh' ? 'Fresh' : {stable: '> 50%', reduced: '< 50%', critical: '< 10%'}[pl.obs] || '';
      return `<div class="mr-stat"><span>Status: <b class="${E('mr-st hm-c ' + (cm || 'cm0'))}">${E(w)}</b></span>${H.pv && !stuck ? `<span>Jumps remaining: <b>${E(hmPvTxt(H.pv))}</b></span><span>Time: <b>${E(hmPvTimeTxt(H.pv))}</b></span>` : ''}</div>`;
    }
    return `<div class="mr-stat"><span class="${E('mr-dot hm-c ' + (cm || 'cm0'))}"><i></i>${E(said)}</span>${H.pv && !stuck ? `<span>about <b>${E(hmPvTxt(H.pv))}</b> to go · ${E(hmPvTimeTxt(H.pv))}</span>` : ''}</div>`;
  }
  const tagCls = {safe: 'whlo', slow: 'whmid', risky: 'whhi', end: 'whlo', endbad: 'whhi'};
  // ---- the hole gauge (D): what could be left, the 10% and 50% lines, and this trip's mass from empty: red where it could close the hole
  function gaugeHtml(pl, st){
    const P = pl.P; if(!P.length) return '';
    const r = (v) => Math.round(v / 1000) * 1000, lo = Math.max(0, hmLo(P[0])), hi = Math.max(...P.map(c => c[1] + c[3]));
    const M = [0.15, 0.55, 1.1].map(f => pl.M0 * f).find(m => m >= hi * 1.1) || pl.M0 * 1.1, x = (v) => Math.max(0, Math.min(100, v / M * 100));
    const trip = st && !st.none ? (st.need || st.m) : 0, red = trip > lo ? Math.min(trip, hi) : 0;
    const ln = (f) => pl.M0 * f <= M ? `<i class="ln" style="left:${x(pl.M0 * f)}%"><span>${f * 100}%</span></i>` : '';
    return `<div class="mr-gauge" role="img" aria-label="${E(`Left in the hole: ${hmT(r(lo))} to ${hmT(r(hi))}; this trip ${hmT(trip)}`)}"><div class="tr">`
      + `<b class="rg" style="left:${x(lo)}%; width:${Math.max(0.8, x(hi) - x(lo))}%"></b>` + (trip ? `<b class="tp" style="width:${Math.max(0.8, x(Math.min(lo, trip)))}%"></b>` : '')
      + (red ? `<b class="rd" style="left:${x(lo)}%; width:${Math.max(0.8, x(red) - x(lo))}%"></b>` : '') + ln(0.1) + ln(0.5) + `<i class="end">${E((M / 1e6).toFixed(M < 1e6 ? 2 : 1))} M t</i></div>`
      + `<div class="mr-gl"><span>Left in the hole: <b>${E(hmT(r(lo)))}</b> to <b>${E(hmT(r(hi)))}</b></span>${trip ? `<span>This trip: <b style="color:${red ? 'var(--danger)' : 'var(--cyan)'}">${E(hmT(trip))}</b>${red ? ' · can close it' : ''}</span>` : ''}</div></div>`;
  }
  // ---- round 4: the hole ladder (the owner: "can we make it easier to understand visually?"): Show Info's four words as four equal steps,
  // Gone | < 10% | < 50% | > 50%, in the answer buttons' colours; "Now" marks where the hole could be, "After" where it could be once this
  // trip is through. Any part of After in Gone is red: this trip can close it
  function ladderHtml(pl, st){
    const P = pl.P; if(!P.length) return '';
    // as fractions of each possible hole's own total, so the steps line up with Show Info's words (a hole's total is only known to ±10%)
    const trip = st && !st.none ? (st.need || st.m) : 0, f = (c, d) => [(c[1] - c[3] - d) / (c[0] + c[2]), (c[1] + c[3] - d) / (c[0] - c[2])];
    const span = (d) => { let lo = Infinity, hi = -Infinity; for(const c of P){ const [a, b] = f(c, d); if(a < lo) lo = a; if(b > hi) hi = b; } return [lo, hi]; };
    const ED = [[0, 0.1], [0.1, 0.5], [0.5, 1]], x = (v) => { if(v <= 0) return 25; for(let k = 0; k < 3; k++){ const [a, b] = ED[k]; if(v <= b || k === 2) return Math.min(100, 25 * (k + 1) + 25 * (Math.min(b, v) - a) / (b - a)); } return 100; };
    const band = (a, b, cls) => `<b class="${cls}" style="left:${x(a)}%; width:${Math.max(1.5, x(b) - x(a))}%"></b>`;
    const r = (v) => Math.round(v / 1000) * 1000, lo = Math.max(0, hmLo(P[0])), hi = Math.max(...P.map(c => c[1] + c[3]));
    const [nLo, nHi] = span(0), [aLo, aHi] = span(trip), can = trip > 0 && aLo <= 0, all = trip > 0 && aHi <= 0;
    const zones = [['cmx', 'Gone'], ['cm2', '< 10%'], ['cm1', '< 50%'], ['cm0', '> 50%']].map(([c, t]) => `<span class="${E('hm-c ' + c)}"><i></i>${E(t)}</span>`).join('');
    const gone = '<b class="gone" style="left:0; width:25%"><span>closes</span></b>';
    const after = trip ? (all ? gone : can ? gone + (aHi > 0 ? band(0, aHi, 'aft') : '') : band(aLo, aHi, 'aft')) : '';
    const said = all ? 'This trip closes it' : can ? `This trip can close it, or leave up to ${hmT(r(hi - trip))}` : `After this trip: ${hmT(r(lo - trip))} to ${hmT(r(hi - trip))} left`;
    return `<div class="mr-lad" role="img" aria-label="${E(`Now ${hmT(r(lo))} to ${hmT(r(hi))} left. ${said}.`)}"><div class="zl">${zones}</div>`
      + `<div class="row"><span class="k">Now</span><span class="tr">${band(Math.max(0.001, nLo), Math.min(1, nHi), 'now')}</span></div>`
      + (trip ? `<div class="row"><span class="k">After</span><span class="tr">${after}</span></div>` : '')
      + `<div class="${E(can ? 'say bad' : 'say')}">${E(said)}</div></div>`;
  }
  // ---- round 5: the hole gauge as the owner drew it ("i'd place it more like a threshold at the very end. "gone" and "fresh" would be the two
  // extreme ends of the spectrum ... teal ... >50% status, amber is <50%, red is <10% ... current range can be denoted without a solid forecolor,
  // just use that range's background color and place markers to represent the range"): Fresh at the left end, Gone a threshold at the right
  // end, three faint sections between (> 50% teal, < 50% amber, < 10% red, each a third); a range is its sections brightened between two
  // markers, like the damage chart's range lines. Rows: Now, After this jump (what Show Info should say next, so it agrees with the answers
  // under it) and, when this step comes back, After the return
  function gauge5Html(pl, st){
    const P = pl.P; if(!P.length) return '';
    const f = (c, d) => [(c[1] - c[3] - d) / (c[0] + c[2]), (c[1] + c[3] - d) / (c[0] - c[2])];
    const span = (d) => { let lo = Infinity, hi = -Infinity; for(const c of P){ const [a, b] = f(c, d); if(a < lo) lo = a; if(b > hi) hi = b; } return [lo, hi]; };
    const x = (v) => Math.max(0, Math.min(100, v * 100));   // round 5b (the owner: "make the 10% portion of the bar actually 10% of the width"): proportional; 5c: Gone on the left ("flip the bar so gone is on the left please")
    const words = (lo, hi) => [[0.5, 1.2, 'More than 50%'], [0.1, 0.5, 'Less than 50%'], [0, 0.1, 'Less than 10%']].filter(([a, b]) => hi > a && lo < b).map(z => z[2]);
    const Z = [[0, 10, 'lo'], [10, 50, 'mid'], [50, 100, 'hi']];
    const row = (k, lo, hi, tip) => { const a = x(Math.max(0, lo)), b = x(Math.min(1, hi)), cl = lo <= 0;
      const segs = Z.map(([p, q, c]) => { const l = Math.max(a, p), r = Math.min(Math.max(b, a + 0.8), q); return r > l ? `<b class="${E('rg ' + c)}" style="left:${l}%; width:${r - l}%"></b>` : ''; }).join('');
      return `<div class="row" title="${E(tip)}"><span class="k">${E(k)}</span><span class="${E(cl ? 'tr cl' : 'tr')}">${segs}<i class="mk" style="left:${a}%"></i><i class="mk" style="left:${b}%"></i></span></div>`; };
    const m = st && !st.none ? st.m : 0, back = st && !st.none && st.need > st.m + 1 ? st.need : 0;
    const [nLo, nHi] = span(0), out = [], says = [];
    out.push(row('Now', nLo, nHi, 'Where the hole could be now'));
    if(m){ const [a, b] = span(m); out.push(row('After', a, b, 'After this jump: what Show Info should say next')); const w = words(a, b); if(a <= 0) says.push('This jump can close it'); }   // 5d: the After row says what Show Info will say; words only for a close (the owner)
    if(back){ const [a, b] = span(back); out.push(row('Return', a, b, 'After the way back')); if(a <= 0) says.push('The way back can close it'); }
    const bad = says.some(t => /can close/.test(t));
    return `<div class="mr-g5" role="img" aria-label="${E(says.length ? says.join('. ') : 'Where the hole could be now and after this trip')}"><div class="ends"><span class="k"></span><span class="lab"><span class="z lo">&lt; 10%</span><span class="z mid">&lt; 50%</span><span class="z hi">&gt; 50%</span></span></div>`
      + out.join('') + `<div class="ends"><span class="k"></span><span class="lab2"><span>◂ Gone</span><span>Fresh ▸</span></span></div>` + (says.length ? `<div class="say bad">${E(says.join('. ') + '.')}</div>` : '') + '</div>';
  }
  // ---- the run, per layout
  function cardHtml(pl, st, H, stuck, o = {}){
    const v = verdict(pl, st, H, stuck), alt = o.noAlt ? '' : altBtn(pl, st, H);
    return `<div class="${E((o.noNow ? '' : 'hm-now ') + 'mr-card v-' + v.k)}"><div class="mr-top"><span class="${E('it-gtag ' + tagCls[v.k])}">${E(v.tag)}</span><span>${E(`Step ${pl.hist.length + 1}`)}</span></div>`
      + (stuck ? '' : `<div class="mr-do">${doHtml(pl, st)}</div><div class="mr-sub">${subHtml(pl, st)}</div>` + waitHtml(pl, st))
      + `<div class="${E('mr-why v-' + v.k)}">${E(v.why)}</div>${alt}`
      + fold('det', 'Details') + `<ul class="mr-det"${X.det ? '' : ' hidden'}>${detailsList(pl, st, H, stuck)}</ul></div>`;
  }
  function stuckTail(pl, st){ return `<div class="mr-q">${E(`${hmSafeTxt(pl, st, true)} Or leave it here: it says ${WH_MASS_SAYS[pl.obs].toLowerCase()}.`.trim())}</div><div class="wh-acts"><button type="button" data-hm="af">+ Finisher</button></div>`; }
  function endHtml(pl, H){
    const bad = pl.done === 'stranded' || (pl.done === 'closed' && pl.goal === 'crit'), k = bad ? 'endbad' : 'end', tag = {rolled: 'Rolled', crit: 'Crit', stranded: 'Ships stuck', closed: 'Closed early'}[pl.done] || 'Done';
    return (L() === 'C' ? `<div class="${E('mr-ban v-' + k)}"><span class="k">${E(tag)}</span><span class="t">${E(hmDoneTxt(pl))}</span></div>` : `<div class="${E('hm-now mr-card v-' + k)}"><div class="mr-top"><span class="${E('it-gtag ' + tagCls[k])}">${E(tag)}</span><span>${E(`${pl.hist.length} steps`)}</span></div><div class="mr-why">${E(hmDoneTxt(pl))}</div></div>`)
      + (H.ask ? whAskHtml(H.ask, [['hm-rm', 'Remove'], ['hm-rm-no', 'Keep it']]) : '') + histHtml(pl)
      + '<div class="wh-acts"><button type="button" data-hm="delcur">Delete this run</button></div>' + (H.delAsk && H.run && H.delAsk === H.run.id ? hmRunDelAskHtml(H.run) : '');
  }
  function runHtml(){
    const H = hmState(), pl = H.pl, now = Date.now(), lay = L(); let st = pl.done ? null : hmNext(pl, now);
    if(H.fast && st && st.fast) st = st.fast; else H.fast = false;
    const stuck = !!(st && !st.none && st.risk >= 0.99); H.step = st;
    const top = hmHeadHtml() + barHtml(pl) + hmAddFHtml() + hmLostHtml() + (H.runsOpen ? hmRunsHtml() : '');
    if(pl.done) return top + (lay === 'D' ? gaugeHtml(pl, null) : '') + endHtml(pl, H);
    if(!st || st.none) return top + `<div class="hm-now mr-card v-risky"><div class="mr-why">${E(pl.ships.some(x => x.lost && !x.podHome) ? 'No ships left: add one with + Finisher, or with Change.' : 'No ship here can jump this hole.')}</div></div>`;
    const reset = pl.reset ? '<div class="wh-note it-warn">That answer doesn’t fit these masses, so the steps start again from what it says now. Check the ships or the type.</div>' : '';
    const ask = stuck ? stuckTail(pl, st) : `<div class="mr-q">${E(lay === 'F' ? 'Status after this jump:' : 'Then Show Info on the hole. It says:')}</div>${ansHtml(pl, st, now, lay === 'B' || lay === 'F')}`;
    if(lay === 'A') return top + statHtml(pl, H, stuck) + reset + cardHtml(pl, st, H, stuck) + ask + (stuck ? '' : nextHtml(pl, st, now)) + histHtml(pl);
    if(lay === 'E') return top + reset + waysHtml(pl, st, H, stuck, now) + ask + (stuck ? '' : nextHtml(pl, st, now)) + histHtml(pl);
    if(lay === 'F') return top + gauge5Html(pl, st) + reset + waysHtml(pl, st, H, stuck, now) + ask + histHtml(pl);
    if(lay === 'D') return top + gaugeHtml(pl, st) + statHtml(pl, H, stuck) + reset + cardHtml(pl, st, H, stuck) + ask + (stuck ? '' : nextHtml(pl, st, now)) + histHtml(pl);
    if(lay === 'B') return top + `<div class="hm-now mr-plan">${planHtml(pl, st, H, stuck)}${trailHtml(pl, st, H, stuck)}</div>` + reset + cardHtml(pl, st, H, stuck, {noAlt: !!(st.isFast || slowPv(H, st)), noNow: true}) + ask;
    if(lay === 'C'){
      const v = verdict(pl, st, H, stuck);
      return hmHeadHtml() + hmAddFHtml() + hmLostHtml() + (H.runsOpen ? hmRunsHtml() : '') + reset
        + `<div class="${E('hm-now mr-ban v-' + v.k)}"><span class="k">${E(v.tag)}${E(H.pv && !stuck ? ` · step ${pl.hist.length + 1} · ${hmPvTxt(H.pv)} to go` : '')}</span><span class="t">${E(v.why)}</span></div>`
        + (stuck ? '' : `<div class="mr-big">${doHtml(pl, st)}<span class="s">${subHtml(pl, st)}</span></div>`) + waitHtml(pl, st) + altBtn(pl, st, H) + ask
        + fold('det', 'Details') + `<div class="mr-det mr-detc"${X.det ? '' : ' hidden'}>${statHtml(pl, H, stuck)}<ul style="margin:0; padding-left:16px">${detailsList(pl, st, H, stuck)}</ul>${stuck ? '' : `<div class="mr-q">What comes next</div><ul class="hm-br">${hmBranchesHtml(pl, st, now)}</ul>`}${pl.hist.length ? `<div class="mr-q">Steps so far</div><ol class="mr-hist">${pl.hist.map(x => `<li><span>${E(x.short)}</span> ${hmSaidHtml(x.obs)}</li>`).join('')}</ol>` : ''}</div>`
        + barHtml(pl, true);
    }
    return '';
  }
  // ---- E: the two ways apart (round 2; the owner: "i'd like to see an option that separates the two options rather than nesting one inside the
  // other."): when there's a choice, each way is its own card (safe on the left), the one in use pressed; the answers below are for that one
  function waysOf(pl, st, H, now){
    const S = (x, q, pv, pick, on) => ({st: x, pl: q, pv, pick, on});
    if(st.isFast) return [S(st.slow, pl, H.pvSafe, {hm: 'safe'}, false), S(st, pl, H.pv, null, true)];
    if(slowPv(H, st)) return [S(st, pl, H.pv, null, true), S(st.fast, pl, hmPreview(pl, true), {hm: 'fast'}, false)];
    if(st.risk > 0 && st.finAlt) return st.finAlt.slice(0, 2).map(i => { const q = hmClone(pl); q.free = (pl.free || []).concat([i]); const s2 = hmNext(q, now); return s2 && !s2.none ? S(s2, q, hmPreview(q), {hm: 'finnow', hmF: String(i)}, false) : null; }).filter(Boolean).concat([S(st, pl, H.pv, null, true)]);
    return null;
  }
  function optHtml(w, H){
    const x = w.st, risky = x.isFast || x.risk > 0, k = risky ? 'risky' : (w.pv && (w.pv.cap || w.pv.thi >= WH_MASS_SLOW_MS) ? 'slow' : 'safe');
    const tag = risky ? (L() === 'F' ? `Risky · ${x.stuck > 0 ? 'can strand' : 'can close early'}` : 'Risky') : k === 'slow' ? 'Safe · slow' : 'Safe', fin = w.pick && w.pick.hm === 'finnow';
    const da = w.pick ? Object.entries(w.pick).map(([a, v]) => ` data-${a.replace(/[A-Z]/g, c => '-' + c.toLowerCase())}="${E(v)}"`).join('') : ' data-mr="on"';
    const title = w.on ? 'The way in use' : fin ? 'Use this way: the finisher goes now (Undo takes it back)' : 'Use this way for this step';
    return `<button type="button" class="${E('mr-opt v-' + k)}" aria-pressed="${E(String(!!w.on))}"${da} title="${E(title)}"><span class="mr-top"><span class="${E('it-gtag ' + tagCls[k])}">${E(tag)}</span><span class="pk">${E(w.on ? '✓ In use' : 'Use this')}</span></span>`
      + `<span class="mr-do">${doHtml(w.pl, x)}</span><span class="mr-sub">${subHtml(w.pl, x)}</span>`
      + (x.wait ? `<span class="mr-wait">${E(`Wait until ${new Date(x.wait).toTimeString().slice(0, 5)}`)}</span>` : '')
      + (w.pv ? `<span class="pl">${E('About ')}<b>${E(hmPvTxt(w.pv))}</b>${E(` steps · ${hmPvTimeTxt(w.pv).replace(' with polarization', '')}`)}</span>` : '')
      + (risky ? `<span class="rk">${E(hmRiskShort(x).replace(/^./, c => c.toUpperCase()))}</span>` : fin ? '<span class="mr-sub">Sends the finisher now</span>' : '')
      + '</button>';
  }
  function waysHtml(pl, st, H, stuck, now){
    const ws = stuck ? null : waysOf(pl, st, H, now);
    if(!ws || ws.length < 2) return statHtml(pl, H, stuck) + cardHtml(pl, st, H, stuck, {noAlt: true});
    return statHtml(pl, H, true) + `<div class="hm-now mr-plan"><div class="mr-opth">${E(`Step ${pl.hist.length + 1}: two ways. Pick one, then jump.`)}</div><div class="mr-opts" style="--n:${ws.length}">${ws.map(w => optHtml(w, H)).join('')}</div></div>`
      + fold('det', 'Details of the way in use') + `<ul class="mr-det"${X.det ? '' : ' hidden'}>${detailsList(pl, st, H, stuck)}</ul>`;
  }
  // B: the plan first: the safe way and the faster way side by side when there's a choice; the trail of answers so far
  function planHtml(pl, st, H, stuck){
    if(stuck) return '';
    const isF = !!st.isFast, has = isF || slowPv(H, st);
    if(!has){ const pv = H.pv; return pv ? `<div class="mr-stat"><span>Plan: about <b>${E(hmPvTxt(pv))}</b> more steps · ${E(hmPvTimeTxt(pv))}${pv.risky ? ' · may need a risky trip' : ' · safe all the way'}</span></div>` : ''; }
    const pS = isF ? H.pvSafe : H.pv, f = isF ? st : st.fast, pF = isF ? H.pv : hmPreview(pl, true);
    return `<div class="dmg-seg mr-seg" role="group" aria-label="Which way"><button type="button" class="p-safe" data-hm="safe" aria-pressed="${E(String(!isF))}"><b>Safe way</b><span class="s">${E(pS ? `${hmPvTxt(pS)} steps · ${hmPvTimeTxt(pS)}` : '')}</span></button>`
      + `<button type="button" class="p-fast" data-hm="fast" aria-pressed="${E(String(isF))}"><b>Faster</b><span class="s">${E(`${hmPvTxt(pF)} steps · ${hmPvTimeTxt(pF)} · ${hmRiskShort(f)}`)}</span></button></div>`;
  }
  function trailHtml(pl, st, H, stuck){
    const v = verdict(pl, st, H, stuck), vc = {safe: 'var(--cyan)', slow: 'var(--amber)', risky: 'var(--danger)'}[v.k];
    return `<div class="mr-stat"><span class="mr-trail" aria-label="Answers so far">${pl.hist.map((x, i) => `<span class="${E('hm-c ' + WH_MASS_CM[x.obs])}" title="${E(`${i + 1}. ${x.short}: ${WH_MASS_SAYS[x.obs]}`)}">${i + 1}</span>`).join('')}<span class="now" style="--vc:${vc}" title="This step">${pl.hist.length + 1}</span></span><span class="${E('mr-dot hm-c ' + (WH_MASS_CM[pl.obs] || 'cm0'))}"><i></i>${E(pl.obs === 'fresh' ? 'Fresh' : WH_MASS_SAYS[pl.obs])}</span></div>`;
  }
  // ---- the setup (A–D): choices as segments, a ship a row, the plan before you start
  function segHtml(k, opts, cm){ const H = hmState(); return `<div class="dmg-seg" role="group">${opts.map(([v, t]) => `<button type="button" data-mr-set="${E(k + ':' + v)}" aria-pressed="${E(String(H[k] === v))}"${cm && cm[v] ? ` class="${E('hm-c ' + cm[v])}"` : ''}>${cm && cm[v] ? '<i></i>' : ''}${E(t)}</button>`).join('')}</div>`; }
  function setupHtml(){
    const H = hmState(), n = whFocus(), l = H.link, lt = l ? hmLinkType(l, n) : null, o = l ? (l.a === n ? l.b : l.a) : null, h = hmHole(H.ty);
    const mil = (v) => (v / 1e6).toFixed(1);
    const hole = h ? `<b>${E(h.code)}</b> → ${E(h.to)} · ${E(mil(h.M0))} million t (±10%) · up to ${E(hmT(h.J))} a jump` + (h.regen ? ' · <b class="it-warn">regains its mass: rolling it isn’t practical</b>' : '') : E(H.ty ? `“${H.ty}” isn’t a wormhole type the page knows.` : '');
    const ships = H.ships.map((r, i) => { const s = hmShipOf(r), lab = 'Ship ' + (i + 1);
      return `<div class="mr-ship" role="group" aria-label="${E(lab)}"><select data-hm-ship="${i}" aria-label="${E(lab)}">${hmFitOptsHtml(r)}<option value="hull"${r.fit ? '' : ' selected'}>Type a hull…</option></select>`
        + `<button type="button" class="dmg-chip" data-mr-fin="${i}" aria-pressed="${E(String(!!r.fin))}" title="Kept for the end, offered when it’s the safe choice">Finisher</button><button type="button" class="x-close" data-hm-rm="${i}" aria-label="${E('Remove ' + lab.toLowerCase())}" title="Remove">×</button>`
        + (r.fit ? '' : `<input type="text" data-hm-hull="${i}" value="${E(r.hull || '')}" placeholder="Hull, e.g. Megathron" aria-label="Hull" list="whMassHullDl" maxlength="40" spellcheck="false" style="grid-column:1/-1">`)
        + `<span class="m">${hmShipLineHtml(r, s, h)}</span>${hmAtHtml(r, i)}</div>`; }).join('');
    // the plan before you start: the same quick run the steps use
    let pre = ''; try{ const rs = hmRowShips(); if(h && !h.regen && rs.length && !H.prev){ const pv = hmPreview(hmNew(H, rs.map(x => x.s))), slow = pv.cap || pv.thi >= WH_MASS_SLOW_MS, k = pv.risky ? 'whhi' : slow ? 'whmid' : 'whlo';
      pre = `<div class="mr-pre"><span class="${E('it-gtag ' + k)}">${E(pv.risky ? 'May need a risky trip' : slow ? 'Safe · slow' : 'Safe')}</span><span>${E(L() === 'F' ? `About ${hmPvTxt(pv)} jump${pv.hi === 1 ? '' : 's'} · ${hmPvTimeTxt(pv)}` : `About ${hmPvTxt(pv)} steps · ${hmPvTimeTxt(pv)}`)}</span></div>`; } }catch(e){ }
    return hmHeadHtml() + hmErrHtml() + (hmRunsRead().length ? hmRunsHtml() : '') + `<div class="mr-set">`
      + `<div><span class="mr-lab">Hole</span><select data-hm="link" aria-label="Hole" style="width:100%">${hmLinksHtml(n)}</select></div>`
      + (!l || !lt.code ? hmTypeBoxHtml(n, l, lt, o) : '') + `<div class="mr-hole">${hole}</div>`
      + `<div><span class="mr-lab">Show Info says now</span>${segHtml('st', L() === 'F' ? [['critical', '< 10%'], ['reduced', '< 50%'], ['stable', '> 50%'], ['fresh', 'Fresh']] : [['fresh', 'Fresh'], ['stable', '> 50%'], ['reduced', '< 50%'], ['critical', '< 10%']], WH_MASS_CM)}</div>`
      + `<div class="mr-two"><div><span class="mr-lab">Goal</span>${segHtml('goal', [['roll', 'Roll it'], ['crit', 'Crit it']])}</div><div><span class="mr-lab">End up in</span>${segHtml('fin', [['this', n !== null ? whName(n) : 'here'], ['other', o !== null ? whName(o) : 'there']])}</div></div>`
      + `<div><span class="mr-lab">Ships</span><div style="display:flex; flex-direction:column; gap:10px">${ships}</div></div><datalist id="whMassHullDl">${hmHullDlHtml()}</datalist>`
      + pre + hmActsHtml(h) + '</div>';
  }
  const _panel = hmPanelHtml;
  window.hmPanelHtml = () => {
    const p = hmPop(); if(p){ p.classList.toggle('mr', L() !== 'today'); p.classList.toggle('mr-tall', L() === 'F' && !!hmState().pl); p.classList.toggle('mr-r5', L() === 'F'); }
    if(L() === 'today') return _panel();
    return hmState().pl ? runHtml() : setupHtml();
  };
  const _click = hmClick;
  window.hmClick = (b) => {
    const H = hmState(), d = b.dataset;
    if(d.mr === 'on') return true;   // the way in use: nothing to do
    if(d.mrX){ X[d.mrX] = !X[d.mrX]; hmPaint(); return true; }
    if(d.mrSet){ const [k, v] = d.mrSet.split(':'); if(k === 'st') H.prev = null; H[k] = v; hmPaint(); return true; }
    if(d.mrFin !== undefined){ const r = H.ships[Number(d.mrFin)]; if(r){ r.fin = !r.fin; hmSave(); } hmPaint(); return true; }
    if(d.mr === 'more'){
      const pl = H.pl, full = pl && pl.ships.filter(s => !s.lost && !s.pod).length >= WH_MASS_MAX, runs = hmRunsRead().length, act = (ds) => () => { const f = document.createElement('button'); Object.assign(f.dataset, ds); _click(f); };
      const items = [];
      if(pl && !pl.done && !full) items.push({label: '+ Finisher', title: 'Add a light ship that waits for the end', act: act({hm: 'af'})});
      if(pl && !pl.done && pl.ships.some(x => !x.lost)) items.push({label: 'Ship lost', title: 'A ship was lost: the steps carry on with the rest', act: act({hm: 'lf'})});
      items.push({label: 'Change ships or goal', act: act({hm: 'edit'})}, {label: 'Start over', act: act({hm: 'reset'})});
      if(runs) items.push({label: `Saved runs (${runs})`, act: () => { H.runsOpen = !H.runsOpen; hmPaint(); }});
      items.push({label: 'Delete this run', act: act({hm: 'delcur'})});
      const r = b.getBoundingClientRect(); ctxMenuOpen({name: 'This run', items, x: r.right - 200, y: r.bottom + 4, opener: b}); return true;
    }
    return _click(b);
  };
  // the shared menu lives in <body>: the Wormholes popover's outside-press rule would close the panel under it (found in the mockup: the build
  // adds `.ctx-menu` to that rule's exceptions); the mockup stops the press before it reaches the document
  window.addEventListener('pointerdown', (e) => { if(e.target.closest && e.target.closest('.ctx-menu')) e.stopPropagation(); }, true);
  // the setup's buttons inside .wh-pop go to whWire's click handler, which calls hmClick by name: covered by the wrapper above
})();
