# ROGUE — Power-ups (draft pool)

**This file is the source of truth for the power-up draft pool.**
After editing the table, run `python sync_powers.py` — it regenerates the
`POWERUPS` array in `rogue.html` (id order and the set of ids are checked;
unknown ids abort without writing). The **effect** column is plain player-stat
JS, executed on pick; `{tok}` in the description is a colored inline tag rendered
in the draft card and pause list (tokens: dmg spd hp ls crit as vis dr kb dash luck).
Rarity determines draft weight via `rollRarity` (common → legendary).

## Pool

| id | rarity | name | description | effect |
|---|---|---|---|---|
| `edge` | common | Whetted Edge | +10% {dmg}damage | `player.dmgMul+=0.10;` |
| `boots` | common | Traveler Boots | +10% {spd}move speed | `player.speedMul+=0.10;` |
| `hide` | common | Boiled Leather | +25 {hp}max HP and heal 25 | `player.maxhp+=25;player.hp=Math.min(player.maxhp,player.hp+25);` |
| `ring` | common | Leech Ring | +5% {ls}lifesteal | `player.lifesteal+=0.05;` |
| `sham` | common | Lucky Shamrock | +1 {luck}luck | `player.luck+=1;` |
| `inst` | uncommon | Killer Instinct | +5% {crit}critical chance | `player.critBonus+=0.05;` |
| `fleet` | uncommon | Fleet Foot | +15% {spd}move speed | `player.speedMul+=0.15;` |
| `grit` | uncommon | Iron Will | +0.2s mercy after taking hits | `player.invulnBonus+=0.2;` |
| `hawk` | uncommon | Hawkeye | +1.5 {vis}vision distance | `player.vision+=1.5;` |
| `haste` | uncommon | Bladed Haste | +15% {as}attack speed | `player.atkSpdMul*=1/1.15;` |
| `frost` | magic | Frost Brand | Hits chill enemies: -45% {spd}speed for 2s | `player.slowOnHit=true;` |
| `adr` | magic | Adrenaline | +20% {as}attack speed | `player.atkSpdMul*=1/1.20;` |
| `jug` | magic | Juggernaut | Block 8 {dr}damage from every hit | `player.dr+=8;` |
| `heavy` | magic | Heavy Blade | +35% {kb}knockback and +10% {dmg}damage | `player.kbMul*=1.35;player.dmgMul+=0.10;` |
| `farsee` | magic | Farsight | +2.5 {vis}vision distance | `player.vision+=2.5;` |
| `vamp` | rare | Vampire Lord | +14% {ls}lifesteal | `player.lifesteal+=0.14;` |
| `wind` | rare | Wind Dancer | {dash}Dash cooldown -35% | `player.dashCdMul*=0.65;` |
| `chrono` | rare | Chrono Sigil | Skill cooldowns -20% | `player.skillCdMul*=0.80;` |
| `spine` | rare | Retaliation Spines | Reflect 40% of {dr}damage taken | `player.thorns+=0.4;` |
| `storm` | rare | Storm Brand | Hits unleash a shock burst (14 AoE) | `player.shockOnHit=true;` |
| `fort` | rare | Fortune Coin | +3 {luck}luck | `player.luck+=3;` |
| `whirl` | epic | Whirlwind Style | Attacks strike everything around you | `player.omni=true;` |
| `rage` | epic | Berserker God | Below 35% {hp}HP: +60% {dmg}damage, +25% {spd}speed | `player.berserk=true;` |
| `soul` | epic | Soulfeast | Every kill grants +2% {dmg}damage for the run | `player.killStack=true;` |
| `drac` | legendary | Dragonfang | +70% {dmg}damage and hits ignite enemies | `player.dmgMul+=0.7;player.burnOnHit=true;` |
| `phx` | legendary | Phoenix Plume | Cheat death once per floor: revive at full {hp}HP | `player.revive=true;` |
| `reap` | legendary | Reaper Pact | +40% {dmg}damage, +12% {ls}lifesteal, +20% {crit}crit | `player.dmgMul+=0.4;player.lifesteal+=0.12;player.critBonus+=0.20;` |
