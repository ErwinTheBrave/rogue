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
      return out;
    }""")
    results.update(res)
    results['pageerrors'] = errs[:5]
    b.close()

print(json.dumps(results, indent=1))
ok = (results['baseLuck']==0 and results['afterReset']==0 and results['inPlayerLiteral']
      and results['luckEqualsFloorShift']
      and results['legNoLuck']==0 and results['legWithLuck']>0
      and results['cardShown'] and results['cardVal'] and results['cardHiddenAtZero']
      and results['hudShown'] and results['hudVal'] and results['hudHiddenAtZero']
      and not results['pageerrors'])
print('PASS' if ok else 'FAIL')
