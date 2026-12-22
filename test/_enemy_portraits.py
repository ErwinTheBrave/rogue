
import pathlib, io, json
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
root = pathlib.Path('.')
url = (root/'rogue.html').resolve().as_uri()
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width':480,'height':360})
    errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url); pg.wait_for_timeout(800)
    pg.evaluate("startGame&&startGame()"); pg.wait_for_timeout(300)
    pg.evaluate("window.requestAnimationFrame=function(){}")
    pg.wait_for_timeout(150)
    types = pg.evaluate("Object.keys(ETYPES)")
    names = pg.evaluate("Object.fromEntries(Object.entries(ETYPES).map(([k,v])=>[k,v.name]))")
    tiles=[]
    for t in types:
        pg.evaluate(f"enemies.length=0;player.yaw=0;player.pitch=0.05;spawnEnemy('{t}',player.x,player.z-2.6);render()")
        pg.wait_for_timeout(40)
        tiles.append((t, Image.open(io.BytesIO(pg.screenshot()))))
    print('errs:',errs[:3]); print(json.dumps(types))
    b.close()
W,H=tiles[0][1].size
cols=4; rows=(len(tiles)+cols-1)//cols
LBL=26
sheet=Image.new('RGB',(cols*W, rows*(H+LBL)),(12,12,16))
d=ImageDraw.Draw(sheet)
for i,(t,img) in enumerate(tiles):
    x=(i%cols)*W; y=(i//cols)*(H+LBL)
    sheet.paste(img,(x,y))
    d.text((x+6,y+H+6), names[t]+f"  ({t})", fill=(232,198,106))
sheet.save('test/enemy_portraits.png')
print('saved', sheet.size, len(tiles))
