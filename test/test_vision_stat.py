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
      // --- stat exists with proper baseline ---
      out.baseVision = BASE_VISION;
      out.defaultStat = player.vision;
      player.yaw=0;
      const px=player.x, pz=player.z;
      // --- cone reach follows the stat ---
      out.fwd7_base = inPlayerVision(px,pz-7);       // 7 > 6.5: out of range at base
      player.vision=9;
      out.fwd7_boosted = inPlayerVision(px,pz-7);    // in range now
      out.fwd95_boosted= inPlayerVision(px,pz-9.5);  // still capped by stat
      player.vision=BASE_VISION;
      out.fwd7_restored= inPlayerVision(px,pz-7);
      out.backStillBlocked = inPlayerVision(px,pz+3);// 90deg cone untouched

      // --- power-ups ---
      const hawk=POWERUPS.find(p=>p.id==='hawk'), fs=POWERUPS.find(p=>p.id==='farsee');
      out.hawkExists=!!hawk; out.farseeExists=!!fs;
      out.hawkIcon=(()=>{try{return !!puIcon('hawk')}catch(e){return 'ERR:'+e}})();
      out.farseeIcon=(()=>{try{return !!puIcon('farsee')}catch(e){return 'ERR:'+e}})();
      out.visIcon=!!SI.vis;
      out.hawkDescResolves = dico(hawk.desc).indexOf('{vis}')<0;
      const v0=player.vision; hawk.f(); out.hawkDelta=+(player.vision-v0).toFixed(2);
      fs.f(); out.farseeDelta=+(player.vision-v0).toFixed(2);

      // --- gear: recalc delta bookkeeping ---
      player.vision=BASE_VISION; recalcEquipment(true);
      inventory.helmet='watchhelm'; recalcEquipment(false);
      out.helmetVision=player.vision;                // 5+1
      inventory.helmet=null; recalcEquipment(false);
      out.helmetUnequipVision=player.vision;         // back to 5
      inventory.helmet='huntvisor'; recalcEquipment(false);
      out.huntvisorVision=player.vision;             // +1.5
      out.statLine = itemStatLines(ITEMS.farsight).join('|');
      out.itemIcons = !!(itemIcon('eagleye')&&itemIcon('farsight'));
      inventory.helmet=null; recalcEquipment(false);

      // --- reset restores baseline ---
      player.vision=12; resetPlayerStats();
      out.resetVision=player.vision;

      // --- explore scan box follows the stat ---
      // find a floor cell with 8+ consecutive floor cells ahead in -Z (straight corridor)
      let spot=null;
      for(let j=10;j<GH-2&&!spot;j++)for(let i=1;i<GW-1;i++){
        if(grid[j*GW+i]!==0)continue;
        let clear=true;
        for(let k=1;k<=8;k++) if(grid[(j-k)*GW+i]!==0){clear=false;break;}
        if(clear){spot={i,j};break;}
      }
      if(spot){
        const {i,j}=spot;
        player.x=i+0.5; player.z=j+0.5; player.yaw=0; // forward = -Z
        explored.fill(0);
        const vr=Math.ceil(player.vision)+1;
        for(let jj=Math.max(0,j-vr);jj<Math.min(GH,j+vr+1);jj++)
          for(let ii=Math.max(0,i-vr);ii<Math.min(GW,i+vr+1);ii++)
            if(inPlayerVision(ii+0.5,jj+0.5)&&losToCell(ii,jj))explored[jj*GW+ii]=1;
        const d8=[i+0.5,j-8+0.5];
        out.base8Hidden = explored[(j-8)*GW+i]===0;                 // beyond 5 at base
        player.vision=10;
        explored.fill(0);
        const vr2=Math.ceil(player.vision)+1;
        for(let jj=Math.max(0,j-vr2);jj<Math.min(GH,j+vr2+1);jj++)
          for(let ii=Math.max(0,i-vr2);ii<Math.min(GW,i+vr2+1);ii++)
            if(inPlayerVision(ii+0.5,jj+0.5)&&losToCell(ii,jj))explored[jj*GW+ii]=1;
        out.vision10_reaches8 = explored[(j-8)*GW+i]===1;           // stat extends discovery
        out.vision10_capsAt10 = explored[(j-11)*GW+i]===0 || (j-11)<0 ? 'n/a/edge' : explored[(j-11)*GW+i]===0;
        player.vision=BASE_VISION;
      } else out.explore='no straight corridor found';

      // --- player card shows the stat ---
      renderPlayerCard();
      out.cardHasVision = document.getElementById('pcWrap').innerHTML.indexOf('VISION')>=0;
      return out;
    }""")
    print(json.dumps(res,indent=1))
    print("pageerrors:", errs)
    okTrue=['fwd7_boosted','hawkExists','farseeExists','hawkIcon','farseeIcon',
            'hawkDescResolves','itemIcons','base8Hidden','vision10_reaches8','cardHasVision']
    okFalse=['fwd7_base','fwd95_boosted','fwd7_restored','backStillBlocked']
    bad=[k for k in okTrue if not res.get(k)]+[k for k in okFalse if res.get(k) is not False]
    for k,v in (('defaultStat',5),('hawkDelta',1.5),('farseeDelta',4),('helmetVision',6),
                ('helmetUnequipVision',5),('huntvisorVision',6.5),('resetVision',5)):
        if res.get(k)!=v: bad.append(k)
    if errs: bad.append('pageerrors:'+str(errs))
    print("FAILURES:", bad if bad else "none")
    b.close()
