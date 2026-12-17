# headless test for the player stat "evasion" (player.evasion, ratio chance to dodge hits)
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
      // helper: N trials of damagePlayer(3); hp/invuln/mode reset each time so the player can never die
      const trial=(n)=>{ let hits=0;
        for(let i=0;i<n;i++){ mode='play'; player.hp=player.maxhp; player.invuln=0;
          damagePlayer(3,null); if(player.hp<player.maxhp)hits++; }
        return hits; };

      // --- stat exists with starting value 0 ---
      out.baseEvasion = player.evasion;                    // 0
      out.inPlayerLiteral = 'evasion' in player;
      // --- reset restores 0 ---
      player.evasion = 0.35; resetPlayerStats();
      out.afterReset = player.evasion;                     // 0

      // --- evasion 1.0 is capped at 0.9 per roll -> mostly dodged, occasionally hit ---
      player.evasion = 1;
      out.cappedHits = trial(60);                          // ~6 expected; >0 and <60
      out.capRespected = out.cappedHits>0 && out.cappedHits<60;

      // --- partial evasion: strictly fewer hits than trials ---
      player.evasion = 0.5;
      out.partialHits = trial(100);
      out.partialWorks = out.partialHits>0 && out.partialHits<100;

      // --- evasion 0: every hit lands (baseline) ---
      player.evasion = 0;
      out.baselineHits = trial(10);
      out.baselineTakesDamage = out.baselineHits===10;

      // --- dodge shows MISS text and adds no shake/hitstop; real hits still do ---
      player.evasion = 1;
      out.missShown=false; out.hurtShown=false;
      out.missNoShake=true; out.hurtShakes=true;
      for(let i=0;i<60;i++){ mode='play'; player.hp=player.maxhp; player.invuln=0;
        dmgLayer.innerHTML=''; shake=0; hitstop=0;
        damagePlayer(3,null);
        const el=dmgLayer.lastElementChild, cls=el?el.className:'';
        if(cls.indexOf('miss')>=0&&el.textContent==='MISS'){ out.missShown=true;
          if(shake!==0||hitstop!==0)out.missNoShake=false; }
        if(cls.indexOf('hurt')>=0){ out.hurtShown=true;
          if(!(shake>0&&hitstop>0))out.hurtShakes=false; }
      }
      dmgLayer.innerHTML=''; shake=0; hitstop=0;
      resetPlayerStats();

      // --- pause card shows EVASION row only while > 0 ---
      player.evasion=0.25; renderPlayerCard();
      out.cardShown = document.getElementById('pcWrap').textContent.includes('EVASION');
      out.cardPct = document.getElementById('pcWrap').textContent.includes('25%');
      player.evasion=0; renderPlayerCard();
      out.cardHiddenAtZero = !document.getElementById('pcWrap').textContent.includes('EVASION');

      // --- HUD bottom-left line is ALWAYS displayed (user request 2026-12-17), even at 0% ---
      lastStatsKey=null; player.evasion=0.15; updateStats();
      out.hudShown = document.getElementById('stLine1').textContent.includes('EVASION');
      out.hudPct = document.getElementById('stLine1').textContent.includes('15%');
      lastStatsKey=null; player.evasion=0; updateStats();
      out.hudShownAtZero = document.getElementById('stLine1').textContent.includes('EVASION');
      out.hudZeroPct = document.getElementById('stLine1').textContent.includes('EVASION 0%');
      return out;
    }""")
    results.update(res)
    results['pageerrors'] = errs[:5]
    b.close()

print(json.dumps(results, indent=1))
ok = (results['baseEvasion']==0 and results['afterReset']==0 and results['inPlayerLiteral']
      and results['capRespected'] and results['partialWorks']
      and results['baselineTakesDamage'] and results['missShown'] and results['hurtShown']
      and results['missNoShake'] and results['hurtShakes']
      and results['cardShown'] and results['cardPct'] and results['cardHiddenAtZero']
      and results['hudShown'] and results['hudPct'] and results['hudShownAtZero'] and results['hudZeroPct']
      and not results['pageerrors'])
print('PASS' if ok else 'FAIL')
