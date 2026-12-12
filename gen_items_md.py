import pathlib, json
from playwright.sync_api import sync_playwright
url = pathlib.Path('rogue.html').resolve().as_uri()
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg = b.new_page(); pg.goto(url); pg.wait_for_timeout(800)
    data = pg.evaluate("JSON.stringify(ITEMS)")
    b.close()
ITEMS = json.loads(data)

SLOTS = [('rhand','Right Hand'),('lhand','Left Hand'),('helmet','Helmet'),('armor','Armor'),
         ('gloves','Gloves'),('boots','Boots'),('ring','Ring'),('amulet','Amulet')]
RARS = ['common','uncommon','magic','rare','epic','legendary']
RAR_ORDER = {r:i for i,r in enumerate(RARS)}

def statstr(it):
    parts=[]
    if 'dmg' in it: parts.append(f"{it['dmg'][0]}–{it['dmg'][1]} dmg @ {it['atkSpd']} spd, DPS \u2248{(it['dmg'][0]+it['dmg'][1])/2*it['atkSpd']:.1f}")
    for k,fmt in [('hp','+{} max HP'),('dr','{} dmg reduction'),('crit','{}% crit'),
                  ('ls','{}% lifesteal'),('spd','{}% move speed'),('aspd','{}% attack speed'),
                  ('dmgPct','{}% damage'),('thorns','{} thorns'),('invuln','+{}s mercy'),
                  ('vis','+{} vision'),('kb','×{} knockback'),('dashCd','×{} dash cd')]:
        if k in it:
            v=it[k]
            if k in ('dr','crit','ls','spd','aspd','dmgPct'): v=round(v*100)
            parts.append(fmt.format(v))
    if it.get('shockOnHit'): parts.append('shock on hit')
    return ', '.join(parts) if parts else '—'

L=[f"# Item List — {len(ITEMS)} items","",
   f"Auto-generated from `rogue.html`. Every slot × rarity combination has at least 2 items.",
   "","**Rarities (rarest → most common):** legendary · epic · rare · magic · uncommon · common","",
   "**Slot abbreviations:** rhand = right hand (weapon) · lhand = left hand (shield) · vis = vision distance (cells) · mercy = i-frames after hits","",
   "---"]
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
