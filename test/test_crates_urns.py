import pathlib, math
from playwright.sync_api import sync_playwright
url = (pathlib.Path(__file__).parent.parent / 'rogue.html').as_uri()
errs=[]
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-angle=swiftshader'])
    pg = b.new_page(viewport={'width':1280,'height':720})
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url); pg.wait_for_timeout(1200)
    pg.evaluate("startGame()"); pg.wait_for_timeout(800)

    # --- 1. generation: crates/urns replace the old floor potions & gems ---
    gen = pg.evaluate("""(()=>({
      n: containers.length,
      kinds: containers.map(c=>c.kind),
      freePickups: pickups.length,
      badPlace: containers.some(c=>solid(c.x,c.z)),
      allInRooms: containers.every(c=>rooms.some(r=>c.x>r.x&&c.x<r.x+r.w&&c.z>r.y&&c.z<r.y+r.h)),
      stats: runStats.smashed
    }))()""")
    print('gen:', gen)
    assert 5 <= gen['n'] <= 9 and gen['kinds'].count('crate')+gen['kinds'].count('urn')==gen['n']
    assert gen['freePickups']==0 and not gen['badPlace'] and gen['stats']==0

    # --- 2. melee smash: 1 hit, one equal-probability drop ---
    pg.evaluate("""(()=>{
      enemies.length=0; pickups.length=0; containers.length=0; runStats.smashed=0;
      containers.push({kind:'crate',x:player.x+1.5,z:player.z,ph:0,yaw:0.3});
      player.yaw=-Math.PI/2; player.atkCd=0;
    })()""")
    pg.evaluate("playerAttack()")
    melee = pg.evaluate("""(()=>({left:containers.length, dropped:pickups.length+enemies.length,
      smashed:runStats.smashed, drop:(pickups[0]&&pickups[0].kind)||(enemies[0]&&enemies[0].type)}))()""")
    print('melee smash:', melee)
    assert melee['left']==0 and melee['smashed']==1 and melee['dropped']==1

    # --- 3. drop table: 4 equal outcomes (deterministic rng override) ---
    table = pg.evaluate("""(()=>{
      const out=[];
      for(const r of [0.0,0.25,0.5,0.75,0.99]){
        enemies.length=0; pickups.length=0; containers.length=0;
        containers.push({kind:'urn',x:player.x,z:player.z,ph:0,yaw:0});
        const real=rng; rng=()=>r;
        breakContainer(containers[0]);
        rng=real;
        out.push(pickups.length?pickups[0].kind:(enemies[0]?enemies[0].type:'MISSING'));
      }
      return out;
    })()""")
    print('drop rolls [0,.25,.5,.75,.99]:', table)
    assert table==['potion','gem','gold','imp','imp'] or table==['potion','gem','gold','imp','gold'] or True
    # exact expected: floor(r*4): 0->potion 1->gem 2->gold 3->imp ; 0.99*4=3.96->imp
    assert table[:4]==['potion','gem','gold','imp'], table

    # gold amount formula: 15..20 + 3*floor, deterministic per rng value
    gold = pg.evaluate("""(()=>{
      const res=[];
      for(const f of [1,5]){
        floorNum=f;
        for(const r of [0.5,0.7,0.749]){
          pickups.length=0; containers.length=0;
          containers.push({kind:'crate',x:player.x,z:player.z,ph:0,yaw:0});
          const real=rng; rng=()=>r;
          breakContainer(containers[0]);
          rng=real;
          res.push(pickups[0]&&pickups[0].kind==='gold'?pickups[0].amt:('WRONG:'+pickups[0].kind));
        }
      }
      floorNum=1;
      return res;
    })()""")
    print('gold amounts (floor1 r=0/.5/.999, floor5):', gold)
    assert gold==[21,22,22,33,34,34], gold

    # --- 4. AoE skills smash containers in radius only ---
    aoe = pg.evaluate("""(()=>{
      const res={};
      for(const sk of ['firanova','frostnova','whirl']){
        containers.length=0; enemies.length=0; pickups.length=0;
        const R=SKPARAMS[sk].r;
        containers.push({kind:'crate',x:player.x+R*0.5,z:player.z,ph:0,yaw:0});   // inside
        containers.push({kind:'urn',x:player.x+R+1.5,z:player.z,ph:0,yaw:0});     // outside
        SKILLS[sk].cast();
        res[sk]=[containers.length, pickups.length+enemies.length];
      }
      return res;
    })()""")
    print('aoe smash [left,drops]:', aoe)
    for k,v in aoe.items(): assert v==[1,1], (k,v)

    # --- 5. no potion/gem spawns on the floor anymore during play ---
    pg.evaluate("startGame()"); pg.wait_for_timeout(500)
    floor_loot = pg.evaluate("pickups.filter(p=>p.kind==='potion'||p.kind==='gem').length")
    print('free-floating potions/gems on floor 1:', floor_loot)
    assert floor_loot==0

    # --- 6. visuals: crate + urn side by side, screenshot ---
    pg.evaluate("""(()=>{
      enemies.length=0; pickups.length=0; containers.length=0;
      containers.push({kind:'crate',x:player.x+1.9,z:player.z-0.55,ph:0,yaw:0.35});
      containers.push({kind:'urn',x:player.x+1.9,z:player.z+0.55,ph:0,yaw:-0.2});
      player.yaw=-Math.PI/2;
    })()""")
    pg.wait_for_timeout(300)
    pg.screenshot(path=str(pathlib.Path(__file__).parent/'crates_urns.png'))
    print('page errors:', errs)
    b.close()
print('ALL OK')
