# ROGUE — Player Stats Reference

**This file is the source of truth for player stats.**
It catalogs every stat on `player` in `rogue.html`: its internal key, short name
(pause-card label + icon key from the `SI` registry), type, baseline value, the
exact mechanic it feeds into, and where it currently comes from (item tokens
via `items.md`, power-ups via `powers.md`).

There is **no sync script yet** — stats are hand-edited in `rogue.html`
(`player` literal, `resetPlayerStats()`, `recalcEquipment()`). When you change a
stat's behavior or baseline, update this doc first, then the code.

Type legend: **int** = flat whole number · **ratio** = 0–1 fraction added to a
chance/effect · **mul** = multiplicative modifier · **bool** = on/off flag.

## Core stats

| key | short name (icon) | type | baseline | mechanic | sources |
|---|---|---|---|---|---|
| `baseDmg` | DMG (`SI.dmg`) | int | weapon | weapon damage floor; shown as `baseDmg–(baseDmg+dmgAdd)`, ×`dmgMul`, ×`critDmg` on crit | weapon (`ITEMS` dmg range) |
| `dmgAdd` | DMG (`SI.dmg`) | int | weapon | weapon damage spread on top of `baseDmg` | weapon |
| `dmgMul` | DMG MULT (`SI.dmg`) | ratio-add | 1.0 | additive multiplier on all outgoing weapon damage | powers: Whetted Edge +0.10, Heavy Blade +0.10, Berserker God (conditional), Dragonfang +0.70, Reaper Pact +0.40 |
| `baseAtkSpd` | ATK SPD (`SI.as`) | — | weapon | weapon attacks-per-second, divided by `atkSpdMul` | weapon |
| `atkSpdMul` | ATK SPD MULT (`SI.as`) | mul (lower = faster) | 1.0 | effective ATK SPD = `baseAtkSpd ÷ atkSpdMul`; gear: `×(1+old)/(1+new)` | item token `aspd`; powers: Bladed Haste ÷1.15, Adrenaline ÷1.20 |
| `critBonus` | CRIT (`SI.crit`) | ratio | 0 (base crit 0.10) | added to the 10% base crit chance | item token `crit`; power: Killer Instinct +0.05 |
| `critDmg` | CRIT DMG (`SI.crit`) | mul | 1.5 (min 1.5) | crit multiplier on outgoing damage | item token `critDmg` |
| `speedMul` | SPD (`SI.spd`) | ratio-add | 1.0 (base 3.0, min 0.2) | move speed = `3.0 × speedMul` | item token `spd`; powers: Traveler Boots +0.10, Fleet Foot +0.15 |
| `vision` | VISION (`SI.vis`) | int | `BASE_VISION` = 5 (min 4) | sight range in cells: 90° cone (±45°) + fog ramp `vision → vision+5`; minimap cone/LOS gating | item token `vis`; powers: Hawkeye +1.5, Farsight +2.5, Eagle Eye gear |
| `lifesteal` | LIFESTEAL (`SI.ls`) | ratio | 0 | heal = dmg dealt × lifesteal | item token `ls`; powers: Leech Ring +0.05, Vampire Lord +0.14, Reaper Pact |
| `hp`/`maxhp` | HP (`SI.hp`) | int | 100/100 | equipping HP gear heals the gained amount | item token `hp`; power: Boiled Leather +25 |
| `mana`/`maxmana` | MANA (`SI.mana`) | int | 50/50 | skills cost mana; gear raises the cap, clamps current | item token `mmax` |
| `hpRegen` | HP REGEN (`SI.hregen`) | int/s | 0 | passive HP per second (pause row > 0 only) | item token `hregen` |
| `manaRegen` | MANA REGEN (`SI.mregen`) | int/s | 0 | passive mana per second | item token `mregen` |

## Defensive stats

Incoming-hit order in `damagePlayer`: **evasion → easy-mode −40% (global) → armor → block**, min 1.

| key | short name (icon) | type | baseline | mechanic | sources |
|---|---|---|---|---|---|
| `evasion` | EVASION (`SI.spd`) | ratio | 0 | dodge chance, rolled first, capped 0.9; a dodge takes no damage, no thorns, no i-frames | item token `eva` (`items.md` boots/rings) |
| `armor` | ARMOR (`SI.armor`) | int | 0 | `dmg × 0.95^armor` — each point removes 5% of remaining damage | item token `armor` |
| `dr` | BLOCK (`SI.dr`) | int | 0 | flat subtraction **after** armor: `max(1, round(dmg×0.95^armor − dr))` | item token `dr`; power: Juggernaut +8 |
| `thorns` | THORNS (`SI.thorns`) | ratio | 0 | reflects % of damage taken back to the attacker | item token `thorns`; power: Retaliation Spines 0.40 |
| `invulnBonus` | MERCY (`SI.mercy`) | int s | 0 | i-frames after a hit = `0.55 + invulnBonus` | item token `invuln`; power: Iron Will +0.2 |

## Offensive modifiers

| key | short name (icon) | type | baseline | mechanic | sources |
|---|---|---|---|---|---|
| `armorPiercing` | ARMOR PIERCING (`SI.dmg`) | int | 0 | deducted from enemy armor before the ×0.95 curve: `eAr = max(0, t.armor − max(0, piercing))`; never raises armor; every `damageEnemy` caller incl. thorns procs | item token `apierce` (weapons/rings, `items.md`) |
| `kbMul` | KB (`SI.kb`) | mul | 1.0 | knockback dealt multiplier | item token `kb`; power: Heavy Blade ×1.35 |
| `luck` | LUCK (`SI.crit`) | int | 0 | **+rarity floor**: `rollRarity` uses `max(1, fl + luck)` (weights and tier gates shift); **+5% gold/pt** via `luckGoldMul()` — enemy coin drops, chest gold, crate/urn bursts | **none yet** (future `items.md` token) |

## Utility multipliers

| key | short name (icon) | type | baseline | mechanic | sources |
|---|---|---|---|---|---|
| `dashCdMul` | DASH CD (`SI.dash`) | mul | 1.0 (base 4.0 s) | dash cooldown = `4.0 × dashCdMul` | item token `dashCd`; power: Wind Dancer ×0.65 |
| `skillCdMul` | SKILL CD (`SI.skcd`) | mul | 1.0 | every skill cooldown × this | item token `skillCd`; power: Chrono Sigil ×0.80 |

## Boolean flags (pause-card tags)

| key | tag | effect | sources |
|---|---|---|---|
| `slowOnHit` | CHILL | hits apply chill | power: Frost Brand |
| `shockOnHit` | SHOCK | hits unleash a shock burst | item token `shockOnHit`; power: Storm Brand |
| `burnOnHit` | BURN | hits ignite enemies | power: Dragonfang |
| `omni` | 360° WHIRLWIND | attacks strike everything around | power: Whirlwind Style |
| `berserk` | BERSERK | below 35% HP: +60% dmg, +25% speed | power: Berserker God |
| `killStack` | KILL STACK | +2% dmg per kill for the run | power: Soulfeast |
| `revive` | REVIVE | cheat death once per floor | power: Phoenix Plume (`reviveUsed` tracks it) |

## Icon / short-name registry (`SI`)

`dmg` · `crit` · `spd` · `as` · `hp` · `ls` · `dr` · `kb` · `dash` · `vis` ·
`mana` · `armor` · `thorns` · `hregen` · `mregen` · `mercy` · `skcd` · `twoh`
(HUD lines use `IC = SI`). New stats should get their own icon key rather than
borrowing one (evasion borrows `spd`, luck borrows `crit` — both candidates for
dedicated icons).

## Item bonus pipeline

`items.md` tokens are parsed by `sync_items.py` into `ITEMS` fields listed in
`BONUS_FIELDS` (`rogue.html`): `hp, dr, armor, crit, ls, spd, aspd, dmgPct,
thorns, invuln, vis, kb, dashCd, skillCd, eva, shockOnHit, hregen, mregen,
mmax, critDmg, apierce`. `recalcEquipment()` sums/multiplies them into the
player stats above on every equip change — a stat with **no** `BONUS_FIELDS`
entry (currently only `luck`) has no gear source.
