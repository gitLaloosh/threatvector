# Both map tabs on one layout (mockup, build queue 143)

Made on main 731643c (v2027.01.01.1). One design at every width. Output: `Claude outputs/map_tabs_mockup.html`, approved by the owner on 2027-01-01.

- `names.py <repo>/index.html` makes `names.json` (CCP's system names; not kept).
- `grab.py <dscan|group|pilot|fleet|fit>` draws one analyzer tab with the page checks' made-up data and keeps its HTML in `snap/` (needs PYFA_SRC). A made-up id could belong to a real character or group, so their pictures are emblems of our own.
- `layout.css`, `proto.js`: the prototype, wrapped round the page's own functions; not the build's code.
- `mock.js`: the page's own made-up example (IT_EXAMPLE) and the MOCKUP panel.
- `build.py <repo>/index.html <out.html>`, then `snap.py <mockup>` (515 checks, 360 to 2560 px) and `dat.py` (the filled analyzer tabs at four widths).
