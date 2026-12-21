"""The fit check with signature and speed, mockup: puts mock.js / mock.css and the Sleepers' extra stats into a copy of the real page.
    PYFA_SRC=<Pyfa> python3 patch.py <repo> <out.html>      (ext3.py from combat-sites-d3-proto beside it)"""
import sys, os, json, subprocess, tempfile
R, out = sys.argv[1:3]; H = os.path.dirname(os.path.abspath(__file__)); rd = lambda p: open(p, encoding='utf-8').read()
tmp = os.path.join(tempfile.mkdtemp(), 'ws.json'); subprocess.run([sys.executable, os.path.join(H, 'ext3.py'), R, tmp], check=True, stdout=subprocess.DEVNULL)
D = json.load(open(tmp))
for s in D['sites']:
    if s['n'] == 'The Line': s['whole'] = [1]   # players report wave 3 early with one wave-2 trigger left (tools/wh_sites.txt)
h = rd(os.path.join(R, 'index.html'))
def sub(a, b, n=1):
    global h
    assert h.count(a) == n, (h.count(a), a[:90]); h = h.replace(a, b)
sub('  /* 083: the Types lookup', rd(os.path.join(H, 'mock.css')) + '  /* 083: the Types lookup')
sub('// ==== combat sites guide end ====\n', '// ==== combat sites guide end ====\n' + rd(os.path.join(H, 'mock.js')) + 'const WH_CS_MOCK = ' + json.dumps(D, separators=(',', ':')) + ';\n')
sub("    const r = await fetch(WH_CS_URL); if(!r.ok) throw new Error(String(r.status));\n    const d = await r.json();", "    const d = WH_CS_MOCK;   // mockup only")
sub("  if(d.whCsFit !== undefined){", "  if(d.whCsOrd){ whCs.ord = d.whCsOrd; try{ localStorage.setItem(WH_CS_ORD_KEY, d.whCsOrd); }catch(e){} whCsPaint(); return true; }\n  if(d.whCsFit !== undefined){")
A = "[Triggers] Which ships come in each wave and which kill starts the next come from players (EVE University wiki); CCP doesn’t publish them, so they can be out of date. Kill order: scram, web and neut first, then remote repairers, then the most damage; the trigger last."
sub(A, "[Triggers] Ships and triggers come from players (EVE University wiki), not CCP, so they can be out of date. Standard kill order: scram, web and neut first, then remote repairers, then the most damage; the trigger last. For your fit: every order is tried.")
B = h[h.index('  "[Your DPS or your fit] Your DPS is kept'):]; B = B[:B.index('\n')]
sub(B, '  "[Your DPS or your fit] Your DPS is kept in this browser per class; its clear time counts shooting only. A My Fit or a pasted fit (not saved) fights each wave: signature, speed and range count both ways, each Sleeper at its own orbit, your afterburner on, your MWD off. Shield and armor start full each wave; the capacitor carries over, without your propulsion module. Smartbombs hit every Sleeper they reach. Ammo and drugs in cargo count.",')
sub("  \"[The numbers] Damage, HP, repairs and EWAR are worked out from EVE’s game data. A wave counts its largest spawn. To break reps: the damage one Sleeper needs to die while its own and its wave’s remote repairs work on it.\",", "  \"[The numbers] Worked out from EVE’s game data. A wave counts its largest spawn. To break reps: the damage one Sleeper needs to die while its own and its wave’s remote repairs work on it.\",")
sub('the ${R[bad].stuck.n}’s repairs outheal you.', '${R[bad].bare ? `you barely hit the ${R[bad].stuck.n}s${whFcBareAt(R[bad].stuck)}` : `the repairs on the ${R[bad].stuck.n} outheal you`}.')
seed = rd(os.path.join(H, 'seed.json')); M = "const MY_SHIP_KEY = 'dscanMyShip';"
sub(M, "try{ if(!localStorage.getItem('dscanMyShips')) localStorage.setItem('dscanMyShips', " + json.dumps(seed) + "); }catch(e){}   // mockup only\n" + M)
open(out, 'w', encoding='utf-8').write(h); print(out, len(h))
