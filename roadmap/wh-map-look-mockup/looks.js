// Wormholes map look mockup, round 2: today's whDraw kept; mkDraw(opt) draws the new looks. Everything here is a prototype (not the build):
// our own drawings, the page's colour tokens. mkLook('today' | 'b1' | 'b2') switches; round 2's parts are switched in mkOpt.
(function(){
  const today = whDraw;
  const hex = (h) => { h = h.replace('#', ''); if(h.length === 3) h = [...h].map(x => x + x).join(''); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); };
  const rgba = (h, a) => { const [r, g, b] = hex(h); return `rgba(${r},${g},${b},${a})`; };
  const lum = (h) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; const [r, g, b] = hex(h); return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
  const mixHex = (a, b, t) => { const A = hex(a), B = hex(b); return '#' + A.map((x, i) => Math.round(x * t + B[i] * (1 - t)).toString(16).padStart(2, '0')).join(''); };
  const inkOn = (h, C) => lum(h) > 0.22 ? '#0a0d10' : C.text;
  // round 2 option: a class palette of its own, a blue-to-violet ramp (harder = deeper), so amber and red mean mass only
  const RAMP = {c1: '#8fd3c7', c2: '#6fb8e6', c3: '#5b8fe6', c4: '#7a72e0', c5: '#9b5fd6', c6: '#c14fc4', c13: '#cfd6dd', th: '#cfd6dd', dr: '#cfd6dd'};
  let O = {};   // the switched options
  const clsCol = (cl, C) => O.ramp ? RAMP[cl] || C.dim : C[WH_BAND[cl]] || C.dim;
  const sysCol = (n, C) => { if(whIsJ(n)) return clsCol(whCls(n), C); const sk = whSecKey(n); return sk === null ? C.k : IT_MAP_SEC[sk]; };
  const chipTxt = (n) => { if(whIsJ(n)){ const cl = whCls(n); return cl ? whClsName(cl).replace(' shattered', '') : '?'; } const v = whSec(n); return v === null ? 'K' : itMapSecText(v); };
  function effGlyph(c, e, x, y, col){
    c.save(); c.translate(x, y); c.strokeStyle = col; c.fillStyle = col; c.lineWidth = 1.1; c.lineCap = 'round';
    const ring = (r) => { c.beginPath(); c.arc(0, 0, r, 0, 6.283); };
    if(e === 'Black Hole'){ ring(4.2); c.stroke(); ring(1.8); c.fill(); }
    else if(e === 'Pulsar'){ ring(1.9); c.fill(); c.beginPath(); c.moveTo(-1.4, -5); c.lineTo(1.4, 5); c.stroke(); }
    else if(e === 'Magnetar'){ ring(1.6); c.fill(); c.beginPath(); c.ellipse(-2.3, 0, 2.4, 4.2, 0, 0, 6.283); c.stroke(); c.beginPath(); c.ellipse(2.3, 0, 2.4, 4.2, 0, 0, 6.283); c.stroke(); }
    else if(e === 'Wolf-Rayet'){ ring(1.7); c.fill(); for(let i = 0; i < 8; i++){ const a = i * Math.PI / 4, r0 = 2.9, r1 = i % 2 ? 4 : 5; c.beginPath(); c.moveTo(Math.cos(a) * r0, Math.sin(a) * r0); c.lineTo(Math.cos(a) * r1, Math.sin(a) * r1); c.stroke(); } }
    else if(e === 'Red Giant'){ ring(4.3); c.globalAlpha = 0.35; c.fill(); c.globalAlpha = 1; c.stroke(); }
    else if(e === 'Cataclysmic Variable'){ ring(2.6); c.fill(); c.beginPath(); c.arc(3.6, -1.8, 1.3, 0, 6.283); c.fill(); c.beginPath(); c.arc(0, 0, 4.4, -1.2, 0.6); c.stroke(); }
    c.restore();
  }
  const LIFE_F = {lt2d: 1, lt1d: 1, lt16h: 16 / 24, lt12h: 12 / 24, lt4h5: 4.5 / 24, eol: 4 / 24, lt1h: 1 / 24};   // the owner 2026-12-12: a full ring is 24 h (most holes cap there); more than 24 h left glows
  const SIZE_T = {small: 'S', medium: 'M', large: 'L', xl: 'XL'}, SIZE_W = {small: 'Small (frigate)', medium: 'Medium', large: 'Large', xl: 'Very large'};
  const STALE_H = 24;   // round 2 option: a connection found this long ago with no life set is probably gone
  // a connection's life now: hours left (counted when set with a time), its fraction of 48 h, how urgent, and whether it's past due
  const DF_CODE = {4.5: 'lt4h5', 12: 'lt12h', 16: 'lt16h', 24: 'lt1d', 48: 'lt2d'};
  const kindOf = (n) => { if(whIsJ(n)) return whCls(n) || ''; const k = whSecKey(n); return k === null ? '' : k >= 5 ? 'hs' : k > 0 ? 'ls' : 'ns'; };
  let DF_PAIR = null;
  function pairLife(a, b){   // the one lifetime (h) every type that can join these two kinds shares, else null (IT_WH_TYPE: where a type leads; IT_WH_FROM: where it appears)
    if(!DF_PAIR){ DF_PAIR = new Map(); const F = IT_WH_FROM.from;
      for(const [t, to] of Object.entries(IT_WH_TYPE)){ const L = IT_WH_LIFE[t]; if(t === 'K162' || !L) continue;
        for(const fr of (F[t] || '').split(' ').filter(Boolean)){ const k = [fr, to].sort().join('|'); if(!DF_PAIR.has(k)) DF_PAIR.set(k, new Set()); DF_PAIR.get(k).add(L[0] / 60); } } }
    if(!a || !b) return null; const S = DF_PAIR.get([a, b].sort().join('|')); return S && S.size === 1 ? [...S][0] : null; }
  function dfltLife(l){
    for(const n of [l.a, l.b]){ const sd = whSide(l, n), t = sd && sd.type; if(t && t !== 'K162' && IT_WH_LIFE[t]){ const h = IT_WH_LIFE[t][0] / 60; return DF_CODE[h] ? {code: DF_CODE[h], why: `${t} lives ${h} h`} : null; } }
    if(l.type && l.type !== 'K162' && IT_WH_LIFE[l.type]){ const h = IT_WH_LIFE[l.type][0] / 60; return DF_CODE[h] ? {code: DF_CODE[h], why: `${l.type} lives ${h} h`} : null; }
    const A = kindOf(l.a), B = kindOf(l.b), h = pairLife(A, B), nm = (k) => k === 'hs' ? 'highsec' : k === 'ls' ? 'lowsec' : k === 'ns' ? 'nullsec' : whClsName(k);
    return h && DF_CODE[h] ? {code: DF_CODE[h], why: `every hole between ${nm(A)} and ${nm(B)} lives ${h} h`} : null;
  }
  function lifeOf(l){
    if(!l.life && O.dflt){ const d = dfltLife(l); if(d){ const L = lifeOf({...l, life: d.code, lt: l.t}); return {...L, dflt: d.why}; } }   // a default: as if set when the connection was made
    const lf = whLifeNow(l.life, l.lt), left = whLifeLeft(l.life, l.lt), age = (Date.now() - (l.t || Date.now())) / 3.6e6;
    if(left !== null && left <= 0) return {lf, left, f: 0, over: true, age};
    const f = left !== null ? Math.min(1, left / 24) : lf ? LIFE_F[lf] || 1 : null, hrs = left !== null ? left : lf ? WH_LIFE_H[lf] : null;
    return {lf, left, f, hrs, over: false, stale: !lf && age > STALE_H, age, long: hrs !== null && hrs > 24};
  }
  const lifeWord = (L) => L.over ? 'past its time: probably gone' : L.hrs === null ? (L.stale ? `not set · found ${Math.round(L.age)} h ago: probably gone` : 'not set') : `${L.left !== null ? 'about ' + (L.left < 1 ? Math.round(L.left * 60) + ' min' : L.left.toFixed(L.left < 10 ? 1 : 0) + ' h') : '< ' + L.hrs + ' h'} left`;
  // jumps from home and the path to the system in focus (round 2 option)
  function homeOf(){ for(const n of Object.keys(whS.st.sys)) if(whMk(n).st === 'home') return Number(n); return null; }
  function bfs(from){ const D = new Map([[from, 0]]), up = new Map(), q = [from]; const adj = new Map(); for(const l of whS.st.links){ for(const [x, y] of [[l.a, l.b], [l.b, l.a]]){ if(!adj.has(x)) adj.set(x, []); adj.get(x).push(y); } }
    while(q.length){ const n = q.shift(); for(const m of adj.get(n) || []) if(!D.has(m)){ D.set(m, D.get(n) + 1); up.set(m, n); q.push(m); } } return {D, up}; }
  function pathKeys(){ const h = homeOf(), fo = whFocus(); if(h === null || fo === null || h === fo) return null; const {up} = bfs(h); if(!up.has(fo)) return null; const K = new Set(); let n = fo; while(n !== h){ const u = up.get(n); K.add(whLinkKey(n, u)); n = u; } return K; }

  // ---- round 3: colour only where it means something; what you look for first, first; pilots you can find from across the map
  // J-space: a neutral card (the class is a word, not a hue); specials (C13, Thera, Drifter) keep the page's wormhole purple. k-space: washed in its
  // security colour, so exits stand out. Row 1: the class (big) + effect; row 2: where the statics lead (k-space in its security colour, J-space grey);
  // row 3: the name, small, + your tag. k-space: name first, then security.
  // round 4: a status icon each, outlines (road-sign language: triangle = warning, octagon = danger), centred on x, y, about 2r across
  const ST_WORD = {home: 'HOME', friendly: 'FRIENDLY', looking: 'LOOKING', warning: 'WARNING', target: 'TARGET', danger: 'DANGER'};
  function stIcon(c, st, x, y, r, col, lw){
    c.save(); c.translate(x, y); c.strokeStyle = col; c.fillStyle = col; c.lineWidth = lw || Math.max(1.2, r * 0.2); c.lineJoin = 'round'; c.lineCap = 'round'; c.beginPath();
    if(st === 'home'){ c.moveTo(-r, -0.05 * r); c.lineTo(0, -r); c.lineTo(r, -0.05 * r); c.moveTo(-0.72 * r, -0.3 * r); c.lineTo(-0.72 * r, 0.9 * r); c.lineTo(0.72 * r, 0.9 * r); c.lineTo(0.72 * r, -0.3 * r); c.stroke(); c.fillRect(-0.18 * r, 0.3 * r, 0.36 * r, 0.6 * r); }
    else if(st === 'friendly'){ c.moveTo(0, -r); c.lineTo(0.85 * r, -0.65 * r); c.quadraticCurveTo(0.85 * r, 0.55 * r, 0, r); c.quadraticCurveTo(-0.85 * r, 0.55 * r, -0.85 * r, -0.65 * r); c.closePath(); c.stroke(); }
    else if(st === 'looking'){ c.arc(-0.18 * r, -0.18 * r, 0.6 * r, 0, 6.283); c.moveTo(0.27 * r, 0.27 * r); c.lineTo(0.92 * r, 0.92 * r); c.stroke(); }
    else if(st === 'warning'){ c.moveTo(0, -r); c.lineTo(r, 0.85 * r); c.lineTo(-r, 0.85 * r); c.closePath(); c.stroke(); c.beginPath(); c.moveTo(0, -0.35 * r); c.lineTo(0, 0.25 * r); c.stroke(); c.beginPath(); c.arc(0, 0.55 * r, c.lineWidth * 0.6, 0, 6.283); c.fill(); }
    else if(st === 'target'){ c.arc(0, 0, 0.62 * r, 0, 6.283); for(const [a, b] of [[0, -1], [0, 1], [-1, 0], [1, 0]]){ c.moveTo(a * 0.38 * r, b * 0.38 * r); c.lineTo(a * r, b * r); } c.stroke(); c.beginPath(); c.arc(0, 0, c.lineWidth * 0.7, 0, 6.283); c.fill(); }
    else if(st === 'danger'){ for(let i = 0; i < 8; i++){ const a = Math.PI / 8 + i * Math.PI / 4; c[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); } c.closePath(); c.stroke(); c.beginPath(); c.moveTo(0, -0.5 * r); c.lineTo(0, 0.15 * r); c.stroke(); c.beginPath(); c.arc(0, 0.48 * r, c.lineWidth * 0.6, 0, 6.283); c.fill(); }
    c.restore();
  }
  // Zones: each status lights the map around its system (drawn first, under the lines): danger and targets read as areas when zoomed out
  function r4Zones(c, C){ const M = whS.M; for(const [n, p] of M.P){ const st = whMk(n).st; if(!st) continue; const col = C.st[st], x = p.x + WH_NW / 2, y = p.y + WH_NH / 2, R = 120;
    const g = c.createRadialGradient(x, y, 20, x, y, R); g.addColorStop(0, rgba(col, 0.3)); g.addColorStop(1, rgba(col, 0)); c.fillStyle = g; c.beginPath(); c.arc(x, y, R, 0, 6.283); c.fill(); } }
  // Shapes: the card's own outline says the status (home has a roof, danger cut corners, friendly round, warning a cut corner), even zoomed far out
  function cardPath(c, p, st, SM){
    const x = p.x, y = p.y, W = WH_NW, H = WH_NH; c.beginPath();
    if(SM !== 'shape' || !st || st === 'target' || st === 'looking'){ c.roundRect(x, y, W, H, 5); return; }
    if(st === 'home'){ c.moveTo(x, y + 4); c.lineTo(x + W / 2, y - 13); c.lineTo(x + W, y + 4); c.lineTo(x + W, y + H - 4); c.quadraticCurveTo(x + W, y + H, x + W - 4, y + H); c.lineTo(x + 4, y + H); c.quadraticCurveTo(x, y + H, x, y + H - 4); c.closePath(); return; }
    if(st === 'danger'){ const k = 10; c.moveTo(x + k, y); c.lineTo(x + W - k, y); c.lineTo(x + W, y + k); c.lineTo(x + W, y + H - k); c.lineTo(x + W - k, y + H); c.lineTo(x + k, y + H); c.lineTo(x, y + H - k); c.lineTo(x, y + k); c.closePath(); return; }
    if(st === 'friendly'){ c.roundRect(x, y, W, H, 14); return; }
    if(st === 'warning'){ const k = 16; c.moveTo(x + 5, y); c.lineTo(x + W - k, y); c.lineTo(x + W, y + k); c.lineTo(x + W, y + H - 5); c.quadraticCurveTo(x + W, y + H, x + W - 5, y + H); c.lineTo(x + 5, y + H); c.quadraticCurveTo(x, y + H, x, y + H - 5); c.lineTo(x, y + 5); c.quadraticCurveTo(x, y, x + 5, y); c.closePath(); return; }
    c.roundRect(x, y, W, H, 5);
  }
  function r3Box(c, n, p, C, font, far, s, me, fo){
    const k = !whIsJ(n), cl = whCls(n), spc = !k && ['c13', 'th', 'dr'].includes(cl), mk = whMk(n), sc = mk.st ? C.st[mk.st] : null;
    const kc = k ? sysCol(n, C) : null, tint = k ? kc : spc ? C.sp : null;
    const SM = O.st || 'border', st = mk.st || '';
    if(sc && SM === 'border'){ c.strokeStyle = sc; c.globalAlpha = 0.22; c.lineWidth = 6; c.beginPath(); c.roundRect(p.x - 1, p.y - 1, WH_NW + 2, WH_NH + 2, 6); c.stroke(); c.globalAlpha = 1; }
    c.save(); cardPath(c, p, st, SM); c.clip();
    c.fillStyle = C.panel; c.fillRect(p.x, p.y - 14, WH_NW, WH_NH + 14);
    // the owner 2026-12-12: "dont use the wash by default on k-space holes and drifters. if anything, give them a color bar on the left edge.": a bar only (far out the tile keeps its colour)
    if(tint){ if(far){ const g = c.createLinearGradient(p.x, p.y, p.x + WH_NW * 0.9, p.y + WH_NH); g.addColorStop(0, rgba(tint, 0.75)); g.addColorStop(1, rgba(tint, 0.45)); c.fillStyle = g; c.fillRect(p.x, p.y, WH_NW, WH_NH); }
      else { c.fillStyle = tint; c.fillRect(p.x, p.y, 4, WH_NH); } }
    else if(far){ c.fillStyle = rgba(C.text, 0.1); c.fillRect(p.x, p.y, WH_NW, WH_NH); }
    if(sc && (SM === 'shape' || SM === 'beacon') && !far){ c.fillStyle = rgba(sc, 0.12); c.fillRect(p.x, p.y - 14, WH_NW, WH_NH + 14); }
    if(sc && SM === 'beacon' && !far){ c.fillStyle = sc; c.fillRect(p.x, p.y, 5, WH_NH); }
    if(sc && (SM === 'wash' || SM === 'wemb')){ const g = c.createLinearGradient(p.x, p.y, p.x, p.y + WH_NH); g.addColorStop(0, rgba(sc, far ? 0.75 : SM === 'wemb' ? 0.26 : 0.36)); g.addColorStop(1, rgba(sc, far ? 0.5 : SM === 'wemb' ? 0.06 : 0.1)); c.fillStyle = g; c.fillRect(p.x, p.y, WH_NW, WH_NH); }   // Wash: the card takes the status colour, strongest at the top
    if(sc && SM === 'emblem' && !far){ c.globalAlpha = 0.16; stIcon(c, st, p.x + WH_NW - 30, p.y + WH_NH / 2 + 3, 26, sc, 4.5); c.globalAlpha = 1; }
    if(sc && SM === 'wemb' && !far){ c.globalAlpha = 0.3; stIcon(c, st, p.x + WH_NW - 28, p.y + WH_NH / 2 + 6, 28, sc, 5); c.globalAlpha = 1; }   // the owner 2026-12-12: "give me another option that is a blend of wash and emblem."   // Emblem: the status's icon, large and faint, behind the card's right half
    if(st === 'danger' && SM === 'signal' && !far){ c.save(); c.beginPath(); c.rect(p.x, p.y, WH_NW, 4); c.clip(); c.fillStyle = sc; c.fillRect(p.x, p.y, WH_NW, 4); c.strokeStyle = C.bg; c.lineWidth = 2.2; c.beginPath(); for(let i = -8; i < WH_NW + 8; i += 7){ c.moveTo(p.x + i, p.y + 5); c.lineTo(p.x + i + 5, p.y - 1); } c.stroke(); c.restore(); }   // Signals, danger: hazard stripes along the top edge
    c.restore();
    const nb = tint && far ? rgba(tint, 0.5) : C.line, bc = !sc ? nb : SM === 'border' ? sc : SM === 'wash' || SM === 'wemb' ? rgba(sc, 0.75) : SM === 'signal' && (st === 'danger' || st === 'target') ? sc : SM === 'zone' ? rgba(sc, 0.55) : nb;
    const bc2 = sc && (SM === 'shape' || SM === 'beacon') ? sc : bc;
    if(sc && SM === 'beacon'){ c.save(); c.shadowColor = sc; c.shadowBlur = 16; c.strokeStyle = rgba(sc, 0.85); c.lineWidth = 1.6; cardPath(c, p, st, SM); c.stroke(); c.restore(); }   // Beacon: the card glows in its status colour
    else { c.strokeStyle = bc2; c.lineWidth = sc && (SM === 'border' || SM === 'shape' || (SM === 'signal' && st === 'danger')) ? 2 : sc && SM !== 'emblem' ? 1.4 : 1; if(sc && SM === 'shape' && st === 'looking') c.setLineDash([6, 4]); cardPath(c, p, st, SM); c.stroke(); c.setLineDash([]); }
    if(sc && SM === 'shape'){
      if(st === 'target'){ const cx = p.x + WH_NW / 2, cy = p.y + WH_NH / 2, L = far ? 7 / s : 11; c.strokeStyle = sc; c.lineWidth = far ? 2.5 / s : 2.6; c.beginPath();   // a reticle's hairs out of each side
        c.moveTo(cx, p.y - 3); c.lineTo(cx, p.y - 3 - L); c.moveTo(cx, p.y + WH_NH + 3); c.lineTo(cx, p.y + WH_NH + 3 + L); c.moveTo(p.x - 3, cy); c.lineTo(p.x - 3 - L, cy); c.moveTo(p.x + WH_NW + 3, cy); c.lineTo(p.x + WH_NW + 3 + L, cy); c.stroke(); }
      if(st === 'warning' && !far){ c.fillStyle = sc; c.font = `900 11px ${font}`; c.textAlign = 'center'; c.fillText('!', p.x + WH_NW - 2, p.y + 7); c.textAlign = 'start'; }   // "!" in the cut corner
    }
    if(sc && SM === 'beacon' && !far){ const cx = p.x, cy = p.y + WH_NH / 2; c.fillStyle = C.bg; c.beginPath(); c.arc(cx, cy, 9.5, 0, 6.283); c.fill(); c.strokeStyle = sc; c.lineWidth = 1.6; c.stroke(); stIcon(c, st, cx, cy, 5, sc, 1.5); }   // Beacon: its icon on the left edge
    if(sc && SM === 'signal'){   // Signals: each status its own shape, so it reads without its colour
      if(st === 'target'){ const o = 9, L = 11, x0 = p.x - o, y0 = p.y - o, x1 = p.x + WH_NW + o, y1 = p.y + WH_NH + o; c.strokeStyle = sc; c.lineWidth = far ? 3 / s : 2.6; c.beginPath();   // lock brackets, as the game draws a locked target
        for(const [x, y, dx, dy] of [[x0, y0, 1, 1], [x1, y0, -1, 1], [x0, y1, 1, -1], [x1, y1, -1, -1]]){ c.moveTo(x + dx * L, y); c.lineTo(x, y); c.lineTo(x, y + dy * L); } c.stroke(); }
      if(st === 'looking'){ c.strokeStyle = sc; c.lineWidth = far ? 2.5 / s : 1.8; c.setLineDash(far ? [6 / s, 4 / s] : [6, 4]); c.beginPath(); c.roundRect(p.x - 4, p.y - 4, WH_NW + 8, WH_NH + 8, 8); c.stroke(); c.setLineDash([]); }   // a searching outline, dashed
      if(st === 'home'){ const cx = p.x + WH_NW / 2, w = 26, h = 9, yb = p.y - 1; c.fillStyle = sc; c.beginPath(); c.moveTo(cx - w, yb); c.lineTo(cx, yb - h); c.lineTo(cx + w, yb); c.closePath(); c.fill(); }   // a roof on the card
      if(st === 'friendly' && !far){ const cx = p.x + WH_NW - 12, cy = p.y; c.fillStyle = C.bg; c.beginPath(); c.arc(cx, cy, 8.5, 0, 6.283); c.fill(); stIcon(c, 'friendly', cx, cy, 5.5, sc, 1.6); }   // a shield on the top edge
      if(st === 'warning' && !far){ c.save(); c.beginPath(); c.roundRect(p.x, p.y, WH_NW, WH_NH, 5); c.clip(); const f = 15; c.fillStyle = sc; c.beginPath(); c.moveTo(p.x + WH_NW - f, p.y); c.lineTo(p.x + WH_NW, p.y); c.lineTo(p.x + WH_NW, p.y + f); c.closePath(); c.fill();
        c.fillStyle = C.bg; c.font = `900 9px ${font}`; c.fillText('!', p.x + WH_NW - 5.2, p.y + 8.5); c.restore(); }   // a folded corner with "!"
    }
    if(far){   // far out: J-space says its class (and your tag), k-space its name: the chain's shape and its exits at a glance
      let t = k ? whName(n) : (cl ? whClsName(cl).replace(' shattered', '') : '?') + (mk.tag ? ' · ' + mk.tag.toUpperCase() : ''), fz = 11 / s; c.font = `800 ${fz}px ${font}`;
      const fw = c.measureText(t).width; if(fw > WH_NW - 6){ fz = Math.max(7.5 / s, fz * (WH_NW - 6) / fw); c.font = `800 ${fz}px ${font}`; } while(t.length > 3 && c.measureText(t).width > WH_NW - 4) t = t.slice(0, -2) + '…';
      c.fillStyle = tint && lum(mixHex(tint, C.panel, 0.6)) > 0.2 ? '#0a0d10' : C.text; c.textAlign = 'center'; c.fillText(t, p.x + WH_NW / 2, p.y + WH_NH / 2 + fz * 0.36); c.textAlign = 'start';
      if(n === me){ c.strokeStyle = C.lo; c.lineWidth = 3 / s; c.beginPath(); c.roundRect(p.x - 5 / s, p.y - 5 / s, WH_NW + 10 / s, WH_NH + 10 / s, 6 / s); c.stroke(); }
      return; }
    if(n === fo){ const x0 = p.x - 6, y0 = p.y - 6, x1 = p.x + WH_NW + 6, y1 = p.y + WH_NH + 6, Lb = 9; c.strokeStyle = C.text; c.lineWidth = 1.6; c.beginPath();
      for(const [x, y, dx, dy] of [[x0, y0, 1, 1], [x1, y0, -1, 1], [x0, y1, 1, -1], [x1, y1, -1, -1]]){ c.moveTo(x + dx * Lb, y); c.lineTo(x, y); c.lineTo(x, y + dy * Lb); } c.stroke(); }
    // the owner 2026-12-12: "[class] [name] [effect] (slightly less emphasized class - right now it's just too much)": two rows, the first
    // class · name · effect icon, the second where it leads (J-space) or its security (k-space), with the lock and your tag at its right end
    const X = p.x + (sc && SM === 'beacon' ? 13 : tint ? 9 : 6), R = p.x + WH_NW - 6, Y1 = p.y + 14.5, Y2 = p.y + 33;   // the owner 2026-12-12: "bring class and name closer to the top left corner. align effects to the right in that same row"
    // your tag: a tab on the card's bottom edge, on the half no hole's end mark sits on. The lock: inside the card's bottom-right corner, a padlock you can
    // read (the owner 2026-12-12: "lock icon isn't obvious ... bring lock icon inside to bottom right corner"); row 2 stops short of it
    const tg = mk.tag ? mk.tag.toUpperCase() : '', r2 = mk.lock ? R - 14 : R;
    if(mk.lock){ const lx = R - 9, ly = p.y + WH_NH - 18; c.save(); c.globalAlpha = 0.85; c.strokeStyle = C.text; c.fillStyle = C.text; c.lineWidth = 1.6;
      c.beginPath(); c.arc(lx + 4.5, ly + 4.5, 3, Math.PI, 0); c.lineTo(lx + 7.5, ly + 6); c.moveTo(lx + 1.5, ly + 4.5); c.lineTo(lx + 1.5, ly + 6); c.stroke();
      c.beginPath(); c.roundRect(lx, ly + 6, 9, 7, 1.5); c.fill(); c.restore(); c.fillStyle = C.panel; c.fillRect(lx + 3.9, ly + 8.3, 1.3, 2.6); }
    // Wash + Emblem: no status tab (the owner 2026-12-12: "maybe just the background portion of emblem, not the tags"); your own tag stays in round 3's look
    const full = sc && (SM === 'emblem' || SM === 'zone'), tt = tg || (full ? ST_WORD[st] : '');
    if(tt){ c.font = `800 9px ${font}`; const tw = c.measureText(tt).width + 10 + (full ? 12 : 0), ty = p.y + WH_NH - 6, col = sc || C.dim, ex = r3Exits(n, p), hit = (x0) => ex.some(q => q.x > x0 - 10 && q.x < x0 + tw + 10 && q.y > ty - 10), rx = p.x + WH_NW - tw - (mk.lock ? 24 : 8), tx = hit(rx) && !hit(p.x + 8) ? p.x + 8 : rx;
      c.fillStyle = C.panel; c.beginPath(); c.roundRect(tx, ty, tw, 12, 6); c.fill(); c.fillStyle = full ? col : rgba(col, 0.22); c.fill(); c.strokeStyle = full ? C.bg : rgba(col, 0.9); c.lineWidth = 1; c.stroke();
      if(full) stIcon(c, st, tx + 9, ty + 6, 3.6, C.bg, 1.3);
      c.fillStyle = full ? C.bg : sc || C.text; c.fillText(tt, tx + 5 + (full ? 12 : 0), ty + 9); }
    if(k){
      let fz = 12.5; c.font = `800 ${fz}px ${font}`; const nm = whName(n); while(fz > 10 && c.measureText(nm).width > R - X) { fz -= 0.5; c.font = `800 ${fz}px ${font}`; }
      c.fillStyle = C.text; c.fillText(nm, X, Y1);
      const v = whSec(n), sk = whSecKey(n); c.font = `800 10px ${font}`; const t = v === null ? '?' : itMapSecText(v), tw = c.measureText(t).width + 8;
      c.fillStyle = kc; c.beginPath(); c.roundRect(X, Y2 - 9.5, tw, 13, 3); c.fill(); c.fillStyle = inkOn(kc, C); c.fillText(t, X + 4, Y2);
      const bw = sk === null ? 'k-space' : sk >= 5 ? 'Highsec' : sk > 0 ? 'Lowsec' : 'Nullsec'; c.font = `600 10px ${font}`; if(X + tw + 5 + c.measureText(bw).width <= r2){ c.fillStyle = C.dim; c.fillText(bw, X + tw + 5, Y2); }
    } else {
      // class: a step down from before (12 px, 80% white), then the name (the ID you match in game), then the effect's icon
      const ct = cl ? whClsName(cl).replace(' shattered', '') : '?', ink = rgba(C.text, 0.88); c.font = `700 12px ${font}`; c.fillStyle = spc ? C.sp : ink; c.fillText(ct, X, Y1);   // the owner 2026-12-12: "no need to emphasize the system name compared to the class": class and name alike
      let x = X + c.measureText(ct).width + 6; const eff = whEff(n), nm = whName(n), room = R - x - (eff ? 17 : 0) - ((SM === 'signal' || SM === 'shape') && st === 'warning' ? 12 : 0);
      let fz = 12; c.font = `700 ${fz}px ${font}`; while(fz > 10 && c.measureText(nm).width > room){ fz -= 0.5; c.font = `700 ${fz}px ${font}`; }
      c.fillStyle = ink; c.fillText(nm, x, Y1);
      if(eff){ c.save(); c.translate(R - 5 - ((SM === 'signal' || SM === 'shape') && st === 'warning' ? 12 : 0), Y1 - 4.5); c.scale(1.15, 1.15); effGlyph(c, eff, 0, 0, C.text); c.restore(); }   // the effect's icon only; its name is in the hover card
      const stc = whStcSort(whStcOf(n).codes);
      let sx = X; c.font = `800 9.5px ${font}`; c.fillStyle = C.dim; c.fillText('→', sx, Y2); sx += 12;
      if(!stc){ c.font = `600 10px ${font}`; c.fillText('statics not known', sx, Y2); }
      else for(const code of stc.split(' ')){
        const kk = whStcKind(code), t = code === 'K162' ? 'exit' : itWhDestTxt(code)[0], ks = kk[0] === 's' && kk !== 'sp', col = ks ? IT_MAP_SEC[Number(kk.slice(1))] : C.text, tw = c.measureText(t).width + 9;
        if(sx + tw > r2) break;
        c.fillStyle = ks ? col : rgba(C.text, 0.12); c.beginPath(); c.roundRect(sx, Y2 - 9.5, tw, 12.5, 3); c.fill();
        c.fillStyle = ks ? inkOn(col, C) : C.text; c.fillText(t, sx + 4.5, Y2); sx += tw + 3; }
    }
  }
  // where each hole leaves this box (map units): the first point of its curve outside the box, as whEndMarks places the end mark
  function r3Exits(n, p){ const M = whS.M, out = [];
    for(const l of whLinksOf(n)){ const o = M.P.get(l.a === n ? l.b : l.a); if(!o) continue; const f = whCurve({x: p.x + WH_NW / 2, y: p.y + WH_NH / 2}, {x: o.x + WH_NW / 2, y: o.y + WH_NH / 2});
      for(let i = 1; i <= 100; i++){ const q = f(i / 100); if(q.x < p.x || q.x > p.x + WH_NW || q.y < p.y || q.y > p.y + WH_NH){ out.push(q); break; } } }
    return out; }
  // pilots: a count on the box's top-left corner (the owner 2026-12-12: "pilot count top left decoration (cyan if includes the user's logged character)"), the same size on
  // screen at any zoom; cyan with you among them (it stands in for the old YOU tab), else the page's online green
  function r3Pilots(c, C, font, dpr){
    const M = whS.M, s = M.cam.s; c.setTransform(dpr, 0, 0, dpr, 0, 0);
    const on = itMapCol('--st-online', '#1fae4a');
    for(const [n, p] of M.P){ const L = shPilotsAt(Number(n)), you = n === whS.last, np = Math.max(L.length, you ? 1 : 0); if(!np) continue;   // the mockup's stub lists you as the one pilot in your system
      // the owner 2026-12-12: "attach pilot count to the top left corner (on the outside)": a tab on the top edge, flat where it meets the card; a set size on screen
      const f = Math.max(1, Math.min(1.6, s)), x0 = (p.x - M.cam.x) * s, y0 = (p.y - M.cam.y) * s, h = 15 * f, t = String(np); c.font = `800 ${10 * f}px ${font}`; const w = 22 * f + c.measureText(t).width, x = x0 + 6 * f, y = y0 - h + 0.5;   // grows with the map when zoomed in, never under 15 px
      c.fillStyle = you ? C.lo : on; c.beginPath(); c.roundRect(x, y, w, h, [6 * f, 6 * f, 0, 0]); c.fill();
      c.fillStyle = C.bg; c.beginPath(); c.arc(x + 8 * f, y + 5.2 * f, 2.3 * f, 0, 6.283); c.fill(); c.beginPath(); c.arc(x + 8 * f, y + 13.4 * f, 4.4 * f, Math.PI * 1.12, Math.PI * 1.88); c.fill();
      c.fillText(t, x + 15 * f, y + 11.2 * f); }
  }
  function mkDraw(opt){
    const S = whS, M = S.M, box = S.el.querySelector('.wh-box'), cv = box.querySelector('canvas'); if(!M.cam || cv.hidden) return;
    const dpr = window.devicePixelRatio || 1, w = cv.width / dpr, h = cv.height / dpr, s = M.cam.s, st = S.st;
    const c = cv.getContext('2d'); c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, w, h);
    const C = whCols(), font = getComputedStyle(document.body).fontFamily, me = S.last, fo = whFocus(), far = s < 0.45;
    { const g = far ? 48 : 24, x0 = Math.floor(M.cam.x / g) * g, y0 = Math.floor(M.cam.y / g) * g, x1 = M.cam.x + w / s, y1 = M.cam.y + h / s;
      c.fillStyle = C.dim; c.globalAlpha = 0.16;
      for(let gx = x0; gx <= x1; gx += g) for(let gy = y0; gy <= y1; gy += g) c.fillRect((gx - M.cam.x) * s - 0.75, (gy - M.cam.y) * s - 0.75, 1.5, 1.5);
      c.globalAlpha = 1; }
    c.setTransform(dpr * s, 0, 0, dpr * s, -M.cam.x * s * dpr, -M.cam.y * s * dpr);
    const ctr = (n) => { const p = M.P.get(n); return {x: p.x + WH_NW / 2, y: p.y + WH_NH / 2}; };
    const PK = opt.path ? pathKeys() : null;
    if(opt.r3 && O.st === 'zone') r4Zones(c, C);
    // ---- connections
    const mids = [];
    for(const l of st.links){
      if(!M.P.has(l.a) || !M.P.has(l.b)) continue;
      const a = ctr(l.a), b = ctr(l.b), col = l.mass === 'critical' ? C.hi : l.mass === 'reduced' ? C.mid : C.dim, key = whLinkKey(l.a, l.b);
      const lw = {small: 1.5, medium: 2.5, large: 3.5, xl: 5}[l.size] || 2.5, path = () => { c.beginPath(); c.moveTo(a.x, a.y);
        if(Math.abs(b.y - a.y) > Math.abs(b.x - a.x)) c.bezierCurveTo(a.x, (a.y + b.y) / 2, b.x, (a.y + b.y) / 2, b.x, b.y); else c.bezierCurveTo((a.x + b.x) / 2, a.y, (a.x + b.x) / 2, b.y, b.x, b.y); };
      const L = lifeOf(l), gone = opt.stale && (L.over || L.stale), onPath = PK && PK.has(key), dimmed = (PK && !onPath) || gone, A = gone ? 0.4 : dimmed ? 0.6 : 1;
      c.globalAlpha = A;
      c.lineCap = 'round'; c.strokeStyle = C.bg; c.globalAlpha *= 0.85; c.lineWidth = lw + 5; path(); c.stroke(); c.globalAlpha = A;   // casing
      if(onPath){ c.strokeStyle = C.lo; c.globalAlpha = 0.28; c.lineWidth = lw + 8; path(); c.stroke(); c.globalAlpha = 1; }   // the way home from the system in focus
      if(S.lnMenu === key){ c.save(); c.strokeStyle = C.lo; c.globalAlpha = 0.35; c.lineWidth = lw + 9; path(); c.stroke(); c.restore(); }
      if(l.mass === 'critical' && !gone){ const ga = c.globalAlpha; c.strokeStyle = C.hi; c.globalAlpha = ga * 0.22; c.lineWidth = lw + 6; path(); c.stroke(); c.globalAlpha = ga; }
      c.strokeStyle = col; c.lineWidth = L.lf === 'lt1h' && !opt.solid ? Math.max(lw, 3) : lw;
      c.setLineDash(gone ? [2, 5] : opt.solid ? [] : WH_LN_DASH[L.lf] || []); c.lineCap = !opt.solid && L.lf === 'lt1h' ? 'round' : 'butt';
      path(); c.stroke(); c.setLineDash([]); c.lineCap = 'butt'; c.globalAlpha = 1;
      mids.push({l, q: whCurve(a, b)(0.5), L, gone, dimmed, key});
    }
    M.mkMids = mids;
    // the gauge on each line's middle, under the boxes: life left as a ring out of 24 h (a glow past 24 h), ship size in the middle, mass as the face's tint, Drifter rim
    if(opt.gauge) for(const m of mids){
      const {x, y} = m.q, k = Math.max(1, 0.9 / s), R = 10 * k, L = m.L;   // grows with the map, never under 8 px on screen
      const GA = m.gone ? 0.5 : 1; c.globalAlpha = GA;
      if(far){   // far out: a dot in the life colour
        const r = 4 / s; c.fillStyle = C.bg; c.beginPath(); c.arc(x, y, r + 1.5 / s, 0, 6.283); c.fill();
        if(L.long && !m.gone){ c.fillStyle = C.lo; c.globalAlpha = GA * 0.3; c.beginPath(); c.arc(x, y, r + 4 / s, 0, 6.283); c.fill(); c.globalAlpha = GA; }
        c.fillStyle = L.over || m.gone ? C.dim : L.f === null ? C.line : L.hrs <= 4.5 ? C.hi : L.hrs <= 16 ? C.mid : C.lo; c.beginPath(); c.arc(x, y, r, 0, 6.283); c.fill(); c.globalAlpha = 1; continue; }
      c.fillStyle = C.bg; c.beginPath(); c.arc(x, y, R, 0, 6.283); c.fill();
      if(opt.v2 && (m.l.mass === 'reduced' || m.l.mass === 'critical')){ c.fillStyle = rgba(m.l.mass === 'critical' ? C.hi : C.mid, m.l.mass === 'critical' ? 0.45 : 0.3); c.beginPath(); c.arc(x, y, R - 3.2 * k, 0, 6.283); c.fill(); }
      c.strokeStyle = C.line; c.globalAlpha *= 0.4; c.lineWidth = 2.5 * k; c.beginPath(); c.arc(x, y, R - 2 * k, 0, 6.283); c.stroke(); c.globalAlpha = GA;
      if(L.over || (opt.stale && L.stale)){ c.strokeStyle = C.hi; c.setLineDash([2 * k, 2.5 * k]); c.lineWidth = 1.6 * k; c.beginPath(); c.arc(x, y, R - 2 * k, 0, 6.283); c.stroke(); c.setLineDash([]); }
      else if(L.f !== null){ const f = opt.v2 ? L.f : LIFE_F[L.lf] || 1, hr = opt.v2 ? L.hrs : WH_LIFE_H[L.lf], rc = hr <= 4.5 ? C.hi : hr <= 16 ? C.mid : C.lo;
        if(L.long){ c.strokeStyle = C.lo; c.globalAlpha = GA * (L.dflt ? 0.12 : 0.25); c.lineWidth = 6 * k; c.beginPath(); c.arc(x, y, R + 1 * k, 0, 6.283); c.stroke(); c.globalAlpha = GA * 0.55; c.lineWidth = 1.2 * k; c.beginPath(); c.arc(x, y, R + 2.6 * k, 0, 6.283); c.stroke(); c.globalAlpha = GA; }   // more than 24 h left: a glow round the full ring
        c.strokeStyle = rc; c.lineWidth = 2.5 * k; c.lineCap = 'round'; if(L.dflt) c.globalAlpha = GA * 0.5; c.beginPath(); c.arc(x, y, R - 2 * k, -Math.PI / 2, -Math.PI / 2 + Math.max(0.35, f * 6.283)); c.stroke(); c.globalAlpha = GA; c.lineCap = 'butt'; }   // a default: faint
      if(m.l.dr){   // a Drifter hole: 095's pink diamond on the gauge's top-right edge, not a second ring (the owner 2026-12-12: "why would we use pink on a drifter connection then? wouldn't we just want the same lifespan colors for the ring?")
        const d = 4.2 * k, dx = x + R * 0.72, dy = y - R * 0.72; c.fillStyle = C.dr; c.strokeStyle = C.bg; c.lineWidth = 1.5 * k; c.beginPath(); c.moveTo(dx, dy - d); c.lineTo(dx + d, dy); c.lineTo(dx, dy + d); c.lineTo(dx - d, dy); c.closePath(); c.fill(); c.stroke(); }
      const t = SIZE_T[m.l.size] || '?'; c.font = `800 ${(t.length > 1 ? 7.5 : 8.5) * k}px ${font}`; c.fillStyle = C.text; c.textAlign = 'center'; c.fillText(t, x, y + 3 * k); c.textAlign = 'start';
      c.globalAlpha = 1;
    }
    whRtGlow(c, ctr, C);
    // ---- systems
    for(const [n, p] of M.P){
      const k = !whIsJ(n), sc0 = sysCol(n, C);
      if(M.group.has(n)){ c.strokeStyle = C.lo; c.lineWidth = 1.5; c.setLineDash([4, 3]); c.beginPath(); c.roundRect(p.x - 7, p.y - 7, WH_NW + 14, WH_NH + 14, 8); c.stroke(); c.setLineDash([]); }
      if(opt.r3){ r3Box(c, n, p, C, font, far, s, me, fo); continue; }
      const mk = whMk(n), sc = mk.st ? C.st[mk.st] : null;
      if(sc){ c.strokeStyle = sc; c.globalAlpha = 0.22; c.lineWidth = 6; c.beginPath(); c.roundRect(p.x - 1, p.y - 1, WH_NW + 2, WH_NH + 2, 6); c.stroke(); c.globalAlpha = 1; }
      c.save(); c.beginPath(); c.roundRect(p.x, p.y, WH_NW, WH_NH, 5); c.clip();
      c.fillStyle = C.panel; c.fillRect(p.x, p.y, WH_NW, WH_NH);
      if(far){ const g = c.createLinearGradient(p.x, p.y, p.x + WH_NW, p.y + WH_NH); g.addColorStop(0, rgba(sc0, 0.7)); g.addColorStop(1, rgba(sc0, 0.45)); c.fillStyle = g; c.fillRect(p.x, p.y, WH_NW, WH_NH); }
      else { const g = c.createLinearGradient(p.x, p.y, p.x + WH_NW * 0.85, p.y + WH_NH); g.addColorStop(0, rgba(sc0, 0.3)); g.addColorStop(1, rgba(sc0, 0));
        c.fillStyle = g; c.fillRect(p.x, p.y, WH_NW, WH_NH); c.fillStyle = sc0; c.fillRect(p.x, p.y, 3.5, WH_NH); }
      c.restore();
      c.strokeStyle = sc || rgba(sc0, 0.45); c.lineWidth = sc ? 2 : 1; c.beginPath(); c.roundRect(p.x, p.y, WH_NW, WH_NH, 5); c.stroke();
      if(n === fo && !far){ const x0 = p.x - 6, y0 = p.y - 6, x1 = p.x + WH_NW + 6, y1 = p.y + WH_NH + 6, Lb = 9; c.strokeStyle = C.text; c.lineWidth = 1.6; c.beginPath();
        for(const [x, y, dx, dy] of [[x0, y0, 1, 1], [x1, y0, -1, 1], [x0, y1, 1, -1], [x1, y1, -1, -1]]){ c.moveTo(x + dx * Lb, y); c.lineTo(x, y); c.lineTo(x, y + dy * Lb); }
        c.stroke(); }
      if(far){
        let fz = 10 / s, nm = whName(n); c.font = `700 ${fz}px ${font}`; const fw = c.measureText(nm).width; if(fw > WH_NW - 6){ fz = Math.max(7.5 / s, fz * (WH_NW - 6) / fw); c.font = `700 ${fz}px ${font}`; } while(nm.length > 3 && c.measureText(nm).width > WH_NW - 4) nm = nm.slice(0, -2) + '…';
        c.fillStyle = lum(mixHex(sc0, C.panel, 0.58)) > 0.2 ? '#0a0d10' : C.text; c.textAlign = 'center'; c.fillText(nm, p.x + WH_NW / 2, p.y + WH_NH / 2 + fz * 0.36); c.textAlign = 'start';
        if(n === me){ c.strokeStyle = C.lo; c.lineWidth = 3 / s; c.beginPath(); c.roundRect(p.x - 5 / s, p.y - 5 / s, WH_NW + 10 / s, WH_NH + 10 / s, 6 / s); c.stroke(); }
        const np = shPilotsAt(Number(n)).length;   // pilots: a dot with the count, a size you can read
        if(np){ const r = 7 / s, cx = p.x + WH_NW, cy = p.y; c.fillStyle = C.lo; c.beginPath(); c.arc(cx, cy, r, 0, 6.283); c.fill(); c.fillStyle = C.bg; c.font = `800 ${9 / s}px ${font}`; c.textAlign = 'center'; c.fillText(String(np), cx, cy + 3.2 / s); c.textAlign = 'start'; }
        continue; }
      if(mk.lock){ const lx = p.x + WH_NW - 14, ly = p.y + 5; c.strokeStyle = C.dim; c.fillStyle = C.dim; c.lineWidth = 1.2; c.beginPath(); c.arc(lx + 4, ly + 4.2, 2.4, Math.PI, 0); c.stroke(); c.fillRect(lx + 1, ly + 4.2, 6, 5); }
      c.fillStyle = C.text; c.font = `700 12px ${font}`; c.fillText(whName(n).slice(0, 15), p.x + 9, p.y + 14.5);
      c.font = `700 9px ${font}`; const ct = chipTxt(n), cw = c.measureText(ct).width + 8;
      c.fillStyle = sc0; c.beginPath(); c.roundRect(p.x + 9, p.y + 20, cw, 12, 3); c.fill();
      c.fillStyle = inkOn(sc0, C); c.fillText(ct, p.x + 13, p.y + 29.2);
      let x = p.x + 9 + cw + 5;
      const eff = k ? '' : whEff(n);
      if(eff){ effGlyph(c, eff, x + 5, p.y + 26, C.text); x += 13; c.fillStyle = C.dim; c.font = `600 10px ${font}`;
        let et = eff; while(et.length > 3 && x + c.measureText(et).width > p.x + WH_NW - 5) et = et.slice(0, -2) + '…'; c.fillText(et, x, p.y + 29.5); }
      else if(k){ const sk = whSecKey(n); c.fillStyle = C.dim; c.font = `600 10px ${font}`; c.fillText(sk === null ? 'k-space' : sk >= 5 ? 'Highsec' : sk > 0 ? 'Lowsec' : 'Nullsec', x, p.y + 29.5); }
      const tg = mk.tag ? mk.tag.toUpperCase() : ''; let tgW = 0; if(tg){ c.font = `700 9px ${font}`; tgW = c.measureText(tg).width + 10; }
      const stc = k ? '' : whStcSort(whStcOf(n).codes);
      if(stc){ let sx = p.x + 9; c.font = `700 9px ${font}`; c.fillStyle = C.dim; c.fillText('→', sx, p.y + 42.5); sx += 11;
        for(const code of stc.split(' ')){
          const kk = whStcKind(code), t = code === 'K162' ? 'exit' : itWhDestTxt(code)[0], d = IT_WH_TYPE[code], col = kk[0] === 's' && kk !== 'sp' ? IT_MAP_SEC[Number(kk.slice(1))] : O.ramp && RAMP[d] ? RAMP[d] : C[kk] || C.dim, tw = c.measureText(t).width + 8;
          if(sx + tw > p.x + WH_NW - 4 - (tgW ? tgW + 4 : 0)) break;
          c.globalAlpha = 0.2; c.fillStyle = col; c.beginPath(); c.roundRect(sx, p.y + 34, tw, 11, 3); c.fill(); c.globalAlpha = 1;
          c.fillStyle = col; c.fillText(t, sx + 4, p.y + 42.5); sx += tw + 3; } }
      if(tg){ const tx = p.x + WH_NW - tgW - 5, ty = p.y + WH_NH - 14; c.font = `700 9px ${font}`;
        c.globalAlpha = 0.2; c.fillStyle = sc || C.dim; c.beginPath(); c.roundRect(tx, ty, tgW, 11, 3); c.fill(); c.globalAlpha = 1; c.fillStyle = sc || C.text; c.fillText(tg, tx + 5, ty + 8.5); }
      if(n === me){ c.font = `800 9px ${font}`; const yw = c.measureText('YOU').width + 16, yx = p.x + 9, yy = p.y - 8;
        c.fillStyle = C.lo; c.beginPath(); c.roundRect(yx, yy, yw, 12, 6); c.fill();
        c.fillStyle = C.bg; c.beginPath(); c.moveTo(yx + 5, yy + 3.5); c.lineTo(yx + 9, yy + 6); c.lineTo(yx + 5, yy + 8.5); c.closePath(); c.fill();
        c.fillText('YOU', yx + 11, yy + 9.3); }
    }
    if(!far && !opt.r3) shDrawPilots(c, C, font);
    whRtOver(c, C, font);
    c.setTransform(dpr, 0, 0, dpr, 0, 0);
    if(opt.r3) r3Pilots(c, C, font, dpr);
    if(!opt.gauge) for(const m of mids) if(m.l.dr){ const x = (m.q.x - M.cam.x) * s, y = (m.q.y - M.cam.y) * s, r = 6; c.fillStyle = C.dr; c.strokeStyle = C.bg; c.lineWidth = 1.5; c.beginPath(); c.moveTo(x, y - r); c.lineTo(x + r, y); c.lineTo(x, y + r); c.lineTo(x - r, y); c.closePath(); c.fill(); c.stroke(); }
    if(opt.r3) M.ends = [];   // the owner 2026-12-12: "now that we're treating connections as their own entity, we can probably drop the \"wormhole\" symbols on the connections.": the IDs are in the gauge's hover card
    else whEndMarks(c, C, dpr, w, h);
    if(M.band){ const b = M.band, x = Math.min(b.x0, b.x1), y = Math.min(b.y0, b.y1); c.globalAlpha = 0.1; c.fillStyle = C.lo; c.fillRect(x, y, Math.abs(b.x1 - b.x0), Math.abs(b.y1 - b.y0)); c.globalAlpha = 1;
      c.strokeStyle = C.lo; c.lineWidth = 1; c.setLineDash([4, 3]); c.strokeRect(x, y, Math.abs(b.x1 - b.x0), Math.abs(b.y1 - b.y0)); c.setLineDash([]); }
    whMiniDraw(opt.r3 ? {...C, lo: C.dim, mid: C.dim, hi: C.dim} : O.ramp ? {...C, lo: RAMP.c2, mid: RAMP.c4, hi: RAMP.c6, sp: RAMP.c13} : C);
    const gs = box.querySelector('.wh-gsel'), gt = `${M.group.size} selected · drag one to move them all · click empty space or Esc to clear`; gs.hidden = !M.group.size; if(M.group.size && gs.textContent !== gt) gs.textContent = gt;
  }
  // ---- round 2: hover cards (in the page's own popover, .sh-pil), for a system and for a line's gauge
  function card(){ const box = whS.el.querySelector('.wh-box'); let pop = box.querySelector('.mk-card'); if(!pop){ pop = document.createElement('div'); pop.className = 'sh-pil mk-card'; pop.setAttribute('role', 'tooltip'); box.appendChild(pop); } return pop; }
  const row = (a, b) => `<div class="sh-pr"><span style="color:var(--text-dim);min-width:72px">${escapeHtml(a)}</span><span class="sh-pn">${b}</span></div>`;
  function sysCard(n){
    const mk = whMk(n), k = !whIsJ(n), h = homeOf(), D = h === null ? null : bfs(h).D, L = shPilotsAt(Number(n)), eff = k ? '' : whEff(n), stc = k ? '' : whStcSort(whStcOf(n).codes);
    const LL = whS.st.links.filter(l => l.a === n || l.b === n).map(lifeOf), gone = LL.filter(x => x.over || x.stale).length, live = LL.filter(x => !x.over && x.hrs !== null), soon = live.length ? live.reduce((a, b) => a.hrs < b.hrs ? a : b) : null;
    const holes = [`${LL.length}`, gone ? `${gone} probably gone` : '', soon ? `soonest: ${lifeWord(soon).replace(' left', '')}` : ''].filter(Boolean).join(' · ');
    return `<div class="sh-pilh">${escapeHtml(whName(n))}${mk.lock ? ' · locked' : ''}</div>` +
      row(k ? 'Security' : 'Class', escapeHtml(k ? whSecTxt(n) : whClsName(whCls(n)))) + (eff ? row('Effect', escapeHtml(eff)) : '') + (stc ? row('Statics', escapeHtml(stc)) : '') +
      (mk.st ? row('Status', escapeHtml(whStLabel(mk.st) + (mk.tag ? ' · ' + mk.tag : ''))) : '') +
      (D && D.has(n) && n !== h ? row('From home', `${D.get(n)} jump${D.get(n) === 1 ? '' : 's'}`) : n === h ? row('From home', 'this is home') : '') +
      row('Holes', escapeHtml(holes)) + (L.length ? row('Pilots', String(L.length)) : '') +
      `<div class="sh-pilf">click for its panel · right-click for its menu</div>`;
  }
  function lnCard(m){
    const l = m.l, L = m.L, ends = [l.a, l.b].map(n => { const sd = whSide(l, n); return sd && sd.sig ? `${escapeHtml(whName(n))}: ${escapeHtml([sd.sig, sd.type].filter(Boolean).join(' '))}` : ''; }).filter(Boolean);
    return `<div class="sh-pilh">${escapeHtml(whName(l.a))} ↔ ${escapeHtml(whName(l.b))}</div>` +
      row('Life', escapeHtml((L.dflt ? 'at most ' : '') + lifeWord(L).replace(/^about /, L.dflt ? '' : 'about ')) + (L.dflt ? `<br><span style="color:var(--text-dim)">default: ${escapeHtml(L.dflt)}, counted from when the connection was made ${Math.round((Date.now() - l.t) / 36e5 * 10) / 10} h ago</span>` : l.lt ? ` <span style="color:var(--text-dim)">(set ${Math.round((Date.now() - l.lt) / 36e5 * 10) / 10} h ago)</span>` : '')) +
      row('Mass', escapeHtml(l.mass ? {stable: 'stable', reduced: 'reduced (under half)', critical: 'critical (under 10%)'}[l.mass] : 'not set')) + row('Size', escapeHtml(SIZE_W[l.size] || 'not set')) +
      (l.dr ? row('Drifter', 'a Drifter hole') : '') + (ends.length ? row('IDs', ends.join('<br>')) : '') + `<div class="sh-pilf">right-click to edit</div>`;
  }
  function hover(ev){
    if(!O.cards || ev.buttons || whDraw === today) return; const cv = ev.currentTarget, r = cv.getBoundingClientRect(), q = {x: ev.clientX - r.left, y: ev.clientY - r.top}, M = whS.M, wpt = whToWorld(q.x, q.y);
    const n = whHit(wpt); let html = '';
    if(n !== null) html = sysCard(n);
    else if(M.mkMids && M.cam.s >= 0.45){ const R = 12 * Math.max(1, 0.9 / M.cam.s); const m = M.mkMids.find(m => Math.hypot(m.q.x - wpt.x, m.q.y - wpt.y) <= R); if(m) html = lnCard(m); }
    const pop = card(); if(!html){ pop.hidden = true; return; }
    const bp = whS.el.querySelector('.sh-pil:not(.mk-card)'); if(bp) bp.hidden = true; cv.title = '';
    if(pop.innerHTML !== html) pop.innerHTML = html; pop.hidden = false;
    const bw = cv.clientWidth, bh = cv.clientHeight; pop.style.left = Math.max(4, Math.min(q.x + 16, bw - pop.offsetWidth - 4)) + 'px'; pop.style.top = Math.max(4, Math.min(q.y + 12, bh - pop.offsetHeight - 4)) + 'px';
  }
  const DEF = {gauge: true, v2: true, solid: false, ramp: false, path: true, stale: true, cards: true, dflt: true, st: 'wemb'};
  const LOOKS = {today: () => today(), b1: () => mkDraw({gauge: true}), b2: () => mkDraw(O), b3: () => { const k = O.st; O.st = 'border'; mkDraw({...O, r3: true}); O.st = k; }, b4: () => mkDraw({...O, r3: true})};
  window.mkOpt = (o) => { Object.assign(O, o); whS.drawKey = ''; whPaint(true); };
  O = {...DEF};
  window.mkLook = (k) => { whDraw = LOOKS[k] || today; const p = whS.el.querySelector('.mk-card'); if(p) p.hidden = true; whS.drawKey = ''; whPaint(true); };
  window.mkReady.then(() => { const cv = whS.el.querySelector('.wh-box canvas'); cv.addEventListener('pointermove', hover); cv.addEventListener('pointerleave', () => { const p = whS.el.querySelector('.mk-card'); if(p) p.hidden = true; }); });
  window.mkLifeOf = lifeOf; window.mkPathKeys = pathKeys; window.mkEffGlyph = effGlyph;
})();
// mockup only: the look switch and the options, top centre
(function(){
  const bar = document.createElement('div');
  bar.style.cssText = 'position:fixed;top:8px;left:50%;transform:translateX(-50%);z-index:9999;display:flex;flex-wrap:wrap;justify-content:center;gap:4px;padding:4px;max-width:calc(100vw - 16px);background:var(--panel);border:1px solid var(--line);border-radius:8px;font:600 12px system-ui;color:var(--text)';
  const bs = 'min-height:32px;padding:0 10px;border-radius:6px;border:1px solid var(--line);background:var(--panel-2);color:var(--text);cursor:pointer';
  const L = [['today', 'Today'], ['b3', 'Round 3'], ['b4', 'Round 4']];
  const opts = document.createElement('span'); opts.style.cssText = 'display:flex;flex-wrap:wrap;gap:8px;align-items:center;padding:0 6px';
  for(const [k, t] of L){ const b = document.createElement('button'); b.type = 'button'; b.textContent = t; b.dataset.look = k; b.style.cssText = bs;
    b.onclick = () => { mkLook(k); for(const x of bar.querySelectorAll('[data-look]')) x.style.borderColor = x === b ? 'var(--cyan)' : 'var(--line)'; opts.style.opacity = k === 'b2' || k === 'b3' || k === 'b4' ? 1 : 0.35; stSel.disabled = k !== 'b4'; }; bar.appendChild(b); }
  for(const [k, t, on] of [['v2', 'Gauge v2', 1], ['solid', 'Solid lines', 0], ['ramp', 'Class ramp', 0], ['path', 'Way home', 1], ['stale', 'Probably gone', 1], ['cards', 'Hover cards', 1], ['dflt', 'Default life', 1]]){
    const lab = document.createElement('label'); lab.style.cssText = 'display:flex;gap:4px;align-items:center;min-height:32px;cursor:pointer';
    lab.innerHTML = `<input type="checkbox" data-opt="${k}"${on ? ' checked' : ''}>${t}`; lab.querySelector('input').onchange = (e) => mkOpt({[k]: e.target.checked}); opts.appendChild(lab); }
  const key = document.createElement('button'); key.type = 'button'; key.textContent = 'Key'; key.style.cssText = bs; bar.appendChild(key);
  const kp = document.createElement('div'); kp.className = 'sh-pil'; kp.hidden = true; kp.style.cssText = 'position:fixed;top:52px;left:50%;transform:translateX(-50%);z-index:9999;max-width:340px';
  kp.innerHTML = '<div class="sh-pilh">The gauge on each connection</div>' + [['Ring', 'life left: a full ring is 24 h; it drains as the hole ages (counted from when you set it)'], ['Glow', 'more than 24 h left (a 48 h hole)'], ['Ring colour', 'red under 4.5 h · amber under 16 h · cyan more'], ['Faint ring', 'a default: the hole\'s type (or its two classes) settles its lifetime; at most that, counted from when the connection was made; a life you set replaces it'], ['Grey ring', 'life not set, no default'], ['Red dashed ring', 'past its time, or found over 24 h ago with no life set: probably gone (line ghosted)'], ['Letter', 'ship size: S M L XL'], ['Face tint', 'mass: amber reduced, red critical (also the line colour)'], ['Pink diamond', 'a Drifter hole (the ring stays life)'], ['Far out', 'just a dot in the ring colour']].map(([a, b]) => `<div class="sh-pr"><span style="color:var(--text-dim);min-width:96px">${a}</span><span>${b}</span></div>`).join('') + '<div class="sh-pilf">Way home: the path from home to the system in focus glows; other lines step back.</div>';
  kp.insertAdjacentHTML('beforeend', '<div class="sh-pilh" style="margin-top:8px">Effect icons on the cards</div>' + Object.values(WH_EFF).map(e => `<div class="sh-pr"><canvas width="36" height="36" data-eff="${e}" style="width:18px;height:18px"></canvas><span>${e}</span></div>`).join(''));
  for(const cv of kp.querySelectorAll('canvas[data-eff]')){ const c = cv.getContext('2d'); c.scale(2, 2); c.translate(9, 9); c.scale(1.25, 1.25); window.mkEffGlyph(c, cv.dataset.eff, 0, 0, getComputedStyle(document.documentElement).getPropertyValue('--heading').trim() || '#eef2f4'); }
  document.body.appendChild(kp); key.onclick = () => { kp.hidden = !kp.hidden; kp.style.top = Math.round(bar.getBoundingClientRect().bottom + 6) + 'px'; kp.style.maxHeight = `calc(100vh - ${Math.round(bar.getBoundingClientRect().bottom + 12)}px)`; kp.style.overflow = 'auto'; kp.style.pointerEvents = 'auto'; };
  const stSel = document.createElement('select'); stSel.style.cssText = bs; stSel.title = 'Round 4: how a status shows';
  for(const [v, t] of [['shape', 'Status: Shapes'], ['beacon', 'Status: Beacon'], ['signal', 'Status: Signals'], ['wemb', 'Status: Wash + Emblem'], ['emblem', 'Status: Emblem'], ['zone', 'Status: Zones'], ['wash', 'Status: Wash'], ['border', 'Status: Border (round 3)']]){ const o = document.createElement('option'); o.value = v; o.textContent = t; stSel.appendChild(o); }
  stSel.value = 'wemb';   // the menu shows the option the page opens on
  stSel.onchange = () => mkOpt({st: stSel.value}); bar.insertBefore(stSel, key);
  bar.appendChild(opts); document.body.appendChild(bar);
  window.mkReady.then(() => bar.querySelector('[data-look="b4"]').click());
})();
