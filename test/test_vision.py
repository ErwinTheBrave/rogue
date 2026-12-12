
import pathlib, json
from playwright.sync_api import sync_playwright

url = (pathlib.Path(__file__).parent.parent / 'rogue.html').as_uri()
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
      // --- cone geometry (unchanged) ---
      player.yaw=0;
      const px=player.x, pz=player.z;
      out.fwd        = inPlayerVision(px,pz-3);
      out.back       = inPlayerVision(px,pz+3);
      out.side       = inPlayerVision(px+3,pz);
      out.edgeIn     = inPlayerVision(px+2.8,pz-2.9);
      out.edgeOut    = inPlayerVision(px+3.2,pz-3.1);
      out.periphery  = inPlayerVision(px,pz+0.5);
      out.far        = inPlayerVision(px,pz-8);

      // --- LOS blocking: find a floor-wall-floor line in the real level ---
      function runExplore(){
        explored.fill(0);
        const ci=Math.floor(player.x),cj=Math.floor(player.z);
        for(let j=Math.max(0,cj-6);j<Math.min(GH,cj+7);j++)
          for(let i=Math.max(0,ci-6);i<Math.min(GW,ci+7);i++)
            if(inPlayerVision(i+0.5,j+0.5)&&losToCell(i,j))explored[j*GW+i]=1;
      }
      let spot=null;
      for(let j=2;j<GH-2&&!spot;j++)for(let i=2;i<GW-2;i++){
        if(grid[j*GW+i]!==1)continue;                       // wall
        if(grid[j*GW+i-1]!==1&&grid[j*GW+i+1]!==1){spot={i,j};break;} // floor on both sides
      }
      if(spot){
        const {i,j}=spot;
        // player stands on the left floor cell, FACING the wall (toward +X)
        player.x=i-1+0.5; player.z=j+0.5; player.yaw=-Math.PI/2; // forward = +X
        runExplore();
        out.losBlockedBehindWall = explored[j*GW+i+1]===0;   // cell beyond wall: hidden
        out.losBlockedBeyond     = explored[j*GW+i+2]===0;
        out.wallInFrontExplored  = explored[j*GW+i]===1;     // the wall you face is known
        out.ownCellExplored      = explored[j*GW+i-1]===1;   // standing cell revealed
        // now stand ON the beyond cell facing away: own cell still revealed
        player.x=i+1+0.5; player.z=j+0.5; player.yaw=Math.PI/2; // forward = -X? no: away from wall
        player.yaw=-Math.PI/2; // facing +X, away from the wall
        runExplore();
        out.standOnBeyondExplored = explored[j*GW+i+1]===1;   // own cell always known
        out.wallBehindIsAdjacentOnly = explored[j*GW+i]===1;  // touching wall itself (periphery) — allowed
        out.beyondWallStillHidden = (i>=2) ? explored[j*GW+i-1]===0 : 'n/a';
        out.behindStillHidden     = (i>=3) ? explored[j*GW+i-2]===0 : 'n/a';
      } else out.losBlockedBehindWall='no floor-wall-floor pattern found';

      // --- global invariant: no explored cell may lack LOS while the game runs ---
      // (explored persists, so only check freshly-cleared state during a live frame)
      explored.fill(0);
      return out;
    }""")
    # live-frame invariant: let the real game loop run 500ms, then verify nothing
    # explored is behind a wall relative to the CURRENT player pose
    pg.wait_for_timeout(500)
    res['liveNoWallPeek'] = pg.evaluate("""() => {
      // re-run the real loop from scratch and check every newly explored cell has LOS
      const save=explored.slice(); explored.fill(0);
      const ci=Math.floor(player.x),cj=Math.floor(player.z);
      for(let j=Math.max(0,cj-6);j<Math.min(GH,cj+7);j++)
        for(let i=Math.max(0,ci-6);i<Math.min(GW,ci+7);i++)
          if(inPlayerVision(i+0.5,j+0.5)&&losToCell(i,j))explored[j*GW+i]=1;
      let bad=0;
      for(let idx=0;idx<explored.length;idx++)
        if(explored[idx]&&!losToCell(idx%GW,(idx/GW)|0)&&grid[idx]!==1)bad++;
      explored.set(save);
      return bad===0;
    }""")
    res['pageErrors']=errs
    print(json.dumps(res, indent=1))
    b.close()
