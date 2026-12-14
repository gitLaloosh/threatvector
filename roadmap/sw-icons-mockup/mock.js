// MOCKUP data and switches (made-up characters; nothing is read from EVE). Runs after the page's own script.
(() => {
  const NAMES = ['Mira Vanthe', 'Korvin Ash', 'Tessaly Rook', 'Juno Halberd', 'Pax Orren', 'Selka Dray', 'Brannoc Vey', 'Ilya Stormwright',
    'Dex Marrow', 'Cass Velin', 'Oren Tallis', 'Nyx Corvane', 'Hale Brandt', 'Ves Kareth', 'Rook Sennar', 'Talia Moor', 'Gideon Vask',
    'Lira Senn', 'Quill Aster', 'Bram Holloway'];
  const ID0 = 2119000001, SEL = ID0 + 1;
  const ICON = {
    gear: () => IT_GEAR,
    list: () => CHG_LIST_SVG.replace('<svg ', '<svg width="15" height="15" '),
    pencil: () => '<svg width="15" height="15" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M10.8 2.7l2.5 2.5L5.6 12.9 2.5 13.5l.6-3.1z"/><path d="M9.3 4.2l2.5 2.5"/></svg>',
    person: () => SH_ADDM_SVG,
    plus: () => SH_PLUS_SVG,
  };
  const S = {n: 11, man: 'list', add: 'person', look: 'new'};
  const ORIG = chSwOpen;
  function today(b){   // the switcher as it is on main 6d8dfeb, for comparison
    const sel = SEL, r = b.getBoundingClientRect();
    const items = chList().slice().sort((a, c) => chOnline(c.id) - chOnline(a.id)).map(c => ({label: c.name, sub: chStWord(c) || chSwWhere(c.id), on: c.id === sel, act: () => {}}));
    items.push({label: 'Add character…', act: () => {}}, {label: 'Manage characters…', act: () => {}});
    b.setAttribute('aria-expanded', 'true');
    ctxMenuOpen({name: 'Your characters', items, x: r.left, y: r.bottom + 4, opener: b});
  }
  function seed(){
    ch.idx = NAMES.slice(0, S.n).map((name, k) => ({id: ID0 + k, name, st: k === 4 ? 'login' : 'ok', scp: [], chk: 0}));
    ch.live = new Map();
    ch.live.set(ID0, {on: true, sys: 31000005}); ch.live.set(ID0 + 3, {on: true, sys: 31002238});
    chSwPaint();
  }
  function open(){
    const b = document.getElementById('profileSw'); if(!b) return;
    ctxToolSvgHtml = (k) => k === 'addm' ? ICON[S.add]() : ICON[S.man]();   // MOCKUP: the switches pick the icons
    const keep = side.rec; side.rec = {pilot: {id: SEL}};
    try{ (S.look === 'new' ? ORIG : today)(b); } finally { side.rec = keep; }
  }
  // the opener: no character pick or profile trip in the mockup, only the menu
  const bar = document.createElement('div');
  bar.id = 'mockBar';
  bar.innerHTML = `<style>
    #mockBar{position:fixed; left:8px; bottom:8px; z-index:90; display:flex; flex-wrap:wrap; gap:6px 12px; align-items:center; max-width:calc(100vw - 16px); box-sizing:border-box;
      padding:8px 10px; border:1px dashed #e0a030; border-radius:6px; background:var(--panel); font:400 12px/1.3 var(--sans); color:var(--text);}
    #mockBar b{color:#e0a030;} #mockBar .g{display:inline-flex; gap:4px; align-items:center;} #mockBar button{min-height:28px; padding:2px 8px;}
    #mockBar button[aria-pressed="true"]{background:var(--tag-on); color:var(--heading);}
    @media (max-width:599px){ #mockBar{gap:4px 8px; padding:6px;} #mockBar button{min-height:32px;} }
  </style><button data-hide aria-pressed="false" title="Hide or show the switches"><b>MOCKUP</b></button><span class="sw" style="display:contents">
  <span class="g">Switcher <button data-k="look" data-v="new">Icons in heading</button><button data-k="look" data-v="old">Today</button></span>
  <span class="g">Add <button data-k="add" data-v="person">Person +</button><button data-k="add" data-v="plus">+</button></span>
  <span class="g">Manage <button data-k="man" data-v="gear">Gear</button><button data-k="man" data-v="list">List</button><button data-k="man" data-v="pencil">Pencil</button></span>
  <span class="g">Characters <button data-k="n" data-v="3">3</button><button data-k="n" data-v="11">11</button><button data-k="n" data-v="20">20</button></span></span>`;
  document.body.appendChild(bar);
  const mark = () => bar.querySelectorAll('button[data-k]').forEach(x => x.setAttribute('aria-pressed', String(String(S[x.dataset.k]) === x.dataset.v)));
  bar.addEventListener('pointerdown', (e) => e.stopPropagation(), true);
  bar.addEventListener('click', (e) => {
    if(e.target.closest('[data-hide]')){ const w = bar.querySelector('.sw'); w.style.display = w.style.display === 'none' ? 'contents' : 'none'; return; }
    const x = e.target.closest('button[data-k]'); if(!x) return;
    S[x.dataset.k] = x.dataset.k === 'n' ? Number(x.dataset.v) : x.dataset.v;
    mark(); seed(); open();
  });
  chSwOpen = () => open();   // the page's ▾ opens the mockup's menu
  seed(); mark(); open();
  window.mockSw = {S, seed, open};
})();
