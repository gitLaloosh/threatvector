# How the numbers are worked out

This was the "How effective HP and DPS are calculated" note at the bottom of every fit, one long paragraph. The owner
(2026-10-24): "At this point it's impossible to read and comprehend in that format. perhaps it needs to be it's own
document." It moved here in v2026.10.14.51, split into sections and brought up to date. The short version of each
section is behind the matching card's ⓘ button on the page (`CARD_INFO` in index.html). Since build queue 036
(v2026.11.11.3) the panels are short, and the detail they no longer carry is here: the cards' own sections below, then
who's in the system, sides and logging in with EVE, and Intel.

Everything follows pyfa (the verified version is in `tools/pyfa_core_manifest.json`). Where the tool deliberately
differs, it's listed in `DEVIATIONS.md`. **Treat every number as a ceiling, not a guarantee:** all skills are assumed
at level V, so a less-trained pilot with fewer damage modules hits softer and tanks less.

## Effective HP and resists (Resistance card)

- **Resist sources:** every source pyfa applies to the fit, with pyfa's own rules:
  - Damage Control, hardeners, amplifiers, membranes and resist rigs;
  - a Bastion Module and hardener scripts;
  - a Tactical Destroyer's Defense Mode;
  - the hull's own resist bonuses (special-edition hulls included);
  - Shield and Armor Compensation skills at V.
- **Stacking penalties** follow pyfa's groups:
  - hardeners, amplifiers and rigs penalize each other;
  - Damage Control, a Bastion Module and a reactive hardener (the Reactive Armor Hardener, or the True Sansha Reactive
    Shield Hardener on the shield) penalize each other in a separate group;
  - hull bonuses aren't penalized.
- **Reactive hardeners** (the Reactive Armor Hardener, and since pyfa v2.71.0 the True Sansha Reactive Shield Hardener on
  the shield): simulated exactly as pyfa does by default, each on its own layer, against an even 25% per type incoming
  profile, after every other resist source. Their real split depends on the incoming damage, which a killmail can't
  reveal.
- **Polarized weapons:** a fitted Polarized weapon sets every resist to 0%, as in the game.
- **Hit points:**
  - the hull's base HP;
  - plus plates, shield extenders, and Reinforced Bulkheads / Nanofiber Internal Structure (flat HP or a multiplier,
    whichever the module uses);
  - plus Trimark Armor Pump and Core Defense Field Extender rigs, minus other rigs' HP drawbacks;
  - plus Shield Management, Hull Upgrades and Mechanics at V.
- **Strategic Cruisers** (Tengu, Legion, Proteus, Loki): subsystems count like any other module. That includes flat
  shield and hull HP, and any hardener-style resist a Defensive subsystem carries.
- **EHP** is each layer's HP against an even mix of the four damage types.

## Repairs and Break Point (Resistance card, Repairs strip)

- **Sources:** a fitted Shield Booster, Armor Repairer or Hull Repairer, from the module's own repair amount and cycle
  time.
- **Armor and hull:** Repair Systems / Capital Repair Systems at V (25% faster cycling).
- **Shield Booster:** gets no skill bonus. Its required skill, Shield Operation, only speeds up passive shield
  regen, not the booster. This is a real asymmetry in the game, not an oversight.
- **Passive shield regen:** its peak (reached near 25% shield), 2.5 × shield HP ÷ recharge time.
- **Break Point:** the sustained DPS an attacker needs to outpace that layer's repair or regen. A dash means the layer
  has no repair module (pure buffer), not a missing number.
- **Ancillary Armor Repairer:** also shows a burst figure while its Nanite Repair Paste lasts, because its repair
  amount roughly triples then.
- **Ancillary Shield Booster:** its Cap Booster charges only change where the activation cost comes from, not the
  repair amount.

## DPS (Firepower card)

- **Turrets and launchers:** DPS is calculated per weapon.
  - First from the exact charge that weapon had loaded (the same killmail flag as the gun).
  - Only when a gun has no identifiable loaded charge, from a category-matched guess at spare ammo in cargo or the
    fleet hangar. Total and Weapon DPS then show a range, and the ammo is listed at the bottom of the card.
- **Other sources:** drones, fighters and fixed-damage weapons. Smartbombs cycle 25% faster with Energy Pulse Weapons
  at V.
- **Vorton Projector (EDENCOM):** trains on its own three-skill tree, not the turret skills, and is scored with that.
- **Drones:** only as many as the hull can have in space at once (the lower of max active drones and drone
  bandwidth), hardest-hitting first, not every drone in the bay.
- **Fighters** (carriers, supercarriers, FAXes): only as many squadrons as the hull's launch tubes and per-class
  (light / support / heavy) limits allow, hardest-hitting first, then support squadrons in the tubes left (webs
  first). Since v2026.10.14.66 you choose them in the Fighter bay: one square per squadron, and each type's
  abilities (the game's icons) on or off. A damage ability switched off adds nothing; a speed ability switched on
  makes the squadron faster in the fight, as pyfa's handler does. Since v2026.10.14.70 a support squadron's web (Dromi)
  slows the target in the fight, as pyfa's damage graph applies it; since build queue 060 a Cenobite's neutralizer drains
  the other ship's capacitor in the times (below); its ECM and warp disruption (Scarab, Siren) are shown on the EWAR / Misc
  card with the carrier's bonuses, not applied.
- **Skills, all at V:**
  - Turrets and missiles: damage and rate-of-fire skills (Surgical Strike / Rapid Firing, or Warhead Upgrades /
    Rapid Launch), plus the weapon-size and T2 Specialization skills.
  - Drones: damage-only skills (Drone Interfacing, the size skill or Sentry Drone Interfacing, racial Drone
    Specialization on T2 drones).
  - Fighters: damage-only skills (Fighters, Drone Interfacing's fighter bonus, Heavy Fighters, racial Fighter
    Specialization on T2 light squadrons).
  - Drones and fighters have no rate-of-fire skill.
- **Damage modules and rigs:** Gyrostabilizer, Magnetic Field Stabilizer, Heat Sink, Ballistic Control System, Drone
  Damage Amplifier, the rate-of-fire rigs, Bay Loading Accelerator and Warhead Calefaction Catalyst rigs, and Sentry
  Damage Augmentor rigs on sentries. Each is stacking-penalized against its own kind.
- **Synchronizer rigs** (EVE's Fractured Skies, pyfa v2.70.1): each of its bonuses grows by one (a percentage point for
  most) for every matching faction module fitted, online or offline (Imperial Navy, Caldari Navy, Federation Navy, Republic
  Fleet, Dark Blood, True Sansha, Dread Guristas, Shadow Serpentis, Domination); its drawbacks don't change. Its weapon
  damage joins the same penalized chain as the damage modules above; its drone damage joins the Drone Damage Amplifiers'.
  A mutated faction module doesn't count, as in pyfa (a killmail names only its abyssal type, which has no counter; a
  fit pasted from pyfa marks it mutated).
- **The 'Vigilant' Drifter modules** (pyfa v2.70.1): while active, each raises its own bonus, which its ordinary effect then
  applies: the Overdrive Injector's speed bonus x3, the Shield Boost Amplifier's boost bonus x3, the Drone Navigation
  Computer's drone speed bonus x3, and the Cap Recharger's recharge multiplier set to 0.64. Online but not active, they
  give their plain bonuses.
- **Hull bonuses:** the hull's role and skill bonuses at V (a Vexor's hybrid damage, a Drake's kinetic missiles). On a
  Strategic Cruiser the bonus comes from the fitted Offensive subsystem instead.
- **Siege-type modules:**
  - **Bastion Module** (Marauders): doubles turret and launcher rate of fire while running.
  - **Siege Module** (Dreadnoughts): a much larger flat damage bonus. Turrets get damage only; launchers get damage
    and rate of fire.
  - **Industrial Core** (Rorqual / Orca / Porpoise): doesn't affect turrets or launchers. While running it adds a
    large stacking-penalized drone damage bonus (+100% on a Capital Industrial Core II), boosts and speeds up local
    shield boosters, and multiplies scan resolution.
  - **Triage Module** (Carriers): no effect on weapon damage or rate of fire.
  - All four run by default and immobilize the ship while running, so a fitted one shows 0 m/s. Siege, Triage and
    Industrial Core also multiply mass by 10, which shows in align time.
- **Bombs:** a bomb's damage over the launcher's cycle and its long reactivation delay, as pyfa counts it.
- **Volley:** one shot from every weapon, drone and fighter at once, exactly as pyfa's Volley. It's the instant alpha,
  not a sustained rate, so it ignores different cycle times.

## Weapon range (Firepower card's weapon rows)

- **Turrets:** optimal + falloff with the loaded ammo, Sharpshooter / Trajectory Analysis at V. A Vorton Projector
  uses Vorton Arc Extension instead.
- **Missiles:** the flight range as pyfa computes it: flight time plus the ship-radius bonus, flown in whole seconds,
  with acceleration, measured from the ship's surface, capped for auto-targeting missiles. Hover it for the two
  possible distances. Missile Projection / Missile Bombardment at V.
- **Bonuses included:** the hull's or subsystem's range bonuses, Tracking Enhancers and Computers (with a loaded
  Optimal Range or Tracking Speed script), Missile Guidance Enhancers and Computers (with their scripts), range rigs,
  a Bastion Module, and a Tactical Destroyer's Sharpshooter Mode. All stacking-penalized as pyfa does.
- **What range is not:** this is how far a weapon reaches. How much of its damage *lands* at a distance depends on
  the target's signature and speed; that is on the Damage Application card (pyfa's damage graph).
- **Not shown:** weapons only resolved through the cargo-ammo guess, and drones, whose engagement range is up to
  their pilot.

## Module states (Fit card)

- **When bonuses apply:** as in pyfa, only in the state that turns them on. A hardener, repairer, weapon or
  propulsion module needs to be running; most other modules only need to be online. Only running modules use
  capacitor.
- **Default states:** a killmail doesn't say what was running, so every module starts running if the game allows
  it, with these limits:
  - one propulsion module at a time (the fastest);
  - only as many Command Bursts or similar as the hull permits;
  - cloaks, Micro Jump Drives and Field Generators, a Signature Suppressor's burst, Entosis Links, Capital Sensor
    Arrays, an Assault Damage Control's burst, a cynosural field (a lit one immobilises the ship; a fitted one isn't
    necessarily lit) and a Heavy Interdictor's Zero-Point Mass Entangler (it pins the ship in place, and a Heavy
    Interdictor runs it only once tackled) start online, not running;
  - the siege family (Bastion, Siege, Triage, Industrial Core) runs, by the general rule.
- **Implants and boosters** on the killmail or in the paste are in every number, as in pyfa. Booster side effects are
  off (pyfa's default).
- **Changing states:** switch any module off, online or active on the Fit card and every number recalculates. The
  game's rules still apply: one propulsion module running at a time, Bastion blocks the Micro Jump Drive, and so on.
  A drone square puts drones in space or takes them back. The reset icon puts every module and drone back to its
  default state, and the fit's own charges. A rack's ⋯ sets every module in it active, online or off and unloads that
  rack's charges. A charge the fit doesn't have is marked not on board, and so is the card while one is loaded.
- **Tactical Destroyer modes:** a mode is a built-in ship state, not a fitted item, so a killmail can't show which one
  was on and all three are computed. Every mode effect comes from pyfa's own handlers. Sharpshooter is shown first
  because it changes DPS (Primary on the Anhinga, pyfa's default too).

## The Charges list (Fit card, Charges)

- **The two numbers** each charge changes on this fit, when every copy holds it, skills at V: a weapon's or bomb's DPS
  and range; a Capacitor Booster's injection and the capacitor; an Ancillary Shield Booster's clip and the capacitor;
  an Ancillary Armor Repairer's repair with and without paste; a script's effect on your weapons, sensors or target; a
  Command Burst charge's buffs; a probe's bubble.
- **Order:** charges on board first (loaded, then cargo); the rest are marked not on board, best first. The chips
  filter by damage type (weapons and bombs) and, on a fit with more than one module that takes charges, by module.
- **Loading:** a click loads every copy; a drag onto one module loads that one, onto the ring's middle every module that
  takes it. Capacitor Boosters, Ancillary Shield Boosters and Ancillary Armor Repairers take one charge for all their
  copies, so a drop on one loads them all.
- **Unloading:** an unloaded weapon or bomb launcher goes online (EVE can't run it with no charge) and does no damage;
  loading a charge makes it active again. Any other module keeps its state and works as it does with no charge: a
  Capacitor Booster injects nothing, an Ancillary Shield Booster runs on capacitor, a scripted module works as the plain
  module. Charges in cargo don't refill a module you unloaded.

## Navigation & Targeting card

- **Speed:** top speed with the fastest propulsion module running (assumed, as in a fight); the line under it with it
  off. **Align time:** without the propulsion module, with it on in the line under it. Both as pyfa: skills at V,
  plates, rigs, the hull's bonuses.
- **Signature radius:** without the MWD; the line under it with the MWD running (its signature bloom).
- **Drone control range:** base + skills (Drone Avionics, Advanced Drone Avionics at V) + Drone Link Augmentors + hull
  bonus + boosters; hover the line for the parts.
- **Targeting range, scan resolution and sensor strength:** skills at V and fitted Sensor Boosters, Signal Amplifiers,
  a Bastion and similar modules, as pyfa.

## Capacitor (Capacitor card)

- **State:** pyfa's capacitor simulation: every running module on its real cycle for 6 hours, staggered, Capacitor
  Boosters injecting when needed. Stable shows the % it settles at; otherwise how long until it's empty.
- **Best case:** a running Capacitor Booster injects and a running Ancillary Shield Booster has charges. Their icons
  sit by the ring; the Ancillary Shield Booster's icon switches to out of charges. A pasted fit with no charges anywhere
  gets none.
- **The ring:** green (50% and up) through amber to red when it runs out. Its hover gives the in-game fitting window's
  figure (pyfa's EVE stability value).
- **Nosferatu** (build queue 060): a running nosferatu adds its full amount to its own ship's capacitor every cycle, as
  pyfa does (its effect sets its own capacitor need to minus its transfer amount), whether or not it has a target. The
  ring's hover gives the result without that gain, and the Weaknesses card keeps its capacitor flag for a fit that holds
  only on it ("drains in 13m48s without its nosferatu's gain"), with the time without it.
- **Net cap rate** is the simple average (peak recharge − drain + injection + nosferatu); the state comes from the
  simulation, so the two can disagree.
- **Drain resistance:** a fitted Capacitor Battery cuts incoming neutralizers and nosferatu by that much; the EWAR card's
  own neutralizer figures assume an unresisted target.

## EWAR / Misc card

- **Chips:** one per module type: T tackle (scrams, points, webs, bubbles), D disruption (ECM, dampeners, weapon
  disruptors, target painters, burst jammers and projectors), C capacitor warfare (neutralizers, nosferatu), B command
  bursts. Ranges are optimal + falloff, skills at V, with the hull's, subsystems' and rigs' bonuses.
- **Support fighters** in space get one chip per squadron type (a Dromi's web, a Siren's warp disruption, a Cenobite's
  neutralizer, a Scarab's ECM), each for one squadron with the carrier's bonuses. The web counts in the Damage
  Application card, the neutralizer in the times (build queue 060); the rest is shown.
- **Misc (!):** what changes the fight outside its stats: a cynosural field, Micro Jump Drives and Field Generators, an
  Interdiction Nullifier, a PANIC.

## Weaknesses card

- **Least resisted:** the damage type that gets through its resists best, averaged over shield, armor and hull by how
  many hit points each layer has (resists as fitted, skills at V). The title says whose weaknesses these are: the
  threat's, or yours (Your Weaknesses, in My Fit Perspective and on Viewing My Fit).
- **Capacitor drains:** its capacitor runs out with every running module cycling, even at best case (a fitted Capacitor
  Booster or Ancillary Shield Booster on charges). No charges: a booster with none loaded and none in cargo (pasted fits
  only). No paste: an Ancillary Armor Repairer with no Nanite Repair Paste loaded or in cargo (pasted fits only), so no
  3x boost.
- **Without your ship:** the ammo and drone type for each weapon system that hits that weakness hardest; a turret system
  that can't deal it falls back to the next weakest type.
- **Missiles:** the best ammo for each launcher, and how much of its damage lands on this ship's signature and speed,
  MWD (or afterburner) off and on, with skills at V; your rigs and modules aren't known. Under 50% is amber; the tile
  counts the launchers landing 95% or more.
- **Fighters:** the T2 light fighter, heavy fighter and bomber of that damage type, and how much of each one's damage
  lands, as pyfa applies it at this ship (fighters fly to it): its signature and speed with its MWD (or afterburner) off
  and on, and its resistance to fighter missiles (a heavy fighter's torpedoes are built for capitals: a smaller ship
  takes a tenth). Skills at V and no carrier bonus; abilities as pyfa sets them, with the bomber's bomb on.
- **With your ship** (your fit saved and Use in assessments on): your own ammo, drones and fighters against it, best
  first by how long it lasts with that loaded (damage by type against its resists, layer by layer, minus its repairs
  while its capacitor lasts; the rest of your fit as it is). Only what's aboard counts; fighters get one pick per class
  (light, heavy), in that class's squadrons, with their abilities as set in the Fighter bay. The DPS is pyfa's applied
  DPS at the range and movement set on the Damage Application card. In My Fit Perspective, the same for their ammo
  against you.

## The fight (Damage Application card, Matchup and its strip)

- **Damage applied:** pyfa's damage graph, at one distance and one movement for each ship, with the attacker's own
  webs (modules, drones and support fighters), target painters and scram applied (pyfa's default). Resists aren't counted there; lock range is ignored.
- **Disruptors** (build queue 050): the target ship's tracking disruptors, guidance disruptors and TD drones act on the
  attacker's weapons, as pyfa counts them with that fit projected at that distance (Effect6424, Effect6423,
  Effect6694). A module's strength falls off with pyfa's range factor (full to its optimal, then 0.5^((distance −
  optimal) / falloff)², nothing past optimal + 3 × falloff); a TD drone is at full strength out to its own range and
  does nothing past it. Tracking disruptors cut turrets' optimal, falloff and tracking (turrets needing Gunnery: not
  Vorton projectors); guidance disruptors raise missiles' explosion radius and cut their explosion velocity, speed and
  flight time, so their range (missiles needing Missile Launcher Operation). Drones, fighters and smartbombs aren't
  touched. Several of one kind are stacking-penalized together; the disrupted hull's weapon disruption resistance
  scales each one first (a Tactical Destroyer in Sharpshooter Mode, a dreadnought in Siege, a titan, some strategic
  cruiser subsystems, the Republic Electronics booster). A Bastion Module gives none in today's game data. A hull with
  "offensive modifiers disallowed" isn't disrupted. Both ways: their disruptors in your card and the times' "they
  last", yours in theirs. The line under each chart's key says the cut at the chosen range, and the reason sentence
  of the time it changes says it first. Not counted: sensor dampeners and ECM (later phases of the EWAR plan).
- **A weapon with no charge loaded** (v2026.10.14.67): charted with the charge aboard that kills you fastest at this
  fight (the one the Weaknesses picks name first), marked "Assumed loaded" on the card and in the Matchup's hover.
  The Firepower card shows every charge aboard as a range.
- **Fighters** (v2026.10.14.64): each damage ability of each squadron in space (Attack and Missiles; bombs are off by
  default, as in pyfa), pyfa's `getFighterAbilityMult`. A bomb switched on in the Fighter bay (v2026.10.14.71) lands
  anywhere, no lock needed, at min(1, your signature / its explosion radius). The others:
  - a squadron at least as fast as you follows you and has its full range; a slower one is put at the carrier's
    centre and hits only within its ability's range of it (Attack: optimal + falloff; Missiles: a hard limit). Its
    speed is pyfa's, with its MWD ability off (pyfa's default; the owner 2026-10-25), after skills (Light Fighters,
    Drone Navigation), hull bonuses, Drone Navigation Computers, Fighter Support Units and rigs; switched on in the
    Fighter bay (v2026.10.14.66), the MWD, afterburner or evasive maneuvers adds its own speed bonus, stacking-
    penalized with the computers as in pyfa;
  - then the explosion maths of missiles against your signature and speed;
  - superiority fighters' missiles deal 5% to a ship, heavy fighters' torpedoes 10% to anything that isn't a
    capital or freighter (the target ship's anti-fighter / anti-capital missile resistance; a hull without it has the
    attribute's default). The raw DPS on the Firepower card is pyfa's raw number (full damage); its hover says so.
- **Movements** (in-game names, for both ships):
  - **Stopped:** speed 0.
  - **Approach:** straight at the other ship (no transversal), at the chosen share of top speed.
  - **Orbit:** at 90° to the line of sight, at the chosen share of top speed.
  - **Keep at Range:** straight away from the other ship at the other's closing speed (its speed when it
    approaches, 0 otherwise), up to its own top speed, so the distance holds; pyfa's graph gets that speed, at 180°.
    Not offered inside the other ship's scram or web range, or when the other ship closes faster than it can fly;
    chosen and then no longer possible, it's marked amber.
- **What the chart marks** (v2026.10.14.54): their EWAR that reaches you, shaded from 0 out to its range with the
  EWAR / Misc card's letters and colours: **T** their warp scrambler and furthest web (the same inputs pyfa's graph
  applies), **D** their furthest target painter and (build queue 050) their furthest tracking and guidance disruptor
  (modules and TD drones, to their optimal), **C** their furthest running neutralizer and nosferatu (each module's
  optimal range). Each badge shows the icon of the item that reaches farthest, its letter under it when the image
  doesn't load; pointing at a key row lights its badge. Darker where two reach. Numbered pins mark their lock range and drone control range. The x axis
  prints their tackle distances and your range, the y axis the DPS there. While a slider is dragged the y axis only
  grows; it fits again on release. Markers are presentation only; the lines are pyfa's.
- **Your card** (v2026.10.14.55, My Ship Perspective): the same chart for your guns on them: your ship as the attacker,
  the threat as the target with its fit's own speed and signature (its prop module as it runs), your webs, painters
  and scram applied, the same fight. Its number is the board's "DPS applied to them".
- **The range** (v2026.10.14.56) runs to whichever ship reaches farther (weapons, drone control range, a fighter
  ability's range from the carrier's centre (v2026.10.14.64), or 1.25 × its default range), on both cards and the
  strip; with no ship saved, to the threat's reach.
- **Where it starts** (v2026.11.14.1, build queue 048; the owner: "we should have set it to their optimal range."): at the optimal of the
  threat's weapon group with the most raw DPS (its highest-DPS weapon): turrets and sentry drones their optimal alone; missiles their flight;
  Vorton projectors and smartbombs their range; mobile drones only, or nothing that deals damage, 10 km. Reset goes back there.
- **One fight:** the strip under the Matchup and the card's Adjust panel set the same values, and both perspectives
  use them. The chart is a snapshot at that distance, as pyfa's graph: it doesn't play the fight out over time.
- **They last / you last** (not a pyfa number): damage by type against each layer's resists, shield then armor then
  hull, minus that layer's local repairs and the shield's peak passive regen, with the repairs stopping when pyfa's
  capacitor simulation runs dry. Since build queue 060 (EWAR phase B) that simulation carries the other ship's
  neutralizers, nosferatu, neutralizer drones and Cenobites at the strip's range, as pyfa adds a projected fit's drains:
  a module's amount by pyfa's range factor (optimal, falloff), the target's energy warfare resistance (a Capacitor
  Battery, a T3 Core subsystem, a Halcyon booster; 0.3 on a Monitor, 0.5 on a Herald) and, for the capital neutralizers
  and nosferatu, min(1, target signature / 8,000 m) with the target's painted signature; a nosferatu in full whatever
  either capacitor holds, as pyfa. Neutralizer drones drain in full out to the attacker's drone control range and
  Cenobites at any distance (pyfa's EWAR graph, the owner's pick). Each time's "why" says what drains and
  what it does to the capacitor ("Their 2 neutralizers drain 87.5 GJ/s from you at 12 km: ..."). Weapons that use
  capacitor keep firing after it's empty, as pyfa (the owner may revisit). The damage charts don't change. An Ancillary Shield Booster on charges (v2026.10.14.57) doesn't need the capacitor:
  it reps for a clip (an X-Large with Navy Cap Booster 400s: 9 cycles, 45 s), reloads for 60 s, and repeats while
  charges last (loaded plus hold), then stops. An Ancillary Armor Repairer with Nanite Repair Paste (v2026.10.14.61)
  repairs 3x for its clip (8 cycles; a Medium with Repair Systems V: 72 s) from when the armor starts taking damage,
  reloads for 60 s with no repair, repeats while paste lasts, then repairs its plain amount; it needs the capacitor
  either way. A killmail with no paste seen assumes a full clip. "holds" means the damage never gets through.
  - Not used, kept here so it can be brought back: pyfa's "factor in reload" average for an ASB, its rate x
    (clip x cycle) / (clip x cycle + reload) for the whole fight (84 HP/s instead of 196 for an X-Large with
    Navy Cap Booster 400s). It hides the reload gap, which is where a ship running an ASB usually breaks.
  - **Why** (v2026.10.14.58): hover a time on the board (tap it on a phone) for a sentence or two from the same
    steps: layers with no repairer together ("With no armor or hull repairer, the rest goes in 21 s."), and for a
    layer with one, what its repairers were doing when it broke: an ASB reloading ("21 s into your X-Large Ancillary
    Shield Booster's first reload"), out of charges ("then has nothing left to load"), the capacitor run dry, or still
    repairing ("even with ..."). Clock times (1:06) count from the start of the fight.

## Who's in the system (System Analyzer, Pilot Analyzer, Fleet tab)

- **Local and D-Scan:** paste the Local member list (in the Local window, select the members and press Ctrl+C) and, if
  you have one, your D-Scan. Local lists everyone in the system, in space or docked (in a wormhole system, only the pilots who
  have spoken in Local since you arrived); the D-Scan shows only ships within
  about 14 AU of you. Each name is looked up on ESI (its corporation and alliance) and sorted by your Standings.
- **Pilot rows:** up to the "pilot rows up to" number of hostile + neutral pilots (15 unless you change it, at most 30,
  in the System Analyzer's settings) is a small gang, one row per pilot; more is shown by group. Groups shows the
  columns for a small gang too. Each pilot is 2 zKillboard requests (kills and losses, kept for an hour), 15 pilots at a
  time. A row opens that pilot in the Pilot Analyzer, on that hull, its dossier on the same gang size.
- **Possible ship,** for a gang size: from every kill and loss on their first zKillboard page of each (up to 200 of each,
  the past year's; nothing in the past year: all of those read), as the Pilot Dossier, with no older pages. Auto picks each
  pilot's size from how many of their alliance (or corporation, without one) are in Local; an NPC corporation counts as
  solo. The ship is the hull of their newest kill in that size (All: their newest kill or loss); a ship of theirs
  from the last 30 days that's on your D-Scan comes first. No kill in that size: the newest ship they were seen in
  within 30 days, else the hull they lost most.
- **Kills and losses in the system:** one zKillboard request per system an hour, then the killmails (from the list itself,
  which carries them, else from ESI), newest
  first, 300 at most (zKillboard lists 1,000); the hours chosen run from 1 to 72. Each group, corporation, pilot and
  hull counts its own kills and losses; folded rows show none. The system is an Intel Assess's, else your location (in a
  wormhole system, the hole you're in) or one typed in the settings (a system with stargates or a wormhole system).
- **Hostile from lately:** zKillboard's list of your alliance's (or corporation's) losses in the past 7 days (one
  request, kept for an hour) and the newest 50 of those killmails (from the list itself, else ESI); every attacking pilot's alliance (or
  corporation, without one) counts.
- **Affiliation:** one zKillboard request per pilot after the analysis' own, kept an hour; corporation lookups are kept
  an hour, names and tickers a week. Kills, losses and ISK destroyed are zKillboard's totals.
- **Pilot Dossier:** read by fights (build queue 049). zKillboard's kill pages, 200 kills each, newest first, are read until
  their kills make 15 fights, the oldest kill on a page is over a year old, 3 pages are read, a page holds fewer than 200
  (all their kills) or a page is over 20 MB of data (a big structure fight's worth already); page 1 is drawn first and the
  older pages added after it. Losses: one page. Both count only the past year's kills and losses; a pilot with nothing in
  the past year shows all of those read, and the heading says so. Two kills are one fight when they share 2 of the other
  players on them (1 when either kill had only 1 or 2 others) and are within 3 hours of each other; chains of those are
  one fight, and the pilot himself isn't counted (he is on every one of his kills). Each fight's sharing is worked out
  from up to the 100 lowest player ids on each kill. zKillboard's list items are the killmails themselves, so nothing is
  read again from ESI (an item sent without its killmail is). A pilot's lists are kept for an hour in this browser, cut
  down to what the dossier and the fits use (a kill: the victim, their own entry, the players counted and their hulls;
  a loss: the victim and its fit, and its 20 top attackers). Stored data is kept under 50 MB: past that, the killmails
  used longest ago are deleted until under 40 MB (never items, groups or settings). Hulls are listed newest first (in a gang size, by their newest kill in it), the count only breaking a tie; the 8
  used most recently follow the one asked for; Show N more
  hulls shows every hull read, with no new request. Gang size counts the players on the killmail (anyone who joined in
  counts). Weapons seen: the weapon each killmail credits them with; Flies with: the other players' hulls on those
  kills; Kills mostly: what they killed, by ship class; Active: the hours of their kills in your own time zone; Usual
  systems: where their kills and losses were. The kills under a row show 10 at a time; Show 10 more shows more of those
  read (no request); once all are shown it stops.
- **Fleet tab fits:** each fit by the Pilot Analyzer's rule for a chosen hull: their newest loss in that hull; none,
  their alliance's (or corporation's) most common fit for it, said as not theirs; none, fit unknown (the bare hull, no
  DPS). Load asks zKillboard once (twice when it also needs their alliance's). Load all with Common fits (the choice
  above 10 pilots) asks once per alliance and hull (this week's losses first, all of them when the week has fewer than
  2), and a pilot who is a victim in that list gets their own loss from it; Own fits (up to 10) asks per pilot. Answers
  are kept an hour; Load all stops with 25 of the page's 100 lookups per 10 minutes left for the rest of the page and
  carries on by itself when older requests age out. Rows stay in damage order until every pilot is in, then sort once:
  the pilot whose dossier you came from first, then by DPS. Damage, its share and the final blow come from the
  killmail (no request). A fleet's main weapon is the one doing the most DPS on each fit.

## A corporation or alliance (Group Analyzer, Group Dossier)

- **Finding the group:** a name is looked up on ESI's /universe/ids/ (an alliance first when a corporation has the same
  name), or a zKillboard corporation or alliance link is read for its id. `#corp=<id>` and `#alliance=<id>` in the address
  open it, and show while a group is open.
- **How far back:** zKillboard's kill pages for the group, 200 kills each, newest first, until the oldest kill on a page is
  over a year old, 3 pages are read, a page holds fewer than 200 or a page is over 20 MB of data (no count of fights, unlike
  the Pilot Dossier: build queue 077). Read older reads the next page. Losses: one page, and only those inside the span the
  kills cover (from 30 minutes before the oldest kill read). Losses to NPCs are left out of every count (build queue 104): those
  where zKillboard finds no player among the attackers, by its own rule (a character id over 3,999,999, or a player corporation, so a
  player structure's kill counts). The heading's hover says how many were left out.
- **Big battles** (build queue 112 part 2): when the 3 pages end inside a fight of 100 kills or more, as for a system (below, "One
  system's history"): zKillboard's battle report for the battle's system, its kills kept when one of the group's pilots is on them
  and its losses when the victim is one of theirs, stepping back from the battle's newest kill so its losses are covered too; else
  a summary over the group's own kill list. A fight that reaches back past the one page of losses read says "N+ lost".
- **Kept small:** each list is cut down as it arrives and kept for an hour in this browser: a kill keeps the victim, each
  of the group's pilots on it (character, corporation, ship), the number of players on it, the 20 busiest other groups on
  it and its value; a loss keeps the victim and its fit, the 20 top attackers and whether it was a loss to NPCs. No whole killmail of a group is stored.
- **Fights** (one place, one burst; build queue 077): the group's kills and losses are taken in time order. Each fight is
  anchored to the system of its first killmail. A killmail joins a fight that is still open (its last killmail at most 30
  minutes before) when it happened in the fight's anchor or a system one stargate jump from it, and it links to one of the
  fight's killmails from the past 30 minutes: two kills share 2 of the group's pilots (1 when either had only 1 or 2 of
  them); a loss links through its pilot; two losses share 2 attackers (1 when either had only 1 or 2). Otherwise it starts
  a fight of its own. A wormhole system, or any system without stargates, only joins fights anchored in that same system.
  A killmail that links to several open fights joins the biggest, together with those of the others anchored in the same
  system or one jump from it (so a fight can now and then reach a second jump). Last, fights anchored in the same system
  whose times overlap join, even with no pilot in common, when each has at least 3 kills or losses. A fight ends after 30
  minutes with nothing new, so a long roam shows as several fights. Each kill's sharing is worked out from up to the 100
  lowest pilot ids of the group's on it.
- **A fight's row:** when (the first and last killmail), where, the group's pilots
  (each counted once, in the ship of their newest kill or the ship they lost), its size (the most players on any of its
  kills: solo 1, small gang 2–10, fleet 11 or more; a fight of losses only by the group's pilots), who was with them (other
  players' groups on their kills) and against them (their victims' groups and their killers'), kills, losses and ISK
  (zKillboard's values).
- **They bring:** each fight's main hull is the one most of their pilots flew, leaving out logistics, interdictors, command
  ships, covert ops and electronic attack ships unless nothing else was there; a type is that hull at that size, with the
  median number of pilots. **They kill:** the victims by ship class (CCP's group), then by hull.
- **Capsules** form fights like any kill but are left out of every count unless Count capsules is on (kept in this
  browser, `tvGroupPods`). Which filter sections are folded is kept too (`tvGroupFold`). The filters reset when another
  group opens.
- **Empty ships** (build queue 112) are left out of every count the same way unless Count empty ships is on (`tvGroupEmpty`, shared
  with the System Dossier); the rule is the System Dossier's below. Here the "on a kill" sign only sees the group's own lists (its kills
  and the losses read), so it knows a little less than in a system's dossier, which reads every kill there.
- **A corporation's alliance** (build queue 112): shown under the corporation in the strip, a button that opens the alliance's own
  dossier with "‹ Back to" the corporation above it (one ESI read for its name, kept; its kills only when pressed).
- **The strip:** ESI's record of the group (the year founded, a corporation's members and alliance, an alliance's number of
  corporations), kept an hour, and zKillboard's all-time stats for it (kills, losses, danger, the share of solo kills and
  the average gang), one request, kept an hour. Under it, from the kills read: the hours they kill in your own time zone,
  their usual systems and their most active pilots.
- **Where:** the system with the most of a fight's killmails, with the number of others.
- **Handoffs:** a pilot's name opens the Pilot Analyzer on that hull (its own zKillboard lookups); Fit › builds that loss's
  fit from the loss already read (item names from ESI) and runs it in the Fit Analyzer; Open in the Fleet tab reads the
  fight's killmails from ESI (the newest 50 at most, 5 at a time) and opens them as Intel's kills open, nothing asked of
  zKillboard until a fit is loaded.

## One system's history (System Analyzer, History; System Dossier)

Build queue 112 (Project doc roadmap/system-dossier-plan.md, part 1). The System Analyzer has two sections that fold: Here now
(what you paste, about where you are) and History (any system's past, picked in the box at the top, from a map's right-click menu,
a system name in a dossier, a right-click on a system's name in Intel, or a `#system=<id>` link). The one you used last stays open.
- **Reading:** zKillboard's kill list for the system, 200 kills a page, newest first, until the oldest kill on a page is past 90
  days, a page holds fewer than 200, a page is over 20 MB of data, or 5 pages (1,000 kills) are read; then "since <day>" says how
  far back it reached. Read older first shows what was already read past 90 days, then reads a page at a time, to zKillboard's
  own end (page 100). A system has no losses of its own: every kill there is both. No stats lookup: 1 request a page.
- **Big battles** (part 2, the plan's 3.1): the read never stops inside one. When the fight holding the oldest kill read has 100 kills
  or more, the newest pages are shown at once and the battle's start is looked for:
  - **zKillboard's battle report first:** one request covers 3 hours (an hour before the hour asked to two after), every kill in the
    system with its whole list of attackers, no items. Reports step back 3 hours at a time from where the read stopped, at most 8 (a
    day), until one shows the battle's first kill with 30 quiet minutes before it. The battle is then read whole, ISK and all.
  - **When a report isn't there** (zKillboard answers that it isn't ready, as it did for the two biggest fights tried, and keeps that
    answer an hour, so it isn't asked again sooner): a summary. Pages 10, 20, 40, 80 are read, then halving back to the page where
    the battle began. A page is still the battle when it's full, has no 30 quiet minutes in it, and shares 2 pilots or more with the
    battle so far (a busy system's ordinary traffic never pauses, but its people change). The summary counts the kills by pages,
    says "At least" before its pilots and "+" after its hull counts, names its groups without numbers, and shows no ISK (on a real
    307-kill fight a 112-kill sample gave 21.5 b for a true 15.5 b). Opened, Read all of it reads the pages it skipped, 25 a press.
  - Then the ordinary read goes on past the battle for 5 more pages; one battle a read, Read older after that.
- **Fights:** the Group Analyzer's rule, with everyone on a kill counted, the victim too (measured on 21 real wormhole systems:
  attackers only made 779 fights with 61 overlapping pairs; with the victim 709 and 21). A death to NPCs joins a fight through its
  victim, and another one when the same group lost both within 30 minutes.
- **Deaths to NPCs** count everywhere here (unlike the Group Analyzer), by zKillboard's flag or, without it, its own rule (build queue
  104). A fight of NPC deaths only has no gang size and no fleet type and is left out of "Usual party"; its row says what killed it
  (the final blow's type). "Lost to NPCs (ratting)" lists the groups that lost ships to NPCs and when; nobody listed doesn't mean
  nobody rats, since only deaths show. In k-space the strip also shows EVE's own count of NPCs killed there in about the past hour
  (ESI's system kills, read at most once per its expiry; none for wormholes, which ESI doesn't count).
- **Who's here:** each group (alliance, else corporation) with the fights it was in, the kills it was on and the ships it lost
  (capsules left out). In a wormhole the group losing the most ships often lives there. The hours count fights, not deaths, in your
  own time zone.
- **Empty ships** (padding): ships probably shot with nobody in them, as when a structure dies and the ships left in it float out,
  are left out of every count unless Count empty ships is on, and shown as "+N empty". A ship is counted as empty when any of: no
  character on the killmail; zKillboard's `padding` label; the same owner lost another ship within 60 seconds; a rookie ship or a
  shuttle; or, in a wormhole system or Pochven (the only places a destroyed structure's contents are left in space, by CCP's Asset
  Safety page; an Abandoned structure elsewhere does too, but a killmail can't show one), it died to 1 or 2 attackers within 60
  minutes after a structure kill there by the same group. Never when its pilot was seen: a capsule of theirs lost within 3 minutes
  after, or on a kill within 15 minutes either way. NPC deaths and structures are never empty. A killmail never says the ship was
  empty, so this is a guess; the thresholds were set on about 3,400 real wormhole kills (research note 5b of the plan).
- **Long lists** stay in their box: an opened fight's Who died and On the kills are grouped by hull (closed) past 12, each column
  at most 420 px tall and scrolling inside, 40 rows at a time as it is scrolled; the filter column's long lists scroll in 340 px.
- **Local's rows:** their ▲ / ▼ counts stay about where you are (or an Intel Assess's system), read as before (1 zKillboard request
  per system an hour). An Assess's system is named in History, read only when History is opened.

## Sides and logging in with EVE (Standings, the profile's EVE tab)

- **Standings lists:** your pilot's corporation and alliance are looked up again each time you analyze Local, so a
  change of corporation is picked up. Friendly and hostile lists take full names, one at a time or one per line; a
  ticker in < > or [ ] after a name is ignored; adding a group to one list takes it off the other. Suggested
  friendlies are one zKillboard request, kept for an hour. Everything here is saved in this browser only.
- **The login:** Threat Vector uses CCP's login for apps with no server of its own (no secret anywhere). Each feature
  on the EVE tab needs its own permission from EVE: Use my game location (your character's location), Show when I'm
  online in EVE (whether it's in the game), Use my corporation's and alliance's EVE standings (their contacts). EVE's
  page lists what the trip asks for, and you agree to all of it or cancel; Continue to EVE asks again for everything you
  have on. While a feature uses the login, it is renewed in this tab about every 20 minutes. Log out ends the login and
  its permissions with EVE, so Threat Vector leaves your list of apps on EVE's site.
- **EVE standings in use:** they decide in the System Analyzer, Intel, the Fleet tab and the Pilot Analyzer.

## Intel

- **Start:** in EVE, Settings → Chat → Log Chat to File. On the page: in Intel's settings (the gear, amber until this is done) choose
  the Chatlogs folder and tick your intel channels, then turn on the switch (amber while Intel is off). The settings also hold the
  ranges, the time a report stays, the sounds, your routes, jump bridges and your own shorthands.
- **The map with Intel off** (build queue 110): the map needs no chat logs: regions, security, sov holders, jumps and kills in the past
  hour and sov fights come from CCP's data and ESI. Where you are comes from EVE with Use my game location on, read while the Intel or
  Wormholes tab is open; without it the map shows the whole galaxy with no "you", and nothing that counts from you (jumps, distance, routes) applies.
  Reports, Intel's kills, Paths to you and Near You need Intel on: their buttons are greyed and a press says what they need. Filters of
  theirs you had on wait, saved, until Intel is on again. Characters you track are marked with a cyan diamond at the system EVE or
  their Local log last gave, dimmed when they aren't known to be online; one in a wormhole system isn't on this map.
- **How a line is read:** systems, ship names (English or Chinese), counts (+5, x2) and words like clr and nv; the rest
  is looked up on ESI as pilot names and coloured by your Standings. One word typed by hand is a pilot only in the
  name's own capitals, and report words like linked, drag, hot or kill only when dragged in from chat. A word it can't
  place stays plain text, never guessed. A report about the ESS tags the system in Near You: white when someone is at
  it, red when they're linked to it; a bubble that isn't a gate camp is a tag too. A line whose only news is such a tag (a
  bubble, a camp or a gate, at the ESS, with no pilots: build queue 045) adds the tag to the system's row in Near You, or gives
  the system a row of its own showing the tag and who reported it: no hostile or neutral word, no alert, no ring on the map, and
  never a start of Paths to you; it never changes what a row was reported as. A bare wormhole line gets no row. When a line names two systems,
  they're placed where the line says they are ("on Y gate", "→ Y"), else in the one within range, else the nearer; the
  other shows as a note. The copy button on a line copies its shape, names replaced, to report a line read wrong.
- **Gates and camps:** a short name before "gate" ("T5Z gate") is read among the gates of the system the line is in. A
  report that places them on a gate and says camp, bubble, drag, smartbomb or that the gate is hot tags the system with
  a red Camp tag and the gate. Two kills at one gate in the time set, with no such report, tag it in orange (zKillboard
  places each kill at the nearest stargate). A grey tag is a gate named with no camp words. "toward you": that gate
  leads closer to you. Your own shorthands (word = system) go in Intel settings; 4 or more letters before a system's
  dash ("ymjg") read as that system when only one has them.
- **Kills:** while Intel is on, zKillboard's live feed of every kill (about 20 small requests a minute), kept within the
  Feed's kill range (10 jumps unless you change it), no NPC kills. A kill near you shows in Near You with who was there
  and alerts like a report within your alert range. A kill (or a badge in Near You) opens in the Fleet tab: the victim
  and who killed them; a badge for several kills lists them there to pick from, grouped into fleets: kills that share 2
  pilots (1 when a kill had only 1 or 2 attackers) are one fleet, the biggest first; victims never link kills. The line
  under the title says when a kill was last read.
- **Near You and alerts:** everyone and every ship reported in a system in the time set (15 minutes unless you change
  it), until someone reports it clear; hide friendlies, in Intel settings, leaves out systems with only friendlies. With sounds or notifications turned on in Intel settings (both start off), a
  hostile or neutral within your alert range plays a sound and notifies, once per system every 30 seconds; friendlies
  never alert. Two sounds: Near You (1 jump up to your alert range) and In system (your own system, kills too), each one
  of five or your own file (MP3, WAV or OGG, up to 1 MB, kept only in this browser, played at most 5 seconds), with one
  volume; ▶ Test plays it. The desktop notification stays silent when the page plays its sound. With the Feed's
  Distance set, a report beyond both it and your alert range stays out of Near You. The profile's Intel lamp shows "N
  near" or "In system" from any tab.
- **Map:** New Eden as EVE's own 2D map draws it: every system at CCP's flat-map place (the position the in-game 2D map
  uses), one scale across and down, opening centred on you with a typical stargate about 16 px long. Only the systems
  within the map's reach are nudged apart, to at least 12 px at that zoom, each staying close to its own place. Zoom out
  for the whole galaxy, in for the game's circles with each system's security (from a gate about 34 px long) and their
  names (from about 80 px); gates between two regions are dotted and region names are written in spaced capitals, yours
  in white. The filter column (build queue 058) has three groups. Colour, one or none: Security status (the number the game
  shows, in tenths; the map's table holds CCP's value to two decimals, so a system just under 0.45 would round to 0.5: CCP's
  band, from the unrounded value, keeps those 19 at 0.4), Jumps from you (0 to 10 or more; grey with no gate route) or Region
  (two regions joined by a gate never share a colour; no cyan, amber or lilac, which mean focus, alerts and wormholes);
  three more from ESI's live data (build queue 065): Sov holder (who holds each system, from /sovereignty/systems, read at
  most once per its 5-minute Expires while it's on: by your standings, the holding alliance's side as a pilot of it would get
  it, your own alliance blue, NPC faction space khaki, unclaimed plain grey; or one colour per alliance, Region's palette and
  method, your own alliance green and no other alliance green while it holds a system; zoomed in, the alliance's logo in each system's circle, ringed in its colour, a capital with a ★; the gates between
  two systems of one holder drawn in its colour; the hover gives the holding corporation, since when, the development levels,
  ADM and the vulnerability window in EVE time; a line under the legend lists the five holders with the most systems in
  view), Jumps (past hour) (ship jumps, 0 / 1–9 / 10–49 / 50–149 / 150–499 / 500+) and Kills (past hour) (ships and pods,
  0 / 1 / 2–4 / 5–19 / 20+, or NPC kills in its settings, 0 / 1–49 / 50–199 / 200–499 / 500+), the last two from ESI's
  /universe/system_jumps/ and /universe/system_kills/, read at most once an hour. A system missing from those lists had
  none that hour. Before a read, or after one that failed (asked again after 60 s, 120 s, then 5 minutes, and only while
  the map shows that colour), every system is plain grey and the legend says "no data yet", never 0. Nothing of it is kept
  after the page closes. These three never fade with distance (only Only filters dim).
  Pressing the one that is on turns colour off (every system plain grey, no number). The colour is soft: mixed toward the
  map's background (80% of the colour zoomed out, 62% in a zoomed-in disc since build queue 065). Only, any number, every one that is on must match and any pick
  inside one counts: Security range (two ends, 0.1 steps, either order, comparing the number the map shows), Distance (Within N
  jumps until build queue 067): in Jumps, 1 to 30, counted as Jumps from you counts (by stargate, plus your jump bridges while they're on); in
  Light years, 0.1 to 20.0, the straight-line distance from your system rounded up to 0.01 exactly as the hover shows it, and only where a jump
  drive can land: not 0.5 security or higher (the number the map shows), not Pochven, not Zarzakh. Its quick picks are jump ranges at Jump Drive
  Calibration V, twice CCP's `jumpDriveRange`: 6 LY titans and supercarriers (3.0), 7 carriers, dreadnoughts and FAX (3.5), 7.5 command
  carriers (3.75), 8 Black Ops and Lancers (4.0), 10 jump freighters and the Rorqual (5.0). Intel reports, Kills from Intel, Wormholes, Sov upgrades and Sov hubs (below), Region pick (the regions you tick in its list, with a search
  and Select all; none ticked matches nothing but you) and Activity (past hour) (below). While one is on, the systems
  that match are bright anywhere on the map, a little bigger and in full colour, the rest dim, and no system fades with
  distance; hostile and neutral rings, the alert range's glow and your pin never fade; the legend's second line says what
  is on and how many match, and "N match ›" at the bottom left moves the view to each, nearest first. View: Paths to you
  (below), where no Only filter applies. A filter's settings button shows while you hover it, on or off (on a phone, beside a filter that is on). What you pick is kept in this
  browser (localStorage `tvMapStack`); a first visit opens on Security status. A ring marks a system with a report: its colour is
  the standing (hostile red, neutral grey, friendly blue), its size the gang (solo, 2–10, 11 or more); ✕ counts its
  kills by who died (build queue 066): after the amber ✕, friendlies lost (blue), hostiles killed (red) and neutrals killed (grey), in
  that order, a standing with none left out, within "forget reports after" (a victim whose side isn't known counts as neutral, as in
  Near You's badges); the hover says it in words. Hover a system for its route to you; press it to keep the route (past the
  map's reach too). A row in Near You or the Feed rings its system while you hover it; a press centers the map on it. A system picked from a row, the search,
  the match arrows, Favorites or Home is marked for 30 seconds or until the next pick; a pick draws no route. Drag or one
  finger moves it, the wheel or a pinch zooms it (over the map the wheel zooms instead of scrolling the page). The filters
  open from the funnel button at the map's left; a filter with a panel (Wormholes' list, Sov upgrades) has its own button beside it, and one such panel is open at a time. Near You
  is a panel inside the map, behind the radar button at the left (its count turns amber when a system is in
  your alert range); it stays open or shut as you left it, and centring the map uses the part no panel covers. Near You's range (Intel settings): from your alert range to
  the Feed's kill range, alert + 5 unless you set it. Map: within, in Intel settings: from Near You's range up to the Feed's
  largest kill range (30); it follows the Feed's range until you change it, and reports and names show only within it.
  Systems past Near You's range are faded, past the map's reach fainter still; past the Feed's range a system's kills
  aren't read. A route is the shortest one by stargates (one for each system,
  always the same); jump bridges, cynos, filaments and wormholes aren't in CCP's data.
- **Jump bridges** (build queue 041): Intel settings → Jump bridges, under Routes. Paste your alliance's bridges, one per line: EVE's
  structure name ("A » B - name"), "A → B", "A <-> B", two names with a comma, a tab or a space, or another tool's export with a
  structure id first (the id is passed over); on a line with an arrow the bridge is the last system before it and the first after it,
  so a copied row with more columns still reads. Each line is checked as you type: ✓ counted (with the distance in light-years), ⚠
  counted with why (the same system on two lines: an Ansiblex is one per system; more than 5 LY apart: an Ansiblex reaches 5, from
  CCP's data, type 35841's jump range), dim when it's the same bridge as an earlier line either way round (counted once), ✗ not
  counted (three systems with no arrow, one system, the same system twice, a system without stargates). Kept in this browser only
  (localStorage `dscanIntel`: `bridges`, `bridgesOn`), never sent. With Use jump bridges on the map on (off unless you turn it on),
  the map's own counts add your bridges, both ways: which reports and names show ("Map: within"), Jumps from you's colours and
  numbers, Within N jumps, the tooltip's "N jumps" (with "1 of the 3 jumps by jump bridge · by stargate only 10 jumps") and the
  search box's numbers; the bridges are drawn as green curves, as in the game. Everything that is about other players stays by
  stargate, since they can't use your bridges: Near You, its alerts, the Feed and its kill range, the alert range's glow and the
  fade past Near You's range on the map, and Paths to you. The map can't know a bridge's access list or fuel, so a counted bridge is
  one you said you have. Sov upgrades' Jump bridge kind is every system in this list, with the switch on or off. The bridges are
  drawn at 70% of the game's green since build queue 057 (the owner: "the bridges really drown out some of the other content").
  The bridge button in the map's zoom column (build queue 059; shown only while the switch is on, on by default) hides the green
  curves and their hover; the counts still use your bridges and a route's bridge step is still drawn. Kept in `dscanIntel` (`jbHide`).
- **Jump bridges by Ansiblex zone** (build queue 057): CCP's rules since 2026-09-22 (patch notes 24.01): a jump through an Ansiblex
  costs capacitor by the light-years from where it **arrives** to the owning alliance's capital: zone 1 up to 5 LY free, zone 2 to
  10 LY ×2, zone 3 to 15 ×6, zone 4 to 20 ×9, zone 5 past 20 ×15; only pilots of the alliance holding sov over the starting system
  may use it; an alliance that lost its capital pays zone 5 on every jump until a new one is set. So each direction of a bridge has
  its own zone. With Use jump bridges on the map on, while Intel runs or its map shows, the page reads ESI's `/sovereignty/systems` (who holds each
  system and which is each alliance's capital; public, kept in memory only, at most once per ESI's Expires, about 5 minutes). Your
  alliance is the EVE login's while it is Your pilot; logged out, each bridge's holder when both its ends agree. A bridge is usable
  when your alliance holds both ends; otherwise its row and its hover say why, and it is left out of Threat Vector's route and of the
  map's counts (drawn dashed and fainter). A direction's zone is the distance from its arrival to the capital, rounded up to 0.01 LY
  as the hover shows it (5.00 zone 1, 5.01 zone 2). Intel settings → Routes ticks the zones a bridge jump may arrive in (zone 1 only
  unless you tick more; localStorage `tvRouteJb`): Threat Vector's route takes a direction only when its arrival's zone is ticked,
  as one jump costing what a gate jump into that system costs. Usable bridges count on the map whatever their zones. Its tooltip
  lists each bridge step and its zone, the menu says "N by jump bridge", and the "(shortest N)" it compares with is over the same
  stargates and directions. Sending Threat Vector's route to EVE still sends every system as a waypoint: across a bridge the game
  routes between the two itself, so its own "Include Jump Bridges in Route" setting decides. Without the sovereignty data (ESI
  down, ROUTE-02) routes use stargates only and the map counts every bridge on your list.
- **Paths to you** (build queue 043): the bar's filter just before Wormholes. In place of the galaxy it draws the stargate routes
  to you from every system with hostiles, neutrals or kills inside your alert range (not Near You's range), as a tree: your
  system at the top, one row per jump. Every shortest route counts, so a system reached two equally short ways has both
  gates; a system on several routes is drawn once, and a gate's line is thicker where more pilots come through it, with an
  arrow toward you. Under each name: the count, the ships (or "hostiles" / "neutrals") and how long ago; then Camp, ESS and
  kills, the same rules as Near You's tags (the gate, who and the ISK in their hover), and since build queue 045 Bubble and a
  short WH / DRIFTER badge (a wormhole Intel read within "forget reports after"); a tag never adds a system to the tree. No security number: the name's
  colour carries it, its hover the number. Hover or press a system to light its routes, toward you and back to what feeds
  it; press it again, press your system or Esc to clear. Drag or two fingers move it, the wheel or a pinch zooms it;
  + / − / Fit at its top right. It's built from what Intel already has, nothing is asked of anyone, and it's drawn again
  only when what it shows changes.
- **Routes and setting your destination** (build queue 047): the map's drawn route and its tooltip's route list follow Threat
  Vector's route, from Intel settings → Routes; every jump count (Near You, alerts, the Feed, Jumps from you, Paths to you, the
  tooltip's "N jumps") stays the shortest by stargate (the map's own counts add your jump bridges while they're on: Jump bridges, above). The route passes the fewest flagged systems it can, however long the detour,
  then costs what EVE's own route would (CCP's route guide, developers.eveonline.com/docs/guides/route-calculation/: Prefer shorter 1
  a jump; Prefer safer and Prefer less secure with p = exp(0.15 × the security penalty): into null sec 2p, into low sec p or 0.90,
  into high sec 0.90 or p), then has the fewest jumps. Null, low and high come from CCP's unrounded security (0.0 or below, below
  0.45, the rest), not the map's rounded number: 19 systems show 0.45 and are low sec. Compared with ESI's own route on 40 routes at
  the build (every one the cheapest by this rule). Flagged: a gate camp, a bubble, hostiles, neutrals, a kill or the ESS reported
  within "forget reports after" (each a setting), and your avoid list; the destination and your own system never count; a clear
  report flags nothing. Send destination to EVE (EVE's route) sends EVE the destination only, and EVE plans the route with your game's
  settings (jump bridges and your game's avoidance list included); Send destination to EVE (Threat Vector's route) sends every system as a
  waypoint, in order, one at a time, so EVE flies that route (with Disable Autopilot at Each Waypoint on, it stops at each). Both use
  your EVE login with the Waypoints permission; a send that fails stops there, and the waypoints already sent stay in EVE. EVE
  answers OK while your character is logged off but the game drops the destination, so with Show when I'm online in EVE saying
  you're logged off nothing is sent (Retry sends, in case that is a minute behind), and otherwise the note says to send it in the game.
  EVE doesn't share your game's avoidance list with apps, so Threat Vector's route can pass through a system on it (as a waypoint the
  game keeps it); put those systems on Threat Vector's avoid list too.
- **Wormholes** (build queue 040): a line that says wh, wormhole or drifter (intel words, never looked up as pilots) with a
  system keeps that system as a wormhole (a Drifter one with drifter), with the line's time and who sent it, in this
  browser only (localStorage `tvWormholes`; nothing is sent anywhere), for 24 hours unless you change "keep wormhole
  reports for" in Intel settings (1 to 48 hours; anything older than 48 hours is deleted). The Only filter Wormholes
  matches every kept one anywhere in New Eden, past the map's reach too; with it off, a wormhole Intel read within
  "forget reports after" and the map's reach gets two thin rings and "WH · age", like a report. Feed rows and Near You show
  a Wormhole (or Drifter WH) badge. With Wormholes on (build queue 045; 058 for the holes that match every Only filter that
  is on), each such hole is a filled disc with a ring (zoomed in, a glowing ring around its circle), its tag a filled pill,
  a Drifter hot pink with its outer ring dashed; one reported in the last 30 minutes sends out a slow ring every 2.2 seconds
  (none when the device asks for less motion); a kept hole that doesn't match keeps only the thin rings, and only while it
  is a live report. Other reports keep their rings and names (058). "N match ›" at the bottom left moves the view to each
  in turn, nearest by gate jumps first, then newest. The list button beside Wormholes (while it is on) adds a system by
  hand (kept the set hours from then; shown only on the filter and in the list) or removes one; a removed one isn't
  brought back by the same line read again, only by a newer one.
- **Signature IDs and hole details** (build queue 044): in a wormhole line only, a reader runs before the system and pilot
  readers and takes what describes the hole, so none of it is looked up as a pilot or guessed as a system ("class",
  "then", "1-3" in "class 1-3"). A word that is exactly a system's name stays a system, and so does a part like "ZXB-4"
  when a system's name starts with it. It takes:
  - **Signature IDs:** whole ("RZL-429", "rzl429") or a part ("RZL-4", "RZL-"). Three bare letters count only right after
    wh / wormhole / drifter / sig / signature, or beside a wormhole type, and never when they are an intel, filler or ship
    word or a dragged-in name (so a three-letter pilot right after "wh" reads as an ID: the owner accepted that).
  - **The type** ("Z971") and where it leads: from CCP's data, each wormhole type's target system class
    (`wormholeTargetSystemClass`), written into the page by `tools/gen_wh_table.py`. K162 is the far end of a hole opened
    from the other side ("exit"); a type whose class CCP's data doesn't fix shows "?". A type goes with the ID written
    beside it, else with the only ID in the line.
  - **The class** ("class 1-3", "c5").
  - **Life, mass and size**, only when said plainly, in the game's own steps: life under a day, under 4 hours (EOL) or
    under an hour; mass over 50%, under 50% or under 10% (critical); size small, medium, large or XL. "Fresh", "new",
    "frig" or "caps" on their own are left out, because they can mean a ship in the line rather than the hole. Two steps of
    one kind in a line: the worse.

  Each system keeps up to 8 IDs, newest first, each with its type, class, details, Drifter mark and who reported it. An
  ID past "keep wormhole reports for" is dropped. A part joins the kept ID it starts (and a whole ID its part); a part that
  fits two kept IDs is kept on its own. A later line about one ID ("RZL crit") changes only what it says. Drifter is per
  hole: every ID in a line with "drifter" is a Drifter hole. The system stays a Drifter one while any Drifter hole, or a
  Drifter report with no ID, is kept, and the map's label counts them ("DRIFTER ×2"). A system with both kinds gets split
  rings, and on the Wormholes filter its disc (zoomed out) or glowing ring (zoomed in) is split too, with its own report's ring
  moved outside the wormhole's marks so the two don't sit on each other. The tags show on the Feed's line, on Near You's row (Intel reports only), in the list and on the map's label.
  In the list, × beside an ID removes it, and Drifter with it. The ID keeps a removal mark (for 48 hours), so the same line
  read again, an older one, or another line in the same second can't bring it back; a newer report does. Each system also
  keeps its last 10 lines as typed (for the newest 100 systems), with who sent them and what each set, under a chevron in
  its row. The Add form takes every property; adding one by hand leaves an "Added by you" line. The same words arriving again
  later are one line with a count ("×2").
- **Export and Import** (build queue 046): two buttons under the list's Add form. **Export** shows your list as text (JSON), selected,
  with a Copy button; the page sends it nowhere. It holds only the systems inside "keep wormhole reports for", their IDs and details,
  and their lines as typed, with every name replaced by "<a pilot>": each line is read again by Intel's own reader, and only the
  words it places (systems, ships, counts, keywords, signature IDs, types, the words describing the hole) are kept; anything else,
  a pilot, a corporation or a ticker, becomes "<a pilot>". The reporter is never written, nor your removals or settings. Lines you
  added by hand travel as what they set. **Import** reads someone's export (this tool's format only, at most 256 KB; systems on the
  map with matching names, times inside the last 48 hours, IDs, types and details the page knows) and shows what it would add before
  anything changes; "Add to my list" merges it. Two lines are the same report when their words match once names are replaced, so the
  same report from both lists is one line (yours kept, with its names). Details are worked out again from all of a system's lines:
  your own lines decide as Intel does (the newest that says it); a shared report fills in what yours don't say and replaces an older
  report, but never a value you set by hand: a newer shared report that disagrees shows as "!" beside the ID. A value with no line
  behind it is kept. A system or ID you removed comes back only with a report newer than the removal. A line that still decides a
  detail is kept when a system has more than 10. Imported holes count like Intel's reports (their hover says "from a shared list").
- **Sov upgrades** (build queue 053): lists you paste into the filter's panel, each kept on its own until you edit, replace or
  remove it (Remove has Undo for 6 seconds), in this browser only (localStorage `tvSov`, at most 10 lists of 100,000 characters;
  nothing is sent, exported or shared). A list is either `System <- Upgrade, Upgrade` lines, each upgrade named as in the game
  with its level as a trailing number ("Major Threat Detection Array 3"), or system names alone with what they have (Cyno
  beacons by default; any upgrade that has no level, but the jump bridge). The upgrade names come from CCP's published data
  (the four sovereignty hub upgrade groups). Each line is checked as you type: ✓ read, ⚠ read but a word isn't an upgrade's
  name (named), ✗ not read (an unknown system, or no upgrades on the line); a system twice in one list says "also on line N".
  The panel lists the kinds your lists hold (Ratting, Exploration, Navigation, Mining, Other) with how many systems have
  each, one checkbox per kind (a new list's kinds start ticked); the levels are in the hover, and a Level row (058) ticks
  levels 1, 2 or 3 for the kinds that come in levels (any ticked level counts; none ticked, any level). With the filter on,
  systems with a ticked kind stay bright anywhere on the map, past its reach too, and the rest dim; your own system never dims; hovering a
  system names its upgrades with their levels. A browser whose storage is full keeps the lists for the visit and says so
  (INTEL-11).
- **Sov hubs** (build queue 068): systems whose sovereignty hub has a fight coming up or is vulnerable, from ESI's public lists (no
  login). Two kinds, each with a tick and its hours in the filter's settings, any ticked kind counts: Fight coming up, a sov fight
  in the system (ESI's `/sovereignty/campaigns`: hub defense, TCU defense, station defense or a station freeport) starting within
  0 to 48 hours (24 by default), a fight under way always; Vulnerable, the hub's vulnerability window (from the same sovereignty
  read as Sov holder) open now or opening within 1 to 24 hours (now by default). A hub in a fight has no window (ESI gives none).
  The fights are read every 2 minutes and the windows every 5 while the filter is on and the map updates (it updates while Intel
  runs; with Intel stopped the map keeps what it last read, and the legend's "ESI HH:MM" says when that was); nothing is kept
  after the page closes. What matches is worked out again with each read, each setting and each minute. Before a read the
  legend says "no data yet", never 0. While Fight coming up is ticked, a fight that matches every Only filter gets a tag, "SOV
  19:45" (its start in EVE time) or "SOV now" once it has started. The hover gives each fight's kind, start or how long it has
  been under way, the defending alliance and the score (a freeport's taking part instead), that command nodes can be anywhere
  in the constellation, and the hub's window with how long is left or when it opens; with Sov holder's colour on too, the window
  is said once. Your choices are kept with the other filters (`tvMapStack`: `only.hub`, `hub`, `seen.hub`).
- **Activity (past hour)** (build queue 069): systems with at least N of one kind in the past hour, from ESI's public hourly counts
  (`/universe/system_jumps/` and `/universe/system_kills/`, the lists Jumps and Kills (past hour) colour by; no request of its own and no
  login). One kind at a time in the filter's settings: Jumps (ship jumps through the system), Ship + pod kills (ships and capsules killed
  there, added together) or NPC kills (ratting). Each kind keeps its own minimum (Jumps 50, Ship + pod kills 1, NPC kills 200 by default),
  on the steps 1, 2, 3, 5, 10, 15, 20, 25, 30, 40, 50, 75, 100, 150, 200, 300, 500, 750, 1000, 1500, 2000; a typed number goes to the
  nearest step. A system missing from ESI's list had none that hour (0); before a list is read nothing matches but your system and
  the legend says "no data yet", never 0. Only the picked kind's list is read, at most once an hour, while the filter is on and the map
  shows (with Intel off it is asked for after a filter press or a move and when the tab comes back, never by a timer); nothing is kept after the page closes. The legend says "at least N … in the past hour", how many
  systems on the map have that many, and "ESI HH:MM", the EVE time the counts are as of. The hover gives the system's count of the picked
  kind, unless Jumps or Kills (past hour) is the colour, whose own line already says it. The filter adds no numbers to the map: put the
  matching colour on to see them. Your choices are kept with the other filters (`tvMapStack`: `only.act`, `act`, `seen.act`).
- **Your system and jumps:** your system comes from your character's Local log, or from EVE with Use my game location
  on, whichever is newer. While that switch is on and you're logged in, You is the logged-in character (its system from
  EVE alone when the folder has no Local log for it); the character picked in Intel settings is You again after Log out
  or with the switch off. Jumps are gate jumps from EVE's published stargate data (no wormholes; your jump bridges only on the map, while they're on); the
  table is checked against each new EVE build every day.
- **Buttons:** a pilot's name opens them in the Pilot Analyzer, in their ship when the line says it. Press a system,
  corporation, alliance or ship to show only it in the Feed; the chips under the filters say what's on (× removes one;
  press it again for everything). Near You itself is never filtered; its panel scrolls, and the count below says
  how many systems are out of view. A kill badge there shows its kills' value together. The radar icon beside a system
  in Near You sends its pilots and ships to the System Analyzer; Restore my paste puts yours back.
- **Privacy, the folder and tabs:** nothing from your logs leaves the browser except the words looked up on ESI, and
  nothing is kept after you close the page but wormhole reports and sov lists. Chrome or Edge read the folder once you allow it, and ask again on a later
  visit: Allow this time (this visit only; Chrome may also take it back while the tab is in the background, which stops
  Intel reading), Allow on every visit (no more questions) or Don't allow. Until you answer, step 1 shows Allow reading
  and steps 2 and 3 wait for the folder. The logs are read every 2 seconds, also in a hidden tab. Intel runs in one tab
  at a time: another tab shows it's on and can take it over with Move Intel to this tab, or its own power key.

## Wormholes (the Wormholes tab)

- **What's recorded** (v2026.11.14.1, build queue 048): each reading of your system, from your Local log ("Channel changed to Local") or from EVE
  with Use my game location on, the newer winning as in Intel. A change of system with a wormhole system on either side is a connection, from the
  system you were last in: the game never says which hole you took, but J-space has no gates. A change where EVE's answer says you're docked
  (a jump clone, a pod death) adds the system and no connection; the Local log can't tell, so such a jump read only from the log draws a
  connection you can delete. Two hole jumps between two readings show as one connection.
- **Systems:** CCP's static data (the SDE): every system with an ID from 31,000,000 to 31,999,999, its class from the system, else its
  constellation, else its region (only the five Drifter systems carry their own), its effect from its secondary sun's effect beacon
  (Black Hole, Cataclysmic Variable, Magnetar, Pulsar, Red Giant, Wolf-Rayet). Each static is coloured by where its type leads (the same
  table as Intel's wormhole reports).
- **Statics** (build queue 061): CCP's data doesn't list a system's statics, so the page carries Wanderer's community list (an open-source
  wormhole mapper, MIT license; the file and its commit are named in the page's `INTEL_WH_STC`, written by `tools/gen_wh_statics.py`, which a
  scheduled job compares with Wanderer's newest twice a day). A system shows the list's statics until you type your own, which replace them;
  clearing the field brings the list's back. The list's are never saved, shared or exported. They're listed by where they lead in CCP's class
  order (C1-C6, highsec, lowsec, nullsec, Thera, shattered, Drifter, Pochven). A static's hover adds CCP's own numbers for its type: how long it
  lasts at most, the mass it takes in all and per jump, and any mass it regains. CCP's numbers differ from Wanderer's for some types; the page
  shows CCP's (the owner). The statics are matched by system ID, never by name, and used only while they follow the page's own list of
  wormhole systems.
- **Types** (build queue 083): a lookup of which hole types can appear in each kind of system and where each leads. Where a type leads, its
  lifetime and its masses are CCP's (the same tables as above). CCP's data doesn't say where a type can appear (a wormhole type carries only
  where it leads, a target distribution, its lifetime and masses), so that comes from Wanderer's `wormholes.json`, its `src` list, at the same
  commit as the statics (`IT_WH_FROM`, by `tools/gen_wh_statics.py`; the same twice-daily job). Its class names map to the page's: thera Thera,
  c13 shattered, drifter a Drifter system, pochven Pochven, cN-shattered "only in shattered CN systems"; `jove` is left out (every type listing it
  also lists highsec, lowsec and nullsec). Types found in every class from C1 to C6 sit on their own "Any C1–C6" row, not repeated on those six;
  they stay on the other rows Wanderer lists them for. A type is filled ("a static") on a row when some system of that class has it among its
  statics in the page's statics list above; Wanderer's own static flag isn't read. Two types the page knows from CCP (R327, O753) aren't in
  Wanderer's file and appear on no row. The row lit is the system in focus: a J-space system by its class, a k-space system by its security
  (0.5 up highsec, 0.1-0.4 lowsec, else nullsec), a system in Pochven's region as Pochven. Nothing is kept.
- **Intel in a hole** (build queue 113): paused. There are no gates to count from, so there are no jump counts, no Near You and no alerts, whatever your
  chain says about where you came in; new kills aren't read either (none would be in range), and once you're back in k-space the reader goes on from
  where it stopped, at most the last 240, listed without an alert. Your intel channels are still read and their reports stay on the map. The map shows the whole galaxy, with
  EXIT on every k-space system the wormhole map in front leads to; with a route drawn, it shows the route.
- **Where a jump is recorded** (build queue 113): on the map in front. With a shared map in front your own map gets nothing, unless "Record jumps on my own map
  too" is on (Wormholes settings; off at first; tvWhRecOwn). A jump the shared map can't take (offline, a Viewer, Track off, a character not shown
  there) is saved nowhere and a line says so. The page opens on the map that was in front last (tvWhFront), and connects to it, when a character is saved in this browser.
- **Kept:** in this browser only (tvWhChain), until you remove it; nothing expires.
- **The system menu** (v2026.11.15.2, build queue 051): a status (Home, Friendly, Looking for, Warning, Target, Dangerous) drawn as the box's
  border, a tag of up to 8 characters, and Lock: a locked system keeps its place (a drag, alone or in a group, and Rearrange leave it) and can't be
  removed until it's unlocked; its connections can still be deleted. Kept in this browser only (tvWhMarks), beside the chain.
- **The System panel** (v2026.11.17.1, build queue 056): behind its button at the map's top left; a click on a system only puts it in focus (137). Open or shut as
  you left it, in this browser only (tvWhPanels).
- **Signatures** (v2026.11.17.2, build queue 059): the Probe Scanner's list pasted into the System panel for the system in focus, one row per
  line split by tabs (ID, scan group, group, name, signal, distance; distance isn't kept), every row with an ID kept (signatures, anomalies,
  structures), at most 150 a system. A paste adds new IDs and updates kept ones; an empty group never replaces a known one (the game shows the
  group only from a high enough signal). With Lazy update on, a paste is the whole list: IDs missing from it are removed, always after you
  confirm. Colours follow the game's signal bands (under 25% red, under 75% orange, under 100% yellow, 100% green). Undo takes back the last
  paste (memory only). Kept in this browser only (tvWhSigs; the panel's fold and the Connections list's sort in tvWhSecs).
- **Each side's signature ID** (059): a hole has one ID in each system, kept per end (tvWhEnds); life, mass, size and Drifter belong to the
  hole (tvWhChain). An ID set before 059 can't say which side it was on: it shows on both as "side not known" until a side gets its own. + Add's
  ID goes on the end in the system it's linked to. A scan never sets a connection's ID; it only marks an end whose ID wasn't in a lazy scan.
- **Share** (059): your chain as text (`{tv: 'wormholes', v: 1, sys: [], chain: {...}}`) or a link (`#wh=`, the same text deflated, at most
  1,800 characters). Never in it: positions, locks, where you are; notes and who's there only if ticked. An import is checked (known systems
  whose names match, known values only, limits counted) and shown first; adding it takes a press: per field the newer edit wins, status and
  tag only fill empty ones, signatures per ID the later scan, and nothing of yours is removed or moved.
- **Remove all** (059): every system not locked, with its connections, marks, signatures and end IDs, after a question; Select all puts every
  system in the group.
- **EVE-Scout's holes** (v2026.12.31.2, build queue 138): EVE-Scout's volunteers publish the wormholes out of Thera and Turnur. The page reads that list
  straight from them, only when you use it or a system is added to your map or entered, and at most once in 5 minutes; the request carries nothing about you. The list can itself run 15 minutes behind,
  so "3 min ago" is when the page asked. An entry missing a field the page needs, or naming a system it doesn't know, is left out.
  With "Use EVE-Scout holes in route mapping" on (Routes, Intel settings → Routes, or their map's panel; off at first), routes on both maps search gates, the bridges you can use,
  your chain and these holes together. A hole your ship doesn't fit is skipped (small: frigates and destroyers; medium: up to battlecruisers; large: up to
  battleships; extra large: freighters; capital; a size not known counts as small), and so is one with under an hour left, since their times can run an hour
  long. The same connection on your own map wins. Mass isn't in the list. Jump counts, alerts and Near You don't use them, and they never count as a
  way home when the page says who would be stranded. On your own and shared maps a T marks a system one of their holes leads to (lilac: Thera, gold: Turnur;
  v2027.01.01.1), until that hole's time runs out or it leaves the list. Their map (in Maps) is read-only; your jumps go on the map that was in front before it.
- **Turnur and other k-space holes** (138): a jump into or out of Turnur is recorded as a hole when no stargate joins the two systems, whether EVE-Scout lists
  it or not; any other pair of k-space systems only when they list it. The page must have seen both ends itself: the first reading after a gap adds nothing,
  nor does one EVE says is docked. Dying, a clone jump or a cyno can look the same in the Local log, so one that isn't on their list comes with Undo.
  A recorded jump that matches one listed hole gets its signature IDs, types, size and time left where yours are empty.
- **Sending a destination through the chain** (v2026.12.29.5, build queue 137): the way is the one Routes shows from where you are. EVE can only route by
  gates, so it gets the next stretch: from a wormhole, from the exit to the system; from k-space, the way to the chain's entrance. EVE's route sends that
  stretch's last system, Threat Vector's one waypoint a jump. Threat Vector's is drawn on Intel's map, follows you jump by jump and goes when you arrive (memory only).
- **EOL and probably gone** (137): a hole with 4 hours or less left is EOL; one past its time, or found over a day ago with no life set, is probably gone. A life worked
  out from the hole's type counts too. Routes still go through such holes, and say so.
- **Signatures by type** (v2026.11.20.2, build queue 062): the Type heading sorts as the game's Probe Scanner does: rows with no group yet first,
  then Wormhole, Gas Site, Data Site, Relic Site, Ore Site, Combat Site (the owner's look in the game; "asteroid belt" read as Ore Site), then
  any other group A to Z, and inside a group the latest paste's order (a row not in it after, in its old order). Type became everyone's sort once
  (a sort picked after that is kept).
- **Effects** (062): a system's effect with CCP's numbers for it, from the game's 36 effect beacons ("Class 1-6 <effect> Effects"), each as a
  percent change: a multiplier as (value - 1) x 100, a resistance bonus as the change in damage taken. The strength is the beacon's own class,
  read from CCP's data by `tools/jump_table_update.py` (shattered and Drifter systems needn't match their class); until a table carries it, a
  C1-C6 system's class, and no numbers for shattered and Drifter systems (the owner: "no guessed numbers"). Text only: no fit's numbers change.
- **Routes** (062): one search from where you are (or a system you picked, Routes from here) over the stargates, the jump-bridge directions you
  can use and every connection of your chain both ways, in the order Intel's own route uses: the fewest flagged systems on the way (Intel
  settings → Routes' avoid options), then CCP's route cost by security band (a jump into J-space costs as one into nullsec), then the fewest
  jumps; Shortest counts jumps only. The quick rows are Home (a system with the Home status), the nearest highsec and the nearest lowsec by that
  same order; then the systems you pin (tvWhRoutes, in this browser). Worked out again only when where you are, the chain, the pins, the
  settings or the flags change. Your statuses never change a route. A row's arrow sends its system to EVE (Sending a destination through the chain, above).
- **Holes you jump through, in Intel's list** (062): a change of system between k-space and J-space (not docked) puts that k-space system's
  hole in Intel's Wormholes list with the J-space system it leads to and its class, merged into a report already there (its IDs and lines
  kept); leaving a chain adds the exit the same way. A setting in Intel settings, on unless you turn it off (kept in tvWormholes). The k-space
  side's ID typed later on the Wormholes tab fills it in; removing either never removes the other.
- **Your chain stays on the Wormholes tab** (build queue 066; 062 had marked your chain's k-space ends on Intel's map): only Intel's own
  entries are drawn there, so a hole removed from Intel's Wormholes list is gone from the map even while an old chain still names that
  system; your own jumps between k-space and J-space still add an Intel entry (above), which the list can remove.
- **Mass: crit or roll a hole** (v2026.11.23.2, build queue 070; Project doc roadmap/hole-mass-plan.md): the Mass button works out steps, never
  sends anything to EVE.
  - **The hole's numbers** are CCP's for its type (total mass, mass per jump; `IT_WH_LIFE`). A new hole's total is taken as anywhere within
    ±10% of the type's, and Show Info's words as more than 50% / less than 50% / less than 10% left (both secondary sources, checked in the
    owner's hand test). The 8 small holes that regain their mass get no steps.
  - **A ship's masses** come from the fit's own calculation (the same as align time: plates, rigs, a Higgs Anchor, modes): prop module off
    ("cold"), the fitted prop module running ("hot"; the hole takes the mass you have when you press jump), and with a Zero-Point Mass
    Entangler the fit worked out again with it running and the prop modules only online. A typed hull is its mass, plus a MWD of its size for
    hot, and says it counts no plates, Higgs Anchor or ZPME.
  - **What could be left:** the totals and amounts left that every answer so far allows, as small boxes covering the whole range; a box stays
    while any hole in it fits every answer, so the real hole is always in one (LESSON #177). The odds shown are the share of boxes that could
    have that little left.
  - **A step** is a group of ships jumping the same way, then one Show Info. With everyone on your side, the heaviest group that can't close
    the hole goes out, and only if it can also come back (cold, lightest first; for Roll it only the last one back may close it). Ships on the
    far side come back, the heaviest last. A jump that could close the hole is shown as safe only when everyone then ends on your side; for
    Crit it never. A finisher waits until the hole says less than 10%, unless it's the only safe step: then it goes, alone (the
    fewest finishers, the heaviest), and stays a finisher (build queue 080); or unless nothing is safe and its step has at most half the odds
    of going wrong of the best step without it (build queue 103). At the end of a roll, the last ones home come in the way that closes the
    hole, not with a ZPME that would leave it open for another round (103). Polarization: no ship
    jumps the same way through the hole twice within 5 minutes (a nearly as heavy group that is free goes instead of a wait).
  - **A look a step ahead** (build queue 081): when that step is safe, the page also tries up to 7 other safe groups (identical ships, same
    side, mode and polarization, count once; none sending more finishers), plays each out to the end with the rule above against 15 of the
    holes the answers still allow (the least and most left included), and shows another group only when it is no worse on all four of: runs
    that fail, the risk met on the way, the slowest run and the average run, and better on one. A risky step is never changed and never
    picked. It scores from a minute after the last jump (never past a polarization still running), so the same answers give the same step
    after a reload; after 1,000 rule steps (or half a second) it keeps the plain rule's step. The line under each answer names the step it
    will show after that answer. It is not strand-free: a hole that leaves the last few tonnes for a 50 t ZPME jump can still close on that
    jump (shown as risky, with its odds).
  - **When nothing is fully safe** the step shows the least risky jump, its odds and how light a ship would have to be ("a ship under N t",
    rounded down to 100 t). The estimate beside the heading is a quick run against nine holes the answers still allow, spread through them (the
    least and most left included), taking the plain rule's steps (build queue 081): how many steps and how long, counting a minute a step and the polarization waits from each jump; a run still going after 80
    steps shows as "80+" and "over" its time, and a run that strands someone isn't counted (its odds are shown instead).
  - **When the safe way is slow** (over 30 minutes, often a light ship's small trips: a Heron alone makes about 40 round trips in 80 steps,
    at least 5 minutes each), the step also offers the least risky group at least twice as heavy, with its odds and how long the plan takes
    if you keep taking the faster jumps (never one sending a finisher when the finisher is the only safe step). It is never chosen for you:
    pressed, that one step is the faster one, with "Back to the safe way"; the step after it is chosen as before.
- **A system's bookmarks** (build queue 111; roadmap/wh-bookmarks-plan.md): a paste of the game's Locations list is read line by line from the
  first column only: an optional `.N` or `*N`, three capitals (the signature), where it leads (C1 to C6, C13, C1-3, C4-5, High / Low / Null or HS /
  LS / NS, Thera, Pochven) and the hole's type. `*` lines (the way home) and lines without a signature, or without either a destination or a type, are
  left out. For each static the first bookmark of its type is that static, else the first one with no type leading where the static leads. The rest are
  other holes; each counts in the card's "+N" until its three letters are on one of the system's connections. Only the letters, the destination and the
  type are kept, for 24 hours: in this browser (tvWhBms) for your own map, on Threat Vector's map server for a shared one, where the last paste for a
  system wins.
- **The Sites guide's fit check** (build queue 116; roadmap/combat-sites-d2-plan.md): a My Fit or a pasted one (worked out once, not saved)
  against a site's waves (a "0-2" counts as 2). Damage is what lands, both ways (build queues 121 and 122; roadmap/combat-sites-d3-plan.md).
  - **What lands on you:** each Sleeper circles you at its own orbit distance and orbit speed (CCP's "speed that entities fly at when not chasing a
    target", not the chase speed), and its guns and missiles go through pyfa's own hit and missile formulas against your signature and speed, its
    missiles with its own explosion and flight multipliers. You fly with your afterburner on and your MWD off (scrams switch it off, and its signature
    cancels its speed), in every direction in turn (12), averaged; Bastion and siege stand still. While a webber lives you're webbed, every cycle,
    with pyfa's stacking and your web resistance, and faster once it dies. A sentry tower stands still, at an assumed 30 km (CCP's data gives no
    distance). An average hides single hits. A wave's line gives both numbers, with everything alive.
  - **Barely hit:** a quarter or less of your guns' (or launchers') raw damage lands on that Sleeper at its orbit, or closer in if you're faster than it
    flies there, with the best of the ammo aboard, you standing still against its circle. Those inside your smartbombs' reach are named apart.
  - **Drugs in cargo** count here as taken, one for each booster slot the fit hasn't filled, the first one listed, side effects off; the box names
    them. The Fit Analyzer leaves them in the cargo, as pyfa does.
  - **Your damage** on a Sleeper is what your guns, launchers, drones and fighters land on it at its orbit, flying at its orbit speed across your line of fire,
    through pyfa's own formulas, with your own webs and painters as the fit has them. Faster than it flies there, you close in when more lands (24 steps). The
    box's "DPS raw" is the Fit Analyzer's (guns with no charge loaded take its best cargo guess).
  - **Smartbombs** hit every ship whose orbit is inside their reach, all at once, while the guns and drones work down the others; then the guns help. In a wave whose
    trigger they reach they wait until the ships out of reach are dead, since they can't spare one (a tougher ship in their reach can then outlive it).
  - **Kills:** each layer's HP over what lands through its resistances, less (on armour) its own repairs and the living Sleepers' remote repairs, shared out evenly
    among the damaged ones. Nothing left that can die, or over an hour, is "can't finish it", with the reason: barely hit, or the repairs. While each Sleeper lives,
    the damage on you is what every living one lands, added up, so it drops as they die.
  - **Kill order:** Standard is scram, web and neut first, then remote repairers, then the most damage; the trigger last. For your fit tries the orders of the wave's
    lines (warp scramblers stay first, so you can leave; a wave of more than five lines moves one line at a time until nothing gets better) and is used in a wave only
    when it changes the result or is over 10% sooner. Only the last ship of the trigger type calls the next wave, so the others may die earlier, except where players
    report the next wave with one of them left, and where your smartbombs reach them.
  - **Ammo:** one kind a wave, the best of what's aboard; a second only when it changes the result or is over 10% sooner, the swap's time counted (CCP's reload time;
    lasers swap at once). Reloading the same ammo isn't counted. Ammo that isn't in the fit is tried by the same rule, every charge the guns take, and said on its
    own line; no verdict or time counts on it.
  - **Your tank:** shield and armour start full each wave (the pause before the next one tops you up); your repairers, passive shield and
    ancillary repairers' clips as the matchup's time to kill has them, carried from one Sleeper's kill to the next.
  - **Your capacitor:** pyfa's own simulation, one for the wave, from the level the wave before left; every Sleeper neut cycle lands, through
    your neut resistance, and stops when its Sleeper dies; the guns take what the wave's ammo needs (of two, the thirstier); smartbombs count for as long
    as they have something in reach, from the wave's start; your propulsion module isn't counted (the note says so). A wave whose capacitor runs dry is worked out again with one capacitor
    repairer off (the one that costs most capacitor per HP); if that holds without running dry, the guide says so.
  - **The optional Drifter** (build queue 133; roadmap/sites-drifter-plan.md), after a C5 or C6 combat site: a fight of its own against one ship, never part of the
    site's answer. The Drifter Recon Battleship, or the Response when the ship you pick is a capital (a Rorqual isn't one here). You start with a full tank and a
    full capacitor. It stays at its 40 km orbit, all four damage types come from its guns, and every neut cycle lands. Its shield recharges by EVE's own curve while
    you shoot it, worked out a twentieth of the shield at a time; the ammo is the one that is through shield, armour and hull first. If the capacitor runs dry before it's
    dead, that counts as "don't attack" for a fit whose guns, hardeners or repairers use capacitor; any other fit fights on, and the guide says so. One repairer off is tried
    as for a wave. That it may leave when its armour gets low isn't counted.
  - **Gas sites:** the Sleepers that come later count as their first wave; a site whose next waves aren't reported says so.
- **An NPC's details** (build queue 120; roadmap/npc-view-plan.md): the panel an NPC's name opens is read from EVE's own type answer (its attributes and
  effects, any type of the "Entity" category), kept as every type is. Damage is raw: guns are its damage multiplier times its four damages every shot,
  missiles the type it fires times its missile multiplier; the DPS leaves out a superweapon, a smartbomb and siege, each its own chip. Its repairs count
  every cycle (what CCP's "delay chance" does to them isn't described anywhere). EWAR shows the effect's own range, strength and its chance a cycle: under
  100% it is said, a chance of 0 isn't shown (it never uses it), and an effect with no chance given says so. EHP is each layer's HP over its average
  resistance, passive shield regeneration the recharge curve's peak, as a ship's. Weaknesses averages the resists over the HP of the layers; damage types
  within a point of each other count as one, so most Sleepers have no weak spot. What it shoots first and when it switches isn't in EVE's data.
- **Shared maps: which of your characters are on one** (build queue 107, delivery 4a; roadmap/characters-d4a-plan.md): each connection proves
  every character saved in this browser to Threat Vector's map server in one step (the server checks each one's EVE login, then forgets the
  logins; nothing about them is stored), and each map asks which of them go on it, kept in this browser (tvWhShare). Nothing of yours is
  shared on a map until you answer. Each character you put on a map that is on its access list (and not Blocked) is its own entry in its members
  list, with its own role: a connection may do what the best of them may, and every one of them shows. One not on the list, or Blocked, is left
  out on that map ("not on this map's list: left out"); the others still connect. A tracked one also sends its system and, while it's in the
  game, its ship type; a Viewer's position isn't taken. A logged-off character's last place goes only with the map's own switch on. The server
  sends who's on and where pilots are in character-id order, and pilots at most every 5 seconds, so a member's characters don't arrive as one
  group, but they still connect and leave together, so other members may guess they belong to one person. A tracked character's jumps go to
  the shared map in front when that character is on it, and to your own map while that is in front or records too.
