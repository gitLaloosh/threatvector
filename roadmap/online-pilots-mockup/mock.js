// Delivery 1 mockup data: made-up pilots ("Mk …") on CCP's own wormhole systems (picked by class from the page's table, nobody in them).
// Shown on your own map: the count on a box, the mouse-over list and the System panel's Pilots here work the same on a shared map.
(function(){
  const pick = () => { const T = whTable(), out = []; for(const id of T.at.keys()){ if(out.length >= 4) break; out.push(id); } return out; };
  const S = pick();
  const P = [
    {id: 90000101, name: 'Mk Alpha', on: true},  {id: 90000102, name: 'Mk Bravo', on: true},  {id: 90000103, name: 'Mk Charlie', on: null},
    {id: 90000104, name: 'Mk Delta', on: true},  {id: 90000105, name: 'Mk Echo', on: false},  {id: 90000106, name: 'Mk Foxtrot', on: null},
    {id: 90000107, name: 'Mk Golf', on: null},   {id: 90000108, name: 'Mk Hotel', on: false}, {id: 90000109, name: 'Mk India', on: true}
  ];
  const where = [0, 0, 0, 0, 0, 1, 1, 2, 2];   // five pilots in the first system, two in the second, two in the third, none in the fourth
  window.mkPilots = () => P.map((p, i) => ({...p, sys: S[where[i]]}));
  shMyPilots = () => window.mkPilots();
  try{ localStorage.removeItem('tvWhPilAll'); }catch(e){}
  switchTab('wh');
  const t = Date.now();
  for(const id of S) whAddSys(id, t);
  whAddLink(S[0], S[1], t); whAddLink(S[1], S[2], t); whAddLink(S[1], S[3], t);
  whSave(); whS.drawKey = ''; whPaint(true);
  window.mkSys = S;
})();
