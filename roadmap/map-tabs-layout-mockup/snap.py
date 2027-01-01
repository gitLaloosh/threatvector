"""python3 -I snap2.py <mockup.html>: the build review's fixes, by clicks and drags. No network."""
import sys, os
from playwright.sync_api import sync_playwright
F='file://'+os.path.abspath(sys.argv[1]); SH=os.path.join(os.path.dirname(os.path.abspath(__file__)),'shots'); bad=[]; n=0
def ok(c,t):
    global n; n+=1
    if not c: bad.append(t); print('FAIL',t)
HEAD="""(o)=>{document.querySelectorAll('.pf-pilot .pf-name').forEach(e=>e.textContent='Aldrethiana von Castellmark III');const v=document.getElementById('profileFitV');v.textContent='Brutix Navy Issue blaster brawl';document.getElementById('profileFitL').dataset.l='lit';document.querySelector('#intelNearN .pf-vw').textContent='In system · 999+';document.querySelector('#intelNearN .pf-vn').textContent='999+';const w=document.getElementById('profileSw');w.hidden=false;w.textContent='▾';document.documentElement.style.paddingRight=innerWidth<600?'':'15px'; lyStep();}"""
with sync_playwright() as p:
    b=p.chromium.launch()
    def page(w,h):
        pg=b.new_page(viewport={'width':w,'height':h}); pg.errs=[]; pg.on('pageerror',lambda e:pg.errs.append((e.stack or str(e))[:300])); pg.goto(F); pg.wait_for_function('window.__MKREADY || window.__MKERR',timeout=60000); pg.wait_for_timeout(700)
        ok(not pg.evaluate('window.__MKERR||""'),f'{w} start {pg.evaluate("window.__MKERR||String()")}'); pg.evaluate("document.querySelector('#mockBar [data-hide]').click()"); return pg
    def st(pg,**k): pg.evaluate("async(k)=>{Object.assign(mk.S,k); await mk.show();}",k); pg.wait_for_timeout(250)
    def R(pg,s): return pg.evaluate("(s)=>{const e=document.querySelector(s); if(!e||!e.offsetWidth) return null; const r=e.getBoundingClientRect(); return [r.left,r.top,r.right,r.bottom].map(Math.round);}",s)
    apart=lambda a,c: a and c and (a[2]<=c[0] or c[2]<=a[0] or a[3]<=c[1] or c[3]<=a[1])
    for w in (360,390,600,700,799,820,1000,1079,1080,1118,1199,1200,1279,1280,1366,1499,1500,1600,1659,1660,1760,1909,1910,1920,2560):
        pg=page(w,800)
        for fl in ('off','on'):
            st(pg,fleet=fl,tab='wh' if fl=='on' else 'intel'); pg.evaluate(HEAD); pg.wait_for_timeout(80)
            r=pg.evaluate("""()=>{const k=[...document.querySelectorAll('.tabs > *')].filter(e=>e.offsetWidth&&getComputedStyle(e).position!=='absolute').map(e=>e.getBoundingClientRect()).sort((a,b)=>a.left-b.left);let o=0;for(let i=1;i<k.length;i++)if(k[i].left<k[i-1].right-1)o++;return [Math.round(document.getElementById('profile').getBoundingClientRect().right)-Math.round(document.querySelector('.tabs').getBoundingClientRect().right),o,document.querySelector('.build-tag').offsetWidth>0,document.getElementById('refreshCacheBtn').offsetWidth>0]}""")
            ok(r[0]<=0 and not r[1],f'{w} fleet {fl}: the header fits {r}'); ok(r[2] and r[3],f'{w} fleet {fl}: version and refresh are somewhere {r}')
        ok(not pg.errs,f'{w} errors {pg.errs[:2]}'); pg.close()
    for w,h in ((1920,911),(1118,1273),(1280,720),(1440,800),(2560,1300)):
        pg=page(w,h); st(pg,only='on',note='warn')
        for op in (False,True):
            if pg.evaluate('ly.open')!=op: pg.click('.ly-tick'); pg.wait_for_timeout(250)
            q={k:R(pg,s) for k,s in (('mt','.ly-mt'),('note','.it-map-box > .it-rp-note'),('feed','.it-feedcol'),('leg','.it-map-box .ly-lb2'))}
            ks=list(q); ok(all(apart(q[a],q[c]) for i,a in enumerate(ks) for c in ks[i+1:]),f'{w} feed {"open" if op else "shut"}: match count, note, Feed and legend button apart {q}')
            M=R(pg,'.it-map-box'); mid=lambda r:(r[0]+r[2])/2; ok(abs(mid(q['mt'])-mid(M))<3 and abs(mid(q['note'])-mid(M))<3 and q['mt'][1]-M[1]<(60 if w>600 else 130) and q['note'][3]-M[1]<=max((M[3]-M[1])/3,260) and q['mt'][3]<=q['note'][1],f'{w} match count centred at the top, the note under it in the upper third {q} {M}')
            ok(all(apart(q[x],R(pg,s)) for x in ('mt','note') for s in ('.it-map-box .ly-st','.it-rp-search','.it-map-zoom','#intelPanel .it-head')),f'{w} both clear of the top row')
            hit=pg.evaluate("()=>{const r=document.querySelector('button.it-map-mt').getBoundingClientRect();return !!document.elementFromPoint(r.left+r.width/2,r.top+r.height/2).closest('button.it-map-mt')}"); ok(hit,f'{w} the match count can be pressed')
            if w==1920: pg.screenshot(path=f'{SH}/v2_match_{"open" if op else "shut"}.png')
        ok(pg.inner_text('.it-map-rail .it-map-fbd')=='1',f'{w} the Filters button says 1'); st(pg,only='off',note='off')
        for s,c,nm in (('[data-ly-f]','.it-map-fbtns','filters'),('[data-it-ny]','#itNearCol','near')):
            pg.click(s); pg.wait_for_timeout(250); c0=R(pg,c)
            if not pg.evaluate('ly.open'): pg.click('.ly-tick'); pg.wait_for_timeout(200)
            for up in (0,150,4000):
                t=R(pg,'.ly-tick'); x=t[0]+300; y=t[1]+15; pg.mouse.move(x,y); pg.mouse.down(); pg.mouse.move(x,max(y-up,5),steps=6); pg.mouse.up(); pg.wait_for_timeout(200)
                if not pg.evaluate('ly.open'): pg.click('.ly-tick'); pg.wait_for_timeout(200)
                f=R(pg,'.it-feedcol'); ok(apart(R(pg,c),f) and R(pg,c)==c0,f'{w} {nm}: beside the Feed at any height, its own size unchanged {R(pg,c)} {c0} {f}')
                if w in(1920,1280) and up==150: pg.screenshot(path=f'{SH}/v2_{nm}_{w}.png')
            print(w,nm,'feed width',f[2]-f[0],'height',f[3]-f[1]); pg.evaluate('ly.h=LY_H; lyAll()'); pg.click(s); pg.wait_for_timeout(250); ok(R(pg,'.it-feedcol')[0]-R(pg,'.it-map-box')[0]<50,f'{w} {nm} shut: the Feed is full width again')
        v0=pg.evaluate('itm.view.ty'); pg.evaluate('itMapCenter()'); y=pg.evaluate('itm.P[2*itm.home+1]*itm.view.k+itm.view.ty'); H=pg.evaluate('itm.H'); ok(y<H-348,f'{w} center on me: above the open Feed {y} {H}')
        pg.evaluate("ly.h=itm.H-60; lyAll(); itMapCenter()"); y=pg.evaluate('itm.P[2*itm.home+1]*itm.view.k+itm.view.ty'); ok(abs(y-H/2)<1,f'{w} hardly any map left: the middle'); pg.evaluate('ly.h=LY_H; lyAll()'); pg.click('.ly-tick')
        for s,txt,bar in (('perm','Allow reading',1),('fail','INTEL-02',1),('here','moved here',0),('closed','Intel off',0)):
            for tb in ('intel','wh'):
                st(pg,st=s,tab=tb); ok(txt in pg.inner_text('.ly-warn' if bar else ('.it-map-box' if tb=='intel' else '.wh-topl')+' .ly-st') and bool(pg.is_visible('.ly-warn'))==bool(bar),f'{w} {s} {tb}')
        ok(not pg.errs,f'{w} errors {pg.errs[:2]}'); pg.close()
    for w in (390,600,700,1000,1079,1080,1118,1279,1280,1440,1920):
        pg=page(w,800); 
        for s in ('ok','new'):
            st(pg,tab='wh',map='long',st=s,**({'intel':'on'} if s=='ok' else {})); a,c=R(pg,'.wh-topl .ly-st'),R(pg,'.wh-ctl'); ok(apart(a,c),f'{w} {s} wh: a long map name, the label clear of the toolbar {a} {c}')
        pg.screenshot(path=f'{SH}/v2_wh_{w}.png'); pg.close()
    for w,h in ((390,780),(700,900),(1000,900),(1280,600),(1366,625),(1920,600),(1920,911)):
        pg=page(w,h)
        for s in ('ok','tab'):
            for tb in ('intel','wh'): st(pg,st=s,tab=tb,**({'intel':'on'} if s=='ok' else {})); d=pg.evaluate('document.documentElement.scrollHeight-innerHeight'); ok(d<=0,f'{w}x{h} {s} {tb}: no scrolling {d}')
        pg.close()
    for w,h in ((1920,911),(1280,720),(820,1000),(390,780),(360,740)):
        pg=page(w,h); st(pg,only='on',note='warn'); q=[R(pg,x) for x in ('.ly-mt','.it-map-box > .it-rp-note','.it-map-box .ly-st','.it-rp-search','.it-map-zoom','#intelPanel .it-head','.it-map-rail')]; M=R(pg,'.it-map-box'); ok(all(apart(q[i],q[j]) for i in (0,1) for j in range(7) if i!=j) and q[1][2]<=M[2] and q[1][0]>=M[0],f'{w} top: nothing overlaps {q}')
        ok(R(pg,'#profile')[2]<=w and pg.evaluate('lyFits()'),f'{w} the header still fits with both on')
        x0=R(pg,'.ly-mt .ar:last-child'); seen=[]
        for i in range(8): pg.click('.ly-mt .ar:last-child'); pg.wait_for_timeout(60); seen.append(pg.inner_text('.ly-mt .it-map-mt'))
        ok(len(set(seen))==7 and seen[7]==seen[0] and '1 of 7' in seen[0] and R(pg,'.ly-mt .ar:last-child')==x0,f'{w} next: every match once, round again, the arrow stays under the pointer {seen}')
        pg.click('.ly-mt .ar:first-child'); pg.wait_for_timeout(60); ok('7 of 7' in pg.inner_text('.ly-mt .it-map-mt'),f'{w} previous goes back')
        pg.click('.ly-mt .ar:last-child'); pg.click('.ly-mt .ar:last-child'); pg.click('.ly-mt .ar:last-child'); pg.screenshot(path=f'{SH}/v4_{w}.png')
        st(pg,tab='wh',map='long'); q=[R(pg,x) for x in ('.wh-box > .it-rp-note','.wh-topl .wh-mapb','.wh-ctl','.wh-topl .ly-st','.wh-rail')]; ok(all(apart(q[0],x) for x in q[1:]),f'{w} wormholes, a long map name: the note is clear {q}'); ok(R(pg,'#profile')[2]<=w and R(pg,'.ly-sw')[2]<=w and pg.evaluate('lyFits()'),f"{w} in a wormhole: the header fits {R(pg,'#profile')} step {pg.evaluate('lyN')}"); pg.screenshot(path=f'{SH}/v4w_{w}.png'); st(pg,tab='intel',only='off',note='off',map='short')
        pg.click('[data-ly-f]'); pg.wait_for_timeout(200)
        L=lambda: pg.evaluate("()=>{const f=document.querySelector('.it-map-fn'),r=f.getBoundingClientRect();return [f.dataset.k,Math.round(r.top+r.height/2),r.left,r.right,f.textContent,getComputedStyle(f).visibility]}")
        Y=lambda k: pg.evaluate("(k)=>{const r=document.querySelector(`[data-im-f=\"${k}\"]`).getBoundingClientRect();return Math.round(r.top+r.height/2)}",k)
        if w>600:
            for k in ('region','kills','hub'):
                pg.hover(f'[data-im-f="{k}"]'); pg.wait_for_timeout(120); q=L(); ok(q[0]==k and abs(q[1]-Y(k))<3 and q[3]<=w and pg.evaluate("(k)=>IT_MAP_FILTERS.find(f=>f.k===k).name",k) in q[4],f'{w} hover {k}: the line is beside it and names it {q}'); ok(pg.evaluate("(k)=>{const b=document.querySelector(`[data-im-f=\"${k}\"]`);return !b.title&&!!b.getAttribute('aria-label')&&!!b.getAttribute('aria-description')}",k),f'{w} {k}: no second tooltip, still described')
            if w==1920: pg.screenshot(path=f'{SH}/v3_hover.png')
            pg.keyboard.press('Tab'); pg.evaluate("document.querySelector('[data-im-f=\"jumps\"]').focus()"); pg.wait_for_timeout(120); ok(L()[0]=='jumps',f'{w} keyboard focus {L()}'); pg.mouse.move(w-300,h-200)
        pg.click('[data-im-f="reports"]'); pg.wait_for_timeout(150); q=L(); ok(q[0]=='reports' and 'eport' in q[4],f'{w} pressed: the line is the pressed filter {q}'); pg.evaluate('document.activeElement.blur()')
        ok(not pg.errs,f'{w} name line errors {pg.errs[:2]}'); pg.close()
    for w,h in ((2249,1266),(1920,911),(1000,900),(390,780)):
        pg=page(w,h); l,k=R(pg,'.hero-brand'),R(pg,'#profileEve'); ok(abs((l[1]+l[3])-(k[1]+k[3]))<=2 and (w<600 or abs((l[3]-l[1])-(k[3]-k[1]))<=1),f'{w} the logo is as tall as the bar\'s buttons and level with them {l} {k}')
        for tb in ('Intel','Wh','Dscan','Group','Pilot','Fit'):
            pg.evaluate("(t)=>document.getElementById('tabBtn'+t).click()",tb); pg.wait_for_timeout(200); f=pg.evaluate("()=>{const r=document.getElementById('siteFoot').getBoundingClientRect(),p=[...document.querySelectorAll('.tab-panel')].find(e=>e.offsetWidth).getBoundingClientRect();return [Math.round(r.bottom),Math.max(innerHeight,document.documentElement.scrollHeight),Math.round(r.top-p.bottom),Math.round(p.left),Math.round(r.left),Math.round(p.right-r.right)]}")
            ok(abs(f[0]-f[1])<=2 and -1<=f[2]<=20 and f[3]==f[4] and f[5]==0,f'{w} {tb}: the footer at the foot, the tab as wide as the header {f}')
        pg.close()
    for w,h in ((1920,911),(390,780)):
        pg=page(w,h); st(pg,note='on'); ok(pg.is_visible('.it-map-box > .it-rp-note') and '3-DMQT' in pg.inner_text('.it-map-box > .it-rp-note'),f'{w} the announcement shows'); pg.wait_for_timeout(8600); ok(not pg.is_visible('.it-map-box > .it-rp-note'),f'{w} sent: gone by itself')
        st(pg,note='off'); st(pg,note='warn'); pg.wait_for_timeout(8600); ok(pg.is_visible('.it-map-box > .it-rp-note'),f'{w} a problem stays'); pg.screenshot(path=f'{SH}/v5_{w}.png'); pg.click('.it-map-box > .it-rp-note .x-close'); ok(not pg.is_visible('.it-map-box > .it-rp-note'),f'{w} closes'); pg.close()
    pg=page(2249,1266); st(pg,fleet='on'); pg.click('#tabBtnFleet'); pg.hover('#tabBtnFit'); pg.wait_for_timeout(250); q=pg.evaluate("()=>['Intel','Fit','Fleet'].map(i=>{const e=document.getElementById('tabBtn'+i);return [Math.round(e.getBoundingClientRect().bottom),getComputedStyle(e).borderBottomColor]})"); ok(q[0][0]==q[2][0] and q[1][1]!=q[2][1] and 'no fleet' in pg.inner_text('#fleetPanel'),f'Fleet: its line level with the others, a hovered tab not marked as the one in front {q}'); pg.screenshot(path=f'{SH}/v6_fleet.png',clip={'x':0,'y':0,'width':1100,'height':200}); pg.close()
    for w in (390,700,1118,1280):
        pg=page(w,900); pg.click('.tab-more'); pg.wait_for_timeout(150); q=R(pg,'.tab-more-panel'); ok(q and q[0]>=0 and q[2]<=w,f'{w} the tabs menu opens inside the window {q}')
        pg.click('.tab-more-panel [data-tm=tabBtnFit]'); pg.wait_for_timeout(300); ok(pg.evaluate("document.getElementById('tabBtnFit').classList.contains('active') && document.getElementById('tabBtnFit').offsetWidth>0"),f'{w} a tab picked there comes to the front and shows'); pg.close()
    for w,h in ((390,780),(700,900),(820,1000)):
        pg=page(w,h)
        for s,c in (('[data-it-ny]','#itNearCol'),('[data-ly-f]','.it-map-fbtns')):
            pg.click(s); pg.wait_for_timeout(250); q,f=R(pg,c),R(pg,'.it-feedcol'); ok(q and not pg.evaluate('ly.open') and (c!='#itNearCol' or apart(q,f)),f'{w} {s}: open, the Feed is only its bar {q} {f}')
            pg.click('.ly-tick'); pg.wait_for_timeout(250); ok(pg.evaluate('ly.open') and not R(pg,c),f'{w} {s}: opening the Feed shuts it')
        ok(pg.evaluate('document.documentElement.scrollWidth<=innerWidth'),f'{w} no sideways scroll'); ok(not pg.errs,f'{w} errors {pg.errs[:2]}'); pg.close()
    pg=page(1000,900)
    for w,h in ((2240,1260),(1118,1273),(1920,911),(1300,800),(700,900),(390,780),(1920,911)):
        pg.set_viewport_size({'width':w,'height':h}); pg.wait_for_timeout(700); pg.wait_for_function('window.__MKREADY'); pg.wait_for_timeout(700)
        if w>=390:
            a,t,g,pr,m=R(pg,'.hero-brand'),R(pg,'.tabs'),R(pg,'.bg-gauge'),R(pg,'#profile'),R(pg,'.it-map-box'); ok(apart(a,g) and apart(a,t) and apart(a,pr) and abs(pr[2]-m[2])<3 and m[3]<h and m[1]<70,f'resized to {w}: header in place {a} {t} {g} {pr} {m}')
        else: ok(pg.evaluate("!document.querySelector('.ly-st')||getComputedStyle(document.querySelector('.ly-tick')||document.body).display!=='flex'"),f'resized to {w}: old layout')
    pg.close()
    pg=page(1920,911); st(pg,fleet='on'); pg.screenshot(path=f'{SH}/v2_fleet.png'); pg.close(); b.close()
print(n,'checks,',len(bad),'failed')
