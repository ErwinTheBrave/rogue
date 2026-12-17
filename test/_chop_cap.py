import pathlib, io
from playwright.sync_api import sync_playwright
from PIL import Image
root = pathlib.Path('.')
url = (root/'rogue.html').resolve().as_uri()
phases = [0.0, 0.05, 0.09, 0.13, 0.18, 0.25]
shots=[]
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width':640,'height':480})
    errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url); pg.wait_for_timeout(600)
    pg.evaluate("startGame&&startGame()"); pg.wait_for_timeout(200)
    pg.evaluate("window.requestAnimationFrame=function(){}")
    pg.wait_for_timeout(120)
    for ph in phases:
        pg.evaluate(f"player.swingKind=2;player.swingT={ph};render()")
        pg.wait_for_timeout(30)
        shots.append(Image.open(io.BytesIO(pg.screenshot())))
    print('errs:',errs[:2])
    b.close()
W,H=shots[0].size
mont=Image.new('RGB',(W*len(shots),H))
for i,s in enumerate(shots): mont.paste(s,(i*W,0))
mont.save('test/chop_phases.png')
print('saved', mont.size)
