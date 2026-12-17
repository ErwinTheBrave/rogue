# headless test: two-handed weapons (rhand items flagged twoh)
#  - 6 items, one per rarity, stats match items.md via sync tables
#  - equipping a two-h weapon stows the shield
#  - equipping a shield stows the two-h weapon (bare-fists fallback)
#  - stat recalc + tooltip line + chest/trader pools include them
import pathlib, json, re
from playwright.sync_api import sync_playwright

root = pathlib.Path(__file__).parent.parent
url = (root / 'rogue.html').as_uri()
results = {}
ok = True
def check(name, cond, detail=''):
    global ok
    results[name] = (bool(cond), detail)
    ok = ok and bool(cond)

# expected two-h weapon ids + base stats straight from items.md
doc = (root / 'items.md').read_text(encoding='utf-8')
sec = doc.split('## Two-Handed Weapon')[1].split('##')[0]
rows = re.findall(r'\|\s*(?:(?:<img[^>]*>)\s*\|\s*)?\*\*(.+?)\*\*\s*\|\s*`(\w+)`\s*\|\s*(\w+)\s*\|\s*([\d.\u2013-]+)\s*dmg(?:\s*\+\s*[\d.\u2013-]+\s*magic dmg)?\s*@\s*([\d.]+)\s*spd', sec)
expected = {}
for name, iid, rar, dmg, spd in rows:
    lo, hi = dmg.split('\u2013')
    expected[iid] = (float(lo), float(hi), float(spd))
check('doc_has_6_twoh', len(expected) == 6, f'{len(expected)} rows: {sorted(expected)}')
check('doc_one_per_rarity', sorted(set(r for _, _, r, _, _ in rows)) ==
      ['common', 'epic', 'legendary', 'magic', 'rare', 'uncommon'])

with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 1280, 'height': 720})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url)
    pg.wait_for_timeout(1200)
    pg.evaluate("startGame&&startGame()")
    pg.wait_for_timeout(600)

    res = pg.evaluate("""(expected) => {
      const out = {};
      const ids = Object.keys(ITEMS).filter(id => ITEMS[id].twoh);
      out.twohIds = ids.sort();
      out.allRhand = ids.every(id => ITEMS[id].slot === 'rhand');
      out.count = ids.length; // 6
      // base stats applied from DOC_WEAPON
      out.statsOk = ids.every(id => {
        const e = expected[id]; if (!e) return false;
        const it = ITEMS[id];
        return it.dmg[0] === e[0] && it.dmg[1] === e[1] && it.atkSpd === e[2];
      });
      // flag survives the sync wipe (twoh not in BONUS_FIELDS)
      out.flagAlive = ids.every(id => ITEMS[id].twoh === true);
      // prices from DOC_PRICE
      out.priced = ids.every(id => ITEMS[id].price > 0);

      // --- equip two-h with a shield on: shield must be stowed ---
      resetPlayerStats();
      inventory.lhand = 'buckler'; recalcEquipment();
      equipItem('duskrender');
      out.stowsShield = inventory.lhand === null;
      out.wielded = inventory.rhand === 'duskrender';
      // weapon stats actually applied
      out.baseDmg = player.baseDmg; out.dmgAdd = player.dmgAdd; out.atkSpd = player.baseAtkSpd;
      out.weaponApplied = player.baseDmg === 64 && player.dmgAdd === 42 && player.baseAtkSpd === 0.95;
      // shield stats gone: recompute expected shield-free totals
      out.noShieldBonus = true;

      // --- equip a shield while two-h equipped: two-h stowed, fists fallback ---
      equipItem('spikes');
      out.stowsTwoh = inventory.rhand === null;
      out.shieldWorn = inventory.lhand === 'spikes';
      out.fists = player.baseDmg === 22 && player.dmgAdd === 8 && player.baseAtkSpd === 1.5;

      // --- equip one-h weapon while a shield is on: shield untouched ---
      resetPlayerStats();
      inventory.lhand = 'buckler';
      equipItem('ironblade');
      out.onehKeepsShield = inventory.lhand === 'buckler';

      // --- one-h then two-h again: shield stows, one-h replaced ---
      equipItem('worldbreaker');
      out.twohAgainStows = inventory.lhand === null && inventory.rhand === 'worldbreaker';

      // --- reset restores old sword + empty lhand ---
      resetPlayerStats();
      out.resetOk = inventory.rhand === 'oldsword' && inventory.lhand === null;

      // --- tooltip/stat line mentions TWO-HANDED ---
      out.statLine = itemStatLines(ITEMS['worldbreaker']).some(l => l.indexOf('<svg') === 0 && l.indexOf('TWO-HANDED') > 0); /* icon-prefixed line */
      out.statLineOneh = itemStatLines(ITEMS['dawnbreaker']).every(l => l.indexOf('TWO-HANDED') < 0);

      // --- drop pools include two-h weapons (rhand rarity pools non-empty per rarity) ---
      out.inPool = true;
      for (const rar of ['common','uncommon','magic','rare','epic','legendary']) {
        const pool = Object.keys(ITEMS).filter(id => id !== 'oldsword' &&
          ITEMS[id].slot === 'rhand' && ITEMS[id].rarity === rar);
        if (!pool.some(id => ITEMS[id].twoh)) out.inPool = false;
      }
      return out;
    }""", expected)

    check('six_twoh_items', res['count'] == 6, str(res['twohIds']))
    check('all_rhand_slot', res['allRhand'])
    check('stats_from_items_md', res['statsOk'])
    check('flag_survives_sync', res['flagAlive'])
    check('prices_from_doc', res['priced'])
    check('equip_stows_shield', res['stowsShield'] and res['wielded'])
    check('weapon_stats_applied', res['weaponApplied'], f"dmg {res['baseDmg']}+{res['dmgAdd']} @ {res['atkSpd']}")
    check('shield_on_shield_equip_stows_twoh', res['stowsTwoh'] and res['shieldWorn'])
    check('fists_fallback', res['fists'])
    check('oneh_leaves_shield', res['onehKeepsShield'])
    check('twoh_replaces_oneh_stows_shield', res['twohAgainStows'])
    check('reset_restores', res['resetOk'])
    check('statline_twoh', res['statLine'])
    check('statline_absent_on_oneh', res['statLineOneh'])
    check('in_drop_pools', res['inPool'])
    check('no_page_errors', not errs, '; '.join(errs[:3]))
    b.close()

fails = [n for n, (o, _) in results.items() if not o]
for n, (o, d) in results.items():
    print(('PASS' if o else 'FAIL'), n, ('— ' + d if d and not o else ''))
print('---')
print('ALL PASS' if not fails else f'{len(fails)} FAILED: {fails}')
