// Mass "Done" + pinned runs mockup (plan: claude/roadmap/mass-done-plan.md). Layout "after" replaces five of the page's functions by name;
// layout "today" calls the page's own. Everything else (runs, replay, steps, the questions) is the page's.
// The owner (2026-12-06): "when you finish the current run it doesn't allow you to do a "save" on it and move to another hole", "Done",
// "back to empty"; "add the ability to pin runs so you can easily see the steps and results from that run. i often find myself going back
// to runs that had the fewest number of steps and repeating them." (2026-12-07): pinned group on top, "by connection type and then newest"
// (A to Z by code), every saved run unfolds, read the steps only, Pin on each row and on the end card.
(() => {
  const O = {hmEndHtml, hmRunsHtml, hmMoreOpen, hmClick, hmRunSave, hmLinksHtml, hmTypeBoxHtml, hmChange};
  const after = () => window.MD_LAYOUT !== 'today';
  const css = document.createElement('style');
  css.textContent = '.hm-runs button.wh-sect.hm-rx{font:12px/1.45 var(--sans); color:var(--text); text-align:left; flex:1 1 200px; min-width:0; justify-content:flex-start;}'
    + ' .hm-runs li > .hm-done, .hm-runs li > .hm-rres{flex-basis:100%;} .hm-runs .hm-rres{margin:0; font:12px var(--sans); color:var(--text);} .hm-runs li.wh-sub{display:block; border:0; background:none; padding:4px 0 0;} .hm-runs .hm-done li{display:list-item; border:0; background:none; padding:0;}';
  document.head.appendChild(css);
  const when = (r) => r.upd || r.made;
  // D5: the pinned ones by hole type A to Z, then newest; the rest newest first (as today)
  function mdSorted(){
    const runs = hmRunsRead();
    return {pin: runs.filter(r => r.pin).sort((a, b) => a.code.localeCompare(b.code) || when(b) - when(a)), rest: runs.filter(r => !r.pin).sort((a, b) => when(b) - when(a)), n: runs.length};
  }
  function mdPinBtnHtml(r){ return `<button type="button" data-hm-pin="${escapeHtml(r.id)}" aria-pressed="${escapeHtml(String(!!r.pin))}" aria-label="${escapeHtml((r.pin ? 'Unpin ' : 'Pin ') + hmRunLabel(r))}">${r.pin ? 'Unpin' : 'Pin'}</button>`; }
  // D6: any saved run unfolds to its result and steps, replayed from its log (hmRunPl), without opening it
  function mdRowStepsHtml(r, id){
    let pl; try{ pl = hmRunPl(r); }catch(e){ return `<p class="hm-rres" id="${escapeHtml(id)}">Its steps can't be shown.</p>`; }
    const res = pl.done ? hmDoneTxt(pl) : `Not finished: the hole ${pl.obs === 'fresh' || !WH_MASS_SAYS[pl.obs] ? 'was fresh' : 'says ' + WH_MASS_SAYS[pl.obs].toLowerCase()}.`;
    return `<p class="hm-rres" id="${escapeHtml(id)}">${escapeHtml(res)}</p>` + (pl.hist.length ? `<ol class="hm-done">${hmHistItemsHtml(pl)}</ol>` : '');
  }
  function mdRowHtml(r, cur){
    const H = hmState(), open = !!(H.rx && H.rx.has(r.id)), id = 'hmRx-' + r.id;
    return `<li class="${escapeHtml(r.id === cur ? 'cur' : '')}"><button type="button" class="it-whp-xb wh-sect hm-rx" data-hm-rx="${escapeHtml(r.id)}" aria-expanded="${escapeHtml(String(open))}" aria-controls="${escapeHtml(id)}">${IT_CHEV}<span>${escapeHtml(hmRunLabel(r))}</span></button>`
      + `<span class="wh-acts">${mdPinBtnHtml(r)}${hmRunOpenHtml(r, cur)}<button type="button" data-hm-del="${escapeHtml(r.id)}" aria-label="${escapeHtml('Delete ' + hmRunLabel(r))}">Delete</button></span>${hmRunAskHtml(r, cur)}`
      + (open ? mdRowStepsHtml(r, id) : '') + '</li>';
  }
  window.hmRunsHtml = function(){
    if(!after()) return O.hmRunsHtml();
    const H = hmState(), s = mdSorted(), cur = H.run && H.run.id, op = hmRunsOpen(); if(!s.n) return '';
    const grp = (t, list) => list.length ? `<li class="wh-sub">${escapeHtml(t)}</li>` + list.map(r => mdRowHtml(r, cur)).join('') : '';
    return `<button type="button" class="it-whp-xb" data-hm="runs" aria-expanded="${escapeHtml(String(op))}" aria-controls="whMassRuns">${IT_CHEV}${escapeHtml(`Saved runs (${s.n})`)}</button><ul class="hm-runs" id="whMassRuns"${escapeHtml(op ? '' : ' hidden')}>`
      + (s.pin.length ? grp(`Pinned (${s.pin.length})`, s.pin) + grp('Other runs', s.rest) : s.rest.map(r => mdRowHtml(r, cur)).join('')) + '</ul>';
  };
  // D1, D7: the end card: Done (the panel's one main action), Pin, Delete this run
  window.hmEndHtml = function(pl){
    if(!after()) return O.hmEndHtml(pl);
    const H = hmState(), html = O.hmEndHtml(pl), r = H.run && (hmRunsRead().find(x => x.id === H.run.id) || H.run);
    const acts = '<div class="wh-acts"><button type="button" class="mys-primary" data-hm="done" title="Close this run (it stays in Saved runs) and pick the next hole">Done</button>' + (r ? mdPinBtnHtml(r) : '') + '<button type="button" data-hm="delcur">Delete this run</button></div>';
    return html.replace('<div class="wh-acts"><button type="button" data-hm="delcur">Delete this run</button></div>', acts);
  };
  // D2: More… on a finished run says Done where it said Start over (one name, one action)
  window.hmMoreOpen = function(b){
    if(!after()) return O.hmMoreOpen(b);
    const H = hmState(), pl = H.pl; if(!pl) return;
    if(!pl.done) return O.hmMoreOpen(b);
    const runs = hmRunsRead().length, go = (ds) => () => { const f = document.createElement('button'); Object.assign(f.dataset, ds); hmClick(f); }, items = [];
    items.push({label: 'Change ships or goal', act: go({hm: 'edit'})}, {label: 'Done', title: 'Close this run (it stays in Saved runs) and pick the next hole', act: go({hm: 'done'})});
    if(runs) items.push({label: `Saved runs (${runs})`, act: () => { H.runsOpen = true; hmPaint(); }});
    items.push({label: 'Delete this run', act: go({hm: 'delcur'})});
    const r = b.getBoundingClientRect(); ctxMenuOpen({name: 'This run', items, x: r.right - 200, y: r.bottom + 4, opener: b});
  };
  // D3: a pin set in Saved runs (or another tab) is kept when the open run saves; the stored copy is where a pin lives
  window.hmRunSave = function(){
    if(!after()) return O.hmRunSave();
    const H = hmState(), r = H.run; if(!r) return;
    r.upd = Date.now(); r.done = H.pl ? H.pl.done || '' : ''; r.obs = H.pl ? H.pl.obs : r.st0; r.n = H.pl ? H.pl.hist.length : 0;
    const list = hmRunsRead(), old = list.find(x => x.id === r.id); if(old && old.pin) r.pin = true; else delete r.pin;
    hmRunsWrite(list.filter(x => x.id !== r.id).concat([r]));
  };
  function mdPin(id){
    const H = hmState(), runs = hmRunsRead(), r = runs.find(x => x.id === id); if(!r) return;
    if(r.pin) delete r.pin; else r.pin = true;
    hmRunsWrite(runs); if(H.run && H.run.id === id){ if(r.pin) H.run.pin = true; else delete H.run.pin; }
  }
  function mdDone(){   // D1, D4: the finished run closes (hmReset keeps it saved), the Hole picker goes back to empty, the ships stay
    const H = hmState(); if(!H.pl || !H.pl.done) return;
    hmReset(); H.link = null; hmFromLink(whFocus()); H.pick = true; H.runsOpen = false; H.rx = null;   // Saved runs folded so the Hole picker is in view (a question for the owner)
  }

  // D4 (the owner: "back to empty"): after Done the Hole picker says "Pick a hole" (no hole, no Type box, Show the steps off) until one is picked
  const picking = () => { const H = hmState(); return after() && H.pick && !H.link; };
  window.hmLinksHtml = function(n){ const html = O.hmLinksHtml(n); return picking() ? '<option value="-" selected disabled>Pick a hole</option>' + html.replace('<option value="" selected>', '<option value="">') : html; };
  window.hmTypeBoxHtml = function(...a){ return picking() ? '' : O.hmTypeBoxHtml(...a); };
  window.hmChange = function(t){ if(t && t.dataset && t.dataset.hm === 'link') hmState().pick = false; return O.hmChange(t); };
  window.hmClick = function(b){
    if(!after()) return O.hmClick(b);
    const H = hmState(), d = b.dataset; let foc = null;
    if(d.hm === 'done'){ mdDone(); foc = '[data-hm="link"]'; }
    else if(d.hmPin){ mdPin(d.hmPin); foc = `[data-hm-pin="${CSS.escape(d.hmPin)}"]`; }
    else if(d.hmRx){ const s = H.rx || (H.rx = new Set()); if(s.has(d.hmRx)) s.delete(d.hmRx); else s.add(d.hmRx); foc = `[data-hm-rx="${CSS.escape(d.hmRx)}"]`; }
    else return O.hmClick(b);
    hmPaint(); const p = hmPop(), e = p && foc ? p.querySelector(foc) || p.querySelector(`[data-hm-pin="${CSS.escape(d.hmPin || '')}"]`) : null;
    if(e) e.focus({preventScroll: true});
    return true;
  };
})();
