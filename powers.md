# ROGUE — Power-ups (draft pool)

**This file is the source of truth for the power-up draft pool.**
After editing the table, run `python tools/sync_powers.py` — it regenerates the
`POWERUPS` array in `rogue.html` (id order and the set of ids are checked;
unknown ids abort without writing). The **effect** column is plain player-stat
JS, executed on pick; `{tok}` in the description is a colored inline tag rendered
in the draft card and pause list (tokens: dmg spd hp ls crit critDmg as vis dr kb dash luck eva aoe book thorns — armor piercing borrows `{dmg}`, per stats.md).
Rarity determines draft weight via `rollRarity` (common → legendary).
**Epic and legendary powers are one-copy**: once owned, they are excluded from
level-up drafts (`openDraft` filters on the `owned` map); all other rarities stack freely.
When the rolled rarity has no non-excluded power left, the draft falls back to the whole
pool — the card is then **relabelled with the picked power's true rarity** (border color
via `rarCol`), so a common power never renders with epic styling.

## Pool

| id | rarity | name | description | effect |
|---|---|---|---|---|
| `edge` | common | Whetted Edge | +5% {dmg}damage | `player.dmgMul+=0.05;` |
| `boots` | common | Traveler Boots | +5% {spd}move speed | `player.speedMul+=0.05;` |
| `hide` | common | Boiled Leather | +10 {hp}max HP and heal 20 | `player.maxhp+=10;player.hp=Math.min(player.maxhp,player.hp+20);` |
| `ring` | common | Leech Ring | +5% {ls}lifesteal | `player.lifesteal+=0.05;` |
| `sham` | common | Lucky Shamrock | +1 {luck}luck | `player.luck+=1;` |
| `veil` | common | Evasive Cloak | +5% {eva}evasion | `player.evasion+=0.05;` |
| `inst` | uncommon | Killer Instinct | +5% {crit}critical chance | `player.critBonus+=0.05;` |
| `fleet` | uncommon | Fleet Foot | +10% {spd}move speed | `player.speedMul+=0.10;` |
| `grit` | uncommon | Iron Will | +0.1s mercy after taking hits | `player.invulnBonus+=0.1;` |
| `hawk` | uncommon | Hawkeye | +1 {vis}vision distance | `player.vision+=1;` |
| `haste` | uncommon | Bladed Haste | +10% {as}attack speed | `player.atkSpdMul*=1/1.10;` |
| `frost` | magic | Frost Brand | Hits chill enemies: -45% {spd}speed for 2s | `player.slowOnHit=true;` |
| `adr` | magic | Adrenaline | +15% {as}attack speed | `player.atkSpdMul*=1/1.15;` |
| `jug` | magic | Juggernaut | Block 3 {dr}damage from every hit | `player.dr+=3;` |
| `heavy` | magic | Heavy Blade | +35% {kb}knockback and +10% {dmg}damage | `player.kbMul*=1.35;player.dmgMul+=0.10;` |
| `farsee` | magic | Farsight | +1.5 {vis}vision distance | `player.vision+=1.5;` |
| `shade` | magic | Umbral Shroud | +10% {eva}evasion | `player.evasion+=0.10;` |
| `tome` | magic | Arcane Tome | +25% {book}magic power | `player.magicPower+=0.25;` |
| `vamp` | rare | Vampire Lord | +13% {ls}lifesteal | `player.lifesteal+=0.13;` |
| `wind` | rare | Wind Dancer | {dash}Dash cooldown -25% | `player.dashCdMul*=0.75;` |
| `chrono` | rare | Chrono Sigil | Skill cooldowns -15% | `player.skillCdMul*=0.85;` |
| `spine` | rare | Retaliation Spines | Reflect 30% of {thorns}damage taken | `player.thorns+=0.3;` |
| `storm` | rare | Storm Brand | Hits splash +20% {aoe}damage nearby | `player.aoe+=0.2;` |
| `fort` | rare | Fortune Coin | +3 {luck}luck | `player.luck+=3;` |
| `sunder` | rare | Sundering Tip | +3 {dmg}armor piercing | `player.armorPiercing+=3;` |
| `whirl` | epic | Whirlwind Style | Attacks strike everything around you | `player.omni=true;` |
| `rage` | epic | Berserker God | Below 35% {hp}HP: +50% {dmg}damage, +25% {spd}speed, +25% {as}attack speed | `player.berserk=true;` |
| `ghost` | epic | Ghost Walk | +15% {eva}evasion and +15% {spd}move speed | `player.evasion+=0.15;player.speedMul+=0.15;` |
| `gale` | epic | Gale Stride | +15% {spd}move speed, {dash}dash cooldown -20% and +10% {eva}evasion | `player.speedMul+=0.15;player.dashCdMul*=0.8;player.evasion+=0.10;` |
| `eye` | epic | Deadeye Eye | +15% {crit}crit, +40% {critDmg}crit damage and +10% {as}attack speed | `player.critBonus+=0.15;player.critDmg+=0.4;player.atkSpdMul*=1/1.10;` |
| `ward` | epic | Iron Ward | +5 {dr}block, +50 max {hp}HP and reflect 25% of {thorns}damage taken | `player.dr+=5;player.maxhp+=50;player.hp=Math.min(player.maxhp,player.hp+50);player.thorns+=0.25;` |
| `soul` | legendary | Soulfeast | Every kill grants +1% {dmg}damage for the run | `player.killStack=true;` |
| `drac` | legendary | Dragonfang | +50% {dmg}damage and hits ignite enemies | `player.dmgMul+=0.6;player.burnOnHit=true;` |
| `phx` | legendary | Phoenix Plume | Cheat death once per floor: revive at full {hp}HP | `player.revive=true;` |
| `reap` | legendary | Reaper Pact | +50% {critDmg}critical damage, +12% {ls}lifesteal, +20% {crit}crit | `player.critDmg+=0.5;player.lifesteal+=0.12;player.critBonus+=0.20;` |

## Draft flow (moved from `info.md` — no duplication there)
- **Drafted on LEVEL UP:** `gainXp` → `openDraft` — 3 cards, overlay `#chestOv` re-used; subtitle `LEVEL N — CHOOSE YOUR POWER-UP`. **Chests no longer draft power-ups.** Owned counts in `owned{}`.
- The `POWERUPS` array (35 items) is regenerated from the pool above by `python tools/sync_powers.py` (id-set mismatch aborts). `puIcon(id)` draws 64px pixel-art icons; `dico()` inlines the `{tok}` stat icons in descriptions.
- Rarities: `RARITIES` (common→legendary, floor-scaled weights, `rollRarity`) — the same weights chest drops and trader/wizard stock use.
