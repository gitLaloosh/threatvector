# Shattered systems mockup (on 099's prototype)

Research session 2026-12-12, main 2b4241b. Research note: `claude/roadmap/wh-shattered-research.md` (section 6 has the owner's answers). Built on 099's mockup (`claude/roadmap/wh-map-look-mockup/`: `data.js`, `looks.js`, `build.py` are taken from there unchanged; `looks.js` is patched, not copied).

The owner's decisions it shows (2026-12-12, from the question dialog):
- "Purple bar (Recommended)": a shattered C1–C6 card is drawn as the specials are (C13, Thera, Drifter): the 4 px purple bar (`--it-wh`) and the class word in purple; far out its tile fills purple. Row 1 is unchanged. C13 needs nothing new.
- Thera "No mark (Recommended)".
- Default size S on connections touching a C13 "Yes": with no size set, the gauge's letter is a faint S and the line is drawn small; the gauge's hover card says "default: every hole in or out of a C13 is small-ship". Computed when drawn, never stored.
- Also: the system's hover card's Class row reads "C4 · shattered" with a dim line ("no structures · extra k-space static · ice and rich ore"; C13: "frigates and destroyers only · no structures"), and the System panel gets a "Shattered" row in the panel's own `.wh-kv` (phones have no hover card). The mockup's Key has the legend lines.

Mockup only: shattered C1–C6 are found from their six constellations (A-C00325 … F-C00330); the build reads `INTEL_WH.sh` (CCP's planets, the note's section 7). The minimap is not changed in the mockup (the plan names it: shattered systems purple there too).

Files:
- `shatter.js`: `mkShattered`, `mkSmallOnly`, `mkShLine`, the System panel row (wraps `whSumHtml`), and two shattered systems added to 099's made-up chain (a shattered C4 with no effect and a shattered C5 Red Giant, CCP's own system names) plus a C13–nullsec connection with no size.
- `patch_sh.py`: six string changes to 099's `looks.js` (each must match once): `python3 -I patch_sh.py looks.js looks_sh.js`.
- Build: `python3 -I build.py <index.html of main> wh_shattered_mockup.html data.js shatter.js looks_sh.js` (099's `build.py`; the order matters: `shatter.js` wraps `mkReady` before `looks_sh.js` reads it).
- `shot_sh.py`: `python3 -I shot_sh.py wh_shattered_mockup.html shots` (1440: whole map, far out, hover cards of the shattered C4, the C13 and the C13's default-S gauge, the System panel; 390: map and panel; prints page errors and sideways scroll).

Checked 2026-12-12: no page errors and no sideways scroll at 1440 and 390. check_pii: 0 problems apart from the page's own CCP login button (the one embedded image expected); run without the names list (the session has no matching copy), and the scripts hold no player names (read by hand). The build session runs it again with the owner's list.

**Moved to the repo with build queue 099** (v2026.12.13.2): `shatter.js`, `patch_sh.py` and this README. The screenshot helper `shot_sh.py` stayed in the Project (not needed to rebuild the mockup). In 099 this mockup is one layer of `Claude outputs/wh_map_look_mockup.html` (see `roadmap/wh-map-look-mockup/README.md`).
