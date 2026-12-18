#!/usr/bin/env python3
"""export_icons.py - renders every item icon AND bestiary portrait from rogue.html.

Items: itemIcon(id) on a 64px canvas -> assets/<id>.png. Bestiary portraits:
enemyIcon(key) on a 128px canvas -> assets/enemy_<key>.png. Run after changing
sprites:  python tools/export_icons.py
"""
import base64, pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent  # repo root — this script lives in tools/
url = (ROOT / "rogue.html").resolve().as_uri()
ASSETS = ROOT / "assets"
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
    eicons = pg.evaluate("""() => Object.fromEntries(Object.keys(ETYPES).map(k => {
        return [k, enemyIcon(k)];
    }))""")
    b.close()

n = 0
for iid, dataurl in data.items():
    raw = base64.b64decode(dataurl.split(",", 1)[1])
    (ASSETS / f"{iid}.png").write_bytes(raw)
    n += 1
for key, dataurl in eicons.items():
    raw = base64.b64decode(dataurl.split(",", 1)[1])
    (ASSETS / f"enemy_{key}.png").write_bytes(raw)
    n += 1
print(f"wrote {n} icons to {ASSETS}/")
