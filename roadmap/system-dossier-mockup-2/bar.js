// The mockup bar and where "you" are (the home hole).
(() => {
  const MK = window.__MK, wait = (ms) => new Promise(r => setTimeout(r, ms));
  const meAt = (id) => { whState(); whS.last = id; sdPaint(); };
  window.__mkShow = async (what) => {
    whMenuClose(false);
    if(what === 'start'){ const g = GD_TABS.dscan.gd; g.gen++; g.g = g.d = g.st = g.facts = null; GD_TABS.dscan.render(); document.getElementById('sdIn').value = ''; document.getElementById('localInput').value = ''; sd.id = 0; sd.now = true; sd.hist = true; switchTab('dscan'); sdPaint(); }
    if(what === 'open'){ switchTab('dscan'); await sdOpen(MK.target); }
    if(what === 'battle' || what === 'hub'){ switchTab('dscan'); await sdOpen(what === 'hub' ? MK.exit : MK.side); }
    if(what === 'map'){ switchTab('wh'); await wait(400); whCenter(MK.target); whDraw(); const M = whS.M, p = M.P.get(MK.target), c = M.cam; whMenuOpen(MK.target, Math.round((p.x + 60 - c.x) * c.s), Math.round((p.y + 30 - c.y) * c.s)); }
    if(what === 'paste'){ switchTab('dscan'); if(!sd.id) await sdOpen(MK.target); document.getElementById('localInput').value = Object.values(MK.pilots).filter(p => /Deep$/.test(p[0])).map(p => p[0]).join('\n'); document.getElementById('analyzeBtn').click(); }
    if(what === 'corp'){ await gdOpen({kind: 'corporation', id: 98310001, name: 'Mockup Deepwater'}, null); }
    if(what === 'intel'){ if(!window.__sf){ window.__sf = sysFind; sysFind = (t, c) => { const e = Object.entries(IT_EXAMPLE.sys).find(([, n]) => n.toLowerCase() === String(t).toLowerCase()); return e ? Number(e[0]) : window.__sf(t, c); }; }   // the mockup has no name list
      switchTab('intel'); await itLoadNames().catch(() => 0); await wait(500); const b = document.querySelector('#intelPanel .itx-body'); if(b){ b.removeAttribute('inert'); const s = b.querySelector('.itx-feed [data-it-fsys]') || b.querySelector('[data-it-fsys]'); s.scrollIntoView({block: 'center'}); await wait(150); const r = s.getBoundingClientRect(); s.dispatchEvent(new MouseEvent('contextmenu', {bubbles: true, cancelable: true, clientX: r.left + 20, clientY: r.bottom - 2})); } }
    if(what === 'group'){ gdOpen({kind: 'alliance', id: 99330001, name: 'Mockup Raiders'}, null); }
  };
  const boot = () => {
    const _in = whInJ; whInJ = () => true; void _in; meAt(MK.home);
    document.body.insertAdjacentHTML('beforeend', '<div id="mkBar" style="position:fixed;left:8px;bottom:8px;z-index:9999;max-width:calc(100vw - 16px);display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:6px 8px;background:var(--panel-2);border:1px dashed var(--amber);border-radius:6px;font-size:12px"><b style="color:var(--amber)">MOCKUP</b> Show: <button type="button" data-mk-s="start">1 Nothing open</button><button type="button" data-mk-s="map">2 Map menu</button><button type="button" data-mk-s="open">3 System open</button><button type="button" data-mk-s="paste">4 Local pasted</button><button type="button" data-mk-s="group">5 Group Analyzer</button><button type="button" data-mk-s="corp">6 A corporation</button><button type="button" data-mk-s="battle">7 Huge battle</button><button type="button" data-mk-s="hub">8 Busy k-space system</button><button type="button" data-mk-s="intel">9 Intel right-click</button><button type="button" id="mkHide" aria-label="Hide this bar">–</button></div>');
    document.addEventListener('click', (ev) => { const s = ev.target.closest && ev.target.closest('[data-mk-s]'); if(s) window.__mkShow(s.dataset.mkS); if(ev.target.id === 'mkHide') document.getElementById('mkBar').remove(); });
    window.__mkShow('open');
  };
  if(document.readyState === 'complete') setTimeout(boot, 300); else addEventListener('load', () => setTimeout(boot, 300));
})();
