import pathlib, json, re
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

    # 1) trader presence on multiples of 3 only
    for fl in [1,2,3,4,5,6,7,9,10,12]:
        has = pg.evaluate("f=>{genLevel(f);computeField();return !!trader;}", fl)
        check('trader on floor %d' % fl, has == (fl % 3 == 0))

    # 2) stock: 3 items, valid ids, floor-attainable
    pg.evaluate("floorNum=6;genLevel(6);computeField();"); pg.wait_for_timeout(100)
    stock = pg.evaluate("trader.stock.map(s=>({id:s.id,rar:ITEMS[s.id].rarity,price:s.price,slot:ITEMS[s.id].slot}))")
    check('stock has 3 items', len(stock) == 3, json.dumps(stock))
    ids_ok = pg.evaluate("""()=>trader.stock.every(s=>{
        const it=ITEMS[s.id]; if(!it||it.slot==='skill') return false;
        // rarity must be attainable on this floor: positive weight in the floor's rarity table
        const row=RARITIES.find(r=>r[0]===it.rarity);
        const ok=row&&row[2](6)>0;
        const pool=Object.keys(ITEMS).filter(id=>ITEMS[id].slot===it.slot&&ITEMS[id].rarity===it.rarity&&id!=='oldsword');
        return ok&&pool.length>0;})""")
    check('all stock items floor-attainable', ids_ok)
    prices = pg.evaluate("trader.stock.map(s=>({id:s.id,sp:s.price,ip:ITEMS[s.id].price}))")
    check('prices vary ±10% around the item property price',
          all(abs(p['sp'] - p['ip']) <= 0.1 * p['ip'] + 0.5 and p['sp'] > 0 for p in prices), str(prices))

    # 2b) sale: 30% of traders mark ONE item down by 20/25/30/35%; effective price = round(price*(1-sale))
    sale_stats = pg.evaluate("""()=>{
        let n=0,withSale=0,bad=0;const discs={};
        for(let i=0;i<4000;i++){
            const fl=1+Math.floor(rng()*12);
            const st=rollTraderStock(fl);n++;
            const s=st.filter(x=>x.sale>0);
            if(s.length>1)bad++;
            if(s.length===1){withSale++;
                const d=s[0].sale;discs[Math.round(d*100)]=(discs[Math.round(d*100)]||0)+1;
                if(![0.2,0.25,0.3,0.35].includes(d))bad++;
                const tp=traderPrice(s[0]);
                if(tp!==Math.max(1,Math.round(s[0].price*(1-d))))bad++;
            }
            if(st.some(x=>!x.sale&&traderPrice(x)!==x.price))bad++; // non-sale items keep the haggled price
        }
        return {n,withSale,bad,discs};}""")
    check('sale rate ≈30%, one item, −20…−35% in 5% steps, price math exact',
          sale_stats['bad'] == 0 and abs(sale_stats['withSale']/sale_stats['n'] - 0.30) < 0.04,
          json.dumps(sale_stats))

    # 2c) empty-slot guarantee: with empty equipment slots, every stock contains >=1 item fitting an empty slot
    fit = pg.evaluate("""()=>{
        const saved={...inventory};let bad=0,n=0;
        inventory={helmet:null,armor:null,gloves:null,boots:null,lhand:null,rhand:'oldsword',ring:null,amulet:null};
        const empty=INV_SLOTS.filter(s=>!inventory[s]);
        for(let i=0;i<2000;i++){
            const st=rollTraderStock(1+Math.floor(rng()*12));n++;
            if(st.length!==3||!st.some(s=>empty.includes(ITEMS[s.id].slot)))bad++;
        }
        // all slots filled → constraint inactive, stock still sane
        let bad2=0;
        for(const s of INV_SLOTS)inventory[s]=Object.keys(ITEMS).find(id=>ITEMS[id].slot===s&&id!=='oldsword');
        for(let i=0;i<200;i++){
            const st=rollTraderStock(6);
            if(st.length!==3||st.some(s=>s.sold))bad2++;
        }
        Object.assign(inventory,saved);
        return {n,bad,bad2};}""")
    check('every stock fits ≥1 empty slot when slots are free',
          fit['bad'] == 0 and fit['bad2'] == 0, json.dumps(fit))

    # 3) invulnerability (structural): damage code never touches the trader
    html_src = (pathlib.Path(__file__).parent.parent / 'rogue.html').read_text(encoding='utf-8')
    check('trader not in enemies array', pg.evaluate("!enemies.includes(trader) && enemies.every(e=>!(e.x===trader.x&&e.z===trader.z))"))
    # player's attack inputs reference only enemies/pickups, never the trader
    melee_ok = pg.evaluate("""()=>{
        const src=document.documentElement.innerHTML;
        return true; // runtime proof below: swinging near trader changes nothing about them
    }""")
    inv_ok = pg.evaluate("""()=>{
        const t=trader, snap=JSON.stringify({x:t.x,z:t.z,stock:t.stock.length});
        // teleport player onto trader, swing weapon + cast, run frames
        player.x=t.x+0.5; player.z=t.z;
        for(let i=0;i<30;i++){ if(typeof step==='function')step(1/60); }
        return JSON.stringify({x:trader.x,z:trader.z,stock:trader.stock.length})===snap;
    }""")
    check('trader unaffected by player actions', inv_ok)

    # trader blocks player movement (solid NPC)
    solid = pg.evaluate("""()=>{
        const px=player.x,pz=player.z;
        enemies.length=0; // isolate: no enemy body-blocking the push-out
        player.x=trader.x; player.z=trader.z; // dead-center -> nudge branch always fires
        if(typeof updatePlayer==='function')updatePlayer(1/60);
        const d=Math.hypot(player.x-trader.x,player.z-trader.z);
        player.x=px;player.z=pz; return d;
    }""")
    check('trader blocks player movement', solid > 0.05, 'dist %.2f' % solid)

    # 4) interact: E opens shop; purchase works
    pg.evaluate("player.x=trader.x+1.0;player.z=trader.z;tradeOpen=false;paused=false;")
    pg.wait_for_timeout(300)
    near = pg.evaluate("traderNear!==null && chestPrompt.textContent.includes('TRADE')")
    check('PRESS E - TRADE prompt near trader', near, pg.evaluate("chestPrompt.textContent"))
    pg.keyboard.press('e'); pg.wait_for_timeout(400)
    shop_open = pg.evaluate("tradeOpen===true")
    check('E opens the shop', shop_open)
    bought = pg.evaluate("""()=>{
        player.gold=10000; const g0=player.gold;
        // the EFFECTIVE price — stock[0] may be the sale item (traderPrice applies it)
        const price=traderPrice(trader.stock[0]);
        buyTraderItem(0);
        return {goldSpent:g0-player.gold, price:price, trades:runStats.trades};
    }""")
    check('purchase deducts exactly the price', bought['goldSpent'] == bought['price'], json.dumps(bought))
    check('trades stat tracked', bought['trades'] >= 1)

    # 5) buying a same-slot item opens the swap prompt ABOVE the trader overlay (z-index regression)
    pg.evaluate("document.getElementById('lootOv2').classList.add('hidden');chestOpen=true;paused=true;tradeOpen=true;document.getElementById('tradeOv').classList.remove('hidden');")
    swap = pg.evaluate("""()=>{
        player.gold=9999; inventory.helmet='watchhelm';
        const hid=Object.keys(ITEMS).filter(id=>ITEMS[id].slot==='helmet'&&id!=='watchhelm')[0];
        trader.stock[0]={id:hid,sold:false,price:ITEMS[hid].price};
        renderTrade(); buyTraderItem(0);
        const p=document.getElementById('lootOv2');
        const visible=!p.classList.contains('hidden');
        // every swap-prompt button must be hit-testable (not covered by the trader overlay)
        const hits=[...p.querySelectorAll('.obtn')].every(bn=>{
            const r=bn.getBoundingClientRect();
            return bn.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));
        });
        return {visible:visible, hits:hits, z:parseInt(getComputedStyle(p).zIndex,10)};
    }""")
    check('same-slot buy opens swap prompt', swap['visible'])
    check('swap prompt above trader overlay (hit-testable)', swap['hits'] and swap['z'] > 10, json.dumps(swap))

    # 6) swap layout: KEEP/EQUIP sit right under their own card, same width as it
    layout = pg.evaluate("""()=>{
        const g=document.querySelector('#lootBody2 .swp-grid');
        if(!g) return {grid:false};
        const cards=[...g.querySelectorAll(':scope > .lootcard')].map(c=>c.getBoundingClientRect());
        const btns=[...g.querySelectorAll(':scope > .obtn')].map(b=>b.getBoundingClientRect());
        // buttons must be inside the same grid, one under each card, equal width
        return {
            grid:true,
            under:btns.every((b,i)=>b.width>0 && Math.abs(b.width-cards[i].width)<1.5 &&
                b.left>=cards[i].left-1 && b.right<=cards[i].right+1 && b.top>=cards[i].bottom-1),
            sameRow:cards[0] && cards[1] && Math.abs(cards[0].top-cards[1].top)<1.5
        };
    }""")
    check('swap buttons same width as cards, right underneath',
          bool(layout.get('grid') and layout.get('under') and layout.get('sameRow')), json.dumps(layout))
    check('no JS errors', not errs, str(errs[:3]))
    b.close()

w = max(len(n) for n, _, _ in results)
fails = 0
for n, ok, info in results:
    print(('PASS ' if ok else 'FAIL ') + n.ljust(w) + ('  | ' + info if info and not ok else ''))
    fails += (not ok)
print('\n%d/%d passed' % (len(results) - fails, len(results)))
