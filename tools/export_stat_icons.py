#!/usr/bin/env python3
"""export_stat_icons.py - renders every SI stat icon from rogue.html into ./assets/si_<key>.png.

The SI registry holds inline SVG strings (viewBox 0 0 12 12); we rasterize each
at 48px on a transparent background, same convention as export_icons.py for
items. Run after changing stat icons:  python tools/export_stat_icons.py
"""
import pathlib, re
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent  # repo root — this script lives in tools/
html = (ROOT / 'rogue.html').read_text(encoding='utf-8')
body = re.search(r'const SI=\{(.*?)\n\};', html, re.S).group(1)
icons = dict(re.findall(r'(\w+):\s*"(<svg.*?</svg>)"', body))
ASSETS = ROOT / 'assets'
ASSETS.mkdir(exist_ok=True)

with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
    pg = b.new_page(viewport={"width": 200, "height": 200})
    pg.goto("about:blank")
    for key, svg in icons.items():
        # 12px viewBox -> 48px raster, transparent background
        big = svg.replace("viewBox='0 0 12 12'", "width='48' height='48' viewBox='0 0 12 12'")
        pg.set_content(f"<body style='margin:0;background:transparent'>{big}</body>")
        pg.wait_for_timeout(60)
        el = pg.query_selector("svg")
        el.screenshot(path=str(ASSETS / f"si_{key}.png"), omit_background=True)
    b.close()

print(f"wrote {len(icons)} stat icons to {ASSETS}/")
