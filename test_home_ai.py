"""Enemy home-leash AI test: run with the repo venv python (playwright installed).

Covers:
  1. spawn records home + home room
  2. idle -> chase when player is close
  3. chase -> return -> walks home -> idle when the player runs away
  4. mid-return reaggro at close range; getting hit always wakes it
  5. leash never cancels a windup attack in progress
  6. LOS-gated aggro: no line of sight + not "heard" -> stays idle
  7. pursuit timeout: chasing out of reach too long -> gives up, walks home
  8. home-radius leash: dragged too far from home -> return even with player adjacent
"""
import pathlib, json
from playwright.sync_api import sync_playwright

url = pathlib.Path('rogue.html').resolve().as_uri()

JS = r"""
(() => {
  const out = {};
  window.reproFloor(12345, 1);
  // find a walkable cell to seed the test enemy
  let cell = -1;
  for (let c = 0; c < GW * GH; c++) {
    if (grid[c] === 1) continue;
    const x = (c % GW) + 0.5, z = Math.floor(c / GW) + 0.5;
    if (Math.hypot(x - player.x, z - player.z) > 10) { cell = c; break; }
  }
  const ex = (cell % GW) + 0.5, ez = Math.floor(cell / GW) + 0.5;

  // 1) spawn records home + room
  spawnEnemy('grunt', ex, ez, 1, 1);
  const e = enemies[enemies.length - 1];
  out.spawnHomeRoom = !!e.room;
  out.home = [e.hx, e.hz];

  // 2) player far away -> stays idle; close -> chases
  player.x = ex > 20 ? 2.5 : GW - 2.5; player.z = 2.5;
  updateEnemies(0.016);
  out.stateFarStart = e.state;
  player.x = ex + 2; player.z = ez;          // close (also within ENEMY_HEAR)
  updateEnemies(0.016);
  out.stateAggro = e.state;

  // 3) player flees far -> return -> walks home -> idle
  player.x = ex > 20 ? 2.5 : GW - 2.5; player.z = 2.5;
  updateEnemies(0.016);
  out.stateAfterFlee = e.state;
  let steps = 0;
  while (e.state !== 'idle' && steps < 6000) { updateEnemies(0.016); steps++; }
  out.stepsToGoHome = steps;
  out.distToHome = +Math.hypot(e.hx - e.x, e.hz - e.z).toFixed(2);
  out.homeFieldsCache = homeFields.size;

  // 4) reaggro: dragged ~10 cells off (walkable), player flees, then pokes mid-return
  let off = -1;
  for (let c = 0; c < GW * GH; c++) {
    if (grid[c] === 1) continue;
    const x = (c % GW) + 0.5, z = Math.floor(c / GW) + 0.5;
    const dh = Math.hypot(x - ex, z - ez);
    if (dh > 8 && dh < 12) { off = c; break; }
  }
  e.x = (off % GW) + 0.5; e.z = Math.floor(off / GW) + 0.5;
  e.state = 'chase'; // simulate being dragged off mid-fight
  out.offHome = +Math.hypot(e.x - ex, e.z - ez).toFixed(1);
  player.x = ex > 20 ? 2.5 : GW - 2.5; player.z = 2.5;
  updateEnemies(0.016);
  out.stateFlee2 = e.state;
  // walk all the way home
  let steps2 = 0;
  while (e.state === 'return' && steps2 < 8000) { updateEnemies(0.016); steps2++; }
  out.walkHomeSteps = steps2;
  out.walkHomeEndState = e.state;
  out.walkHomeDist = +Math.hypot(e.hx - e.x, e.hz - e.z).toFixed(2);
  // poke it mid-return at close range -> reaggro
  e.x = (off % GW) + 0.5; e.z = Math.floor(off / GW) + 0.5;
  e.state = 'return';
  player.x = e.x + 5 < GW ? e.x + 5 : e.x - 5; player.z = e.z; // 5 < ENEMY_REAGGRO
  updateEnemies(0.016);
  out.stateAfterPoke = e.state;
  // getting hit while returning always wakes it
  e.state = 'return';
  damageEnemy(e, 1, false, 0, 0);
  out.stateAfterHitWhileReturning = e.state;

  // 5) mid-windup attack must not be cancelled by the leash
  e.hp = e.maxhp; e.state = 'chase'; e.atkCd = 0;
  player.x = e.x + 1; player.z = e.z;
  updateEnemies(0.016);
  out.windupKept = e.state; // 'windup' = attack started instead of fleeing

  // 6) LOS-gated aggro: player 4..15 away with NO line of sight -> stays idle
  e.x = ex; e.z = ez; e.state = 'idle'; e.hp = e.maxhp;
  let blind = -1;
  for (let c = 0; c < GW * GH; c++) {
    if (grid[c] === 1) continue;
    const x = (c % GW) + 0.5, z = Math.floor(c / GW) + 0.5;
    const d = Math.hypot(x - ex, z - ez);
    if (d > 4 && d < ENEMY_AGGRO && !losClear(x, z, ex, ez)) { blind = c; break; }
  }
  if (blind >= 0) {
    player.x = (blind % GW) + 0.5; player.z = Math.floor(blind / GW) + 0.5;
    out.blindDist = +Math.hypot(player.x - ex, player.z - ez).toFixed(1);
    updateEnemies(0.016);
    out.stateBlindAggro = e.state; // must stay 'idle'
    player.x = ex + 2; player.z = ez;  // close -> "heard" -> chases
    updateEnemies(0.016);
    out.stateCloseAggro = e.state;
  } else out.stateBlindAggro = 'no-blind-cell-found';

  // 7) pursuit timeout: chasing out of reach for ENEMY_PURSUIT s -> gives up.
  //    enemy stands mid-way from home so arrival doesn't mask the transition
  e.x = (off % GW) + 0.5; e.z = Math.floor(off / GW) + 0.5;
  e.state = 'chase'; e.chaseT = ENEMY_PURSUIT - 0.1;
  player.x = e.x + 9 < GW ? e.x + 9 : e.x - 9; player.z = e.z; // ~9 away: inside leash,
  //                                                               outside attack reach
  out.pursuitPlayerDist = +Math.hypot(player.x - e.x, player.z - e.z).toFixed(1);
  updateEnemies(0.2); // chaseT ticks past the limit
  out.statePursuitTimeout = e.state; // 'return'

  // 8) home-radius leash: >ENEMY_HOME_RADIUS from home ends the chase while kiting…
  let farCell = -1;
  for (let c = 0; c < GW * GH; c++) {
    if (grid[c] === 1) continue;
    const x = (c % GW) + 0.5, z = Math.floor(c / GW) + 0.5;
    if (Math.hypot(x - ex, z - ez) > ENEMY_HOME_RADIUS + 2) { farCell = c; break; }
  }
  if (farCell >= 0) {
    e.x = (farCell % GW) + 0.5; e.z = Math.floor(farCell / GW) + 0.5;
    out.dragDist = +Math.hypot(e.x - ex, e.z - ez).toFixed(1);
    e.state = 'chase'; e.chaseT = 0;
    player.x = e.x + 10 < GW ? e.x + 10 : e.x - 10; player.z = e.z; // kiting at ~10:
    //   inside leash(18) and reaggro(8), so ONLY home-radius can end this chase
    updateEnemies(0.016);
    out.stateHomeRadius = e.state; // 'return'
    // …but an adjacent player keeps the fight on (self-defense beats the leash)
    e.state = 'chase'; e.chaseT = 0;
    player.x = e.x + 1 < GW ? e.x + 1 : e.x - 1; player.z = e.z;
    updateEnemies(0.016);
    out.stateAdjacentFight = e.state; // 'chase' — it defends itself
  } else out.stateHomeRadius = 'no-far-cell-found';

  // 9) enemy/player collision: a chasing enemy stops at its contact radius and
  //    never walks into the player — but can still attack from the edge
  function openCell(){ // find a 5x5 fully open patch (room space for the test)
    for(let j=2;j<GH-2;j++)for(let i=2;i<GW-2;i++){
      let ok=true;
      for(let dj=-2;dj<=2&&ok;dj++)for(let di=-2;di<=2;di++)
        if(grid[(j+dj)*GW+(i+di)]===1){ok=false;break;}
      if(ok)return [i+0.5,j+0.5];
    }
    return null;
  }
  player.hp=player.maxhp; player.invuln=999;
  function contactTest(type){
    enemies.length=0; // clear leftovers so tests don't interfere
    const oc=openCell(); if(!oc)return 'no-open-cell';
    player.x=oc[0]; player.z=oc[1];
    computeField(); // the game loop refreshes this every 0.15 s; do it for the teleport
    spawnEnemy(type,oc[0]+2.0,oc[1],1,1); // inside the open patch (i+2), not in its wall
    const en=enemies[enemies.length-1];
    en.state='chase';
    let minD=1e9;
    for(let s=0;s<160;s++){
      updateEnemies(0.016);
      const d=Math.hypot(en.x-player.x,en.z-player.z);
      if(d<minD)minD=d;
    }
    const er=Math.max(0.3,Math.min(0.55,en.w*0.45));
    return {minD:+minD.toFixed(2), contact:+(er+0.32).toFixed(2),
            attacked:en.state==='windup'||en.atkCd>0};
  }
  out.gruntContact = contactTest('grunt');
  out.golemContact = contactTest('golem');

  // 10) an enemy overlapping the player (spawn/knockback edge case) gets pushed out
  spawnEnemy('imp',player.x,player.z,1,1);
  const ov=enemies[enemies.length-1];
  ov.state='idle';
  for(let s=0;s<5;s++)updateEnemies(0.016); // nudge tick + direct push-out
  out.overlapPushed=+Math.hypot(ov.x-player.x,ov.z-player.z).toFixed(2); // ~0.62 = imp contact
  player.invuln=0;

  // 11) mutual collision: enemies ALSO block the player — walking or dashing
  //     into a body stops at the contact radius (player never enters the body)
  enemies.length=0;
  const oc2=openCell(); if(!oc2)return out;
  player.x=oc2[0]; player.z=oc2[1];
  computeField();
  spawnEnemy('golem',oc2[0]+2.0,oc2[1],1,1);
  const go=enemies[enemies.length-1];
  go.state='chase';
  const goR=+contactR(go).toFixed(2);
  player.yaw=-Math.PI/2; // forward = +x, straight at the golem
  keys['KeyW']=true;
  let minD=1e9;
  for(let s=0;s<120;s++){updatePlayer(0.016);
    const d=Math.hypot(player.x-go.x,player.z-go.z); if(d<minD)minD=d;}
  out.playerBlockedWalk={minD:+minD.toFixed(2),contact:goR};
  // …and dashing is blocked too
  player.dashT=1.0; player.dashCd=0;
  let minD2=1e9;
  for(let s=0;s<40;s++){updatePlayer(0.016);
    const d=Math.hypot(player.x-go.x,player.z-go.z); if(d<minD2)minD2=d;}
  out.playerBlockedDash={minD:+minD2.toFixed(2),contact:goR};
  keys['KeyW']=false;
  enemies.length=0;

  return out;
})()
"""

with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 1280, 'height': 720})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url)
    pg.wait_for_timeout(800)
    res = pg.evaluate(JS)
    res['page_errors'] = errs
    print(json.dumps(res, indent=1))
    b.close()
