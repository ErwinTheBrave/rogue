# headless test for the player stat "skill cd reduction" (player.skillCdMul)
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
      out.baseMul = player.skillCdMul;                       // 1
      out.inPlayerLiteral = 'skillCdMul' in player;
      // --- reset restores it ---
      player.skillCdMul = 0.4; resetPlayerStats();
      out.afterReset = player.skillCdMul;                    // 1

      // --- power-up exists and applies ---
      const pu = POWERUPS.find(p=>p.id==='chrono');
      out.puFound = !!pu; out.puRarity = pu && pu.r;
      pu.f();
      out.afterPick = player.skillCdMul;                     // 0.85
      resetPlayerStats();

      // --- casting stores effective cd = SKPARAMS.cd * skillCdMul ---
      player.skillOrder=['mend']; player.skillLv={mend:1};
      player.hp = player.maxhp/2; player.mana = 100;
      out.baseCd = SKPARAMS.mend.cd;
      useSkill(0);
      out.cdAtMul1 = player.skillCd.mend;                    // = base
      // cast again after cooldown ticked down + stat lowered
      player.skillCd={}; player.mana=100; player.hp=player.maxhp/2;
      player.skillCdMul=0.5;
      useSkill(0);
      out.cdAtMul05 = player.skillCd.mend;                   // = base*0.5
      out.cdHalved = Math.abs(out.cdAtMul05 - out.baseCd*0.5) < 1e-9;

      // --- skillbar overlay is computed against the effective cd (no NaN, fills fully) ---
      player.skillCd={mend:out.baseCd*0.5};
      updateSkillbar();
      const h = parseFloat(document.querySelectorAll('#skillbar .skcd')[1].style.height); /* [0]=dash cell, [1]=slot 1 */
      out.overlayPct = h;                                    // 100
      player.skillCd={}; updateSkillbar();
      out.overlayEmpty = parseFloat(document.querySelectorAll('#skillbar .skcd')[1].style.height);

      // --- pause card shows the SKILL CD row ---
      renderPlayerCard();
      out.cardHasRow = document.getElementById('pcWrap').textContent.includes('SKILL CD');
      out.cardShowsMul = document.getElementById('pcWrap').textContent.includes('\u221250%'); /* card row shows % now: 0.5 → −50% */

      // --- HUD bottom-left line appears only when the stat is modified ---
      updateStats();
      out.hudShown = document.getElementById('stLine1').textContent.includes('SKILL CD');
      player.skillCdMul=1; lastStatsKey=null; updateStats();
      out.hudHiddenAtBase = !document.getElementById('stLine1').textContent.includes('SKILL CD');
      return out;
    }""")
    results.update(res)
    results['pageerrors'] = errs[:5]
    b.close()

print(json.dumps(results, indent=1))
ok = (results['baseMul']==1 and results['afterReset']==1 and results['puFound']
      and abs(results['afterPick']-0.85)<1e-9
      and abs(results['cdAtMul1']-results['baseCd'])<1e-9 and results['cdHalved']
      and results['overlayPct']==100 and results['overlayEmpty']==0
      and results['cardHasRow'] and results['cardShowsMul']
      and results['hudShown'] and results['hudHiddenAtBase']
      and not results['pageerrors'])
print('PASS' if ok else 'FAIL')
