# verify lifesteal: heals on POST-armor physical damage dealt, never on a dodged swing
from playwright.sync_api import sync_playwright
import pathlib
url = (pathlib.Path(__file__).parent.parent / 'rogue.html').as_uri()
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url)
    pg.wait_for_timeout(600)
    pg.mouse.click(480, 320)  # start screen click
    pg.wait_for_timeout(400)
    res = pg.evaluate("""() => {
      const out = {};
      // deterministic rng: high roll -> no crit, no evasion trigger (eva checks rng()<t.eva)
      const realRng = rng;
      rng = () => 0.99;
      // dummy enemy: 10 armor, no evasion unless we set it
      ETYPES.lsdummy = {name:'LSDummy', armor:10, eva:0, kb:1, col:'#fff', xp:0, hp:50};
      DIFF.arm = 0; // pin difficulty armor shift
      const mkDummy = () => ({type:'lsdummy', x:player.x, z:player.z-1, h:1, state:'idle',
                              hp:100000, kx:0, kz:0, flash:0, deadT:0, chaseT:0, slowT:0, burnT:0});

      // --- 1. damageEnemy returns post-armor damage ---
      let d = mkDummy();
      const dealt = damageEnemy(d, 100, false, 0, -1);
      out.returnedDamage = dealt;                       // expect round(100*0.95^10)=60
      out.expected60 = Math.max(1, Math.round(100*Math.pow(0.95,10)));

      // --- 2. damageEnemy returns 0 on dodge ---
      ETYPES.lsdummy.eva = 1;
      d = mkDummy();
      out.dodgeReturn = damageEnemy(d, 100, false, 0, -1); // expect 0

      // --- 3. playerAttack lifesteal heals post-armor dealt, physical only ---
      ETYPES.lsdummy.eva = 0;
      mode = 'play';
      player.atkCd = 0; player.lifesteal = 0.5; player.hp = 50;
      player.yaw = 0; // facing -z
      player.wMd = null; player.aoe = 0; player.omni = false;
      enemies.length = 0;
      d = mkDummy(); enemies.push(d);
      // raw roll: (22 + floor(0.99*9)) * 1 = 30 -> post-armor round(30*0.95^10)=18 -> heal 9
      playerAttack();
      out.hpAfterHit = player.hp;                       // expect 59
      out.expectedHeal = 9;
      out.dummyHpLost = 100000 - d.hp;                  // expect 18

      // --- 4. dodged swing heals nothing ---
      ETYPES.lsdummy.eva = 1;
      player.atkCd = 0; player.hp = 50;
      d = mkDummy(); enemies.length = 0; enemies.push(d);
      playerAttack();
      out.hpAfterDodge = player.hp;                     // expect 50 (no heal)
      out.dummyHpLostOnDodge = 100000 - d.hp;           // expect 0

      // --- 5. physical skill (whirl) heals lifesteal too ---
      ETYPES.lsdummy.eva = 0;
      player.hp = 50; player.skillLv = {};
      d = mkDummy(); enemies.length = 0; enemies.push(d);
      // raw roll: (22 + floor(0.99*9)) * 1.8 mult = 54 -> post-armor round(54*0.95^10)=32 -> heal 16
      SKILLS.whirl.cast();
      out.hpAfterWhirl = player.hp;                     // expect 66
      out.whirlHpLost = 100000 - d.hp;                  // expect 32

      // --- 6. dodged whirl hit heals nothing ---
      ETYPES.lsdummy.eva = 1;
      player.hp = 50;
      d = mkDummy(); enemies.length = 0; enemies.push(d);
      SKILLS.whirl.cast();
      out.hpAfterWhirlDodge = player.hp;                // expect 50
      out.whirlHpLostOnDodge = 100000 - d.hp;           // expect 0

      // cleanup
      rng = realRng;
      delete ETYPES.lsdummy;
      enemies.length = 0;
      return out;
    }""")
    print(res)
    ok = (res['returnedDamage'] == 60 and res['dodgeReturn'] == 0
          and res['hpAfterHit'] == 59 and res['dummyHpLost'] == 18
          and res['hpAfterDodge'] == 50 and res['dummyHpLostOnDodge'] == 0
          and res['hpAfterWhirl'] == 66 and res['whirlHpLost'] == 32
          and res['hpAfterWhirlDodge'] == 50 and res['whirlHpLostOnDodge'] == 0)
    print('PASS' if ok else 'FAIL')
    print('page errors:', errs)
    b.close()