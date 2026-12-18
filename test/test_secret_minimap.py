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
      const S = mapCv.width / GW;
      function px(x, z){ const d = mapCtx.getImageData(Math.round(x*S), Math.round(z*S), 1, 1).data; return [d[0],d[1],d[2]]; }
      // minimap palette: bg #050508, floor #23232e, wall #4a4a5c
      const FL=[35,35,46], WL=[74,74,92], WEDGE=[255,224,144];
      // the cone wedge paints over terrain: 0.13 alpha fill inside, 0.35 alpha
      // border stroke along its edges — accept base/fill/stroke/fill+stroke
      const match=(c,base,tol)=>{
        const variants=[base];
        for(const t of [0.13,0.35,1-(1-0.13)*(1-0.35)])
          variants.push(base.map((v,k)=>v*(1-t)+WEDGE[k]*t));
        return variants.some(v=>c.every((x,k)=>Math.abs(x-v[k])<=tol));
      };

      // find a floor with a secret chamber (reproFloor regenerates deterministically)
      let seed=0;
      for(seed=1;seed<=300;seed++){
        window.reproFloor(seed, 5);
        if(secretDoors.length) break;
      }
      out.seedFound = seed<=300 && secretDoors.length===1;
      if(!out.seedFound) return out;
      const d = secretDoors[0];
      const di=d.i, dj=d.j;
      out.reward=d.reward;
      out.doorMasked = secretCells[dj*GW+di]===1;

      // access cell = walkable neighbour of the door that is not a chamber cell
      let acc=null;
      for(const[ox,oz]of[[1,0],[-1,0],[0,1],[0,-1]]){
        const ni=di+ox,nj=dj+oz;
        if(grid[nj*GW+ni]!==0) continue;
        if(d.cells.includes(nj*GW+ni)) continue; // chamber side, not the access side
        acc={i:ni,j:nj};
      }
      out.hasAccess = !!acc;
      if(!acc) return out;

      // stand on the access cell facing the door head-on
      const adx=di-acc.i, adz=dj-acc.j; // door dir from access (unit, axis-aligned)
      player.x=acc.i+0.5; player.z=acc.j+0.5;
      player.yaw=Math.atan2(-adx,-adz);  // forward=(-sin,-cos) points at the door
      player.vision=6.5;
      out.facingDoor = inPlayerVision(di+0.5,dj+0.5);
      out.losToDoor = losToCell(di,dj);
      // sanity: the chamber interior itself is blocked by the closed door
      out.chamberBlocked = d.cells.every(c=>!losToCell(c%GW,(c/GW)|0));

      // ---- BUG CHECK 1: seeing the closed door must NOT reveal the room ----
      for(let k=0;k<secretCells.length;k++)secretSeen[k]=0;
      drawMinimap();
      let seenAny=0, wallPixel=0, blobCells=0;
      for(let k=0;k<secretCells.length;k++){
        if(!secretCells[k])continue;
        blobCells++;
        if(secretSeen[k])seenAny++;
        const i=k%GW,j=(k/GW)|0;
        if(match(px(i+0.5,j+0.5),WL,14))wallPixel++;
      }
      out.blobCells = blobCells;
      out.noSeenAfterDoorSight = seenAny===0;
      out.noWallPixelsWhileSealed = wallPixel===0;

      // ---- opening the door must reveal the chamber correctly ----
      openSecretDoor(d);
      out.doorOpened = d.opened===true;
      let chUnmasked=0, doorUnmasked=0, shellMaskedSeen=0;
      for(const c of d.cells)if(secretCells[c]===0)chUnmasked++;
      if(secretCells[dj*GW+di]===0)doorUnmasked=1;
      for(let k=0;k<secretCells.length;k++){
        if(secretCells[k]&&secretSeen[k])shellMaskedSeen++;
      }
      out.chamberUnmasked = chUnmasked===d.cells.length;   // 6 cells
      out.doorwayUnmasked = doorUnmasked===1;
      out.shellStaysMaskedButSeen = shellMaskedSeen>0;      // side/far bedrock

      // simulate discovery on the opened cells, then check the render.
      // the chamber's reward draws a marker over its cell (chest yellow /
      // portal cyan / golem nest orange dot) — allowed there, floor elsewhere
      explored[dj*GW+di]=1;
      for(const c of d.cells)explored[c]=1;
      drawMinimap();
      const MARKERS=[[255,217,74],[63,224,255],[255,144,32]]; // chest / portal / golem dot
      const isMark=c=>MARKERS.some(m=>{
        const variants=[m];
        for(const t of [0.13,0.35,1-(1-0.13)*(1-0.35)])
          variants.push(m.map((v,k)=>v*(1-t)+WEDGE[k]*t));
        return variants.some(v=>c.every((x,k)=>Math.abs(x-v[k])<=20));
      });
      let chFloor=0, doorFloor=0, shellWall=0, shellSeen=0;
      out.chBad=[];
      for(const c of d.cells){
        const col=px(c%GW+0.5,(c/GW|0)+0.5);
        if(match(col,FL,14)||isMark(col))chFloor++;
        else out.chBad.push([c%GW,(c/GW|0),col]);
      }
      out.doorCol = px(di+0.5,dj+0.5);
      if(match(out.doorCol,FL,14))doorFloor=1;
      out.shBad=[];
      for(let k=0;k<secretCells.length;k++){
        if(!secretCells[k])continue;
        shellSeen++;
        const col=px(k%GW+0.5,(k/GW|0)+0.5);
        if(match(col,WL,14))shellWall++;
        else out.shBad.push([k%GW,(k/GW|0),col,secretSeen[k]]);
      }
      out.shellTotal=shellSeen;
      out.chamberDrawnAsFloor = chFloor===d.cells.length;
      out.doorwayDrawnAsFloor = doorFloor===1;
      out.shellDrawnAsWall = shellSeen>0 && shellWall===shellSeen;

      paused = false;
      return out;
    }""")

    for k in ('reward','chBad','shBad','doorCol','shellTotal'): print('debug', k, res.get(k))
    chk('floor with a secret chamber found', res.get('seedFound'))
    chk('door cell is masked at gen', res.get('doorMasked'))
    chk('access cell found', res.get('hasAccess'))
    chk('player faces the closed door (in cone)', res.get('facingDoor'))
    chk('LOS reaches the closed door', res.get('losToDoor'))
    chk('chamber interior blocked by closed door (sanity)', res.get('chamberBlocked'))
    chk('blob has cells to reveal', res.get('blobCells', 0) > 0)
    chk('seeing the door reveals NOTHING (secretSeen)', res.get('noSeenAfterDoorSight'))
    chk('no room pixels while sealed', res.get('noWallPixelsWhileSealed'))
    chk('door opens', res.get('doorOpened'))
    chk('chamber cells unmasked on open', res.get('chamberUnmasked'))
    chk('doorway cell unmasked on open', res.get('doorwayUnmasked'))
    chk('remaining shell stays masked-but-seen', res.get('shellStaysMaskedButSeen'))
    chk('opened chamber drawn as floor', res.get('chamberDrawnAsFloor'))
    chk('opened doorway drawn as floor', res.get('doorwayDrawnAsFloor'))
    chk('opened chamber shell drawn as wall', res.get('shellDrawnAsWall'))
    chk('no page errors', not errs)
    if errs: print('page errors:', errs[:3])

fails = 0
for name, ok in checks:
    print(('PASS' if ok else 'FAIL'), '-', name)
    fails += (not ok)
print('\n%d/%d passed' % (len(checks)-fails, len(checks)))
raise SystemExit(1 if fails else 0)