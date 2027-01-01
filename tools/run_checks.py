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
    python3 -I tools/run_checks.py --served [--all]  # build queue 027: the copy the site serves (tools/publish.py), made in a
                                                     # scratch folder, through SERVED_CHECKS (--all: every page check); its results
                                                     # are saved and carried on as below (114)

Which tier (CLAUDE.md "Checks"): --auto (v2026.10.31.7, page unchanged) picks it from the changed lines and files
(tools/check_picker.py): a calculation change or one of its inputs -> calc (+ the areas that show it); page or Intel work ->
area with the areas touched; shared code, anything unmapped, or every 5th delivery -> all. Pick by hand only to run more.
The fast lints always run, now with the regression suite and the D-Scan parse tests (seconds; they load the page script the
way the chain does, so a start-up error can't wait for a calc run). Each page check has 5 minutes (tools/check_limits.json: more), so a hung one
fails fast. A page check that fails is run again on its own once: passing then, it is reported as flaky (timing under load),
not as a pass. A check in the ledger's Quarantine table still runs, but its failure doesn't fail the run until its date passes
(at most 14 days; then it fails the run). Ends with "RUN CHECKS: N failed" (0 to deliver).

A long run never loses its work (LESSON #200; the owner, 2026-12-15: "make sure something is in place to avoid losing results"), and starts
over only when something it tested has changed (build queue 123, LESSON #210; the owner, 2026-12-21: "hours and hours of lost build time"):
  * Every result (a page check, a step of the pyfa chain, the server's mutants) is printed and saved (SAVED, git-ignored) the moment it
    finishes. The same command again carries on: what passed is kept, the rest and whatever failed is run. Only for SAVED_HOURS.
  * A result counts only for exactly the same files (fingerprints). Files that kind of check never opens are left out of it (NOT_PAGE,
    NOT_CHAIN, NOT_INPUT); a new or unknown file counts. The lists are proven, not trusted: a check the branch could have made read something
    new (its own code, a helper, a tool, the lists changed) runs under strace and fails if it opened a file left out. --check-inputs does
    that for every one. Without strace nothing is left out then. The code that decides what a pass is counts too (JUDGES).
  * Time limits are in tools/check_limits.json and never count. Over its limit, a check runs once more alone with twice the time (at most what
    fits one part of a run): passing then it is reported SLOW, not failed.
  * Cheap things first: the fast lints, then the served copy can be made. A failure there ends the run before the long part (--keep-going runs it
    anyway). Then the page checks that failed last time, that the branch changed, or that an edit to the page since the last run touches
    (check_picker; for the order only: every check still runs), then the chain, then the rest, the longest time limit first (in_order, build
    queue 124: a long check left for late no longer fits the part). While the chain runs, which keeps one core busy, one of the rest runs beside it.
  * The files are compared again at the end: anything changed while it ran is NOT FINISHED, never a pass.
A run also stops by itself: nothing starts that might not end within --minutes (default 110; a background command here is stopped at 120). It
then ends with "RUN CHECKS: NOT FINISHED" (exit 3, never a pass, no ledger row): run the command again. --fresh ignores what was saved. A check
that failed before and passes now on the same files is reported as flaky, never as a pass.
"""
import sys, os, re, time, subprocess, datetime, hashlib, json, threading, fnmatch, shlex, shutil, signal, inspect, tempfile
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
    'mass_sheet_check': ['intel', 'layout'],   # 136: the Mass panel's Cheat Sheet (its counts played) and the hole types lit by your location
    'wormhole_mass_check': ['intel', 'layout'],   # 070: the Mass panel (crit or roll a hole), the steps replayed, + Add's Linked to
    'dashless_search_check': ['intel', 'system', 'layout'],   # 064: system names without their "-" in every box; the J-space lines; no map, only its message
    'map_kill_counts_check': ['intel', 'layout'],   # 066: the map labels' kill counts by who died, the hover, the legend, the map key
    'system_boxes_check': ['intel', 'layout'],   # 066: the five system boxes show the map search's list; a pick fills the box
    'wormhole_routes_check': ['intel', 'layout'],   # 062
    'intel_in_wormhole_check': ['intel', 'layout'],   # 113: Intel paused in a wormhole, the exits, alerts, back again
    'own_map_recording_check': ['intel', 'layout'],   # 113: where jumps are recorded, the line about one that isn't, the map the page opens on
    'wormhole_types_set_check': ['intel', 'layout'],   # 141: a connection's type with one press, the ID boxes, the size from the type, the wider map; its mutants
    'stranded_check': ['intel', 'layout'],   # 140: who is stranded if a hole closes: the answer, the sign and its list, the count on the map; its mutants
    'eve_scout_check': ['intel', 'layout'],   # 138: EVE-Scout's holes: when the list is asked, the answers, routes on both maps, the read-only map, where jumps go, Turnur, Undo; its mutants
    'favorites_check': ['intel', 'layout', 'group', 'pilot'],   # 139: Favorites on both maps, the search list's menu, a system shown on its map from a dossier, sending from where you are now
    'wormhole_route_send_check': ['intel', 'layout'],   # 137: a destination through the chain, drawn routes that follow you, holes at their end
    'dossier_fights_check': ['pilot', 'system'], 'intel_probe_check': ['intel'],   # 049
    'group_analyzer_check': ['group', 'pilot', 'system'],   # 075: the Group Analyzer (its Fleet tab origin, the Pilot and Fit Analyzer handoffs)
    'system_dossier_check': ['group', 'system', 'pilot', 'intel', 'wh'],   # 112: the System Dossier (History), the Group Analyzer's second round, Intel's and the maps' ways in
    'intel_map_stack_check': ['intel', 'layout'],   # 058
    'intel_bridges_check': ['intel', 'layout'],   # 041
    'map_tabs_layout_check': ['intel', 'layout'],   # 143: the header, the footer and both map tabs at every width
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
# v2026.10.31.7: a page check gets 5 minutes, a chain step 10; the ones that need more are in LIMITS (their longest run under load, x1.5)
PAGE_TIMEOUT, STEP_TIMEOUT = 300, 600
LIMITS = 'tools/check_limits.json'
QUARANTINE_MAX_DAYS = 14
# LESSON #200: results kept as they finish, so a run cut off at the 2-hour limit (or by a restart) carries on where it was
SAVED = os.path.join(ROOT, 'tools', 'check_results.local.jsonl')
SAVED_HOURS, RUN_MINUTES = 24, 110
LAST_PAGE = os.path.join(ROOT, 'tools', 'check_page.local.html')   # the page the last run checked (git-ignored): what was edited since goes first
SERVER = 'shared maps server mutants (089)'   # a fast lint of nearly 3 minutes: saved, by the server's own files
# LISTS BEGIN (a change here has every check traced again: must_trace)
# words about the work, and this runner: neither a page check nor the chain reads them (a name, or how a folder's names begin)
NOT_INPUT = ('roadmap/', 'dscan-tool-history/', 'Claude outputs/', 'tools/check_ledger.md', 'tools/run_checks.py', 'tools/check_limits.json', 'tools/README.md', 'CLAUDE.md', 'LESSONS_LEARNED.md')
_WORDS = ('.github/*', '.gitignore', '.gitattributes', 'DEVIATIONS.md', 'ERRORS.md', 'METHODOLOGY.md', 'PYFA_CORE.md', 'NOTICE.md', '*/README.md', 'LICENSE', 'CNAME', 'regression_suite/*_findings_*', 'regression_suite/suspect_fits_*',
          'regression_suite/role_bonus_drift_report_*', 'regression_suite/subcap_sweep_ship_details_*')
_LINTS = ('tools/check_card_names.py', 'tools/check_example_names.py', 'tools/check_game_data_pending.py', 'tools/check_html_sinks.py', 'tools/html_sinks_baseline.json', 'tools/check_lessons_*', 'tools/check_picker.py',
          'tools/check_mutant_lines.py', 'tools/check_pii.py', 'tools/pii_reviewed_images.json', 'tools/check_plan_sources.py', 'tools/check_request_gates.py', 'tools/check_sec_shown.py', 'tools/check_subtext.py', 'tools/check_ui_rules.py',
          'tools/check_unused.py', 'tools/check_undeclared.py', 'tools/engine_map.py', 'tools/gen_errors_md.py', 'tools/publish.py', 'tools/publish/*', 'tools/export_public.py', 'tools/site_build.sh', '404.html', 'tools/git-hooks/*', 'tools/handtest/*', 'tools/render_icons.py', 'tools/sde_change_report.py',
          'tools/independent_checks/check_sde_change_report.py')
# files no page check opens: words, lints, and what only the pyfa chain runs
NOT_PAGE = _WORDS + _LINTS + ('tools/pyfa_update_check.py', 'tools/audit_*', 'tools/dump_*', 'tools/check_pyfa_core.mjs', 'tools/check_py_round.mjs', 'tools/select_class_presets.py', 'tools/gen_fighter_ability_icons.py',
          'tools/speed_prop_effects.sha256', 'regression_suite/compare_cap_sim.mjs', 'regression_suite/dscan_parse_tests.mjs', 'regression_suite/run_regression.mjs', 'regression_suite/audit_role_bonus_drift.mjs',
          'regression_suite/scaffold_golden_fit.mjs')
# files no step of the pyfa chain opens (the steps that are fast lints aren't run with it: chain_only)
NOT_CHAIN = _WORDS + _LINTS + ('tools/page_checks/*', 'server/*', 'browser-extension/*', 'admin.html', 'favicon*', 'apple-touch-icon.png', 'regression_suite/dscan_parse_tests.mjs')
# but these page checks do read these: an edit there reruns them (and the checks that use them), not every one
ALSO = {'header_check': ('CNAME',), 'fighter_picks_check': ('METHODOLOGY.md',), 'fighter_tile_check': ('METHODOLOGY.md',), 'intel_check': ('METHODOLOGY.md',)}
# LISTS END
CHECK_FILE = re.compile(r'tools/page_checks/(\w+_check)\.py')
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
        ('public copy of the source self-test (126)', 'python3 -I tools/export_public.py --self-test', lambda l: l.endswith(': 0 problems')),
        # 126: the hook that stands in for GitHub's rule on main; run as git runs it, so a lost executable bit fails too
        ('the pre-push hook refuses main (126)', "for r in main 126-x; do echo \"a b refs/heads/$r c\" | tools/git-hooks/pre-push 2>/dev/null; printf '%s %s ' $r $?; done", lambda l: l.strip() == 'main 1 126-x 0'),
        # build queue 114: nothing left over in the page: a top-level name nothing reaches, a CSS class nothing names
        ('unused code and CSS (114)', q('check_unused.py'), lambda l: l.endswith(' 0 problems')),
        ('unused-code lint self-test', 'python3 -I tools/check_unused.py --self-test', lambda l: l.endswith(': 0 problems')),
        # build queue 128: the opposite: a name a script uses that nothing declares
        ('names nothing declares (128)', q('check_undeclared.py'), lambda l: l.endswith(' 0 problems')),
        ('undeclared-names lint self-test', 'python3 -I tools/check_undeclared.py --self-test', lambda l: l.endswith(': 0 problems')),
        ('engine map self-test (127)', 'python3 -I tools/engine_map.py --self-test', lambda l: l.endswith(': 0 problems')),   # it prints a map, never judges the page
        # build queue 129: a page check breaks a line of the page on purpose (a mutant); a line that is gone or twice there was found hours into a run
        ('every mutant\'s line is on its page (129)', q('check_mutant_lines.py'), lambda l: l.endswith(' 0 problems')),
        ('mutant-line lint self-test', 'python3 -I tools/check_mutant_lines.py --self-test', lambda l: l.endswith(': 0 problems')),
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
        (SERVER, 'node server/test/mutants.mjs', lambda l: bool(re.fullmatch(r'MUTANTS: \d+ caught, 0 survived', l)), SERVER),   # saved
    ]

def stop_tree(p):
    """Stop a command and everything it started: killing the shell alone leaves its python, node and browsers running, slowing what comes next."""
    if os.name != 'posix': p.kill(); return
    kids = {}
    for l in subprocess.run(['ps', '-eo', 'pid=,ppid='], capture_output=True, text=True).stdout.splitlines():
        pid, up = map(int, l.split()); kids.setdefault(up, []).append(pid)
    todo, tree = [p.pid], []
    while todo: x = todo.pop(); tree.append(x); todo += kids.get(x, [])
    for x in tree:
        try: os.kill(x, signal.SIGKILL)
        except (ProcessLookupError, PermissionError): pass

def run(cmd, timeout):
    """(exit code, stdout, stderr); the exit code is None when it was stopped at its time limit."""
    p = subprocess.Popen(cmd, cwd=ROOT, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors='replace')
    try: out, err = p.communicate(timeout=timeout); return p.returncode, out, err
    except subprocess.TimeoutExpired: stop_tree(p); p.communicate(); return None, '', ''

def sh(cmd, timeout):
    t0 = time.time(); rc, out, err = run(cmd, timeout)
    if rc is None: return f'TIMEOUT after {timeout:g} s', time.time() - t0
    return (err.strip() + '\n' + out.strip()).strip(), time.time() - t0   # stdout last: a warning on stderr can't hide the result line

def timed_out(out): return out.startswith('TIMEOUT after ')

def limits():
    """{'chain': {step: seconds}, 'page': {check: seconds}} (LIMITS)."""
    with open(os.path.join(ROOT, LIMITS), encoding='utf-8') as f: d = json.load(f)
    return {k: dict(d[k]) for k in ('chain', 'page')}

def twice(limit, minutes):
    """The time a check gets on its second go after hitting its limit: double, but no more than surely fits one part of a run (15 minutes are kept
    for the lints before it), or it would be left over for ever."""
    return max(limit, min(2 * limit, minutes * 60 - 900))

# ---- which files a check opened (strace), against those its fingerprint leaves out
def kind(name): return 'chain' if name.startswith('chain: ') else 'server' if name == SERVER else 'page'

def left_out(k, f):
    """Is this file left out of that kind of check's fingerprint?"""
    if k == 'server': return not f.startswith('server/')
    return f.startswith(NOT_INPUT) or any(fnmatch.fnmatchcase(f, g) for g in (NOT_PAGE if k == 'page' else NOT_CHAIN))

def also(names):
    """The files left out for page checks that these ones read all the same (ALSO)."""
    return {f for n in names for f in ALSO.get(n, ())}

def opened(log, files):
    """The repository's files a traced command opened or ran (-y prints the whole path of what an open gave back)."""
    got = set()
    for l in open(log, encoding='utf-8', errors='replace'):
        m = re.search(r'= \d+<(/.*)>$', l.rstrip()) if 'exec' not in l.split('(')[0] else re.search(r'execve(?:at)?\((?:[^"]*, )?"([^"]+)"', l)
        if m and 'ENOENT' not in l: got.add(os.path.relpath(os.path.join(ROOT, m.group(1)), ROOT).replace(os.sep, '/'))
    return got & files

def traced(name, cmd, timeout, fp):
    """(exit code, stdout, stderr, [files it opened that its fingerprint leaves out])."""
    fd, log = tempfile.mkstemp(prefix='opened-'); os.close(fd)
    try:
        rc, out, err = run(f'strace -f -y --seccomp-bpf -qq -e trace=open,openat,openat2,execve,execveat -o {shlex.quote(log)} sh -c {shlex.quote(cmd)}', timeout)
        k = kind(name); mine = {name} | uses(name, fp.texts) if k == 'page' else set()
        def bad(f):
            m = CHECK_FILE.fullmatch(f)
            return m.group(1) not in mine if m else left_out(k, f) and f not in also(mine)
        return rc, out, err, sorted(f for f in opened(log, set(fp.files)) if bad(f))
    finally: os.unlink(log)

def look(name, cmd, timeout, fp, trace):
    """Run a check, traced when trace(name) says so -> (exit code, stdout, stderr, seconds taken). One that opened a file left out of its fingerprint
    fails: an edit to that file would have kept its old pass."""
    t0 = time.time()
    if not trace(name): return (*run(cmd, timeout), time.time() - t0)
    rc, out, err, leak = traced(name, cmd, timeout, fp)
    if leak and rc is not None: rc, out = rc or 1, out + f'\nFAIL it opened files the runner leaves out of its saved result: {", ".join(leak)[:300]} (name them for this check in ALSO, tools/run_checks.py)\nFAILURES: files left out'
    return rc, out, err, time.time() - t0

def page_text(rc, out, err, timeout): return f'TIMEOUT after {timeout:g} s' if rc is None else (err.strip() + '\n' + out.strip()).strip()

def lists(text): return text.split('# LISTS BEGIN', 1)[-1].split('# LISTS END', 1)[0]

def branch_changes():
    """(where this branch left main, the files that differ from it, new ones included)."""
    import check_picker
    g = lambda *a: subprocess.run(['git', '-C', ROOT, *a], capture_output=True, text=True).stdout
    base = check_picker.git_base(ROOT)
    return base, {n for n in g('diff', '--name-only', '-z', base).split('\0') + g('ls-files', '--others', '--exclude-standard', '-z').split('\0') if n}

def at(base, f):
    """A file's text there; '' when it wasn't."""
    return subprocess.run(['git', '-C', ROOT, 'show', f'{base}:{f}'], capture_output=True, text=True, encoding='utf-8').stdout

def must_trace(fp, force=False, changed=None, old=None):
    """trace(name): could this branch have made that check open a file it didn't before? Then its run is traced. changed: the files that differ from
    where the branch left main; old: this runner's text there."""
    if changed is None and not force:
        base, changed = branch_changes(); old = at(base, 'tools/run_checks.py')
        force = base == 'HEAD'   # no origin/main: nothing to compare with
    if force or lists(old) != lists(open(os.path.abspath(__file__), encoding='utf-8').read()): return lambda name: True
    code = [f for f in changed if f.startswith(('tools/', 'regression_suite/', 'server/')) and f.endswith(('.py', '.mjs', '.js', '.json')) and not CHECK_FILE.fullmatch(f)]
    own = {m.group(1) for f in changed for m in [CHECK_FILE.fullmatch(f)] if m}
    every = {k: any(not left_out(k, f) for f in code) for k in ('page', 'chain', 'server')}
    return lambda name: every[kind(name)] or bool(kind(name) == 'page' and ({name} | uses(name, fp.texts)) & own)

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

# Build queue 129: what pyfa did on its side says nothing about this run. Anything else it reports (PYFA_SRC on another commit, game data of another
# build, a notice added later) still fails the run.
PYFA_NEWS = ('new pyfa release ', 'pyfa master has new commits', 'could not reach GitHub')
def pyfa_news(out):
    """pyfa_update_check's output -> ([what fails the run], [its notices, which don't: a new release first and in capitals, it is something to plan])."""
    got = [l.strip() for l in chain_notices(out)]; news = [l for l in got if l.startswith(PYFA_NEWS)]; bad = [l for l in got if l not in news]
    if not got and 'UP TO DATE' not in out: bad = ['its version check gave no answer']
    new = [l for l in news if l.startswith(PYFA_NEWS[0])]
    return bad, [l.replace('new pyfa release', 'NEW PYFA RELEASE', 1) + ': plan the update' for l in new] + [l for l in news if l not in new]

def news_words(news):
    """The run's own line about them, and the ledger's ('' for none)."""
    return f'pyfa: {len(news)} notice{"s" * (len(news) != 1)}, not a failure: ' + '; '.join(news) if news else ''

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

def fingerprints(html, called=None, lean=True, root=ROOT):
    """fp(name): one hash of everything that check reads: the tracked and new files but those left out for its kind (left_out; only NOT_INPUT when
    not lean), the page given, pyfa's commit and any local edit there, and the code that judges it (JUDGES); of the page checks' own files only its own and
    those it uses, so mending one check keeps the others' results; origin/main for a check that reads it. None without git: nothing is
    reused then. fp.files: {file: hash} of all of it, words and lints too, but the ledger and the time limits; fp.texts: the page checks' code."""
    git = lambda *a, cwd=root: subprocess.run(['git', '-C', cwd, *a], capture_output=True)
    p = git('ls-files', '-co', '--exclude-standard', '-z')
    if p.returncode:
        none = lambda name: None
        none.files, none.texts = {}, {}
        return none
    src = os.environ.get('PYFA_SRC') or ''
    if JUDGES not in JUDGED: JUDGED[JUDGES] = '\n'.join(inspect.getsource(f) for f in JUDGES).encode() + NO_LINE.pattern.encode()   # once: what this process runs, whatever is written to the file meanwhile
    same = JUDGED[JUDGES]
    if src: same += git('rev-parse', 'HEAD', cwd=src).stdout + git('status', '--porcelain', cwd=src).stdout + git('diff', 'HEAD', cwd=src).stdout
    hs, files, texts = {k: hashlib.sha256(same) for k in ('page', 'chain', 'server')}, {}, {}
    for f in sorted(set(p.stdout.decode('utf-8', 'surrogateescape').split('\0')) - {''}) + [html]:
        if TMP_PAGE.match(f): continue
        try: b = open(os.path.join(root, f), 'rb').read()
        except OSError: b = b'gone'
        d = hashlib.sha256(b).digest()
        if f not in ('tools/check_ledger.md', LIMITS): files[f] = d
        m = CHECK_FILE.fullmatch(f)
        if m: texts[m.group(1)] = b.decode('utf-8', 'replace'); continue
        for k, h in hs.items():
            if k == 'server' and left_out(k, f) or f != html and (left_out(k, f) if lean else f.startswith(NOT_INPUT)): continue
            h.update((called if called and f == html else f).encode('utf-8', 'surrogateescape') + b'\0' + d)   # called: the served copy's folder has a new name each run
    base = {k: h.hexdigest() for k, h in hs.items()}
    main = git('rev-parse', '-q', '--verify', 'origin/main').stdout.decode()
    def fp(name):
        mine = sorted({name} | uses(name, texts)) if kind(name) == 'page' else []
        more = ''.join(f'\n{n} {hashlib.sha256(texts.get(n, "").encode()).hexdigest()}' for n in mine) + ''.join(f'\n{f} {files[f].hex() if f in files else "gone"}' for f in sorted(also(mine))) + (main if any('origin/main' in texts.get(n, '') for n in mine) else '')
        return hashlib.sha256((base[kind(name)] + more).encode()).hexdigest()
    fp.files, fp.texts = files, texts
    return fp

JUDGED = {}

def moved(names, fp, now):
    """What changed while the run was going: the files, else that pyfa or origin/main did."""
    got = sorted(f for f in fp.files.keys() | now.files.keys() if fp.files.get(f) != now.files.get(f))
    return got or ['pyfa or origin/main'] * any(fp(n) != now(n) for n in names)

class Saved:
    """The results file: one line of JSON a finished check, written to disk at once. A line cut short by a restart is skipped."""
    def __init__(self, path, fp, fresh=False, now=time.time, again=None, trace=lambda name: False):   # fp(name): that check's files; again(): the same worked out now; trace(name): its run is traced
        self.again, self.told, self.trace = again, False, trace
        self.path, self.fp, self.now, self.t0, self.run, self.lock = path, fp, now, now(), f'{now():.3f}-{os.getpid()}', threading.Lock()
        self.got, self.failed, self.why, self.mins, self.slow, self.bad = {}, set(), {}, {}, set(), set()   # why: {name: what its last failure said}; slow: hit its time limit, and its second go is still due; bad: failed last time, whatever the files
        try: rows = open(path, encoding='utf-8').read().splitlines() if not fresh else []
        except OSError: rows = []
        for l in rows:
            try:
                r = json.loads(l); (self.bad.discard if r['good'] else self.bad.add)(r['name'])
                ok = r['fp'] is not None and r['fp'] == fp(r['name']) and 0 <= self.t0 - r['at'] < SAVED_HOURS * 3600 and (not r['good'] or bool(r.get('traced')) or not trace(r['name'])); name, good, run, m = r['name'], r['good'], r['run'], r['mins']
            except (ValueError, KeyError, TypeError): continue
            if not ok: continue
            self.mins[run] = max(self.mins.get(run, 0), m)
            (self.slow.add if r.get('slow') and not good else self.slow.discard)(name)
            if good: self.got[name] = r
            else: self.got.pop(name, None); self.failed.add(name); self.why[name] = [str(x) for x in [r.get('last'), *(r.get('detail') or [])] if x]
    def add(self, name, good, **more):
        fp = self.fp(name)
        if fp and self.again and self.again()(name) != fp:   # changed while it ran: which files it saw isn't known
            fp = None
            if not self.told: self.told = True; print('     files changed during this run: the results they touch are not kept for the next one', flush=True)
        if not fp: return
        r = {'fp': fp, 'at': self.now(), 'run': self.run, 'mins': round((self.now() - self.t0) / 60, 2), 'name': name, 'good': good, **({'traced': True} if self.trace(name) else {}), **more}
        with self.lock, open(self.path, 'a+b') as f:
            f.seek(0, 2)
            if f.tell(): f.seek(-1, 2); cut = f.read(1) != b'\n'   # a line a restart cut short: never glued to this one
            else: cut = False
            f.write((b'\n' if cut else b'') + json.dumps(r).encode() + b'\n'); f.flush(); os.fsync(f.fileno())
    def before(self): return sum(self.mins.values())   # minutes the earlier parts of this run took

def run_pages(want, cmd, limit, jobs, saved, left, say=lambda l: print(l, flush=True), judge=verdict, longer=lambda n: 0, chain=None):
    """Run the page checks not yet passed, in the order given, several at once, then each failed one once more on its own (one stopped at its time limit
    with longer(name) seconds; one still due that from an earlier part, first). cmd(name, seconds) -> (out, seconds taken); limit(name): its
    time limit; left(): seconds before this run must be over; judge(out) -> (passed, mutants skipped). chain: (an event set when the pyfa chain
    is done, how many page checks may run beside it): the others wait for it, and so do the second goes at the end. -> ({name: result}, [names left])."""
    res = {n: saved.got[n] for n in want if n in saved.got}
    todo, again, lock = [n for n in want if n not in res], {}, threading.Lock()
    def keep(name, good, line, **more):
        saved.add(name, good, line=line, **more); res[name] = {'good': good, 'line': line, **more}; say(line)
        for l in more.get('detail', []): say(l)
    def why(out): return ['     ' + l[:200] for l in out.splitlines() if (l.startswith('FAIL ') and not (judge is served_verdict and NO_LINE.match(l))) or 'Error' in l]
    def passed(name, dt, skipped):
        note = f'; {skipped} mutants skipped (source only)' if skipped else ''
        if name in saved.failed: keep(name, True, f'FLKY {name}: failed in an earlier part of this run, passed now on the same files ({dt:.0f} s{note})', flaky=True, skipped=skipped, detail=['     then: ' + l.strip()[:200] for l in saved.why.get(name, [])])
        else: keep(name, True, f'OK   {name} ({dt:.0f} s{note})', skipped=skipped)
    def alone(name, first):
        """The second go of a check whose first ended with this output. False: no time for it now."""
        slow = timed_out(first); t = max(longer(name), limit(name)) if slow else limit(name)
        if t > left(): return False
        out, dt = cmd(name, t); good, skipped = judge(out)
        if good and slow: keep(name, True, f'SLOW {name}: over its {limit(name):g} s, passed alone ({dt:.0f} s); give it more in {LIMITS} (keeps every result)', flaky=True, skipped=skipped)
        elif good: keep(name, True, f'FLKY {name}: {last(first)} under load, passed alone ({dt:.0f} s)', flaky=True, skipped=skipped, detail=why(first)[:3])
        else: keep(name, False, f'FAIL {name}: {last(out)}', last=last(out), detail=why(out)[:6])
        return True
    done, beside = chain or (threading.Event(), 0)
    if not chain: done.set()
    if not beside and any(n in saved.slow for n in todo): done.wait()
    for name in [n for n in todo if n in saved.slow]:
        if alone(name, 'TIMEOUT after its limit, in an earlier part of this run'): todo.remove(name)
    def worker(k):
        if k >= beside: done.wait()
        while True:
            with lock:
                name = next((n for n in todo if n not in saved.slow and limit(n) <= left()), None)   # only what surely ends in time
                if name is None: return
                todo.remove(name)
            out, dt = cmd(name, limit(name))
            good, skipped = judge(out)
            if good: passed(name, dt, skipped)
            else:
                saved.add(name, False, last=last(out), detail=why(out)[:3], **({'slow': True} if timed_out(out) else {})); say(f'     {name}: {last(out)[:160]} under load; once more on its own at the end')
                with lock: again[name] = out
    with ThreadPoolExecutor(max_workers=max(1, jobs)) as ex:
        for f in [ex.submit(worker, k) for k in range(max(1, jobs))]: f.result()   # over only when the chain is: at least one worker waited for it
    for name, out in sorted(again.items()):
        if not alone(name, out): todo.append(name)
    return res, sorted(todo)

def chain_only(steps):
    """The chain's steps that aren't among the fast lints, which every run has just done."""
    key = lambda c: sorted(w for w in c.split() if not w.startswith('PYFA_SRC='))
    lints = [key(cmd) for _, cmd, *_ in fast('index.html')]
    return [s for s in steps if key(s[1]) not in lints]

def chain_good(rc, out, ok):
    """A step passed: it ended by itself, exit code 0, and its own test finds what it wants in what it printed."""
    try: return rc == 0 and bool(ok(out))
    except (IndexError, ValueError): return False   # it printed nothing

def run_chain(steps, cmd, limit, saved, left, say, longer=lambda n: 0):
    """The pyfa chain, a step at a time in order, each saved as 'chain: <its name>'; one stopped at its limit once more at the end with longer(name)
    seconds (first, when that was still due from an earlier part). cmd(name, command, seconds) -> (exit code or None, output, seconds taken).
    -> ({name: result}, [names left])."""
    res, due, rest, tests = {}, [], [], {f'chain: {n}': (c, ok) for n, c, ok in steps}
    def go(name, t, slow=False):
        rc, out, dt = cmd(name, tests[name][0], t)
        if rc is None and not slow: saved.add(name, False, slow=True); due.append(name); say(f'     {name}: over its {t:g} s; once more at the end'); return
        good = chain_good(rc, out, tests[name][1]); text = f'TIMEOUT after {t:g} s' if rc is None else last(out)[:160]
        line = (f'FAIL {name} ({dt:.0f} s): {text}' if not good else f'SLOW {name}: over its {limit(name):g} s, passed with more ({dt:.0f} s); give it more in {LIMITS} (keeps every result)' if slow
                else f'FLKY {name}: failed in an earlier part of this run, passed now on the same files ({dt:.0f} s)' if name in saved.failed else f'OK   {name} ({dt:.0f} s): {text}')
        more = {'line': line, **({'flaky': True} if good and (slow or name in saved.failed) else {})}
        saved.add(name, good, **more); res[name] = {'good': good, **more}; say(line)
    def second(names):
        for name in names:
            t = max(longer(name), limit(name))
            if t > left(): rest.append(name)
            else: go(name, t, True)
    second([n for n in tests if n in saved.slow and n not in saved.got])
    for name in tests:
        if name in saved.got: res[name] = saved.got[name]
        elif name in res or name in saved.slow: continue
        elif limit(name) > left(): rest.append(name)
        else: go(name, limit(name))
    second(list(due))
    return res, rest

JUDGES = (verdict, served_verdict, last, timed_out, uses, left_out, also, opened, traced, look, page_text, run, sh, run_pages, chain_good, run_chain)   # what decides a pass: part of every fingerprint

def self_test():
    """The saved results on made-up checks: a cut-off run carries on, nothing is hidden, nothing stale is used."""
    bad = []
    def eq(what, got, want):
        if got != want: bad.append(what); print(f'PROBLEM {what}: got {got}, want {want}')
    with tempfile.TemporaryDirectory(prefix='saved-') as d:
        path, quiet = os.path.join(d, 'r.jsonl'), lambda l: None
        ran, given, answer, clock = [], [], {}, [1000.0]
        def cmd(n, seconds): ran.append(n); given.append(seconds); a = answer.get(n, ['FAILURES: 0']); return (a.pop(0) if len(a) > 1 else a[0]), 1.0
        def go(want, fp='A', room=1e9, lim=lambda n: 60, fresh=False):
            ran.clear(); given.clear(); s = Saved(path, lambda name: fp, fresh, now=lambda: clock[0]); n = [room]
            def left(): n[0] -= 1; return n[0]
            r, rest = run_pages(want, cmd, lim, 1, s, left, quiet, longer=lambda n: twice(lim(n), 110)); return r, rest, s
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
        # build queue 123: over its limit is not failed: once more alone, with twice the time
        answer['s'] = ['TIMEOUT after 60 s', 'FAILURES: 0']; r, _, _ = go(['s']); eq('too slow: a second go with twice the time, reported SLOW', (given, r['s']['good'], r['s'].get('flaky'), r['s']['line'][:4]), ([60, 120], True, True, 'SLOW'))
        go(['s']); eq('a slow pass is kept', ran, [])
        answer['t'] = ['TIMEOUT after 60 s']; r, _, _ = go(['t']); eq('stopped twice: failed', (given, r['t']['good']), ([60, 120], False))
        r, _, _ = go(['t']); eq('stopped twice is never kept as done', (given, r['t']['good']), ([60, 120], False))
        answer['u'] = ['TIMEOUT after 60 s', 'FAILURES: 0']; r, rest, _ = go(['u'], room=100); eq('no time left for the second go: left for the next part', (given, rest, 'u' in r), ([60], ['u'], False))
        r, _, _ = go(['v', 'u']); eq('the next part starts with that second go', (ran, given, r['u']['line'][:4]), (['u', 'v'], [120, 60], 'SLOW'))
        answer['w'] = ['FAILURES: 1', 'TIMEOUT after 60 s']; r, _, _ = go(['w']); eq('failed, then stopped: failed, no longer go', (given, r['w']['good']), ([60, 60], False))
        eq('the second go fits one part of a run', [twice(x, 110) for x in (300, 1800, 3600, 6000)], [600, 3600, 5700, 6000])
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
        # build queue 124: the longest first, and one beside the chain
        L = {'big': 3600, 'long': 2400, 'mid': 900, 'b': 300, 'a': 300, 'n': 300, 'm': 600}; lim = lambda n: L[n]
        eq('the order: what fits only early, then near, then the longest limit, then by name', in_order(L, lim, {'n', 'm'}, 6600), ['big', 'm', 'n', 'long', 'mid', 'a', 'b'])
        eq('half a part itself is not over half', in_order(['a', 'big'], lim, {'a'}, 7200), ['a', 'big'])
        path = os.path.join(d, 'o.jsonl'); order = in_order(L, lim, part=6600)
        r, rest, _ = go(order, room=910, lim=lim); one = list(ran); eq('a part too short for the longest: the others run in the order, those are left', (one, rest), (['mid', 'm', 'a', 'b', 'n'], ['big', 'long']))
        r, rest, _ = go(order, room=2410, lim=lim); two = list(ran); eq('the next part goes on with the longest that fits', (two, rest), (['long'], ['big']))
        r, rest, _ = go(order, lim=lim); eq('and all are done, none twice', (sorted(one + two + ran), sorted(r), rest), (sorted(L), sorted(L), []))
        def together(names, chain, jobs=4, beside=1, reply=None, fail=()):
            """Real threads: what ran while the chain did, how many at once, and the result."""
            on, seen, lock, chaining, count = set(), [], threading.Lock(), [True], {}
            def page(n, seconds):
                with lock: on.add(n); count[n] = count.get(n, 0) + 1; seen.append((n, chaining[0], len(on)))
                time.sleep(.03)
                with lock: on.discard(n)
                return ('FAIL a case: 0 ms left\nFAILURES: 1' if n in fail and count[n] == 1 else 'FAILURES: 0'), 1.0
            def steps():
                try: time.sleep(.2); return chain()
                finally: chaining[0] = False
            s = Saved(os.path.join(d, f'w{len(os.listdir(d))}.jsonl'), lambda n: 'A', now=lambda: clock[0])
            got = with_chain(steps, lambda c: run_pages(names, page, lambda n: 60, jobs, s, lambda: 1e9, quiet, chain=c), beside)
            return got, seen, count
        N = [f'p{i:02}' for i in range(24)]; (c, (r, rest)), seen, count = together(N, lambda: 'steps')
        eq('beside the chain: its result and every check, each once', (c, sorted(r), rest, set(count.values())), ('steps', N, [], {1}))
        eq('one at a time while the chain runs, in the order given; several after it', (max(k for _, w, k in seen if w), [n for n, w, _ in seen if w], max(k for _, w, k in seen if not w) > 1), (1, N[:sum(w for _, w, _ in seen)], True))
        _, seen, _ = together(N[:6], lambda: 0, beside=0); eq('none beside it on one core', any(w for _, w, _ in seen), False)
        (_, (r, _)), seen, count = together(N, lambda: 0, fail={'p01'})
        eq('failed beside the chain, passed at the end: flaky, with what it said', (r['p01']['good'], r['p01'].get('flaky'), count['p01'], seen[-1][:2], r['p01']['detail']), (True, True, 2, ('p01', False), ['     FAIL a case: 0 ms left']))
        def broken(): raise ValueError('x')
        try: together(N[:3], broken); eq('a chain that stops on an error is not hidden', 'no error', 'an error')
        except ValueError: pass
        answer['k'] = ['FAIL a case | 3\nFAILURES: 1']; L['k'] = 60; n = [100]
        s = Saved(path, lambda n: 'A', now=lambda: clock[0]); run_pages(['k'], cmd, lambda n: 60, 1, s, lambda: n.__setitem__(0, n[0] - 30) or n[0], quiet)
        answer['k'] = ['FAILURES: 0']; r, _, _ = go(['k']); eq('failed in one part, passed in the next: flaky, with what it said then', (r['k'].get('flaky'), r['k']['detail']), (True, ['     then: FAILURES: 1', '     then: FAIL a case | 3']))
        eq('the ledger gets it, on one table row', flake_words(['k', 'chain: x'], r), ' Under load first: k: then: FAIL a case / 3.')
        eq('and nothing with none', flake_words([], r), '')
        # the pyfa chain, a step at a time
        path = os.path.join(d, 'c.jsonl'); replies = {}
        def step(name, c, seconds): ran.append((name[7:], seconds)); a = replies.get(name[7:], [(0, 'ok')]); return (*(a.pop(0) if len(a) > 1 else a[0]), 1.0)
        S = [(n, 'x', lambda o: o.splitlines()[-1] == 'ok') for n in ('one', 'two', 'three')]
        def chain(fp='A', room=1e9):
            ran.clear(); sv = Saved(path, lambda name: fp, now=lambda: clock[0]); n = [room]
            def left(): n[0] -= 300; return n[0]
            r, rest = run_chain(S, step, lambda n: 600, sv, left, quiet, lambda n: 1200); return {k[7:]: v['good'] for k, v in r.items()}, [x[7:] for x in rest], r
        got = chain(room=1300)[:2]; eq('the chain cut off: the steps done are kept, the rest named', got, ({'one': True, 'two': True}, ['three']))
        got = chain(); eq('the chain carried on', (ran, got[0]), ([('three', 600)], {'one': True, 'two': True, 'three': True}))
        chain(fp='B'); eq('other files: every step again', len(ran), 3)
        for what, reply, want in (('a wrong result', [(0, 'wrong')], False), ('an exit code', [(1, 'ok')], False), ('nothing printed', [(0, '')], False), ('stopped twice', [(None, '')], False), ('stopped, then right', [(None, ''), (0, 'ok')], True)):
            replies['two'] = list(reply); g, _, r = chain(fp=what); eq(f'a step with {what}', (g['two'], bool(r['chain: two'].get('flaky'))), (want, want))
            if want: eq('a slow step: its second go is last, with twice the time', ran[-1], ('two', 1200)); chain(fp=what); eq('and it is kept', ran, [])
        replies['two'] = [(None, ''), (0, 'ok')]; g, rest, _ = chain(fp='D', room=2000); eq('no time for its second go: left', (g, rest), ({'one': True, 'three': True}, ['two']))
        chain(fp='D'); eq('the next part starts with it', ran, [('two', 1200)])
        # which edits reach which saved results: real files in a made-up repository
        root = os.path.join(d, 'repo'); git = lambda *a: subprocess.run(['git', '-C', root, *a], capture_output=True, text=True)
        def put(f, text): os.makedirs(os.path.dirname(os.path.join(root, f)), exist_ok=True); open(os.path.join(root, f), 'w').write(text)
        code = {'tools/page_checks/a_check.py': 'import helper', 'tools/page_checks/b_check.py': "git('show', 'origin/main:index.html')", 'tools/page_checks/c_check.py': 'import a_check'}
        for f in ('index.html', 'METHODOLOGY.md', 'DEVIATIONS.md', 'CLAUDE.md', 'roadmap/x.md', 'tools/check_ledger.md', LIMITS, 'tools/run_checks.py', 'tools/pyfa_update_check.py', 'tools/check_ui_rules.py', 'tools/gen_mode_table.py',
                  'tools/page_checks/helper.py', 'server/worker.mjs', 'data/x.json', *code): put(f, code.get(f, 'x'))
        git('init', '-q'); commit = lambda: (git('add', '-A'), git('-c', 'user.name=x', '-c', 'user.email=x', 'commit', '-qm', 'x'), git('update-ref', 'refs/remotes/origin/main', 'HEAD')); commit()
        old_also = dict(ALSO); ALSO.clear(); ALSO['a_check'] = ('METHODOLOGY.md',)
        N = ['a_check', 'b_check', 'c_check', 'chain: x', SERVER]; now = lambda lean=True: fingerprints('index.html', lean=lean, root=root)
        def kept(edit, lean=True):
            was = now(lean); a = [was(n) for n in N]; undo = edit(); b = now(lean); r = ''.join('1' if x == b(n) else '0' for n, x in zip(N, a)); m = moved(N, was, b); undo(); return r, m
        def write(f):
            def edit():
                q = os.path.join(root, f); old = open(q).read() if os.path.exists(q) else None; put(f, (old or '') + '\n# more')
                return lambda: put(f, old) if old is not None else os.unlink(q)
            return edit
        for f, want in {'index.html': '00001', 'tools/new_thing.py': '00001', 'data/x.json': '00001', 'tools/gen_mode_table.py': '00001', LIMITS: '11111', 'tools/check_ledger.md': '11111', 'tools/run_checks.py': '11111', 'CLAUDE.md': '11111',
                        'roadmap/x.md': '11111', 'DEVIATIONS.md': '11111', 'METHODOLOGY.md': '01011', 'tools/check_ui_rules.py': '11111', 'tools/pyfa_update_check.py': '11101', 'server/worker.mjs': '00010',
                        'tools/page_checks/helper.py': '00011', 'tools/page_checks/a_check.py': '01011', 'tools/page_checks/b_check.py': '10111'}.items():
            got, m = kept(write(f)); eq(f'an edit to {f}: what is kept (three page checks, the chain, the server)', got, want)
            eq(f'an edit to {f} during a run: ' + ('nothing it tested' if f in (LIMITS, 'tools/check_ledger.md') else 'seen at its end'), m, [] if f in (LIMITS, 'tools/check_ledger.md') else [f])
        eq('without strace a lint counts for the page checks and the chain', kept(write('tools/check_ui_rules.py'), False)[0], '00001')
        put('CLAUDE.md', 'newer')
        def newer(): git('add', '-A'); commit(); return lambda: None
        eq('origin/main moved: only the check that reads it', kept(newer), ('10111', ['pyfa or origin/main']))
        def judged():
            old = JUDGES[:]; globals()['JUDGES'] = old[1:]; return lambda: globals().__setitem__('JUDGES', old)
        eq('other judging code: nothing kept', kept(judged)[0], '00000')
        eq('the judging code is read once, not from a file edited meanwhile', JUDGES in JUDGED, True)
        ALSO.clear(); ALSO.update(old_also)
        # which checks are traced
        me = open(os.path.abspath(__file__), encoding='utf-8').read(); fp = now()
        tr = lambda changed, old=me, force=False: ''.join(str(int(must_trace(fp, force, set(changed), old)(n))) for n in N)
        eq('traced: only what could open something new', [tr([]), tr(['index.html', 'CLAUDE.md', LIMITS, 'tools/run_checks.py', 'tools/check_pii.py']), tr(['tools/page_checks/a_check.py']), tr(['tools/page_checks/helper.py']), tr(['tools/gen_mode_table.py']),
            tr(['tools/pyfa_update_check.py']), tr(['server/worker.mjs']), tr([], me.replace("'LICENSE', ", '', 1)), tr([], me.replace("('CNAME',)", '()', 1)), tr([], force=True)], ['00000', '00000', '10100', '11100', '11110', '00010', '11101', '11111', '11111', '11111'])
        rows = os.path.join(d, 't.jsonl'); Saved(rows, lambda n: 'A').add('x', True)
        eq('a pass that was not traced is not kept where a traced one is wanted', ['x' in Saved(rows, lambda n: 'A', trace=lambda n: t).got for t in (False, True)], [True, False])
        Saved(rows, lambda n: 'A', trace=lambda n: True).add('x', True); eq('a traced one is', 'x' in Saved(rows, lambda n: 'A', trace=lambda n: True).got, True)
        if shutil.which('strace') and sys.platform.startswith('linux'):
            fp = fingerprints('index.html'); see = lambda name, c: look(name, c, 60, fp, lambda n: True)
            rc, out, _, _ = see('header_check', 'cat CNAME > /dev/null; cd tools && cat ../DEVIATIONS.md > /dev/null; echo "FAILURES: 0"'); eq('a page check that opens a file left out fails', (rc, verdict(out)[0], 'DEVIATIONS.md' in out, 'CNAME' in out), (1, False, True, False))
            rc, out, _, _ = see('header_check', 'cat tools/page_checks/layout_check.py > /dev/null; echo "FAILURES: 0"'); eq('or another page check it doesn\'t name', (rc, 'layout_check' in out), (1, True))
            rc, out, _, _ = see('chain: x', 'cat METHODOLOGY.md > /dev/null; echo ok'); eq('and a chain step', chain_good(rc, out, lambda o: 'ok' in o), False)
            rc, out, _, _ = see('header_check', 'cat index.html CNAME tools/page_checks/header_check.py > /dev/null; echo "FAILURES: 0"'); eq('one that opens only what counts passes', (rc, verdict(out)[0]), (0, True))
        if os.name == 'posix':
            out, dt = sh('sleep 31.7 & (sleep 31.7; true); true', 1); time.sleep(.2)
            eq('a command over its limit is stopped with all it started', (timed_out(out), dt < 10, 'sleep 31.7' in subprocess.run(['ps', '-eo', 'args='], capture_output=True, text=True).stdout.splitlines()), (True, True, False))
        # build queue 129: pyfa's own news is said, not failed; anything else its version check reports still fails
        says = lambda *l: 'manifest  v1\n\n' + ('ATTENTION:\n  ' + '\n  '.join(l) if l else 'UP TO DATE: pyfa matches the verified version.')
        master, new, deaf = 'pyfa master has new commits (check the changelog)', 'new pyfa release v9.0.0 (verified against v2.71.0)', 'could not reach GitHub -- check pyfa releases by hand'
        eq('pyfa up to date: nothing to say', pyfa_news(says()), ([], []))
        eq('new commits, or no answer from GitHub: said, not failed', [pyfa_news(says(l)) for l in (master, deaf)], [([], [master]), ([], [deaf])])
        eq('a new release: first, in capitals', pyfa_news(says(master, new)), ([], ['NEW PYFA RELEASE v9.0.0 (verified against v2.71.0): plan the update', master]))
        for l in ('local PYFA_SRC is not the verified commit', 'SDE client build 1 != verified 2', 'something added later'): eq(f'{l}: fails', pyfa_news(says(master, l)), ([l], [master]))
        eq('no answer at all: fails', [bool(pyfa_news(t)[0]) for t in ('', 'Traceback\nKeyError: x', 'TIMEOUT after 120 s')], [True] * 3)
        eq('its words', [news_words([]), news_words(['a']), news_words(['a', 'b'])], ['', 'pyfa: 1 notice, not a failure: a', 'pyfa: 2 notices, not a failure: a; b'])
        import pyfa_update_check
        eq('the words it knows are the ones the version check writes', [w for w in PYFA_NEWS if w not in open(pyfa_update_check.__file__, encoding='utf-8').read()], [])
        eq('a failed lint or served copy ends the run early', [stops([], []), stops(['UI rules'], []), stops(['the served copy'], ['--keep-going'])], [False, True, False])
    print(f'SAVED RESULTS: {len(bad)} problems'); return 1 if bad else 0

def check_tags():
    files = {f[:-3] for f in os.listdir(PC) if f.endswith('_check.py')}
    problems = [f'{f}.py: no area in AREAS (tools/run_checks.py)' for f in sorted(files - AREAS.keys())]
    problems += [f'{f}: in AREAS but tools/page_checks/{f}.py is gone' for f in sorted(AREAS.keys() - files)]
    problems += [f'quarantine: {p}' for p in quarantine()[1]]
    try: lim = limits()
    except (OSError, ValueError, KeyError) as e: lim = {}; problems.append(f'{LIMITS} can\'t be read: {e!r}')
    steps = open(os.path.join(ROOT, 'tools', 'pyfa_update_check.py'), encoding='utf-8').read()
    for k, d in lim.items():
        for n, t in d.items():
            if n not in AREAS if k == 'page' else f"('{n}'," not in steps: problems.append(f'{LIMITS}: {n} is no {"page check" if k == "page" else "step of the pyfa chain"}')
            if not isinstance(t, int) or t <= 0: problems.append(f'{LIMITS}: {n}: {t!r} is not a number of seconds')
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

def start(html, argv, say, called=None):
    """(fingerprints, trace, lean) for this run: which checks are traced (must_trace), or, without strace, nothing left out of a fingerprint."""
    fp = fingerprints(html, called); trace = must_trace(fp, '--check-inputs' in argv)
    if not any(trace(n) for n in [*AREAS, 'chain: ', SERVER]): return fp, trace, True
    if shutil.which('strace') and sys.platform.startswith('linux'):
        say('     this branch can change which files the checks open: those checks run traced (strace)'); return fp, trace, True
    say('     no strace here to see which files the checks open: every file counts in every saved result')
    return fingerprints(html, called, False), lambda name: False, False

def page_cmd(html, fp, trace):
    def cmd(name, seconds):
        rc, out, err, dt = look(name, f'python3 -I tools/page_checks/{name}.py {html}', seconds, fp, trace)
        return page_text(rc, out, err, seconds), dt
    return cmd

def in_order(names, limit, near=(), part=RUN_MINUTES * 60):
    """The order to start page checks in (build queue 124): one whose limit is over half a part of the run (it fits only early), then those in near,
    then the others; in each, the longest limit first. By limits, not measured times: the total is within 2 minutes, and nothing more is kept."""
    return sorted(names, key=lambda n: (limit(n) <= part / 2, n not in near, -limit(n), n))

def first_and_rest(want, html, saved, limit, part=RUN_MINUTES * 60):
    """The page checks in the order to run them, each part by in_order: (first, rest). First: those that failed last time, those this branch changed (and the checks that use
    them), and those an edit to the page since the last run touches. The rest: what the branch's page edits touch, then the others. Only the
    order: every one still runs (build queue 123: keeping the untouched ones hid real failures, LESSON #210)."""
    import check_picker
    page = open(os.path.join(ROOT, html), encoding='utf-8').read(); early, near = set(saved.bad), set()
    def touched(old):
        areas = check_picker.map_html(old, page)[0]
        return set(want) if areas & {check_picker.ALL, check_picker.PAGES} else {n for n in want if set(AREAS[n]) & areas}
    try: old = open(LAST_PAGE, encoding='utf-8').read()
    except OSError: old = page
    if old != page: early |= touched(old)
    base, files = branch_changes(); changed = {m.group(1) for f in files for m in [CHECK_FILE.fullmatch(f)] if m}
    early |= {n for n in want if ({n} | uses(n, saved.fp.texts)) & changed}
    was = at(base, 'index.html')
    if was and was != page: near = touched(was)
    with open(LAST_PAGE, 'w', encoding='utf-8') as f: f.write(page)
    if len(early & set(want)) == len(want): early = set(saved.bad)   # everything is touched: nothing to put first
    return in_order([n for n in want if n in early], limit, part=part), in_order([n for n in want if n not in early], limit, near, part)

def flake_words(names, res):
    """For the ledger: what each check that failed and then passed said the first time ('' for none)."""
    said = [f'{n}: ' + (re.sub(r'\s+', ' ', next((l for l in res[n].get('detail', []) if 'FAIL ' in l), '') or res[n]['line']).replace('|', '/').strip()[:140]) for n in names if n in res]
    return ' Under load first: ' + '; '.join(said) + '.' if said else ''

def with_chain(chain, pages, beside):
    """Run the pyfa chain and the page checks together: chain() -> its result, pages((event, beside)) -> theirs. The event is set when the chain is
    over, also when it stopped on an error."""
    done = threading.Event()
    def go():
        try: return chain()
        finally: done.set()
    with ThreadPoolExecutor(max_workers=1) as ex:
        f = ex.submit(go); got = pages((done, beside)); return f.result(), got

def stops(failed, argv):
    """After the fast lints and the served copy: does the run end here, before the long part?"""
    return bool(failed) and '--keep-going' not in argv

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
        lim = limits()['page']; limit = lambda name: lim.get(name, PAGE_TIMEOUT)
        want = in_order([n for n in (AREAS if '--all' in argv else SERVED_CHECKS) if n not in SOURCE_ONLY], limit, part=minutes * 60)
        if '--all' in argv:
            for n, why in SOURCE_ONLY.items(): say(f'SKIP {n}: source only ({why})')
        again = lambda: fingerprints(html, 'the served copy', lean)
        fp, trace, lean = start(html, argv, say, 'the served copy')
        saved = Saved(SAVED, fp, '--fresh' in argv, again=again, trace=trace)
        kept = [n for n in want if n in saved.got]
        if kept: say(f'carried on from before: {len(kept)} of {len(want)} page checks already passed on exactly these files')
        res, rest = run_pages(want, page_cmd(html, fp, trace), limit, jobs, saved, left, say, served_verdict, lambda name: twice(limit(name), minutes))
        changed = moved(want, fp, again())
    flaky = [n for n in want if n in res and res[n].get('flaky')]; failed += [n for n in want if n in res and not res[n]['good']]
    say('--- what needs a look:' if failed or flaky else '--- no page check needs a look')
    for n in want:
        if n in res and (not res[n]['good'] or res[n].get('flaky')):
            for l in [res[n]['line']] + res[n].get('detail', []): say(l)
    skipped = sum(r.get('skipped', 0) for r in res.values())
    if skipped: print(f'{skipped} mutants skipped in {sum(bool(r.get("skipped")) for r in res.values())} page checks: their line is only in the source, where they run')
    if changed:
        print(f'files changed during this run: {", ".join(changed)[:300]}')
        print('RUN CHECKS (served): NOT FINISHED: what ran before the change says nothing about it: run the same command again'); return 3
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
    t0 = time.time(); failed, flaky, left_over, news = [], [], [], []
    minutes = float(opt('--minutes', str(RUN_MINUTES))); left = lambda: minutes * 60 - (time.time() - t0)
    say = lambda l: print(l, flush=True)   # as it happens, so a run that is cut off has said what it knew
    fp, trace, lean = start(html, argv, say)
    saved = Saved(SAVED, fp, '--fresh' in argv, again=lambda: fingerprints(html, lean=lean), trace=trace)
    for label, cmd, ok, *key in fast(html):
        if key and key[0] in saved.got: say(f'OK   {label}: passed before on exactly these files'); continue
        if key: rc, o, e, dt = look(key[0], cmd, STEP_TIMEOUT, fp, trace); out = page_text(rc, o, e, STEP_TIMEOUT)
        else: out, dt = sh(cmd, STEP_TIMEOUT)
        good = ok(last(out))
        say(f'{"OK  " if good else "FAIL"} {label} ({dt:.0f} s): {last(out)[:160]}')
        if key: saved.add(key[0], good)
        if not good: failed.append(label)
    if tier != 'fast' and html == 'index.html':   # build queue 123: a page that can't be published is found now, not after the long run
        out, dt = sh('python3 -I tools/publish.py --size', STEP_TIMEOUT); good = 'served (gzip' in last(out)
        say(f'{"OK  " if good else "FAIL"} the served copy can be made ({dt:.0f} s): {last(out)[:160]}')
        if not good: failed.append('the served copy')
    if tier != 'fast' and stops(failed, argv):
        print('stopped before the long part: mending these changes what it would test (--keep-going runs it anyway)')
        print(f'RUN CHECKS: {len(failed)} failed ({", ".join(failed)})'); return 1
    want = sorted(AREAS) if tier == 'all' else sorted(k for k, v in AREAS.items() if set(v) & (set(areas) | ({'calc'} if tier == 'calc' else set())))
    env = '' if os.environ.get('PYFA_SRC') else '(PYFA_SRC not set: page checks that need pyfa will fail) '
    qr, _ = quarantine(); today = datetime.datetime.now(datetime.timezone.utc).date(); held = []
    lim = limits(); tmo = lambda name: lim['page'].get(name, PAGE_TIMEOUT); step = lambda name: lim['chain'].get(name[len('chain: '):], STEP_TIMEOUT)
    kept = [n for n in want if n in saved.got]
    if kept: say(f'carried on from before: {len(kept)} of {len(want)} page checks already passed on exactly these files')
    pages = lambda names, chain=None: run_pages(names, page_cmd(html, fp, trace), tmo, jobs, saved, left, say, longer=lambda name: twice(tmo(name), minutes), chain=chain)
    first, others = first_and_rest(want, html, saved, tmo, minutes * 60) if want else ([], [])
    if first: say(f'first, {len(first)} page checks that failed last time or that an edit touched')
    res, rest = pages(first); chain, steps, r2, rest2 = {}, [], None, []
    if tier in ('calc', 'all') and not os.environ.get('PYFA_SRC'): failed.append('pyfa chain (PYFA_SRC not set)')
    elif tier in ('calc', 'all'):
        import pyfa_update_check
        out, _ = sh('python3 -I tools/pyfa_update_check.py', 120)   # what moved at pyfa: asked every time, never saved
        bad, news = pyfa_news(out)
        for l in bad + news: say('     notice: ' + l[:190])
        failed += [f'pyfa chain ({l})' for l in bad]
        every = pyfa_update_check.chain_steps(); steps = chain_only(every)
        def cmd(name, c, seconds):
            rc, o, e, dt = look(name, c, seconds, fp, trace)
            return rc, (o + e).strip(), dt
        n = sum(f'chain: {x[0]}' in saved.got for x in steps)
        say(f'the pyfa chain: {len(steps)} steps ({len(every) - len(steps)} more are fast lints, run above)' + (f'; {n} already passed on exactly these files' if n else ''))
        beside = int(jobs > 1 and (os.cpu_count() or 1) > 1)   # the chain keeps one core busy (measured on 2: neither it nor the page check gets slower)
        (chain, more), (r2, rest2) = with_chain(lambda: run_chain(steps, cmd, step, saved, left, say, lambda name: twice(step(name), minutes)), lambda c: pages(others, c), beside); left_over += more
        for name, r in chain.items():
            if not r['good']: failed.append(name)
            elif r.get('flaky'): flaky.append(name)
    if r2 is None: r2, rest2 = pages(others)
    res.update(r2); rest = sorted(rest + rest2)
    left_over += rest
    say('--- what needs a look:' if any(not r['good'] or r.get('flaky') for r in [*res.values(), *chain.values()]) else '--- no check needs a look' + (' so far' if left_over else ''))
    for r in chain.values():
        if not r['good'] or r.get('flaky'): say(r['line'])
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
    changed = moved([*want, SERVER, 'chain: '], fp, fingerprints(html, lean=lean))
    if changed:   # what ran before the change says nothing about it, the lints included
        print(f'files changed during this run: {", ".join(changed)[:300]}')
        print('RUN CHECKS: NOT FINISHED: run the same command again (what the change can\'t touch is kept)'); return 3
    if news: say(news_words(news))
    if left_over:   # never a pass, never a ledger row
        print(f'{len(want) - len(rest)} of {len(want)} page checks done and saved; left: {", ".join(left_over)}')
        long = [n for n in rest if tmo(n) >= minutes * 60]
        if long: print(f'--minutes {minutes:g} is shorter than the limit of {", ".join(long)}: give it more')
        print(f'RUN CHECKS: NOT FINISHED, {len(left_over)} left, {len(failed)} failed so far: run the same command again to carry on'); return 3
    run_desc = ('auto: ' if auto else '') + tier + (f' ({",".join(areas)})' if areas else '')
    print(f'{env}{version(html)}, tier {run_desc}: {len(fast(html))} lints{f" + {len(steps)} steps of the pyfa chain" if tier in ("calc", "all") else ""} + {len(want)} page checks in {mins:.0f} min; {len(flaky)} flaky')
    if '--ledger' in argv:
        led = os.path.join(ROOT, 'tools', 'check_ledger.md')
        row = (f'| {datetime.datetime.now(datetime.timezone.utc):%Y-%m-%d} | {version(html)} | {run_desc} | {len(want)} | {mins:.0f} | '
               f'{", ".join(failed) or "none"} | {", ".join(flaky + [f"{h} (quarantined, failed)" for h in held]) or "none"} | (fill in){flake_words(flaky, res)}{" P" + news_words(news)[1:].replace("|", "/") + "." if news else ""} |\n')
        with open(led, 'a', encoding='utf-8') as f: f.write(row)
        print(f'ledger: appended to tools/check_ledger.md; fill in "Caught" before delivering')
    print(f'RUN CHECKS: {len(failed)} failed' + (f' ({", ".join(failed)})' if failed else ''))
    return 1 if failed else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
