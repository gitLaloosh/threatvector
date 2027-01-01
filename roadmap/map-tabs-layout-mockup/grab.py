# Draws one analyzer tab with the page checks' made-up data and keeps its HTML: grab.py <dscan|group|pilot|fleet|fit>
import sys,re,json,base64
C='../../tools/page_checks/'; sys.path[:0]=[C,C+'..']
what=sys.argv[1]; HT='../../index.html'; sys.argv=['x',HT]
from playwright.sync_api import sync_playwright
def pre(f,stop,subs=()):
    s=open(C+f,encoding='utf-8').read(); i=s.index(stop); s=s[:i]
    for a,b in subs: assert s.count(a)>=1,a; s=s.replace(a,b)
    g={'__file__':C+f,'__name__':'pre'}; exec(compile(s,f,'exec'),g); return g
PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==')
TAB={'dscan':'#tabDscan','group':'#tabGroup','pilot':'#tabPilot','fleet':'#tabFleet','fit':'#tabFit'}[what]
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]; ctx=b.new_context(bypass_csp=True,viewport={'width':2249,'height':1266}); ctx.on('page',lambda q:q.on('pageerror',lambda e:errs.append(str(e)[:200])))
    def imgs(): ctx.route(re.compile(r'https://images\.evetech\.net/.*'),lambda r:r.fulfill(status=200,content_type='image/png',body=PNG))
    if what=='dscan':
        g=pre('list_caps_check.py','COLS = ',[('range(80)','range(22)'),('range(40)','range(14)'),('range(30)','range(9)')]); ctx.add_init_script(g['INIT']); g['M'].route(ctx); imgs(); pg=ctx.new_page(); pg.goto('file://'+HT); pg.wait_for_timeout(600)
        pg.click('#tabBtnDscan'); pg.fill('#localInput','\n'.join(g['LOCAL'])); pg.fill('#dscanInput',g['SCAN']); pg.click('#analyzeBtn'); pg.wait_for_selector('.sa-cols .sa-col',timeout=120000); pg.wait_for_selector('#scanRail:not([hidden]) .sr-row',timeout=120000); pg.wait_for_timeout(2500)
        for k in 'hn': pg.evaluate("(k)=>{const s=document.querySelector(`.sa-col[data-sa-col=\"${k}\"] details.sa-g:not([open]) > summary`); if(s) s.click();}",k); pg.wait_for_timeout(600)
    elif what=='group':
        g=pre('group_analyzer_check.py','\ndef s_main('); g['routes'](ctx); imgs(); pg=ctx.new_page(); pg.goto('file://'+HT+'#alliance=%d'%g['ALLY']); g['ready'](pg); pg.wait_for_timeout(2500); print([x for x in pg.evaluate("()=>[...document.querySelectorAll('#groupDossier [aria-expanded]')].map(e=>e.className+'|'+JSON.stringify({...e.dataset}))")][:6])
    elif what=='pilot':
        g=pre('dossier_fights_check.py','\ndef s_war(',[("'Mk War Pilot'","'Corin Ashvale'")]); g['routes'](ctx); imgs(); pg=ctx.new_page(); pg.goto('file://'+HT); g['analyze'](pg,'Corin Ashvale'); pg.click('#pilotDossier button.pd-row:has-text("Curse")'); pg.wait_for_timeout(300); g['idle'](pg); pg.click(f'#pilotDossier [data-pd-exp="{g["B"]["Svipul"]}"]'); pg.wait_for_timeout(5000)
    elif what=='fleet':
        g=pre('fleet_vs_check.py','\nwith sync_playwright()'); M=g['M']; M.route(ctx); imgs(); pg=ctx.new_page(); pg.goto('file://'+HT); pg.evaluate("(s)=>localStorage.setItem('dscanSide',JSON.stringify(s))",g['SIDE']); pg.reload(); pg.wait_for_timeout(500)
        pg.click('#tabBtnPilot'); pg.fill('#pilotName',g['ORLA']); pg.click('#fitBtn'); pg.wait_for_timeout(300); g['idle'](pg); pg.click(f'#pilotDossier [data-pd-exp="{M.byname["Curse"]}"]'); pg.wait_for_timeout(500); pg.click(f'[data-pd-fleet="{M.FLEET_KILL}"]'); pg.wait_for_timeout(300); g['fleet_done'](pg); pg.wait_for_timeout(1500)
    else:
        from esi_from_sde import route_all
        V=re.search(r'VEXOR = """(.*?)"""',open(C+'my_ship_check.py').read(),re.S)[1]; pg=ctx.new_page(); route_all(pg); pg.route(re.compile(r'https://images\.evetech\.net/.*'),lambda r:r.fulfill(status=200,content_type='image/png',body=PNG)); pg.goto('file://'+HT); pg.wait_for_timeout(600); pg.click('#tabBtnFit'); pg.fill('#fitAnalyzerInput',V); pg.click('#fitAnalyzerBtn'); pg.wait_for_timeout(8000)
    h=pg.evaluate("""(s)=>{const t=document.querySelector(s);t.querySelectorAll('input').forEach(e=>{if(e.type==='checkbox'||e.type==='radio')e.toggleAttribute('checked',e.checked);else e.setAttribute('value',e.value)});t.querySelectorAll('textarea').forEach(e=>{e.textContent=e.value});t.querySelectorAll('select').forEach(e=>[...e.options].forEach(o=>o.toggleAttribute('selected',o.selected)));return {h:t.innerHTML,canvas:t.querySelectorAll('canvas').length,ht:t.scrollHeight}}""",TAB)
    src=sorted(set(re.sub(r'\d+','N',x) for x in re.findall(r'https://images\.evetech\.net/[^"?]*',h['h'])))
    # a made-up id could be a real character's or group's picture: an emblem of our own instead
    em=lambda m:'src="data:image/svg+xml,'+"%%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%%3E%%3Crect width='32' height='32' fill='%%231d2830'/%%3E%%3Cpath d='M16 5 27 16 16 27 5 16z' fill='hsl(%d 45%%25 55%%25)'/%%3E%%3C/svg%%3E\""%(int(m[1])*47%360)
    t=re.sub(r'src="https://images\.evetech\.net/(?:characters|corporations|alliances)/(\d+)/[^"]*"',em,h['h'])
    open(f'snap/{what}.html','w',encoding='utf-8').write(t); pg.screenshot(path=f'snap/{what}.png'); print(what,len(t),'canvas',h['canvas'],'height',h['ht'],src,errs[:2]); b.close()
