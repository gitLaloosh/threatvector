"""Builds Claude outputs/admin_dash_mockup.html from the built admin.html (build queue 096; roadmap/admin-dash-plan.md section 13).

    python3 -I roadmap/admin-dash-mockup/build_ad.py [out.html]

The page standalone: its policy out, the icon inlined, the live server assumed, stand-ins for the Threat Vector tab (BroadcastChannel) and the
server's /admin (fetch), and a MOCKUP bar to switch between made-up answers. Nothing reaches a server.
"""
import re, sys, os, base64
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'Claude outputs', 'admin_dash_mockup.html')
html = open(os.path.join(ROOT, 'admin.html'), encoding='utf-8').read()
html, n = re.subn(r'<meta http-equiv="Content-Security-Policy"[^>]*>\s*', '', html, count=1)
assert n == 1, 'CSP meta not found'
icon = 'data:image/svg+xml;base64,' + base64.b64encode(open(os.path.join(ROOT, 'favicon.svg'), 'rb').read()).decode()
assert html.count('"favicon.svg"') == 2
html = html.replace('"favicon.svg"', f'"{icon}"')


def sub1(old, new):
    global html
    assert html.count(old) == 1, (html.count(old), old)
    html = html.replace(old, new)


sub1('<title>', '<title>MOCKUP · ')
sub1("function adHost(){ return AD_HOSTS[location.origin] || null; }", "function adHost(){ return AD_HOSTS['https://threatvector.space']; }   // MOCKUP: as on the live site")
sub1("const AD_WAIT_MS = 4000, AD_ASK_MS = 30000, AD_LATE_MS = 1000;", "const AD_WAIT_MS = 1500, AD_ASK_MS = 3000, AD_LATE_MS = 400;   // MOCKUP: shorter")
sub1("</style>", """
  /* MOCKUP only: the bar that switches between made-up answers */
  .mk-bar{max-width:640px; margin:0 auto 18px; padding:8px 10px; border:1px solid #3a4650; border-radius:6px; font:12px var(--sans); color:var(--text-dim);}
  .mk-bar b{color:var(--heading); margin-right:6px;} .mk-bar div{display:flex; flex-wrap:wrap; gap:6px; margin-top:6px;}
  .mk-bar button{padding:4px 10px; font-size:12px; border-color:#3a4650; color:var(--text);} .mk-bar button[aria-pressed="true"]{border-color:var(--cyan); color:var(--cyan);}
</style>""")
STATES = [('calm', 'A calm day'), ('busy', 'A busy evening'), ('quiet', 'Nobody on'), ('part', 'One number missing'), ('notoken', 'Usage not set up'), ('cferr', 'Cloudflare refused'),
          ('notab', 'No Threat Vector tab'), ('login', 'Tab not logged in'), ('noadmin', 'Not an admin'), ('down', 'Server down')]
sub1('<main class="ad">', '<div class="mk-bar" aria-label="Mockup controls"><b>MOCKUP</b>made-up answers; press one, the page asks again.\n  <div>'
     + ''.join(f'<button type="button" data-mk="{k}" aria-pressed="{"true" if k == "calm" else "false"}">{t}</button>' for k, t in STATES) + '</div></div>\n<main class="ad">')
sub1("<script>\n'use strict';", """<script>
// MOCKUP only: stand-ins for an open Threat Vector tab (BroadcastChannel 'tv-admin') and the server's POST /admin (made-up numbers)
window.MK = {state: 'calm'};
const MK_LIM = {wreq: 100000, dreq: 100000, written: 100000, read: 5000000, gbs: 13000, stored: 5e9};
function mkDays(n, scale){
  const out = [], t0 = Date.parse('2026-12-17T00:00:00Z');
  for(let i = 0; i < n; i++){
    const w = i === 0 ? 0.6 : (0.55 + 0.45 * Math.abs(Math.sin(i * 1.7))) * (i % 7 === 5 || i % 7 === 6 ? 1.6 : 1), cap = (v, k) => Math.min(v, MK_LIM[k] * 0.97);
    out.push({date: new Date(t0 - i * 86400e3).toISOString().slice(0, 10), wreq: Math.round(1800 * w * scale), dreq: Math.round(cap(5200 * w * scale, 'dreq')),
      written: Math.round(2400 * w * scale), read: Math.round(41000 * w * scale), gbs: Math.round(310 * w * scale * 10) / 10, stored: 3.1e6});
  }
  return out;
}
function mkAnswer(days){
  const st = MK.state, now = st === 'quiet' ? {live: 0, pilots: 0, socks: 0, maps: 12, mapsMax: 500} : st === 'busy' ? {live: 11, pilots: 96, socks: 58, maps: 19, mapsMax: 500} : {live: 3, pilots: 14, socks: 9, maps: 12, mapsMax: 500};
  return {now, usage: st === 'notoken' ? {err: 'no-token'} : st === 'cferr' ? {err: 'usage-refused'}
    : {days: mkDays(days, st === 'busy' ? 18 : st === 'quiet' ? 0.4 : 1), limits: MK_LIM, day: '2026-12-17', msLeft: 9.5 * 3600e3, miss: st === 'part' ? {stored: 'usage-500'} : {}}};
}
window.BroadcastChannel = class{ constructor(n){ this.n = n; this.onmessage = null; }
  postMessage(m){ if(!m || m.t !== 'need') return; const st = MK.state, tell = (o, ms) => setTimeout(() => { if(this.onmessage) this.onmessage({data: {k: 'mk', ...o}}); }, ms);
    if(st === 'notab') return; if(st === 'login'){ tell({t: 'login'}, 50); return; }
    tell({t: 'wait'}, 30); tell(st === 'noadmin' ? {t: 'noadmin'} : {t: 'tk', ticket: 'mock-ticket'}, 350); }
  close(){} };
window.fetch = async (url, init) => { await new Promise(r => setTimeout(r, 300)); if(MK.state === 'down') throw new TypeError('Failed to fetch');
  return new Response(JSON.stringify(mkAnswer(JSON.parse(init.body).days === 30 ? 30 : 7)), {status: 200, headers: {'Content-Type': 'application/json'}}); };
</script>
<script>
'use strict';""")
sub1("\nadInit();\n</script>", """
adInit();
// MOCKUP only: the bar
for(const b of document.querySelectorAll('[data-mk]')) b.addEventListener('click', () => {
  if(ad.busy) return;
  MK.state = b.dataset.mk; for(const x of document.querySelectorAll('[data-mk]')) x.setAttribute('aria-pressed', String(x === b));
  for(const id of ['adNowS', 'adToday', 'adPast']) $(id).hidden = true; $('adAt').textContent = ''; adRefresh();
});
</script>""")
open(out, 'w', encoding='utf-8', newline='\n').write(html)
print('wrote', os.path.basename(out), len(html), 'bytes')
