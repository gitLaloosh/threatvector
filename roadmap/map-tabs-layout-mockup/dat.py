from playwright.sync_api import sync_playwright
import re,base64,sys
PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==')
T=['Dscan','Group','Pilot','Fleet','Fit']
with sync_playwright() as p:
    b=p.chromium.launch()
    for w,h in ((2249,1266),(1920,911),(1280,800),(390,800)):
        pg=b.new_page(viewport={'width':w,'height':h}); er=[]; pg.on('pageerror',lambda e:er.append(str(e)[:150])); pg.route(re.compile('^https?://'),lambda r:r.fulfill(status=200,content_type='image/png',body=PNG) if 'images' in r.request.url else r.abort()); pg.goto('file://map_tabs_mockup.html'); pg.wait_for_function('window.__MKREADY'); pg.wait_for_timeout(700); pg.evaluate("document.getElementById('mockBar').style.display='none'")
        for t in T:
            pg.evaluate("(t)=>switchTab(t)",t.lower()); pg.wait_for_timeout(250)
            for m in (('full','mid') if w>1500 else ('full',)):
                pg.evaluate("(m)=>{document.body.dataset.lyW=m}",m); pg.wait_for_timeout(150)
                q=pg.evaluate("""(t)=>{const T=document.getElementById('tab'+t),W=document.documentElement.clientWidth,f=document.querySelector('.site-foot').getBoundingClientRect(),r=T.getBoundingClientRect();const o=[...T.querySelectorAll('.mk-snap, .mk-snap *')].filter(e=>{const x=e.getBoundingClientRect();return x.width&&x.right>W+1}).slice(0,3).map(e=>e.className||e.tagName);return [W,document.documentElement.scrollWidth,Math.round(r.height),Math.round(f.top-r.bottom),Math.round(f.bottom+scrollY),document.documentElement.scrollHeight,o]}""",t); print(w,t,m,q)
                pg.screenshot(path=f'snap/s_{w}_{t}_{m}.png',full_page=True)
        print(w,er[:3]); pg.close()
    b.close()
