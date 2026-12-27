# Threat Vector

The source of **https://threatvector.space**, a free tool for EVE Online: who's in system, what they fly, and how to beat them.

This is a copy of the source, updated after each release. The work happens elsewhere, so:

- **Problems and ideas:** open an issue here. Please leave out anything private (chat logs, access lists, character names you don't want public) and give the version shown at the top right of the page.
- **Pull requests** aren't merged here, but one that shows a fix is welcome as an issue with the change in it.
- Updates of game data alone (stargates, changed items, wormhole statics) reach the site first and this copy with the next release.
- Comments and documents mention plans, lessons, item numbers, and tests and checks (the server's too) that aren't in this copy.

## What's here

| | |
|---|---|
| `index.html` | the whole tool, with its comments |
| `admin.html`, `404.html`, `img/`, `data/`, icons | the rest of the site |
| `server/` | the server behind shared wormhole maps (a Cloudflare Worker) |
| `browser-extension/` | the zKillboard extension for Chrome and other Chromium browsers |
| `tools/` | what makes the served page, and the tables of game data in it |
| `PYFA_CORE.md`, `DEVIATIONS.md` | which calculations follow [pyfa](https://github.com/pyfa-org/Pyfa), and where they differ on purpose |

## Building the served page

The site serves `index.html` without its comments and with shorter local names. With Python 3 and Node:

```
python3 -I tools/publish.py --out _site
```

`bash tools/site_build.sh` does the same after checking the copy of acorn against npm's. To try the page as it is here, serve this
folder (`python3 -m http.server 8000`) and open http://localhost:8000/.

## License

GNU General Public License v3 or later (`LICENSE`); credits and notices are in `NOTICE.md`. Not made, endorsed or supported by CCP hf.
