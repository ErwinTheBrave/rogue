# headless test for the stat "marmor" (magic armor): player + enemies, same x0.95/pt
# curve as armor, but it mitigates MAGICAL damage only (armor stays physical-only)
import pathlib, json
from playwright.sync_api import sync_playwright

url = (pathlib.Path(__file__).parent.parent / 'rogue.html').as_uri()
results = {}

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
      DIFF=DIFFS.normal; // dm=1 — isolate the curves

      // --- stat exists, baseline 0, survives a run reset ---
      out.baseMarmor = player.marmor;
      out.inPlayer = 'marmor' in player;
      player.marmor=7; player=makePlayer();
      out.afterReset = player.marmor;

      // --- player: magical parts take x0.95^marmor, physical parts untouched ---
      const hit=(parts)=>{ player.hp=1e6; player.invuln=0; player.evasion=0; player.armor=0; player.dr=0; player.thorns=0;
        hurtPlayer(parts,null); return Math.round(1e6-player.hp); };
      player.marmor=0;  out.magBase = hit([[100,'magical']]);          // 100
      player.marmor=10; out.magMit  = hit([[100,'magical']]);          // round(100*0.95^10) = 60
      player.marmor=10; out.physIgnored = hit([[100,'physical']]);     // 100 — marmor does NOT touch physical
      // mixed mimic bite: phys raw + mag mitigated
      player.marmor=10; out.mixed = hit([[40,'physical'],[40,'magical']]); // 40 + round(40*0.95^10)=24 = 64

      // --- enemies: marmor is its own value (≠ armor); magical rolls marmor, physical rolls armor ---
      player.marmor=0; enemies.length=0;
      const mk=(type)=>{const e={type,x:9,z:9,h:.85,hp:1e6,maxhp:1e6,state:'chase',kx:0,kz:0,flash:0,xp:10};enemies.push(e);return e;};
      const golem=mk('stone-golem');      // stone golem: armor 20, marmor 15
      const orc=mk('orc');                // armor 10, marmor 3
      damageEnemy(golem,100,false,1,0,0,'magical',1);
      out.golemMag = Math.round(1e6-golem.hp);   // round(100*0.95^15) = 46
      damageEnemy(orc,100,false,1,0,0,'physical');
      out.orcPhys = Math.round(1e6-orc.hp);    // 0.95^10 = 60 — and NOT further cut by marmor
      // wraith: armor 8, marmor 2 -> magical cut, physical would be full
      const wr=mk('wraith');
      damageEnemy(wr,100,false,1,0,0,'magical',1);
      out.wraithMag = Math.round(1e6-wr.hp);     // round(100*0.95^2) = 90

      // --- ETYPES: marmor values are the doc's, independent of armor ---
      out.marmorMap = Object.fromEntries(Object.entries(ETYPES).map(([k,t])=>[k,t.marmor]));

      // --- pause card shows MAGIC ARMOR row only while > 0 ---
      player.marmor=12; renderPlayerCard();
      const pc=document.getElementById('pcWrap').textContent;
      out.cardShown = pc.includes('MAGIC ARMOR');
      out.cardVal = pc.includes('12'); // value is the bare number; the 46% lives in the hover tip
      player.marmor=0; renderPlayerCard();
      out.cardHiddenAtZero = !document.getElementById('pcWrap').textContent.includes('MAGIC ARMOR');

      // --- HUD line is ALWAYS displayed (user request 2026-12-17), with the −% mitigation inline ---
      lastStatsKey=null; player.marmor=9; updateStats();
      out.hudShown = document.getElementById('stLine1').textContent.includes('MAGIC ARMOR');
      out.hudVal = document.getElementById('stLine1').textContent.includes('MAGIC ARMOR 9');
      out.hudPct = document.getElementById('stLine1').textContent.includes('(\u221237%)');
      lastStatsKey=null; player.marmor=0; updateStats();
      out.hudShownAtZero = document.getElementById('stLine1').textContent.includes('MAGIC ARMOR 0');
      return out;
    }""")
    results.update(res)
    results['pageerrors'] = errs[:5]
    b.close()

print(json.dumps(results, indent=1))
ok = (results['baseMarmor']==0 and results['afterReset']==0 and results['inPlayer']
      and results['magBase']==100 and results['magMit']==60 and results['physIgnored']==100
      and results['mixed']==64
      and results['golemMag']==46 and results['orcPhys']==60 and results['wraithMag']==90
      and results['marmorMap']=={'grunt':2,'imp':4,'archer':3,'hobgoblin':5,'orc':3,'captain':5,'assassin':4,'demon':24,'shaman':8,'wraith':2,'stone-golem':15,'steel-golem':25,'mimic':10,
          'skeleton':5,'skeleton-archer':5,'skeleton-warrior':5,'necromancer':12,'death-knight':15,'phantom':6,'hell-fiend':4}
      and results['cardShown'] and results['cardVal'] and results['cardHiddenAtZero']
      and results['hudShown'] and results['hudVal'] and results['hudPct'] and results['hudShownAtZero']
      and not results['pageerrors'])
print('PASS' if ok else 'FAIL')
