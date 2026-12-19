"""How the prototype copes with a huge battle: N kills in 4 hours in one system, A attackers each from two 600-pilot sides."""
import sys, json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    for N, A in ((200, 150), (1000, 150), (3000, 150), (5000, 150), (3000, 400)):
        c = b.new_context(bypass_csp=True, viewport={'width': 1440, 'height': 900}); c.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort()); g = c.new_page()
        g.goto('file:///home/claude/sd2/system_dossier_mockup_2.html'); g.wait_for_function('() => !!document.getElementById("mkBar") && GD_TABS.dscan.gd.d', timeout=60000); g.wait_for_timeout(400)
        r = g.evaluate("""async ([N, A]) => {
          const ships = [29990, 12015, 24698, 22456, 11978], t0 = Date.now() - 5 * 864e5, K = []; let sd = 7; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647, pid = (s, i) => 96000000 + s * 10000 + i;
          const mk = (i) => { const s = i % 2, at = []; const st = Math.floor(rnd() * 600); for(let j = 0; j < A; j++) at.push({character_id: pid(s, (st + j) % 600), corporation_id: 98330001 + s, alliance_id: s ? 99330001 : 99310001, ship_type_id: ships[j % 5], weapon_type_id: 1, damage_done: 100, final_blow: j === 0, security_status: 0});
            return {killmail_id: 9e7 + N - i, killmail_time: new Date(t0 + i * 144e5 / N).toISOString().replace(/\\.\\d+Z/, 'Z'), solar_system_id: 31000001, victim: {character_id: pid(1 - s, Math.floor(rnd() * 600)), corporation_id: 98330002 - s, alliance_id: s ? 99310001 : 99330001, ship_type_id: ships[i % 5], items: []}, attackers: at, zkb: {hash: 'x', totalValue: 1e8, npc: false, labels: ['cat:6', 'pvp']}}; };
          let json = 0, tTrim = 0; const g0 = {kind: 'system', id: 31000001};
          for(let i = 0; i < N; i += 200){ const pg = []; for(let j = i; j < Math.min(N, i + 200); j++) pg.push(mk(j)); const s = JSON.stringify(pg); json = Math.max(json, s.length); const a = performance.now(), o = JSON.parse(s); for(const x of o) K.push(gdTrimKill(x, g0)); tTrim = Math.max(tTrim, performance.now() - a); }
          let a = performance.now(); const F = gdFights(K, [], true); const fights = performance.now() - a;
          a = performance.now(); const e = kmEmpties(K, new Set(), new Set([670]), () => true, new Set()); const emp = performance.now() - a;
          const D = GD_TABS.dscan, st = D.gd.st; st.kills = K; a = performance.now(); document.querySelector('#sdCard [data-gd-pods]').click(); await new Promise(r => { const d0 = D.gd.d, f = () => D.gd.d !== d0 ? r() : setTimeout(f, 10); f(); }); const all = performance.now() - a;
          return {kills: N, attackers: A, pageMB: +(json / 1e6).toFixed(1), trimMsPerPage: Math.round(tTrim), fights: F.length, fightsMs: Math.round(fights), emptiesMs: Math.round(emp), wrong: e.size, wholeBuildMs: Math.round(all), keptMB: +(JSON.stringify(K).length / 1e6).toFixed(1)};
        }""", [N, A]); print(json.dumps(r)); c.close()
    b.close()
