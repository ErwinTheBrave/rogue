import pathlib, json
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent  # repo root — this script lives in tools/
url = (ROOT / 'rogue.html').resolve().as_uri()
r = {}
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width':1280,'height':720})
    errs=[]
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url); pg.wait_for_timeout(1000)

    # 1) coverage: every slot x rarity has >= 2 items
    r['coverage'] = pg.evaluate("""
      (()=>{const S=['helmet','armor','gloves','boots','lhand','rhand','ring','amulet'];
      const R=['common','uncommon','magic','rare','epic','legendary'];const bad=[],cnt={};
      for(const s of S)for(const q of R){const n=Object.values(ITEMS).filter(i=>i.slot===s&&i.rarity===q).length;cnt[s+'/'+q]=n;if(n<2)bad.push(s+'/'+q+'='+n);}
      return {total:Object.keys(ITEMS).length,bad:bad};})()
    """)
    # 2) unique ids, no duplicate names, all stat keys known
    r['sanity'] = pg.evaluate("""
      (()=>{const keys=new Set(['name','slot','dmg','atkSpd','rarity','hp','dr','armor','crit','ls','spd','aspd','dmgPct','thorns','invuln','vis','kb','dashCd','skillCd','eva','hregen','mregen','mmax','critDmg','apierce','aoe','luck','price','twoh','desc']);
      const bad=[],names={};for(const[id,it]of Object.entries(ITEMS)){
        for(const k in it)if(!keys.has(k))bad.push(id+':'+k);
        names[it.name]=(names[it.name]||0)+1;}
      return {badKeys:bad,dupNames:Object.keys(names).filter(n=>names[n]>1)};})()
    """)
    pg.evaluate("startGame()"); pg.wait_for_timeout(600)

    # 3) chest drops: 3000 rolls, never empty, distribution sane
    r['drops'] = pg.evaluate("""
      (()=>{const cnt={none:0,skill:0,item:0};const byCombo={};let none=0;
      for(let i=0;i<3000;i++){const d=rollChestDrop(1);cnt[d.type]=(cnt[d.type]||0)+1;
        if(d.type==='item'){byCombo[ITEMS[d.id].slot+'/'+d.rar]=(byCombo[ITEMS[d.id].slot+'/'+d.rar]||0)+1;if(!byCombo)none++;}}
      return {cnt:cnt,combosHit:Object.keys(byCombo).length,minCombo:Math.min(...Object.values(byCombo))};})()
    """)

    # 4) equip a new item end-to-end + icon fallback renders (non-placeholder)
    r['equip'] = pg.evaluate("""
      (()=>{chestOpen=false;paused=false;
      const before=player.maxhp;
      const d=rollChestDrop(1);let tries=0;while(d.type!=='item'&&tries++<50){}
      // force a specific new item instead: Tortoise Shield (lhand, magic)
      equipItem('tortoise');
      const icon=itemIcon('tortoise');
      const lines=itemStatLines(ITEMS['tortoise']);
      return {hpGain:player.maxhp-before,inv:inventory.lhand,iconLen:icon.length,lines:lines};})()
    """)
    r['icons_all'] = pg.evaluate("Object.keys(ITEMS).every(id=>itemIcon(id).length>500)")

    # 5) evasion/skill cd gear: equip boots & ring from items.md, stats apply & revert on unequip
    r['eva_gear'] = pg.evaluate("""
      (()=>{const out={};
      const baseE=player.evasion, baseC=player.skillCdMul;
      equipItem('stalkers'); equipItem('kingseal');
      out.evasion=player.evasion; // 0.18 + 0.20 = 0.38
      inventory.boots=null; inventory.ring=null; recalcEquipment(false);
      out.evaBack=Math.abs(player.evasion-baseE)<1e-9;
      ITEMS['__t']={name:'t',slot:'amulet',rarity:'magic',skillCd:0.8};
      inventory.amulet='__t'; recalcEquipment(false);
      out.skillCdMul=player.skillCdMul; // base * 0.8
      inventory.amulet=null; delete ITEMS['__t']; recalcEquipment(false);
      out.cdBack=Math.abs(player.skillCdMul-baseC)<1e-9;
      out.lines=itemStatLines(ITEMS['westwind']).some(l=>l.includes('evasion'));
      return out;})()
    """)
    r['errors'] = errs
    b.close()
print(json.dumps(r, indent=1))
