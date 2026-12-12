import pathlib
from playwright.sync_api import sync_playwright
url = pathlib.Path('rogue.html').resolve().as_uri()
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width':700,'height':760})
    pg.goto(url); pg.wait_for_timeout(800)
    pg.evaluate("""
      document.body.innerHTML='<div id="sheet" style="display:grid;grid-template-columns:repeat(8,80px);gap:6px;background:#14161f;padding:10px"></div>';
      const ids=['heatershield','silversaber','clothhood','ragcloak','workgloves','sandals','brassloop','luckybead','bandedshield','woodaxe','watchhelm','studdedvest','battlewraps','marchboots','slateband','toothneck','bulwark','echosaber','bastionhelm','blackiron','giantgrip','chargerboots','thurering','talonbeast','stormguard','nightreaver','deepcrown','ghostweave','thunderfists','stormstrider','voidsignet','mountainheart','firstking','sunsever','sovereign','lionarmor','titangants','westwind','dragoneye','firststar'];
      for(const id of ids){const d=document.createElement('div');d.style.textAlign='center';
        d.innerHTML='<img src="'+itemIcon(id)+'" width="64" height="64"><div style="color:#888;font:9px monospace">'+ITEMS[id].rarity.slice(0,4)+'</div>';
        sheet.appendChild(d);}
    """)
    pg.wait_for_timeout(500)
    pg.screenshot(path='t_items.png')
    b.close()
print('ok')
