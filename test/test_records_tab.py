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
    gv = pg.evaluate("GAME_VERSION")
    assert recs and recs[0].get('v')==gv, 'record must store the game version'
    print('record version:', recs[0]['v'], '== GAME_VERSION', gv)
    # snapshot of player state at death
    snap = recs[0].get('snap') or {}
    print('snap keys:', sorted(snap.keys()))
    assert snap.get('maxhp',0) > 0 and snap.get('equip',{}).get('rhand') == 'oldsword', 'snap must capture stats + equipment'
    assert any(sk[0]=='magicbolt' for sk in snap.get('skills',[])), 'snap must capture starting skill'
    print('snap maxhp:', snap.get('maxhp'), '| equip rhand:', snap.get('equip',{}).get('rhand'), '| skills:', snap.get('skills'))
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
    heads = pg.evaluate("[...document.querySelectorAll('.rec-detail .sw-name')].map(x=>x.textContent).filter(t=>/AT DEATH|EQUIPMENT|SKILLS|POWER-UPS/.test(t))")
    print('snapshot sections:', heads)
    for h in ('FINAL STATS AT DEATH','EQUIPMENT','SKILLS','POWER-UPS'):
        assert h in heads, 'detail must show '+h+' section'
    print('equip row:', pg.evaluate("[...document.querySelectorAll('.rec-detail .sw-row')].map(x=>x.innerText.replace(/\\n/g,':')).filter(t=>t.startsWith('WEAPON')||t.startsWith('SKILL')||/LV /.test(t)).join(' || ')"))
    pg.screenshot(path='test/records_detail.png')
    # 4) rows area scrolls internally (gold scrollbar), BACK is visible WITHOUT any scrolling
    print('panel scroll mode (must be hidden):', pg.evaluate("getComputedStyle(document.getElementById('titleRecords')).overflowY"))
    print('rows area scrollable:', pg.evaluate("(()=>{const r=document.querySelector('.rec-rows');return r.scrollHeight>r.clientHeight;})()"))
    print('back visible w/o scroll:', pg.evaluate("(()=>{const b=document.getElementById('recBack').getBoundingClientRect();return b.top>=0&&b.bottom<=innerHeight&&b.height>0;})()"))
    assert pg.evaluate("getComputedStyle(document.getElementById('titleRecords')).overflowY") == 'hidden'
    assert pg.evaluate("(()=>{const b=document.getElementById('recBack').getBoundingClientRect();return b.top>=0&&b.bottom<=innerHeight&&b.height>0;})()"), 'BACK must stay visible without scrolling'
    r = pg.evaluate("document.getElementById('recBack').getBoundingClientRect().toJSON()")
    pg.mouse.click(r['x']+r['width']/2, r['y']+r['height']/2); pg.wait_for_timeout(300)
    print('back to cards:', pg.evaluate("document.querySelectorAll('.rec-card').length"), 'detail gone:', pg.evaluate("!document.querySelector('.rec-detail')"))
    print('panel scroll mode after BACK (must be auto):', pg.evaluate("getComputedStyle(document.getElementById('titleRecords')).overflowY"))
    # 5) empty state
    pg.evaluate("localStorage.removeItem('rogueRecords');records=[];renderRecords()"); pg.wait_for_timeout(200)
    print('empty state:', pg.evaluate("document.querySelector('.rec-empty').textContent"))
    # legacy record without snapshot -> detail renders without the snapshot sections
    pg.evaluate("records=[{t:Date.now(),v:'0.4',floor:1,lvl:1,kills:0,time:0,gold:0}];renderRecords();document.querySelector('.rec-card').click()"); pg.wait_for_timeout(200)
    print('legacy detail has snapshot sections (must be empty):', pg.evaluate("[...document.querySelectorAll('.rec-detail .sw-name')].map(x=>x.textContent).filter(t=>/AT DEATH|POWER-UPS/.test(t))"))
    assert pg.evaluate("!document.querySelector('.rec-detail .sw-name')") is False  # rows still render
    pg.evaluate("document.getElementById('recBack').click()"); pg.wait_for_timeout(200)
    # legacy record without cause/version -> THE DUNGEON fallback + LEGACY tag
    pg.evaluate("records=[{t:Date.now(),floor:1,lvl:1,kills:0,time:1,gold:0}];renderRecords()"); pg.wait_for_timeout(200)
    print('legacy card cause:', pg.evaluate("document.querySelector('.rec-card .rec-cause').textContent"))
    print('legacy card date (must end LEGACY):', pg.evaluate("document.querySelector('.rec-card .rec-date').textContent"))
    assert pg.evaluate("document.querySelector('.rec-card .rec-date').textContent").endswith('LEGACY')
    # record from an older version -> 'v0.4' tag, no tag for current version
    pg.evaluate("records=[{t:Date.now(),v:'0.4',floor:2,lvl:2,kills:1,time:9,gold:5,cause:'imp'},{t:Date.now(),v:GAME_VERSION,floor:3,lvl:3,kills:2,time:9,gold:5,cause:'imp'}];renderRecords()"); pg.wait_for_timeout(200)
    print('old-version card date:', pg.evaluate("document.querySelectorAll('.rec-card .rec-date')[0].textContent"))
    print('current-version card date (must have no tag):', pg.evaluate("document.querySelectorAll('.rec-card .rec-date')[1].textContent"))
    assert 'v0.4' in pg.evaluate("document.querySelectorAll('.rec-card .rec-date')[0].textContent")
    assert 'v0.4' not in pg.evaluate("document.querySelectorAll('.rec-card .rec-date')[1].textContent")
    # 6) CONTROLS tab still works, settings still works
    pg.evaluate("document.getElementById('titleTabControls').click()"); pg.wait_for_timeout(200)
    print('controls shown:', pg.evaluate("!document.getElementById('titleCtrls').classList.contains('hidden')"), 'records hidden:', pg.evaluate("document.getElementById('titleRecords').classList.contains('hidden')"))
    pg.evaluate("document.getElementById('titleSettingsBtn').click()"); pg.wait_for_timeout(200)
    print('settings shown:', pg.evaluate("!document.getElementById('settingsPanel').classList.contains('hidden')"), 'records hidden:', pg.evaluate("document.getElementById('titleRecords').classList.contains('hidden')"))
    print('page errors:', errs)
    b.close()
