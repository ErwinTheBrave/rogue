import pathlib, json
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

    # 1) wizard presence: floors 4, 7, 10, 13 (fl%3===1, fl>=4) only
    for fl in [1,2,3,4,5,6,7,8,9,10,13]:
        has = pg.evaluate("f=>{genLevel(f);computeField();return !!wizard;}", fl)
        check('wizard on floor %d' % fl, has == (fl >= 4 and fl % 3 == 1))

    # 2) stock: 3 skills, valid ids, unique, rarity attainable on the floor
    pg.evaluate("floorNum=7;genLevel(7);computeField();"); pg.wait_for_timeout(100)
    stock = pg.evaluate("wizard.stock.map(s=>({id:s.id,kind:s.kind,rar:SKPARAMS[s.id]?SKPARAMS[s.id].rar:null,price:s.price}))")
    check('stock has 3 skills', len(stock) == 3 and all(s['kind'] == 'skill' and s['rar'] for s in stock), json.dumps(stock))
    check('no duplicate spells', len({s['id'] for s in stock}) == 3)
    att = pg.evaluate("""(fl)=>wizard.stock.every(s=>{
        const row=RARITIES.find(r=>r[0]===SKPARAMS[s.id].rar);
        return row&&row[2](fl)>0;})""", 7)
    check('all stock spells floor-attainable', att)

    # 3) prices: ±10% around SK_BASE_PRICE[rarity]; sale mechanics mirror the trader's
    st = pg.evaluate("""()=>{
        let n=0,withSale=0,bad=0;
        for(let i=0;i<4000;i++){
            const fl=4+3*Math.floor(rng()*5);
            const stk=rollWizardStock(fl);n++;
            if(stk.length!==3)bad++;
            for(const s of stk){
                const base=SK_BASE_PRICE[SKPARAMS[s.id].rar];
                if(Math.abs(s.price-base)>0.1*base+0.5)bad++;
            }
            const sl=stk.filter(x=>x.sale>0);
            if(sl.length>1)bad++;
            if(sl.length===1){withSale++;
                if(![0.2,0.25,0.3,0.35].includes(sl[0].sale))bad++;
                if(traderPrice(sl[0])!==Math.max(1,Math.round(sl[0].price*(1-sl[0].sale))))bad++;}
        }
        return {n,withSale,bad};}""")
    check('prices ±10% of rarity base, sale ≈30% one item −20…−35%',
          st['bad'] == 0 and abs(st['withSale']/st['n'] - 0.30) < 0.04, json.dumps(st))

    # 4) invulnerability: not an enemy; player actions nearby change nothing
    pg.evaluate("floorNum=7;genLevel(7);computeField();")
    check('wizard not in enemies', pg.evaluate("wizard===null||!enemies.includes(wizard)"))
    inv_ok = pg.evaluate("""()=>{
        const w=wizard, snap=JSON.stringify({x:w.x,z:w.z,stock:w.stock.length});
        player.x=w.x+0.5; player.z=w.z;
        for(let i=0;i<30;i++){ if(typeof step==='function')step(1/60); }
        return JSON.stringify({x:wizard.x,z:wizard.z,stock:wizard.stock.length})===snap;
    }""")
    check('wizard unaffected by player actions', inv_ok)

    # 5) solid NPC: blocks player movement
    solid = pg.evaluate("""()=>{
        const px=player.x,pz=player.z;
        enemies.length=0;
        player.x=wizard.x; player.z=wizard.z;
        if(typeof updatePlayer==='function')updatePlayer(1/60);
        const d=Math.hypot(player.x-wizard.x,player.z-wizard.z);
        player.x=px;player.z=pz; return d;
    }""")
    check('wizard blocks player movement', solid > 0.05, 'dist %.2f' % solid)

    # 6) interact: E opens the shop with SPELLS prompt; buying learns / levels up
    pg.evaluate("player.x=wizard.x+1.0;player.z=wizard.z;tradeOpen=false;paused=false;")
    pg.wait_for_timeout(300)
    near = pg.evaluate("wizardNear!==null && chestPrompt.textContent.includes('SPELLS')")
    check('PRESS E - SPELLS prompt near wizard', near, pg.evaluate("chestPrompt.textContent"))
    pg.keyboard.press('e'); pg.wait_for_timeout(400)
    check('E opens the shop', pg.evaluate("tradeOpen===true"))
    learn = pg.evaluate("""()=>{
        player.gold=100000; player.skillOrder=[]; player.skillLv={};
        wizard.stock[0].sold=false;
        const sid=wizard.stock[0].id, tp=traderPrice(wizard.stock[0]), g0=player.gold;
        buyTraderItem(0);
        return {learned:player.skillOrder.includes(sid), lv:player.skillLv[sid],
                spent:g0-player.gold, tp:tp, trades:runStats.trades};
    }""")
    check('buy learns new spell at listed price',
          learn['learned'] and learn['lv'] == 1 and learn['spent'] == learn['tp'], json.dumps(learn))
    lvl = pg.evaluate("""()=>{
        const sid=wizard.stock[0].id, before=player.skillLv[sid];
        wizard.stock[0].sold=false; player.gold=100000;
        buyTraderItem(0);
        return {up:player.skillLv[sid]===before+1};
    }""")
    check('buying a known spell levels it up', lvl['up'])

    check('no JS errors', not errs, '; '.join(errs[:3]))
    b.close()

npass = sum(1 for _, ok, _ in results if ok)
for name, ok, info in results:
    print(('PASS ' if ok else 'FAIL ') + name + ('  | ' + info if info and not ok else ''))
print()
print('%d/%d passed' % (npass, len(results)))
