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
      // a brute on floor 10 used to be 140*(1+0.05*7)=189 hp — now it must be 140
      window.reproFloor(42, 10); floorNum = 10;
      const br = enemies.find(e => e.type === 'brute');
      out.bruteHp10 = br ? br.hp : -1;
      out.bruteHpIsBase = br ? br.hp === ETYPES.brute.hp : false;

      // --- 2) spawnEnemy: level = the type's minFloor ---
      enemies.length = 0;
      spawnEnemy('grunt', 2.5, 2.5);
      out.lvParam = enemies[0].lv === (ETYPES.grunt.minFloor||1) && enemies[0].hp === ETYPES.grunt.hp;
      spawnEnemy('golem', 3.5, 2.5);       // golem carries its own minFloor 6
      out.lvFallback = enemies[enemies.length-1].lv === ETYPES.golem.minFloor;
      enemies.length = 0;

      // --- 3) name+level label texture: cached, drawn, contains ink ---
      const t1 = enemyLabelTex('golem', 6);
      out.labelCached = enemyLabelTex('golem', 6) === t1;
      out.labelDistinct = enemyLabelTex('golem', 7) !== t1;
      const cv = t1._cv;
      out.labelCanvas = !!cv && cv.width > 40 && cv.height > 16;
      let ink = 0;
      {
        const d = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data;
        for(let i = 3; i < d.length; i += 4) if(d[i] > 40) ink++;
      }
      out.labelHasInk = ink > 200;         // real glyphs, not a blank canvas
      out.labelAspect = t1._lw / t1._lh;   // wide billboard

      // --- 4) the sprite pass actually requests labels while enemies are on screen ---
      window.reproFloor(42, 1); floorNum = 1;
      // put the player next to the first enemy, facing it
      const e0 = enemies[0];
      player.x = e0.x + 1.5; player.z = e0.z;
      player.yaw = Math.atan2(-(e0.x - player.x), -(e0.z - player.z));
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
    chk('brute on floor 10 has base HP', res.get('bruteHpIsBase'))
    chk('spawnEnemy sets lv = type minFloor', res.get('lvParam'))
    chk('lv is per-type (golem = minFloor 6)', res.get('lvFallback'))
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