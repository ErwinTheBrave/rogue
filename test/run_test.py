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
    # start the game (title overlay click)
    pg.evaluate("startGame&&startGame()")
    pg.wait_for_timeout(800)
    results['started'] = pg.evaluate("mode")

    # --- TEST 1: level up opens power-up draft ---
    pg.evaluate("gainXp(999999)")  # level up many times; each queues a draft
    pg.wait_for_timeout(400)
    results['draft_visible'] = pg.evaluate("!document.getElementById('chestOv').classList.contains('hidden')")
    results['draft_title'] = pg.evaluate("document.querySelector('#chestOv h1').textContent")
    results['draft_sub'] = pg.evaluate("document.querySelector('#chestOv .sub').textContent")
    results['cards_count'] = pg.evaluate("document.querySelectorAll('#cards .card').length")
    pg.screenshot(path='t_draft.png')
    # pick first card
    pg.evaluate("document.querySelector('#cards .card').click()")
    pg.wait_for_timeout(200)
    results['draft_closed'] = pg.evaluate("document.getElementById('chestOv').classList.contains('hidden')")
    results['owned_after_pick'] = pg.evaluate("JSON.stringify(owned)")

    # --- TEST 2: chest with EMPTY slot -> auto equip ---
    pg.evaluate("""
      chestOpen=false;paused=false;
      chests.push({x:player.x+1,z:player.z,opened:false,ph:0});
      openChest(chests[chests.length-1]);
    """)
    pg.wait_for_timeout(200)
    results['loot_visible'] = pg.evaluate("!document.getElementById('lootOv').classList.contains('hidden')")
    results['loot_item_slot'] = pg.evaluate("inventory.rhand!==null ? 'rhand-occupied' : 'other'")
    results['loot_card_text'] = pg.evaluate("(document.querySelector('#lootBody .lootcard')||{}).textContent||''")
    results['loot_btn'] = pg.evaluate("document.querySelector('#lootBody .obtn').textContent")
    pg.screenshot(path='t_loot.png')
    pg.evaluate("document.querySelector('#lootBody .obtn').click()")
    pg.wait_for_timeout(200)
    results['after_take_inventory'] = pg.evaluate("JSON.stringify(inventory)")
    results['loot2_shown'] = pg.evaluate("!document.getElementById('lootOv2').classList.contains('hidden')")
    # if no swap prompt (item went to empty slot), close cleanly
    pg.evaluate("""
      if(!document.getElementById('lootOv2').classList.contains('hidden')){
        document.querySelectorAll('#lootBody2 .obtn')[0].click();
      }
      chestOpen=false;paused=false;
      document.getElementById('lootOv').classList.add('hidden');
      document.getElementById('lootOv2').classList.add('hidden');
    """)

    # --- TEST 3: chest with OCCUPIED slot -> swap prompt ---
    pg.evaluate("""
      // force a rhand item drop by opening chests until we get one, or inject directly
      const fake={opened:false,x:player.x,z:player.z};
      chests.push(fake);
      const _roll=window.rollChestDrop;
      window.rollChestDrop=()=>({type:'item',id:'ironblade',rar:'uncommon'}); // uncommon rhand, slot occupied by oldsword
      openChest(fake);
      document.querySelector('#lootBody .obtn').click();
      window.rollChestDrop=_roll;
    """)
    pg.wait_for_timeout(200)
    results['swap_visible'] = pg.evaluate("!document.getElementById('lootOv2').classList.contains('hidden')")
    results['swap_btns'] = pg.evaluate("[...document.querySelectorAll('#lootBody2 .obtn')].map(b=>b.textContent)")
    pg.screenshot(path='t_swap.png')
    # equip the new item
    pg.evaluate("[...document.querySelectorAll('#lootBody2 .obtn')][1].click()")
    pg.wait_for_timeout(200)
    results['rhand_after_swap'] = pg.evaluate("inventory.rhand")
    results['baseDmg_after_swap'] = pg.evaluate("player.baseDmg+'-'+(player.baseDmg+player.dmgAdd)")
    results['gold'] = pg.evaluate("player.gold")
    results['paused'] = pg.evaluate("paused")

    # keep-click path
    pg.evaluate("""
      inventory.rhand='oldsword';recalcEquipment();
      chests.push({opened:false,x:player.x,z:player.z});
      const _r=window.rollChestDrop;window.rollChestDrop=()=>({type:'item',id:'ironblade',rar:'uncommon'});
      openChest(chests[chests.length-1]);
      document.querySelector('#lootBody .obtn').click();
      window.rollChestDrop=_r;
      document.querySelectorAll('#lootBody2 .obtn')[0].click();
    """)
    pg.wait_for_timeout(200)
    results['rhand_after_keep'] = pg.evaluate("inventory.rhand")
    results['paused_after'] = pg.evaluate("paused")

    results['pageerrors'] = errs[:5]
    b.close()

print(json.dumps(results, indent=1))
