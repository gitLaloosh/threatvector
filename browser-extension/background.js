// Threat Vector for zKillboard (v1.2.0, with the tool's v2026.12.03.2; v1.1.0 with v2026.11.06.2; was "EVE Threat Assessment for zKillboard" v1.0.0, v2026.10.14.80). The owner: "create a google chrome extension
// that would let me right click on a pilot name or killmail in zkillboard.com and send it to the tool"; the menu items:
// "all three" (kill links and pages, pilot links and pages, a selected pilot name). v1.2.0 (build queue 076; the owner: "let's include
// an update to the chrome extension for the tool that allows you to send a corp or alliance to the tool from zkillboard"): corporation
// and alliance links and pages open the Group Analyzer; a selected name the tool tries as a pilot, then an alliance, then a corporation.
//
// What it does: adds right-click items and opens the tool in a new tab with a link the tool reads (see index.html,
// sharedKillLinkInit): #zkill=<killmail ID>, #pilot=<character ID>, #pilotname=<name>, #corp=<corporation ID>, #alliance=<alliance ID>.
// Nothing else: no access to any page's content, no network requests of its own, nothing stored but the tool's address (chrome.storage.sync).
// Permissions: contextMenus (the items) and storage (the address set in the options page).

const DEFAULT_TOOL_URL = 'https://threatvector.space/';
// v1.1.0: the tool moved (build queue 013). A saved address equal to the old default opens the new one, so nobody who pressed
// Save is left on an address that no longer works; anything else saved (a local copy) is kept as it is.
const OLD_DEFAULT_TOOL_URL = 'https://gitlaloosh.github.io/dscan-tool/';
const ZKB = ['*://zkillboard.com/', '*://*.zkillboard.com/'];
const MENUS = [
  {id: 'eta-kill-link', title: 'Open kill in Threat Vector', contexts: ['link'], targetUrlPatterns: ZKB.map(p => p + 'kill/*')},
  {id: 'eta-kill-page', title: 'Open this kill in Threat Vector', contexts: ['page'], documentUrlPatterns: ZKB.map(p => p + 'kill/*')},
  {id: 'eta-pilot-link', title: 'Analyze pilot in Threat Vector', contexts: ['link'], targetUrlPatterns: ZKB.map(p => p + 'character/*')},
  {id: 'eta-pilot-page', title: 'Analyze this pilot in Threat Vector', contexts: ['page'], documentUrlPatterns: ZKB.map(p => p + 'character/*')},
  {id: 'eta-corp-link', title: 'Analyze corporation in Threat Vector', contexts: ['link'], targetUrlPatterns: ZKB.map(p => p + 'corporation/*')},
  {id: 'eta-corp-page', title: 'Analyze this corporation in Threat Vector', contexts: ['page'], documentUrlPatterns: ZKB.map(p => p + 'corporation/*')},
  {id: 'eta-alliance-link', title: 'Analyze alliance in Threat Vector', contexts: ['link'], targetUrlPatterns: ZKB.map(p => p + 'alliance/*')},
  {id: 'eta-alliance-page', title: 'Analyze this alliance in Threat Vector', contexts: ['page'], documentUrlPatterns: ZKB.map(p => p + 'alliance/*')},
  {id: 'eta-pilot-name', title: 'Analyze "%s" in Threat Vector', contexts: ['selection']}
];
const KILL_RE = /zkillboard\.com\/kill\/(\d+)/i;
const PILOT_RE = /zkillboard\.com\/character\/(\d+)/i;
const CORP_RE = /zkillboard\.com\/corporation\/(\d+)/i;
const ALLIANCE_RE = /zkillboard\.com\/alliance\/(\d+)/i;
const MAX_NAME = 100;   // v1.2.0: a selection longer than this isn't a name (pilot, corporation or alliance); the tool decides which it is

// The tool link for a click, or null when there's nothing to open (exported for the extension's check).
function etaLinkFor(info){
  let m;
  switch(info.menuItemId){
    case 'eta-kill-link': case 'eta-kill-page':
      m = String(info.menuItemId === 'eta-kill-link' ? info.linkUrl : info.pageUrl).match(KILL_RE);
      return m ? `#zkill=${m[1]}` : null;
    case 'eta-pilot-link': case 'eta-pilot-page':
      m = String(info.menuItemId === 'eta-pilot-link' ? info.linkUrl : info.pageUrl).match(PILOT_RE);
      return m ? `#pilot=${m[1]}` : null;
    case 'eta-corp-link': case 'eta-corp-page':
      m = String(info.menuItemId === 'eta-corp-link' ? info.linkUrl : info.pageUrl).match(CORP_RE);
      return m ? `#corp=${m[1]}` : null;
    case 'eta-alliance-link': case 'eta-alliance-page':
      m = String(info.menuItemId === 'eta-alliance-link' ? info.linkUrl : info.pageUrl).match(ALLIANCE_RE);
      return m ? `#alliance=${m[1]}` : null;
    case 'eta-pilot-name': {
      const text = String(info.selectionText || '').replace(/\s+/g, ' ').trim();
      if((m = text.match(KILL_RE))) return `#zkill=${m[1]}`;      // a selected kill link
      if((m = text.match(PILOT_RE))) return `#pilot=${m[1]}`;
      if((m = text.match(CORP_RE))) return `#corp=${m[1]}`;       // v1.2.0: a selected corporation or alliance link
      if((m = text.match(ALLIANCE_RE))) return `#alliance=${m[1]}`;
      if(!text || text.length > MAX_NAME) return null;
      return `#pilotname=${encodeURIComponent(text)}`;
    }
  }
  return null;
}

async function etaToolUrl(){
  const {toolUrl} = await chrome.storage.sync.get({toolUrl: DEFAULT_TOOL_URL});
  const u = String(toolUrl || DEFAULT_TOOL_URL).split('#')[0];
  return u === OLD_DEFAULT_TOOL_URL ? DEFAULT_TOOL_URL : u;
}

async function etaHandleClick(info){
  const link = etaLinkFor(info);
  if(!link) return null;
  const url = (await etaToolUrl()) + link;
  await chrome.tabs.create({url});
  return url;
}

function etaCreateMenus(){
  chrome.contextMenus.removeAll(() => { for(const m of MENUS) chrome.contextMenus.create(m); });
}

chrome.runtime.onInstalled.addListener(etaCreateMenus);
chrome.contextMenus.onClicked.addListener((info) => { etaHandleClick(info); });
// for tools/page_checks/extension_check.py
self.ETA = {MENUS, DEFAULT_TOOL_URL, OLD_DEFAULT_TOOL_URL, etaLinkFor, etaHandleClick, etaToolUrl};
