# headless test for the player stat "magic power" (player.magicPower) — magic skills scale
# ONLY with it; player.dmgMul is a weapon stat and must not touch them (physical skills do)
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
      // --- stat exists with proper baseline ---
      out.baseMul = player.magicPower;                       // 1
      out.inPlayerLiteral = 'magicPower' in player;
      player.magicPower = 1.4; resetPlayerStats();
      out.afterReset = player.magicPower;                    // 1

      // --- skPow gating: magic skills scale, weapon skills exempt ---
      player.magicPower = 1.5;
      out.powMagicBolt = skPow('magicbolt');                 // 1.5
      out.powMend = skPow('mend');                           // 1.5
      out.powSoul = skPow('soulharvest');                    // 1.5
      out.powWhirl = skPow('whirl');                         // 1
      out.powOmni = skPow('omnislash');                      // 1
      out.powEveryMagic = ['magicbolt','mend','firanova','whirl','twinfang','frostnova','chain','impale','soulharvest','blizzard','timewarp','meteor','omnislash']
        .every(id => skPow(id) === (id==='whirl'||id==='omnislash' ? 1 : 1.5));

      // --- mend heal scales end-to-end: 10% at ×1, 15% at ×1.5 (maxhp 100) ---
      player.skillOrder=['mend']; player.skillLv={mend:1};
      player.maxhp=100; player.mana=100; player.skillCd={};
      player.magicPower=1; player.hp=50;
      useSkill(0);
      out.healAt1 = player.hp-50;                            // 10
      player.hp=50; player.mana=100; player.skillCd={}; player.magicPower=1.5;
      useSkill(0);
      out.healAt15 = player.hp-50;                           // 15

      // --- magic damage scales: magicbolt on a spawned enemy, ratio 1.5 ---
      enemies.length=0; spawnEnemy('grunt', player.x+1, player.z, 1, 1);
      const e=enemies[0];
      player.skillOrder=['magicbolt'];
      const g=ETYPES.grunt,oldM=g.marmor; g.marmor=0; /* isolate: no magic-armor rounding */
      player.magicPower=1; player.mana=100; player.skillCd={}; e.hp=1e9;
      useSkill(0);
      const d1=1e9-e.hp;
      player.mana=100; player.skillCd={}; e.hp=1e9; player.magicPower=1.5;
      useSkill(0);
      const d15=1e9-e.hp;
      g.marmor=oldM;
      out.dmgRatio = d15/d1;
      out.dmgScaled = Math.abs(out.dmgRatio-1.5)<0.01 && d1>0;

      // --- dmgMul must NOT scale magic skills (it's a weapon stat; magicPower is the only scaler) ---
      player.skillOrder=['magicbolt']; player.magicPower=1; player.dmgMul=1;
      e.hp=1e9; player.mana=100; player.skillCd={};
      useSkill(0); const dm1=1e9-e.hp;
      player.mana=100; player.skillCd={}; e.hp=1e9; player.dmgMul=2.0;
      useSkill(0); const dm2=1e9-e.hp;
      player.dmgMul=1;
      out.dmgMulNoMagic = dm1===dm2 && dm1>0; // identical damage at dmgMul 1 vs 2

      // --- physical skills (whirl/omnislash) DO scale with dmgMul ---
      enemies.length=0; spawnEnemy('grunt', player.x+1, player.z, 1, 1);
      const e2=enemies[0];
      const g2=ETYPES.grunt,oldAr=g2.armor; g2.armor=0; /* isolate: no armor rounding */
      player.skillOrder=['whirl']; player.skillLv={whirl:1};
      player.baseDmg=25; player.dmgAdd=0; player.dmgMul=1; player.atkSpdMul=1;
      e2.hp=1e9; player.mana=100; player.skillCd={};
      useSkill(0); const w1=1e9-e2.hp;               // 25 × 1.8 mult × 1 = 45
      e2.hp=1e9; player.mana=100; player.skillCd={}; player.dmgMul=2;
      useSkill(0); const w2=1e9-e2.hp;               // 90
      g2.armor=oldAr; player.baseDmg=22; player.dmgAdd=8;
      out.whirlScalesWithDmgMul = w1===45 && w2===90;
      enemies.length=0;

      // --- pause card row: hidden at baseline, ±% when modified ---
      player.magicPower=1; renderPlayerCard();
      const pc=document.getElementById('pcWrap');
      out.cardHiddenAtBase = !pc.textContent.includes('MAGIC PWR');
      player.magicPower=1.25; renderPlayerCard();
      out.cardHasRow = pc.textContent.includes('MAGIC PWR');
      out.cardShowsPct = pc.textContent.includes('+25%');

      // --- HUD bottom-left line appears only while ≠ ×1.00 ---
      lastStatsKey=''; updateStats();
      out.hudShown = document.getElementById('stLine1').textContent.includes('MAGIC PWR');
      player.magicPower=1; lastStatsKey=''; updateStats();
      out.hudHiddenAtBase = !document.getElementById('stLine1').textContent.includes('MAGIC PWR');

      // --- HUD purple magic range: only when the weapon has magic dmg (wMd × magicPower) ---
      player.wMd=[5,9]; player.magicPower=1.5; lastStatsKey=''; updateStats();
      out.hudMagicRange = document.getElementById('stLine1').textContent.includes('+ 8–14'); /* gold + then a space, purple numbers */
      player.wMd=null; player.magicPower=1; lastStatsKey=''; updateStats();
      out.hudNoMagicAtStart = !document.getElementById('stLine1').textContent.includes('+');
      resetPlayerStats();
      return out;
    }""")
    results.update(res)
    results['pageerrors'] = errs[:5]
    b.close()

print(json.dumps(results, indent=1))
ok = (results['baseMul']==1 and results['inPlayerLiteral'] and results['afterReset']==1
      and results['powEveryMagic'] and abs(results['healAt1']-10)<1e-9 and abs(results['healAt15']-15)<1e-9
      and results['dmgScaled']
      and results['dmgMulNoMagic'] and results['whirlScalesWithDmgMul']
      and results['cardHiddenAtBase'] and results['cardHasRow'] and results['cardShowsPct']
      and results['hudShown'] and results['hudHiddenAtBase']
      and results['hudMagicRange'] and results['hudNoMagicAtStart']
      and not results['pageerrors'])
print('PASS' if ok else 'FAIL')
