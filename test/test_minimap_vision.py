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
      paused = true;                       // freeze simulation; drawMinimap still callable
      const savedEnemies = enemies.slice();
      enemies.length = 0;                  // only our fake enemies matter

      const S = mapCv.width / GW;
      function px(x, z){ const d = mapCtx.getImageData(Math.round(x*S), Math.round(z*S), 1, 1).data; return [d[0],d[1],d[2]]; }
      const RED = [224,48,48];
      const isRed = c => Math.abs(c[0]-RED[0])<12 && Math.abs(c[1]-RED[1])<12 && Math.abs(c[2]-RED[2])<12;

      // find floor cell + cardinal dir with 4 free cells ahead (dir vectors: -Z,+X,+Z,-X)
      const DIRS = [[0,-1],[1,0],[0,1],[-1,0]];
      const YAW  = [0, -Math.PI/2, Math.PI, Math.PI/2]; // forward = (-sin,-cos) matches DIRS
      let P = null;
      outer:
      for(let j=2;j<GH-2;j++) for(let i=2;i<GW-2;i++){
        if(grid[j*GW+i]===1) continue;
        for(let k=0;k<4;k++){
          const [dx,dz]=DIRS[k];
          let ok=true;
          for(let s=1;s<=4;s++) if(grid[(j+dz*s)*GW+(i+dx*s)]===1){ok=false;break;}
          if(ok){ P={i,j,k}; break outer; }
        }
      }
      out.foundSpot = !!P;
      if(!P){ return out; }
      const [fdx,fdz] = DIRS[P.k], [bdx,bdz] = [-DIRS[P.k][0],-DIRS[P.k][1]];
      // perpendicular dirs
      const perp1 = [fdz,fdx], perp2 = [-fdz,-fdx];

      player.x = P.i+0.5; player.z = P.j+0.5; player.yaw = YAW[P.k];
      player.vision = 6.5;

      // reveal cone cells (same scan as updatePlayer)
      const ci=Math.floor(player.x),cj=Math.floor(player.z);
      const vr=Math.ceil(player.vision)+1;
      for(let j=Math.max(0,cj-vr);j<Math.min(GH,cj+vr+1);j++)
        for(let i=Math.max(0,ci-vr);i<Math.min(GW,ci+vr+1);i++)
          if(inPlayerVision(i+0.5,j+0.5)&&losToCell(i,j)) explored[j*GW+i]=1;
      // force-explore the control cells so only the CONE rule can hide them
      function forceExp(i,j){ if(i>=0&&j>=0&&i<GW&&j<GH) explored[j*GW+i]=1; }
      const behind=[P.i+bdx*2, P.j+bdz*2];
      const side  =[P.i+perp1[0]*2, P.j+perp1[1]*2];
      forceExp(behind[0],behind[1]); forceExp(side[0],side[1]);

      function fakeEnemy(x,z){ const e={type:'rat',x,z,hp:1,maxhp:1,state:'idle'}; enemies.push(e); return e; }
      function clearFakes(){ enemies.length=0; }

      // 1) enemy IN cone (2 ahead) -> red dot
      clearFakes(); fakeEnemy(P.i+fdx*2+0.5, P.j+fdz*2+0.5);
      drawMinimap();
      out.dotInCone = isRed(px(P.i+fdx*2+0.5, P.j+fdz*2+0.5));
      out.coneCellExplored = explored[(P.j+fdz*2)*GW+(P.i+fdx*2)]===1;

      // 2) enemy BEHIND (explored) -> no dot
      clearFakes(); fakeEnemy(behind[0]+0.5, behind[1]+0.5);
      drawMinimap();
      out.noDotBehind = !isRed(px(behind[0]+0.5, behind[1]+0.5));
      out.behindInConeFalse = !inPlayerVision(behind[0]+0.5, behind[1]+0.5);

      // 3) enemy SIDE (explored) -> no dot
      clearFakes(); fakeEnemy(side[0]+0.5, side[1]+0.5);
      drawMinimap();
      out.noDotSide = !isRed(px(side[0]+0.5, side[1]+0.5));

      // 4) cone wedge is drawn: spy on arc() for a radius == player.vision*S
      clearFakes();
      const arcs=[]; const origArc = mapCtx.arc.bind(mapCtx);
      mapCtx.arc = function(x,y,r,a0,a1,ccw){ arcs.push([r,a0,a1]); return origArc(x,y,r,a0,a1,ccw); };
      drawMinimap();
      mapCtx.arc = origArc;
      out.wedgeAtVision = arcs.some(([r,a0,a1]) =>
        Math.abs(r - player.vision*S) < 0.5 &&
        Math.abs((a1-a0) - Math.PI/2) < 0.01);

      // 5) wedge follows the vision stat
      player.vision = 10;
      const arcs2=[]; const origArc2 = mapCtx.arc.bind(mapCtx);
      mapCtx.arc = function(x,y,r,a0,a1,ccw){ arcs2.push(r); return origArc2(x,y,r,a0,a1,ccw); };
      drawMinimap();
      mapCtx.arc = origArc2;
      out.wedgeFollowsStat = arcs2.some(r => Math.abs(r - 10*S) < 0.5);
      player.vision = 6.5;

      // 6) enemy inside cone but BEHIND A WALL -> no dot (LOS rule)
      let spot=null;
      for(let j=2;j<GH-2&&!spot;j++) for(let i=2;i<GW-3;i++){
        if(grid[j*GW+i]!==1) continue;
        if(grid[j*GW+i-1]!==1 && grid[j*GW+i+1]!==1 && grid[j*GW+i+2]!==1){ spot={i,j}; break; }
      }
      if(spot){
        const {i,j}=spot;
        player.x=i-1+0.5; player.z=j+0.5; player.yaw=-Math.PI/2; // facing +X at the wall
        clearFakes(); fakeEnemy(i+2+0.5, j+0.5);                 // 2 cells beyond the wall, in-cone
        forceExp(i+2, j);
        out.walledEnemyInCone = inPlayerVision(i+2+0.5, j+0.5);
        drawMinimap();
        out.noDotWalled = !isRed(px(i+2+0.5, j+0.5));
        out.walledLosFalse = !losToCell(i+2, j);
      } else out.noDotWalled = 'no wall pattern';

      clearFakes();
      for(const e of savedEnemies) enemies.push(e);
      paused = false;
      return out;
    }""")

    chk('spot found', res.get('foundSpot'))
    chk('cone cell explored by scan', res.get('coneCellExplored'))
    chk('enemy IN cone gets a dot', res.get('dotInCone'))
    chk('no dot for enemy BEHIND player', res.get('noDotBehind'))
    chk('behind is outside cone (sanity)', res.get('behindInConeFalse'))
    chk('no dot for enemy to the SIDE', res.get('noDotSide'))
    chk('view-cone wedge drawn at vision radius', res.get('wedgeAtVision'))
    chk('wedge grows with vision stat', res.get('wedgeFollowsStat'))
    chk('walled enemy in cone: in-cone (sanity)', res.get('walledEnemyInCone'))
    chk('walled enemy in cone: LOS blocks (sanity)', res.get('walledLosFalse'))
    chk('no dot through wall', res.get('noDotWalled') is True)
    chk('no page errors', not errs)
    if errs: print('page errors:', errs[:3])

fails = 0
for name, ok in checks:
    print(('PASS' if ok else 'FAIL'), '-', name)
    fails += (not ok)
print('\n%d/%d passed' % (len(checks)-fails, len(checks)))
raise SystemExit(1 if fails else 0)
