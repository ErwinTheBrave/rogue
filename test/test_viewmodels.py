# headless test: per-item weapon & shield viewmodels
#  - every ITEMS rhand/lhand entry has a VM_ART/SH_VM descriptor
#  - each build produces a non-empty mesh and a distinct on-screen image
#  - no page errors during equip/unequip cycling
import pathlib
from playwright.sync_api import sync_playwright

root = pathlib.Path(__file__).parent.parent
url = (root / 'rogue.html').as_uri()
results, ok = {}, True
def check(name, cond, detail=''):
    global ok
    results[name] = (bool(cond), detail)
    ok = ok and bool(cond)

with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width':640,'height':480})
    errs=[]
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url)
    pg.wait_for_timeout(600)
    pg.evaluate("startGame&&startGame()")
    pg.wait_for_timeout(300)

    res = pg.evaluate("""() => {
      const W=640,H=480;
      const grab=(x0,x1)=>{render();const d=new Uint8Array(W*H*4);
        gl.readPixels(0,0,W,H,gl.RGBA,gl.UNSIGNED_BYTE,d);
        let sig=0,n=0;
        for(let y=0;y<H;y++)for(let x=x0;x<x1;x++){
          const i=(y*W+x)*4;
          sig=(sig*31+d[i]+d[i+1]*3+d[i+2]*7)|0; n++;
        }
        return sig;
      };
      // coverage: every equippable weapon/shield has a descriptor
      const rhand=Object.entries(ITEMS).filter(([id,it])=>it.slot==='rhand').map(([id])=>id);
      const lhand=Object.entries(ITEMS).filter(([id,it])=>it.slot==='lhand').map(([id])=>id);
      const covW=rhand.filter(id=>!VM_ART[id]);
      const covS=lhand.filter(id=>!SH_VM[id]);
      // weapon meshes: distinct rendered images (right half of screen)
      const sigs={},counts={},bad=[];
      inventory.lhand=null; inventory.rhand=null; vmBuiltFor=null;
      const baseR=grab((W*0.55)|0,W);
      for(const id of rhand){
        inventory.rhand=id; vmBuiltFor=null;
        const c=grab((W*0.55)|0,W);
        counts[id]=swordCount;
        if(swordCount<30)bad.push(id+':verts='+swordCount);
        const s=sigs[id];
        sigs[id]={sig:c,seen:s?s.sig:null};
        if(s&&s.sig===c)bad.push(id+':same-as-'+s.id);
      }
      // distinctness of all weapon signatures
      const seen=new Set(),dup=[];
      for(const[id,e]of Object.entries(sigs)){
        if(seen.has(e.sig))dup.push(id);
        seen.add(e.sig);
      }
      // bare hand must equal the no-weapon baseline
      inventory.rhand=null; vmBuiltFor=null;
      const bare=grab((W*0.55)|0,W)===baseR;
      // shield meshes: distinct rendered images (left half of screen)
      const ssigs={},sbad=[];
      inventory.lhand=null; shieldBuiltFor=null;
      for(const id of lhand){
        inventory.lhand=id; shieldBuiltFor=null;
        const c=grab(0,(W*0.45)|0);
        if(shieldCount<30)sbad.push(id+':verts='+shieldCount);
        const prev=ssigs[id];
        ssigs[id]=c;
        if(prev===c)sbad.push(id+':same-as-prev');
      }
      const sdup=[];
      for(const[id,s]of Object.entries(ssigs)){
        if(Object.entries(ssigs).filter(([,v])=>v===s).length>1&&!sseen.has(id)){/*dup*/}
      }
      const sv=new Set();
      for(const[id,s]of Object.entries(ssigs)){if(sv.has(s))sdup.push(id);sv.add(s);}
      inventory.lhand=null; inventory.rhand=null;
      return {rhand:rhand.length,lhand:lhand.length,covW,covS,bad,dup,bare,sbad,sdup,
              counts,shields:Object.keys(SH_VM).length};
    }""")

    check('all_rhand_have_models', not res['covW'], str(res['covW']))
    check('all_lhand_have_models', not res['covS'], str(res['covS']))
    check('weapon_meshes_nonempty', not res['bad'], str(res['bad']))
    check('weapons_render_distinct', not res['dup'], f"dups: {res['dup']}")
    check('bare_hands_draw_nothing', res['bare'])
    check('shield_meshes_nonempty', not res['sbad'], str(res['sbad']))
    check('shields_render_distinct', not res['sdup'], f"dups: {res['sdup']}")
    check('no_page_errors', not errs, str(errs[:3]))

    mn=min(res['counts'].values())
    check('min_weapon_verts>30', mn>30, f'min swordCount={mn}')

    b.close()

fails=[n for n,(o,d) in results.items() if not o]
for n,(o,d) in results.items():
    print(('PASS' if o else 'FAIL'), n, d if not o else '')
print('---')
print('ALL PASS' if ok else f'{len(fails)} FAILURES: {fails}')
raise SystemExit(0 if ok else 1)
