# Item List — 102 items

**Source of truth for item stats.** Every slot × rarity combination has at least 2 items.
After editing this file run `python sync_items.py` — it rewrites the bonus tables in `rogue.html` from here (the code never writes back to this document).

**Rarities (rarest → most common):** legendary · epic · rare · magic · uncommon · common

**Price:** every item has a fixed gold price in its `Price` column — an item property, not derived at runtime. Prices are currently uniform per rarity: common 150 · uncommon 210 · magic 280 · rare 360 · epic 450 · legendary 600 — and any row can be hand-tuned away from its rarity default. Traders sell at exactly that price.

**Slot abbreviations:** rhand = weapon · lhand = shield · vis = vision distance (cells)

---

## Bonuses per item type

Each item type rolls bonuses only from its own pool (reworked at load time, deterministic per item).

| Slot | Bonus pool |
|---|---|
| **Helmet** | HP · armor · vision (can be negative on 3+ bonus items) · mana regen (small) · max mana |
| **Armor** | HP · armor · HP regen (small) · thorns · move speed (**only negative** — the price of the other bonuses) · block |
| **Gloves** | HP · armor · dmg mult · crit · knockback · atk spd mult (can be negative on 3+ bonus items) |
| **Boots** | HP · armor · move speed · dash cd · block · evasion |
| **Ring** | crit · crit mult · atk spd mult · lifesteal · HP regen (small) · block · evasion · armor pierce|
| **Amulet** | max mana · mana regen (small) · HP regen (small) · lifesteal · thorns · dash cd · skill cd · vision |
| **Weapon** | dmg mult · crit · crit mult · lifesteal · armor pierce · atk spd mult · knockback — plus the weapon's base DMG range and ATK SPD |
| **Shield** | armor · block · thorns · atk spd mult (**only negative** — the price of the other bonuses) · move speed (**only negative** — the price of the other bonuses) |

**Armor vs block:** armor is flat points — every point multiplies damage taken by 0.95 (removes 5% of the *remaining* damage, diminishing, never fully immune). Block is a flat number subtracted *after* armor (min damage 1). Total: `max(1, dmg × 0.95^armor − block)`.

**Bonus count by rarity:** common 1 · uncommon 2 · magic 2 · rare 3 · epic 3 · legendary 4 (values scale up per tier; Old Sword stays bonus-free).


## Weapon (right hand) (`rhand`) — 12 items

| Icon | Item | ID | Rarity | Stats | Price | Description |
|---|---|---|---|---|---|---|
| <img src="assets/oldsword.png" width="24"> | **Old Sword** | `oldsword` | common | 22–30 dmg @ 1.5 spd, DPS ≈39.0 | 150 g | A family heirloom, worn thin by a thousand desperate nights. |
| <img src="assets/cleaver.png" width="24"> | **Worn Cleaver** | `cleaver` | common | 22–48 dmg @ 1.1 spd, DPS ≈38.5 | 150 g | A butcher's blade, chipped but still honest about its work. |
| <img src="assets/ironblade.png" width="24"> | **Iron Blade** | `ironblade` | uncommon | 26–34 dmg @ 1.5 spd, DPS ≈45.0, 5% dmg | 210 g | Standard steel. Dependable as a locked door. |
| <img src="assets/woodaxe.png" width="24"> | **Woodcutter's Axe** | `woodaxe` | uncommon | 26–49 dmg @ 1.2 spd, DPS ≈45.0, 5% crit dmg | 210 g | Fells trees. Fells other things, too. |
| <img src="assets/claymore.png" width="24"> | **Moss-eaten Claymore** | `claymore` | magic | 32–57 dmg @ 1.1 spd, DPS ≈49.0, x1.2 knockback, 10% crit dmg | 280 g | The moss claims what the maintenance refused. |
| <img src="assets/silversaber.png" width="24"> | **Silver Saber** | `silversaber` | magic | 26–40 dmg @ 1.5 spd, DPS ≈49.3, 7% crit, 7% attack speed | 280 g | Silvered and curved, honed for moonlit duels. |
| <img src="assets/gloomfang.png" width="24"> | **Gloomfang** | `gloomfang` | rare | 32–50 dmg @ 1.6 spd, DPS ≈65.6, 7% crit dmg, 10% attack speed, 5% lifesteal | 360 g | A void-forged fang that hums when the lights go out. |
| <img src="assets/echosaber.png" width="24"> | **Saber of Echoes** | `echosaber` | rare | 32–46 dmg @ 1.7 spd, DPS ≈66.3, 10% crit, +15% crit damage, 3 armor pierce | 360 g | Strikes twice: once for you, once for the echo. |
| <img src="assets/skyfall.png" width="24"> | **Skyfall** | `skyfall` | epic | 38–58 dmg @ 1.35 spd, DPS ≈64.8, 4 armor pierce, ×1.35 knockback, +30% crit damage | 450 g | A shard of frozen sky, light as a promise. |
| <img src="assets/nightreaver.png" width="24"> | **Nightreaver** | `nightreaver` | epic | 36–54 dmg @ 1.45 spd, DPS ≈65.2, 5% crit, 10% attack speed, +25% crit damage | 450 g | Stars wheel along its edge; the night leans in to watch. |
| <img src="assets/dawnbreaker.png" width="24"> | **Dawnbreaker** | `dawnbreaker` | legendary | 48–76 dmg @ 1.4 spd, DPS ≈86.8, 10% lifesteal, 20% attack speed, 10% damage, 10% crit | 600 g | The first light of morning, folded into a blade. |
| <img src="assets/sunsever.png" width="24"> | **Sunsever** | `sunsever` | legendary | 46–70 dmg @ 1.5 spd, DPS ≈87.0, 10% crit, 15% attack speed, 40% crit dmg, 6 armor pierce | 600 g | Cuts so clean the shadow follows a beat late. |

## Shield (left hand) (`lhand`) — 12 items

| Icon | Item | ID | Rarity | Stats | Price | Description |
|---|---|---|---|---|---|---|
| <img src="assets/buckler.png" width="24"> | **Buckler** | `buckler` | common | 2 armor | 150 g | Small enough to forget. Heavy enough to matter. |
| <img src="assets/heatershield.png" width="24"> | **Heater Shield** | `heatershield` | common | 2 block | 150 g | A knight's classic, painted with old campaigns. |
| <img src="assets/spikes.png" width="24"> | **Spiked Shield** | `spikes` | uncommon | 3 armor, 10% thorns | 210 g | Holding it is a terrible idea for everyone else. |
| <img src="assets/bandedshield.png" width="24"> | **Banded Shield** | `bandedshield` | uncommon | 7 armor, -5% attack speed | 210 g | Reinforced with honest bands of iron. |
| <img src="assets/moonlit.png" width="24"> | **Moonlit Aegis** | `moonlit` | magic | 7 block, -10% attack speed | 280 g | Moonlight sleeps on its face. |
| <img src="assets/tortoise.png" width="24"> | **Tortoise Shield** | `tortoise` | magic | 8 armor, 4 block, -10% move speed | 280 g | Slow is another word for unbreakable. |
| <img src="assets/bulwark.png" width="24"> | **Bulwark of Iron** | `bulwark` | rare | 8 armor, 8 block, -12% attack speed | 360 g | A wall that follows you. |
| <img src="assets/spikewall.png" width="24"> | **Spikewall** | `spikewall` | rare | 7 armor, 5 block, 20% thorns | 360 g | Grab it and regret it. |
| <img src="assets/emberwall.png" width="24"> | **Emberwall** | `emberwall` | epic | 12 armor, 12 block, -15% move speed | 450 g | Still warm from a fire it once survived. |
| <img src="assets/stormguard.png" width="24"> | **Stormguard** | `stormguard` | epic | 10 armor, 8 block, 24% thorns | 450 g | Lightning kites off its storm-blue steel. |
| <img src="assets/firstking.png" width="24"> | **Aegis of the First King** | `firstking` | legendary | 5 armor, 30 block, -15% atk speed, -10% move speed | 600 g | Carried by the guard that never broke. |
| <img src="assets/dragonbone.png" width="24"> | **Dragonbone Targe** | `dragonbone` | legendary | 15 armor, 15 block, -15% move speed, 40% thorns | 600 g | A targe cut from a beast that refused to die. |

## Two-Handed Weapon (`rhand`, `twoh`) — 6 items

Two-handed weapons are rhand items flagged `twoh` in `rogue.html`. Equipping one **stows your shield**; equipping a shield **stows the two-handed weapon** (you fall back to bare fists, 22–30 @ 1.5). They hit far harder but swing slower. One per rarity. The flag lives in the code's `ITEMS` literal — `sync_items.py` only syncs stats from this table.

| Icon | Item | ID | Rarity | Stats | Price | Description |
|---|---|---|---|---|---|---|
| <img src="assets/rustgreatsword.png" width="24"> | **Rusty Greatsword** | `rustgreatsword` | common | 34–62 dmg @ 1 spd, DPS ≈48.0, 5% dmg | 150 g | Rust is just metal eating its own past. |
| <img src="assets/bandedaxe.png" width="24"> | **Banded Greataxe** | `bandedaxe` | uncommon | 40–74 dmg @ 0.95 spd, DPS ≈54.1, 5% crit dmg, ×1.25 knockback | 210 g | Gold bands, iron argument. |
| <img src="assets/runegreatblade.png" width="24"> | **Runed Greatblade** | `runegreatblade` | magic | 48–82 dmg @ 1.1 spd, DPS ≈71.5, 7% crit, 3 armor pierce | 280 g | The runes drink a little mana with every swing. |
| <img src="assets/duskrender.png" width="24"> | **Duskrender** | `duskrender` | rare | 64–106 dmg @ 0.95 spd, DPS ≈80.8, 10% crit, 15% crit dmg, 5% lifesteal | 360 g | It finishes whatever the daylight started. |
| <img src="assets/eclipsereaver.png" width="24"> | **Eclipse Reaver** | `eclipsereaver` | epic | 70–114 dmg @ 1 spd, DPS ≈92.0, 15% dmg, ×1.35 knockback, 12% attack speed | 450 g | A ring of fire around a swallowed sun. |
| <img src="assets/worldbreaker.png" width="24"> | **Worldbreaker** | `worldbreaker` | legendary | 84–132 dmg @ 1.1 spd, DPS ≈118.8, 15% crit, 15% dmg, 25% crit dmg, 8 armor pierce | 600 g | Built to open graves. Opens everything else, too. |

## Helmet (`helmet`) — 12 items

| Icon | Item | ID | Rarity | Stats | Price | Description |
|---|---|---|---|---|---|---|
| <img src="assets/clothhood.png" width="24"> | **Cloth Hood** | `clothhood` | common | +20 max HP | 150 g | Keeps the dawn off your nose. |
| <img src="assets/leathcap.png" width="24"> | **Leather Cap** | `leathcap` | common | 1 armor | 150 g | Boiled leather. More hope than helmet. |
| <img src="assets/ironhelm.png" width="24"> | **Iron Helm** | `ironhelm` | uncommon | 3 armor, +20 max hp | 210 g | Heavy, dented, honest. |
| <img src="assets/watchhelm.png" width="24"> | **Watchman's Helm** | `watchhelm` | uncommon | 1 vision, +15 max mana | 210 g | The watch always sees a little more. |
| <img src="assets/dreamcirclet.png" width="24"> | **Dreamer's Circlet** | `dreamcirclet` | magic | +25 max mana, +0.2 mana/s regen | 280 g | A thin silver ring that hums with borrowed sleep. |
| <img src="assets/huntvisor.png" width="24"> | **Helm of the Hunt** | `huntvisor` | magic | 1.5 vision, +50 max hp | 280 g | The gaze of something that hunts for a living. |
| <img src="assets/bastionhelm.png" width="24"> | **Bastion Helm** | `bastionhelm` | rare | +50 max HP, 8 armor, -1 vision | 360 g | So much steel it costs you the view. |
| <img src="assets/thorncrown.png" width="24"> | **Crown of Thorns** | `thorncrown` | rare | +25 max hp, +0.4 mana/s regen, +40 max mana | 360 g | A crown that pays its debts in patience. |
| <img src="assets/deepcrown.png" width="24"> | **Crown of the Depths** | `deepcrown` | epic | +40 max HP, +0.6 mana/s regen, +60 max mana | 450 g | Cold pressure at the deep; calm under the crown. |
| <img src="assets/dreadhelm.png" width="24"> | **Dreadnought Casque** | `dreadhelm` | epic | +80 max HP, 10 armor, 1.5 vision | 450 g | It wears the skull of whatever scared it first. |
| <img src="assets/stormcrown.png" width="24"> | **Crown of the Endless Storm** | `stormcrown` | legendary | +100 max HP, 14 armor, 30 max mana, +0.3 mana/s regen | 600 g | Thunder answers when it is called. |
| <img src="assets/sovereign.png" width="24"> | **Sovereign's Diadem** | `sovereign` | legendary | +50 max HP, +1 mana/s regen, 3 vision, +75 max mana | 600 g | Authority, worn lightly. |

## Armor (`armor`) — 12 items

| Icon | Item | ID | Rarity | Stats | Price | Description |
|---|---|---|---|---|---|---|
| <img src="assets/ragcloak.png" width="24"> | **Traveler's Cloak** | `ragcloak` | common | +30 max HP | 150 g | Half cloak, half prayer. |
| <img src="assets/jerkin.png" width="24"> | **Padded Jerkin** | `jerkin` | common | 3 armor | 150 g | Padded well enough to lie about it. |
| <img src="assets/chain.png" width="24"> | **Chainshirt** | `chain` | uncommon | 5 block, -5% move speed | 210 g | A hundred rings and one long sigh. |
| <img src="assets/studdedvest.png" width="24"> | **Studded Vest** | `studdedvest` | uncommon | 3 armor, +20 max hp | 210 g | Rivets everywhere; so are the dents. |
| <img src="assets/silkrobe.png" width="24"> | **Silkweave Robe** | `silkrobe` | magic | +25 max HP, 5 armor | 280 g | Woven by hands that never learned calluses. |
| <img src="assets/embersilk.png" width="24"> | **Embersilk Vest** | `embersilk` | magic | +40 max HP, +0.5 hp/s regen | 280 g | Spun from the cocoons of fire moths. |
| <img src="assets/blackiron.png" width="24"> | **Blackiron Hauberk** | `blackiron` | rare | -10% move speed, 15 armor, 25% thorns | 360 g | Thorns in the metal, weight in the soul. |
| <img src="assets/vampdoublet.png" width="24"> | **Vampire's Doublet** | `vampdoublet` | rare | 9 armor, 6 block, +1 hp/s regen | 360 g | It drinks whatever reaches it. |
| <img src="assets/wyrmscale.png" width="24"> | **Wyrmscale Mail** | `wyrmscale` | epic | 10 block, -14% move speed, 35% thorns | 450 g | Shed by a wyrm that resented losing. |
| <img src="assets/ghostweave.png" width="24"> | **Ghostweave Mantle** | `ghostweave` | epic | 10 armor, 5 block, +1.2 HP/s regen | 450 g | Light as a memory, kind as rain. |
| <img src="assets/eternalshroud.png" width="24"> | **Shroud of the Eternal** | `eternalshroud` | legendary | 10 block, 15 armor, +2 hp/s regen, -10% move speed | 600 g | Death gets bored of waiting eventually. |
| <img src="assets/lionarmor.png" width="24"> | **Armor of the Lion King** | `lionarmor` | legendary | 15 armor, +100 max hp, 45% thorns, +1 HP/s regen | 600 g | The pride walks one step behind you. |

## Gloves (`gloves`) — 12 items

| Icon | Item | ID | Rarity | Stats | Price | Description |
|---|---|---|---|---|---|---|
| <img src="assets/glovelets.png" width="24"> | **Leather Gloves** | `glovelets` | common | 1 armor | 150 g | Thin leather, thinner hopes. |
| <img src="assets/workgloves.png" width="24"> | **Workman's Gloves** | `workgloves` | common | +10 max hp | 150 g | Honest labor, honest holes. |
| <img src="assets/battlewraps.png" width="24"> | **Battlewraps** | `battlewraps` | uncommon | 2 armor, 5% damage | 210 g | Knuckles first, questions later. |
| <img src="assets/tactigloves.png" width="24"> | **Tactician's Gloves** | `tactigloves` | uncommon | 3% crit, ×1.15 knockback | 210 g | Fingertips that count your chances. |
| <img src="assets/hastegloves.png" width="24"> | **Gloves of Haste** | `hastegloves` | magic | 4% crit, +10% attack speed | 280 g | Hands that refuse to be late. |
| <img src="assets/shadowfist.png" width="24"> | **Shadowfist Wraps** | `shadowfist` | magic | +25 max hp, 7% damage | 280 g | Punches from the dark side of things. |
| <img src="assets/forcegaunt.png" width="24"> | **Gauntlets of Force** | `forcegaunt` | rare | 5 armor, x1.25 knockback, 10% damage | 360 g | Every blow lands twice: once here, once there. |
| <img src="assets/giantgrip.png" width="24"> | **Grip of the Giant** | `giantgrip` | rare | 8 armor, -8% attack speed, 15% damage | 360 g | A giant's handshake, permanently. |
| <img src="assets/bloodfang.png" width="24"> | **Bloodfang Grips** | `bloodfang` | epic | 10 armor, 8% damage, +35 max hp | 450 g | It bites back on your behalf. |
| <img src="assets/thunderfists.png" width="24"> | **Thunderfists** | `thunderfists` | epic | 10% crit, -12% attack speed, 25% damage | 450 g | Slow swings, loud conclusions. |
| <img src="assets/titangants.png" width="24"> | **Gauntlets of the Titan** | `titangants` | legendary | +60 max HP, 15 armor, -10% attack speed, 20% damage | 600 g | Titan-forged. Your arms will file a complaint. |
| <img src="assets/nightgrips.png" width="24"> | **Midnight Grips** | `nightgrips` | legendary | 15% crit, 10 armor, 15% damage, ×1.5 knockback | 600 g | Midnight, stitched to your knuckles. |

## Boots (`boots`) — 12 items

| Icon | Item | ID | Rarity | Stats | Price | Description |
|---|---|---|---|---|---|---|
| <img src="assets/wornboots.png" width="24"> | **Worn Boots** | `wornboots` | common | 2 block | 150 g | They have seen more road than you have. |
| <img src="assets/sandals.png" width="24"> | **Strapped Sandals** | `sandals` | common | ×0.9 dash cd | 150 g | Barely footwear. Mostly momentum. |
| <img src="assets/greaves.png" width="24"> | **Ironbark Greaves** | `greaves` | uncommon | +20 max HP, 2 armor | 210 g | Bark-hard leather that outlasts its owner. |
| <img src="assets/marchboots.png" width="24"> | **Marching Boots** | `marchboots` | uncommon | 3 armor, 5% move speed | 210 g | Issue-grade mile-eaters. |
| <img src="assets/swiftstep.png" width="24"> | **Swiftstep Boots** | `swiftstep` | magic | x0.8 dash cd, 10% move speed | 280 g | The ground has to catch up to you. |
| <img src="assets/mosstread.png" width="24"> | **Moss-Tread Boots** | `mosstread` | magic | 5% move speed, 4 block | 280 g | Soft-footed, even on stone. |
| <img src="assets/chargerboots.png" width="24"> | **Boots of the Charger** | `chargerboots` | rare | +25 max HP, 5 armor, 15% move speed | 360 g | Built for the second impact. |
| <img src="assets/stalkers.png" width="24"> | **Silent Stalkers** | `stalkers` | rare | 18% evasion, x0.7 dash cd, 12% move speed | 360 g | You will never hear them arrive. |
| <img src="assets/groundshaker.png" width="24"> | **Groundshaker Boots** | `groundshaker` | epic | +30 max HP, 8 armor, 7 block | 450 g | They arrive first. |
| <img src="assets/stormstrider.png" width="24"> | **Stormstrider Greaves** | `stormstrider` | epic | 20% move speed, 6 block, ×0.6 dash cd | 450 g | Haste has its privileges. |
| <img src="assets/westwind.png" width="24"> | **Treads of the West Wind** | `westwind` | legendary | 30% evasion, 10 armor, 25% move speed, ×0.5 dash cd | 600 g | Fast enough to become a rumor. |
| <img src="assets/worldwaker.png" width="24"> | **Worldwaker Sabatons** | `worldwaker` | legendary | +50 max HP, 12 armor, 7 block, ×0.7 dash cd | 600 g | Every step argues with the map. |

## Ring (`ring`) — 12 items

| Icon | Item | ID | Rarity | Stats | Price | Description |
|---|---|---|---|---|---|---|
| <img src="assets/copperband.png" width="24"> | **Copper Band** | `copperband` | common | +0.2 HP/s regen | 150 g | A warm circle for cold nights. |
| <img src="assets/brassloop.png" width="24"> | **Brass Loop** | `brassloop` | common | 1 block | 150 g | Brass, luck, and a small prayer. |
| <img src="assets/eagleye.png" width="24"> | **Eagle Eye Band** | `eagleye` | uncommon | 3% crit, 5% crit mult | 210 g | The eagle notices what you miss. |
| <img src="assets/slateband.png" width="24"> | **Slate Band** | `slateband` | uncommon | 3% lifesteal, 5% attack speed | 210 g | A steady hand and a stolen drop of blood. |
| <img src="assets/bloodstone.png" width="24"> | **Bloodstone Ring** | `bloodstone` | magic | 5% lifesteal, +0.5 HP/s regen | 280 g | It keeps a small account of violence. |
| <img src="assets/adderring.png" width="24"> | **Ring of the Adder** | `adderring` | magic | 7% crit, 10% attack speed | 280 g | The adder strikes first, and then again. |
| <img src="assets/vitalsignet.png" width="24"> | **Signet of Vitality** | `vitalsignet` | rare | 3 block, 7% lifesteal, +0.7 HP/s regen | 360 g | Life, leaking in slowly. |
| <img src="assets/thurering.png" width="24"> | **Thunderfoot Ring** | `thurering` | rare | 8% evasion, 8% crit, 15% crit mult | 360 g | Storms follow wherever it steps. |
| <img src="assets/voidsignet.png" width="24"> | **Signet of the Void** | `voidsignet` | epic | 15% attack speed, +30% crit mult, 5% crit | 450 g | The void signs everything twice. |
| <img src="assets/martyrband.png" width="24"> | **Ring of the Martyr** | `martyrband` | epic | 10% lifesteal, 3 armor pierce, +20% crit mult | 450 g | Pain, converted into precision. |
| <img src="assets/dragoneye.png" width="24"> | **Eye of the Dragon** | `dragoneye` | legendary | 5 block, 15% crit, 10% lifesteal, 50% crit mult | 600 g | A dragon blinked. You did not. |
| <img src="assets/kingseal.png" width="24"> | **Seal of Kings** | `kingseal` | legendary | 5 armor pierce, 25% attack speed, 20% evasion, +2 HP/s regen | 600 g | The court bows; the armor does not. |

## Amulet (`amulet`) — 12 items

| Icon | Item | ID | Rarity | Stats | Price | Description |
|---|---|---|---|---|---|---|
| <img src="assets/bonecharm.png" width="24"> | **Bone Charm** | `bonecharm` | common | ×0.9 dash cd | 150 g | A runner's bone, tied on for luck and speed. |
| <img src="assets/luckybead.png" width="24"> | **Lucky Bead** | `luckybead` | common | +5 max mana | 150 g | Four leaves, one liar. |
| <img src="assets/toothneck.png" width="24"> | **Tooth Necklace** | `toothneck` | uncommon | 3% lifesteal, +0.3 HP/s regen | 210 g | A trophy with a pulse. |
| <img src="assets/moonstone.png" width="24"> | **Moonstone Amulet** | `moonstone` | uncommon | +10 max mana, +0.2 mana/s regen | 210 g | The tides answer when it whispers. |
| <img src="assets/riftcharm.png" width="24"> | **Amulet of the Rift** | `riftcharm` | magic | ×0.85 dash cd, +15 max mana | 280 g | Shortcuts always cost a step somewhere else. |
| <img src="assets/farsight.png" width="24"> | **Amulet of Farsight** | `farsight` | magic | +0.3 mana/s regen, +1 vision | 280 g | The fog parts a polite pace ahead of you. |
| <img src="assets/talonbeast.png" width="24"> | **Talon of the Beast** | `talonbeast` | rare | 6% lifesteal, +0.6 HP/s regen, 15% thorns | 360 g | The beast's talon; the beast's appetite. |
| <img src="assets/grandmedal.png" width="24"> | **Grand Medallion** | `grandmedal` | rare | +25 max mana, ×0.9 skill cd, +0.4 mana/s regen | 360 g | Awarded for battles nobody remembers. |
| <img src="assets/stormtalis.png" width="24"> | **Talisman of Storms** | `stormtalis` | epic | +35 max mana, +0.5 mana/s regen, x0.75 dash cd | 450 g | A storm in a bottle, uncorked often. |
| <img src="assets/mountainheart.png" width="24"> | **Heart of the Mountain** | `mountainheart` | epic | 7% lifesteal, +0.8 HP/s regen, 25% thorns | 450 g | Stone patience, iron pulse. |
| <img src="assets/firststar.png" width="24"> | **Star of the First Age** | `firststar` | legendary | 10% lifesteal, 30% thorns, +2 vision, +1 HP/s regen | 600 g | The first star ever named, still burning. |
| <img src="assets/ruinpendant.png" width="24"> | **Pendant of Ruin** | `ruinpendant` | legendary | x0.75 skill cd, +1.5 HP/s regen, +0.7 mana/s regen, +50 max mana | 600 g | Ruin, postponed one heartbeat at a time. |

---

## Coverage check

| Slot | common | uncommon | magic | rare | epic | 210 g |
|---|---|---|---|---|---|---|
| Weapon (right hand) | 2 | 2 | 2 | 2 | 2 | 2 |
| Two-handed weapon | 1 | 1 | 1 | 1 | 1 | 1 |
| Shield (left hand) | 2 | 2 | 2 | 2 | 2 | 2 |
| Helmet | 2 | 2 | 2 | 2 | 2 | 2 |
| Armor | 2 | 2 | 2 | 2 | 2 | 2 |
| Gloves | 2 | 2 | 2 | 2 | 2 | 2 |
| Boots | 2 | 2 | 2 | 2 | 2 | 2 |
| Ring | 2 | 2 | 2 | 2 | 2 | 2 |
| Amulet | 2 | 2 | 2 | 2 | 2 | 2 |
