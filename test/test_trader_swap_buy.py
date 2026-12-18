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

      // --- wizard: full skill bar — gold only spent after choosing a replacement ---
      const skKeys = Object.keys(SKILLS);
      const bar = skKeys.slice(0, 5);                 // fill the skill bar
      player.skillOrder = [...bar];
      player.skillCd = {}; player.skillLv = {};
      for(const k of bar){ player.skillCd[k] = 0; player.skillLv[k] = 1; }
      const newSk = skKeys.find(k => !bar.includes(k)); // an unknown spell to buy
      player.gold = 1000;
      const trades2 = runStats.trades;
      shop = {stock: [{kind: 'skill', id: newSk, price: 200, sale: 0, sold: false}]};
      tradeOpen = true;

      buyTraderItem(0);
      out.skillPromptOnBuy = promptShown();
      out.skillGoldUntouched = player.gold === 1000;
      out.skillNotSold = shop.stock[0].sold === false;
      out.skillBarUntouched = player.skillOrder.join(',') === bar.join(',');

      // KEEP ALL FIVE -> spell returns to the shop, no gold spent
      btn('KEEP ALL FIVE').click();
      out.skillPromptHiddenAfterKeep = !promptShown();
      out.skillGoldAfterKeep = player.gold;
      out.skillStillUnsold = shop.stock[0].sold === false;
      out.skillBarAfterKeep = player.skillOrder.join(',') === bar.join(',');

      // REPLACE (first card) -> gold spent exactly then
      buyTraderItem(0);
      document.querySelector('#lootBody2 .skswap-row .lootcard').click();
      out.skillGoldAfterReplace = player.gold;
      out.skillSoldAfterReplace = shop.stock[0].sold === true;
      out.skillReplaced = player.skillOrder[0] === newSk;
      out.skillTradeCounted = runStats.trades === trades2 + 1;
      out.skillPromptHiddenAfterReplace = !promptShown();

      // --- known spell: levels up immediately, charge unchanged ---
      const known = player.skillOrder[0];
      const lvBefore = player.skillLv[known] || 1;
      const g1 = player.gold;
      shop = {stock: [{kind: 'skill', id: known, price: 90, sale: 0, sold: false}]};
      tradeOpen = true;
      buyTraderItem(0);
      out.knownSkillCharged = player.gold === g1 - 90;
      out.knownSkillLv = (player.skillLv[known] || 1) === lvBefore + 1;
      out.knownSkillSold = shop.stock[0].sold === true;
      out.knownSkillNoPrompt = !promptShown();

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
    chk('wizard: buy opens the replacement prompt', res.get('skillPromptOnBuy'))
    chk('wizard: gold untouched before the choice', res.get('skillGoldUntouched'))
    chk('wizard: spell not sold before the choice', res.get('skillNotSold'))
    chk('wizard: bar untouched before the choice', res.get('skillBarUntouched'))
    chk('wizard: KEEP ALL FIVE hides the prompt', res.get('skillPromptHiddenAfterKeep'))
    chk('wizard: KEEP ALL FIVE spends no gold', res.get('skillGoldAfterKeep') == 1000)
    chk('wizard: KEEP ALL FIVE leaves the spell in the shop', res.get('skillStillUnsold'))
    chk('wizard: KEEP ALL FIVE leaves the bar unchanged', res.get('skillBarAfterKeep'))
    chk('wizard: replace spends the gold', res.get('skillGoldAfterReplace') == 800)
    chk('wizard: replace marks the spell sold', res.get('skillSoldAfterReplace'))
    chk('wizard: replace swaps the skill', res.get('skillReplaced'))
    chk('wizard: replace counts the trade', res.get('skillTradeCounted'))
    chk('wizard: replace hides the prompt', res.get('skillPromptHiddenAfterReplace'))
    chk('known spell: charged immediately', res.get('knownSkillCharged'))
    chk('known spell: levels up', res.get('knownSkillLv'))
    chk('known spell: sold', res.get('knownSkillSold'))
    chk('known spell: no prompt', res.get('knownSkillNoPrompt'))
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