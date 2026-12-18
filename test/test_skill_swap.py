# verify the full-bar skill-replacement prompt: chest skill drop and wizard spell buy
# both offer to replace one of the 5 owned skills (showSkillSwap) instead of dropping/refusing
from playwright.sync_api import sync_playwright
import pathlib
url = (pathlib.Path(__file__).parent.parent / 'rogue.html').as_uri()
FIVE = ['magicbolt', 'mend', 'firanova', 'whirl', 'twinfang']
fails = []
def check(name, cond):
    print(('PASS ' if cond else 'FAIL ') + name)
    if not cond: fails.append(name)
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url)
    pg.wait_for_timeout(600)
    pg.mouse.click(480, 320)  # start screen click
    pg.wait_for_timeout(400)

    # --- chest: full bar + skill drop -> TAKE ALL opens the replacement prompt ---
    pg.evaluate("""() => {
      player.skillOrder = ['magicbolt','mend','firanova','whirl','twinfang'];
      buildSkillBar();
      rollChestDrop = () => ({type:'skill', id:'meteor'});  // stub a new-skill drop
      openChest({x:0, z:0, opened:false});
    }""")
    pg.wait_for_timeout(200)
    check('chest: loot overlay shown', pg.evaluate("!$('lootOv').classList.contains('hidden')"))
    check('chest: card warns the bar is full',
          pg.evaluate("$('lootBody').textContent.includes('SKILL BAR FULL')"))
    pg.evaluate("Array.from(document.querySelectorAll('#lootBody .obtn')).find(b=>b.textContent==='TAKE ALL').click()")
    pg.wait_for_timeout(200)
    check('chest: TAKE ALL opens replacement prompt',
          pg.evaluate("!$('lootOv2').classList.contains('hidden') && $('lootTitle2').textContent==='SKILL BAR FULL'"))
    check('chest: five owned-skill cards rendered',
          pg.evaluate("document.querySelectorAll('#lootBody2 .skswap-row .lootcard').length===5"))
    # click the 3rd card (firanova) -> meteor replaces it in slot 3
    pg.evaluate("document.querySelectorAll('#lootBody2 .skswap-row .lootcard')[2].click()")
    pg.wait_for_timeout(200)
    check('chest: slot 3 replaced with the new skill',
          pg.evaluate("player.skillOrder[2]==='meteor' && player.skillOrder.filter(s=>s==='firanova').length===0 && player.skillOrder.length===5"))
    check('chest: new skill learned at LV 1', pg.evaluate("player.skillLv['meteor']===1"))
    check('chest: prompt closed and game unpaused',
          pg.evaluate("$('lootOv2').classList.contains('hidden') && !paused && !chestOpen"))

    # --- chest: KEEP ALL FIVE keeps the bar untouched ---
    pg.evaluate("""() => {
      rollChestDrop = () => ({type:'skill', id:'chain'});
      openChest({x:0, z:0, opened:false});
    }""")
    pg.wait_for_timeout(200)
    pg.evaluate("Array.from(document.querySelectorAll('#lootBody .obtn')).find(b=>b.textContent==='TAKE ALL').click()")
    pg.wait_for_timeout(200)
    pg.evaluate("Array.from(document.querySelectorAll('#lootBody2 .obtn')).find(b=>b.textContent==='KEEP ALL FIVE').click()")
    pg.wait_for_timeout(200)
    check('chest keep: bar unchanged, no chain learned',
          pg.evaluate("player.skillOrder.join(',')==='magicbolt,mend,meteor,whirl,twinfang' || player.skillOrder.join(',')==='magicbolt,mend,firanova,whirl,twinfang'"))
    check('chest keep: chain not in bar', pg.evaluate("!player.skillOrder.includes('chain')"))
    check('chest keep: prompt closed and game unpaused',
          pg.evaluate("$('lootOv2').classList.contains('hidden') && !paused && !chestOpen"))

    # --- wizard: full bar + unknown spell buy -> prompt first, charged only on replace ---
    pg.evaluate("""() => {
      player.skillOrder = ['magicbolt','mend','firanova','whirl','twinfang'];
      player.gold = 1000;
      shop = {stock:[{kind:'skill', id:'impale', price:100, sale:0, sold:false}], isWizard:true};
      tradeOpen = true;
      buyTraderItem(0);
    }""")
    pg.wait_for_timeout(200)
    check('wizard: gold untouched before the choice', pg.evaluate("player.gold===1000"))
    check('wizard: stock unsold before the choice', pg.evaluate("shop.stock[0].sold===false"))
    check('wizard: replacement prompt opens above the shop',
          pg.evaluate("!$('lootOv2').classList.contains('hidden') && $('lootTitle2').textContent==='SKILL BAR FULL' && tradeOpen"))
    pg.evaluate("document.querySelectorAll('#lootBody2 .skswap-row .lootcard')[1].click()")
    pg.wait_for_timeout(200)
    check('wizard: impale replaces slot 2',
          pg.evaluate("player.skillOrder[1]==='impale' && player.skillOrder.length===5"))
    check('wizard: gold charged on replace', pg.evaluate("player.gold===900"))
    check('wizard: stock marked sold on replace', pg.evaluate("shop.stock[0].sold===true"))
    check('wizard: prompt closed, shop stays open behind (re-paused)',
          pg.evaluate("$('lootOv2').classList.contains('hidden') && tradeOpen && paused && chestOpen"))

    # --- wizard: bar with a free slot still learns directly ---
    pg.evaluate("""() => {
      player.skillOrder = ['magicbolt','mend','firanova','whirl'];  // one free slot
      player.gold = 1000;
      tradeOpen = false; chestOpen = false; paused = false;
      shop = {stock:[{kind:'skill', id:'chain', price:100, sale:0, sold:false}]};
      buyTraderItem(0);
    }""")
    pg.wait_for_timeout(200)
    check('wizard free slot: learned directly, no prompt',
          pg.evaluate("player.skillOrder.includes('chain') && player.skillOrder.length===5 && $('lootOv2').classList.contains('hidden')"))

    print('page errors:', errs)
    check('no page errors', len(errs) == 0)
    b.close()
print('FAILURES:', fails if fails else 'none')
raise SystemExit(1 if fails else 0)