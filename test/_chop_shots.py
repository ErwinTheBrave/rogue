import pathlib
from playwright.sync_api import sync_playwright
url = (pathlib.Path(__file__).parent.parent / 'rogue.html').as_uri()
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width':1280,'height':720})
    pg.goto(url); pg.wait_for_timeout(1000)
    pg.evaluate("startGame&&startGame()"); pg.wait_for_timeout(600)
    pg.evaluate("window.FZ=0;const _r=window.requestAnimationFrame.bind(window);window.requestAnimationFrame=cb=>_r(t=>cb(window.FZ||t));")
    for kind in (2,3):
        for i,st in enumerate((0.02,0.07,0.12)):
            pg.evaluate(f"window.FZ=performance.now();player.swingKind={kind};player.swingT={st};player.atkCd=0;")
            pg.wait_for_timeout(250)
            pg.screenshot(path=f'test/_k{kind}_{i}.png', clip={'x':320,'y':140,'width':640,'height':560})
    b.close()
from PIL import Image
ims=[Image.open(f'test/_k{c}_{i}.png') for c in (2,3) for i in range(3)]
w,h=ims[0].size
m=Image.new('RGB',(w*3,h*2))
for n,im in enumerate(ims): m.paste(im,((n%3)*w,(n//3)*h))
m.save('test/_chop_montage.png')
print('montage saved')
