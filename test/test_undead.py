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
      paused = true;

      // --- 1) undead stats / levels / XP ---
      const sk = ETYPES.skeleton, sa = ETYPES['skeleton-archer'],
            sw = ETYPES['skeleton-warrior'], ne = ETYPES.necromancer,
            dk = ETYPES['death-knight'], ph = ETYPES.phantom;
      out.skStats = sk.hp===150 && sk.dmg===60 && sk.armor===7 && sk.marmor===5 && sk.eva===0.1 &&
        sk.speed===2.8 && !sk.ranged && sk.minFloor===10;
      out.saStats = sa.hp===100 && sa.dmg===50 && sa.armor===4 && sa.marmor===5 && sa.eva===0.25 &&
        sa.ranged===true && sa.projSpeed===7.5 && sa.minRange===2.6 && sa.minFloor===12;
      out.swStats = sw.hp===280 && sw.dmg===110 && sw.armor===10 && sw.marmor===5 && sw.eva===0.1 &&
        sw.speed===2.7 && !sw.ranged && sw.minFloor===13;
      out.neStats = ne.hp===250 && ne.dmg===0 && ne.dmg2===75 && ne.armor===6 && ne.marmor===12 &&
        ne.eva===0 && ne.ranged===true && ne.projSpeed===5 &&
        ne.minFloor===15 && ne.summonEvery===10 && ne.summonMax===3 && ne.summonType==='skeleton';
      out.dkStats = dk.hp===450 && dk.dmg===200 && dk.armor===24 && dk.marmor===15 && dk.eva===0 &&
        dk.speed===3 && !dk.ranged && dk.minFloor===16;
      out.phStats = ph.hp===240 && ph.dmg===150 && ph.armor===10 && ph.marmor===6 && ph.eva===0.4 &&
        ph.speed===3.6 && !ph.ranged && ph.minFloor===17 && ph.alpha===0.85;
      out.xpUndead = enemyXp('skeleton')===85 && enemyXp('skeleton-archer')===95 &&
        enemyXp('skeleton-warrior')===155 && enemyXp('necromancer')===280 &&
        enemyXp('death-knight')===270 && enemyXp('phantom')===255;

      // --- 2) replaces fields ---
      out.replaces = sk.replaces==='grunt' && sa.replaces==='archer' && sw.replaces==='hobgoblin' &&
        ne.replaces==='shaman' && Array.isArray(dk.replaces) && dk.replaces[0]==='orc' && dk.replaces[1]==='captain' &&
        ph.replaces==='assassin';

      // --- 3) mix replacement: sample real floors around each minFloor ---
      const has = (fl, type) => {
        for(let s=1;s<=6;s++){
          window.reproFloor(s*31+fl, fl); floorNum = fl;
          if(enemies.some(e => e.type === type)) return true;
        }
        return false;
      };
      const anyOf = (fl, types) => types.some(t => has(fl, t));
      // skeleton takes the goblin slot at f10; before that goblins spawn, after that skeletons do
      out.goblinF9 = anyOf(9, ['grunt']);
      out.skelF10 = has(10, 'skeleton');
      out.noGoblinF10 = !anyOf(10, ['grunt']);
      out.noSkelF9 = !has(9, 'skeleton');
      // archer -> skeleton-archer at f12
      out.archerF11 = anyOf(11, ['archer']);
      out.saF12 = has(12, 'skeleton-archer');
      out.noArcherF12 = !anyOf(12, ['archer']);
      // hobgoblin -> skeleton-warrior at f13
      out.hobF12b = anyOf(12, ['hobgoblin']);
      out.swF13 = has(13, 'skeleton-warrior');
      out.noHobF13 = !anyOf(13, ['hobgoblin']);
      // shaman -> necromancer at f15
      out.shamanF14 = anyOf(14, ['shaman']);
      out.neF15 = has(15, 'necromancer');
      out.noShamanF15 = !anyOf(15, ['shaman']);
      // orc+captain -> death-knight (combined weight) at f16
      out.orcF15b = anyOf(15, ['orc','captain']);
      out.dkF16 = has(16, 'death-knight');
      out.noOrcF16 = !anyOf(16, ['orc','captain']);
      // assassin -> phantom at f17
      out.asF16b = anyOf(16, ['assassin']);
      out.phF17 = has(17, 'phantom');
      out.noAsF17 = !anyOf(17, ['assassin']);
      // no undead below their own minFloor
      out.earlyUndead = 0;
      for(const fl of [5,8,9,11,13,15]){
        for(let s=1;s<=4;s++){
          window.reproFloor(s*37+fl, fl); floorNum = fl;
          for(const e of enemies){
            const t = ETYPES[e.type];
            // steel-golem excluded: secret-nest spawns intentionally beat its
            // f18 roster minFloor from f14 (covered by stgF14/noStgF13 below)
            if(t && t.replaces && e.type !== 'skeleton' && e.type !== 'steel-golem' && fl < t.minFloor) out.earlyUndead++;
            if(e.type === 'skeleton' && fl < 10) out.earlyUndead++;
          }
        }
      }

      // --- 4) container ambush chain: imp -> assassin (f9) -> phantom (f17) ---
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
      out.mobF5 = mobOn(888, 5);
      out.mobF9 = mobOn(888, 9);
      out.mobF17 = mobOn(888, 17);

      // --- 5) necromancer summons: 3 skeletons max, respawn on death, leash to caster ---
      window.reproFloor(42, 15); floorNum = 15;
      enemies.length = 0; projectiles.length = 0;
      spawnEnemy('necromancer', player.x + 1, player.z);
      const necro = enemies[0];
      player.x += 30; // far away: nobody aggros or moves
      const aliveSummons = () => enemies.filter(e => e.owner === necro && e.state !== 'dead');
      for(let k = 0; k < 310; k++) updateEnemies(0.1);   // 31 simulated s -> 3 summons
      const after31 = aliveSummons();
      out.summonCount = after31.length;
      out.summonAllSkeleton = after31.every(e => e.type === 'skeleton');
      out.summonLeash = after31.every(e => e.hx === necro.hx && e.hz === necro.hz);
      out.summonHp = after31.every(e => e.hp === ETYPES.skeleton.hp);
      // kill one -> next timer tick refills the slot
      after31[0].state = 'dead';
      for(let k = 0; k < 110; k++) updateEnemies(0.1);   // 11 s -> one refill
      out.refillCount = aliveSummons().length;
      out.refillIsSkeleton = aliveSummons().every(e => e.type === 'skeleton');
      enemies.length = 0;
      player.x -= 30;

      // --- 5b) steel golem: replaces the stone golem in roster AND nests ---
      const sg = ETYPES['stone-golem'], stg = ETYPES['steel-golem'];
      out.sgStats = sg.name === 'Stone Golem' && sg.hp === 400 && sg.dmg === 160 && sg.minFloor === 10;
      out.stgStats = stg.hp === 700 && stg.dmg === 270 && stg.armor === 30 && stg.marmor === 25 &&
        stg.eva === 0 && stg.speed === 1.9 && stg.minFloor === 18 && stg.replaces === 'stone-golem' && !stg.ranged;
      out.stgXp = enemyXp('stone-golem') === 200 && enemyXp('steel-golem') === 350;
      const hasAny = (fl, types) => {
        for(let s=1;s<=6;s++){
          window.reproFloor(s*41+fl, fl); floorNum = fl;
          if(enemies.some(e => types.includes(e.type))) return true;
        }
        return false;
      };
      out.sgF17 = hasAny(17, ['stone-golem']);
      out.noSgF18 = !hasAny(18, ['stone-golem']);
      out.stgF18 = hasAny(18, ['steel-golem']);
      // nests gate the steel golem from its own minFloor-4 (f14) — below the
      // f18 roster takeover it can still appear via secret-chamber nests, so
      // scan more seeds (nest roll is 25% of chambers)
      const hasAnyMany = (fl, types, n) => {
        for(let s=1;s<=n;s++){
          window.reproFloor(s*41+fl, fl); floorNum = fl;
          if(enemies.some(e => types.includes(e.type))) return true;
        }
        return false;
      };
      out.stgF14 = hasAnyMany(14, ['steel-golem'], 40);
      out.noStgF13 = !hasAnyMany(13, ['steel-golem'], 40);
      // nests included: a steel golem must never appear below f14 (roster or nest)
      let stgEarly = 0;
      for(const fl of [6,8,10,12,13]){
        for(let s=1;s<=4;s++){
          window.reproFloor(s*53+fl, fl); floorNum = fl;
          for(const e of enemies) if(e.type === 'steel-golem') stgEarly++;
        }
      }
      out.stgEarly = stgEarly;

      // --- 6) bestiary icons for all undead + both golems draw without throwing ---
      out.icons = true;
      try {
        for(const k of ['skeleton','skeleton-archer','skeleton-warrior','necromancer','death-knight','phantom','stone-golem','steel-golem']){
          const u = enemyIcon(k);
          if(typeof u !== 'string' || u.indexOf('data:image/png') !== 0) out.icons = false;
        }
      } catch(err){ out.icons = false; }

      // --- 7) render smoke: undead bodies + labels survive the real frame loop ---
      window.reproFloor(42, 17); floorNum = 17;
      const e0 = enemies[0];
      player.x = e0.x + 1.5; player.z = e0.z;
      player.yaw = Math.atan2(-(e0.x - player.x), -(e0.z - player.z));
      spawnEnemy('skeleton', e0.x + 1.2, e0.z + 0.4);
      spawnEnemy('skeleton-archer', e0.x - 1.2, e0.z + 0.4);
      spawnEnemy('skeleton-warrior', e0.x, e0.z + 0.8);
      spawnEnemy('necromancer', e0.x - 0.4, e0.z + 1.0);
      spawnEnemy('death-knight', e0.x + 0.6, e0.z + 1.4);
      spawnEnemy('phantom', e0.x - 0.6, e0.z + 1.6);
      spawnEnemy('stone-golem', e0.x + 1.0, e0.z - 1.2);
      return new Promise(resolve => setTimeout(() => {
        paused = false;
        resolve(out);
      }, 400));
    }""")

    chk('skeleton: 150hp/60dmg eva 0.1, LV 10', res.get('skStats'))
    chk('skeleton archer: physical ranged eva 0.25, LV 12', res.get('saStats'))
    chk('skeleton warrior: 280hp/110dmg eva 0.1, LV 13', res.get('swStats'))
    chk('necromancer: 250hp/75 magic, LV 15, summon 10s/max 3', res.get('neStats'))
    chk('death knight: 450hp/200dmg armor 24, LV 16', res.get('dkStats'))
    chk('phantom: 240hp/150dmg eva 0.4 speed 3.6, LV 17', res.get('phStats'))
    chk('undead flat XP (85/95/155/280/270/255)', res.get('xpUndead'))
    chk('replaces fields wired (DK replaces orc+captain)', res.get('replaces'))
    chk('f9: goblins still spawn, no skeletons', res.get('goblinF9') and res.get('noSkelF9'))
    chk('f10: skeletons replace goblins', res.get('skelF10') and res.get('noGoblinF10'))
    chk('f11->f12: skeleton archer replaces goblin archer', res.get('archerF11') and res.get('saF12') and res.get('noArcherF12'))
    chk('f12->f13: skeleton warrior replaces hobgoblin', res.get('hobF12b') and res.get('swF13') and res.get('noHobF13'))
    chk('f14->f15: necromancer replaces shaman', res.get('shamanF14') and res.get('neF15') and res.get('noShamanF15'))
    chk('f15->f16: death knight replaces orc+captain', res.get('orcF15b') and res.get('dkF16') and res.get('noOrcF16'))
    chk('f16->f17: phantom replaces assassin', res.get('asF16b') and res.get('phF17') and res.get('noAsF17'))
    chk('no undead below their own minFloor', res.get('earlyUndead') == 0)
    chk('container chain: imp f5 / assassin f9 / phantom f17',
        res.get('mobF5') == 'imp' and res.get('mobF9') == 'assassin' and res.get('mobF17') == 'phantom')
    chk('necromancer: 3 summons, all skeletons, leashed, base HP',
        res.get('summonCount') == 3 and res.get('summonAllSkeleton') and
        res.get('summonLeash') and res.get('summonHp'))
    chk('necromancer: dead summon refills the slot', res.get('refillCount') == 3 and res.get('refillIsSkeleton'))
    chk('stone golem renamed, LV 10', res.get('sgStats'))
    chk('steel golem: 700hp/270dmg armor 30/marmor 25, LV 18', res.get('stgStats'))
    chk('golem XP: stone 200 / steel 350', res.get('stgXp'))
    chk('f17: stone golem still in roster', res.get('sgF17'))
    chk('f18: steel golem replaces stone golem in roster', res.get('noSgF18') and res.get('stgF18'))
    chk('nests roll the steel golem from f14 (minFloor-4)', res.get('stgF14') and res.get('noStgF13'))
    chk('no steel golem below f14 (nests included)', res.get('stgEarly') == 0)
    chk('bestiary icons draw for all undead + golems', res.get('icons'))
    chk('no page errors', not errs)

bad = [n for n, ok in checks if not ok]
for n, ok in checks: print(('PASS ' if ok else 'FAIL ') + n)
print(f"{len(checks)-len(bad)}/{len(checks)} PASS")
if errs: print('page errors:', errs)