# headless regression test: a new run must reset max HP (and max mana) to baseline.
# Bug: startGame() reset every player stat except maxhp, so level-up HP (+10/lvl),
# the Boiled Leather power (+10) and equipped HP gear leaked into the next run.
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
    pg.evaluate("openDraft=()=>{}");  # level-ups must not roll random power-ups (test determinism)

    # 1) fresh run starts on the baseline pools
    st = pg.evaluate("({mh:player.maxhp,hp:player.hp,mm:player.maxmana,mp:player.mana,lv:player.level})")
    check('fresh run: maxhp/hp/maxmana at baseline', st=={'mh':100,'hp':100,'mm':50,'mp':50,'lv':1}, str(st))

    # 2) the sources that inflate max hp still work mid-run
    pg.evaluate("gainXp(1000)"); pg.wait_for_timeout(150)
    lv = pg.evaluate("player.level")
    st = pg.evaluate("({mh:player.maxhp,lv:player.level})")
    check('level-ups raise maxhp by +10 each', st['mh']==100+(lv-1)*10, str(st))

    # 3) the +max HP power-up applies
    pg.evaluate("(()=>{const p=POWERUPS.find(q=>q.id==='hide'); p.f();})()")
    mhPower = pg.evaluate("player.maxhp")
    check('power-up hide (+10 max HP) applies', mhPower==100+(lv-1)*10+10, str(mhPower))

    # 4) equipped HP gear applies (delta-based) and heals the gained amount
    item = pg.evaluate("()=>{const e=Object.entries(ITEMS).find(([k,v])=>v.hp>0&&!v.dmg); return e?{id:e[0],slot:e[1].slot,hp:e[1].hp}:null;}")
    pg.evaluate("player.hp=1;")
    pg.evaluate("()=>{inventory.%s='%s'; recalcEquipment();}" % (item['slot'], item['id']))
    st = pg.evaluate("({mh:player.maxhp,hp:player.hp,eq:eqTot.hp})")
    check('HP gear raises maxhp and heals the gained amount',
          st['mh']==mhPower+item['hp'] and st['hp']==1+item['hp'] and st['eq']==item['hp'], str((st,item)))

    # 5) THE REGRESSION: a new run wipes the leaked max hp (and max mana)
    pg.evaluate("player.__probe='stale'; player.berserk=true; player.gold=999;")
    pg.evaluate("startGame()"); pg.wait_for_timeout(400)
    st = pg.evaluate("({mh:player.maxhp,hp:player.hp,mm:player.maxmana,mp:player.mana,lv:player.level,eq:eqTot.hp,owned:Object.keys(owned).length})")
    check('new run after a big run: maxhp back to 100, hp full, level 1, gear/powers cleared',
          st=={'mh':100,'hp':100,'mm':50,'mp':50,'lv':1,'eq':0,'owned':0}, str(st))
    st = pg.evaluate("({probe:player.__probe===undefined,berserk:player.berserk,gold:player.gold,sk:player.skillOrder.join()+','+Object.keys(player.skillLv).length})")
    check('new run is a FRESH object: no stale fields, flags/skills/gold at baseline',
          st=={'probe':True,'berserk':False,'gold':0,'sk':'magicbolt,0'}, str(st))

    # 6) restarting twice in a row stays clean
    pg.evaluate("startGame()"); pg.wait_for_timeout(300)
    st = pg.evaluate("({mh:player.maxhp,hp:player.hp})")
    check('second restart still baseline', st=={'mh':100,'hp':100}, str(st))

    # 7) gear on the fresh run applies on top of 100 (and stowing returns to 100)
    pg.evaluate("()=>{player.hp=1; inventory['%s']='%s'; recalcEquipment();}" % (item['slot'], item['id']))
    mh = pg.evaluate("player.maxhp")
    pg.evaluate("()=>{inventory['%s']=null; recalcEquipment();}" % item['slot'])
    st = pg.evaluate("({mh:player.maxhp,eq:eqTot.hp})")
    check('fresh run + HP gear = 100 + item hp, stowing returns to 100',
          mh==100+item['hp'] and st=={'mh':100,'eq':0}, str((mh,st)))

    # 8) a level-up after a reset counts from the fresh baseline
    pg.evaluate("gainXp(1000)"); pg.wait_for_timeout(150)
    st = pg.evaluate("({mh:player.maxhp,lv:player.level})")
    check('level-up after reset counts from 100', st['mh']==100+(st['lv']-1)*10, str(st))

    check('zero page errors', not errs, str(errs[:3]))

    fails=[r for r in results if not r[1]]
    for n,ok,info in results:
        print(('PASS' if ok else 'FAIL'), n, info if not ok or info else '')
    print('---', len(results)-len(fails), '/', len(results), 'passed')
    b.close()
    raise SystemExit(1 if fails else 0)
