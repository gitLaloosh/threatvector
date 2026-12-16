// Bookmark chips mockup (research session, 2026-12-14, on main f31ae94). Prototype only, not the build's code.
// The small version: a pasted Locations list per system; no stubs on the map, no jump matching. Statics keep their row on the card (a bookmarked
// static gets an outline); the other bookmarked holes sit in one chip under the card; the System panel lists both. A hole drops off the chip once
// its 3 letters are on one of the system's connection ends (typed, or from a Probe Scanner paste), the way signatures already match.
// Made-up chain from CCP's system names; made-up signatures and folder.
(async function(){
  const T = whTable(), stcOf = (id) => (T.stc[T.at.get(id)] || '').split(' ').filter(Boolean).sort().join(' ');
  const pick = (cls, stc, skip = 0) => { for(const id of T.at.keys()){ if(whClsData(id) === cls && !whEff(id) && /^J\d{6}$/.test(whName(id)) && (!stc || stcOf(id) === stc) && !(skip-- > 0)) return id; } return null; };
  const S = {home: pick('c4', 'H900 N766'), c2: pick('c2', 'A239 D382'), c5: pick('c5', '', 3), c4n: pick('c4', '', 7), c2x: pick('c2', 'A239 B274 D382')};
  window.bmSys = S;
  switchTab('wh'); await new Promise(r => setTimeout(r, 200));

  const WHERE = {c1: 'c1', c2: 'c2', c3: 'c3', c4: 'c4', c5: 'c5', c6: 'c6', c13: 'c13', 'c1-3': 'c1-3', 'c4-5': 'c4-5', hs: 'hs', high: 'hs', ls: 'ls', low: 'ls', ns: 'ns', null: 'ns', thera: 'th', pochven: 'po', home: 'home'};
  const WTXT = {c1: 'C1', c2: 'C2', c3: 'C3', c4: 'C4', c5: 'C5', c6: 'C6', c13: 'C13', 'c1-3': 'C1–3', 'c4-5': 'C4–5', hs: 'High', ls: 'Low', ns: 'Null', th: 'Thera', po: 'Pochven', home: 'Home'};
  const B = window.BMK = {by: new Map(), look: 'tab', noArrow: true};   // system -> {t, rows}: only the latest paste (no resolved records, no gone marks)
  B.parse = (text) => {
    const rows = []; let skipped = 0, homes = 0;
    for(const raw of String(text).split(/\r?\n/)){
      const label = raw.split('\t')[0].trim(); if(!label) continue;   // folder and expiry dropped
      const m = label.match(/^([.*])?\s*(\d{0,2})\s*([A-Z]{3})(?:-\d{1,3})?(?=\s|$)\s*(.*)$/);
      if(!m){ skipped++; continue; }
      const r = {dir: m[1] === '*' ? 'home' : 'out', sig: m[3], where: '', type: '', label};
      for(const t of m[4].split(/\s+/).filter(Boolean)){ const lo = t.toLowerCase(); if(WHERE[lo] && !r.where) r.where = WHERE[lo]; else if(t === 'K162' || IT_WH_TYPE[t]) r.type = t; }
      if(r.dir === 'home'){ homes++; continue; }   // the way home is already on the map
      if(!r.where && r.type && r.type !== 'K162') r.where = IT_WH_TYPE[r.type];
      if(!r.where){ skipped++; continue; }
      rows.push(r);
    }
    return {rows, skipped, homes};
  };
  // which bookmarked holes are statics: per static code, the first row of that type (or, with no type, the first row leading where it leads)
  B.view = (n) => {
    const e = B.by.get(n); if(!e) return null;
    const codes = whIsJ(n) ? (whStcOf(n).codes || '').split(' ').filter(Boolean) : [], used = new Set(), stc = new Map();
    for(const code of codes){ const r = e.rows.find(x => !used.has(x) && x.type === code) || e.rows.find(x => !used.has(x) && !x.type && x.where === IT_WH_TYPE[code]); if(r){ used.add(r); stc.set(code, r); } }
    const onMap = (r) => whLinksOf(n).find(l => { const s = whSide(l, n); return s && s.sig && s.sig.slice(0, 3) === r.sig; });
    const rows = e.rows.map(r => ({...r, stc: [...stc].find(([, x]) => x === r)?.[0] || '', link: onMap(r)}));
    return {t: e.t, rows, stc, extra: rows.filter(r => !r.stc && !r.link)};
  };
  B.ink = (w, C) => ['hs', 'ls', 'ns'].includes(w) ? IT_MAP_SEC[{hs: 6, ls: 3, ns: 0}[w]] : w === 'c1-3' ? whClsInk('c2', C, C.text) : w === 'c4-5' ? whClsInk('c5', C, C.text) : whClsInk(w, C, C.text);

  // ---- the card: an outline on a bookmarked static (patched into the statics row by build.py), and one chip of the other holes under the card
  B.stcMarked = (n, code) => { const v = B.view(n); return !!(v && v.stc.has(code)); };
  const card0 = whCardDraw;
  window.whCardDraw = whCardDraw = function(c, n, p, C, font, far, s, me, fo){
    card0.apply(this, arguments);
    const v = B.view(n); if(!v || !v.extra.length || far) return;
    if(B.look === 'hover') return;   // nothing more on the card: the statics' outlines, and the list in the hover card
    if(B.look === 'tab'){   // a tab standing on the card's top edge at the right (the pilots tab's mirror): never competes with the statics row
      c.font = `800 9.5px ${font}`; const t = '+' + v.extra.length, tw = c.measureText(t).width + 10, x = p.x + WH_NW - 8 - tw, y = p.y - 13;
      c.fillStyle = C.panel; c.beginPath(); c.roundRect(x, y, tw, 13, [3, 3, 0, 0]); c.fill();
      c.strokeStyle = C.line; c.lineWidth = 1; c.beginPath(); c.moveTo(x, y + 13); c.lineTo(x, y + 3); c.arcTo(x, y, x + 3, y, 3); c.lineTo(x + tw - 3, y); c.arcTo(x + tw, y, x + tw, y + 3, 3); c.lineTo(x + tw, y + 13); c.stroke();
      c.fillStyle = C.text; c.fillText(t, x + 5, y + 10); return;
    }
    if(B.look === 'card'){   // inside the card: a hair divider and +N (how many other holes) at the right end of the statics row; which ones: the System panel
      const y = p.y + 30, r = p.x + WH_NW - 7; c.font = `800 9.5px ${font}`; const t = '+' + v.extra.length, tw = c.measureText(t).width;
      c.fillStyle = C.text; c.textAlign = 'right'; c.fillText(t, r, y + 3.5); c.textAlign = 'start';
      const dx = r - tw - 5; c.strokeStyle = C.line; c.lineWidth = 1; c.beginPath(); c.moveTo(dx, y - 6); c.lineTo(dx, y + 6); c.stroke();   // a hair divider, then +N
      return;
    }
    const x = p.x, y = p.y + WH_NH + 3; c.font = `800 9.5px ${font}`;
    let w = 0; const parts = [{t: '+' + v.extra.length, col: C.text}, ...v.extra.map(r => ({t: WTXT[r.where], col: B.ink(r.where, C)}))];
    for(const q of parts) q.w = c.measureText(q.t).width;
    let shown = parts.length; while(shown > 1 && parts.slice(0, shown).reduce((a, q) => a + q.w + 5, 6) > WH_NW) shown--;
    const list = parts.slice(0, shown); if(shown < parts.length) list.push({t: '…', col: C.dim, w: c.measureText('…').width});
    w = list.reduce((a, q) => a + q.w + 5, 6);
    c.fillStyle = C.bg; c.beginPath(); c.roundRect(x, y, w, 14, 3); c.fill();
    c.fillStyle = whRgba(C.text, 0.08); c.beginPath(); c.roundRect(x, y, w, 14, 3); c.fill();
    let sx = x + 4; for(const q of list){ c.fillStyle = q.col; c.fillText(q.t, sx, y + 10.5); sx += q.w + 5; }
  };

  // ---- the System panel: a Bookmarks block after Connections (statics first, then the other holes)
  const sum0 = whSumHtml;
  window.whSumHtml = whSumHtml = function(n){
    const h = sum0(n), v = B.view(n); if(!v) return h;
    const age = Math.max(1, Math.round((Date.now() - v.t) / 60000)), row = (r) => `<span>${escapeHtml(r.sig)}</span><b>`
      + (r.stc ? whStcHtml(r.stc) + ' <span style="color:var(--text-dim)">static</span>' : `<span style="color:${B.ink(r.where, whCols())}">${escapeHtml(WTXT[r.where])}</span>${r.type ? ' · ' + escapeHtml(r.type) : ''}`)
      + (r.link ? ` <span style="color:var(--text-dim)">→ ${escapeHtml(whName(r.link.a === n ? r.link.b : r.link.a))}</span>` : '') + '</b>';
    const st = v.rows.filter(r => r.stc), ot = v.rows.filter(r => !r.stc);
    const blk = `<div class="wh-cnw"><div class="wh-sub">Bookmarks</div>`
      + (st.length ? `<div class="wh-kv">${st.map(row).join('')}</div>` : '')
      + (ot.length ? `<div class="wh-kv" style="margin-top:4px">${ot.map(row).join('')}</div>` : '')
      + `<div class="wh-note">Pasted ${age} min ago · paste again to update</div></div>`;
    const i = h.indexOf('<div class="wh-sub">Connections</div>'), j = i < 0 ? -1 : h.indexOf('<div class="wh-sec">', i);
    return j < 0 ? h + blk : h.slice(0, j) + blk + h.slice(j);
  };
  // ---- the hover card (a phone has none: the System panel there): the bookmarked statics and the other holes, after the page's own rows
  const hc0 = whSysCardHtml;
  window.whSysCardHtml = whSysCardHtml = function(n){
    const h = hc0(n), v = B.view(n); if(!v) return h;
    const C = whCols(), word = (r) => `<span style="color:${B.ink(r.where, C)}">${escapeHtml(WTXT[r.where])}</span>`;
    const st = v.rows.filter(r => r.stc).map(r => `${escapeHtml(r.sig)} ${word(r)}`).join(' · ');
    const ot = v.rows.filter(r => !r.stc).map(r => `${escapeHtml(r.sig)} ${word(r)}${r.link ? ` → ${escapeHtml(whName(r.link.a === n ? r.link.b : r.link.a))}` : ''}`).join('<br>');
    const age = Math.max(1, Math.round((Date.now() - v.t) / 60000));
    const blk = `<div class="wh-kv" style="margin-top:6px">${st ? `<span>Static bookmarks</span><b>${st}</b>` : ''}${ot ? `<span>Other holes</span><b>${ot}</b>` : ''}<span>Pasted</span><b>${age} min ago</b></div>`;
    const i = h.indexOf('<div class="sh-pils">') >= 0 ? h.indexOf('<div class="sh-pils">') : h.indexOf('<div class="sh-pilf">');
    return i < 0 ? h + blk : h.slice(0, i) + blk + h.slice(i);
  };
  // Ctrl+V of a Locations list: to the system you're in (a probe-scanner paste still goes to Signatures)
  const sg0 = whSgPaste;
  window.whSgPaste = whSgPaste = function(text, loud){
    const r = B.parse(text);
    if(r.rows.length && !whScanRows(text).rows.length){ const n = whS.last ?? whFocus(); if(n !== null && n !== undefined){ B.by.set(n, {t: Date.now(), rows: r.rows}); whS.sel = n; whS.drawKey = ''; whPaint(true); whPnRedraw(); whMsg(`Bookmarks for ${whName(n)}: ${r.rows.length} holes.`); return true; } }
    return sg0(text, loud);
  };

  const PASTE = ['* ARK home\tCHAIN\t', '*bounce\tCHAIN\t', '.2 BEX Low A239\tCHAIN\t', '.2 COL C2 D382\tCHAIN\t', '.2 DUV C2 D382\tCHAIN\t',
    '.2 FAY C1-3 K162\tCHAIN\t', '.2 GIM C4-5 K162\tCHAIN\t', '.2 HOP NULL K162\tCHAIN\t'].join('\n');
  window.BM_PASTE = PASTE;
  const base = () => {
    localStorage.clear(); whS.st.sys = {}; whS.st.links = []; whS.st.pos = {}; whS.mk = {}; whS.ends = {}; whS.sg.sys = {}; B.by.clear();
    const t = Date.now(); whAddSys(S.home, t - 5e6); whAddSys(S.c2, t - 4e6); whAddSys(S.c5, t - 4e6);
    Object.assign(whAddLink(S.home, S.c2, t - 4e6), {size: 'large'}); Object.assign(whAddLink(S.home, S.c5, t - 4e6), {size: 'xl'});
    whEndSet(whLinkOf(S.home, S.c2), S.home, 'QTA-410', 'N766'); whEndSet(whLinkOf(S.home, S.c2), S.c2, 'ARK', ''); whEndSet(whLinkOf(S.home, S.c5), S.home, 'RVO-227', 'H900');
    whS.mk[S.home] = {st: 'home', tag: 'HOME', lock: true}; whMkSave(); whSave(); whEndSave();
    whS.last = S.c2; whS.sel = S.c2;
  };
  const show = (open) => { whS.drawKey = ''; whPaint(true); if(open) whPnSet('sum', true); else whPnSet('', true); whS.drawKey = ''; whPaint(true); whPnRedraw(); };
  const SCENES = {
    'Pasted': () => { base(); B.by.set(S.c2, {t: Date.now() - 4 * 60000, rows: B.parse(PASTE).rows}); show(true); },
    'Map only': () => { base(); B.by.set(S.c2, {t: Date.now() - 4 * 60000, rows: B.parse(PASTE).rows}); show(false); },
    'Three statics': () => { base(); whAddSys(S.c2x); whAddLink(S.c2, S.c2x); whS.last = S.c2x; whS.sel = S.c2x;
      B.by.set(S.c2x, {t: Date.now() - 2 * 60000, rows: B.parse(['*1 KAT\tCHAIN\t', '.3 LUM Low A239\tCHAIN\t', '.3 MAR High B274\tCHAIN\t', '.3 NED C2 D382\tCHAIN\t', '.3 OPI C1-3 K162\tCHAIN\t', '.3 PEW NULL K162\tCHAIN\t', '.3 RAX C4-5 K162\tCHAIN\t'].join('\n')).rows});
      whS.mk[S.c2x] = {lock: true}; whMkSave(); whSave(); show(false); },
    'GIM on the map': () => { base(); B.by.set(S.c2, {t: Date.now() - 9 * 60000, rows: B.parse(PASTE).rows}); whAddSys(S.c4n); whAddLink(S.c2, S.c4n); whEndSet(whLinkOf(S.c2, S.c4n), S.c2, 'GIM', 'K162'); whEndSave(); whSave(); show(true); }
  };
  window.BM_SCENES = SCENES;
  const bar = document.createElement('div'); bar.id = 'bmBar';
  bar.style.cssText = 'position:fixed;z-index:9999;left:8px;bottom:8px;display:flex;flex-wrap:wrap;gap:6px;padding:6px 8px;background:var(--panel-2);border:1px solid var(--line);border-radius:8px;max-width:calc(100vw - 16px);font-size:12px;';
  if(innerWidth < 600){ bar.style.bottom = ''; bar.style.top = '8px'; }
  bar.innerHTML = '<b style="align-self:center;color:var(--text-dim)">MOCKUP</b>' + Object.keys(SCENES).map(k => `<button type="button" data-bm="${k}" style="min-height:32px">${k}</button>`).join('')
    + '<span style="align-self:center;color:var(--text-dim);margin-left:6px">Other holes:</span><button type="button" data-bml="hover" style="min-height:32px">Hover only</button><button type="button" data-bml="card" style="min-height:32px">In the card</button><button type="button" data-bml="tab" style="min-height:32px">Tab on top</button><button type="button" data-bml="chip" style="min-height:32px">Chip under it</button><button type="button" data-bma style="min-height:32px">Arrow: off</button>';
  bar.addEventListener('click', (e) => { const b = e.target.closest('[data-bm]'); if(b) SCENES[b.dataset.bm](); const l = e.target.closest('[data-bml]'); if(l){ B.look = l.dataset.bml; whS.drawKey = ''; whPaint(true); }
    const a = e.target.closest('[data-bma]'); if(a){ B.noArrow = !B.noArrow; a.textContent = 'Arrow: ' + (B.noArrow ? 'off' : 'on'); whS.drawKey = ''; whPaint(true); } });
  document.body.appendChild(bar);
  setTimeout(() => SCENES['Pasted'](), 50);
  window.bmReady = true;
})();
