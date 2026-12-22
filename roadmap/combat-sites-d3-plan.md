# Combat sites fit check: signature, speed and range, both ways

**Status:** BUILT in two parts: 121 (v2026.12.21.2, pull request #135, their damage on you) and 122 (v2026.12.22.1, yours on them, the kill order, ammo).
Planned 2026-12-20 by the research session on main f6e18b7. Research and every measurement: Project doc `claude/roadmap/combat-sites-d3-research.md`; its prototype
scripts stay there (`claude/roadmap/combat-sites-d3-proto/`). Mockup `Claude outputs/combat_sites_applied_mockup.html`, scripts `roadmap/combat-sites-d3-mockup/`.
Continues build queue 116 (`roadmap/combat-sites-d2-plan.md`).

## 0. Built (122): what differs from the plan and its mockup
Found at the build review (main ada0a81), the owner's go-ahead [stated] 2026-12-21 "yes":
- **Smartbombs run, and use the capacitor, only while a ship is in their reach.** The mockup drained it in waves with none: 11 to 16 of 48 sites came out differently
  for three made-up Paladins. Each smartbomb has its own reach.
- **The capacitor counts the ammo named,** by the engine's own number (`wpCapNeed`; Conflagration L takes 25% more than Scorch L); of two ammos, the thirstier.
- **The last trigger ship dies after everything else,** ships in bomb reach included, and in the Standard order too (the mockup's guns shot it while frigates were
  still being bombed). In a wave whose trigger the bombs reach, a tougher frigate can still outlive it: the bombs can't spare one.
- **Waves with more than 5 lines before the trigger** (C6: one has 5,040 orders, 2 s) get a shorter search (`npcBestOrder`): each line moved to each place until
  nothing gets better. It found the full search's result in every such wave tried.
- **"Not in your fit"** compares missiles damage type by damage type (`whFcCut`), since hulls favor one. About 200 lookups for a gun the first time (ESI lists every
  size together; the plan said 50), 45 for a launcher. It asks only for what isn't kept, not while ESI is down or asked to wait, and stops at the first refusal (WH-08).
- **The setting** is kept as `{v: 1, ord}`, not a bare word (`whJson` reads objects).
- No "Order changed" on a wave you don't reach. The Site view's line names both kinds of waves ("get you through wave 2 and speed up wave 4"), and says nothing for ammo
  that would only keep you alive.
- **An ammo swap** keeps each kind of gun's own time.

## 1. The request and the answers
[stated] 2026-12-20 "both great ideas" (their tracking and missile explosion against your signature and speed, and yours against theirs; replaces "Raw damage + a note
(Recommended)", which was "at first").
[stated] 2026-12-20 "i agree with all 10 choices.", as shown to him: (1) both halves planned together, built back to back; (2) afterburner on, MWD off, averaged over
every direction; (3) their webs: your speed still counts, slowed while a webber is alive; (4) the afterburner is left off the capacitor, and the note line says so;
(5) each Sleeper at its own orbit range; (6) the verdict uses the damage that lands, wave lines give both numbers; (7) one line naming the ships your guns barely hit;
(8) a mockup that takes his own fits; (9) cargo drugs counted in the sites guide only; (10) the kill order starts on "For your fit" when a fit is picked.

Also his:
- [stated] "please make sure the tool is accounting for drugs in cargo"
- Kill order: [stated] "make this a setting. if it's a departure from the source material's strategy, it might be a good idea to allow the user to see the original kill order."
- [stated] "please remember that the trigger only means killing the LAST of that type. if killing 2/3 first makes sense, we should do that."
- [stated] "be careful about putting any complex timing into a plan. it takes practice to get these things right."
- [stated] "can you account for ammo switches/suggestions?"; [stated] "i think recommending ammo that's not in the fit would be a good thing. just make sure that it's
  called out properly as not being in the fit you provided."
- Frigates: [stated] "let them all get close and just smart bomb the shit out of them."

## 2. Decisions
**Both builds**
- **D1 No new formula.** `pyfaApplicationMult`, `pyfaGetDroneMult`, `pyfaProjectedPoint`, `dmgTargetObj`, `dmgTypedPoint`. No PYFA CORE change.
- **D2 Where they are:** each Sleeper circles you at its own orbit distance and orbit speed (`entityFlyRange`, `entityCruiseSpeed`). Sentry towers don't move and have no
  distance in the data: 30 km is assumed.
- **D3 How you move:** an afterburner on, an MWD off, 12 directions averaged. Bastion and siege read as still by themselves.
- **D4 No timing anywhere.** The guide never says "at N% armor" or "after N seconds", and no verdict depends on it.

**Build 1: their damage on you**
- **D5** Each segment of a wave uses what the living Sleepers land on you under their living webs and scrams.
- **D6 The wave line:** "1,240 DPS, about 595 lands on you"; at 97% or more "1,240 DPS, all of it lands".
- **D7 Barely hit:** a quarter or less of your guns or launchers lands, whatever is aboard. Ships your smartbombs reach are named apart.
- **D8 Drugs in cargo:** one per booster slot the fit hasn't filled, the first one listed, side effects off, named in the box; for the guide only.
- **D9** "armor down to 100%" becomes "armor full".

**Build 2: your damage on them, the order, the ammo**
- **D10 Your damage on one Sleeper** is what lands at its orbit. A ship faster than that orbit flies closer when that lands more (24 steps).
- **D11 Smartbombs** hit every ship whose orbit is inside their reach, all at once; guns and drones work on the rest. Their capacitor use counts for as long as they run.
- **D12 The trigger and smartbombs:** in a wave whose trigger is in bomb reach and other ships aren't, the bombs wait until those are dead, and the wave says "Hold your
  smartbombs until the others are dead: they kill the trigger."
- **D13 Remote repairs** are shared out among the damaged ships.
- **D14 Kill order setting,** in the Triggers view with a fit picked: "Kill order: For your fit | Standard". Starts on For your fit, kept in this browser. The rows, the
  "You:" lines, the ammo and the verdict follow it. With Your DPS: the standard order, no switch.
- **D15 For your fit** tries the orders of the wave's lines, warp scramblers first and one trigger ship last. It replaces Standard in a wave only when it changes the
  result or is over 10% sooner; that wave then says "Order changed for your fit; in the standard order it takes 31:01."
- **D16 Whole trigger type last** where players report the next wave coming early (The Line, wave 2: a "K:" line in `tools/wh_sites.txt`) and where bombs reach the trigger.
- **D17 Ammo per wave:** "Ammo: Barrage L". A second one only when it changes the result or is over 10% sooner with the reload counted. Not shown when only one kind is
  aboard, or for a wave you don't reach.
- **D18 Ammo that isn't in the fit** has its own line with an amber tag, **Not in your fit**. Only when it changes the result or is over 10% sooner than the best with what's
  aboard. The verdict, the times and "Ammo:" never count on it. Among ammos within 10% of the best, the one that serves the most waves of the site.
- **D19 Why you can't finish** says the real cause: barely hit (with the distance, or "once they orbit you"), or the repairs.

## 3. The data (`tools/gen_wh_sites.py`, `data/wh-sites.json`)
Per ship `a`: `[radius, orbit speed, orbit distance m, [optimal, falloff, tracking, optimal signature], [missile range, explosion radius, explosion velocity, reduction
factor] or null, web range or null]`, the Sleeper's own missile multipliers in. Per site `whole` (122): the waves, from 0, whose trigger type all stays last. New fields
only: still `v: 1`; the older page ignores them, and the new page treats a ship without `a` as raw.

## 4. The core
`npcMe`, `npcLands` (121); `npcHit`, `npcPick`, `npcBombOn`, `npcFight` (event by event), `npcWave`, `npcGunSi`, `npcRank` / `npcLess` / `npcWorth` (the 10% rule),
`npcAmmo`, `npcLines`, `npcBestOrder`, `npcSite` (122). Each result is kept on `you` for the fit's life (`npcMemo`). A site takes 5 to 30 ms, the two longest C6 sites up to
170 ms, and 0.65 s with 16 kinds of ammo aboard; once per fit, site and setting.

## 5. Known limits
Averages hide single hits; no Sleeper spawn distances, so nothing counts shots on the way in; webs land every cycle; the bombs' capacitor use is counted from the wave's
start, also when they're held.

## 6. Left out
- Two ships together (the owner flies with partners): its own item, if he wants it.
- Naming a module swap that would make a site hold.
- Capital escalations against your fit, as in 116.
- Start-your-bombs-early advice, ammo or repairer changes at a health level (D4).
- Overheating (build queue 117 gives the numbers).

## 7. Stored data
`tvWhCsOrder` `{v: 1, ord: 'fit' | 'std'}`, a new key. The older page ignores it; without it, or unreadable, the page starts on For your fit. Safe both ways.

## 8. Hand test
One test for both builds ([stated] 2026-12-21 "i'll be testing both together."): in 122's pull request.

## Sources
| Fact | Source | Checked | Status |
|---|---|---|---|
| Section 3's fields, their multipliers, the three Sleeper missiles, `reloadTime` (1795), `capNeedBonus` (317) and the charge attributes in `whFcCut` | CCP's SDE as shipped in pyfa's static data (https://github.com/pyfa-org/Pyfa staticdata/fsd_built, commit 3cc02d7), read with tools/pyfa_sde.py | 2026-12-21 | verified |
| `entityCruiseSpeed` is the speed in orbit | its attribute description in CCP's SDE as shipped in pyfa's static data (https://github.com/pyfa-org/Pyfa staticdata/fsd_built/dogmaattributes.0.json: "The speed that entities fly at when not chasing a target") | 2026-12-20 | verified (the data's own words) |
| The hit and missile formulas; averaging uses pyfa's own angle inputs | pyfa's graphs/data/fitDamageStats/calc/application.py, as the page's PYFA CORE "application" port | 2026-12-20 | verified (the port's own checks) |
| Which charges a weapon takes | pyfa's Module.getValidCharges, as the page's `chgCandidates` | 2026-12-20 | verified (check_charge_list.py) |
| ESI's item lookups (`/universe/types/{id}`) have no token limit, only the older error count (100 a minute) | a live answer's headers, read by the owner on the site: no `X-Ratelimit-Limit`, `X-Esi-Error-Limit-Remain: 100` after over 200 requests; the rule itself: https://developers.eveonline.com/docs/services/esi/rate-limiting/ | 2026-12-21 | verified (a live answer) |
| In game a Sleeper settles at that distance and speed | CCP's data only | 2026-12-20 | UNVERIFIED: the hand test, step 5 |
| Sleeper missiles use their own explosion multipliers in game | CCP's attribute descriptions only | 2026-12-20 | UNVERIFIED: the hand test, step 6 |
| Remote repairs go to damaged ships, shared out | CCP's data gives only a threshold (`npcRemoteArmorRepairThreshold`), no sharing rule | 2026-12-20 | UNVERIFIED: wave times from the hand test, step 7; other sharing rules moved a site's total by seconds |
| Only the last trigger ship calls the next wave | the owner's own runs; EVE University wiki (secondary source), https://wiki.eveuniversity.org/Core_Stronghold | 2026-12-20 | secondary source and the owner; UNVERIFIED: the hand test, step 7 |
| The Line's third wave can come early | EVE University wiki (secondary source), through tools/wh_sites.txt, https://wiki.eveuniversity.org/The_Line | 2026-12-12 | secondary source only; UNVERIFIED: a run of The Line that leaves one wave-2 trigger alive |
