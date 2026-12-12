# Item List — 96 items

**Source of truth for item stats.** Every slot × rarity combination has at least 2 items.
After editing this file run `python sync_items.py` — it rewrites the bonus tables in `rogue.html` from here (the code never writes back to this document).

**Rarities (rarest → most common):** legendary · epic · rare · magic · uncommon · common

**Slot abbreviations:** rhand = weapon · lhand = shield · vis = vision distance (cells)

---

## Bonuses per item type

Each item type rolls bonuses only from its own pool (reworked at load time, deterministic per item).

| Slot | Bonus pool |
|---|---|
| **Helmet** | HP · armor · vision (can be negative on 3+ bonus items) · mana regen (small) · max mana |
| **Armor** | HP · armor · HP regen (small) · thorns · move speed (**only negative** — the price of the other bonuses) · damage reduction |
| **Gloves** | HP · armor · dmg mult · crit · knockback · atk spd mult (can be negative on 3+ bonus items) |
| **Boots** | HP · armor · move speed · dash cd · damage reduction |
| **Ring** | crit · crit mult · atk spd mult · lifesteal · HP regen (small) · damage reduction |
| **Amulet** | max mana · mana regen (small) · HP regen (small) · lifesteal · thorns · dash cd |
| **Weapon** | dmg mult · crit · crit mult · lifesteal · atk spd mult · knockback — plus the weapon's base DMG range and ATK SPD |
| **Shield** | armor · damage reduction · thorns · atk spd mult (**only negative**) · move speed (**only negative**) |

**Armor vs damage reduction:** armor is flat points — every point multiplies damage taken by 0.95 (removes 5% of the *remaining* damage, diminishing, never fully immune). Damage reduction is a flat number subtracted *after* armor (min damage 1). Total: `max(1, dmg × 0.95^armor − dmgRed)`.

**Bonus count by rarity:** common 1 · uncommon 2 · magic 2 · rare 3 · epic 3 · legendary 4 (values scale up per tier; Old Sword stays bonus-free).


## Weapon (right hand) (`rhand`) — 12 items

| Item | ID | Rarity | Stats |
|---|---|---|---|
| **Old Sword** | `oldsword` | common | 22–30 dmg @ 1.5 spd, DPS ≈39.0 |
| **Worn Cleaver** | `cleaver` | common | 22–48 dmg @ 1.1 spd, DPS ≈38.5 |
| **Iron Blade** | `ironblade` | uncommon | 26–34 dmg @ 1.5 spd, DPS ≈45.0, 5% dmg|
| **Woodcutter's Axe** | `woodaxe` | uncommon | 26–49 dmg @ 1.2 spd, DPS ≈45.0, 5% crit dmg |
| **Moss-eaten Claymore** | `claymore` | magic | 32–57 dmg @ 1.1 spd, DPS ≈49.0, x1.2 knockback, 10% crit dmg |
| **Silver Saber** | `silversaber` | magic | 26–40 dmg @ 1.5 spd, DPS ≈49.3, 7% crit, 7% attack speed |
| **Gloomfang** | `gloomfang` | rare | 32–50 dmg @ 1.6 spd, DPS ≈65.6, 7% crit dmg, 10% attack speed, 5% lifesteal |
| **Saber of Echoes** | `echosaber` | rare | 32–46 dmg @ 1.7 spd, DPS ≈66.3, 10% crit, +15% crit damage, 5% dmg |
| **Skyfall** | `skyfall` | epic | 38–58 dmg @ 1.35 spd, DPS ≈64.8, 10% damage, ×1.35 knockback, +30% crit damage |
| **Nightreaver** | `nightreaver` | epic | 36–54 dmg @ 1.45 spd, DPS ≈65.2, 5% crit, 10% attack speed, +25% crit damage |
| **Dawnbreaker** | `dawnbreaker` | legendary | 48–76 dmg @ 1.4 spd, DPS ≈86.8, 10% lifesteal, 20% attack speed, 10% damage, 10% crit |
| **Sunsever** | `sunsever` | legendary | 46–70 dmg @ 1.5 spd, DPS ≈87.0, 10% crit, 15% attack speed, 40% crit dmg, ×1.5 knockback |

## Shield (left hand) (`lhand`) — 12 items

| Item | ID | Rarity | Stats |
|---|---|---|---|
| **Buckler** | `buckler` | common | 2 armor |
| **Heater Shield** | `heatershield` | common | 2 dmg reduction |
| **Spiked Shield** | `spikes` | uncommon | 3 armor, 10% thorns |
| **Banded Shield** | `bandedshield` | uncommon | 7 armor, -5% attack speed |
| **Moonlit Aegis** | `moonlit` | magic | 7 dmg reduction, -10% attack speed |
| **Tortoise Shield** | `tortoise` | magic | 8 armor, 4 dmg reduction, -10% move speed |
| **Bulwark of Iron** | `bulwark` | rare | 8 armor, 8 dmg reduction, -12% attack speed |
| **Spikewall** | `spikewall` | rare | 7 armor, 5 dmg reduction, 20% thorns |
| **Emberwall** | `emberwall` | epic | 12 armor, 12 dmg reduction, -15% move speed |
| **Stormguard** | `stormguard` | epic | 10 armor, 8 dmg reduction, 24% thorns |
| **Aegis of the First King** | `firstking` | legendary | 5 armor, 30 dmg reduction, -15% atk speed, -10% move speed  |
| **Dragonbone Targe** | `dragonbone` | legendary | 15 armor, 15 dmg reduction, -15% move speed, 40% thorns |

## Helmet (`helmet`) — 12 items

| Item | ID | Rarity | Stats |
|---|---|---|---|
| **Cloth Hood** | `clothhood` | common | +20 max HP |
| **Leather Cap** | `leathcap` | common | 1 armor |
| **Iron Helm** | `ironhelm` | uncommon | 3 armor, +20 max hp|
| **Watchman's Helm** | `watchhelm` | uncommon | 1 vision, +15 max mana |
| **Dreamer's Circlet** | `dreamcirclet` | magic | +25 max mana, +0.2 mana/s regen |
| **Helm of the Hunt** | `huntvisor` | magic | 1.5 vision, +50 max hp |
| **Bastion Helm** | `bastionhelm` | rare | +50 max HP, 8 armor, -1 vision |
| **Crown of Thorns** | `thorncrown` | rare | +25 max hp, +0.4 mana/s regen, +40 max mana |
| **Crown of the Depths** | `deepcrown` | epic | +40 max HP, +0.6 mana/s regen, +60 max mana |
| **Dreadnought Casque** | `dreadhelm` | epic | +80 max HP, 10 armor, 1.5 vision |
| **Crown of the Endless Storm** | `stormcrown` | legendary | +100 max HP, 14 armor, 30 max mana, +0.3 mana/s regen |
| **Sovereign's Diadem** | `sovereign` | legendary | +50 max HP, +1 mana/s regen, 3 vision, +75 max mana |

## Armor (`armor`) — 12 items

| Item | ID | Rarity | Stats |
|---|---|---|---|
| **Traveler's Cloak** | `ragcloak` | common | +30 max HP |
| **Padded Jerkin** | `jerkin` | common | 3 armor |
| **Chainshirt** | `chain` | uncommon | 5 dmg reduction, -5% move speed |
| **Studded Vest** | `studdedvest` | uncommon | 3 armor, +20 max hp |
| **Silkweave Robe** | `silkrobe` | magic | +25 max HP, 5 armor |
| **Embersilk Vest** | `embersilk` | magic | +40 max HP, +0.5 hp/s regen |
| **Blackiron Hauberk** | `blackiron` | rare | -10% move speed, 15 armor, 25% thorns |
| **Vampire's Doublet** | `vampdoublet` | rare | 9 armor, 6 dmg reduction, +1 hp/s regen |
| **Wyrmscale Mail** | `wyrmscale` | epic | 10 dmg reduction, -14% move speed, 35% thorns |
| **Ghostweave Mantle** | `ghostweave` | epic | 10 armor, 5 dmg reduction, +1.2 HP/s regen |
| **Shroud of the Eternal** | `eternalshroud` | legendary | 10 dmg reduction, 15 armor, +2 hp/s regen, -10% move speed |
| **Armor of the Lion King** | `lionarmor` | legendary | 15 armor, +100 max hp, 45% thorns, +1 HP/s regen |

## Gloves (`gloves`) — 12 items

| Item | ID | Rarity | Stats |
|---|---|---|---|
| **Leather Gloves** | `glovelets` | common | 1 armor|
| **Workman's Gloves** | `workgloves` | common | +10 max hp |
| **Battlewraps** | `battlewraps` | uncommon | 2 armor, 5% damage |
| **Tactician's Gloves** | `tactigloves` | uncommon | 3% crit, ×1.15 knockback |
| **Gloves of Haste** | `hastegloves` | magic | 4% crit, +10% attack speed |
| **Shadowfist Wraps** | `shadowfist` | magic | +25 max hp, 7% damage |
| **Gauntlets of Force** | `forcegaunt` | rare | 5 armor, x1.25 knockback, 10% damage |
| **Grip of the Giant** | `giantgrip` | rare | 8 armor, -8% attack speed, 15% damage |
| **Bloodfang Grips** | `bloodfang` | epic | 10 armor, 8% damage, +35 max hp |
| **Thunderfists** | `thunderfists` | epic | 10% crit, -12% attack speed, 25% damage |
| **Gauntlets of the Titan** | `titangants` | legendary | +60 max HP, 15 armor, -10% attack speed, 20% damage |
| **Midnight Grips** | `nightgrips` | legendary | 15% crit, 10 armor, 15% damage, ×1.5 knockback |

## Boots (`boots`) — 12 items

| Item | ID | Rarity | Stats |
|---|---|---|---|
| **Worn Boots** | `wornboots` | common | 2 dmg reduction |
| **Strapped Sandals** | `sandals` | common | ×0.9 dash cd |
| **Ironbark Greaves** | `greaves` | uncommon | +20 max HP, 2 armor |
| **Marching Boots** | `marchboots` | uncommon | 3 armor, 5% move speed |
| **Swiftstep Boots** | `swiftstep` | magic | x0.8 dash cd, 10% move speed |
| **Moss-Tread Boots** | `mosstread` | magic | 5% move speed, 4 dmg reduction |
| **Boots of the Charger** | `chargerboots` | rare | +25 max HP, 5 armor, 15% move spped |
| **Silent Stalkers** | `stalkers` | rare | 5 dmg reduction, x0.7 dash cd, 12% move speed |
| **Groundshaker Boots** | `groundshaker` | epic | +30 max HP, 8 armor, 7 dmg reduction |
| **Stormstrider Greaves** | `stormstrider` | epic | 20% move speed, 6 dmg reduction, ×0.6 dash cd |
| **Treads of the West Wind** | `westwind` | legendary | +40 max HP, 10 armor, 25% move speed, ×0.5 dash cd |
| **Worldwaker Sabatons** | `worldwaker` | legendary | +50 max HP, 12 armor, 7 dmg reduction, ×0.7 dash cd |

## Ring (`ring`) — 12 items

| Item | ID | Rarity | Stats |
|---|---|---|---|
| **Copper Band** | `copperband` | common | +0.2 HP/s regen |
| **Brass Loop** | `brassloop` | common | 1 dmg reduction |
| **Eagle Eye Band** | `eagleye` | uncommon | 3% crit, 5% crit mult |
| **Slate Band** | `slateband` | uncommon | 3% lifesteal, 5% attack speed |
| **Bloodstone Ring** | `bloodstone` | magic | 5% lifesteal, +0.5 HP/s regen |
| **Ring of the Adder** | `adderring` | magic | 7% crit, 10% attack speed |
| **Signet of Vitality** | `vitalsignet` | rare | 3 dmg reduction, 7% lifesteal, +0.7 HP/s regen |
| **Thunderfoot Ring** | `thurering` | rare | 4 dmg reduction, 8% crit, 15% crit mult |
| **Signet of the Void** | `voidsignet` | epic | 15% attack speed, +30% crit mult, 5% crit |
| **Ring of the Martyr** | `martyrband` | epic | 10% lifesteal, +1 hp/s regen, +20% crit mult |
| **Eye of the Dragon** | `dragoneye` | legendary | 5 dmg reduction, 15% crit, 10% lifesteal, 50% crit mult |
| **Seal of Kings** | `kingseal` | legendary | 5% crit, 25% attack speed, +25% crit mult, +2 HP/s regen |

## Amulet (`amulet`) — 12 items

| Item | ID | Rarity | Stats |
|---|---|---|---|
| **Bone Charm** | `bonecharm` | common | ×0.9 dash cd |
| **Lucky Bead** | `luckybead` | common | +5 max mana |
| **Tooth Necklace** | `toothneck` | uncommon | 3% lifesteal, +0.3 HP/s regen |
| **Moonstone Amulet** | `moonstone` | uncommon | +10 max mana, +0.2 mana/s regen |
| **Amulet of the Rift** | `riftcharm` | magic | ×0.85 dash cd, +15 max mana |
| **Amulet of Farsight** | `farsight` | magic | +0.3 mana/s regen, +0.5 HP/s regen |
| **Talon of the Beast** | `talonbeast` | rare | 6% lifesteal, +0.6 HP/s regen, 15% thorns |
| **Grand Medallion** | `grandmedal` | rare | +25 max mana, ×0.8 dash cd, +0.4 mana/s regen |
| **Talisman of Storms** | `stormtalis` | epic | +35 max mana, +0.5 mana/s regen, x0.75 dash cd  |
| **Heart of the Mountain** | `mountainheart` | epic | 7% lifesteal, +0.8 HP/s regen, 25% thorns|
| **Star of the First Age** | `firststar` | legendary | 10% lifesteal, 30% thorns, ×0.75 dash cd, +1 HP/s regen |
| **Pendant of Ruin** | `ruinpendant` | legendary | x0.7 dash cd, +1.5 HP/s regen, +0.7 mana/s regen, +50 max mana |

---

## Coverage check

| Slot | common | uncommon | magic | rare | epic | legendary |
|---|---|---|---|---|---|---|
| Weapon (right hand) | 2 | 2 | 2 | 2 | 2 | 2 |
| Shield (left hand) | 2 | 2 | 2 | 2 | 2 | 2 |
| Helmet | 2 | 2 | 2 | 2 | 2 | 2 |
| Armor | 2 | 2 | 2 | 2 | 2 | 2 |
| Gloves | 2 | 2 | 2 | 2 | 2 | 2 |
| Boots | 2 | 2 | 2 | 2 | 2 | 2 |
| Ring | 2 | 2 | 2 | 2 | 2 | 2 |
| Amulet | 2 | 2 | 2 | 2 | 2 | 2 |