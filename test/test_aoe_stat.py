# headless test for the player stat "aoe" (player.aoe, ratio — % of hit damage that also
# hits other live enemies within 2 cells of the struck target; each splash rolls its own
# evasion/armor and never chains). PHYSICAL hits only: magical hits (magic skills) never
# splash — aoe is a weapon stat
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
      const mk=(x,z,hp)=>({type:'grunt',hp:hp,x:x,z:z,h:0.85,state:'chase',kx:0,kz:0,flash:0,xp:10});
      const inRange=(dx,dz)=>dx*dx+dz*dz<=4;

      // --- stat exists with starting value 0, reset restores 0 ---
      out.baseAoe = player.aoe;
      out.inPlayerLiteral = 'aoe' in player;
      player.aoe = 0.3; resetPlayerStats();
      out.afterReset = player.aoe;

      // --- splash: 30% of hit dmg to nearby, not to far enemies, not chained ---
      player.aoe=0.3;
      enemies.length=0;
      const t=mk(0,0,1e6), near1=mk(1,0,1e6), near2=mk(0,1.9,1e6), far=mk(3,0,1e6), edge=mk(1.42,1.42,1e6);
      enemies.push(t,near1,near2,far,edge);
      damageEnemy(t,100,false,1,0);
      out.splashNear = Math.round(1e6-near1.hp);   // round(100*0.3)=30 raw, then near1's armor: round(30*0.95^4)=24
      out.splashNear2 = Math.round(1e6-near2.hp);  // 24
      out.splashEdge = Math.round(1e6-edge.hp);    // 0 (dist^2=4.03 > 4 -> excluded)
      out.noSplashFar = far.hp===1e6;
      // near2 sits within 2 cells of near1 too: if splash chained it would take ~15 more
      out.noChain = Math.round(1e6-near2.hp)===24; // exactly one splash hit
      const tHp=1e6-Math.round(1e6-t.hp);
      player.aoe=0;

      // --- splash rolls evasion + armor: wraith 40% eva, orc armor 10 ---
      player.aoe=1.0; // 100% -> full dmg, isolates the curves
      enemies.length=0;
      const t2=mk(0,0,1e6);
      const w=mk(1,0,1e6); w.type='wraith';  // ETYPES wraith eva 0.4
      const br=mk(0,1,1e6); br.type='orc';   // armor 10 -> x0.95^10
      enemies.push(t2,w,br);
      let evaHits=0, evaRuns=40, wDmgTotal=0;
      for(let i=0;i<evaRuns;i++){ w.hp=1e6; damageEnemy(t2,100,false,1,0); const d=1e6-w.hp; wDmgTotal+=d; if(d>0)evaHits++; } // d>0 = splash connected (d===0 = MISS)
      out.wraithSomeMissed = evaHits>0 && evaHits<evaRuns; // ~40% of splashes miss
      br.hp=1e6; damageEnemy(t2,100,false,1,0);
      out.bruteArmor = Math.round(1e6-br.hp); // sd=100 raw -> 100*0.95^10 = 60
      player.aoe=0;

      // --- aoe=0 baseline: single-target only ---
      enemies.length=0;
      const t3=mk(0,0,1e6), n3=mk(1,0,1e6);
      enemies.push(t3,n3);
      damageEnemy(t3,100,false,1,0);
      out.zeroNoSplash = n3.hp===1e6;

      // --- aoe must NOT affect magic skills: magical hits never splash,
      //     physical hits (weapons, whirl/omnislash, thorns) still do ---
      player.aoe=1.0; // 100% -> any splash would be unmistakable
      enemies.length=0;
      const t4=mk(0,0,1e6), m4=mk(1,0,1e6);
      enemies.push(t4,m4);
      damageEnemy(t4,100,false,1,0,0,'magical',1); // the magic-skill call shape: noSplash=0, dtype, skipEva=1
      out.magNoSplash = m4.hp===1e6;
      enemies.length=0;
      const t5=mk(0,0,1e6), p5=mk(1,0,1e6);
      enemies.push(t5,p5);
      damageEnemy(t5,100,false,1,0,0,'physical');
      out.physSplash = Math.round(1e6-p5.hp)>0;
      player.aoe=0;

      // --- pause card shows AOE row only while > 0 ---
      player.aoe=0.25; renderPlayerCard();
      out.cardShown = document.getElementById('pcWrap').textContent.includes('AOE');
      out.cardVal = document.getElementById('pcWrap').textContent.includes('25%');
      player.aoe=0; renderPlayerCard();
      out.cardHiddenAtZero = !document.getElementById('pcWrap').textContent.includes('AOE');

      // --- HUD line appears only while > 0 ---
      lastStatsKey=null; player.aoe=0.2; updateStats();
      out.hudShown = document.getElementById('stLine1').textContent.includes('AOE');
      out.hudVal = document.getElementById('stLine1').textContent.includes('AOE 20%');
      lastStatsKey=null; player.aoe=0; updateStats();
      out.hudHiddenAtZero = !document.getElementById('stLine1').textContent.includes('AOE');
      return out;
    }""")
    results.update(res)
    results['pageerrors'] = errs[:5]
    b.close()

print(json.dumps(results, indent=1))
ok = (results['baseAoe']==0 and results['afterReset']==0 and results['inPlayerLiteral']
      and results['splashNear']==24 and results['splashNear2']==24
      and results['splashEdge']==0 and results['noSplashFar'] and results['noChain']
      and results['wraithSomeMissed'] and results['bruteArmor']==60
      and results['zeroNoSplash']
      and results['magNoSplash'] and results['physSplash']
      and results['cardShown'] and results['cardVal'] and results['cardHiddenAtZero']
      and results['hudShown'] and results['hudVal'] and results['hudHiddenAtZero']
      and not results['pageerrors'])
print('PASS' if ok else 'FAIL')
