"""Shots of the switcher's heading for every Add/Manage icon pair, at 1440 px (for the owner's pick).
Usage: python3 -I icons.py sw_icons_mockup.html <out.png>
"""
import sys, pathlib
from playwright.sync_api import sync_playwright
from PIL import Image
src, out = sys.argv[1:3]; url = pathlib.Path(src).resolve().as_uri(); tiles = []
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1440, 'height': 900}, device_scale_factor=2)
    pg.goto(url); pg.wait_for_function('window.mockSw', timeout=30000)
    for add in ('person', 'plus'):
        for man in ('gear', 'list', 'pencil'):
            pg.evaluate(f'(() => {{ mockSw.S.add = "{add}"; mockSw.S.man = "{man}"; mockSw.S.n = 3; mockSw.seed(); mockSw.open(); }})()')
            m = pg.wait_for_selector('.ctx-menu'); f = f'/tmp/ic_{add}_{man}.png'; m.screenshot(path=f); tiles.append(f)
    b.close()
ims = [Image.open(t) for t in tiles]; w = max(i.width for i in ims); h = max(i.height for i in ims)
sheet = Image.new('RGB', (w * 3 + 40, h * 2 + 20), (11, 14, 17))
for k, im in enumerate(ims): sheet.paste(im, ((k % 3) * (w + 20), (k // 3) * (h + 20)))
sheet.save(out); print('wrote', out)
