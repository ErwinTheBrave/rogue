import pathlib
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent  # repo root — this script lives in tools/
url = (ROOT / 'rogue.html').resolve().as_uri()
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width':1000,'height':1200})
    pg.goto(url); pg.wait_for_timeout(800)
    pg.evaluate("""
      document.body.innerHTML='<div id="sheet" style="display:grid;grid-template-columns:repeat(9,110px);gap:4px;background:#14161f;padding:10px"></div>';
      for(const id of Object.keys(ITEMS)){
        const it=ITEMS[id];
        const d=document.createElement('div');d.style.textAlign='center';
        d.innerHTML='<img src="'+itemIcon(id)+'" width="72" height="72"><div style="color:#888;font:9px monospace;word-break:break-all">'+id+'</div>';
        sheet.appendChild(d);
      }
    """)
    pg.wait_for_timeout(500)
    pg.screenshot(path='t_items.png', full_page=True)
    b.close()
print('ok')
