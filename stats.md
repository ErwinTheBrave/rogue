# ROGUE — Player Stats Reference

**This file is the source of truth for player stats.**
It catalogs every stat on `player` in `rogue.html`: its internal key, short name
(pause-card label + icon key from the `SI` registry), type, baseline value, the
exact mechanic it feeds into, and where it currently comes from (item tokens
via `items.md`, power-ups via `powers.md`).

There is **no sync script yet** — stats are hand-edited in `rogue.html`
(`player` literal, `resetPlayerStats()`, `recalcEquipment()`). When you change a
stat's behavior or baseline, update this doc first, then the code.

- **A run gets a brand-new object, not a reset list:** `makePlayer()` is the single source of the baseline (`let player=makePlayer()`; `resetPlayerStats()` = `player=makePlayer()` + clear `owned` + `resetInventory()` + `recalcEquipment(true)`), so a stat can never leak between runs by being missing from a reset list — **add new stats to `makePlayer()` only, never to a reset list**, and never hold a reference to the object (read `player.x` off the binding; nothing may capture it, since restart replaces it).
- **Damage display:** green final range + base in parens with a separate DMG MULT row on the pause card (`renderPlayerCard`); the bottom-left HUD folds the multiplier into the range (2026-12-17).
Icons are rendered from the live `SI` SVG registry in `rogue.html` via
`python tools/export_stat_icons.py` → `assets/si_<key>.png` (same convention as
`items.md`, which uses `export_icons.py`). Re-run the export after editing an
icon in the code.

Type legend: **int** = flat whole number · **ratio** = 0–1 fraction added to a
chance/effect · **mul** = multiplicative modifier · **bool** = on/off flag.

The **description** column is the hover text shown in game — it lives in the
`STIPS` map in `rogue.html` and is rendered as a native `title` tooltip on the
HUD stat lines, tag chips, and pause-card rows (`tip(key, label)` helper).
Keep the column and `STIPS` in sync.

## Core stats

| key | icon | short name | type | baseline | mechanic | sources | description (in-game hover) |
|---|---|---|---|---|---|---|---|
| `baseDmg` | <img title="Weapon damage floor" src="assets/si_dmg.png" width="16"> | DMG  | int | weapon | weapon damage floor; shown as `baseDmg–(baseDmg+dmgAdd)`, ×`dmgMul`, ×`critDmg` on crit | weapon (`ITEMS` dmg range) | Weapon damage per hit |
| `dmgAdd` | <img title="Damage spread on top of baseDmg" src="assets/si_dmg.png" width="16"> | DMG  | int | weapon | weapon damage spread on top of `baseDmg` | weapon | Weapon damage per hit |
| `dmgMul` | <img title="Multiplier on all outgoing weapon damage" src="assets/si_dmg.png" width="16"> | DMG MULT  | ratio-add | 1.0 | additive multiplier on all outgoing weapon damage — weapon swings, weapon magic dmg is NOT touched (scales with magicPower only), physical `whirl`/`omnislash` yes, **magic skills never** (magicPower is their only scaler) | powers: Whetted Edge +0.05, Heavy Blade +0.10, Berserker God (conditional), Dragonfang +0.60 | Multiplies all outgoing weapon damage |
| `baseAtkSpd` | <img title="Weapon attacks per second" src="assets/si_as.png" width="16"> | ATK SPD  | — | weapon | weapon attacks-per-second, divided by `atkSpdMul` | weapon | Attacks per second |
| `atkSpdMul` | <img title="Effective ATK SPD = base ÷ multiplier" src="assets/si_as.png" width="16"> | ATK SPD MULT  | mul (lower = faster) | 1.0 | effective ATK SPD = `baseAtkSpd ÷ atkSpdMul`; gear: `×(1+old)/(1+new)` | item token `aspd`; powers: Bladed Haste ÷1.10, Adrenaline ÷1.15, Berserker God (conditional ÷1.25) | Attack speed — higher is faster |
| `critBonus` | <img title="Added crit chance" src="assets/si_crit.png" width="16"> | CRIT  | ratio | 0 (base crit 0.10) | added to the 10% base crit chance | item token `crit`; power: Killer Instinct +0.05 | Chance to land a critical hit |
| `critDmg` | <img title="Crit damage multiplier" src="assets/si_crit.png" width="16"> | CRIT DMG  | mul | 1.5 (min 1.5) | crit multiplier on outgoing damage | item token `critDmg`; power: Reaper Pact +0.5 | Critical hits deal extra damage |
| `speedMul` | <img title="Move speed multiplier" src="assets/si_spd.png" width="16"> | SPD  | ratio-add | 1.0 (base 3.0, min 0.2) | move speed = `3.0 × speedMul` | item token `spd`; powers: Traveler Boots +0.05, Fleet Foot +0.10 | Movement speed |
| `vision` | <img title="Sight range in cells" src="assets/si_vis.png" width="16"> | VISION  | int | `BASE_VISION` = 5 (min 4) | sight range in cells: 90° cone (±45°) + fog ramp `vision → vision+5`; minimap cone/LOS gating | item token `vis`; powers: Hawkeye +1, Farsight +1.5, Eagle Eye gear | How far you can see |
| `lifesteal` | <img title="Heal = damage dealt × this" src="assets/si_ls.png" width="16"> | LIFESTEAL  | ratio | 0 | heal = **physical damage actually dealt** × lifesteal — `damageEnemy` returns the post-enemy-armor value (0 when dodged), so armor reduces the heal and a missed swing heals nothing; applies to basic melee swings and **physical skills** (`whirl`/`omnislash`, via `lsHeal`); magic damage (weapon `mdmg`, magic skills) never heals; splash never heals (direct hits only) | item token `ls`; powers: Leech Ring +0.05, Vampire Lord +0.13, Reaper Pact | Heals you for part of the physical damage you deal |
| `hp`/`maxhp` | <img title="Health" src="assets/si_hp.png" width="16"> | HP  | int | 100/100 | equipping HP gear heals the gained amount | item token `hp`; power: Boiled Leather +10 | Health — at 0 you die |
| `mana`/`maxmana` | <img title="Mana" src="assets/si_mana.png" width="16"> | MANA  | int | 50/50 | skills cost mana; gear raises the cap, clamps current | item token `mmax` | Powers your skills |
| `hpRegen` | <img title="HP per second" src="assets/si_hregen.png" width="16"> | HP REGEN  | int/s | 0 | passive HP per second (pause row > 0 only) | item token `hregen` | Health restored per second |
| `manaRegen` | <img title="Mana per second" src="assets/si_mregen.png" width="16"> | MANA REGEN  | int/s | 0 | passive mana per second | item token `mregen` | Mana restored per second |

## Defensive stats

Incoming-hit order in `hurtPlayer`: **evasion → difficulty modifiers (`DIFFS`: enemy dmg/speed/armor picked on the title screen) → armor → block**, min 1.

| key | icon | short name | type | baseline | mechanic | sources | description (in-game hover) |
|---|---|---|---|---|---|---|---|
| `evasion` | <img title="Chance to dodge an attack (borrows spd icon)" src="assets/si_spd.png" width="16"> | EVASION  | ratio | 0 | dodge chance, rolled at the top of `hurtPlayer` (after the i-frame check, before armor/block; `damagePlayer` delegates to it), capped 0.9; a dodge takes no damage, no thorns, **no i-frames** (multi-hit sources roll independently) — blue italic MISS float (`.dmgnum.miss`) + `dodge` sfx; UI: pause row only while > 0, HUD line always visible (`0%` at baseline, 2026-12-17 user request); test `test/test_evasion_stat.py` | item token `eva` (`items.md` boots/rings); powers: Evasive Cloak +0.05, Umbral Shroud +0.10, Ghost Walk +0.15 | Chance to fully dodge an attack |
| `armor` | <img title="Each point cuts PHYSICAL damage taken ×0.95" src="assets/si_armor.png" width="16"> | ARMOR  | int | 0 | `dmg × 0.95^armor` — each point removes 5% of remaining damage, **physical damage only** (magical/chaos ignore it; see Damage types below); **displayed as** bare `armor` points on card/bestiary (total `−dmg%` = `1−0.95^armor` in the hover tip); bottom-left HUD row is **always visible** as `n (−x%)` | item token `armor` | Each point cuts PHYSICAL damage taken 5% — total −X% right now (dynamic tip) |
| `marmor` | <img title="Each point cuts MAGIC damage taken ×0.95 (blue shield icon)" src="assets/si_marmor.png" width="16"> | MAGIC ARMOR  | int | 0 | `dmg × 0.95^marmor` per **magical** part of a hit — same curve as armor, **magical damage only** (dr/armor-piercing/DIFF don't touch it); enemies carry their own `marmor`, independent of armor (values in `enemies.md` → Armor); **displayed as** bare `marmor` points on card/bestiary (total `−magic dmg%` in the hover tip); bottom-left HUD row is **always visible** as `n (−x%)` | no source yet (not in `BONUS_FIELDS`) | Each point cuts MAGIC damage taken 5% — total −X% right now (dynamic tip) |
| `dr` | <img title="Flat PHYSICAL damage subtracted after armor" src="assets/si_dr.png" width="16"> | BLOCK  | int | 0 | flat subtraction **after** armor, **physical damage only**: `max(1, round(dmg×0.95^armor − dr))`; magical/chaos ignore it | item token `dr`; power: Juggernaut +3 | Flat physical damage removed per hit |
| `thorns` | <img title="% of PHYSICAL damage taken reflected" src="assets/si_thorns.png" width="16"> | THORNS  | ratio | 0 | reflects % of **physical** damage taken back to the attacker (magical/chaos hits — e.g. wraith bolts — don't spike back) | item token `thorns`; power: Retaliation Spines 0.30 | Reflects damage taken back at attackers |
| `invulnBonus` | <img title="Extra i-frames after a hit" src="assets/si_mercy.png" width="16"> | MERCY  | int s | 0 | i-frames after a hit = `0.55 + invulnBonus` | item token `invuln`; power: Iron Will +0.1 | Bonus mercy invulnerability after being hit |

## Damage types

Every damage event is **physical / magical / chaos** (`damageEnemy(e,…,dtype)` and `hurtPlayer`/`damagePlayer(dmg,src,dtype)` take an optional type, default **physical**; fixed `25c080b` — the original `,'magical'` append landed in the `noSplash` arg slot, so spells dealt physical damage and suppressed splash). Per-enemy damage parts (`dmg`/`dmg2`/`dmg3` per type, chaos sources, poison) live in `enemies.md` → Damage types. Player-side rules:

- **Armor AND flat block mitigate physical only** — the ×0.95^armor curve and the `dr` subtraction are both skipped for magical/chaos on both sides (player armor/dr; enemy `t.armor`+`DIFF.arm`); **chaos is raw damage — neither armor nor marmor touches it**; evasion and i-frames stay type-agnostic.
- **Thorns reflect physical damage only** — a magical/chaos hit doesn't spike back.
- **Magical skills always hit** (`skipEva`, copied by splash); the physical skills whirl/omnislash (`c02d0e9`), weapons and thorns can still be dodged. **Player evasion works against all incoming damage incl. magical** (wraith bolts).
- **Weapon magic damage** (`mdmg`) is a separate magical hit (no crit, `noSplash`, `skipEva`) scaled by magicPower only — see `items.md` → Code mechanics.
- **AOE splash** copies the struck hit's type, but **magical hits never splash at all** (2026-12-18, user: "aoe stat should not affect magic skills"): the gate is `player.aoe>0 && !noSplash && dt!=='magical'`, so aoe is a weapon stat — physical weapons, whirl/omnislash and thorns still splash.
- **DoTs** (assassin poison, burn) subtract hp directly — never armored, no thorns, no i-frames; poison is mitigated by marmor (`enemies.md` → Poison).

## Offensive modifiers

| key | icon | short name | type | baseline | mechanic | sources | description (in-game hover) |
|---|---|---|---|---|---|---|---|
| `armorPiercing` | <img title="Deducted from enemy armor" src="assets/si_dmg.png" width="16"> | ARMOR PIERCING  | int | 0 | deducted from enemy armor before the ×0.95 curve: `eAr = max(0, t.armor − max(0, piercing))`; never raises armor; every `damageEnemy` caller incl. thorns procs | item token `apierce` (weapons/rings, `items.md`); power: Sundering Tip +3 | Deducted from enemy armor before damage is calculated |
| `kbMul` | <img title="Knockback dealt multiplier" src="assets/si_kb.png" width="16"> | KB  | mul | 1.0 | knockback dealt multiplier | item token `kb`; power: Heavy Blade ×1.35 | Knockback strength |
| `luck` | <img title="Rarity floor + gold bonus (borrows crit icon)" src="assets/si_crit.png" width="16"> | LUCK  | int | 0 | **+rarity floor**: `rollRarity` uses `max(1, fl + luck)` (weights and tier gates shift); **+5% gold/pt** via `luckGoldMul()` — enemy coin drops, chest gold, crate/urn bursts | powers: Lucky Shamrock +1, Fortune Coin +3; item token `luck` (ring/amulet pool — Brass Loop 1, Lucky Bead 1) | Better loot rarity and more gold from enemies |
| `aoe` | <img title="Splash damage (borrows thorns icon)" src="assets/si_thorns.png" width="16"> | AOE  | ratio | 0 | fraction of the hit's RAW (pre-armor) damage also dealt to every other live enemy within **2 cells** of the struck target: `splash = round(raw × aoe)` (raw = pre-armor hit dmg); each splash rolls its own evasion + armor, **never chains** (`noSplash`); **physical hits only** — magical hits (magic skills) never splash (aoe is a weapon stat; physical `whirl`/`omnislash` and thorns still splash) | item tokens: `N% aoe` (weapon pool — Claymore 15%, Skyfall 25%, Eclipse Reaver 35%, Dawnbreaker 40%); power: Storm Brand +0.20 | Part of your hit damage splashes to enemies near the target |

## Utility multipliers

| key | icon | short name | type | baseline | mechanic | sources | description (in-game hover) |
|---|---|---|---|---|---|---|---|
| `dashCdMul` | <img title="Dash cooldown multiplier" src="assets/si_dash.png" width="16"> | DASH CD  | mul | 1.0 (base 4.0 s) | dash cooldown = `4.0 × dashCdMul` | item token `dashCd`; power: Wind Dancer ×0.75 | Dash cooldown — lower is shorter |
| `skillCdMul` | <img title="Skill cooldown multiplier" src="assets/si_skcd.png" width="16"> | SKILL CD  | mul | 1.0 | every skill cooldown × this; **displayed as %** — `−15%` at ×0.85 (`+25%` if ever >1) | item token `skillCd`; power: Chrono Sigil ×0.85 | Skill cooldowns — lower is shorter |
| `magicPower` | <img title="Magic power — multiplies magic skill effects" src="assets/si_book.png" width="16"> | MAGIC PWR | mul | 1.0 | multiplies damage **and healing** of magic skills (`skPow(id)` in casts — all skills except the physical `whirl`/`omnislash`; includes mend's heal and soulharvest's per-soul heal); magic skills scale **ONLY** with this stat — `player.dmgMul` is a weapon stat and was removed from every magic skill formula (2026-12-18); burn/slow **durations** unaffected; **displayed as %** — `+25%` at ×1.25 (`−10%` if ever <1); the `MAGIC PWR %` card/HUD row hides at the ×1.0 baseline; the HUD DMG row appends a purple `+magic` range **only when the weapon carries magic damage** — `wMd × magicPower`, nothing shown at run start | power: Arcane Tome +25% (magic) | Magic skills hit X% harder |

## Boolean flags (pause-card tags)

| key | tag | effect | sources | description (in-game hover) |
|---|---|---|---|---|
| `slowOnHit` | CHILL | hits apply chill | power: Frost Brand | Hits chill enemies |
| `burnOnHit` | BURN | hits ignite enemies | power: Dragonfang | Hits ignite enemies |
| `omni` | 360° WHIRLWIND | attacks strike everything around | power: Whirlwind Style | Attacks strike everything around you |
| `berserk` | BERSERK | below 35% HP: +50% dmg, +25% speed, +25% atk speed | power: Berserker God | Below 35% HP: +50% damage, +25% speed, +25% attack speed |
| `killStack` | KILL STACK | +1% dmg per kill for the run | power: Soulfeast (legendary) | +1% damage per kill this run |
| `revive` | REVIVE | cheat death once per floor | power: Phoenix Plume (`reviveUsed` tracks it) | Cheat death once per floor |

## Icon / short-name registry (`SI`)

HUD and pause-card icons (`IC = SI`). Each row shows the exported PNG from the
live SVG in `rogue.html` — note some shapes are shared between keys, the color
disambiguates (dr blue vs armor green, ls pink vs mana blue, hregen red vs
mregen blue):

| key | icon | color | shape |
|---|---|---|---|
| `dmg` | <img title="icon: damage" src="assets/si_dmg.png" width="16"> | `#ff8a5c` | single blade |
| `crit` | <img title="icon: critical hit" src="assets/si_crit.png" width="16"> | `#ffd75e` | 4-point star |
| `spd` | <img title="icon: speed" src="assets/si_spd.png" width="16"> | `#7ce8ff` | chevrons |
| `eva` | <img title="icon: evasion (borrows spd)" src="assets/si_spd.png" width="16"> | `#7ce8ff` | chevrons |
| `as` | <img title="icon: attack speed" src="assets/si_as.png" width="16"> | `#8fff9e` | lightning bolt |
| `hp` | <img title="Health" src="assets/si_hp.png" width="16"> | `#ff5c6e` | heart |
| `ls` | <img title="icon: lifesteal" src="assets/si_ls.png" width="16"> | `#ff4f8b` | droplet |
| `dr` | <img title="Flat damage subtracted after armor" src="assets/si_dr.png" width="16"> | `#9fc5e8` | shield |
| `kb` | <img title="icon: knockback" src="assets/si_kb.png" width="16"> | `#ffb45c` | arrow |
| `dash` | <img title="icon: dash" src="assets/si_dash.png" width="16"> | `#cfa9ff` | speed lines |
| `vis` | <img title="icon: vision" src="assets/si_vis.png" width="16"> | `#57c7ff` | eye |
| `mana` | <img title="Mana" src="assets/si_mana.png" width="16"> | `#54a8ff` | droplet |
| `armor` | <img title="Each point cuts damage taken ×0.95" src="assets/si_armor.png" width="16"> | `#7dd08f` | shield |
| `marmor` | <img title="icon: magic armor — blue shield, violet core" src="assets/si_marmor.png" width="16"> | `#cfa9ff` | shield (blue shell `#9fc5e8`, violet core `#5c4a8c`) |
| `thorns` | <img title="% of damage taken reflected" src="assets/si_thorns.png" width="16"> | `#8fb84a` | spiky circle |
| `hregen` | <img title="icon: HP regen" src="assets/si_hregen.png" width="16"> | `#ff6a5c` | plus |
| `mregen` | <img title="icon: mana regen" src="assets/si_mregen.png" width="16"> | `#54a8ff` | plus |
| `mercy` | <img title="icon: mercy i-frames" src="assets/si_mercy.png" width="16"> | `#ffe08a` | ring + dot |
| `skcd` | <img title="icon: skill cooldown" src="assets/si_skcd.png" width="16"> | `#cfa9ff` | clock ring |
| `twoh` | <img title="icon: two-handed" src="assets/si_twoh.png" width="16"> | `#c9d4e8` | crossed swords |
| `luck` | <img title="icon: luck (borrows crit)" src="assets/si_crit.png" width="16"> | `#ffd75e` | 4-point star |
| `critDmg` | <img title="icon: crit damage (borrows crit)" src="assets/si_crit.png" width="16"> | `#ffd75e` | 4-point star |
| `aoe` | <img title="icon: aoe (borrows thorns)" src="assets/si_thorns.png" width="16"> | `#ffb066` | spiky burst |

Borrowed icons to replace when convenient: evasion borrows `si_spd`, luck and
critDmg borrow `si_crit`, aoe borrows `si_thorns`; `si_marmor` is its own icon — the `si_dr` blue shield shell with a violet core (`#5c4a8c`).

## Item bonus pipeline

`items.md` tokens are parsed by `sync_items.py` into `ITEMS` fields listed in
`BONUS_FIELDS` (`rogue.html`): `hp, dr, armor, crit, ls, spd, aspd, dmgPct,
thorns, invuln, vis, kb, dashCd, skillCd, eva, hregen, mregen,
mmax, critDmg, apierce, aoe, luck`. `recalcEquipment()` sums/multiplies them into the
player stats above on every equip change — every stat in the table now has a gear source.
