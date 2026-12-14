#!/usr/bin/env python3
"""export_icons.py - renders every item icon from rogue.html into ./assets/<id>.png.

The game draws each icon on a 64px canvas (itemIcon(id)); we save each as a
64px transparent PNG. Run after changing sprites:  python export_icons.py
"""
import base64, pathlib
from playwright.sync_api import sync_playwright

url = pathlib.Path("rogue.html").resolve().as_uri()
ASSETS = pathlib.Path("assets")
ASSETS.mkdir(exist_ok=True)

with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
    pg = b.new_page(viewport={"width": 400, "height": 300})
    pg.goto(url)
    pg.wait_for_timeout(800)
    data = pg.evaluate("""() => Object.fromEntries(Object.keys(ITEMS).map(id => {
        const src = itemIcon(id);
        return [id, src];
    }))""")
    b.close()

n = 0
for iid, dataurl in data.items():
    raw = base64.b64decode(dataurl.split(",", 1)[1])
    (ASSETS / f"{iid}.png").write_bytes(raw)
    n += 1
print(f"wrote {n} icons to {ASSETS}/")
