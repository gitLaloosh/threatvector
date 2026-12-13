// Shattered systems mockup (research session 2026-12-12, research note claude/roadmap/wh-shattered-research.md). The owner's answers:
// "Purple bar (Recommended)" (shattered C1-C6 drawn with the specials' purple bar and class word), Thera "No mark (Recommended)",
// a default size S on connections touching a C13 "Yes". Loaded after data.js, before looks_sh.js (patched by patch_sh.py).
// Mockup only: shattered C1-C6 are found from their six constellations; the build reads INTEL_WH.sh (CCP's planets, the note's section 7).
(function(){
  const SH_CONS = new Set(['A-C00325', 'B-C00326', 'C-C00327', 'D-C00328', 'E-C00329', 'F-C00330']);
  let SET = null;
  const shSet = () => { if(SET) return SET; const T = whTable(); SET = new Set(); T.ids.forEach((id, i) => { if(SH_CONS.has(T.cons[T.con[i]])) SET.add(id); }); return SET; };
  window.mkShattered = (id) => { id = Number(id); return whIsJ(id) && (whClsData(id) === 'c13' || shSet().has(id)); };   // Thera has no mark (the owner)
  window.mkSmallOnly = (l) => whClsData(l.a) === 'c13' || whClsData(l.b) === 'c13';   // every hole in or out of a C13 is small-ship
  window.mkShLine = (id) => !window.mkShattered(id) ? '' : whClsData(id) === 'c13' ? 'frigates and destroyers only · no structures' : 'no structures · extra k-space static · ice and rich ore';
  // the System panel (a phone has no hover card): a "Shattered" row after Constellation / region, in the panel's own .wh-kv
  const sum = whSumHtml;
  whSumHtml = function(n){ const h = sum(n), t = window.mkShLine(n); return t ? h.replace(/(<div class="wh-kv"><span>Constellation \/ region<\/span><b>[^<]*<\/b><\/div>)/, `$1<div class="wh-kv"><span>Shattered</span><b>${escapeHtml(t)}</b></div>`) : h; };
  window.mkReady = window.mkReady.then(async (S) => {
    const T = whTable(), first = (cons, eff) => { for(let i = 0; i < T.ids.length; i++) if(T.cons[T.con[i]] === cons && (eff === undefined || whEff(T.ids[i]) === eff)) return T.ids[i]; return null; };
    S.shc4 = first('D-C00328', ''); S.shc5 = first('E-C00329', 'Red Giant');
    const t = Date.now(), H = 3600e3;
    for(const k of ['shc4', 'shc5']) if(S[k]) whAddSys(S[k], t);
    const L = [['c2', 'shc4', {size: 'large'}, t - 1 * H], ['shc4', 'khome', {size: 'large', life: 'lt16h', lt: t - 1 * H}], ['c6b', 'shc5', {size: 'xl'}, t - 2 * H],
      ['c13', 'ns', {}, t - 1 * H]];   // no size set: the gauge reads a faint S (default)
    for(const [a, b, p, t0] of L) if(S[a] && S[b]) Object.assign(whAddLink(S[a], S[b], t0), p);
    whSave(); whS.drawKey = ''; whPaint(true); whFit(); whPaint(true);
    console.log('shattered', JSON.stringify({shc4: S.shc4 && whName(S.shc4), shc5: S.shc5 && whName(S.shc5), c13: whName(S.c13)}));
    return S;
  });
})();
