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
    pg.wait_for_timeout(500)

    res = pg.evaluate("""() => {
      const out = {};
      const btn = label => [...document.querySelectorAll('#lootBody2 button')]
        .find(x => x.textContent.startsWith(label));
      const promptShown = () => !document.getElementById('lootOv2').classList.contains('hidden');

      // --- same-slot purchase: gold only spent after choosing EQUIP ---
      const slot = Object.keys(inventory).find(k => inventory[k]); // an occupied slot
      const itemId = inventory[slot];                              // same type the player owns
      out.slot = slot;
      player.gold = 1000;
      const tradesBefore = runStats.trades;
      shop = {stock: [{id: itemId, price: 100, sale: 0, sold: false}]};
      tradeOpen = true;

      buyTraderItem(0);
      out.promptOnBuy = promptShown();
      out.goldUntouchedBeforeChoice = player.gold === 1000;
      out.notSoldBeforeChoice = shop.stock[0].sold === false;
      out.tradesUntouchedBeforeChoice = runStats.trades === tradesBefore;

      // KEEP -> item returns to the shop, no gold spent
      btn('KEEP').click();
      out.promptHiddenAfterKeep = !promptShown();
      out.goldAfterKeep = player.gold;
      out.stillUnsoldAfterKeep = shop.stock[0].sold === false;
      out.equipUnchangedAfterKeep = inventory[slot] === itemId;
      out.shopStillOpen = tradeOpen === true;

      // EQUIP -> gold spent exactly then
      buyTraderItem(0);
      btn('EQUIP').click();
      out.goldAfterEquip = player.gold;
      out.soldAfterEquip = shop.stock[0].sold === true;
      out.equippedAfterEquip = inventory[slot] === itemId;
      out.tradeCounted = runStats.trades === tradesBefore + 1;
      out.promptHiddenAfterEquip = !promptShown();

      // --- empty-slot purchase: charged immediately, no prompt ---
      const emptySlot = Object.keys(inventory).find(k => !inventory[k]);
      const fitId = emptySlot ? Object.keys(ITEMS).find(id => ITEMS[id].slot === emptySlot && id !== 'oldsword') : null;
      out.hasEmptySlot = !!fitId;
      if(fitId){
        const g0 = player.gold;
        shop = {stock: [{id: fitId, price: 120, sale: 0, sold: false}]};
        tradeOpen = true;
        buyTraderItem(0);
        out.emptySlotCharged = player.gold === g0 - 120;
        out.emptySlotEquipped = inventory[emptySlot] === fitId;
        out.emptySlotSold = shop.stock[0].sold === true;
        out.emptySlotNoPrompt = !promptShown();
      }
      return out;
    }""")

    chk('buy opens the swap prompt', res.get('promptOnBuy'))
    chk('gold untouched before the choice', res.get('goldUntouchedBeforeChoice'))
    chk('item not sold before the choice', res.get('notSoldBeforeChoice'))
    chk('trade count untouched before the choice', res.get('tradesUntouchedBeforeChoice'))
    chk('KEEP hides the prompt', res.get('promptHiddenAfterKeep'))
    chk('KEEP spends no gold', res.get('goldAfterKeep') == 1000)
    chk('KEEP leaves the item in the shop', res.get('stillUnsoldAfterKeep'))
    chk('KEEP leaves equipment unchanged', res.get('equipUnchangedAfterKeep'))
    chk('shop stays open after KEEP', res.get('shopStillOpen'))
    chk('EQUIP spends the gold', res.get('goldAfterEquip') == 900)
    chk('EQUIP marks the item sold', res.get('soldAfterEquip'))
    chk('EQUIP equips the item', res.get('equippedAfterEquip'))
    chk('EQUIP counts the trade', res.get('tradeCounted'))
    chk('EQUIP hides the prompt', res.get('promptHiddenAfterEquip'))
    chk('empty-slot item has a test target', res.get('hasEmptySlot'))
    chk('empty-slot purchase charged immediately', res.get('emptySlotCharged'))
    chk('empty-slot purchase equipped', res.get('emptySlotEquipped'))
    chk('empty-slot purchase sold', res.get('emptySlotSold'))
    chk('empty-slot purchase opens no prompt', res.get('emptySlotNoPrompt'))
    chk('no page errors', not errs)
    if errs: print('page errors:', errs[:3])

fails = 0
for name, ok in checks:
    print(('PASS' if ok else 'FAIL'), '-', name)
    fails += (not ok)
print('\n%d/%d passed' % (len(checks)-fails, len(checks)))
raise SystemExit(1 if fails else 0)