
import pathlib
from playwright.sync_api import sync_playwright
url = (pathlib.Path(__file__).parent.parent / 'rogue.html').as_uri()
results = []
def check(name, cond, info=''):
    results.append((name, bool(cond), info))

JS = """()=>{
  const out={bad:[],n:0};
  const nameToP={}; POWERUPS.forEach(p=>nameToP[p.name]=p);
  // force the bug's precondition: every epic+legendary owned -> rolled epic/legendary pool always empty
  POWERUPS.forEach(p=>{ if(p.r==='epic'||p.r==='legendary') owned[p.id]=1; });
  for(let i=0;i<60;i++){
    openDraft();
    for(const c of document.querySelectorAll('#cards .card')){
      out.n++;
      const rn=c.querySelector('.rn').textContent.trim().toUpperCase();
      const nm=c.querySelector('.pn').textContent.trim();
      const p=nameToP[nm];
      if(!p){ out.bad.push('unknown power '+nm); continue; }
      if(rn!==p.r.toUpperCase()) out.bad.push(nm+': shown '+rn+' actual '+p.r);
      if(p.r==='epic'||p.r==='legendary') out.bad.push('owned '+p.r+' leaked: '+nm);
    }
    document.getElementById('chestOv').classList.add('hidden');
  }
  // reset owned, run again in the normal case
  POWERUPS.forEach(p=>owned[p.id]=0);
  floorNum=10;
  for(let i=0;i<60;i++){
    openDraft();
    for(const c of document.querySelectorAll('#cards .card')){
      out.n++;
      const rn=c.querySelector('.rn').textContent.trim().toUpperCase();
      const p=nameToP[c.querySelector('.pn').textContent.trim()];
      if(rn!==p.r.toUpperCase()) out.bad.push('normal '+p.name+': shown '+rn+' actual '+p.r);
    }
    document.getElementById('chestOv').classList.add('hidden');
  }
  out.ownedBlocked = POWERUPS.filter(p=>(p.r==='epic'||p.r==='legendary'))
    .every(p=>!(POWERUPS.filter(q=>q.r===p.r).length && false));
  return out;
}"""

with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width':960,'height':600})
    errs=[]
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url); pg.wait_for_timeout(1000)
    pg.evaluate("startGame&&startGame()"); pg.wait_for_timeout(400)
    out = pg.evaluate(JS)
    check('no page errors', not errs, ';'.join(errs[:2]))
    check('cards checked', out['n']>=100, str(out['n']))
    check('every card shows its TRUE rarity', not out['bad'], ';'.join(out['bad'][:5]))
    b.close()

ok=True
for name,cond,info in results:
    print(('PASS ' if cond else 'FAIL ')+name+(('  '+info) if info and not cond else ''))
    ok &= cond
print('ALL OK' if ok else 'FAILURES')
