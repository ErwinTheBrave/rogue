import pathlib
from playwright.sync_api import sync_playwright

url = (pathlib.Path(__file__).parent.parent / 'rogue.html').as_uri()
checks = []
def chk(name, cond): checks.append((name, bool(cond)))

with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width':1280,'height':720})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url)
    pg.wait_for_timeout(1200)
    pg.evaluate("startGame&&startGame()")
    pg.wait_for_timeout(600)

    res = pg.evaluate("""() => {
      const out = {};
      paused = true;                       // freeze simulation

      // --- 1) no floor scaling: same type = same stats on every floor, lv = type minFloor ---
      out.floors = [];
      for(const fl of [1,3,6,10,12]){
        window.reproFloor(42, fl);
        floorNum = fl;
        let n = enemies.length, okLv = true, okStats = true;
        for(const e of enemies){
          if(e.lv !== (ETYPES[e.type].minFloor||1)) okLv = false;
          const t = ETYPES[e.type];
          if(e.hp !== t.hp || e.dmg !== t.dmg || e.dmg2 !== (t.dmg2||0)) okStats = false;
        }
        out.floors.push({fl, n, okLv, okStats});
      }
      out.allLevels = out.floors.every(f => f.okLv);
      out.allBaseStats = out.floors.every(f => f.okStats);
      out.spawned = out.floors.reduce((s,f)=>s+f.n,0);
      // an orc on floor 10 used to be 140*(1+0.05*5)=175 hp — now it must be 180
      window.reproFloor(42, 10); floorNum = 10;
      const br = enemies.find(e => e.type === 'orc');
      out.bruteHp10 = br ? br.hp : -1;
      out.bruteHpIsBase = br ? br.hp === ETYPES.orc.hp : false;

      // --- 2) spawnEnemy: level = the type's minFloor ---
      enemies.length = 0;
      spawnEnemy('grunt', 2.5, 2.5);
      out.lvParam = enemies[0].lv === (ETYPES.grunt.minFloor||1) && enemies[0].hp === ETYPES.grunt.hp;
      spawnEnemy('stone-golem', 3.5, 2.5); // stone golem carries its own minFloor 10
      out.lvFallback = enemies[enemies.length-1].lv === ETYPES['stone-golem'].minFloor;
      enemies.length = 0;

      // --- 3) name+level label texture: cached, drawn, contains ink ---
      const t1 = enemyLabelTex('stone-golem', 6);
      out.labelCached = enemyLabelTex('stone-golem', 6) === t1;
      out.labelDistinct = enemyLabelTex('stone-golem', 7) !== t1;
      const cv = t1._cv;
      out.labelCanvas = !!cv && cv.width > 40 && cv.height > 16;
      let ink = 0;
      {
        const d = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data;
        for(let i = 3; i < d.length; i += 4) if(d[i] > 40) ink++;
      }
      out.labelHasInk = ink > 200;         // real glyphs, not a blank canvas
      out.labelAspect = t1._lw / t1._lh;   // wide billboard

      // --- 4) new types: goblin archer (physical ranged, LV 3) + hobgoblin (armored melee, LV 4) ---
      const ar = ETYPES.archer, hb = ETYPES.hobgoblin;
      out.archerRanged = ar.ranged === true && !ar.dtype && ar.range > 4 && ar.minRange > 0 && ar.projSpeed > 0;
      out.archerLv = ar.minFloor === 3;
      out.hobMelee = !hb.ranged && hb.armor >= 8;
      out.hobLv = hb.minFloor === 4;
      // XP is now FLAT per type — same value on every floor
      floorNum = 1; const xpG1 = enemyXp('grunt');
      floorNum = 99; const xpG99 = enemyXp('grunt');
      out.xpFlat = xpG1 === 25 && xpG99 === 25;
      floorNum = 3;
      out.xpArch = enemyXp('archer') === 40;
      floorNum = 4;
      out.xpHob = enemyXp('hobgoblin') === 60;
      // spawn gates: no archer below f3 / hobgoblin below f4; both appear by f5/f6
      let arEarly = 0, hbEarly = 0, arSeen = 0, hbSeen = 0;
      for(const fl of [1,2,3,4,5,6]){
        for(let s=1;s<=4;s++){
          window.reproFloor(s*11+fl, fl); floorNum = fl;
          for(const e of enemies){
            if(e.type==='archer'){ arSeen++; if(fl<3) arEarly++; }
            if(e.type==='hobgoblin'){ hbSeen++; if(fl<4) hbEarly++; }
          }
        }
      }
      out.arEarly = arEarly; out.hbEarly = hbEarly;
      out.arSeen = arSeen; out.hbSeen = hbSeen;

      // --- 5) goblin shaman: magic ranged LV 6 + heal pulse config ---
      const sm = ETYPES.shaman;
      out.shamanMagic = sm.ranged === true && !sm.dtype && sm.dmg === 0 && sm.dmg2 === 35 && sm.projSpeed > 0 && sm.eva === 0;
      out.wraithMagic = ETYPES.wraith.dmg === 0 && ETYPES.wraith.dmg2 === 50 && !ETYPES.wraith.dtype;
      out.shamanLv = sm.minFloor === 6;
      out.shamanHealCfg = sm.healEvery === 1 && sm.healAmt === 10 && sm.healR === 5;
      floorNum = 6;
      out.xpShaman = enemyXp('shaman') === 80;
      // spawn gate: no shaman below f6, some appear by f8
      let smEarly = 0, smSeen = 0;
      for(const fl of [1,3,5,6,7,8]){
        for(let s=1;s<=4;s++){
          window.reproFloor(s*13+fl, fl); floorNum = fl;
          for(const e of enemies){ if(e.type==='shaman'){ smSeen++; if(fl<6) smEarly++; } }
        }
      }
      out.smEarly = smEarly; out.smSeen = smSeen;

      // --- 5b) orc captain: melee LV 8 + non-stacking damage aura ---
      const cap = ETYPES.captain;
      out.capMelee = !cap.ranged && cap.auraDmg === 0.1 && cap.auraR === 5 &&
        cap.hp === 250 && cap.dmg === 100 && cap.armor === 12 && cap.eva === 0;
      out.capLv = cap.minFloor === 8;
      floorNum = 8;
      out.xpCap = enemyXp('captain') === 140;
      // spawn gate: no captain below f8, some appear by f10
      let capEarly = 0, capSeen = 0;
      for(const fl of [1,5,7,8,9,10]){
        for(let s=1;s<=4;s++){
          window.reproFloor(s*17+fl, fl); floorNum = fl;
          for(const e of enemies){ if(e.type==='captain'){ capSeen++; if(fl<8) capEarly++; } }
        }
      }
      out.capEarly = capEarly; out.capSeen = capSeen;
      // aura behaviour: +0.1 in range, max-not-sum, self included, dead excluded
      enemies.length = 0;
      spawnEnemy('orc', 10.5, 10.5);
      const orcE = enemies[0];
      out.auraNone = captainAura(orcE) === 0;
      spawnEnemy('captain', 30.5, 30.5);
      out.auraFar = captainAura(orcE) === 0;           // outside radius 5
      spawnEnemy('captain', 11.5, 10.5);
      out.auraOne = captainAura(orcE) === 0.1;         // inside radius
      spawnEnemy('captain', 12.0, 10.5);
      out.auraNonStack = captainAura(orcE) === 0.1;    // two captains — still +10%
      out.auraSelf = captainAura(enemies[2]) === 0.1;  // captain buffs itself
      for(const e of enemies) if(e.type === 'captain') e.state = 'dead';
      out.auraDead = captainAura(orcE) === 0;
      enemies.length = 0;

      // --- 5c) demon: melee LV 18, 100 physical + 100 chaos ---
      const dm = ETYPES.demon;
      out.demonStats = dm.dmg === 100 && dm.dmg3 === 100 && !dm.dmg2 && dm.minFloor === 18 && dm.eva === 0 && !dm.ranged &&
        dm.hp === 666 && dm.armor === 20 && dm.marmor === 24 && dm.speed === 3.2;
      floorNum = 18;
      out.xpDemon = enemyXp('demon') === 330;
      // spawn gate: no demon below f18, some appear by f19
      let dmEarly = 0, dmSeen = 0;
      for(const fl of [12,16,17,18,19]){
        for(let s=1;s<=4;s++){
          window.reproFloor(s*19+fl, fl); floorNum = fl;
          for(const e of enemies){ if(e.type==='demon'){ dmSeen++; if(fl<18) dmEarly++; } }
        }
      }
      out.dmEarly = dmEarly; out.dmSeen = dmSeen;

      // --- 5c-bis) hell fiend: chaos ranged LV 14, no min range, +50% within 3 ---
      const hf = ETYPES['hell-fiend'];
      out.hfStats = hf.dmg3 === 40 && hf.dmg === 0 && !hf.dmg2 && hf.ranged === true && !hf.minRange &&
        hf.minFloor === 14 && hf.closeDmg === 0.5 && hf.eva === 0.15 && hf.projSpeed === 6.0;
      floorNum = 14;
      out.hfXp = enemyXp('hell-fiend') === 120;
      // spawn gate: no fiend below f14, some appear by f15
      let hfEarly = 0, hfSeen = 0;
      for(const fl of [8,12,13,14,15]){
        for(let s=1;s<=4;s++){
          window.reproFloor(s*29+fl, fl); floorNum = fl;
          for(const e of enemies){ if(e.type==='hell-fiend'){ hfSeen++; if(fl<14) hfEarly++; } }
        }
      }
      out.hfEarly = hfEarly; out.hfSeen = hfSeen;
      // close-range bonus: chaos bolt 40 at range, 60 within 3 tiles
      window.reproFloor(1234, 14); floorNum = 14;
      enemies.length = 0; projectiles.length = 0;
      spawnEnemy('hell-fiend', 3.5, 2.5);
      const fiend = enemies[0];
      const fireOnce = () => {
        // mimic the game's windup entry (spawnEnemy doesn't preset wd)
        fiend.state = 'windup'; fiend.wt = 0; fiend.wd = hf.wd; fiend.atkCd = 0;
        projectiles.length = 0;
        updateEnemies(0.5); // one tick past the windup -> the bolt is loosed
        return projectiles.length ? projectiles[0].parts : null;
      };
      player.x = fiend.x + 4; player.z = fiend.z;   // 4 tiles away -> base 40
      const farParts = fireOnce();
      player.x = fiend.x + 2; player.z = fiend.z;   // within 3 -> 40 * 1.5 = 60
      const closeParts = fireOnce();
      out.hfFar = farParts && farParts.length === 1 && farParts[0][1] === 'chaos' && farParts[0][0] === 40;
      out.hfClose = closeParts && closeParts.length === 1 && closeParts[0][1] === 'chaos' && Math.round(closeParts[0][0]) === 60;

      // --- 5d) goblin assassin: melee LV 9, poison config, container swap ---
      const as = ETYPES.assassin;
      out.assassinStats = as.dmg === 80 && !as.ranged && as.minFloor === 9 && as.eva === 0.3 &&
        as.poisonDps === 5 && as.poisonDur === 5 && as.hp === 120 && as.armor === 6 && as.marmor === 4 && as.speed === 3.3;
      floorNum = 9;
      out.xpAssassin = enemyXp('assassin') === 100;
      // spawn gate: no assassin below f9, some appear by f11
      let asEarly = 0, asSeen = 0, impLow = 0, impHigh = 0;
      for(const fl of [1,5,8,9,10,11]){
        for(let s=1;s<=4;s++){
          window.reproFloor(s*23+fl, fl); floorNum = fl;
          for(const e of enemies){
            if(e.type==='assassin'){ asSeen++; if(fl<9) asEarly++; }
            if(e.type==='imp'){ if(fl<9) impLow++; else impHigh++; }
          }
        }
      }
      out.asEarly = asEarly; out.asSeen = asSeen;
      out.impLow = impLow; out.impHigh = impHigh;
      // container ambush swap: imp below f9, assassin from f9.
      // NB: the 1/4 ambush roll must be re-rolled with a DIFFERENT seed per try —
      // reproFloor re-seeds rng, so retrying the same seed just repeats one roll
      const mobOn = (seed, fl) => {
        for(let n=0;n<20;n++){
          window.reproFloor(seed+n, fl); floorNum = fl;
          containers.length = 0;
          containers.push({kind:'crate', x:player.x+2, z:player.z});
          enemies.length = 0;
          breakContainer(containers[0]);
          if(enemies.length === 1) return enemies[0].type;
        }
        return null;
      };
      out.lowMob = mobOn(777, 5);
      out.highMob = mobOn(777, 9);

      // --- 6) the sprite pass actually requests labels while enemies are on screen ---
      window.reproFloor(42, 1); floorNum = 1;
      // put the player next to the first enemy, facing it
      const e0 = enemies[0];
      player.x = e0.x + 1.5; player.z = e0.z;
      player.yaw = Math.atan2(-(e0.x - player.x), -(e0.z - player.z));
      // the new types beside the player so their 3D bodies + labels render
      spawnEnemy('archer', e0.x + 1.2, e0.z + 0.4);
      spawnEnemy('hobgoblin', e0.x - 1.2, e0.z + 0.4);
      spawnEnemy('shaman', e0.x, e0.z + 0.8);
      spawnEnemy('captain', e0.x - 0.4, e0.z + 1.0);
      spawnEnemy('demon', e0.x + 0.6, e0.z + 1.4);
      spawnEnemy('assassin', e0.x - 0.6, e0.z + 1.6);
      const orig = enemyLabelTex;
      let calls = 0;
      enemyLabelTex = (...a) => { calls++; return orig(...a); };
      return new Promise(resolve => setTimeout(() => {
        enemyLabelTex = orig;
        out.labelDrawn = calls > 0;
        out.labelCalls = calls;
        paused = false;
        resolve(out);
      }, 400));
    }""")

    chk('enemies spawned across floors', res.get('spawned', 0) > 0)
    chk('every enemy lv == type minFloor', res.get('allLevels'))
    chk('every enemy at base stats (no floor scaling)', res.get('allBaseStats'))
    chk('orc on floor 10 has base HP', res.get('bruteHpIsBase'))
    chk('spawnEnemy sets lv = type minFloor', res.get('lvParam'))
    chk('lv is per-type (golem = minFloor)', res.get('lvFallback'))
    chk('archer: physical ranged, LV 3', res.get('archerRanged') and res.get('archerLv'))
    chk('hobgoblin: armored melee, LV 4', res.get('hobMelee') and res.get('hobLv'))
    chk('XP flat: same on floor 1 and 99 (grunt 25)', res.get('xpFlat'))
    chk('archer flat XP 40', res.get('xpArch'))
    chk('hobgoblin flat XP 60', res.get('xpHob'))
    chk('no archer below floor 3, some seen by f6', res.get('arEarly')==0 and res.get('arSeen',0)>0)
    chk('no hobgoblin below floor 4, some seen by f6', res.get('hbEarly')==0 and res.get('hbSeen',0)>0)
    chk('shaman: magic ranged, LV 6', res.get('shamanMagic') and res.get('shamanLv'))
    chk('wraith+shaman: pure magic dmg fields, no dtype', res.get('wraithMagic') and res.get('shamanMagic'))
    chk('shaman heal config 1s / 10hp / r5', res.get('shamanHealCfg'))
    chk('shaman flat XP 80', res.get('xpShaman'))
    chk('no shaman below floor 6, some seen by f8', res.get('smEarly')==0 and res.get('smSeen',0)>0)
    chk('captain: melee, LV 8, aura config', res.get('capMelee') and res.get('capLv'))
    chk('captain flat XP 140', res.get('xpCap'))
    chk('no captain below floor 8, some seen by f10', res.get('capEarly')==0 and res.get('capSeen',0)>0)
    chk('aura: none without captain / far captain', res.get('auraNone') and res.get('auraFar'))
    chk('aura: +10% in range, self included', res.get('auraOne') and res.get('auraSelf'))
    chk('aura: does not stack with two captains', res.get('auraNonStack'))
    chk('aura: dead captains excluded', res.get('auraDead'))
    chk('demon: 666 HP, 100+100, armor 20/marmor 24, LV 18', res.get('demonStats'))
    chk('demon flat XP 330', res.get('xpDemon'))
    chk('no demon below floor 18, some seen by f19', res.get('dmEarly')==0 and res.get('dmSeen',0)>0)
    chk('hell fiend: chaos 40, no min range, closeDmg 0.5, LV 14', res.get('hfStats'))
    chk('hell fiend flat XP 120', res.get('hfXp'))
    chk('no hell fiend below floor 14, some seen by f15', res.get('hfEarly')==0 and res.get('hfSeen',0)>0)
    chk('hell fiend: chaos bolt 40 at range 4', res.get('hfFar'))
    chk('hell fiend: +50% close (60 within 3 tiles)', res.get('hfClose'))
    chk('assassin: 120 HP, 80 dmg, eva 0.3, LV 9, poison config', res.get('assassinStats'))
    chk('assassin flat XP 100', res.get('xpAssassin'))
    chk('no assassin below floor 9, some seen by f11', res.get('asEarly')==0 and res.get('asSeen',0)>0)
    chk('container ambush: imp below f9', res.get('lowMob') == 'imp')
    chk('container ambush: assassin from f9', res.get('highMob') == 'assassin')
    chk('spawn mix: imps below f9', res.get('impLow') > 0)
    chk('spawn mix: no imps from f9 on (assassin in roster)', res.get('impHigh') == 0)

    # --- poison behaviour: driven through updatePlayer directly ---
    poi = pg.evaluate("""() => {
      paused = true;
      player.maxhp = 1000; player.hp = 1000; player.marmor = 0; player.invuln = 0;
      player.poison.length = 0;
      player.poison.push(5); // one stack
      for(let k = 0; k < 10; k++) updatePlayer(0.5); // 5 simulated s -> 25 total
      const one = Math.round(1000 - player.hp);
      const expired = player.poison.length === 0;
      player.hp = 1000; player.poison.push(5); player.poison.push(5); // two stacks
      for(let k = 0; k < 10; k++) updatePlayer(0.5);
      const two = Math.round(1000 - player.hp); // 50 — stackable
      player.hp = 1000; player.poison.length = 0; player.marmor = 10;
      player.poison.push(5);
      for(let k = 0; k < 10; k++) updatePlayer(0.5);
      const mitigated = Math.round(1000 - player.hp); // 25 * 0.95^10 = 15.36
      player.poison.length = 0; player.marmor = 0;
      return {one, two, mitigated, expired};
    }""")
    chk('poison: one stack = 25 over 5s', poi.get('one') == 25)
    chk('poison: stacks are stackable (2x = 50)', poi.get('two') == 50)
    chk('poison: stacks expire after 5s', poi.get('expired'))
    chk('poison: marmor mitigates like magic (~15 of 25)', 14 <= poi.get('mitigated', 0) <= 16)

    # --- assassin poison only applies on LANDED hits (hurtPlayer returns landed) ---
    poiapply = pg.evaluate("""() => {
      paused = true;
      player.maxhp = 1000; player.hp = 1000; player.poison.length = 0;
      const strike = (ev, inv) => {
        enemies.length = 0;
        spawnEnemy('assassin', player.x+0.8, player.z);
        const e = enemies[0];
        e.state='windup'; e.wd = ETYPES.assassin.wd; e.wt = e.wd - 0.01; // next tick completes the swing
        player.evasion = ev; player.invuln = inv;
        const pre={ev:player.evasion,inv:player.invuln,mode:mode,paused:paused};
        updateEnemies(0.05);
        player.evasion = 0; player.invuln = 0;
        return {stacks: player.poison.length, dmg: Math.round(1000 - player.hp), pre, postEv:player.evasion, mode2:mode};
      };
      const origHP = hurtPlayer; window.__log = [];
      hurtPlayer = function(parts,src){ const r0 = {ev:player.evasion,inv:player.invuln,mode:mode,parts:JSON.stringify(parts)}; const r = origHP(parts,src); window.__log.push({r0:r,ret:r,hp:Math.round(player.hp)}); return r; };
      const evaded = strike(1, 0);  // evasion 100% -> MISS
      const iframed = strike(0, 1); // i-frames nullify the hit
      const hit = strike(0, 0);     // clean hit lands
      player.poison.length = 0; player.hp = player.maxhp;
      hurtPlayer = origHP;
      return {evaded, iframed, hit, log: window.__log};
    }""")
    print('DBG', poiapply)
    chk('assassin poison: evaded (MISS) hit applies no stack', poiapply['evaded']['stacks'] == 0 and poiapply['evaded']['dmg'] == 0)
    chk('assassin poison: i-framed hit applies no stack', poiapply['iframed']['stacks'] == 0 and poiapply['iframed']['dmg'] == 0)
    chk('assassin poison: landed hit applies one stack + damage', poiapply['hit']['stacks'] == 1 and poiapply['hit']['dmg'] > 0)

    # --- shaman heal pulse behaviour: driven through updateEnemies directly ---
    heal = pg.evaluate("""() => {
      paused = false;
      enemies.length = 0;
      spawnEnemy('shaman', player.x, player.z);
      spawnEnemy('grunt', player.x, player.z);      // ally inside the radius
      const sh = enemies[0], near = enemies[1];
      // an open cell with TRUE distance >5 from the shaman (unit-vector scan)
      let fx = null, fz = null;
      for(const [dx,dz] of [[1,0],[-1,0],[0,1],[0,-1],[1,1],[-1,-1],[1,-1],[-1,1]]){
        const len = Math.hypot(dx,dz) || 1;
        for(let d = 6; d <= 9; d++){
          const tx = player.x + dx/len*d, tz = player.z + dz/len*d;
          if(free(tx, tz, 0.3)){ fx = tx; fz = tz; break; }
        }
        if(fx !== null) break;
      }
      let far = null;
      if(fx !== null){ spawnEnemy('grunt', fx, fz); far = enemies[2]; }
      sh.hp = 10; near.hp = 10; if(far) far.hp = 10;
      const px = player.x;
      player.x += 30; // far away: nobody aggros or moves
      for(let k = 0; k < 8; k++) updateEnemies(0.5); // 4 simulated s -> four 1s pulses
      player.x = px;
      return {sh: sh.hp, near: near.hp, far: far ? far.hp : -1,
              fdist: far ? Math.hypot(far.x - sh.x, far.z - sh.z) : -1};
    }""")
    chk('shaman heals itself (+10 per 1s pulse)', heal.get('sh') == 50)
    chk('shaman heals ally inside radius', heal.get('near') == 50)
    chk('far spot really outside radius (self-check)', heal.get('far', -1) == -1 or heal.get('fdist', 0) > 5)
    chk('shaman does not heal outside radius', heal.get('far') in (10, -1))

    # --- projectile parts: magic bolts bypass player armor, marmor stops them ---
    proj = pg.evaluate("""() => {
      paused = true;
      enemies.length = 0; projectiles.length = 0;
      player.maxhp = 1000; player.invuln = 0; player.dr = 0; player.evasion = 0;
      spawnEnemy('wraith', player.x + 5, player.z);
      const src = enemies[0];
      const parts = [];
      if(src.dmg > 0) parts.push([src.dmg, 'physical']);
      if(src.dmg2 > 0) parts.push([src.dmg2, 'magical']);
      const hit = (pp) => {
        player.hp = player.maxhp; player.invuln = 0;
        projectiles.push({x: player.x, z: player.z, y: 1, vx: 0, vz: 0, parts: pp, src, life: 4, ph: 0});
        updateProjectiles(0.01);
        return player.maxhp - player.hp;
      };
      player.armor = 50; player.marmor = 0;
      const afterMagic = hit(parts);        // armor must NOT mitigate magic
      player.armor = 0; player.marmor = 50;
      const afterMarmor = hit(parts);       // marmor MUST mitigate magic
      player.armor = 50; player.marmor = 0;
      const afterArmor = hit([[25, 'physical']]); // armor mitigates physical
      player.armor = 50; player.marmor = 50;
      const afterChaos = hit([[60, 'chaos']]);    // chaos bypasses BOTH
      return {afterMagic, afterMarmor, afterArmor, afterChaos};
    }""")
    chk('magic bolt ignores player armor', proj.get('afterMagic', 0) > 40)
    chk('magic bolt mitigated by marmor', 0 <= proj.get('afterMarmor', 99) < 20)
    chk('physical arrow mitigated by armor', 0 <= proj.get('afterArmor', 99) < 15)
    chk('chaos ignores armor AND marmor', proj.get('afterChaos') == 60)
    chk('label texture cached per type+level', res.get('labelCached'))
    chk('different level = different texture', res.get('labelDistinct'))
    chk('label canvas sized', res.get('labelCanvas'))
    chk('label has glyph ink', res.get('labelHasInk'))
    chk('label billboard is wide', 3 < res.get('labelAspect', 0) < 9)
    chk('sprite pass draws name+level labels', res.get('labelDrawn'))
    chk('no page errors', not errs)
    if errs: print('page errors:', errs[:3])

fails = 0
for name, ok in checks:
    print(('PASS' if ok else 'FAIL'), '-', name)
    fails += (not ok)
print('\n%d/%d passed' % (len(checks)-fails, len(checks)))
raise SystemExit(1 if fails else 0)