# headless test for the player stat "armor piercing" (player.armorPiercing, flat int deducted from enemy armor)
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
      // helper: hit a fake armoured dummy (golem, armor 15) with dmg 100 and return the hp lost
      const hit=(pierce)=>{ const e={type:'golem',hp:1e9,x:0,z:0,h:1.6,state:'chase',kx:0,kz:0,flash:0};
        player.armorPiercing=pierce; damageEnemy(e,100,false,0,0); return 1e9-e.hp; };

      // --- stat exists with starting value 0 ---
      out.basePierce = player.armorPiercing;               // 0
      out.inPlayerLiteral = 'armorPiercing' in player;
      // --- reset restores 0 ---
      player.armorPiercing = 5; resetPlayerStats();
      out.afterReset = player.armorPiercing;               // 0

      // --- baseline: golem armor 15 -> 100 * 0.95^15 = 46 ---
      out.noPierce = hit(0);                               // 46
      out.noPierceOk = out.noPierce===46;
      // --- piercing 5: armor 15-5=10 -> 100 * 0.95^10 = 60 ---
      out.flat5 = hit(5);                                  // 60
      out.flat5Ok = out.flat5===60;
      // --- piercing 15: armor fully removed -> 100 ---
      out.full = hit(15);
      out.fullOk = out.full===100;
      // --- piercing 20 overkills the armor: floor 0 -> still 100 ---
      out.over = hit(20);
      out.overOk = out.over===100;
      // --- negative piercing clamps at 0 -> still 46 ---
      out.neg = hit(-3);
      out.negOk = out.neg===46;
      player.armorPiercing=0; resetPlayerStats();

      // --- pause card shows ARMOR PIERCING row only while > 0 ---
      player.armorPiercing=5; renderPlayerCard();
      out.cardShown = document.getElementById('pcWrap').textContent.includes('ARMOR PIERCING');
      out.cardPts = document.getElementById('pcWrap').textContent.includes('5 pts');
      player.armorPiercing=0; renderPlayerCard();
      out.cardHiddenAtZero = !document.getElementById('pcWrap').textContent.includes('ARMOR PIERCING');

      // --- HUD bottom-left line appears only while > 0 ---
      lastStatsKey=null; player.armorPiercing=7; updateStats();
      out.hudShown = document.getElementById('stLine1').textContent.includes('ARMOR PIERCING');
      out.hudPts = document.getElementById('stLine1').textContent.includes('ARMOR PIERCING 7');
      lastStatsKey=null; player.armorPiercing=0; updateStats();
      out.hudHiddenAtZero = !document.getElementById('stLine1').textContent.includes('ARMOR PIERCING');
      return out;
    }""")
    results.update(res)
    results['pageerrors'] = errs[:5]
    b.close()

print(json.dumps(results, indent=1))
ok = (results['basePierce']==0 and results['afterReset']==0 and results['inPlayerLiteral']
      and results['noPierceOk'] and results['flat5Ok'] and results['fullOk']
      and results['overOk'] and results['negOk']
      and results['cardShown'] and results['cardPts'] and results['cardHiddenAtZero']
      and results['hudShown'] and results['hudPts'] and results['hudHiddenAtZero']
      and not results['pageerrors'])
print('PASS' if ok else 'FAIL')
