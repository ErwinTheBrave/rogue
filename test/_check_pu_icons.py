
import pathlib
from playwright.sync_api import sync_playwright
url = (pathlib.Path(__file__).parent.parent / 'rogue.html').as_uri()
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width':660,'height':520})
    errs=[]
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url); pg.wait_for_timeout(800)
    info = pg.evaluate("""()=>{
      const ids=POWERUPS.map(p=>p.id);
      const def=puIcon('__nonexistent__');           // the generic gray circle
      const bad=ids.filter(id=>puIcon(id)===def);
      const dup={};const seen=new Set();
      ids.forEach(id=>{const u=puIcon(id);if(seen.has(u))dup[id]=true;seen.add(u);});
      // contact sheet
      const grid=document.createElement('div');
      grid.style.cssText='display:grid;grid-template-columns:repeat(7,1fr);gap:6px;padding:8px;background:#14141e;font:10px monospace;color:#aab';
      ids.forEach(id=>{
        const cell=document.createElement('div');cell.style.textAlign='center';
        cell.innerHTML='<img src="'+puIcon(id)+'" width=48 style="image-rendering:pixelated"><br>'+id;
        grid.appendChild(cell);
      });
      document.body.innerHTML='';document.body.appendChild(grid);
      return {total:ids.length, generic:bad, dups:Object.keys(dup)};
    }""")
    pg.screenshot(path='test/_pu_icons.png')
    b.close()
print(info)
print('ERRORS:', errs if errs else 'none')
