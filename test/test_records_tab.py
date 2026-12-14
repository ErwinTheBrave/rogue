import pathlib
from playwright.sync_api import sync_playwright
url = (pathlib.Path(__file__).parent.parent / 'rogue.html').as_uri()
errs=[]
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width':1280,'height':720})
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url); pg.wait_for_timeout(1200)
    # 1) real death path records the run
    pg.evaluate("startGame()"); pg.wait_for_timeout(600)
    # die to a real enemy source (golem) so the record captures a cause of death
    pg.evaluate("kills=7;floorNum=3;runTime=95;player.gold=42;player.level=4;player.xp=33;player.revive=false;player.hp=1;spawnEnemy('golem',player.x+1,player.z,1,1);damagePlayer(99999,enemies[enemies.length-1])")
    pg.wait_for_timeout(800)
    print('mode:', pg.evaluate("mode"), '| deathCause:', pg.evaluate("deathCause"))
    print('death screen text:', pg.evaluate("document.getElementById('deathStats').innerText.replace(/\\n/g,' | ')"))
    recs = pg.evaluate("JSON.parse(localStorage.getItem('rogueRecords')||'[]')")
    print('records saved:', len(recs), recs[0] if recs else None)
    # back to title via a REAL click on the death overlay (must NOT restart the run)
    pg.wait_for_selector('#deathOv:not(.hidden)', timeout=3000)
    pg.click('#deathOv'); pg.wait_for_timeout(300)
    print('mode after death click (must be title):', pg.evaluate("mode"))
    print('title shown:', pg.evaluate("!document.getElementById('title').classList.contains('hidden')"),
          '| death hidden:', pg.evaluate("document.getElementById('deathOv').classList.contains('hidden')"),
          '| run NOT restarted (floor still 3):', pg.evaluate("floorNum===3"))
    # 2) RECORDS tab shows cards with main info
    r = pg.evaluate("document.getElementById('titleRecordsBtn').getBoundingClientRect().toJSON()")
    pg.mouse.click(r['x']+r['width']/2, r['y']+r['height']/2); pg.wait_for_timeout(300)
    print('mode after tab click (must stay title):', pg.evaluate("mode"))
    print('tab on:', pg.evaluate("document.querySelector('#titleOpts .ptab.on').id"))
    print('cards:', pg.evaluate("document.querySelectorAll('.rec-card').length"))
    print('card text:', pg.evaluate("document.querySelector('.rec-card').innerText.replace(/\\n/g,' | ')"))
    print('card cause:', pg.evaluate("document.querySelector('.rec-card .rec-cause').textContent"))
    pg.screenshot(path='test/records_cards.png')
    # 3) click card -> detail view
    r = pg.evaluate("document.querySelector('.rec-card').getBoundingClientRect().toJSON()")
    pg.mouse.click(r['x']+r['width']/2, r['y']+r['height']/2); pg.wait_for_timeout(300)
    print('detail title:', pg.evaluate("document.querySelector('.rec-detail .sw-title').textContent"))
    rows = pg.evaluate("[...document.querySelectorAll('.rec-detail .sw-row')].map(x=>x.innerText.replace(/\\n/g,':'))")
    assert any('SLAIN BY:A GOLEM' in x for x in rows), 'detail must show SLAIN BY A GOLEM'
    print('detail rows:')
    for x in rows: print('  ', x)
    print('mode after card click (must stay title):', pg.evaluate("mode"))
    pg.screenshot(path='test/records_detail.png')
    # 4) BACK returns to card list (scroll the panel first — detail can be taller than the visible area)
    pg.evaluate("document.getElementById('recBack').scrollIntoView({block:'center'})"); pg.wait_for_timeout(200)
    r = pg.evaluate("document.getElementById('recBack').getBoundingClientRect().toJSON()")
    pg.mouse.click(r['x']+r['width']/2, r['y']+r['height']/2); pg.wait_for_timeout(300)
    print('back to cards:', pg.evaluate("document.querySelectorAll('.rec-card').length"), 'detail gone:', pg.evaluate("!document.querySelector('.rec-detail')"))
    # 5) empty state
    pg.evaluate("localStorage.removeItem('rogueRecords');records=[];renderRecords()"); pg.wait_for_timeout(200)
    print('empty state:', pg.evaluate("document.querySelector('.rec-empty').textContent"))
    # legacy record without cause -> THE DUNGEON fallback
    pg.evaluate("records=[{t:Date.now(),floor:1,lvl:1,kills:0,time:1,gold:0}];renderRecords()"); pg.wait_for_timeout(200)
    print('legacy card cause:', pg.evaluate("document.querySelector('.rec-card .rec-cause').textContent"))
    # 6) CONTROLS tab still works, settings still works
    pg.evaluate("document.getElementById('titleTabControls').click()"); pg.wait_for_timeout(200)
    print('controls shown:', pg.evaluate("!document.getElementById('titleCtrls').classList.contains('hidden')"), 'records hidden:', pg.evaluate("document.getElementById('titleRecords').classList.contains('hidden')"))
    pg.evaluate("document.getElementById('titleSettingsBtn').click()"); pg.wait_for_timeout(200)
    print('settings shown:', pg.evaluate("!document.getElementById('settingsPanel').classList.contains('hidden')"), 'records hidden:', pg.evaluate("document.getElementById('titleRecords').classList.contains('hidden')"))
    print('page errors:', errs)
    b.close()
