# headless test for the player stat "luck" (player.luck, flat int added to the floor for rarity rolls)
import pathlib, json
from playwright.sync_api import sync_playwright

url = (pathlib.Path(__file__).parent.parent / 'rogue.html').as_uri()
results = {}

with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width':1280,'height':720})
    errs=[]
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url)
    pg.wait_for_timeout(1200)
    pg.evaluate("startGame&&startGame()")
    pg.wait_for_timeout(600)

    res = pg.evaluate("""() => {
      const out={};
      // --- stat exists with starting value 0 ---
      out.baseLuck = player.luck;
      out.inPlayerLiteral = 'luck' in player;
      // --- reset restores 0 ---
      player.luck = 4; resetPlayerStats();
      out.afterReset = player.luck;

      // --- determinism: luck=4 at floor fl === luck=0 at floor fl+4, same seed ---
      // (proves the stat is added to the floor inside rollRarity, gates included)
      let same=true;
      for (const seed of [12345, 777, 4242]) {
        for (let fl=1; fl<=8; fl++) {
          player.luck=4; rng=mulberry32(seed); const a=rollRarity(fl)[0];
          player.luck=0; rng=mulberry32(seed); const c=rollRarity(fl+4)[0];
          if (a!==c) { same=false; out.diffAt={fl,seed,a,c}; }
        }
      }
      out.luckEqualsFloorShift = same;
      player.luck=0;

      // --- tier gates shift: legendary impossible at fl 1 without luck, reachable with luck ---
      const countLeg=(fl,luck,n)=>{ player.luck=luck; let k=0;
        for(let i=0;i<n;i++) if(rollRarity(fl)[0]==='legendary') k++;
        player.luck=0; return k; };
      out.legNoLuck = countLeg(1,0,400);   // weight 0 at fl<5 -> must be exactly 0
      out.legWithLuck = countLeg(1,4,400); // effective fl 5 -> must happen sometimes

      // --- gold: enemy drops scale ×(1+5%/luck pt) ---
      const goldRoll=(luck)=>{ player.luck=luck; player.level=1; player.xp=0; rng=mulberry32(999); // identical state+seed per roll
        pickups.length=0;
        const e={type:'mimic',hp:500,x:0,z:0,h:0.85,state:'chase',kx:0,kz:0,flash:0,xp:500};
        damageEnemy(e,1e9,false,0,0); // armor 10 mitigates ~40% — 1e9 still kills
        const g=pickups.filter(p=>p.kind==='gold');
        player.luck=0; return g.length?g[0].amt:-1; };
      out.goldL0 = goldRoll(0);
      out.goldL4 = goldRoll(4);
      out.goldLuckMul = out.goldL0>0 && out.goldL4===Math.round(out.goldL0*1.2);

      // --- containers: chest gold ×(1+5%/luck pt) ---
      const chestGold=(luck)=>{ player.luck=luck; player.gold=0; rng=mulberry32(555);
        openChest({x:0,z:0,opened:false}); player.luck=0; return player.gold; };
      out.chestG0 = chestGold(0);
      out.chestG4 = chestGold(4);
      out.chestLuckMul = out.chestG0>0 && out.chestG4===Math.round(out.chestG0*1.2);

      // --- containers: crate/urn burst gold ×(1+5%/luck pt) ---
      const crateGold=(luck,seed)=>{ player.luck=luck; rng=mulberry32(seed); pickups.length=0;
        const c={kind:'crate',x:0,z:0}; containers.push(c);
        breakContainer(c); player.luck=0;
        const g=pickups.filter(p=>p.kind==='gold'); return g.length?g[0].amt:-1; };
      let cs=0; for(const s of [777,555,321,111,222,333]){ if(crateGold(0,s)>0){cs=s;break;} }
      out.crateSeed = cs;
      out.crateG0 = crateGold(0,cs);
      out.crateG4 = crateGold(4,cs);
      out.crateLuckMul = out.crateG0>0 && out.crateG4===Math.round(out.crateG0*1.2);

      // --- pause card shows LUCK row only while > 0 ---
      player.luck=5; renderPlayerCard();
      out.cardShown = document.getElementById('pcWrap').textContent.includes('LUCK');
      out.cardVal = document.getElementById('pcWrap').textContent.includes('+5');
      player.luck=0; renderPlayerCard();
      out.cardHiddenAtZero = !document.getElementById('pcWrap').textContent.includes('LUCK');

      // --- HUD bottom-left line appears only while > 0 ---
      lastStatsKey=null; player.luck=7; updateStats();
      out.hudShown = document.getElementById('stLine1').textContent.includes('LUCK');
      out.hudVal = document.getElementById('stLine1').textContent.includes('LUCK +7');
      lastStatsKey=null; player.luck=0; updateStats();
      out.hudHiddenAtZero = !document.getElementById('stLine1').textContent.includes('LUCK');

      // --- gear source: "N luck" item tokens (Brass Loop ring, Lucky Bead amulet) ---
      out.brassDoc = ITEMS.brassloop.luck;            // 1 (doc token parsed by sync)
      out.luckybeadDoc = ITEMS.luckybead.luck;        // 1 (old +5 max mana wiped at load)
      out.luckybeadNoMana = !ITEMS.luckybead.mmax;
      equipItem('brassloop'); recalcEquipment();
      out.gearEq = player.luck;                       // 1
      equipItem('luckybead'); recalcEquipment();
      out.gearBoth = player.luck;                     // 2
      inventory.ring=null; inventory.amulet=null; recalcEquipment();
      out.gearBack = player.luck;                     // 0
      resetPlayerStats(); recalcEquipment(true);
      out.gearReset = player.luck;                    // 0
      out.gearLine = itemStatLines(ITEMS.brassloop).some(s=>s.includes('+1 luck'));
      return out;
    }""")
    results.update(res)
    results['pageerrors'] = errs[:5]
    b.close()

print(json.dumps(results, indent=1))
ok = (results['baseLuck']==0 and results['afterReset']==0 and results['inPlayerLiteral']
      and results['luckEqualsFloorShift']
      and results['legNoLuck']==0 and results['legWithLuck']>0
      and results['goldLuckMul']
      and results['chestLuckMul'] and results['crateLuckMul']
      and results['cardShown'] and results['cardVal'] and results['cardHiddenAtZero']
      and results['hudShown'] and results['hudVal'] and results['hudHiddenAtZero']
      and results['brassDoc']==1 and results['luckybeadDoc']==1 and results['luckybeadNoMana']
      and results['gearEq']==1 and results['gearBoth']==2 and results['gearBack']==0
      and results['gearReset']==0 and results['gearLine']
      and not results['pageerrors'])
print('PASS' if ok else 'FAIL')
