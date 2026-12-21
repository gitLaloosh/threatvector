"""Run the checks a change needs, not all of them every time (v2026.10.30.2; the owner: "yep, do it").

    PYFA_SRC=/path/to/pyfa python3 -I tools/run_checks.py --tier fast                    # the quick lints (seconds)
    PYFA_SRC=/path/to/pyfa python3 -I tools/run_checks.py --tier area --area intel,layout  # + the page checks of those areas
    PYFA_SRC=/path/to/pyfa python3 -I tools/run_checks.py --tier calc [--area fit]          # + the pyfa chain + the calc page checks
    PYFA_SRC=/path/to/pyfa python3 -I tools/run_checks.py --tier all                     # everything
    PYFA_SRC=/path/to/pyfa python3 -I tools/run_checks.py --auto [--since OLD_COPY]   # the tier and areas picked from what changed
    python3 -I tools/run_checks.py --auto --plan [--since OLD_COPY]                    # only say what --auto would run
    python3 -I tools/run_checks.py --list            # the areas and their page checks
    python3 -I tools/run_checks.py --check-tags      # every page check has an area (a chain step)
    add --ledger to append the run to tools/check_ledger.md; --jobs N (default twice the cores, at most 6); an index.html path to check another copy
    python3 -I tools/run_checks.py --self-test       # the saved results below, on made-up checks (a fast lint)
    python3 -I tools/run_checks.py --served [--all]  # build queue 027: the copy GitHub Pages serves (tools/publish.py), made in a
                                                     # scratch folder, through SERVED_CHECKS (--all: every page check); its results
                                                     # are saved and carried on as below (114)

Which tier (CLAUDE.md "Checks"): --auto (v2026.10.31.7, page unchanged) picks it from the changed lines and files
(tools/check_picker.py): a calculation change or one of its inputs -> calc (+ the areas that show it); page or Intel work ->
area with the areas touched; shared code, anything unmapped, or every 5th delivery -> all. Pick by hand only to run more.
The fast lints always run, now with the regression suite and the D-Scan parse tests (seconds; they load the page script the
way the chain does, so a start-up error can't wait for a calc run). Each page check has 5 minutes (SLOW: more), so a hung one
fails fast. A page check that fails is run again on its own once: passing then, it is reported as flaky (timing under load),
not as a pass. A check in the ledger's Quarantine table still runs, but its failure doesn't fail the run until its date passes
(at most 14 days; then it fails the run). Ends with "RUN CHECKS: N failed" (0 to deliver).

A long run never loses its work (LESSON #200; the owner, 2026-12-15: "make sure something is in place to avoid losing results"):
each page check's result, and the pyfa chain's, is printed and saved (SAVED, git-ignored) the moment it finishes. Run the same
command again after a run was cut off and it carries on: what passed is kept, the rest and whatever failed is run. Only results of
exactly the same files count (fingerprints: a change to the page, a tool, the server or pyfa starts over; a change to one page check
reruns it and the checks that use it) and only for SAVED_HOURS. A run also stops by itself: nothing starts that might not end within --minutes (default 110; a background command here
is stopped at 120). It then ends with "RUN CHECKS: NOT FINISHED" (exit 3, never a pass, no ledger row): run the command again.
--fresh ignores what was saved. A check that failed before and passes now on the same files is reported as flaky, never as a pass.
"""
import sys, os, re, time, subprocess, datetime, hashlib, json, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # -I leaves this folder off the path; check_picker lives here
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
PC = os.path.join(ROOT, 'tools', 'page_checks')

# Each page check and the areas whose changes it guards. A new page check must be added here (--check-tags fails otherwise).
AREAS = {
    'wormhole_tab_check': ['intel', 'layout'],   # 048
    'wormhole_menu_check': ['intel', 'layout'],   # 051
    'wormhole_remove_check': ['intel', 'layout'],   # 065a
    'live_map_filters_check': ['intel', 'layout'],   # 065
    'ly_distance_check': ['intel', 'layout'],   # 067
    'sov_hubs_check': ['intel', 'layout'],   # 068
    'activity_filter_check': ['intel', 'layout'],   # 069
    'wormhole_layout_check': ['intel', 'layout'],   # 056
    'wormhole_tree_check': ['intel', 'layout'],   # 073
    'wormhole_lines_check': ['intel', 'wh', 'layout'],
    'wormhole_look_check': ['wh', 'layout'],   # 099: the map's look (cards, gauges, defaults, shattered), the line menu's scroll; 22 mutants   # 095: the connection line menu, life, snapping; its mutants
    'wormhole_sigs_check': ['intel', 'layout'],   # 059
    'wormhole_ends_check': ['intel', 'layout'],   # 059
    'wormhole_chain_share_check': ['intel'],   # 059
    'wormhole_statics_check': ['intel', 'layout'],   # 061
    'wormhole_effects_check': ['intel', 'layout'],   # 062
    'wormhole_autoadd_check': ['intel'],   # 062
    'wormhole_home_check': ['intel'],   # 063: one Home; system names from the map's table
    'wormhole_types_check': ['intel', 'layout'],   # 083: the Types lookup (which hole types appear where, where they lead)
    'wormhole_bookmarks_check': ['intel', 'wh', 'layout'],   # 111: a system's bookmarks (card, hover, panel, shared maps); every static beside the lock; its mutants
    'combat_sites_check': ['intel', 'wh', 'layout'],   # 106: the combat sites guide (the Wormholes header's Sites)
    'combat_sites_fit_check': ['wh', 'calc', 'fit', 'myship', 'layout'],   # 116: the guide's fit check (the capacitor against pyfa's own) and gas sites; its mutants
    'npc_view_check': ['wh', 'fit', 'pilot', 'group', 'system', 'layout'],   # 120: an NPC's name opens its details, every NPC against CCP's data; its mutants
    'admin_page_check': ['wh', 'layout'],   # 096: admin.html and the site's side of it (the Maps icon, the tab's answer, the caps), against the real map server; its mutants
    'shared_map_check': ['intel', 'wh', 'layout'],   # 090: shared wormhole maps against the real map server (node); its mutants
    'wormhole_mass_check': ['intel', 'layout'],   # 070: the Mass panel (crit or roll a hole), the steps replayed, + Add's Linked to
    'dashless_search_check': ['intel', 'system', 'layout'],   # 064: system names without their "-" in every box; the J-space lines; no map, only its message
    'map_kill_counts_check': ['intel', 'layout'],   # 066: the map labels' kill counts by who died, the hover, the legend, the map key
    'system_boxes_check': ['intel', 'layout'],   # 066: the five system boxes show the map search's list; a pick fills the box
    'wormhole_routes_check': ['intel', 'layout'],   # 062
    'dossier_fights_check': ['pilot', 'system'], 'intel_probe_check': ['intel'],   # 049
    'group_analyzer_check': ['group', 'pilot', 'system'],   # 075: the Group Analyzer (its Fleet tab origin, the Pilot and Fit Analyzer handoffs)
    'system_dossier_check': ['group', 'system', 'pilot', 'intel', 'wh'],   # 112: the System Dossier (History), the Group Analyzer's second round, Intel's and the maps' ways in
    'intel_map_stack_check': ['intel', 'layout'],   # 058
    'intel_bridges_check': ['intel', 'layout'],   # 041
    'intel_home_check': ['intel', 'layout'],   # 071: Intel's Home on the map
    'intel_bridge_zones_check': ['intel', 'layout'],   # 057
    'affiliation_check': ['pilot'], 'assumed_charge_check': ['fit', 'calc'], 'busy_check': ['pilot'],
    'card_width_check': ['layout'], 'charges_check': ['fit', 'calc'], 'damage_chart_check': ['myship', 'calc'], 'ewar_disrupt_check': ['myship', 'calc'], 'ewar_drain_check': ['myship', 'calc'],
    'dossier_check': ['pilot'], 'intel_example_check': ['intel', 'layout'], 'intel_off_map_check': ['intel', 'layout'], 'sso_check': ['system', 'layout'], 'characters_check': ['system', 'intel', 'wh', 'layout'], 'characters_track_check': ['system', 'intel', 'wh', 'layout'], 'characters_share_check': ['wh', 'system', 'layout'], 'sso_game_check': ['intel', 'system', 'layout'], 'sso_online_check': ['intel', 'system', 'layout'], 'sso_standings_check': ['system', 'intel', 'pilot', 'layout'], 'intel_folder_check': ['intel', 'layout'], 'intel_logs_check': ['intel'], 'intel_one_tab_check': ['intel', 'layout'], 'list_caps_check': ['pilot', 'system', 'layout'], 'dossier_kills_check': ['pilot'], 'dossier_pin_check': ['pilot', 'system'], 'kill_groups_check': ['intel', 'pilot', 'system'], 'fleet_hulls_check': ['intel', 'pilot', 'system', 'layout'], 'game_data_check': ['calc', 'fit', 'myship', 'pilot', 'system', 'intel', 'layout'], 'alert_sound_check': ['intel', 'layout'], 'fleet_fit_budget_check': ['pilot', 'system', 'intel'], 'budget_gauge_check': ['pilot', 'system', 'intel', 'layout'], 'scan_rail_check': ['system', 'layout'], 'system_activity_check': ['system', 'intel'], 'extension_check': ['pilot', 'extension'],
    'fight_strip_check': ['myship', 'calc'], 'fighter_application_check': ['fit', 'calc'], 'fighter_bay_check': ['fit', 'calc'],
    'fighter_bombs_check': ['fit', 'calc'], 'fighter_picks_check': ['myship', 'calc'], 'fighter_tile_check': ['myship', 'calc'],
    'fleet_kill_check': ['pilot', 'system'], 'region_names_check': ['intel', 'pilot', 'system'], 'header_check': ['layout', 'intel'],
    'intel_assess_check': ['intel', 'system'], 'intel_check': ['intel'], 'intel_kills_check': ['intel'], 'feed_down_check': ['intel', 'layout'], 'intel_layout_check': ['intel'],
    'intel_place_check': ['intel'], 'intel_words_check': ['intel'], 'intel_gates_check': ['intel'], 'intel_rows_check': ['intel'], 'intel_guard_check': ['intel'], 'intel_bad_connection_check': ['intel', 'layout'], 'intel_fleet_check': ['intel', 'pilot'], 'outside_links_check': ['pilot', 'intel', 'layout'], 'fleet_vs_check': ['pilot', 'system', 'myship'], 'last_kill_check': ['pilot'], 'layout_check': ['layout'], 'matchup_strip_check': ['myship', 'calc'],
    'mine_damage_check': ['myship', 'calc'], 'missile_picks_check': ['myship', 'calc'], 'missing_charges_check': ['fit', 'calc'], 'eft_mutation_check': ['fit', 'calc'],   # build queue 035
    'module_charges_check': ['fit', 'calc'], 'my_ship_check': ['myship'], 'my_ships_check': ['myship'], 'no_shift_check': ['layout'],
    'pilot_rows_check': ['system'], 'request_gates_check': ['intel', 'pilot'], 'ring_track_check': ['fit'], 'sa_size_check': ['system'],
    'scan_contacts_check': ['system'], 'shared_kill_check': ['pilot'], 'tab_links_check': ['pilot', 'group', 'fleet', 'wh'], 'ship_class_check': ['fit', 'system'],
    'support_fighters_check': ['fit', 'calc'], 'system_analyzer_check': ['system'], 'ttk_why_check': ['myship', 'calc'],
    'ui_rules_check': ['layout'], 'unload_check': ['fit'], 'weakness_picks_check': ['myship', 'calc'],
    'zkb_outage_check': ['pilot'], 'zkb_slow_check': ['pilot', 'system'], 'outage_check': ['intel', 'layout', 'pilot', 'system'], 'profile_check': ['layout', 'myship', 'system', 'intel'], 'pilot_chip_check': ['intel'], 'intel_filters_check': ['intel', 'layout'], 'html_escape_check': ['intel', 'pilot', 'myship', 'fit', 'system'], 'logo_check': ['layout'], 'info_panels_check': ['layout', 'intel', 'system', 'pilot', 'myship', 'fit'],   # build queue 036
    'csp_check': ['intel', 'pilot', 'myship', 'fit', 'system', 'layout'], 'close_buttons_check': ['intel', 'pilot', 'layout'], 'intel_redraw_check': ['intel', 'layout'], 'intel_map_layout_check': ['intel', 'layout'], 'intel_map_check': ['intel', 'layout'], 'intel_map_look_check': ['intel', 'layout'], 'intel_map_you_check': ['intel', 'layout'], 'wormhole_filter_check': ['intel', 'layout'], 'sov_upgrades_check': ['intel', 'layout'], 'paths_to_you_check': ['intel', 'layout'], 'tag_only_check': ['intel'], 'wormhole_sig_check': ['intel', 'layout'], 'wormhole_share_check': ['intel', 'layout'], 'route_planner_check': ['intel', 'system', 'layout'],
}
NAMES = sorted({a for v in AREAS.values() for a in v})
# v2026.10.31.7: a page check gets 5 minutes, these more (their longest run under load, x1.5); a hung check fails fast
PAGE_TIMEOUT = 300
SLOW = {'npc_view_check': 1800, 'combat_sites_fit_check': 1500, 'system_dossier_check': 1500, 'admin_page_check': 900, 'wormhole_bookmarks_check': 1200, 'intel_off_map_check': 1200, 'shared_map_check': 1200, 'characters_share_check': 1800, 'characters_track_check': 900, 'wormhole_look_check': 900, 'group_analyzer_check': 1200, 'tab_links_check': 1200, 'activity_filter_check': 1500, 'sov_hubs_check': 1500, 'ly_distance_check': 600, 'live_map_filters_check': 2400, 'intel_home_check': 1200, 'wormhole_mass_check': 3600, 'wormhole_types_check': 900, 'combat_sites_check': 900, 'map_kill_counts_check': 900, 'system_boxes_check': 900, 'wormhole_layout_check': 900, 'wormhole_tree_check': 900, 'wormhole_lines_check': 900, 'ewar_drain_check': 900, 'intel_map_layout_check': 900, 'intel_map_stack_check': 900, 'intel_bridges_check': 900, 'wormhole_sigs_check': 900, 'wormhole_ends_check': 900, 'wormhole_chain_share_check': 900, 'intel_bridge_zones_check': 1500, 'sov_upgrades_check': 900, 'dossier_fights_check': 600, 'intel_kills_check': 1200, 'intel_bad_connection_check': 900, 'intel_guard_check': 600, 'feed_down_check': 600, 'wormhole_tab_check': 900, 'wormhole_menu_check': 900, 'wormhole_remove_check': 900, 'wormhole_home_check': 900, 'dashless_search_check': 600, 'wormhole_filter_check': 900, 'wormhole_sig_check': 900, 'wormhole_share_check': 900, 'route_planner_check': 900, 'intel_map_look_check': 600, 'region_names_check': 600, 'zkb_slow_check': 600, 'outage_check': 1500, 'sso_game_check': 900}
QUARANTINE_MAX_DAYS = 14
# LESSON #200: results kept as they finish, so a run cut off at the 2-hour limit (or by a restart) carries on where it was
SAVED = os.path.join(ROOT, 'tools', 'check_results.local.jsonl')
SAVED_HOURS, RUN_MINUTES, CHAIN_TIMEOUT = 24, 110, 3600
# words about the work, and this runner: no page check reads them
NOT_INPUT = ('roadmap/', 'dscan-tool-history/', 'Claude outputs/', 'tools/check_ledger.md', 'tools/run_checks.py', 'tools/README.md', 'CLAUDE.md', 'LESSONS_LEARNED.md')
TMP_PAGE = re.compile(r'^(?:tmp\w{8}|\.wh_old_\w+)\.html$')   # a changed copy of the page a check is using now (.wh_old_: an older one, from git), or one a killed run left behind
# build queue 027 (Project doc roadmap/page-publish-plan.md): the page checks run on the served copy before every pull request.
# The source-form checks (the PYFA CORE lock, the HTML-sink baseline, LESSON markers) read comments, so they stay on the source.
SERVED_CHECKS = ['csp_check', 'html_escape_check', 'intel_example_check', 'profile_check', 'sso_check', 'header_check']
# build queue 114 (roadmap/page-shrink-plan.md, D5): the served script's local names and spacing are changed, so a mutant (a line of the
# page broken on purpose, to test the check) whose line is inside a function isn't there to break. Those test the check, not the page,
# and run on the source in every delivery: on the served copy they are skipped and counted. The checks' own wordings, listed, so nothing
# else that says "mutant" is let through: a mutant that was made and not caught still fails.
NO_LINE = re.compile(r"""^FAIL\ (?:
    (?:\d+\ )?mutant\ ".*":\ its\ (?:text|line)\ (?:is|isn't|is\ not)\ in\ (?:the\ page|index\.html)(?:\ (?:exactly\ )?once|\ \d+\ times)?(?:\ \(.*)?$
  | .*:\ mutant\ text\ found\ once\ in\ the\ page\ \(\d+\):
  | mutant:\ the\ reader's\ lines\ were\ not\ found\ \(update\ this\ check\)$
  | mutant\ \d+:\ the\ line\ .*\ was\ not\ found\ \(update\ this\ check\)$
  | mutant\ ".*":\ INTEL_PROBES\ isn't\ in\ the\ page$)""", re.X)
# Page checks that read the source's own text and can't run on the served copy, and why
SOURCE_ONLY = {
    'wormhole_types_check': 'reads a generated table by its comment',
    'sso_standings_check': "reads fkRowHtml's text",
    'outage_check': 'shortens a wait written inside a function',
}

def quarantine():
    """The ledger's Quarantine table: {check: (why, since, until)} and the problems with it."""
    q, problems = {}, []
    try: text = open(os.path.join(ROOT, 'tools', 'check_ledger.md'), encoding='utf-8').read()
    except FileNotFoundError: return q, problems
    sec = text.split('## Quarantine', 1)[1].split('\n## ', 1)[0] if '## Quarantine' in text else ''
    for l in sec.splitlines():
        c = [x.strip() for x in l.strip().strip('|').split('|')]
        if len(c) != 4 or c[0] in ('Check', '') or set(c[0]) <= set('-:'): continue
        name, why, since, until = c[0].strip('`'), c[1], c[2], c[3]
        try: d0, d1 = (datetime.date.fromisoformat(x) for x in (since, until))
        except ValueError: problems.append(f'{name}: dates must be YYYY-MM-DD ({since}, {until})'); continue
        if name not in AREAS: problems.append(f'{name}: not a page check')
        if (d1 - d0).days > QUARANTINE_MAX_DAYS: problems.append(f'{name}: quarantined {(d1 - d0).days} days, at most {QUARANTINE_MAX_DAYS}')
        if not why: problems.append(f'{name}: no reason given')
        q[name] = (why, d0, d1)
    return q, problems

def fast(html):
    q = lambda f: f'python3 -I tools/{f} {html}'
    return [   # (label, command, pass test on the last line); the same commands as the chain's steps
        ('every page check has an area', 'python3 -I tools/run_checks.py --check-tags', lambda l: l.endswith(' 0 problems')),
        # v2026.10.31.7: the page checks and the chain read pyfa's data from PYFA_SRC; an older checkout passes most of them quietly
        ('PYFA_SRC is the verified pyfa', 'python3 -I tools/run_checks.py --check-pyfa-src', lambda l: l.endswith(' 0 problems')),
        # build queue 102 (LESSON #203): pyfa's effects load with the helpers they import, every reactive hardener runs
        ('pyfa effect loader self-test (102)', 'python3 -I tools/pyfa_effects.py --self-test', lambda l: l.endswith('; ok')),
        ('personal data (LESSON #90)', 'python3 -I tools/check_pii.py .', lambda l: bool(re.search(r' 0 problems($|[;( ])', l))),
        ('UI rules', q('check_ui_rules.py'), lambda l: l.endswith(' 0 problems')),
        ('CSP script hash (LESSON #145)', q('csp_hash.py') + ' --check', lambda l: l.endswith(': 0 problems')),
        ('CSP script hash of admin.html (096)', 'python3 -I tools/csp_hash.py --check admin.html', lambda l: l.endswith(': 0 problems')),
        ('CSP hash tool self-test', q('csp_hash.py') + ' --self-test', lambda l: l.endswith(': ok')),
        ('the site icons rendered (022)', 'python3 -I tools/render_icons.py --check', lambda l: l.endswith(' 0 problems')),
        ('no new unescaped HTML (LESSON #144)', q('check_html_sinks.py'), lambda l: l.endswith(' 0 problems')),
        ('HTML-sink lint self-test', q('check_html_sinks.py') + ' --self-test', lambda l: l.endswith(': ok')),
        ('the Intel example\'s made-up names (offline)', q('check_example_names.py'), lambda l: l.endswith(' 0 problems')),
        ('publish step self-test (027)', 'python3 -I tools/publish.py --self-test', lambda l: l.endswith(': 0 problems')),
        # build queue 114: nothing left over in the page: a top-level name nothing reaches, a CSS class nothing names
        ('unused code and CSS (114)', q('check_unused.py'), lambda l: l.endswith(' 0 problems')),
        ('unused-code lint self-test', 'python3 -I tools/check_unused.py --self-test', lambda l: l.endswith(': 0 problems')),
        ('plan sources lint self-test (LESSON #147)', 'python3 -I tools/check_plan_sources.py --self-test', lambda l: l.endswith(': ok')),
        ('subtext rule', q('check_subtext.py'), lambda l: l.endswith(' 0 problems')),
        ('card names', q('check_card_names.py'), lambda l: l.endswith(' 0 problems')),
        # build queue 058 (LESSON #170): the map's security shown from one function, agreeing with CCP's band for every system
        ('the security the map shows', q('check_sec_shown.py'), lambda l: l.endswith(' 0 problems')),
        ('the security check self-test', 'python3 -I tools/check_sec_shown.py --self-test', lambda l: l.endswith(': ok')),
        ('zKillboard request gates', q('check_request_gates.py'), lambda l: l.endswith(' 0 problems')),
        ('changed-items list (GAME_DATA_PENDING)', q('check_game_data_pending.py'), lambda l: l.endswith(' 0 problems')),   # v2026.11.04.3
        # build queue 061: the community list's statics block (sound on its own; against Wanderer's pinned file when it can be reached)
        ('wormhole statics and type origins (INTEL_WH_STC, IT_WH_FROM)', q('gen_wh_statics.py') + ' --check', lambda l: l.endswith(' 0 problems')),
        ('wormhole statics self-test', 'python3 -I tools/gen_wh_statics.py --self-test', lambda l: l.endswith(': ok')),
        # build queue 106: the combat sites guide's data file, from the hand-kept table and CCP's Sleeper stats (pyfa's SDE, PYFA_SRC)
        ('combat sites data (data/wh-sites.json)', 'python3 -I tools/gen_wh_sites.py --check', lambda l: l.endswith(' 0 problems')),
        ('combat sites table self-test', 'python3 -I tools/gen_wh_sites.py --self-test', lambda l: l.endswith(': ok')),
        # build queue 034 (LESSON #153): the patch-day report on made-up CCP data, a local stand-in for CCP's site (seconds, no network)
        ('the patch-day report (made-up CCP data)', f'python3 -I tools/independent_checks/check_sde_change_report.py {html}', lambda l: l.endswith(': 0 problems')),
        ('error codes and ERRORS.md', q('gen_errors_md.py'), lambda l: l.endswith('ERRORS.md is up to date')),
        ('LESSONS index', 'python3 -I tools/check_lessons_index.py', lambda l: l.endswith(' 0 problems')),
        # build queue 098: a lesson's advice must not name code that is gone (code only, comments out; pyfa's names in PYFA_SRC)
        ('LESSONS names', 'python3 -I tools/check_lessons_names.py', lambda l: l.endswith(' 0 problems')),
        ('LESSONS names self-test', 'python3 -I tools/check_lessons_names.py --self-test', lambda l: l.endswith(': ok')),
        # v2026.10.31.7: seconds, not part of the 40-minute chain's cost; they load the page script in a stub DOM (LESSON #36)
        ('regression suite', f'node regression_suite/run_regression.mjs {html}', lambda l: l.endswith('ALL PASS')),
        ('check picker (made-up edits)', 'python3 -I tools/check_picker.py --self-test', lambda l: l.endswith(' 0 problems')),
        ('saved check results self-test (LESSON #200)', 'python3 -I tools/run_checks.py --self-test', lambda l: l.endswith(': 0 problems')),
        ('D-Scan parse tests', f'node regression_suite/dscan_parse_tests.mjs {html}', lambda l: bool(re.fullmatch(r'(\d+)/\1 PASS', l))),
        # build queue 089: the shared maps server (server/, a Cloudflare Worker; Node 22.5+ for node:sqlite). Its tests (the last line the
        # fail count) and its mutants (each a break the tests must catch)
        ('shared maps server tests (089)', 'node --test --disable-warning=ExperimentalWarning --test-reporter=tap "server/test/*.test.mjs" 2>&1 | grep -E "^(not ok|# (tests|pass|fail) )"', lambda l: l == '# fail 0'),
        ('shared maps server mutants (089)', 'node server/test/mutants.mjs', lambda l: bool(re.fullmatch(r'MUTANTS: \d+ caught, 0 survived', l))),
    ]

def sh(cmd, timeout):
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=ROOT, shell=True, capture_output=True, text=True, timeout=timeout)
        out = (p.stderr.strip() + '\n' + p.stdout.strip()).strip()   # stdout last: a warning on stderr can't hide the result line
    except subprocess.TimeoutExpired:
        out = f'TIMEOUT after {timeout} s'
    return out, time.time() - t0

def last(out): return (out.splitlines() or [''])[-1].strip()

def chain_notices(out):
    """pyfa_update_check's ATTENTION notices: the indented lines right after its 'ATTENTION:' heading, up to the first step line
    ('OK' / 'FAIL') or a blank line. Build queue 035: the old slice took the first 4 indented lines, so OK steps printed after
    two notices were counted as failed steps ('4 steps failed' for 2 notices, 034's run)."""
    if 'ATTENTION' not in out: return []
    got = []
    for l in out.split('ATTENTION', 1)[1].splitlines()[1:]:
        s = l.strip()
        if not l.startswith('  ') or not s or s.startswith(('OK ', 'FAIL')): break
        got.append(l)
    return got

def uses(name, texts):
    """The other page checks this one names anywhere but in its opening words (an import, a file it reads), and theirs in turn."""
    got, todo = set(), [name]
    while todo:
        t = re.sub(r'^\s*"""[\s\S]*?"""', '', texts.get(todo.pop(), ''), count=1)
        new = {m for m in re.findall(r'\b\w+_check\b', t) if m in texts} - got - {name}
        got |= new; todo += new
    return got

def verdict(out):
    """(passed, mutants skipped) of a page check's output."""
    return last(out) == 'FAILURES: 0', 0

def served_verdict(out):
    """The same on the served copy: a check whose every failure is a mutant with no line to break passes, those counted (NO_LINE)."""
    m, fails = re.fullmatch(r'FAILURES: (\d+)', last(out)), [l for l in out.splitlines() if l.startswith('FAIL ')]
    skipped = sum(bool(NO_LINE.match(l)) for l in fails)
    return bool(m) and int(m.group(1)) == len(fails) == skipped, skipped

def fingerprints(html, called=None):
    """fp(name): one hash of everything that check (or the chain) reads: the tracked and new files but NOT_INPUT, the page given and pyfa's
    commit; of the page checks' own files only its own and those it uses, so mending one check keeps the others' results. None without git:
    nothing is reused then."""
    p = subprocess.run(['git', 'ls-files', '-co', '--exclude-standard', '-z'], cwd=ROOT, capture_output=True)
    if p.returncode: return lambda name: None
    h, texts = hashlib.sha256(), {}
    for f in sorted(set(p.stdout.decode('utf-8', 'surrogateescape').split('\0')) - {''}) + [html]:
        if f.startswith(NOT_INPUT) or TMP_PAGE.match(f): continue
        try: b = open(os.path.join(ROOT, f), 'rb').read()
        except OSError: b = b'gone'
        m = re.fullmatch(r'tools/page_checks/(\w+_check)\.py', f)
        if m: texts[m.group(1)] = b.decode('utf-8', 'replace'); continue
        h.update((called if called and f == html else f).encode('utf-8', 'surrogateescape') + b'\0' + hashlib.sha256(b).digest())   # called: the served copy's folder has a new name each run
    src = os.environ.get('PYFA_SRC') or ''
    if src: h.update(subprocess.run(['git', '-C', src, 'rev-parse', 'HEAD'], capture_output=True).stdout)
    base = h.hexdigest()
    def fp(name): return hashlib.sha256((base + ''.join(f'\n{n} {hashlib.sha256(texts.get(n, "").encode()).hexdigest()}' for n in sorted({name} | uses(name, texts)))).encode()).hexdigest()
    return fp

class Saved:
    """The results file: one line of JSON a finished check, written to disk at once. A line cut short by a restart is skipped."""
    def __init__(self, path, fp, fresh=False, now=time.time, again=None):   # fp(name): that check's files; again(): the same worked out now
        self.again, self.told = again, False
        self.path, self.fp, self.now, self.t0, self.run, self.lock = path, fp, now, now(), f'{now():.3f}-{os.getpid()}', threading.Lock()
        self.got, self.failed, self.mins = {}, set(), {}
        try: rows = open(path, encoding='utf-8').read().splitlines() if not fresh else []
        except OSError: rows = []
        for l in rows:
            try: r = json.loads(l); ok = r['fp'] is not None and r['fp'] == fp(r['name']) and 0 <= self.t0 - r['at'] < SAVED_HOURS * 3600; name, good, run, m = r['name'], r['good'], r['run'], r['mins']
            except (ValueError, KeyError, TypeError): continue
            if not ok: continue
            self.mins[run] = max(self.mins.get(run, 0), m)
            if good: self.got[name] = r
            else: self.got.pop(name, None); self.failed.add(name)
    def add(self, name, good, **more):
        fp = self.fp(name)
        if fp and self.again and self.again()(name) != fp:   # changed while it ran: which files it saw isn't known
            fp = None
            if not self.told: self.told = True; print('     files changed during this run: the results they touch are not kept for the next one', flush=True)
        if not fp: return
        r = {'fp': fp, 'at': self.now(), 'run': self.run, 'mins': round((self.now() - self.t0) / 60, 2), 'name': name, 'good': good, **more}
        with self.lock, open(self.path, 'a+b') as f:
            f.seek(0, 2)
            if f.tell(): f.seek(-1, 2); cut = f.read(1) != b'\n'   # a line a restart cut short: never glued to this one
            else: cut = False
            f.write((b'\n' if cut else b'') + json.dumps(r).encode() + b'\n'); f.flush(); os.fsync(f.fileno())
    def before(self): return sum(self.mins.values())   # minutes the earlier parts of this run took

def run_pages(want, cmd, limit, jobs, saved, left, say=lambda l: print(l, flush=True), judge=verdict):
    """Run the page checks not yet passed, several at once, then each failed one once more on its own. cmd(name) -> (out, seconds);
    limit(name): its time limit; left(): seconds before this run must be over; judge(out) -> (passed, mutants skipped).
    -> ({name: result}, [names left])."""
    res = {n: saved.got[n] for n in want if n in saved.got}
    todo, again, lock = [n for n in want if n not in res], {}, threading.Lock()
    def keep(name, good, line, **more):
        saved.add(name, good, line=line, **more); res[name] = {'good': good, 'line': line, **more}; say(line)
        for l in more.get('detail', []): say(l)
    def why(out): return ['     ' + l[:200] for l in out.splitlines() if (l.startswith('FAIL ') and not (judge is served_verdict and NO_LINE.match(l))) or 'Error' in l]
    def passed(name, dt, skipped):
        note = f'; {skipped} mutants skipped (source only)' if skipped else ''
        if name in saved.failed: keep(name, True, f'FLKY {name}: failed in an earlier part of this run, passed now on the same files ({dt:.0f} s{note})', flaky=True, skipped=skipped)
        else: keep(name, True, f'OK   {name} ({dt:.0f} s{note})', skipped=skipped)
    def worker():
        while True:
            with lock:
                name = next((n for n in todo if limit(n) <= left()), None)   # only what surely ends in time
                if name is None: return
                todo.remove(name)
            out, dt = cmd(name)
            good, skipped = judge(out)
            if good: passed(name, dt, skipped)
            else:
                saved.add(name, False); say(f'     {name}: {last(out)[:160]} under load; once more on its own at the end')
                with lock: again[name] = out
    with ThreadPoolExecutor(max_workers=max(1, jobs)) as ex:
        for f in [ex.submit(worker) for _ in range(max(1, jobs))]: f.result()
    for name, out in sorted(again.items()):
        if limit(name) > left(): todo.append(name); continue
        out2, dt2 = cmd(name)
        good, skipped = judge(out2)
        if good: keep(name, True, f'FLKY {name}: {last(out)} under load, passed alone ({dt2:.0f} s)', flaky=True, skipped=skipped, detail=why(out)[:3])
        else: keep(name, False, f'FAIL {name}: {last(out2)}', last=last(out2), detail=why(out2)[:6])
    return res, sorted(todo)

def self_test():
    """The saved results on made-up checks: a cut-off run carries on, nothing is hidden, nothing stale is used."""
    import tempfile
    bad = []
    def eq(what, got, want):
        if got != want: bad.append(what); print(f'PROBLEM {what}: got {got}, want {want}')
    with tempfile.TemporaryDirectory(prefix='saved-') as d:
        path, quiet = os.path.join(d, 'r.jsonl'), lambda l: None
        ran, answer, clock = [], {}, [1000.0]
        def cmd(n): ran.append(n); a = answer.get(n, ['FAILURES: 0']); return (a.pop(0) if len(a) > 1 else a[0]), 1.0
        def go(want, fp='A', room=1e9, lim=lambda n: 60, fresh=False):
            ran.clear(); s = Saved(path, lambda name: fp, fresh, now=lambda: clock[0]); n = [room]
            def left(): n[0] -= 1; return n[0]
            r, rest = run_pages(want, cmd, lim, 1, s, left, quiet); return r, rest, s
        r, rest, _ = go(['a', 'b', 'c', 'd'], room=63)   # time for some of them only
        done = list(ran); eq('a run out of time stops and names the rest', (bool(done), rest), (True, [x for x in 'abcd' if x not in done]))
        r, rest, _ = go(['a', 'b', 'c', 'd']); eq('the next run does only the rest', (ran, rest, sorted(r)), ([x for x in 'abcd' if x not in done], [], list('abcd')))
        go(['a', 'b', 'c', 'd']); eq('all passed: nothing again', ran, [])
        go(['a'], fp='B'); eq('other files: run again', ran, ['a'])
        go(['a'], fresh=True); eq('--fresh: run again', ran, ['a'])
        go(['a'], fp=None); go(['a'], fp=None); eq('no fingerprint: never kept', ran, ['a'])
        answer['e'] = ['FAILURES: 2']; r, _, _ = go(['e']); eq('a failure fails, after two goes', (r['e']['good'], ran), (False, ['e', 'e']))
        r, _, _ = go(['e']); eq('a failure is never kept as done', ran, ['e', 'e'])
        answer['e'] = ['FAILURES: 0']; r, _, _ = go(['e']); eq('failed, then passed on the same files: flaky, not a pass', (r['e']['good'], r['e'].get('flaky')), (True, True))
        answer['f'] = ['FAILURES: 1', 'FAILURES: 0']; r, _, _ = go(['f']); eq('passed alone: flaky', (r['f']['good'], r['f'].get('flaky')), (True, True))
        r, _, _ = go(['f']); eq('flaky stays flaky when carried on', (ran, r['f'].get('flaky')), ([], True))
        with open(path, 'a') as f: f.write('{"fp": "A", "name": "h", "go')   # a restart in the middle of a write
        go(['g']); go(['g', 'h']); eq('a cut line hurts nothing', ran, ['h'])
        _, rest, _ = go(['i'], lim=lambda n: 2e9); eq('a check that might not end in time is left, not started', (ran, rest), ([], ['i']))
        clock[0] += SAVED_HOURS * 3600 + 1; go(['g']); eq('too old: run again', ran, ['g'])
        s = Saved(path, lambda n: 'M', now=lambda: clock[0]); clock[0] += 600; s.add('x', True); s = Saved(path, lambda n: 'M', now=lambda: clock[0]); clock[0] += 300; s.add('y', True)
        s = Saved(path, lambda n: 'N', now=lambda: clock[0], again=lambda: lambda n: 'O')
        import io, contextlib
        with contextlib.redirect_stdout(io.StringIO()): s.add('z', True)
        eq('files changed during the run: not kept', 'z' in Saved(path, lambda n: 'N', now=lambda: clock[0]).got, False)
        eq('a check\'s own copy of the page is no change', [bool(TMP_PAGE.match(x)) for x in ('tmpab12_xyz.html', '.wh_old_062.html', 'index.html', 'tools/tmpab12_xyz.html')], [True, True, False, False])
        T = {'a_check': '"""see c_check"""\nimport b_check', 'b_check': 'open("d_check.py")', 'c_check': '', 'd_check': 'import a_check'}
        eq('what a check uses: the checks it names in its code, and theirs', [sorted(uses(n, T)) for n in T], [['b_check', 'd_check'], ['a_check', 'd_check'], [], ['a_check', 'b_check']])
        N = ['FAIL mutant "a": its line isn\'t in the page once', 'FAIL mutant "a": its text is in the page (if(x){ y)', 'FAIL mutant "a": its text is in the page (0)', 'FAIL mutant "a": its text is in the page',
             'FAIL mutant "a": its text is not in the page exactly once', 'FAIL mutant "a": its text is in the page 0 times', 'FAIL mutant "a": its text is in index.html once (0)',
             "FAIL 13: mutant text found once in the page (0): 'x'", "FAIL mutant: the reader's lines were not found (update this check)", 'FAIL mutant "a": INTEL_PROBES isn\'t in the page',
             'FAIL 054 mutant "a": its text is in the page (0)', "FAIL mutant 042: the line 'if(x) y' was not found (update this check)"]
        eq('served copy: a mutant with no line is skipped, in every wording', served_verdict('\n'.join(N + [f'FAILURES: {len(N)}'])), (True, len(N)))
        for what, l in {'a mutant not caught': 'FAIL mutant "a" was not caught', 'a case of the page': 'FAIL the map: its line isn\'t in the page once', 'a case about text': 'FAIL its text is in the page'}.items():
            eq(f'served copy: {what} fails', served_verdict('\n'.join([N[0], l, 'FAILURES: 2'])), (False, 1))
        eq('served copy: a check that stopped fails', [served_verdict(t)[0] for t in (N[0], N[0] + '\nTIMEOUT after 5 s', N[0] + '\nFAILURES: 2', '')], [False] * 4)
        eq('on the source a mutant with no line fails', verdict(N[0] + '\nFAILURES: 1'), (False, 0))
        eq('the minutes of every part add up', Saved(path, lambda n: 'M', now=lambda: clock[0]).before(), 15.0)
    print(f'SAVED RESULTS: {len(bad)} problems'); return 1 if bad else 0

def check_tags():
    files = {f[:-3] for f in os.listdir(PC) if f.endswith('_check.py')}
    problems = [f'{f}.py: no area in AREAS (tools/run_checks.py)' for f in sorted(files - AREAS.keys())]
    problems += [f'{f}: in AREAS but tools/page_checks/{f}.py is gone' for f in sorted(AREAS.keys() - files)]
    problems += [f'quarantine: {p}' for p in quarantine()[1]]
    for p in problems: print('PROBLEM', p)
    print(f'PAGE CHECK AREAS: {len(files)} page checks, {len(NAMES)} areas ({", ".join(NAMES)}); {len(problems)} problems')
    return 1 if problems else 0

def check_pyfa_src():
    """PYFA_SRC's git HEAD = the commit in tools/pyfa_core_manifest.json (the pyfa every number was verified against)."""
    import json
    want = json.load(open(os.path.join(ROOT, 'tools', 'pyfa_core_manifest.json'), encoding='utf-8'))['pyfa']['commit']
    src = os.environ.get('PYFA_SRC')
    if not src: print('PYFA_SRC: not set (page checks that need pyfa will fail); 0 problems'); return 0
    got = subprocess.run(['git', '-C', src, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    if got == want: print(f'PYFA_SRC: {src} is the verified commit {want[:7]}; 0 problems'); return 0
    print(f'PROBLEM PYFA_SRC {src} is at {got[:7] or "(not a git checkout)"}, not the verified {want[:7]} (tools/pyfa_core_manifest.json)')
    print('PYFA_SRC: 1 problem'); return 1

def version(html):
    m = re.search(r'class="build-tag"[^>]*>(v[\d.]+)<', open(os.path.join(ROOT, html), encoding='utf-8').read())
    return m.group(1) if m else '?'

def served(argv):
    """Make the served copy (tools/publish.py) in a scratch folder and run the served-copy checks against it. Saved, carried on and stopped
    in time like the run on the source (LESSON #200): every page check takes about two hours (114)."""
    import tempfile
    opt = lambda name, default: argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default
    jobs, minutes = int(opt('--jobs', str(min(6, 2 * (os.cpu_count() or 2))))), float(opt('--minutes', str(RUN_MINUTES)))
    t0 = time.time(); failed, say = [], lambda l: print(l, flush=True); left = lambda: minutes * 60 - (time.time() - t0)
    with tempfile.TemporaryDirectory(prefix='served-') as d:
        site = os.path.join(d, '_site'); html = os.path.join(site, 'index.html')
        out, dt = sh(f'python3 -I tools/publish.py --out {site}', 600)
        for l in out.splitlines(): say('     ' + l)
        if last(out) != 'PUBLISH: ok':
            print('RUN CHECKS (served): 1 failed (publish)'); return 1
        steps = [('regression suite (served)', f'node regression_suite/run_regression.mjs --served {html}', lambda l: l.endswith('ALL PASS')),
                 ('D-Scan parse tests (served)', f'node regression_suite/dscan_parse_tests.mjs {html}', lambda l: bool(re.fullmatch(r'(\d+)/\1 PASS', l)))]
        for label, cmd, ok in steps:
            o, t = sh(cmd, 600); good = ok(last(o))
            say(f'{"OK  " if good else "FAIL"} {label} ({t:.0f} s): {last(o)[:160]}')
            if not good: failed.append(label)
        want = [n for n in (sorted(AREAS) if '--all' in argv else SERVED_CHECKS) if n not in SOURCE_ONLY]
        if '--all' in argv:
            for n, why in SOURCE_ONLY.items(): say(f'SKIP {n}: source only ({why})')
        saved = Saved(SAVED, fingerprints(html, 'the served copy'), '--fresh' in argv, again=lambda: fingerprints(html, 'the served copy'))
        kept = [n for n in want if n in saved.got]
        if kept: say(f'carried on from before: {len(kept)} of {len(want)} page checks already passed on exactly these files')
        limit = lambda name: SLOW.get(name, PAGE_TIMEOUT)
        res, rest = run_pages(want, lambda name: sh(f'python3 -I tools/page_checks/{name}.py {html}', limit(name)), limit, jobs, saved, left, say, served_verdict)
    flaky = [n for n in want if n in res and res[n].get('flaky')]; failed += [n for n in want if n in res and not res[n]['good']]
    say('--- what needs a look:' if failed or flaky else '--- no page check needs a look')
    for n in want:
        if n in res and (not res[n]['good'] or res[n].get('flaky')):
            for l in [res[n]['line']] + res[n].get('detail', []): say(l)
    skipped = sum(r.get('skipped', 0) for r in res.values())
    if skipped: print(f'{skipped} mutants skipped in {sum(bool(r.get("skipped")) for r in res.values())} page checks: their line is only in the source, where they run')
    if rest:
        print(f'{len(want) - len(rest)} of {len(want)} page checks done and saved; left: {", ".join(rest)}')
        print(f'RUN CHECKS (served): NOT FINISHED, {len(rest)} left, {len(failed)} failed so far: run the same command again to carry on'); return 3
    print(f'served copy: {len(steps)} steps + {len(want)} page checks in {(time.time() - t0) / 60 + saved.before():.0f} min; {len(flaky)} flaky')
    print(f'RUN CHECKS (served): {len(failed)} failed' + (f' ({", ".join(failed)})' if failed else ''))
    return 1 if failed else 0

def main(argv):
    if '--check-tags' in argv: return check_tags()
    if '--check-pyfa-src' in argv: return check_pyfa_src()
    if '--self-test' in argv: return self_test()
    if '--served' in argv: return served(argv)
    if '--list' in argv:
        for a in NAMES: print(f'{a}: ' + ', '.join(k for k, v in sorted(AREAS.items()) if a in v))
        return 0
    def opt(name, default=None):
        return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default
    tier = opt('--tier', 'fast')
    areas = [a for a in (opt('--area', '') or '').split(',') if a]
    jobs = int(opt('--jobs', str(min(6, 2 * (os.cpu_count() or 2)))))   # v2026.10.31.7: 6 browsers on 2 cores made timing flakes
    skip = {opt(x) for x in ('--tier', '--area', '--jobs', '--since', '--minutes')}
    html = next((a for a in argv if not a.startswith('--') and a not in skip), 'index.html')
    auto = '--auto' in argv
    if auto:   # v2026.10.31.7: from what changed (tools/check_picker.py)
        import check_picker
        tier, areas, why = check_picker.pick(ROOT, opt('--since'), AREAS, NAMES)
        print(f'AUTO: tier {tier}' + (f' --area {",".join(areas)}' if areas else ''))
        for n in check_picker.BASE_NOTE: print('  ' + n)   # 2026-11-08: what it compared with (main, not the last commit)
        for k, v in sorted(why.items()): print(f'  {k}: {v}')
        if '--plan' in argv: return 0
    bad = [a for a in areas if a not in NAMES]
    if tier not in ('fast', 'area', 'calc', 'all') or bad or (tier == 'area' and not areas):
        print(f'usage: --tier fast|area|calc|all, --area one or more of {",".join(NAMES)} (needed with --tier area)'); return 2
    t0 = time.time(); failed, flaky, left_over = [], [], []
    minutes = float(opt('--minutes', str(RUN_MINUTES))); left = lambda: minutes * 60 - (time.time() - t0)
    say = lambda l: print(l, flush=True)   # as it happens, so a run that is cut off has said what it knew
    saved = Saved(SAVED, fingerprints(html), '--fresh' in argv, again=lambda: fingerprints(html))
    for label, cmd, ok in fast(html):
        out, dt = sh(cmd, 600); good = ok(last(out))
        say(f'{"OK  " if good else "FAIL"} {label} ({dt:.0f} s): {last(out)[:160]}')
        if not good: failed.append(label)
    if tier in ('calc', 'all'):
        r = saved.got.get('the pyfa chain')
        if r is None and CHAIN_TIMEOUT > left(): left_over.append('the pyfa chain')
        elif r is None:
            out, dt = sh(f'python3 -I tools/pyfa_update_check.py --run', CHAIN_TIMEOUT)
            bad_steps = [l for l in out.splitlines() if l.strip().startswith('FAIL')]
            notices = chain_notices(out)   # what moved (build queue 035: was the first 4 indented lines, OK steps included)
            good = 'UP TO DATE' in out and not bad_steps and not notices and ' OK ' in out
            r = {'ok': good, 'line': f'{"OK  " if good else "FAIL"} the pyfa chain ({dt / 60:.0f} min): {len(bad_steps)} steps failed, {len(notices)} notices',
                 'detail': ['     notice: ' + l.strip()[:190] for l in notices] + ['     ' + l.strip()[:200] for l in bad_steps]}
            # kept when every step ran and passed: a notice (pyfa has a newer release) still fails the run below, but isn't worth 40 minutes again
            saved.add('the pyfa chain', good or (bool(notices) and not bad_steps and ' OK ' in out), **r)
        if r is not None:
            for l in [r['line']] + r['detail']: say(l)
            if not r['ok']: failed.append('pyfa chain')
    want = sorted(AREAS) if tier == 'all' else sorted(k for k, v in AREAS.items() if set(v) & (set(areas) | ({'calc'} if tier == 'calc' else set())))
    env = '' if os.environ.get('PYFA_SRC') else '(PYFA_SRC not set: page checks that need pyfa will fail) '
    qr, _ = quarantine(); today = datetime.datetime.now(datetime.timezone.utc).date(); held = []
    tmo = lambda name: SLOW.get(name, PAGE_TIMEOUT)
    kept = [n for n in want if n in saved.got]
    if kept: say(f'carried on from before: {len(kept)} of {len(want)} page checks already passed on exactly these files')
    res, rest = run_pages(want, lambda name: sh(f'python3 -I tools/page_checks/{name}.py {html}', tmo(name)), tmo, jobs, saved, left, say)
    left_over += rest
    say('--- what needs a look:' if any(not r['good'] or r.get('flaky') for r in res.values()) else '--- no page check needs a look')
    for name in want:
        r = res.get(name)
        if r is None or (r['good'] and not r.get('flaky')): continue
        if r['good']: flaky.append(name)
        elif name in qr and today <= qr[name][2]:   # quarantined: reported, not counted, until its date
            held.append(name); say(f'QRNT {name}: {r["last"]} (quarantined until {qr[name][2]}: {qr[name][0]})'); continue
        else:
            failed.append(name)
            if name in qr: say(f'     {name}: its quarantine ended {qr[name][2]}')
        for l in [r['line']] + r.get('detail', []): say(l)
    mins = (time.time() - t0) / 60 + saved.before()
    if left_over:   # never a pass, never a ledger row
        print(f'{len(want) - len(rest)} of {len(want)} page checks done and saved; left: {", ".join(left_over)}')
        long = [n for n in rest if tmo(n) >= minutes * 60]
        if long: print(f'--minutes {minutes:g} is shorter than the limit of {", ".join(long)}: give it more')
        print(f'RUN CHECKS: NOT FINISHED, {len(left_over)} left, {len(failed)} failed so far: run the same command again to carry on'); return 3
    run_desc = ('auto: ' if auto else '') + tier + (f' ({",".join(areas)})' if areas else '')
    print(f'{env}{version(html)}, tier {run_desc}: {len(fast(html))} lints{" + the pyfa chain" if tier in ("calc", "all") else ""} + {len(want)} page checks in {mins:.0f} min; {len(flaky)} flaky')
    if '--ledger' in argv:
        led = os.path.join(ROOT, 'tools', 'check_ledger.md')
        row = (f'| {datetime.datetime.now(datetime.timezone.utc):%Y-%m-%d} | {version(html)} | {run_desc} | {len(want)} | {mins:.0f} | '
               f'{", ".join(failed) or "none"} | {", ".join(flaky + [f"{h} (quarantined, failed)" for h in held]) or "none"} | (fill in) |\n')
        with open(led, 'a', encoding='utf-8') as f: f.write(row)
        print(f'ledger: appended to tools/check_ledger.md; fill in "Caught" before delivering')
    print(f'RUN CHECKS: {len(failed)} failed' + (f' ({", ".join(failed)})' if failed else ''))
    return 1 if failed else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
