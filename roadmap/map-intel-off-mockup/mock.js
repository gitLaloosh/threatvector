// MOCKUP data and switches for the galaxy map with Intel off (made-up characters; your system and theirs are stand-ins, nothing is read
// from EVE except the system names, which the page asks ESI for once, as Intel does). Runs after the page's own script.
(() => {
  const HOME = 30004735;   // T5ZI-S
  const TRK = [{id: 2119000002, name: 'Korvin Ash', sys: 30004732}, {id: 2119000003, name: 'Tessaly Rook', sys: 30004025}];   // FM-JK5, 8-YNBE
  // only if ESI can't be reached (the names of the systems this mockup uses, so its own pictures have them)
  const NAMES = {30004025: '8-YNBE', 30004028: 'E-VKJV', 30004714: 'QX-LIJ', 30004716: '4K-TRB', 30004730: 'D-W7F0', 30004731: 'JP4-AA',
    30004732: 'FM-JK5', 30004734: '23G-XC', 30004735: 'T5ZI-S', 30004736: '4X0-8B', 30004759: '1DQ1-A', 30004760: '8WA-Z6', 30004761: '5BTK-M',
    30004762: 'N-8YET', 30004763: 'Y-OMTZ', 30004764: '3-DMQT', 30004765: 'MO-GZ5', 30000142: 'Jita'};
  const S = {loc: 'eve', trk: 'on', ex: 'shown', ready: 'no', br: 'chrome', perm: 'ok'};
  const realSupported = it.supported;
  itMySys = () => S.loc === 'eve' ? HOME : null;
  itExShown = () => S.ex === 'shown';
  itReady = () => S.ready === 'yes';
  esiDownNow = () => false;
  const goReal = itOffGo;
  itOffGo = (what) => { if(what === 'intel'){ itOffClose(false); note('In the real page this does what Intel’s switch does: Intel starts, and the greyed buttons come back.'); return; } goReal(what); };
  function note(t){ const n = document.getElementById('mockNote'); n.textContent = t; n.hidden = false; clearTimeout(note.t); note.t = setTimeout(() => { n.hidden = true; }, 5000); }
  function seed(){
    ch.idx = [{id: 2119000001, name: 'Mira Vanthe', st: 'ok', scp: [], chk: 0}, ...TRK.map(t => ({id: t.id, name: t.name, st: 'ok', scp: [], chk: 0}))];
    ch.live = new Map();
    sh.track = new Set();
    if(S.trk === 'on') for(const t of TRK){ ch.live.set(t.id, {id: t.id, on: true, sys: t.sys, seen: Date.now()}); sh.track.add(t.id); }
  }
  function apply(){
    it.supported = S.br === 'chrome' ? realSupported : false;
    if(S.perm === 'prompt'){ it.dir = it.dir || {name: 'Chatlogs'}; it.dirName = 'Chatlogs'; it.perm = 'prompt'; } else { it.perm = 'granted'; if(it.dir && it.dir.name === 'Chatlogs' && !it.dir.kind) it.dir = null; }
    seed();
    itOffClose(false); it.pop = false;
    itm.home = -1; itm.key = null;   // laid out again (a system of yours, or the whole galaxy)
    it.lastKey = null; it.lastHtml = null; itEx.html = null;
    try{ chSwPaint(); }catch(e){ }
    itRender(true);
    itMapRefresh(true); itMapFbarPaint(false); itNearBtnPaint();
    const b = document.querySelector('.sys-strip, #sysStrip'); if(b) b.hidden = true;
  }
  async function names(){
    try{ await Promise.race([itLoadNames(), new Promise((_, no) => setTimeout(() => no(new Error('slow')), 8000))]); }
    catch(e){
      const byLower = new Map(), byId = new Map();
      for(const [id, n] of Object.entries(NAMES)){ byLower.set(n.toLowerCase(), Number(id)); byId.set(Number(id), n); }
      it.names = {byLower, byId, list: [...byLower.keys()], heads: new Map()};
    }
    itm.key = null; itMapRefresh(true);
  }
  const bar = document.createElement('div');
  bar.id = 'mockBar';
  const g = (label, k, opts) => `<span class="g">${label} ${opts.map(([v, t]) => `<button data-k="${k}" data-v="${v}">${t}</button>`).join('')}</span>`;
  bar.innerHTML = `<style>
    #mockBar{position:fixed; left:8px; bottom:8px; z-index:90; display:flex; flex-wrap:wrap; gap:6px 12px; align-items:center; max-width:calc(100vw - 16px); box-sizing:border-box;
      padding:8px 10px; border:1px dashed #e0a030; border-radius:6px; background:var(--panel); font:400 12px/1.3 var(--sans); color:var(--text);}
    #mockBar b{color:#e0a030;} #mockBar .g{display:inline-flex; flex-wrap:wrap; gap:4px; align-items:center;} #mockBar button{min-height:28px; padding:2px 8px;}
    #mockBar button[aria-pressed="true"]{background:var(--tag-on); color:var(--heading);}
    #mockNote{position:fixed; left:50%; top:16px; transform:translateX(-50%); z-index:91; padding:8px 12px; border:1px dashed #e0a030; border-radius:6px; background:var(--panel); color:var(--text); font:400 13px/1.4 var(--sans); max-width:calc(100vw - 32px);}
    @media (max-width:599px){ #mockBar{gap:4px 8px; padding:6px;} #mockBar button{min-height:32px;} }
  </style><button data-hide aria-pressed="false" title="Hide or show the switches"><b>MOCKUP</b></button><span class="sw" style="display:contents">
  ${g('Your system', 'loc', [['eve', 'From EVE (T5ZI-S)'], ['none', 'None (not logged in)']])}
  ${g('Tracked', 'trk', [['on', '2 characters'], ['off', 'None']])}
  ${g('Example', 'ex', [['shown', 'Shown'], ['closed', 'Closed']])}
  ${g('Intel set up', 'ready', [['no', 'Not yet'], ['yes', 'Yes, off']])}<button data-gear title="Open Intel's settings">Open the gear</button>
  ${g('Folder this visit', 'perm', [['ok', 'Allowed'], ['prompt', 'Needs your OK']])}
  ${g('Browser', 'br', [['chrome', 'Chrome / Edge'], ['none', 'Can’t run Intel']])}</span>`;
  document.body.appendChild(bar);
  const n = document.createElement('div'); n.id = 'mockNote'; n.hidden = true; document.body.appendChild(n);
  const mark = () => bar.querySelectorAll('button[data-k]').forEach(x => x.setAttribute('aria-pressed', String(S[x.dataset.k] === x.dataset.v)));
  bar.addEventListener('pointerdown', (e) => e.stopPropagation(), true);
  bar.addEventListener('click', (e) => {
    if(e.target.closest('[data-gear]')){ it.pop = !it.pop; itRender(true); return; }
    if(e.target.closest('[data-hide]')){ const w = bar.querySelector('.sw'); w.style.display = w.style.display === 'none' ? 'contents' : 'none'; return; }
    const x = e.target.closest('button[data-k]'); if(!x) return;
    S[x.dataset.k] = x.dataset.v; mark(); apply();
  });
  if(typeof switchTab === 'function') switchTab('intel');
  mark(); apply(); names();
  window.mockOff = {S, apply};
})();
