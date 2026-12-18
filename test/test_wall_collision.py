# headless regression test: nothing may end up (or spawn) inside solid geometry.
# Bug: enemies "got stuck in the walls" - three causes:
#   1) spawn placement used a fixed 0.35 clearance for every enemy, so wide bodies
#      (golem w=1.5) spawned half-buried in rock;
#   2) the "exactly on top" nudges were raw +=0.05 teleports with no wall check
#      (player x3, enemy x1) - they could bury an entity;
#   3) anything standing in a solid cell can NEVER move again (every free() check
#      fails) and there was no rescue - plus computeField() bailed out on a buried
#      player, leaving an all -1 field so every enemy beelined into walls.
import pathlib
from playwright.sync_api import sync_playwright

url = (pathlib.Path(__file__).parent.parent / 'rogue.html').as_uri()
results = []
def check(name, cond, info=''):
    results.append((name, bool(cond), info))

with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width':960,'height':600})
    errs=[]
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url); pg.wait_for_timeout(1000)
    pg.evaluate("startGame&&startGame()"); pg.wait_for_timeout(400)

    # 1) generation: no enemy body may overlap rock, and no center may be blocked
    gen = pg.evaluate("""()=>{
      let blocked=0, body=0, n=0, types={};
      for(let fl=1;fl<=60;fl++){
        genLevel(fl,(fl*7919)>>>0);
        for(const e of enemies){ n++; types[e.type]=1;
          if(!free(e.x,e.z,0.3))blocked++;
          if(!free(e.x,e.z,e.w/2))body++; }
      }
      return {n,blocked,body,types:Object.keys(types).length};
    }""")
    check('60 floors: every enemy spawns clear of rock (center AND own half-width)',
          gen['blocked']==0 and gen['body']==0 and gen['types']>=4, str(gen))

    # 2) spawn clearance is never less than the body half-width
    wide = pg.evaluate("""()=>{
      let worst=99,tot=0;
      for(let fl=1;fl<=40;fl++){ genLevel(fl,(fl*104729)>>>0);
        for(const e of enemies){ let clr=0; for(let k=0;k<=40;k++){const r=k*0.05; if(free(e.x,e.z,r))clr=r; else break;}
          worst=Math.min(worst, clr-e.w/2); tot++; } }
      return {worst:+worst.toFixed(3),tot};
    }""")
    check('worst spawn clearance minus half-width is >= 0 (no burial)', wide['worst']>=0, str(wide))

    # 3) rescue: an enemy dropped into a solid cell is pulled out and can move again
    pg.evaluate("startGame()"); pg.wait_for_timeout(400)
    cell = pg.evaluate("""()=>{for(let j=1;j<GH-1;j++)for(let i=1;i<GW-1;i++){
        if(grid[j*GW+i]!==1)continue;
        if(grid[j*GW+i+1]===0||grid[j*GW+i-1]===0||grid[(j+1)*GW+i]===0||grid[(j-1)*GW+i]===0)return {x:i+0.5,z:j+0.5};}
        return null;}""")
    pg.evaluate("(c)=>{enemies.length=0; spawnEnemy('golem',c.x,c.z,floorNum); enemies[0].state='chase';}", cell)
    pg.wait_for_timeout(300)
    st = pg.evaluate("()=>{const e=enemies[0]; return {inRock:inRock(e), free:free(e.x,e.z,0.3), canMove:[...Array(8).keys()].some(k=>free(e.x+Math.cos(k*0.785)*0.25,e.z+Math.sin(k*0.785)*0.25,0.3))};}")
    check('enemy buried in rock is rescued to open ground and can move again',
          not st['inRock'] and st['free'] and st['canMove'], str(st))

    # 4) rescue: a buried player is pulled out AND the flow field stays populated
    pg.evaluate("(c)=>{player.x=c.x; player.z=c.z;}", cell)
    pg.wait_for_timeout(300)
    st = pg.evaluate("""()=>{let open=0; for(let i=0;i<field.length;i++) if(field[i]>=0) open++;
        return {inRock:inRock(player), reachable:open};}""")
    check('buried player is pulled out and computeField still seeds from open ground',
          not st['inRock'] and st['reachable']>50, str(st))

    # 5) the d==0 nudge never buries anyone: stand the player exactly on an enemy
    #    near rock and let both collision passes run
    pg.evaluate("startGame()"); pg.wait_for_timeout(400)
    pg.evaluate("window.__god=setInterval(()=>{player.hp=player.maxhp;player.invuln=99;},50)")
    nudged = pg.evaluate("""()=>{
      let tries=0, buried=0;
      for(let k=0;k<40;k++){
        let s=null;
        for(let t=0;t<4000&&!s;t++){
          const x=1+Math.random()*(GW-2), z=1+Math.random()*(GH-2);
          if(free(x,z,0.32)&&free(x,z,0.6)) s={x,z};
        }
        if(!s)continue;
        enemies.length=0; player.x=s.x; player.z=s.z;
        spawnEnemy('grunt',s.x,s.z,1,1); enemies[0].state='chase';   // d = 0 exactly
        updatePlayer(0.016); updateEnemies(0.016);
        tries++;
        if(inRock(player)||enemies.some(e=>inRock(e)))buried++;
      }
      return {tries,buried};
    }""")
    check('40 exact-overlap nudges next to rock: nobody ends up inside geometry',
          nudged['tries']>20 and nudged['buried']==0, str(nudged))

    # 6) long random session: the invariant holds throughout
    bad=0; samples=0
    for step in range(60):
        pg.evaluate("()=>{for(const k in keys)keys[k]=false;const ks=['KeyW','KeyA','KeyS','KeyD'];keys[ks[(Math.random()*4)|0]]=true;if(Math.random()<0.3)player.yaw+=Math.random()*2-1;}")
        if step%20==19:
            pg.evaluate("()=>{const live=enemies.filter(e=>e.state!=='dead'); if(live.length){const e=live[(Math.random()*live.length)|0]; player.x=e.x; player.z=e.z;}}")
        pg.wait_for_timeout(200)
        r = pg.evaluate("()=>({b:enemies.filter(e=>e.state!=='dead'&&inRock(e)).length, p:inRock(player)?1:0})")
        bad += r['b'] + r['p']; samples += 1
    check('random play + teleport-onto-enemy: no enemy or the player is ever in rock',
          bad==0, "bad=%d over %d samples" % (bad, samples))

    check('zero page errors', not errs, str(errs[:3]))

    fails=[r for r in results if not r[1]]
    for n,ok,info in results:
        print(('PASS' if ok else 'FAIL'), n, info if not ok or info else '')
    print('---', len(results)-len(fails), '/', len(results), 'passed')
    b.close()
    raise SystemExit(1 if fails else 0)
