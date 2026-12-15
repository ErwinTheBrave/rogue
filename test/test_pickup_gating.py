import pathlib
from playwright.sync_api import sync_playwright
url = (pathlib.Path(__file__).parent.parent / 'rogue.html').as_uri()
results = []
def check(name, cond, info=''):
    results.append((name, bool(cond), info))

with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width':960,'height':600})
    errs=[]
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url); pg.wait_for_timeout(1000)
    pg.evaluate("startGame&&startGame()"); pg.wait_for_timeout(400)

    setup = """()=>{
        // place player next to a potion + gem + gold, all pools full
        player.hp=player.maxhp; player.mana=player.maxmana;
        pickups.length=0;
        pickups.push({kind:'potion',x:player.x+0.3,z:player.z,ph:0});
        pickups.push({kind:'gem',x:player.x-0.3,z:player.z,ph:0});
        pickups.push({kind:'gold',amt:7,x:player.x,z:player.z+0.3,ph:0});
        runStats.potions=0; runStats.crystals=0; runStats.gold=0;
    }"""

    # 1) full pools: potion + gem stay, gold taken
    pg.evaluate(setup)
    pg.evaluate("updatePickups&&updatePickups(0.016)") if pg.evaluate("typeof updatePickups==='function'") else None
    # updatePickups may not exist standalone; drive the frame instead
    if not pg.evaluate("typeof updatePickups==='function'"):
        pg.evaluate("()=>{ const f=[...Object.keys(window)].filter(k=>false); }")
    # find the real update fn by running one frame
    pg.evaluate("(()=>{ if(typeof lastT!=='undefined'){} })()")
    pg.wait_for_timeout(120)
    st = pg.evaluate("({n:pickups.length, k:pickups.map(p=>p.kind), hp:player.hp, mh:player.maxhp, mp:player.mana, pot:runStats.potions, cry:runStats.crystals, gold:runStats.gold})")
    check('full HP+mana: potion & gem remain, gold taken',
          st['n']==2 and set(st['k'])=={'potion','gem'} and st['pot']==0 and st['cry']==0 and st['gold']==7, str(st))

    # 2) damaged + drained: now everything collects
    pg.evaluate("player.hp=10; player.mana=5;")
    pg.wait_for_timeout(150)
    st2 = pg.evaluate("({n:pickups.length, hp:player.hp, mp:player.mana, pot:runStats.potions, cry:runStats.crystals, gold:runStats.gold})")
    check('damaged+drained: potion (+35) & gem (+20) collected, no overflow',
          st2['n']==0 and st2['hp']==45 and 25<=st2['mp']<25.5 and st2['pot']==1 and st2['cry']==1, str(st2))  # mp has passive regen slack

    # 3) over-max safety: partial pools clamp correctly
    pg.evaluate("player.hp=player.maxhp-10; player.mana=player.maxmana-5;")
    pg.evaluate("pickups.push({kind:'potion',x:player.x+0.2,z:player.z,ph:0}); pickups.push({kind:'gem',x:player.x-0.2,z:player.z,ph:0});")
    pg.wait_for_timeout(150)
    st3 = pg.evaluate("({hp:player.hp, mh:player.maxhp, mp:player.mana, mm:player.maxmana})")
    check('partial pools clamp to max, no overflow', st3['hp']==st3['mh'] and st3['mp']==st3['mm'], str(st3))

    # 4) magnet: only pickups that CAN be taken drift in; others hold position
    pg.evaluate("player.hp=player.maxhp; player.mana=player.maxmana;")
    pg.evaluate("""()=>{
        pickups.length=0;
        pickups.push({kind:'potion',x:player.x+1.5,z:player.z,ph:0});        // in range, NOT takeable (hp full)
        pickups.push({kind:'gem',x:player.x+1.5,z:player.z,ph:0});           // in range, NOT takeable (mana full)
        pickups.push({kind:'gem',x:player.x+3.5,z:player.z,ph:0});           // in range of player but out of magnet
        pickups.push({kind:'gold',amt:1,x:player.x+3.0,z:player.z,ph:0});    // always takeable but out of magnet
    }""")
    m0 = pg.evaluate("pickups.map(p=>+(p.x-player.x).toFixed(3))")
    pg.wait_for_timeout(200)
    m1 = pg.evaluate("pickups.map(p=>+(p.x-player.x).toFixed(3))")
    check('magnet: full HP/mana pickups stay put, out-of-range pickups stay put',
          all(abs(a-b)<0.05 for a,b in zip(m0,m1)) and len(m1)==4, str((m0,m1)))
    base = pg.evaluate("({pot:runStats.potions, cry:runStats.crystals})")
    pg.evaluate("player.hp=10; player.mana=5;")
    pg.wait_for_timeout(600)
    m2 = pg.evaluate("({d:pickups.map(p=>+(p.x-player.x).toFixed(3)), n:pickups.length, pot:runStats.potions, cry:runStats.crystals})")
    check('magnet: damaged+drained pulls in-range potion & gem, out-of-range gold stays until reached',
          m2['n']==2 and m2['pot']-base['pot']==1 and m2['cry']-base['cry']==1 and abs(m2['d'][0]-3.5)<0.05 and abs(m2['d'][1]-3.0)<0.05, str(m2))

    check('zero page errors', not errs, str(errs[:3]))

    fails=[r for r in results if not r[1]]
    for n,ok,info in results:
        print(('PASS' if ok else 'FAIL'), n, info if not ok or info else '')
    print('---', len(results)-len(fails), '/', len(results), 'passed')
    b.close()
    raise SystemExit(1 if fails else 0)
