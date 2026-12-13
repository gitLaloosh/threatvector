# Several characters, delivery 2: saved logins, the Characters tab, the switcher, four login bugs (plan)

Status: **BUILT 2026-12-13, build queue 097, v2026.12.13.1** (branch `097-characters-d2`; see "Built" at the end for where the build differs). Was: **PLAN READY 2026-12-12, queued as 097** (claude/build-queue/097-characters-d2.md; the owner, 2026-12-12: "yes"). Research session, read against main 58583c7 (v2026.12.12.1). Research and the owner's decisions D1–D20: `claude/roadmap/characters-research.md` (this plan covers its delivery 2 and delivery 0 only; deliveries 3–5 are not planned here). Mockup `characters_mockup.html` (sent 2026-12-12; scripts `roadmap/characters-d2-mockup/`; 75 checks at 1440 and 390 px, 0 failed; check_ui_rules 0, check_subtext 0, check_html_sinks baseline on the patched page; check_pii 0 with the names list, only CCP's login button image flagged, as expected). check_plan_sources 0 problems. Panel review: not run for this plan (the owner, 2026-12-12: "No, the 12-11 panel is enough (Recommended)"; the design was reviewed 2026-12-11).

## 1. What it does
- Every character you log in with EVE is **kept in this browser, for all its tabs, until you remove it**. No more "the login is for this tab".
- The profile's **EVE tab becomes Characters**: your saved characters (the selected one on top), then the characters known only from a Local log, each with Track; Add character; Revoke all. The four EVE feature switches move under them as "EVE features".
- A **▾ beside the Pilot lamp** opens a switcher: your characters, the selected one ticked, Add character…, Manage characters….
- The **selected character is Your pilot** (`dscanSide`, as today): Intel's You, standings, online status, waypoints and the shared map follow it, in every tab.
- **Four bugs in today's login code are fixed** (section 9): they would log people out, or revoke another tab's login, once logins are shared.
- **Delivery 0 comes with it:** one stand-in for CCP's login with several made-up characters, for every login check (section 11).

## 2. The owner's decisions
From the research (`characters-research.md`): D1 one selected character for everything, easy to switch; D4 one trip per character, a pre-ticked permission list ("Everything when added (Recommended)", then "Pre-ticked list (Recommended)"); D5 ship type included ("yes add it"); D7 placement to the panel ("let the panel chew on this one when we do the review."); D17 mockup ("Yes (Recommended)"); D19 page size may rise ("bump up acceptable page size if you need to for now"). The panel's answer for D7: the EVE tab grows into Characters, rows not cards, a separate ▾ beside the portrait opens the switcher.

Asked 2026-12-12 (multiple choice; all "(Recommended)"):

| # | Decision | His answer |
|---|---|---|
| E1 | The tab is renamed **Characters**; the four feature switches go under the rows as "EVE features"; the EVE lamp keeps its glyph and opens it | "\"Characters\", switches below (Recommended)" |
| E2 | Rows show **only what's known now**: the selected character's online and game location (today's features), tracked characters' Local-log state; ship and every character's online arrive with delivery 3 | "Only what's known (Recommended)" |
| E3 | **Ship type is asked for now** (pre-ticked), so delivery 3 needs no second trip | "Yes, ask now (Recommended)" |
| E4 | **Only the first character added becomes the selected one**; later ones are added with a line "Added X." and Switch to it | "Only the first (Recommended)" |
| E5 | Removing the selected character: **the next saved character** becomes Your pilot; with none left, Your pilot is cleared | "Next saved character (Recommended)" |
| E6 | Typing a pilot with characters saved: **the typed pilot is used**; the logins stay saved, none selected; EVE features pause until one is picked | "Typed pilot is used (Recommended)" |
| E7 | **`browser-extension/` is no longer published** on the site, and a publish check refuses any served page other than index.html that runs script | "Stop publishing it + check (Recommended)" |
| E8 | No panel review of this plan | "No, the 12-11 panel is enough (Recommended)" |
| E9 | **One login button, one flow:** every row's button that logs a character in says **Log in** (a login EVE ended and a Local-log character alike; the row's line says why), and both open the permission list first, for that character; a saved one's list starts ticked as its permissions were | [stated] 2026-12-12 (of the mockup) "do we need to distinguish between \"Login\" and \"Log in Again\"?", then "yes" to one word and one flow |
| E10 | **One pattern for removing a row:** the trash button (`button.wh-lib.dl`, `WH_LI.del`, as the Wormholes lists' Delete selected), never the × close button, which only closes panels | [stated] 2026-12-12 (screenshots of the rows' × and the Wormholes list's Delete selected) "can we try to stick to a pattern?" |
| E11 | **A login check when the Characters tab opens, no renew button:** each saved character that isn't the selected one and is `ok` gets one renewal, at most once an hour per character across tabs; EVE refusing it marks the row "EVE ended this login" (nothing revoked) | [stated] 2026-12-12 "should we add a \"renew token\" button as well so users can refresh any timeout associated w/ their other pilots' auth?", then "yes" to the check instead (refresh tokens don't time out; only a revoke or CCP ends them, which a button can't undo) |
| E12 | **The bottom of the list tidied:** one bar under the rows, + Add character on the left and Revoke all… on the right, then one dim line for a lost computer; the permission list's CCP button and Cancel on one line, the count under them; everything lined up with the rows' 4 px edge | [stated] 2026-12-12 (screenshot of the list's bottom) "can we clean this up? wasted space, misaligned content, etc." |
| E13 | **Who you're logging in is plain:** a row's Log in opens the permission list right under that row, indented under its name, headed "Log in: <name>" / "Log in again: <name>" with the name in the rows' name style; the row's own Log in steps aside while it's open; Add character's list (under the rows) is headed "Add a character" | [stated] 2026-12-12 (screenshot: Mk Charlie's list drawn under Mk Echo's row) "we should make it more clear who you're logging in here. clicking buttons changes who you're logging in as but the pilot's name is small, buried in the text and the name above it is more prominent and may cause confusion." |
| E14 | **Red only on the button that commits a delete** (the confirm's `.mys-danger`); every trash icon (rows and toolbars) and Revoke all… look like the buttons beside them (the global button; `button.wh-lib.dl`'s red and `button.sh-revall`'s red go). First "grey until you point at it", then the simpler rule | [stated] 2026-12-12 "yeah, i think i like grey until you point at it.", then "should we even do red at all?", then "ok, let's go with your recommendation. if you think it should be in this build, that's fine but we probably dont need to do any crazy UI checks that run 3 hours just to swap out those icons right?" |
| E15 | **The two other × removes change in this delivery** (section 9b), with light checks only: no new page check for the swap | the same answer |

Decided by the research session (told to the owner 2026-12-12): switching the selected character makes the shared map in front reconnect as the new character (its role may change). Delivery 4 later makes a map use all your characters at once ("switching the selected character never drops the socket" is delivery 4's, with protocol 2).

## 3. The owner's hand tests, 2026-12-12 (live, production app, threatvector.space)
| Test | Result | What the plan does with it |
|---|---|---|
| 1. Renew twice with one refresh token; two renewals at once | CCP returned the **same** refresh token every time; reusing the old one worked, and so did two at once (5 lines, all 200) | The per-character Web Lock stays, to ask CCP once instead of twice, not because a race logs out. A new token from CCP is still stored first ("may not be the same", CCP's docs) |
| 2. One character in two browsers | A second login **does not** end the first; **Log out (revoke) in one ends the other** (400 invalid_grant "Invalid refresh token. Character grant missing/expired."), and the app leaves EVE's authorized-apps list for that character | Remove and Revoke all say "logs it out on every device and browser"; EVE ending a login is shown as "EVE ended this login" + Log in, never revoked by the page (bug 1) |
| 3. /location/, /ship/, /online/ | One bucket for all three: `x-ratelimit-group: char-location`, `x-ratelimit-limit: 1200/15m`, per app and character; location and ship `max-age=5`, online `max-age=60`; ETag readable, `If-None-Match` answers 304, which costs 1 token (200 costs 2) | For delivery 3 (not this one): ~210–250 tokens per 15 min per character, about a fifth of its bucket, shared by every device using it |
| 4. CCP's consent page | No checkboxes: "Required scopes" (new) and "Scopes already granted", one Authorize | Our pre-ticked list is the only place to choose (D4) |
| 5. Characters on two EVE accounts | "Switch user" on EVE's character page leads to a full sign-in (username, password); afterwards EVE's page shows **only** the second account's characters | Add character says: "You pick the character on EVE's page. One on another EVE account: press Switch user there and sign in." |

## 4. Saved logins (the store)
Where to look: `index.html` ~25662–26045 (SSO), the mockup's `d2_store.js` (a working version on main 58583c7: a guide, not the build).
- **Tokens:** IndexedDB database `tv-logins` (new name), store `chars` `{id, iv, ct}`: the refresh token, the access token and its expiry, encrypted with AES-GCM (256) under a key made with `extractable: false` and kept in store `key` (a CryptoKey is serializable; the spec names IndexedDB). The panel: tidiness, not protection (a script on this site could still use the key); Revoke all deletes the database, key and all.
- **The list:** localStorage `tvChars` `{v: 1, chars: [{id, name, st, scp, chk}]}`, no token (`chk`: when its login was last checked, E11): so the header and the tab draw at once. `st`: `ok`; `login` (EVE refused its renewal: Log in on its row); `scope` is reserved (a feature that's on needs a permission the selected character lacks: today's "Needs EVE's OK" path already says it; the build may drop `scope` if it stays unused). `chIdxRead` checks every field; at most `CH_MAX` = 20 characters (a 21st: SSO-09 "This browser keeps up to 20 characters. Remove one first.").
- **Renewal** (`ssoRenew`): inside a Web Lock `tv-sso:<id>` (exclusive, shared by the browser's tabs of the site): read the record; if its access token has more than a minute left (another tab just renewed), use it; else renew with the stored refresh token, store a new refresh token first if CCP sent one, check the access token (`ssoVerify`), store it. On `invalid_grant`: read the record again; a different refresh token there (another tab stored one) → once more with it; the same → the character is `login` (bug 1: nothing revoked). No `navigator.locks`: this tab only, as today.
- **The login check** (E11; `chCheck`, `chCheckAll`): opening the Characters tab (`openProfile` on it, `pfRenderPane('eve')`) checks each saved character in `ok` that isn't the selected one and wasn't checked in the last hour (`chk`, written before the check, so other tabs skip it): one renewal under its lock, one after another; a fresh stored access token counts as checked; `invalid_grant` with the same token still stored → `login` (nothing revoked); a network error, 429 or 5xx leaves it as it was. The build shares one renewal core between `ssoRenew` and `chCheck` (the mockup repeats it), and lists it in `SSO_SITES` (`tools/check_request_gates.py`: the mockup's `chCheck` is refused until it's listed).
- **BroadcastChannel `tv-sso`** (it exists; the duplicate-tab check on it goes, with sessionStorage): `{chg: id}` / `{rm: id}` / `{rm: 0}` (all) only announce; each tab re-reads the list and follows (`chFollow`).
- **Migration:** on load, a login kept by this tab before (`tvSsoWho` + `tvSsoRefresh` in sessionStorage) moves into the store once (one already stored for that character wins, nothing revoked), then the sessionStorage keys go (`tvSsoTab` too). A renewal waits for it (`ch.migP`).
- **Never sent anywhere new:** the access token still goes only to ESI (esiFetch's auth branch) and to the map server's `/auth` (`shAuth`), as today.

## 5. The selected character
- **Your pilot (`dscanSide`) is the selected character**, as before (the panel: "Selected character per browser", compatible both ways). `sso.who` / `sso.access` / `sso.scp` stay this tab's view of the selected one, so the 64 places that read `sso.who` keep working.
- **On load:** Your pilot is a saved character in `ok` → `sso.who` is it (nothing fetched; the token is read when a feature asks); in `login` → `sso.lost` (today's "login ended" banner and lamp).
- **Switching** (`chUse`, from the switcher, Select, or Switch to it): `sideSetPilotId` (Your pilot, every tab follows through `dscanSide`), this tab's login becomes it, the online check starts again for it (`ssoOnHello`), the shared map in front reconnects (new ticket for the new character: `shClose`, `sh.auth = null`, `shConnect`).
- **Another tab switched** (the `storage` event on `dscanSide`, or `tv-sso`): this tab follows (`chFollow`): the stored login of the new pilot, or none for a typed one; nothing revoked, no "logged out" line (bug 2).
- **A typed pilot** (E6): it's Your pilot; the logins stay saved, none is selected; the EVE features pause ("no character selected" on the EVE features heading) until one is picked.

## 6. The Characters tab
Where to look: `eveTabHtml` / `eveConnHtml` (~25600), `shCharsHtml` / `shCharsWire` (~39796), PF_TAB_NAME. Mockup: `d2_ui.js`.
- **Tab name** `Characters` (`PF_TAB_NAME.eve`; the key stays `eve`, so `openProfile('eve')` and the EVE lamp keep working). The EVE lamp's words: "Open the Characters tab".
- **Section "Your characters"**, its count "N saved · M tracked":
  - **Rows** (`.sh-ch` as 090's): portrait, name, tickers `[CORP] <ALLY>` (one `saAffiliation` call for the ids the tab doesn't know yet, `orgTickerHtml` + `fillOrgTickers`; memory only), its one line, a button, Track, Remove (the delete button).
  - **Order:** the selected character, the other saved ones in the order added, then those with a Local log and no login (`it.chars`).
  - **Lines and buttons** (E2): selected: "Online · Jita · tracked" (what today's online check and Use my game location know; "Logged in" when neither is on), green when online, the tag "Your pilot"; it needs EVE's OK: amber "Needs EVE's OK for a feature that's on" + Continue to EVE; another saved one: "Saved in this browser" + Select; EVE ended its login: amber "EVE ended this login" + Log in; Local log only: "Local log only" + Log in (E9). Both Log in buttons open the permission list for that character **right under its row** (E13), indented under the name, headed "Log in again: **Mk Charlie**" / "Log in: **Mk Delta**" (the name in the rows' name style), the row's own Log in hidden while it's open, with Cancel and the focus on CCP's button; a saved character's list starts ticked as its permissions were, a Local-log one's all ticked. The switcher keeps the state word "log in again". "· tracked" / "· tracked, in <system>" after any of them when tracked.
  - **Remove** on saved rows only: the page's delete button (`button.wh-lib.dl` with `WH_LI.del`, the trash icon of the Wormholes lists' Delete selected; drawn like the buttons beside it, no red: E14; 44 px on a phone), labelled "Remove <name>"; Local-log rows keep the column with an empty spacer; asks first (section 8). E10: × only closes panels.
- **Add character** (in the bar; open by itself when nothing is saved), its list under the rows (E12, E13): a heading ("Add a character", or "Log in with EVE" when nothing is saved), one lede (you pick the character on EVE's page; another EVE account: Switch user there; untick what it shouldn't give), six checkboxes all ticked (Online status, Location, Ship type, Corporation contacts, Alliance contacts, Waypoints: `CH_PERMS`), then one line: CCP's button with Cancel at its right (Cancel only when something is saved), and "EVE asks for N permissions" with the ⓘ under them. A row's Log in opens the same list under its own row instead (section above). The trip asks for exactly the ticked ones (`ssoStart(want, 'add', true)`), and turns no feature switch on when it comes back (`from === 'add'`).
- **Coming back from EVE** (`ssoFinish` → `ssoKeep`): stored for that character; selected if it's the only one or it is Your pilot already (logging it in again), else the line "Added X." with Switch to it (E4). Nothing revoked (bug 3).
- **The bar** (E12; saved characters only): `.ch-bar` under the rows, its top border closing the list: + Add character on the left (while its list is closed), Revoke all… on the right; then one dim line, "Lost this computer? Remove Threat Vector on EVE's site ↗ from another device."
- **Section "EVE features"** (E1): "for <selected>" (or "no character selected" / "login ended"), a lede, the "EVE permissions:" tags with Manage on EVE's site, the four switches and Continue to EVE as today. The logged-out CCP button and "Log out" row go (Add character and Remove replace them).
- No chat-log folder: one line "Characters with a Local log show here once Intel's chat-log folder is chosen." with Go to Intel (was 090's line).

## 7. The switcher
- `button.pf-lamp.pf-sw#profileSw` right after the Pilot lamp, `SH_CHEV`, 24 × 44 px (44 × 44 on a phone), hidden while nothing is saved; `aria-haspopup="menu"`, "Switch character".
- Opens the shared menu (`ctxMenuOpen`, build queue 076): heading "Your characters"; each saved character as `menuitemradio` (the selected one `aria-checked="true"` and ✓), its state word dim after the name ("log in again"); then Add character… (opens the tab with the list open) and Manage characters…. Esc, arrows, a press outside, as every `ctxMenu`. On a phone the items are 44 px (the menu's own rule).
- Two small builders join `ctxMenuItemsHtml`: `ctxMenuOnHtml` (aria-checked) and `ctxMenuSubHtml` (the dim word). Other menus are unchanged (they pass no `on` / `sub`).

## 8. Remove and Revoke all
- **Remove** (the trash button): "Remove <name>?" / "Its EVE permission is withdrawn at CCP, which logs it out on every device and browser. Its tracking stops and shared maps forget where it is. You can log in again any time." / Remove and revoke · Cancel. Then: the stored refresh token revoked (`ssoRevoke`), the record and list entry gone, `{rm: id}` posted, Track off, the map in front gets a fresh `here`; the selected one hands Your pilot to the next saved character (E5), else Your pilot is cleared.
- **Revoke all…**: "Revoke every login and stop all tracking?" / every saved character's token revoked, the database deleted (key included), `tvChars` emptied, all tracking off (as 090's Revoke all), Your pilot cleared; the switches keep their picks (032).
- `ssoLogout` becomes "remove the selected character" (kept for older callers).

## 9. The four bugs (characters-research.md, panel result)
1. **`ssoLost` → `ssoEnd` → `ssoRevoke`** (~25838, ~25920): EVE ending a login revoked whatever refresh token was stored, which with a shared store could be another tab's fresh one. Now: `ssoLost` marks the character `login` and drops this tab's memory (`ssoDrop`, which never revokes). Only Remove and Revoke all revoke.
2. **The `storage` listener** (~26006): another tab changing Your pilot logged this tab out and revoked. Now this tab follows (section 5).
3. **`ssoKeep`** (~25813) revoked the previous character when another came back. Now nothing is revoked there; the new character is stored beside it.
4. **Served pages that run script:** `browser-extension/options.html` is published on threatvector.space and runs `options.js` there, on the same site as the saved logins (harmless today). `tools/publish.py` adds `browser-extension/` to `NOT_SERVED` (the extension is loaded unpacked from a clone: browser-extension/README.md "Load unpacked"), and refuses to publish when any served `.html` other than `index.html` has a `<script`, an `on…=` attribute or a `javascript:` URL (its `--self-test` gains the case). The extension's own default address is unchanged.

Found while building the mockup (on main today): the EVE features' "Manage on EVE's site ↗" link draws in the browser's own dark blue on the dark panel (`.sso-perms a` sets no colour); the plan gives it `--cyan` (one CSS word).

## 9b. One look for removing (E10, E14, E15)
Where to look (main 58583c7): the access list's rows (`shAclHtml` row builder ~39565, `data-sh-rm`), the Mass panel's ship rows (`hmShipRowHtml` ~38399, `data-hm-rm`; CSS `.hm-ship` ~3465), `button.wh-lib.dl` (~3581), `button.sh-revall` (~3653). Before/after picture sent 2026-12-12 (`remove_buttons_before_after.png`, not kept).
- **The access list's "Take off the list"** and **the Mass panel's ship "Remove"**: `button.x-close` (×) → `button.wh-lib.dl` with `whLIconHtml('del')`, same `data-*`, aria-label and title. Both still act at once (each is put back by adding it again), as today.
- **Overlap:** build queue 094 (access list lookup) changes the same row builder; whichever is built second carries this one button over.
- **No red before the confirm:** the CSS `button.wh-lib.dl:not(:disabled){color:var(--danger); …}` (from Wormholes part 3's mockup, v2026.11.17.2; not an owner decision) and `button.sh-revall{color:var(--danger);}` go; the toolbars' Delete selected (Signatures, Connections, Saved runs), the run's icon row and Revoke all look like the buttons beside them. Red stays on `.mys-danger`, the confirm's last button.
- **The Mass row on a phone** (today's × already overlaps the hull box at 390 px): two columns, the hull pick and its box on one line, Finisher and the trash under them (right), the boxes `min-width:0`.
- **CLAUDE.md, UI rules:** "× (`button.x-close`, aria-label starting 'Close') only closes a panel; removing an item is the trash button (`button.wh-lib.dl`, `WH_LI.del`), drawn like the buttons beside it; red (`.mys-danger`) only on the button that commits a delete, in its confirm."
- **Checks, light (E15):** `check_ui_rules.py` gains two static lines (seconds): every `x-close`'s aria-label starts with "Close" (on the patched mockup page all 23 do), and no CSS rule colours `.wh-lib` with `--danger`. The existing page checks keep finding the two buttons by their unchanged `data-sh-rm` / `data-hm-rm`. No new page check for the swap; one phone screenshot of the Mass panel in the pull request.

## 10. What stays as it is
- The login button image (DLA 7.2), `ssoVerify`, `ssoFetch` and the request gates (no new site: `chRemove` and `chRevokeAll` revoke through `ssoRevoke`, `ssoRenew` stays in SSO_SITES), the address cleaning (`SSO_RET`), the Back-button handling, Intel's lock, the online check (still the selected character only).
- The shared-map server and its protocol (delivery 4 changes them).
- Polling: none added (delivery 3); the login check (E11) is one renewal per other saved character, at most hourly, when the tab opens. One `saAffiliation` POST when the tab shows characters whose corporation it doesn't know yet.

## 11. Delivery 0: one stand-in for CCP's login
- `tools/page_checks/sso_standin.py` (new): keys made per run (RSA and P-256), metadata, JWKS, authorize (picks the character the check names), token (code and refresh), revoke; **several made-up characters** (sa_mocks' "Test Pilot" plus `Mk …` ones), scopes per grant.
- Behaves as the hand tests showed: a renewal returns the **same** refresh token by default, with a switch to return a new one (the "may not be the same" path stays tested); a revoke ends **every** token of that character's grant, and its renewals answer 400 `invalid_grant` "Invalid refresh token. Character grant missing/expired."; it counts renewals per character (the lock's check) and records every revoke.
- `login(page, char, scopes)` drives Add character end to end; `seed(page, char)` writes today's sessionStorage pair before load, so the migration path doubles as a quick way to start logged in.
- `sso_check.py`, `sso_game_check.py` and `sso_standings_check.py` drop their own copies for it in the same pull request (they change anyway: the storage moved). `shared_map_check.py` keeps setting `sso.who` directly.

## 12. Stored data (both ways)
- New: IndexedDB `tv-logins` (stores `chars`, `key`) and localStorage `tvChars` `{v: 1, …}`. Removed after migration: sessionStorage `tvSsoWho`, `tvSsoRefresh`, `tvSsoTab`.
- `dscanSide`, `tvWhTrack`, `tvOnlineShow`, `tvEveStand`, `dscanIntel` keep their form.
- **Upgrading:** an old tab login moves into the store on the first load (section 4).
- **Reverting:** the older page reads only sessionStorage, which no longer holds the login, so it shows "not logged in" with Your pilot kept; it never reads `tv-logins` or `tvChars`. The tokens stay in IndexedDB unused until the user removes Threat Vector on EVE's site or the new page comes back. Nothing breaks; say it in the pull request.

## 13. UI rules it touches
- **One close button:** × (`button.x-close`) only closes panels; removing a row is the page's delete button, `button.wh-lib.dl` + the trash icon (E10; 090's Your characters, the access list and the Mass rows had used ×: all three change, section 9b). The menu has none (menus never do). Red only on a confirm's last button (E14).
- **One chevron:** `SH_CHEV`.
- **Buttons vs map controls:** Select, Log in, + Add character are the global `button`; the confirm's main action is `.mys-danger` as 090's; the switcher is a profile lamp (the strip's own look), not a map control.
- **Checkbox (rule C):** the six permission checkboxes use the global rule; `.ch-perms` only lays them out.
- **Tags:** "Your pilot" is `.sso-tag`.
- **The profile (032):** still four lamps plus the ▾; the EVE lamp's colour rules unchanged; one banner.
- **Phone:** the ▾, the menu items and the permission rows are 44 px; rows wrap their button, Track and Remove under the name; no sideways scroll at 390 px (mockup checks).
- **Subtext:** "EVE asks for N permissions" (under 40 characters); the rest in ⓘ `side#sso`.
- **CCP's image** unaltered (DLA 7.2).
- **Colour tokens only:** the lines' colours are `.pp [data-l]` (good / warn / lit).
- **Drawing cost:** the tab is drawn only on change (`pfSame('eve')`); no timer added.
- Checked on the mockup's patched page: `check_ui_rules` 0 problems, `check_subtext` 0 problems, `check_html_sinks` 0 new (baseline 1487).
- **Intel's example:** unchanged (it doesn't show the login).

## 14. Info text it touches
- **`side#sso`** (rewritten; it says "the login is for this tab" and "there isn't one" (a server), both untrue now):
  1. "Logging in with EVE saves a character in this browser: every Threat Vector tab uses it until you remove it. The selected one is Your pilot; switch with ▾ beside your portrait."
  2. "**Permissions:** Add character lists them all ticked; untick what that character shouldn't give. EVE shows them on its page and asks once, all or nothing."
  3. "[How long it lasts] Until you remove it or EVE ends it (then: Log in on its row). Its keys stay in this browser, encrypted. Only the map server sees your login, once per connection, to check who you are."
  4. "[Remove and Revoke all] Withdraws the character's permission at CCP, which logs it out on every device and browser. It doesn't sign you out of EVE's own website. A character on another EVE account: press Switch user on EVE's page."
- **`side#online`**: "Log out stops the checks" → "Removing the character, or picking another, stops its checks".
- **`side#eve`**: "or you log out" → "or no character is selected".
- **`side`**: "(How EVE standings work, on the EVE tab)" → "on the Characters tab".
- **`intel`**: "Set my destination in EVE, on your profile's EVE tab" → "Characters tab".
- **`intel#game`**: "Turning it off or logging out stops them" → "Turning it off or switching character stops them".
- **`whmap#shared`**: "(your profile's EVE tab)" → "(your profile's Characters tab)".
- Every user-facing "EVE tab" in the code's own strings (about 15 of the 33 matches: WH-03, the shared map's login lines, the lamps' labels, "Log in on the EVE tab"): "Characters tab". The build greps `EVE tab` and changes the ones users read; comments may stay.

## 15. Reuse, don't add (the mockup checked against the page)
| Mockup piece | The page's own |
|---|---|
| Rows | `.sh-ch`, `.sh-chav`, `.sh-mn`, `.sh-nm`, `.sh-tr`, `shAvHtml`, `shJoinHtml`, `shChkHtml` (090) |
| A row's line | `.pp-fs` with `data-l` |
| Confirm | `.sh-confirm`, `.sh-ca`, `.mys-danger` |
| Done line | `.wh-note.sh-done` |
| "Your pilot" | `.sso-tag` |
| Tickers | `orgTickerHtml`, `fillOrgTickers`, `saAffiliation` |
| CCP's button | `.sso-btn`, `.sso-box`, `SSO_BTN_IMG`, `ctxHtml`, `infoBtnHtml('side#sso')` |
| Switcher menu | `ctxMenuOpen` (076) |
| The ▾ | `button.pf-lamp`, `SH_CHEV` |
| New on purpose | `.ch-bar` (the bar under the rows: Add left, Revoke all right; `.pp-row` has no rule line and no right-push); `.ch-addh` (the list's heading line with the name); `.ch-go` (CCP's button and Cancel on one line);  `.pf-sw` (the lamp's width only: no narrow lamp exists); `.ch-perms` (a grid of checkboxes: none on the page); `.ch-tk` (tickers inline after a name, dim: `.pf-tk` is a block line); `.ch-nox` (keeps the Track column when a row has no Remove); `ctxMenuOnHtml`, `ctxMenuSubHtml` (the shared menu had no ticked item or dim word) |

## 16. Page size
- The mockup's patch (`d2_store.js`, `d2_ui.js`, the replacements and the new `side#sso` text: the delivery's page code, without the checks) measured with `tools/publish.py --size` on main 58583c7: **served 748,475 → 753,062 bytes (+4,587)**; source 1,159,949 → 1,165,220.
- With the rewritten info text and the "Characters tab" wording, expect about +4 KB served. **This stays under the 800 KB ceiling; D19's raise isn't needed for delivery 2.** Queued 093/094/095 also add a few KB each; the build measures again.

## 17. CLAUDE.md lines to change (in the same pull request)
- "Tokens: … the refresh token and {id, name} in sessionStorage (tvSsoRefresh, tvSsoWho …), never localStorage": now IndexedDB `tv-logins` (encrypted) + `tvChars` (no token); sessionStorage only for `tvSsoPending`.
- "Another tab changing the pilot logs this tab out" → "follows it".
- "never a ship scope (the owner: no feature may suggest …)" → the ship type permission is asked with every character (D5, "yes add it"); nothing reads it before delivery 3.
- "Log out revokes it and clears the pilot" → Remove / Revoke all (section 8); the hand test fact: a revoke logs the character out on every device.
- The duplicate-tab check (SSO_TAB) is gone.
- The publish rule (section 9.4).
- The remove rule (section 9b).

## 18. Checks (each with a mutant that must fail it)
New `tools/page_checks/characters_check.py`, on the delivery 0 stand-in, both origins, 1440 and 390 px:
1. **Migration:** a sessionStorage login on load ends up in `tvChars` and IndexedDB; the sessionStorage keys are gone; still logged in; nothing asked of CCP; the raw IndexedDB record holds no token in plain text. Mutant: store it unencrypted.
2. **Two tabs, one renewal:** two pages of one browser both need a token at once; the stand-in sees one renewal. Mutant: no lock.
3. **Bug 1:** a refused renewal → the row says "EVE ended this login", no revoke recorded. Mutant: `ssoLost` revokes.
4. **Bug 2:** tab A selects Mk Bravo → tab B's `sso.who` is Mk Bravo, no revoke, no "logged out" line. Mutant: the old listener.
5. **Bug 3:** adding a second character revokes nothing; the first stays selected; "Added Mk Bravo." with Switch to it. Mutant: `ssoKeep` revokes the old one.
6. **Renewal retry:** invalid_grant while another token is stored → one retry with it, not `login`. Mutant: no retry.
6b. **The login check** (E11): opening the tab renews each other saved character once (the stand-in counts them), not the selected one or one already ended; opened again within the hour: none; a grant revoked at the stand-in → the row "EVE ended this login", no revoke sent; CCP down → the row unchanged. Mutants: no hour limit; a check that revokes.
7. **Add character and Log in:** a row's Log in opens the list directly under that row, headed with its name, the row's button hidden (E13); Add character's opens under the rows, headed "Add a character"; the six permissions ticked; unticking two → the authorize address asks for the other four; a row's Log in on a login EVE ended opens its list ticked as its permissions were (one missing → unticked), on a Local-log character all ticked; both buttons say Log in; coming back turns no feature switch on. Mutants: `exact` ignored; a feature turned on; Log in again skipping the list.
8. **Remove:** the confirm; one revoke with that character's token; Your pilot → the next saved one; tracking off; `{rm}` heard by another tab. Mutant: no revoke.
9. **Revoke all:** a revoke per character; the database gone; `tvChars` empty; Your pilot cleared. Mutant: the key left behind.
10. **Switcher:** hidden with nothing saved; items, ✓ and `aria-checked`; arrows and Esc; picking switches Your pilot; 44 px on a phone.
11. **Shared map:** switching reconnects the map in front with a ticket for the new character. Mutant: no reconnect.
12. **Reload:** still logged in as the selected character, nothing fetched; a character in `login` shows the banner.
13. **Layout:** no sideways scroll at 390 px, no page errors.

Also:
- `publish.py --self-test` gains a served page with a script (refused) and `browser-extension/` left out (bug 4).
- `sso_check.py`, `sso_game_check.py`, `sso_standings_check.py`, `sso_online_check.py`, `profile_check.py` and `shared_map_check.py` are updated for the storage and the tab name.
- The usual checks and the page-size line.

## 19. The owner's hand test (in the pull request, with the setup commands)
On the dev app (http://localhost:8000), then on threatvector.space after the merge:
1. A tab logged in before the update: after the update it's still logged in, and a second tab is too, without a trip to EVE (the migration).
2. Add a second character from the same account: the first stays Your pilot; "Added …"; Switch to it.
3. Add a character from the other account: Switch user on EVE's page, then it's added.
4. Two tabs: switch in one, the other follows; nothing logged out.
5. Leave both tabs open past 20 minutes with Show when I'm online in EVE on: one renewal at a time, no logout.
6. Remove a character: it leaves EVE's authorized-apps list; another browser logged in as it ends.
7. Revoke all: everything gone from the tab; EVE's list empty for the app.
8. The live site: https://threatvector.space/browser-extension/options.html answers 404.

## 20. DLA
- **9.5 (privacy):** tokens stay in the user's own browser, now kept until removed, encrypted at rest; nothing new to a server.
- **2.3(c):** only the user's own characters.
- **2.5 (reasonable use):** no polling added; at most one affiliation call when the tab opens; renewals once per character across tabs (the lock); the login check at most once an hour per character, only when the tab opens.
- **7.2:** CCP's button unaltered.
- **The portal description** ("Your data stays in your browser") becomes untrue with shared maps, not with this delivery: it's still delivery 5's line (research), unchanged here.

## 21. Not in this delivery
ESI tracking and polling, ship reading, online for every character (3); per-map sharing, ownership proof, background connections, Send to (4); the soft gate, intro, share-link return (5); auto-follow; server-held tokens; a per-tab pin.

## Sources
| Fact | Source | Checked | Status |
|---|---|---|---|
| A renewal returned the same refresh token; reusing the old one and two renewals at once both answered 200 | The owner's hand test 1, a live answer seen in his console (production app) | 2026-12-12 | verified |
| "the refresh_token returned may not be the same as the refresh token submitted" | https://docs.esi.evetech.net/docs/sso/refreshing_access_tokens.html (CCP's archived ESI docs, CCP's own; not a secondary source) | 2026-12-11 | verified |
| A second login of one character in another browser leaves the first working | The owner's hand test 2, a live answer seen (step 3: still valid) | 2026-12-12 | verified |
| Revoking in one browser ends that character's other logins: 400 invalid_grant "Invalid refresh token. Character grant missing/expired."; the app leaves developers.eveonline.com/authorized-apps for that character | The owner's hand test 2, a live answer seen (steps 5 and 6) | 2026-12-12 | verified |
| /location/, /ship/, /online/ share group char-location, 1200/15m per app and character; max-age 5 / 5 / 60; ETag readable from the page; If-None-Match gives 304, which uses 1 token (200 uses 2) | The owner's hand test 3, live answers seen (headers in his console) | 2026-12-12 | verified |
| Rate-limit buckets per group and application:character; 2XX 2 tokens, 3XX 1, 4XX 5 | https://developers.eveonline.com/docs/services/esi/rate-limiting/ | 2026-12-11 | verified |
| CCP's consent page has no per-permission checkboxes ("Required scopes", "Scopes already granted", Authorize) | The owner's hand test 4, his screenshot of CCP's page | 2026-12-12 | verified |
| EVE's character page has "Switch user", which leads to a full sign-in; afterwards only that account's characters show | The owner's hand test 5, his screenshots and words | 2026-12-12 | verified |
| The refresh token is long-lived until revoked; the user selects a character on CCP's page; PKCE (client_id + code_verifier) | https://developers.eveonline.com/docs/services/sso/ | 2026-12-11 | verified |
| `esi-location.read_ship_type.v1` is registered on both apps | claude/reference/eve-sso-apps.md (the owner's portal screenshots) | 2026-11-07 | verified |
| CryptoKey objects are serializable and may be stored with IndexedDB; extractable false stops export of the key material by script; the spec gives no guarantee of protection at rest | https://w3c.github.io/webcrypto/ (W3C Web Cryptography, sections 5.2, 13) | 2026-12-12 | verified |
| navigator.locks: exclusive by default; one lock manager per storage bucket (the site's tabs share it; locks don't span origins); released when the callback's promise settles or it throws | https://w3c.github.io/web-locks/ (W3C Web Locks, sections 2.3, 2.4, 3.2.1, 6.3) | 2026-12-12 | verified |
| The extension is loaded unpacked from the folder, not from the site | browser-extension/README.md (this repo, "Load unpacked") | 2026-12-12 | verified |

## Built (build queue 097, 2026-12-13, v2026.12.13.1, branch `097-characters-d2`)
Build session, from main 2b4241b (v2026.12.12.3: 092–095 had landed; the SSO code was unchanged since 58583c7 and the mockup's `patch.py` still applied cleanly, so the build started from it).
- **The review** (the owner, 2026-12-12): the publish check (9.4) refuses every served page but index.html that runs script, with no exception for build queue 096's coming `admin.html` ([stated] "admin.html doesn't exist yet so wouldn't the safe bet be not assuming it will in this case? let the session that implements that build decide how to handle it?"). A bug found at the review in 095's line menu (`.wh-lnm` names both the menu and the connection list's name span, so the menu can't scroll) stays out of this delivery ([stated] "i agree. go ahead with both."; backlog). The owner's line on 097's queue file: `shAuth` waits for the return from EVE (`sso.retP`) and the migration (`ch.migP`), with a case and a mutant (`characters_check.py` case 14); LESSON #157 names it.
- **One renewal core** as section 4 asks: `chRenewCore(id, rec, cid)` is the only function with the token request (`SSO_SITES` lists it in place of `ssoRenew`); `ssoRenew` (the selected character) and `chCheck` (the others) call it inside the character's lock. `ssoRenew` keeps 037's order: an answer for a login replaced meanwhile is dropped before its error is acted on (the mockup's order would have ended the newer login on an old renewal's error).
- **Not in the plan, found while building:** a refused renewal for a character another tab removed meanwhile doesn't bring it back as a nameless row (`ssoLost` and `chCheck` mark only a character still in the list). The profile banner's "Log in again" for an ended login opens that character's permission list (E9, "one flow"), as the row's Log in does. Typing a pilot (E6) makes this tab follow too, as other tabs do (`sideSetPilotFrom` → `chFollow`), and the Pilot tab's link says "Pick a character on the Characters tab" when characters are saved. WH-03 says "pick one on your profile's Characters tab" when characters are saved but none is selected. SSO-09 added to `ERROR_CODES`. Every row button (Select, Log in, Continue to EVE) is 44 px on a phone (`sso_online_check` and `sso_standings_check` found Continue to EVE at 36 px in the selected row). Revoke all closes this page's IndexedDB connection before deleting, and every connection closes on `versionchange`: the first build left the database behind (LESSON #194).
- **Unused after the build, removed:** the old logged-in row's CSS (`.sso-in`, `.sso-who`, `.sso-box`, `.pp-go.sso-box`), `.sh-revr`, `shLoginTagHtml`; the duplicate-tab check (`sso.dupAsk`).
- **The checks:** `characters_check.py` (new): cases 1–14 (14 is the owner's `shAuth` line), each with its mutant(s), 17 mutants in all, every one failing its case; 10 also on a phone, 13 at 1440 and 390 px. The stand-in `sso_standin.py` holds an answer back for race cases (`hold`, `release()`), as `sso_game_check.py` already did. `sso_check.py` was rewritten on the stand-in (the Characters tab, no Log out, a new tab logged in too, another tab followed, Remove). **Differs from section 11:** `sso_game_check.py` and `sso_standings_check.py` keep their own stand-ins (they hold answers for 037's race cases and answer 429 / HTML 500 renewals; moving them over would rewrite them whole): their login helpers now write the saved-login store, their Log out steps are Remove, and their expectations follow D4 (the first login asks for all six) and the new behaviour (Add character turns no switch on or off, so a trip back without Location leaves it waiting for EVE's OK, no SSO-07; a second tab is logged in too). 037's race case now puts the stored token near its end before the trip, or the reload (which keeps the token now) no longer forced the renewal it tests (LESSON #194). `sso_online_check.py`, `route_planner_check.py`, `profile_check.py` (the tab's name, the hidden ▾ not counted as a lamp) and `shared_map_check.py` case 6 (the saved character's trash button, the Local-log one's Log in) are updated.
- **Tools:** `publish.py` (`browser-extension/` in `NOT_SERVED`; `runs_script` reads tags and attributes with Python's HTML parser, so a history note quoting `onmouseover="..."` in its words passes; its self-test with mutants); `check_ui_rules.py` rule 10 (it fails on main 2b4241b: three × removes and the red trash); `check_request_gates.py` (`chRenewCore`).
- **Mockup:** rebuilt from main 58583c7 with its scripts into `Claude outputs/characters_mockup.html`; scripts in `roadmap/characters-d2-mockup/`.
