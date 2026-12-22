# ROGUE — Enemy Reference

**This file is the source of truth for enemy base stats and XP rewards.**
After editing the base-stats table, run `python tools/sync_enemies.py` —
it rewrites the matching fields in the `ETYPES` registry and the `enemyXp()` formulas in
`rogue.html` (code-only fields like textures, colors, AI flags, tips are kept
as-is; prose sections are documentation, not synced).

## Base stats (`ETYPES`)

| key | display | HP | DMG | magic DMG | chaos DMG | armor | magic armor | evasion | speed | attack range | windup (s) | cooldown (s) | minFloor | XP formula | size (w×h) | kb resist | notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `grunt` | Goblin | **70** | **30** | 0 | 0 | 4 | 2 | 0 | 2.5 | 1.25 | 0.3 | 0.7 | 1 | 25 | 0.85×0.95 | 1.0 | Common fodder — dangerous in numbers |
| `imp` | Imp | **50** | **15** | **10**| 0 | 2 | 4 | 0 | 3.5 | 1.05 | 0.2 | 0.5 | 1 | 25 | 0.65×0.76 | 1.35 | Tiny, fragile, painfully fast; out of the floor mix from the assassin's minFloor (f9) on |
| `archer` | Goblin Archer | **55** | **25** | 0 | 0 | 2 | 3 | 0.15 | 2.6 | 6.5 (min 2.6) | 0.45 | 1.2 | 3 | 40 | 0.80×0.92 | 1.0 | Ranged: looses physical arrows, projSpeed 7.5, keeps its distance; 15% evasion |
| `hobgoblin` | Hobgoblin | **130** | **55** | 0 | 0 | 8 | 5 | 0 | 2.4 | 1.3 | 0.4 | 0.95 | 4 | 60 | 0.95×1.05 | 0.75 | Armored goblin — heavy plate, solid melee bruiser |
| `shaman` | Goblin Shaman | **100** | **0** | **35** | 0 | 3 | 8 | 0 | 2.5 | 6.0 (min 3.0) | 0.5 | 1.4 | 6 | 80 | 0.80×0.95 | 1.0 | Ranged: magic bolts (projSpeed 5.0, whole hit is magic damage), keeps its distance; **heal pulse**: every 1s heals every enemy within 5 (itself included) by 10 |
| `orc` | Orc | **180** | **80** | 0 | 0 | 10 | 3 | 0 | 2 | 1.55 | 0.35 | 1.0 | 5 | 90 | 1.00×1.35 | 0.55 | Heavy hitter, long slow windup |
| `captain` | Orc Captain | **250** | **100** | 0 | 0 | 12 | 5 | 0 | 2.3 | 1.55 | 0.4 | 0.9 | 8 | 140 | 1.05×1.4 | 0.6 | Melee: orc warleader bruiser; **damage aura**: +10% attack damage to every enemy within 5 (itself included) — multiple captains do not stack |
| `assassin` | Goblin Assassin | **120** | **80** | 0 | 0 | 6 | 4 | 0.3 | 3.3 | 1.25 | 0.25 | 0.6 | 9 | 100 | 0.80×0.95 | 1.1 | Melee: fast stalker; every landed hit **poisons**: 5 magic dmg/s for 5s, stackable; replaces the imp (container ambush **and** floor spawn mix) from its minFloor |
| `demon` | Demon | **666** | **100** | 0 | **100** | 20 | 24 | 0 | 3.2 | 1.8 | 0.35 | 0.85 | 18 | 330 | 1.00×1.45 | 0.5 | Melee: abyssal bruiser — 100 physical + 100 chaos (chaos ignores armor and marmor) |
| `hell-fiend` | Hell Fiend | **180** | **0** | 0 | **40** | 4 | 4 | 0.15 | 2.6 | 6.0 | 0.4 | 1.1 | 14 | 120 | 0.85×1.0 | 1.0 | Ranged: chaos bolts (projSpeed 6.0, whole hit is chaos — raw damage), **no min range**; **+50% damage within 3 tiles** |
| `skeleton` | Skeleton | **150** | **60** | 0 | 0 | 7 | 5 | 0.1 | 2.8 | 1.4 | 0.3 | 0.8 | 10 | 85 | 0.85×0.95 | 1.0 | Melee: risen bones — **replaces goblins** from its minFloor |
| `skeleton-archer` | Skeleton Archer | **100** | **50** | 0 | 0 | 4 | 5 | 0.25 | 2.6 | 6.5 (min 2.6) | 0.45 | 1.2 | 12 | 95 | 0.80×0.92 | 1.0 | Ranged: looses physical arrows, projSpeed 7.5, keeps its distance; 25% evasion; **replaces goblin archers** from its minFloor |
| `skeleton-warrior` | Skeleton Warrior | **280** | **110** | 0 | 0 | 10 | 5 | 0.1 | 2.7 | 1.4 | 0.4 | 0.95 | 13 | 155 | 0.95×1.05 | 0.75 | Melee: bone-clad heavy — **replaces hobgoblins** from its minFloor |
| `necromancer` | Necromancer | **250** | **0** | **75** | 0 | 6 | 12 | 0 | 2.5 | 6.5 (min 3.0) | 0.5 | 1.4 | 15 | 280 | 0.80×0.95 | 1.0 | Ranged: magic bolts (projSpeed 5.0, whole hit is magic damage), keeps its distance; **summons**: a skeleton every 10s, max 3 living summons; **replaces goblin shamans** from its minFloor |
| `death-knight` | Death Knight | **450** | **200** | 0 | 0 | 24 | 15 | 0 | 3 | 1.55 | 0.4 | 0.9 | 16 | 270 | 1.05×1.4 | 0.5 | Melee: fallen champion — **replaces orcs & captains** from its minFloor |
| `phantom` | Phantom | **240** | **150** | 0 | 0 | 10 | 6 | 0.4 | 3.6 | 1.35 | 0.25 | 0.6 | 17 | 255 | 0.80×0.95 | 1.1 | Melee: vengeful spirit, fast + evasive — **replaces goblin assassins** (and the container ambush) from its minFloor |
| `wraith` | Wraith | **100** | **0** | **50** | 0 | 8 | 2 | 0.4 | 2.8 | 7.5 (min 3.2) | 0.5 | 1.5 | 7 | 120 | 0.72×0.95 | 1.1 | Ranged: spectral bolts, projSpeed 4.3, hovers 0.34, alpha 0.92, keeps its distance; 40% evasion; whole hit is magic damage |
| `stone-golem` | Stone Golem | **400** | **160** | 0 | 0 | 20 | 15 | 0 | 1.75 | 1.85 | 0.5 | 1.1 | 10 | 200 | 1.50×1.60 | 0.22 | Knockback-proof juggernaut, drops loot |
| `steel-golem` | Steel Golem | **700** | **270** | 0 | 0 | 30 | 25 | 0 | 1.9 | 1.9 | 0.5 | 1.1 | 18 | 350 | 1.50×1.60 | 0.15 | Melee: steel juggernaut — **replaces stone golems** in the roster from its minFloor; **golem nests** roll it from its minFloor−4 (f14) |
| `mimic` | Mimic | **300** | **70** | **50** | 0 | 10 | 10 | 0 | 3.2 | 1.45 | 0.2 | 1.0 | 5 | 175 | 0.90×0.85 | 0.55 | A chest that bites — fast, brutal, guards real loot; every bite is a mixed 70 physical + 50 magical hit |

### Armor

Same curve as the player's armor: damage **taken** × `0.95^armor` per hit (each point removes 5% of the
remaining damage, rounded, minimum 1). Applied in `damageEnemy` before HP subtraction, so the floating
damage number and thorns reflection reflect the mitigated damage. Armor does **not** scale with floor
depth, and the bestiary only shows the ARMOR row for enemies with armor > 0 as a bare number —
the whole row hovers to a tip with this enemy's total reduction (Goblin `−19%` · Goblin Archer `−10%` ·
Goblin Assassin `−26%` · Goblin Shaman `−14%` · Hobgoblin `−34%` · Orc Captain `−46%` · Demon `−64%` · Orc `−40%` · Mimic `−40%` · Stone Golem `−64%` · Steel Golem `−79%` ·
Skeleton `−30%` · Skeleton Archer `−19%` · Skeleton Warrior `−40%` · Necromancer `−26%` · Death Knight `−71%` · Phantom `−40%` · Hell Fiend `−19%`; Imp and Wraith show none — the wraith is incorporeal).

Every type also has its **own `marmor` (magic armor), independent of armor** (Goblin 2 · Imp 4 ·
Goblin Archer 3 · Goblin Assassin 4 · Goblin Shaman 8 · Hobgoblin 5 · Orc Captain 5 · Orc 3 · Demon 24 · Wraith 2 · Stone Golem 15 · Steel Golem 25 · Mimic 10 ·
Skeleton 5 · Skeleton Archer 5 · Skeleton Warrior 5 · Necromancer 12 · Death Knight 15 · Phantom 6 · Hell Fiend 4 — armored orcs stay soft
to magic, the magical imp/wraith resist it): same ×0.95/pt curve but it mitigates **magical**
damage only — the two curves are mutually exclusive per damage part type in `hurtPlayer`/`damageEnemy` (armor
piercing and `DIFF.arm` shift physical armor only, marmor is untouched by both). The bestiary shows
a `MAGIC ARMOR` row under ARMOR whenever `marmor > 0`, bare number + whole-row hover tip with the
enemy's magic reduction.

### Damage types

Enemy damage lives in **three fields** — `dmg` (physical), `dmg2` (magic) and `dmg3` (chaos) —
resolved by `hurtPlayer` as separate parts: armor/`dr` mitigate only the physical part, **marmor
only the magical part** (player side `player.marmor`), **chaos is raw damage** (neither curve
touches it), thorns reflect only the physical part — while evasion
rolls **once** for the whole attack and one i-frame window covers it (the damage float shows the
summed total).
The **Wraith** and the **Goblin Shaman** put everything into the magic field (`dmg:0` with
`dmg2:50` / `dmg2:35`) — their bolts are pure magic damage.
The **Mimic** mixes two: `dmg2:50` adds a magic part to every bite, so one hit is
**70 physical + 50 magical**.
The **Demon** mixes physical and chaos: `dmg3:100` rides along with `dmg:100` — one hit is
**100 physical + 100 chaos** (chaos ignores armor and marmor). The **Hell Fiend** is pure chaos
at range: `dmg3:40` with no physical/magical parts, and its `closeDmg: 0.5` field multiplies
every damage part by **1.5×** when the player is within 3 tiles (see the section below).
Everyone else is plain physical (`dmg2:0`, `dmg3:0`).
The bestiary DMG row shows the parts — physical green, magic purple, chaos red (`70 + 50` for the
mimic, `100 + 100` for the demon, bare purple `50`/`35` for the wraith/shaman, bare red `40` for the hell fiend). Projectiles carry the
caster's `[[dmg,'physical'],[dmg2,'magical'],[dmg3,'chaos']]` parts (zero parts omitted) and
resolve them at hit the same way — the **Goblin Archer's** arrows are plain physical, so armor/dr/thorns mitigate them exactly
like a melee hit; only the projectile's glow is warm instead of the wraith's cyan.

### Evasion

`eva` (fraction, 0–1) is the chance an incoming attack **misses entirely**: `damageEnemy` rolls
`rng() < eva` first — on a miss there is no damage, no armor roll, no knockback, no wake-up, no flash,
just a blue italic MISS float and the dodge sfx. It gates **every** `damageEnemy` call (melee, skill
AoEs, phoenix burst, thorns reflect); the burn DoT subtracts HP directly in the enemy update and is
unaffected. The **Wraith** and the **Phantom** (`eva: 0.4` = 40%), the **Goblin Assassin** (`eva: 0.3` = 30%),
the **Skeleton Archer** (`eva: 0.25` = 25%), the **Goblin Archer** and the **Hell Fiend** (`eva: 0.15` = 15%) and the **Skeleton**
/ **Skeleton Warrior** (`eva: 0.1` = 10%) have it. Bestiary shows an EVASION row when `eva > 0`.

### Hell Fiend close-range bonus

The **Hell Fiend** has **no `minRange`** — it fires chaos bolts at any distance within its
6.0 range (it never backs away to keep distance). Its `closeDmg: 0.5` field makes every
landed hit deal **+50% damage when the player is within 3 tiles** (60 chaos instead of 40)
— a point-blank punisher: the bonus is applied to every damage part in both the projectile
and the (never-used) melee path, multiplying with the captain aura.

### Poison (Goblin Assassin)

Every melee hit the **Goblin Assassin** lands pushes one **poison stack** onto the player:
each stack deals **5 magic damage per second for 5 seconds**, mitigated by **marmor** like any
magical hit (no armor/dr, no thorns, **no i-frames** — the DoT ticks continuously in
`updatePlayer`, green wisps mark a poisoned player). Stacks are **independent timers** and fully
**stackable**: three hits inside 5 seconds = 15 dmg/s. A poison kill has no specific killer
("THE DUNGEON" on the death screen). The poison never triggers thorns and never counts as a
hit — it can finish you while i-frames from a direct hit are still up.
The assassin also **replaces the imp in crates/urns and in the floor spawn mix** from its own
minFloor (9) on — imps stop spawning on f9+ (mix weight gated to 0 there); the destruction loot
roll is unchanged (1/4 ambush slot), only the ambush type is swapped.

### Roster replacements

From each replacement type's own `minFloor` on, it **takes over the roster slot(s)** of the enemy
it replaces (the goblin/orc types for the undead; stone golem for the steel golem) — same mix
weight, new body (the replaced type simply stops spawning):

| floor | replaces | with |
|---|---|---|
| 10 | goblin (`grunt` 10) | **skeleton** (10) |
| 12 | goblin archer (`archer` 5) | **skeleton archer** (5) |
| 13 | hobgoblin (`hobgoblin` 6) | **skeleton warrior** (6) |
| 15 | goblin shaman (`shaman` 5) | **necromancer** (5) |
| 16 | orc + orc captain (`orc` 5 + `captain` 5) | **death knight** (10 — combined weight) |
| 17 | goblin assassin (`assassin` 5) | **phantom** (5) — also replaces him in crates/urns |
| 18 | stone golem (`stone-golem` 8) | **steel golem** (8 — inherits the stone golem's full weight; **nests roll it too** from f14) |

Mechanics: the `replaces` field on the ETYPES entry (code-only, like `ranged`); `genLevel`
filters the replaced types out of the weighted mix and appends the replacing type with the summed
weight once `fl >= minFloor`. The container ambush chain is imp → **assassin** (f9) → **phantom**
(f17). Secret-chamber golem nests use the same rule: stone golem from its minFloor−4 (f6),
**steel golem from its own minFloor−4 (f14)**.

### Necromancer summons

Every **10 s** the necromancer raises a **skeleton** beside itself — up to **3 living summons** at
once (per necromancer). Summons are tagged `owner` and leash to the caster's home; a summon that
dies frees its slot for the next tick. They fight, die and pay XP like any other skeleton.

### XP

Each enemy drops a **flat XP amount** — the bare number in the **XP formula** column above (the old
`N + floor×M` scaling was removed on 2026-12-18, user: "change enemies xp formula to just flat
number"; the values were retuned the same day, user: "i updated xp values"):
Goblin 25 · Imp 25 · Archer 40 · Hobgoblin 60 · Shaman 80 · Orc 90 · Captain 140 · Assassin 100 ·
Demon 330 · Wraith 120 · Stone Golem 200 · Steel Golem 350 · Mimic 175 · Skeleton 85 · Skeleton Archer 95 · Skeleton Warrior 155 · Hell Fiend 120 ·
Necromancer 280 · Death Knight 270 · Phantom 255 — the undead values were scaled proportionately to
their 2026-12-18 stat buffs (HP + damage up → XP up by the same factor, rounded to 5s).
`enemyXp(type)` returns the constant — floor
no longer matters; `sync_enemies.py` reads the column (bare number = flat, `N + floor×M` still
accepted) and rewrites the matching `enemyXp` case. XP is stored per-enemy as `e.xp` at spawn;
kill rewards use `e.xp || t.xp || 0` — the static `xp:` numbers still inside `ETYPES` are only a
safety fallback and are no longer synced from this doc. Gold drops are percentage-of-XP, so they
scale with these values automatically.

## Attack speed

Attack cycle = **windup → hit lands → cooldown** before the next windup can start.
Windup is the base-stats table's `windup (s)` column (`ETYPES[key].wd`; **default 0.38 s** fallback)
and cooldown is `cooldown (s)` (`ETYPES[key].atkCd`; **default 1.15 s** fallback) — both are synced
from the table like any other stat.
Melee hits only land if the player is within `range + 0.55` when the windup finishes.

The table below is derived from the base stats (`cycle = wd + atkCd`, `attacks/s = 1/cycle`)
and regenerated by `sync_enemies.py` — don't edit it by hand:

| enemy | full cycle (s) | attacks / s |
|---|---|---|
| Goblin | 1.0 | 1.00 |
| Imp | 0.7 | ~1.43 |
| Goblin Archer | 1.65 | ~0.61 |
| Hobgoblin | 1.35 | ~0.74 |
| Goblin Shaman | 1.9 | ~0.53 |
| Orc | 1.35 | ~0.74 |
| Orc Captain | 1.3 | ~0.77 |
| Demon | 1.2 | ~0.83 |
| Skeleton | 1.1 | ~0.91 |
| Skeleton Archer | 1.65 | ~0.61 |
| Skeleton Warrior | 1.35 | ~0.74 |
| Necromancer | 1.9 | ~0.53 |
| Death Knight | 1.3 | ~0.77 |
| Phantom | 0.85 | ~1.18 |
| Wraith | 2.0 | 0.50 |
| Stone Golem | 1.6 | ~0.63 |
| Steel Golem | 1.6 | ~0.63 |
| Mimic | 1.2 | ~0.83 |

Other timing values:
- Fresh spawn / resting at home: `atkCd = 0.5 + rng()` before the first attack.
- Mimic ambush reveal: `atkCd = 0.3` — its first bite comes almost instantly.
- The wraith backs away (`speed × 0.75`) when the player crowds inside its `minRange` 3.2.

## Enemy level & floor spawns (`genLevel`)

- Enemy count per floor: `min(4 + floor*2, 18)`.
- Mix weights (floor-gated by each type's `minFloor`): `grunt` 10 · `imp` 5 (f1–8 only — out of the mix from f9, the assassin's minFloor) · `archer` 5 (f≥3) · `hobgoblin` 6 (f≥4) · `orc` 5 (f≥5) · `shaman` 5 (f≥6) · `captain` 5 (f≥8) · `assassin` 5 (f≥9) · `wraith` 6 (f≥7) · `stone-golem` `3+min(f−minFloor,5)` (f≥10) · `demon` 5 (f≥18) · `hell-fiend` 5 (f≥14).
- **Roster replacements** (see the table above): from f10 the skeleton takes the goblin's slot, from
f12 the skeleton archer the goblin archer's, f13 the skeleton warrior the hobgoblin's, f15 the
necromancer the shaman's, f16 the death knight the **combined** orc+captain weight, f17 the phantom
the assassin's, f18 the steel golem the stone golem's — the replaced types stop spawning on those
floors.
- **No floor scaling** — every enemy spawns at its base stats (the old per-type `scaleFor()`
hp/dmg multipliers are gone). Each enemy instead carries a **level**: its type's **minFloor** —
the floor it can first appear on (`e.lv`, set by `spawnEnemy`; so a goblin is always LV 1 and a
stone golem always LV 10, no matter where it spawns). The level is drawn above the HP bar as a
`NAME LV n` billboard label (`enemyLabelTex`, cached per type+level). Difficulty still ramps via
count + mix; XP rewards are flat per type (no floor scaling).
- Spawn positions: random free cells in non-start rooms, ≥9 cells from the player start.

## Bonus / ambush spawns

- **Mimics** hide in chests (20% chance of one extra chest per floor is a mimic, gated to `fl >= minFloor` = 5 —
floors 1–4 are mimic-free; the roll is still consumed to keep seed determinism). On reveal (`revealMimic`) it spawns at
**base stats like normal spawns** (level = the mimic's minFloor 5; the former ×1.4 HP / ×1.15 DMG
ambush bonus was removed), instantly in `chase` state with no windup grace (`atkCd` 0.3) — it ambushed you.
- **Golem nests** in secret chambers (25% of chambers roll chest / portal / golem nest);
nests only from **stone golem minFloor−4 (floor 6)** — below that a rolled nest becomes a chest.
From **floor 14** (steel golem's own minFloor−4) a nest rolls a **steel golem** instead — it can even appear below its f18 minFloor via nests.
- **Orc Captain damage aura:** every enemy within **5 tiles** (the captain itself included) attacks
for **+10%** damage — `captainAura()` takes the **max** aura value, so multiple captains never
stack. Applied at attack time to the `dmg`/`dmg2`/`dmg3` parts (melee windup hits and projectile parts).
- **Goblin Shaman heal pulse:** every **1 s** it heals **every enemy within 5 tiles by 10** — the
caster itself included — capped at max HP; dead enemies are skipped. The timer is a per-enemy
`healT` accumulating in `updateEnemies`; each heal sparks a small green burst on the patient and
a blue pulse ring on the shaman.
- **Container ambush swap:** crates/urns roll their 1/4 ambush slot as usual, but the ambush is
an **imp below floor 9**, a **Goblin Assassin from f9**, and a **Phantom from f17** — same
burst sfx/sparks, type-tinted burst + toast per monster.

## Gold drops (on kill, from `damageEnemy`)

- **Mimic:** always drops a coin pickup worth **60–80%** of its XP reward.
- **Everyone else:** **50% chance** to drop **10–20%** of XP reward. Minimum 1 gold.

## AI (home-leash system)

- Each enemy records a **home** position (`hx/hz`, spawn spot / guarded chest / nest) and home room.
- `ENEMY_AGGRO = 15` — player closer than this wakes the enemy (idle → chase).
- `ENEMY_LEASH = 18` — player farther than this from home makes it give chase (chase → return); return pathing uses cached BFS flow fields toward home (`homeFields`).
- `ENEMY_REAGGRO = 8` — while returning, a player this close makes it turn and fight.
- Knockback on hit scales with `ETYPES[key].kb` (stone golem 0.22 = nearly immune; imp 1.35 = flies furthest).

## Bestiary (pause menu → ENEMY STATS)

- Mimic card hidden until a mimic is revealed on the current floor (`mimicSeenFloor`).
- Stone/steel golem cards hidden below their own minFloor until the floor's secret golem nest is
found (`golemNestSeenFloor`; from f14 a nest can even be a steel golem, revealing its card below f18); from floor 10 the stone golem is always shown.
- Both flags reset per floor in `genLevel`.
- Each card shows a dedicated 128px portrait from `enemyIcon(key)` (cached in `ENEMY_ICONS`), not the 64px world sprite — the mimic gets its own chest-with-teeth art instead of borrowing the goblin's. Exported as `assets/enemy_<key>.png` by `export_icons.py`.
- Cards always show **base stats** — enemies no longer scale with floor, and each world enemy's level (= its type's minFloor) is visible above its HP bar.