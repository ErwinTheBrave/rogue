import pathlib, json
from playwright.sync_api import sync_playwright
url = pathlib.Path('rogue.html').resolve().as_uri()
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg = b.new_page(); pg.goto(url); pg.wait_for_timeout(800)
    data = pg.evaluate("JSON.stringify(ITEMS)")
    b.close()
ITEMS = json.loads(data)

SLOTS = [('rhand','Weapon (right hand)'),('lhand','Shield (left hand)'),('helmet','Helmet'),('armor','Armor'),
         ('gloves','Gloves'),('boots','Boots'),('ring','Ring'),('amulet','Amulet')]
RARS = ['common','uncommon','magic','rare','epic','legendary']
RAR_ORDER = {r:i for i,r in enumerate(RARS)}

def statstr(it):
    parts=[]
    if 'dmg' in it: parts.append(f"{it['dmg'][0]}–{it['dmg'][1]} dmg @ {it['atkSpd']} spd, DPS \u2248{(it['dmg'][0]+it['dmg'][1])/2*it['atkSpd']:.1f}")
    for k,fmt in [('hp','+{} max HP'),('armor','{} armor (×0.95/pt)'),('dr','−{} dmg per hit (flat)'),('crit','{}% crit'),
                  ('ls','{}% lifesteal'),('spd','{}% move speed'),('aspd','{}% attack speed'),
                  ('dmgPct','{}% damage'),('thorns','{} thorns'),('invuln','+{}s mercy'),
                  ('vis','{} vision'),('kb','×{} knockback'),('dashCd','×{} dash cd'),
                  ('critDmg','+{}% crit damage'),('hregen','+{} HP/s regen'),
                  ('mregen','+{} mana/s regen'),('mmax','+{} max mana')]:
        if k in it:
            v=it[k]
            if k in ('crit','ls','spd','aspd','dmgPct'): v=round(v*100)
            if k=='critDmg': v=round(v*100)
            if k in ('hregen','mregen','vis'): v=round(v,1)
            if k in ('spd','aspd','vis') and it[k]<0: fmt=fmt.replace('+','') # keep the minus sign
            parts.append(fmt.format(v))
    if it.get('shockOnHit'): parts.append('shock on hit')
    return ', '.join(parts) if parts else '—'

L=[f"# Item List — {len(ITEMS)} items","",
   f"Auto-generated from `rogue.html`. Every slot × rarity combination has at least 2 items.",
   "","**Rarities (rarest → most common):** legendary · epic · rare · magic · uncommon · common","",
   "**Slot abbreviations:** rhand = weapon · lhand = shield · vis = vision distance (cells)","",
   "---","",
   "## Bonuses per item type","",
   "Each item type rolls bonuses only from its own pool (reworked at load time, deterministic per item).","",
   "| Slot | Bonus pool |","|---|---|"]
L+= ["| **Helmet** | HP · armor · vision (can be negative on 3+ bonus items) · mana regen (small) · max mana |",
    "| **Armor** | HP · armor · HP regen (small) · thorns · move speed (**only negative** — the price of the other bonuses) · damage reduction |",
    "| **Gloves** | HP · armor · dmg mult · crit · knockback · atk spd mult (can be negative on 3+ bonus items) |",
    "| **Boots** | HP · armor · move speed · dash cd · damage reduction |",
    "| **Ring** | crit · crit mult · atk spd mult · lifesteal · HP regen (small) · damage reduction |",
    "| **Amulet** | max mana · mana regen (small) · HP regen (small) · lifesteal · thorns · dash cd |",
    "| **Weapon** | dmg mult · crit · crit mult · lifesteal · atk spd mult · knockback — plus the weapon's base DMG range and ATK SPD |",
    "| **Shield** | armor · damage reduction · thorns · atk spd mult (**only negative**) · move speed (**only negative**) |","",
    "**Armor vs damage reduction:** armor is flat points — every point multiplies damage taken by 0.95 (removes 5% of the *remaining* damage, diminishing, never fully immune). Damage reduction is a flat number subtracted *after* armor (min damage 1). Total: `max(1, dmg × 0.95^armor − dmgRed)`.","",
    "**Bonus count by rarity:** common 1 · uncommon 2 · magic 2 · rare 3 · epic 3 · legendary 4 (values scale up per tier; Old Sword stays bonus-free).",
    ""]
for slot,label in SLOTS:
    items=[(i,it) for i,it in ITEMS.items() if it['slot']==slot]
    items.sort(key=lambda x:(RAR_ORDER[x[1]['rarity']], -(x[1].get('dmg',[0,0])[0] if 'dmg' in x[1] else x[1].get('hp',0))))
    L.append(f"\n## {label} (`{slot}`) — {len(items)} items\n")
    L.append("| Item | ID | Rarity | Stats |")
    L.append("|---|---|---|---|")
    for i,it in items:
        L.append(f"| **{it['name']}** | `{i}` | {it['rarity']} | {statstr(it)} |")
L.append("\n---\n\n## Coverage check\n")
L.append("| Slot | common | uncommon | magic | rare | epic | legendary |")
L.append("|---|---|---|---|---|---|---|")
for slot,label in SLOTS:
    row=[sum(1 for it in ITEMS.values() if it['slot']==slot and it['rarity']==r) for r in RARS]
    L.append(f"| {label} | "+" | ".join(str(n) for n in row)+" |")
pathlib.Path('items.md').write_text('\n'.join(L),encoding='utf-8')
print('items.md written,',len(ITEMS),'items')
