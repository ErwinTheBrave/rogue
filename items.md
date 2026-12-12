# Item List — 96 items

Auto-generated from `rogue.html`. Every slot × rarity combination has at least 2 items.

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
| **Worn Cleaver** | `cleaver` | common | 22–48 dmg @ 1.1 spd, DPS ≈38.5, 6% attack speed |
| **Iron Blade** | `ironblade` | uncommon | 26–34 dmg @ 1.5 spd, DPS ≈45.0, 5% lifesteal, 7% damage |
| **Woodcutter's Axe** | `woodaxe` | uncommon | 26–49 dmg @ 1.2 spd, DPS ≈45.0, 5% crit, 9% attack speed |
| **Moss-eaten Claymore** | `claymore` | magic | 32–57 dmg @ 1.1 spd, DPS ≈49.0, 6% crit, 12% attack speed |
| **Silver Saber** | `silversaber` | magic | 26–42 dmg @ 1.45 spd, DPS ≈49.3, 5% crit, 8% damage |
| **Gloomfang** | `gloomfang` | rare | 32–50 dmg @ 1.6 spd, DPS ≈65.6, 7% crit, 11% attack speed, 8% damage |
| **Saber of Echoes** | `echosaber` | rare | 32–46 dmg @ 1.7 spd, DPS ≈66.3, 6% damage, ×1.35 knockback, +15% crit damage |
| **Skyfall** | `skyfall` | epic | 38–58 dmg @ 1.35 spd, DPS ≈64.8, 8% lifesteal, 16% attack speed, +32% crit damage |
| **Nightreaver** | `nightreaver` | epic | 36–54 dmg @ 1.45 spd, DPS ≈65.2, 5% crit, 10% attack speed, +25% crit damage |
| **Dawnbreaker** | `dawnbreaker` | legendary | 48–76 dmg @ 1.4 spd, DPS ≈86.8, 11% lifesteal, 20% attack speed, 8% damage, ×1.55 knockback |
| **Sunsever** | `sunsever` | legendary | 46–70 dmg @ 1.5 spd, DPS ≈87.0, 8% crit, 17% attack speed, 13% damage, ×1.46 knockback |

## Shield (left hand) (`lhand`) — 12 items

| Item | ID | Rarity | Stats |
|---|---|---|---|
| **Buckler** | `buckler` | common | 6 thorns |
| **Heater Shield** | `heatershield` | common | -8% attack speed |
| **Spiked Shield** | `spikes` | uncommon | 6 armor (×0.95/pt), −5 dmg per hit (flat) |
| **Banded Shield** | `bandedshield` | uncommon | 7 armor (×0.95/pt), -8% attack speed |
| **Moonlit Aegis** | `moonlit` | magic | −5 dmg per hit (flat), -8% move speed |
| **Tortoise Shield** | `tortoise` | magic | -6% move speed, -8% attack speed |
| **Bulwark of Iron** | `bulwark` | rare | 8 armor (×0.95/pt), −10 dmg per hit (flat), -12% move speed |
| **Spikewall** | `spikewall` | rare | 7 armor (×0.95/pt), −6 dmg per hit (flat), -11% move speed |
| **Emberwall** | `emberwall` | epic | 12 armor (×0.95/pt), −12 dmg per hit (flat), -15% move speed |
| **Stormguard** | `stormguard` | epic | 11 armor (×0.95/pt), −12 dmg per hit (flat), 24 thorns |
| **Aegis of the First King** | `firstking` | legendary | −7 dmg per hit (flat), -15% move speed, -13% attack speed, 24 thorns |
| **Dragonbone Targe** | `dragonbone` | legendary | −13 dmg per hit (flat), -16% move speed, -23% attack speed, 16 thorns |

## Helmet (`helmet`) — 12 items

| Item | ID | Rarity | Stats |
|---|---|---|---|
| **Cloth Hood** | `clothhood` | common | +25 max HP |
| **Leather Cap** | `leathcap` | common | +18 max HP |
| **Iron Helm** | `ironhelm` | uncommon | +0.5 mana/s regen, +14 max mana |
| **Watchman's Helm** | `watchhelm` | uncommon | 1.1 vision, +13 max mana |
| **Dreamer's Circlet** | `dreamcirclet` | magic | +24 max HP, +0.5 mana/s regen |
| **Helm of the Hunt** | `huntvisor` | magic | 1.6 vision, +8 max mana |
| **Bastion Helm** | `bastionhelm` | rare | +44 max HP, +0.4 mana/s regen, +17 max mana |
| **Crown of Thorns** | `thorncrown` | rare | -1.3 vision, +0.4 mana/s regen, +14 max mana |
| **Crown of the Depths** | `deepcrown` | epic | +44 max HP, +0.7 mana/s regen, +17 max mana |
| **Dreadnought Casque** | `dreadhelm` | epic | +37 max HP, 8 armor (×0.95/pt), 1.4 vision |
| **Crown of the Endless Storm** | `stormcrown` | legendary | +50 max HP, 14 armor (×0.95/pt), 2.9 vision, +1.0 mana/s regen |
| **Sovereign's Diadem** | `sovereign` | legendary | +44 max HP, 10 armor (×0.95/pt), 3 vision, +25 max mana |

## Armor (`armor`) — 12 items

| Item | ID | Rarity | Stats |
|---|---|---|---|
| **Traveler's Cloak** | `ragcloak` | common | +10 max HP |
| **Padded Jerkin** | `jerkin` | common | 6 thorns |
| **Chainshirt** | `chain` | uncommon | −3 dmg per hit (flat), -6% move speed |
| **Studded Vest** | `studdedvest` | uncommon | −6 dmg per hit (flat), -9% move speed |
| **Silkweave Robe** | `silkrobe` | magic | +23 max HP, 9 armor (×0.95/pt) |
| **Embersilk Vest** | `embersilk` | magic | +20 max HP, −5 dmg per hit (flat) |
| **Blackiron Hauberk** | `blackiron` | rare | +18 max HP, 7 armor (×0.95/pt), +0.8 HP/s regen |
| **Vampire's Doublet** | `vampdoublet` | rare | 9 armor (×0.95/pt), −10 dmg per hit (flat), -8% move speed |
| **Wyrmscale Mail** | `wyrmscale` | epic | −10 dmg per hit (flat), -14% move speed, 23 thorns |
| **Ghostweave Mantle** | `ghostweave` | epic | 10 armor (×0.95/pt), −5 dmg per hit (flat), +1.1 HP/s regen |
| **Shroud of the Eternal** | `eternalshroud` | legendary | +31 max HP, 18 armor (×0.95/pt), −9 dmg per hit (flat), -11% move speed |
| **Armor of the Lion King** | `lionarmor` | legendary | 17 armor (×0.95/pt), -12% move speed, 24 thorns, +1.5 HP/s regen |

## Gloves (`gloves`) — 12 items

| Item | ID | Rarity | Stats |
|---|---|---|---|
| **Leather Gloves** | `glovelets` | common | 9% attack speed |
| **Workman's Gloves** | `workgloves` | common | 4% crit |
| **Battlewraps** | `battlewraps` | uncommon | 5 armor (×0.95/pt), 5% damage |
| **Tactician's Gloves** | `tactigloves` | uncommon | 3% crit, ×1.14 knockback |
| **Gloves of Haste** | `hastegloves` | magic | +18 max HP, 9 armor (×0.95/pt) |
| **Shadowfist Wraps** | `shadowfist` | magic | 7% attack speed, ×1.36 knockback |
| **Gauntlets of Force** | `forcegaunt` | rare | +37 max HP, 7% crit, 10% damage |
| **Grip of the Giant** | `giantgrip` | rare | 8 armor (×0.95/pt), -8% attack speed, 7% damage |
| **Bloodfang Grips** | `bloodfang` | epic | 13 armor (×0.95/pt), 8% damage, ×1.17 knockback |
| **Thunderfists** | `thunderfists` | epic | 10% crit, -18% attack speed, 8% damage |
| **Gauntlets of the Titan** | `titangants` | legendary | +58 max HP, 18 armor (×0.95/pt), -12% attack speed, ×1.64 knockback |
| **Midnight Grips** | `nightgrips` | legendary | 9% crit, -20% attack speed, 16% damage, ×1.54 knockback |

## Boots (`boots`) — 12 items

| Item | ID | Rarity | Stats |
|---|---|---|---|
| **Worn Boots** | `wornboots` | common | −4 dmg per hit (flat) |
| **Strapped Sandals** | `sandals` | common | ×0.89 dash cd |
| **Ironbark Greaves** | `greaves` | uncommon | +18 max HP, 4 armor (×0.95/pt) |
| **Marching Boots** | `marchboots` | uncommon | 5 armor (×0.95/pt), ×0.85 dash cd |
| **Swiftstep Boots** | `swiftstep` | magic | +16 max HP, 10% move speed |
| **Moss-Tread Boots** | `mosstread` | magic | 9% move speed, ×0.82 dash cd |
| **Boots of the Charger** | `chargerboots` | rare | +45 max HP, 12 armor (×0.95/pt), −4 dmg per hit (flat) |
| **Silent Stalkers** | `stalkers` | rare | +31 max HP, 10 armor (×0.95/pt), −5 dmg per hit (flat) |
| **Groundshaker Boots** | `groundshaker` | epic | +53 max HP, 8 armor (×0.95/pt), −10 dmg per hit (flat) |
| **Stormstrider Greaves** | `stormstrider` | epic | 10 armor (×0.95/pt), −12 dmg per hit (flat), ×0.73 dash cd |
| **Treads of the West Wind** | `westwind` | legendary | +38 max HP, 11 armor (×0.95/pt), 12% move speed, ×0.64 dash cd |
| **Worldwaker Sabatons** | `worldwaker` | legendary | +29 max HP, 17 armor (×0.95/pt), −6 dmg per hit (flat), ×0.78 dash cd |

## Ring (`ring`) — 12 items

| Item | ID | Rarity | Stats |
|---|---|---|---|
| **Copper Band** | `copperband` | common | +0.7 HP/s regen |
| **Brass Loop** | `brassloop` | common | −2 dmg per hit (flat) |
| **Eagle Eye Band** | `eagleye` | uncommon | 4% lifesteal, +0.6 HP/s regen |
| **Slate Band** | `slateband` | uncommon | 5% lifesteal, 9% attack speed |
| **Bloodstone Ring** | `bloodstone` | magic | −3 dmg per hit (flat), +0.8 HP/s regen |
| **Ring of the Adder** | `adderring` | magic | 6% lifesteal, 12% attack speed |
| **Signet of Vitality** | `vitalsignet` | rare | 4% crit, 4% lifesteal, +0.8 HP/s regen |
| **Thunderfoot Ring** | `thurering` | rare | −9 dmg per hit (flat), 6% crit, 13% attack speed |
| **Signet of the Void** | `voidsignet` | epic | 16% attack speed, +34% crit damage, +0.6 HP/s regen |
| **Ring of the Martyr** | `martyrband` | epic | 6% crit, 11% attack speed, +21% crit damage |
| **Eye of the Dragon** | `dragoneye` | legendary | −8 dmg per hit (flat), 13% crit, 11% lifesteal, +1.2 HP/s regen |
| **Seal of Kings** | `kingseal` | legendary | 5% crit, 15% attack speed, +24% crit damage, +0.8 HP/s regen |

## Amulet (`amulet`) — 12 items

| Item | ID | Rarity | Stats |
|---|---|---|---|
| **Bone Charm** | `bonecharm` | common | ×0.83 dash cd |
| **Lucky Bead** | `luckybead` | common | +8 max mana |
| **Tooth Necklace** | `toothneck` | uncommon | ×0.84 dash cd, +0.8 HP/s regen |
| **Moonstone Amulet** | `moonstone` | uncommon | 9 thorns, ×0.84 dash cd |
| **Amulet of the Rift** | `riftcharm` | magic | ×0.88 dash cd, +11 max mana |
| **Amulet of Farsight** | `farsight` | magic | 5% lifesteal, +0.6 HP/s regen |
| **Talon of the Beast** | `talonbeast` | rare | 6% lifesteal, +1.0 HP/s regen, +0.6 mana/s regen |
| **Grand Medallion** | `grandmedal` | rare | 14 thorns, ×0.77 dash cd, +0.6 mana/s regen |
| **Talisman of Storms** | `stormtalis` | epic | 20 thorns, ×0.79 dash cd, +0.8 HP/s regen |
| **Heart of the Mountain** | `mountainheart` | epic | 9% lifesteal, 18 thorns, ×0.7 dash cd |
| **Star of the First Age** | `firststar` | legendary | 6% lifesteal, 15 thorns, ×0.75 dash cd, +1.6 HP/s regen |
| **Pendant of Ruin** | `ruinpendant` | legendary | 10% lifesteal, +1.3 HP/s regen, +0.7 mana/s regen, +22 max mana |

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