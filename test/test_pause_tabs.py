import pathlib
from playwright.sync_api import sync_playwright
url = (pathlib.Path(__file__).parent.parent / 'rogue.html').as_uri()
errs=[]
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width':1280,'height':720})
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url); pg.wait_for_timeout(1200)
    pg.evaluate("startGame&&startGame()"); pg.wait_for_timeout(800)
    # real pause path: exit pointer lock -> pointerlockchange pauses the game
    pg.evaluate("document.exitPointerLock()")
    pg.wait_for_timeout(400)
    print('paused:', pg.evaluate("paused"), 'lock:', pg.evaluate("document.pointerLockElement===canvas"))
    pg.screenshot(path='test/pause_char.png')
    # FPS switcher in top-left corner
    fps = pg.evaluate("document.getElementById('optFps').getBoundingClientRect()")
    print('fps rect:', fps['x'], fps['y'])
    pg.mouse.click(fps['x']+fps['width']/2, fps['y']+fps['height']/2)
    pg.wait_for_timeout(200)
    print('fps:', pg.evaluate("document.getElementById('optFps').textContent"), 'paused:', pg.evaluate("paused"))
    # tabs
    for tab,name in [('bestiary','BESTIARY'),('run','RUN STATS'),('char','CHARACTER')]:
        r = pg.evaluate("(sel)=>document.querySelector(sel).getBoundingClientRect().toJSON()", ".ptab[data-tab='"+tab+"']")
        pg.mouse.click(r['x']+r['width']/2, r['y']+r['height']/2)
        pg.wait_for_timeout(300)
        title = pg.evaluate("document.getElementById('swTitle').textContent")
        pch = pg.evaluate("document.getElementById('pcWrap').classList.contains('hidden')")
        on = pg.evaluate("document.querySelector('#pauseOpts .ptab.on').dataset.tab")
        print(f"{name}: title='{title}' pcHidden={pch} activeTab={on} paused={pg.evaluate('paused')}")
        pg.screenshot(path='test/pause_%s.png' % tab)
    # resume by clicking the overlay, then re-pause: should reset to CHARACTER tab
    pg.evaluate("document.querySelector('.ptab[data-tab=run]').click()")
    pg.wait_for_timeout(200)
    pg.mouse.click(100, 650)  # overlay background
    pg.wait_for_timeout(400)
    print('resumed:', pg.evaluate("!paused"), 'activeTab reset:', pg.evaluate("document.querySelector('#pauseOpts .ptab.on').dataset.tab"))
    print('page errors:', errs)
    b.close()
