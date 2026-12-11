// Saved runs redesign mockup, layout "After", round 3. The owner, 2026-12-10: "lose the big amber buttons and get some smaller icons in the top
// right", "# of steps can be shifted to the next line down", "try and use the same styling we did for the signatures section of the system panel".
// So Saved runs is a list like Signatures (whListHtml): a bar "Selected: N of M" with small icon buttons at its right (Open, Pin/Unpin, Delete:
// button.wh-lib, WH_LI's drawing style, off until something is selected, Delete red and asking first), rows in .wh-lr's look (panel-2, cyan tint
// on hover, cyan tint + edge when selected), a click selects (whLPick's rule: a click selects that run alone, Ctrl/Shift/touch adds), the
// chevron unfolds the run's result and steps. Replaces hmRunGroupsHtml and hmRunRowHtml by name; layout "Today" calls the page's own.
(() => {
  function tabsOn(){ return window.MD_LAYOUT === 'tabs'; }
  const _groups = window.hmRunGroupsHtml, _row = window.hmRunRowHtml, after = () => window.MD_LAYOUT !== 'today';
  const SV = (d) => `<svg viewBox="0 0 12 12" width="12" height="12" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
  const IC = {open: SV('<path d="M7 1.6h3.4V5M10.4 1.6 5.8 6.2M9 7.2v2.4a.8.8 0 0 1-.8.8H2.4a.8.8 0 0 1-.8-.8V3.8a.8.8 0 0 1 .8-.8h2.4"/>'),   // new
    pin: SV('<path d="M4.3 1.6h3.4l-.5 3.3 2 2H2.8l2-2z"/><path d="M6 6.9v3.5"/>'), del: WH_LI.del};   // pin new; del is the Signatures list's own
  const DONE = {rolled: ['rolled', 'cm0'], crit: ['crit', 'cm0'], stranded: ['closed, ships stuck', 'cm2'], closed: ['closed, not crit', 'cm2']};
  function res(r){
    if(r.done) return DONE[r.done] || ['done', 'cm0'];
    if(r.obs === 'fresh' || !WH_MASS_SAYS[r.obs]) return ['fresh', 'cmx'];
    return ['says ' + WH_MASS_SAYS[r.obs].toLowerCase(), WH_MASS_CM[r.obs]];
  }
  const where = () => (window.whS && whS.sel) || null;   // the system the panel is about
  const sel = () => { const H = hmState(); if(!H.srSel) H.srSel = new Set(); const ids = new Set(hmRunsRead().map(r => r.id)); for(const k of [...H.srSel]) if(!ids.has(k)) H.srSel.delete(k); return H.srSel; };
  function bar(runs, cur){
    const H = hmState(), S = sel(), k = S.size, picked = runs.filter(r => S.has(r.id)), allPin = k > 0 && picked.every(r => r.pin), all = k > 0 && k === runs.length;
    const one = k === 1 && !(picked[0].id === cur && H.pl);
    const b = (a, t, on, x = '') => `<button type="button" class="wh-lib${x}" data-sr-a="${a}"${on ? '' : ' disabled'} title="${escapeHtml(t)}" aria-label="${escapeHtml(t)}">${IC[a]}</button>`;
    const pinT = allPin ? (k === 1 ? 'Unpin it' : 'Unpin the selected runs') : (k === 1 ? 'Pin it to the top' : 'Pin the selected runs to the top');
    return `<li class="rv-bar"><div class="wh-lb"><input type="checkbox" data-sr-all aria-label="Select all saved runs"${all ? ' checked' : ''}><span class="wh-ln">Selected: <b>${Number(k)}</b> of ${Number(runs.length)}</span>`
      + b('open', 'Open this run', one) + b('pin', pinT, k > 0, allPin ? ' on' : '') + b('del', k === 1 ? 'Delete this run' : 'Delete the selected runs', k > 0, ' dl')
      + (H.srAsk && k ? whAskHtml(`Delete ${k} saved run${k === 1 ? '' : 's'}? ${k === 1 ? 'Its' : 'Their'} steps are forgotten.`, [['sr-del', 'Delete'], ['sr-no', 'Cancel']]) : '') + '</div></li>';
  }
  function row(r, cur){
    const H = hmState(), op = !!(H.rx && H.rx.has(r.id)), id = 'hmRx-' + r.id, [rw, rc] = res(r), n = r.n || 0, on = sel().has(r.id);
    const home = r.here && r.here.id !== where() ? `<span class="rv-home">${escapeHtml(r.here.name)} ↔</span> ` : '';
    return `<li class="${escapeHtml('rv-r' + (op ? ' rv-op' : ''))}"><div class="wh-lr rv-lr${r.id === cur ? ' cur' : ''}" role="row" tabindex="0" aria-selected="${on}" data-sr-row="${escapeHtml(r.id)}" title="${escapeHtml(hmRunLabel(r))}">`
      + `<button type="button" class="rv-x hm-rx" data-hm-rx="${escapeHtml(r.id)}" aria-expanded="${escapeHtml(String(op))}" aria-controls="${escapeHtml(id)}" aria-label="${escapeHtml((op ? 'Fold ' : 'Show the steps of ') + r.code + ' to ' + r.there.name)}">${IT_CHEV}</button>`
      + `<span class="rv-tx"><span class="rv-l1"><span class="it-gtag rv-code">${escapeHtml(r.code)}</span><span class="rv-to">${home}${escapeHtml(r.there.name)}</span>${r.pin ? `<span class="rv-pm" title="Pinned">${IC.pin}</span>` : ''}</span>`
      + `<span class="rv-l2">${escapeHtml(r.goal === 'roll' ? 'Roll' : 'Crit')} · <span class="${escapeHtml('hm-c ' + rc)}">${escapeHtml(rw)}</span> · ${escapeHtml(n + ' step' + (n === 1 ? '' : 's'))} · ${escapeHtml(hmRunWhen(r.upd || r.made))}${r.id === cur && H.pl ? ' · <span class="rv-open">open</span>' : ''}</span></span></div>`
      + (op ? hmRunRxHtml(r, id) : '') + '</li>';
  }
  // round 4 (the owner, of the "Saved runs (5)" button: "what can we do to improve this?"): the Signatures section's own heading (whSecHeadHtml's
  // markup and classes: .wh-sec, .wh-sech, the chevron toggle as a bold heading, a dim note), with the page's data-hm="runs" toggle
  const _runs = window.hmRunsHtml;
  function runsHtml(){
    const H = hmState(), runs = hmRunsRead(), cur = H.run && H.run.id, op = hmRunsOpen(); if(!runs.length) return '';
    const pins = runs.filter(r => r.pin).length, note = `${runs.length}` + (pins ? ` · ${pins} pinned` : '') + ` · newest ${hmRunWhen(Math.max(...runs.map(r => r.upd || r.made)))}`;
    return `<div class="wh-sec rv-sec"><div class="wh-sech"><button type="button" class="it-whp-xb wh-sect" data-hm="runs" aria-expanded="${escapeHtml(String(op))}" aria-controls="whMassRuns">${IT_CHEV}<span>Saved runs</span></button>`
      + `<span class="wh-note wh-secn" title="${escapeHtml(note)}">${escapeHtml(note)}</span></div>`
      + `<ul class="hm-runs" id="whMassRuns"${op ? '' : ' hidden'}>${hmRunGroupsHtml(runs, cur)}</ul></div>`;
  }
  window.hmRunsHtml = () => after() ? runsHtml() : _runs();
  // round 5 (the owner: "what if we treated the panel like two tabs? new run vs saved runs?"), layout "Tabs": under the heading, the page's
  // underline tabs (.subtabs-list / .subtab-btn, the Fit Analyzer's losses tabs): "New run" ("This run" while one is open) | "Saved runs N".
  // The first shows today's setup or the run; the second only the list. Open a run → back to the first tab with it.
  const _panel = window.hmPanelHtml;
  function tabsHtml(){
    const H = hmState(), runs = hmRunsRead(), t = H.rvTab === 'saved' ? 'saved' : 'run';
    const b = (k, lab, extra = '') => `<button type="button" class="subtab-btn${t === k ? ' active' : ''}" role="tab" aria-selected="${t === k}" data-rv-tab="${k}"${t === k ? '' : ' tabindex="-1"'}>${escapeHtml(lab)}${extra}</button>`;
    return `<div class="subtabs-list rv-tabs" role="tablist" aria-label="Crit or roll a hole">${b('run', H.pl ? 'This run' : 'New run')}${b('saved', 'Saved runs', runs.length ? ` <span class="rv-cnt">${Number(runs.length)}</span>` : '')}</div>`;
  }
  function savedHtml(){
    const H = hmState(), runs = hmRunsRead(), cur = H.run && H.run.id;
    if(!runs.length) return '<div class="wh-note">No saved runs yet. A run is kept here from its first step.</div>';
    return `<ul class="hm-runs rv-list" id="whMassRuns">${hmRunGroupsHtml(runs, cur)}</ul>`;
  }
  window.hmPanelHtml = () => {
    if(!tabsOn()) return _panel();
    const H = hmState(); if(H.runsOpen === true){ H.rvTab = 'saved'; H.runsOpen = false; }   // More… › Saved runs opens the tab
    const keep = window.hmRunsHtml, head = hmHeadHtml(); window.hmRunsHtml = () => '';
    let body; try{ body = _panel(); } finally { window.hmRunsHtml = keep; }
    if(body.startsWith(head)) body = body.slice(head.length);
    return head + tabsHtml() + (H.rvTab === 'saved' ? savedHtml() : body + (H.pl && !H.pl.done ? botHtml() : ''));
  };
  // round 6 (the owner, of a finished run's view: "undo can be a small icon similar to what we just did on the saved runs. same with add finisher,
  // delete run, done, unpin, etc."): in the Tabs layout the run's pinned line carries every run action as a small icon button (button.wh-lib,
  // as Saved runs' bar), More… goes (its items are the icons; Saved runs is the tab), and the finished run's end card loses its button row.
  // Each icon is the page's own action (data-hm="undo|af|lf|edit|reset|done|delcur", data-hm-pin), so hmClick does the work.
  const IC2 = {undo: SV('<path d="M4.4 2.4 2 4.8l2.4 2.4"/><path d="M2.2 4.8h5a2.8 2.8 0 0 1 0 5.6H5.6"/>'),
    fin: SV('<path d="M6 2.2v7.6M2.2 6h7.6"/>'),
    lost: SV('<path d="M1.6 6 4.4 3.4h4.2L10.4 6 8.6 8.6H4.4z"/><path d="M2 10.4 10 1.6"/>'),
    edit: WH_LI.edit,
    reset: SV('<path d="M2.4 6a3.6 3.6 0 1 0 1.1-2.6"/><path d="M2.2 1.8v2.4h2.4"/>'),
    done: SV('<path d="M2.2 6.4 4.8 9l5-5.8"/>'),
    redo: SV('<path d="M7.6 2.4 10 4.8 7.6 7.2"/><path d="M9.8 4.8h-5a2.8 2.8 0 0 0 0 5.6h1.6"/>')};
  // round 7 (the owner: "just noticed that clicking "undo" cannot be undone."): Redo beside Undo. Each Undo keeps a copy of the run's log and
  // ship rows from just before it; Redo puts the newest copy back. The copies live in memory only and are dropped by any new change (the log
  // no longer ends as the Undo left it), by opening another run or by leaving the run.
  const _undo = window.hmUndo;
  function redoOk(){ const H = hmState(), r = H.run, top = H.redo && H.redo[H.redo.length - 1]; if(!r || !top || top.id !== r.id || r.log.length !== top.len || r.log[r.log.length - 1] !== top.last){ H.redo = []; return false; } return true; }
  window.hmUndo = () => {
    const H = hmState(), r = H.run; if(!r || !r.log.length) return _undo();
    if(!redoOk()) H.redo = []; const snap = {id: r.id, log: JSON.parse(JSON.stringify(r.log)), rows: JSON.parse(JSON.stringify(r.rows || []))};
    _undo(); snap.len = r.log.length; snap.last = r.log[r.log.length - 1]; H.redo.push(snap);
  };
  function hmRedo(){
    const H = hmState(), r = H.run; if(!redoOk()) return; const s = H.redo.pop(), len0 = r.log.length;
    r.log = s.log; r.rows = s.rows; H.ships = r.rows.map(x => ({...x})); hmSave();
    H.pl = hmRunPl(r); H.ask = null; H.rs = false; H.fast = false; H.addF = null; H.lostF = null; H.pv = H.pl.done ? null : hmPreview(H.pl);
    if(hmLinkLive()){ const said = r.log.filter(x => x.t === 's'); const v = said.length ? said[said.length - 1].a : r.mass0 || ''; if((H.link.mass || '') !== v) hmLinkMass(v); }
    hmRunSave(); const nx = H.redo[H.redo.length - 1]; if(nx){ nx.len = r.log.length; nx.last = r.log[r.log.length - 1]; }   // the restored log is a fresh copy: the next copy down matches it
  }
  const _sum = window.hmSumHtml, _end = window.hmEndHtml;
  function ib(t, ic, ds, on = true, x = ''){ return `<button type="button" class="wh-lib${x}" ${ds}${on ? '' : ' disabled'} title="${escapeHtml(t)}" aria-label="${escapeHtml(t)}">${ic}</button>`; }
  function sumHtml(pl){
    const H = hmState(), n = H.run ? H.run.log.length : 0, r = H.run && (hmRunsRead().find(x => x.id === H.run.id) || H.run);
    const full = pl.ships.filter(s => !s.lost && !s.pod).length >= WH_MASS_MAX, live = !pl.done;
    const icons = ib('Undo the last change', IC2.undo, 'data-hm="undo"', !!n) + ib('Redo: put back what Undo took', IC2.redo, 'data-rv-redo', redoOk())
      + (live ? ib('+ Finisher: a light ship that waits for the end', IC2.fin, 'data-hm="af"', !full, H.addF ? ' on' : '') + ib('Ship lost', IC2.lost, 'data-hm="lf"', pl.ships.some(x => !x.lost), H.lostF ? ' on' : '') : '')
      + ib('Change ships or goal', IC2.edit, 'data-hm="edit"')
      + (live ? ib('Start over', IC2.reset, 'data-hm="reset"', !!pl.hist.length) : '')
      + (r && !pl.done ? ib(r.pin ? 'Unpin this run' : 'Pin this run to the top of Saved runs', IC.pin, `data-hm-pin="${escapeHtml(r.id)}" aria-pressed="${!!r.pin}"`, true, r.pin ? ' on' : '') : '')
      ;   // round 6b (the owner: "at the bottom we can keep the "done" and "delete" buttons for an incomplete run."): Done and Delete stay buttons at the bottom
    const html = _sum(pl), a = html.indexOf('<span class="hm-sb">'), b = html.indexOf('</span>', html.indexOf('data-hm="more"'));
    return a < 0 || b < 0 ? html : html.slice(0, a) + `<span class="hm-sb rv-sb" role="toolbar" aria-label="This run">${icons}</span>` + html.slice(b + 7);
  }
  // round 6c (the owner: "for completed runs, have the pin be a pin logo top right that is either active or inactive"): on the end card's top
  // line, right of the step count, a borderless pin (dim off, cyan and filled on), the page's own data-hm-pin
  function endPinHtml(){
    const H = hmState(), r = H.run && (hmRunsRead().find(x => x.id === H.run.id) || H.run); if(!r) return '';
    const t = r.pin ? 'Pinned: press to unpin' : 'Pin this run to the top of Saved runs';
    return `<button type="button" class="rv-epin${r.pin ? ' on' : ''}" data-hm-pin="${escapeHtml(r.id)}" aria-pressed="${!!r.pin}" title="${escapeHtml(t)}" aria-label="${escapeHtml(t)}">${IC.pin}</button>`;
  }
  function endHtml(pl){ return endHtmlA(pl).replace(/(<div class="hm-top">[\s\S]*?)(<\/div>)/, (m, a, b) => a + endPinHtml() + b); }
  function endHtmlA(pl){ return _end(pl).replace(/(<div class="wh-acts"><button type="button" class="mys-primary" data-hm="done"[^>]*>Done<\/button>)<button type="button" data-hm-pin[^>]*>[^<]*<\/button>/, '$1'); }
  // a run under way gets the same row under its steps: Done closes it (it stays in Saved runs; Open carries it on), Delete asks as today (082)
  const RV_DONE_TIP = 'Close this run (it stays in Saved runs; open it there to carry on) and pick the next hole';
  const botHtml = () => `<div class="wh-acts rv-bot"><button type="button" class="mys-primary" data-rv-done title="${escapeHtml(RV_DONE_TIP)}">Done</button><button type="button" data-hm="delcur">Delete this run</button></div>`;
  window.hmSumHtml = (pl) => tabsOn() ? sumHtml(pl) : _sum(pl);
  window.hmEndHtml = (pl) => tabsOn() ? endHtml(pl) : _end(pl);
  document.addEventListener('click', (ev) => {
    const t = tabsOn() && ev.target.closest('[data-rv-tab]'); if(!t) return;
    ev.stopPropagation(); const H = hmState(); H.rvTab = t.dataset.rvTab; H.srAsk = false; hmPaint();
    const f = document.querySelector(`[data-rv-tab="${t.dataset.rvTab}"]`); if(f) f.focus({preventScroll: true});
  }, true);
  document.addEventListener('click', (ev) => {   // a group's heading folds it
    const g = tabsOn() && ev.target.closest('[data-rv-grp]'); if(!g) return; ev.stopPropagation(); const H = hmState(); if(!H.rvFold) H.rvFold = new Set();
    const k = g.dataset.rvGrp; if(H.rvFold.has(k)) H.rvFold.delete(k); else H.rvFold.add(k); hmPaint(); const f = document.querySelector(`[data-rv-grp="${k}"]`); if(f) f.focus({preventScroll: true});
  }, true);
  document.addEventListener('click', (ev) => {   // Redo
    const d = tabsOn() && ev.target.closest('[data-rv-redo]'); if(!d) return; ev.stopPropagation(); hmRedo(); hmPaint();
    const f = document.querySelector('[data-rv-redo]:not(:disabled)') || document.querySelector('[data-hm="undo"]'); if(f) f.focus({preventScroll: true});
  }, true);
  document.addEventListener('click', (ev) => {   // Done on a run under way: close it without erasing it
    const d = tabsOn() && ev.target.closest('[data-rv-done]'); if(!d) return; ev.stopPropagation(); const H = hmState();
    Object.assign(H, {run: null, pl: null, prev: null, addF: null, lostF: null, rs: false, delAsk: null, rx: null, link: null, rvTab: 'run'}); hmFromLink(whFocus()); H.pick = true; hmPaint();
  }, true);
  document.addEventListener('keydown', (ev) => {   // arrow keys between the two tabs (the profile's tablist does the same)
    const t = tabsOn() && ev.target.closest && ev.target.closest('[data-rv-tab]'); if(!t || (ev.key !== 'ArrowLeft' && ev.key !== 'ArrowRight')) return;
    ev.preventDefault(); const H = hmState(); H.rvTab = H.rvTab === 'saved' ? 'run' : 'saved'; hmPaint(); const f = document.querySelector(`[data-rv-tab="${H.rvTab}"]`); if(f) f.focus();
  }, true);
  // round 5b (the owner: "then you could have both pinned and saved runs already open (but collapsible)"): in the Tabs layout the two groups
  // are sections with the Signatures heading (chevron toggle, a dim note), both open at first; folding one is kept while the page is open
  function grpHtml(k, title, list, cur){
    const H = hmState(); if(!H.rvFold) H.rvFold = new Set(); const op = !H.rvFold.has(k);
    const note = list.length ? `${list.length} · newest ${hmRunWhen(Math.max(...list.map(r => r.upd || r.made)))}` : 'none';
    return `<li class="rv-grp"><div class="wh-sech"><button type="button" class="it-whp-xb wh-sect" data-rv-grp="${k}" aria-expanded="${op}" aria-controls="rvG-${k}">${IT_CHEV}<span>${escapeHtml(title)}</span></button><span class="wh-note wh-secn">${escapeHtml(note)}</span></div></li>`
      + (op ? (list.length ? list.map(r => hmRunRowHtml(r, cur)).join('') : `<li class="rv-none wh-note" id="rvG-${k}">${k === 'pin' ? 'Pin a run to keep it here, at the top.' : 'Every run you start is kept here.'}</li>`) : '');
  }
  function groupsTabs(runs, cur){
    const when = (r) => r.upd || r.made, pin = runs.filter(r => r.pin).sort((a, b) => a.code.localeCompare(b.code) || when(b) - when(a)), rest = runs.filter(r => !r.pin).sort((a, b) => when(b) - when(a));
    return grpHtml('pin', 'Pinned', pin, cur) + grpHtml('rest', 'Other runs', rest, cur);
  }
  window.hmRunGroupsHtml = (runs, cur) => !after() ? _groups(runs, cur) : bar(runs, cur) + (tabsOn() ? groupsTabs(runs, cur) : _groups(runs, cur));
  window.hmRunRowHtml = (r, cur) => after() ? row(r, cur) : _row(r, cur);
  // clicks: a row selects (whLPick's rule), the bar's icons act on the selection; the chevron is the page's own data-hm-rx
  const go = (ds) => { const f = document.createElement('button'); Object.assign(f.dataset, ds); hmClick(f); };
  document.addEventListener('click', (ev) => {
    if(!after()) return; const H = hmState();
    const a = ev.target.closest('[data-sr-a], [data-wh-ask="sr-del"], [data-wh-ask="sr-no"], [data-sr-all]');
    if(a){
      ev.stopPropagation(); const S = sel(), ids = [...S], runs = hmRunsRead();
      if(a.matches('[data-sr-all]')){ H.srSel = new Set(a.checked ? runs.map(r => r.id) : []); H.srAsk = false; }
      else if(a.dataset.srA === 'open'){ if(ids.length === 1){ H.rvTab = 'run'; go({hmOpen: ids[0]}); } S.clear(); }
      else if(a.dataset.srA === 'pin'){ const allPin = ids.every(id => (runs.find(r => r.id === id) || {}).pin); for(const id of ids){ const r = runs.find(x => x.id === id); if(r && !!r.pin === allPin) hmRunPin(id); } }
      else if(a.dataset.srA === 'del') H.srAsk = !H.srAsk;
      else if(a.dataset.whAsk === 'sr-del'){ for(const id of ids) hmRunDel(id); S.clear(); H.srAsk = false; }
      else if(a.dataset.whAsk === 'sr-no') H.srAsk = false;
      hmPaint(); return;
    }
    const r = ev.target.closest('[data-sr-row]'); if(!r || ev.target.closest('button')) return;
    ev.stopPropagation(); const S = sel(), key = r.dataset.srRow, add = ev.ctrlKey || ev.metaKey || ev.shiftKey || ev.pointerType === 'touch' || ev.pointerType === 'pen';
    if(add){ if(S.has(key)) S.delete(key); else S.add(key); } else { const only = S.size === 1 && S.has(key); S.clear(); if(!only) S.add(key); }
    H.srAsk = false; hmPaint();
    const f = document.querySelector(`[data-sr-row="${CSS.escape(key)}"]`); if(f) f.focus({preventScroll: true});
  }, true);
  document.addEventListener('keydown', (ev) => {
    if(!after() || (ev.key !== ' ' && ev.key !== 'Enter')) return; const r = ev.target.closest && ev.target.closest('[data-sr-row]'); if(!r || ev.target !== r) return;
    ev.preventDefault(); ev.stopPropagation(); const S = sel(), key = r.dataset.srRow; if(S.has(key)) S.delete(key); else S.add(key); hmPaint();
    const f = document.querySelector(`[data-sr-row="${CSS.escape(key)}"]`); if(f) f.focus({preventScroll: true});
  }, true);
  const css = document.createElement('style');
  css.textContent = `
  .hm-runs li.rv-r, .hm-runs li.rv-bar{display:flex; flex-direction:column; align-items:stretch; gap:0; padding:0; border:0; background:none; flex:none; overflow:visible;}
  .hm-runs li.rv-bar{position:sticky; top:-10px; z-index:1; background:var(--panel); padding:2px 0;}
  .rv-bar .wh-lb input{margin:0 6px 0 6px;} .rv-bar .wh-lb .wh-ask{flex-basis:100%;}
  button.wh-lib.on{color:var(--cyan); border-color:var(--accent-edge);}
  .hm-runs .wh-lr.rv-lr{display:flex; align-items:center; gap:6px; padding:4px 8px 4px 2px;} .hm-runs .wh-lr.rv-lr.cur{box-shadow:inset 0 0 0 1px var(--accent-edge);}
  .hm-runs .wh-lr.rv-lr[aria-selected="true"]{box-shadow:inset 2px 0 0 var(--cyan);}
  .hm-runs button.rv-x{flex:none; width:24px; min-height:28px; padding:0; border:0; background:transparent; color:var(--text-dim); display:grid; place-items:center;} .hm-runs button.rv-x:hover{color:var(--heading); background:transparent;}
  .hm-runs button.rv-x[aria-expanded="true"] svg{transform:rotate(180deg);}
  .rv-tx{display:flex; flex-direction:column; gap:1px; flex:1 1 auto; min-width:0;}
  .rv-l1{display:flex; align-items:center; gap:8px; min-width:0;} .rv-l1 .rv-code{margin:0; background:var(--tag-fill); color:var(--heading);}
  .rv-to{flex:1 1 auto; min-width:0; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; font:600 13px var(--sans); color:var(--heading);} .rv-home{font-weight:400; color:var(--text-dim);}
  .rv-pm{flex:none; display:grid; color:var(--cyan);}
  .rv-l2{font:12px var(--sans); color:var(--text-dim);} .rv-l2 .hm-c{color:var(--lc);} .rv-open{color:var(--cyan);}
  .hm-runs li.rv-r > .hm-rres, .hm-runs li.rv-r > .hm-done{margin:0 8px 0 32px;} .hm-runs li.rv-r > .hm-rres{margin-top:4px;} .hm-runs li.rv-op{margin-bottom:6px;}
  .rv-sec{border-top:0; padding-top:0;}
  .hm-end .hm-top{align-items:center; justify-content:flex-start;} .hm-end .hm-top > span:nth-child(2){margin-left:auto;} button.rv-epin{display:grid; place-items:center; width:28px; height:28px; min-height:0; padding:0; margin:-4px -4px -4px 4px; border:0; background:transparent; color:var(--text-dim);} button.rv-epin:hover{background:var(--tag-fill-hover); color:var(--heading);} button.rv-epin svg{width:15px; height:15px;} button.rv-epin.on{color:var(--cyan);} button.rv-epin.on svg path:first-child{fill:currentColor;}
  @media (max-width:640px){ .hm-pop button.rv-epin{width:44px; height:44px; margin:-10px -8px -10px 0;} }
  .rv-sb{gap:4px !important;} .rv-bot{margin-top:4px;} .rv-sb button.wh-lib.on{color:var(--cyan); border-color:var(--accent-edge);} .rv-sb button.wh-lib.rv-done{background:var(--amber); border-color:var(--amber); color:#14100a;}
  .hm-runs li.rv-grp{list-style:none; display:block; border:0; background:none; padding:6px 0 0;} .hm-runs li.rv-none{display:block; border:0; background:none; padding:0 0 0 22px;}
  .rv-tabs{border-bottom:1px solid var(--line); margin:-2px 0 2px;} .rv-tabs .subtab-btn{margin-right:18px; margin-bottom:-1px; font-size:13px;} .rv-cnt{margin-left:4px; padding:0 6px; border-radius:3px; background:var(--tag-fill); color:var(--text); font:600 11px/16px var(--sans);}
  .rv-tabs .subtab-btn.active .rv-cnt{color:var(--amber);} .hm-runs.rv-list .rv-bar{top:-10px;}
  @media (max-width:640px){ .hm-pop .rv-tabs .subtab-btn{min-height:44px;} .hm-pop .hm-runs .wh-lr.rv-lr{min-height:52px;} .hm-pop .hm-runs button.rv-x{width:36px; min-height:44px;} .hm-pop .rv-bar .wh-lb input{width:20px; height:20px;} }`;
  document.head.appendChild(css);
})();
