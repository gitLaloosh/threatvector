// Connection line menu mockup data: six of CCP's own J-code wormhole systems (the first in the page's table), five connections, one per look:
// not set; < 16 h set 8 h ago (now < 12 h: long dashes); end of life; under an hour; a Drifter hole; mass and size vary so every line looks different.
(function(){
  const T = whTable(), S = []; for(const id of T.at.keys()){ if(S.length >= 6) break; if(/^J\d{6}$/.test(whName(id))) S.push(id); }
  switchTab('wh');
  const t = Date.now();
  for(const id of S) whAddSys(id, t);
  const L = [[0, 1, {}], [1, 2, {life: 'lt16h', lt: t - 8 * 3600e3, mass: 'reduced', size: 'large'}], [1, 3, {life: 'eol', mass: 'critical', size: 'medium'}],
             [3, 4, {life: 'lt1h', size: 'small'}], [2, 5, {dr: true, size: 'xl', mass: 'stable'}]];
  for(const [i, j, p] of L) Object.assign(whAddLink(S[i], S[j], t), p);
  const l0 = whLinkOf(S[1], S[2]); whEndSet(l0, S[1], 'ABC-123', 'K162'); whEndSet(l0, S[2], 'XYZ-789', '');
  const at = [[0, 0], [300, 0], [620, -130], [620, 150], [960, 190], [960, -170]];   // spread out so each line's look is easy to see
  S.forEach((id, i) => { whS.st.pos[id] = at[i]; });
  whSave(); whEndSave(); whS.drawKey = ''; whPaint(true);
  window.mkSys = S;
})();
