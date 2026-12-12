# Online-only pilots on the Wormholes maps (delivery 1 of the several-characters work)

Status: **BUILT as v2026.12.12.1 (build queue 092, branch `092-online-pilots`; see "Built" at the end).** Research session against main c517008 (v2026.12.11.3). Research and decisions: `claude/roadmap/characters-research.md` (D16: this ships first, on its own). Mockup `Claude outputs/online_pilots_mockup.html` (scripts `roadmap/online-pilots-mockup/`), 29 checks at 1440 and 390 px, 0 failed; check_pii 0 problems with the names list; check_plan_sources run on this file.

## Why
[stated] 2026-12-11 (screenshot of a box's pilots list): "shared maps is currently showing offline pilots in a system. we need to add a setting that allows the user to switch between showing online only or including offline pilots. default should be set to online only."
Today the page has no online state for tracked characters: a tracked character's system is its newest Local log (`shTrackTick` ~39690), kept after the client closes. This delivery uses the one online state the page already has, the logged-in character's ("Show when I'm online in EVE", build 029); every other tracked character is "unknown" until each has its own login (deliveries 2–3).

## The owner's decisions for this delivery (2026-12-11)
- Ship first, alone: "Ship it first (Recommended)".
- A logged-off character's last position is not sent unless the sender opts in: "Not sent; sender opts in (Recommended)". (No opt-in exists yet: this delivery never sends one.)
- Local-log-only alts dropping off shared maps until deliveries 2–3: [stated] "that's fine."
- The switch in Wormholes settings: "Wormholes settings (Recommended)".
- The same filter on your own map: "Yes, both maps (Recommended)".
- Logged-off and unknown pilots, when shown: "Dimmed + a word (Recommended)".
- The box count: "Pilots shown (Recommended)".
- Mockup: "Yes, a quick one (Recommended)".

## Build review (build session, 2026-12-11, against main c517008)
The owner's answers (multiple choice), which change D1, D2 and the info text below:
- R1 Freshness: "5 minutes (Recommended)": `SH_ON_FRESH_MS = 300000` (was 3 minutes). Why: a tab waiting for the online answer takes over only after `SSO_ON_STALE_MS` (3 minutes) of silence, and ESI's answer can be up to a minute old, so 3 minutes would blank a pilot for up to a minute in that case.
- R2 Clock slack: "Up to 2 minutes ahead (Recommended)": the server keeps `at` up to 2 minutes past its own clock (the game's log time vs the server's clock).
- R3 Tie rule: "The one with a known state (Recommended)": `here()` with two entries of the same `at` keeps the one with a boolean `on`.
- R4 Info text: "Yes, that wording (Recommended)": D3 makes `side#online`'s "a tab in the background asks only while it runs Intel" wrong; it becomes "…only while it runs Intel, or shows a live shared map with that character tracked."
Also at the review (no question needed): the Wormholes settings popover is built once, so its Pilots section is drawn when it opens and on a login/online change; `ssoOnPump()` runs when a shared map goes live or drops and when tracking changes, so D3's hidden-tab check starts and stops; the owner's redeploy of both Workers for D1 also covers 090's pending `server/wrangler.toml` change (`workers_dev`), and the new server works with the current live page, so it can go out any time before this pull request merges; other members' tabs still on the older page send no online state, so their pilots show as unknown (hidden by default) until they reload.

## What to build
**D1. Server (`server/core/room.mjs`, the `here` handler ~84–94 and `here()` ~126).** Each pilot entry keeps, besides id/name/sys:
- `on`: only when it is a boolean (anything else is dropped, not refused);
- `at`: only when it is an integer within the last hour and not more than 2 minutes in the future (ms; R2), else dropped.
`here()` (one place per pilot) keeps the entry with the newest `at` when two sockets send the same pilot (two devices tracking one character); an entry without `at` loses to one with it; on the same `at`, the one with a boolean `on` (R3). Nothing new is stored: pilots stay in the socket's attachment only. **No protocol bump** (both fields are optional; the version gate for `on:false` waits for the sender's opt-in in delivery 4). Tests in `server/test/worker.test.mjs` next to the "pilots here" flow (~121): on/at kept, a string `on` and an `at` from the future dropped, newest `at` wins across two sockets, still never in storage; mutants for each.
**Deploy order:** the owner redeploys the test and live Workers with this server before the page's pull request merges (a new page on the old server would see every pilot as unknown and, by default, show none).

**D2. What your page sends (`shMyPilots` ~39727, `shTrackHere` ~39728).**
- Each own pilot gets `on`: for the logged-in character, `ssoOnShown()` (~26052) when its answer (`ssoOn.st.at`) is under 5 minutes old (`SH_ON_FRESH_MS = 300000`, R1); otherwise `null` (unknown). Every other tracked character: `null`.
- `shTrackHere` sends only pilots whose `on !== false` (a logged-off character's place is never sent), each with `on: true` when known and `at` (when its place was read: the Local log line's time, `shTrk(id).t`).
- The dedup key (`m.hereSent`) includes `on`, so a change of online state resends. `shTrackHere()` is also called from `ssoOnRedraw` (when the shown online state changes) and on every `shTrackTick` (an answer going stale turns the pilot unknown).

**D3. The online check keeps running in a hidden tab** while this tab has a live shared map and the logged-in character is tracked: `ssoOnCan` (~26050) gains `|| shOnWanted()` next to `ssoOnHere()`. Without it, a member who switches tabs turns "unknown" on everyone's map after 5 minutes. (Its 60 s spacing, the per-character Web Lock and the Retry-After handling are unchanged.)

**D4. What your page reads (`shMsg`'s `ppl`, ~39306).** For `here` entries keep `on` when boolean and `at` when a number; `who` entries unchanged.

**D5. The viewer setting.** New localStorage key `tvWhPilAll` (JSON boolean, default false = online only; nothing written until the switch is touched). Wormholes settings popover (~36673) gets a "Pilots" heading under "Map" with one switch row, the page's `.wh-lz` + `input.mys-sw` (as Signatures' lazy switch, ~37049), `data-wh-sw="pilall"`, handled in the existing `data-wh-sw` change branch (~39838): "Show logged-off pilots". Its note (one line): "Off: only pilots EVE says are online. Pilots tracked only by their Local log count as unknown." When you're logged in, tracking your login's character, and "Show when I'm online in EVE" is off, a second line: "<name> shows as online once Show when I'm online in EVE is on (your profile's EVE tab)." One setting for both your own map and shared maps.

**D6. Which pilots show, and how.** `shPilotsAt` (~39732) filters to `on === true` unless the setting is on; a new `shPilotsIn` gives every pilot in a system, online first. Everything that lists or counts pilots goes through `shPilotsAt`, so the box tag (`shDrawPilots`), the mouse-over list (`shPilShow`) and the System panel's "Pilots here" (`shPilSecHtml`) all follow the setting. A logged-off or unknown row is dimmed (portrait and name at .55 opacity) with "logged off" / "status unknown" in `--text-faint`. Headings read "N pilots", or "N pilots · M online" when some shown aren't online.
- Turning the switch redraws the map once (`whS.drawKey = ''; whPaint(true)`).

## Stored data, both ways
New key `tvWhPilAll` only; no existing key changes. An older page ignores it. Older pages on the new server: `ppl` drops `on`/`at` and draws everyone, as today; since no page sends a logged-off pilot (D2), nothing new leaks to them.

## UI rules it touches
- One switch: the page's `mys-sw` in its `.wh-lz` row (no new switch look). One heading style (`.wh-sub`), as "Map".
- Short subtext: one note line under the switch (+ the conditional line); the rest goes in the info text. `check_subtext.py`.
- Colour tokens only (`--text-faint`); opacity for the dim (the page's way for an inactive row).
- Phone: no sideways scroll at 390 px (mockup checked); the popover's switch row as today's `.wh-lz` rows.
- Drawing cost (LESSON #120): no timer of its own; the map redraws on the switch and when `here` changes, as today.
- No new chevron, close button or tag look. Intel example not touched (no Intel change).
- No conflict found.

## Reuse, don't add
| Mockup piece | The page's own |
|---|---|
| The switch row | `.wh-lz` + `input.mys-sw` + `data-wh-sw` (Signatures' lazy switch) |
| The heading | `.wh-sub` ("Map") |
| The notes | `.wh-note` |
| Rows | `.sh-pr`, `.sh-av`, `.sh-pn`, `shAvHtml` |
| New on purpose | `.sh-dim` (the dim on a row: no existing row dim fits the portrait + name together), `.sh-pst` (the state word), `shPilotsIn`, `shPilAll`/`shPilAllSet`, `shPilCountTxt`, `shPilSetHtml`, `shOnWanted` |

## Info text it touches
`CARD_INFO["whmap#shared"]`, its [Your characters] paragraph (169 of 210 words today), becomes:
"[Your characters] Characters you track (your profile's EVE tab) add their jumps to the map in front and to your own, and show where they are while this site is open. Only pilots EVE says are online show, unless Wormholes settings › Pilots shows logged-off ones too; a logged-off character's place is never sent. Where they are isn't stored."
(about 193 words in all; the build re-counts with `check_subtext.py`). `side#online` (How online status works): its [Tabs and what's kept] sentence becomes "…a tab in the background asks only while it runs Intel, or shows a live shared map with that character tracked." (R4); the plan's optional extra sentence ("It also tells shared maps that your tracked character is online.") if it fits its cap, else none.

## Checks
- Server: the cases in D1 + mutants (run_checks fast steps, as 089's), plus R2 (an `at` 1 minute ahead kept, 3 minutes ahead dropped) and R3 (same `at`: the one with `on` wins, in either arrival order).
- Page: `shared_map_check.py` (the real server under node): a stand-in online answer for the logged-in tracked character → its `here` carries `on: true` and `at`; logged off → not sent; stale → sent without `on`; a viewer with the setting off sees only online pilots in the box tag, the mouse-over list and Pilots here, with it on sees all, online first, dimmed rows with their word; the setting survives a reload; own map follows the same setting; the hidden-tab online check (D3) keeps asking while the map is live. Mutants: the `on !== false` filter, the freshness limit, the `shPilotsAt` filter, the `ppl` keep.
- The usual: run_checks, served-copy checks, page size.

## Hand test (the build session gives the full steps, git and local-server commands included)
1. Redeploy both Workers (D1) first; the test Worker answers as before.
2. Two browsers (or a normal and a private window) on the test map, both logged in, each tracking its login's character with "Show when I'm online in EVE" on.
3. In game both online: each sees the other's pilot. Log one off in game: within about a minute it disappears from the other's map; Wormholes settings › Pilots › Show logged-off pilots: still not shown (its place isn't sent). Your own logged-off pilot shows dimmed "logged off" on your own map with the switch on.
4. A character tracked only by its Local log shows only with the switch on, dimmed "status unknown".
5. Phone width: the switch and the dimmed rows.

## DLA
2.3(c): this sends less than today (a logged-off character's place is never sent) and nothing is stored. 9.5: no new personal data.

## Found while planning (not in this delivery)
- The person tag on a box draws over a long system name (the mockup's "Sanctified Vid…" box; since 090's tag): a small bug for the backlog.

## Sources
| Fact | Source | Checked | Status |
|---|---|---|---|
| ESI `/characters/{id}/online/` answers `online` and is cached 1 minute | the owner's hand test (200, `Cache-Control: max-age=60`) recorded in claude/roadmap/sso-online-status-plan.md | 2026-11-09 | verified |

## Built (build session, v2026.12.12.1, branch `092-online-pilots`)
As planned with the build review's R1–R4, and these differences:
- The state word is `--text-dim`, not `--text-faint`: `check_subtext.py` refuses `--text-faint` for readable text.
- The state word goes through its own builder, `shPstHtml` (`check_html_sinks.py`).
- The Pilots part of Wormholes settings is static markup; its switch's state and the "<name> shows as online once…" line are painted by `shPilSetPaint` when the settings open, on an online change (`ssoOnRedraw`) and when tracking changes. No `shPilSetHtml`.
- One sender, `shHereOut` (what goes out: `on !== false`, `on: true` only when known, `at` when read), also used by Revoke's `here`, which used to send `shMyPilots()` as is and would otherwise have sent a logged-off character. `shOnNow` gives the login's character's state.
- `ssoOnPump()` also runs from `shLive` and `shClosed`; a switch of maps (`shClose`) is caught by the online check's own tick, which re-asks `ssoOnCan`.
- The server's limits live in `server/core/rules.mjs` (`HERE_AT_PAST`, `HERE_AT_AHEAD`).
- `side#online` also got the optional sentence ("It also tells shared maps that your tracked character is online."); both panels are within their caps.
- The hand test page (`tools/handtest/handtest.html`) gained "Pilots here (092)".
