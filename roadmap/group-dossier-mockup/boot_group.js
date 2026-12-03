(() => {
  const wait = (f, ms = 20000) => new Promise((res, rej) => { const t0 = Date.now(); const k = () => { let v; try{ v = f(); }catch(e){ v = null; } if(v) res(v); else if(Date.now() - t0 > ms) rej(new Error('timeout')); else setTimeout(k, 100); }; k(); });
  (async () => { try{
    await wait(() => document.querySelector('#tabBtnGroup'));
    await window.__gdOpen({kind: 'alliance', id: 99300001}, null);
    window.__MKREADY = true;
  }catch(e){ window.__MKERR = String(e && e.stack || e); } })();
})();
