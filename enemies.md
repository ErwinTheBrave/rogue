# ROGUE — Enemy Reference

**Source of truth for enemy base stats and XP rewards.** After editing the base-stats table run `python tools/sync_enemies.py` — it rewrites the matching `ETYPES` fields and `enemyXp()` cases in `rogue.html` (code-only fields — textures, colors, AI flags, tips, `replaces`, summon params — are kept; prose here is documentation, not synced).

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

### Armor & magic armor

Damage **taken** × `0.95^armor` per hit (each point removes 5% of the remaining damage, rounded, min 1) — **physical only**; applied in `damageEnemy` before HP subtraction. `marmor` (table column **magic armor**) is independent, same curve, mitigates **magical** parts only — the two never touch the same damage part. Armor piercing and `DIFF.arm` shift physical armor only, marmor is untouched by both. Bestiary shows ARMOR / MAGIC ARMOR rows as bare numbers when > 0, whole-row hover tip with the total reduction (`−X%` = `1−0.95^n`).

### Damage types

Damage lives in **three fields** — `dmg` (physical), `dmg2` (magic), `dmg3` (chaos) — resolved by `hurtPlayer` as separate parts (zero parts omitted). Per-type values and mixes are in the table columns/notes above (wraith/shaman pure magic; mimic 70+50; demon 100 physical + 100 chaos; hell fiend pure chaos +50% within 3 tiles). Mitigation: armor/`dr` physical only, `marmor` magic only, **chaos is raw damage**; thorns reflect the physical part only. Projectiles carry the caster's parts and resolve them at hit (glow colour follows the parts). Bestiary DMG row colours the parts (physical green / magic purple / chaos red). Player-side rules: `stats.md` → Damage types.

### Evasion

`eva` (table column) = chance an incoming attack misses entirely: `damageEnemy` rolls `rng() < eva` first — on a miss: no damage, no armor roll, no knockback, no wake-up, just a blue italic MISS float + dodge sfx. It gates **every** `damageEnemy` call (melee, skill AoEs, phoenix burst, thorns reflect); burn/poison DoTs subtract HP directly and are unaffected. Bestiary shows an EVASION row when `eva > 0`.

### Poison (Goblin Assassin)

Every **landed** melee hit (`hurtPlayer` returns whether it landed — evaded MISS or i-framed swings never poison) pushes one stack: **5 magic damage/s for 5 s**, mitigated by **marmor** like any magical hit (no armor/dr, no thorns, **no i-frames**, never counts as a hit — it can finish you while i-frames from a direct hit are up). Stacks are independent timers, fully **stackable** (three hits in 5 s = 15 dmg/s); green wisps mark a poisoned player. A poison kill has no specific killer ("THE DUNGEON"). The assassin replaces the imp in crates/urns and the spawn mix from f9 (ambush chain imp → assassin f9 → phantom f17).

### Roster replacements

From each replacement type's `minFloor` on it **takes over the replaced type's roster slot** (same mix weight, new body; the replaced type stops spawning) — `replaces` field is code-only; `genLevel` filters the replaced type out of the weighted mix and appends the replacing type with the summed weight. Golem nests use the same rule: stone golem from its minFloor−4 (f6), steel golem from its own minFloor−4 (f14) — nests can show a steel golem below its f18 roster gate.

| floor | replaces | with |
|---|---|---|
| 10 | goblin (`grunt` 10) | **skeleton** (10) |
| 12 | goblin archer (`archer` 5) | **skeleton archer** (5) |
| 13 | hobgoblin (`hobgoblin` 6) | **skeleton warrior** (6) |
| 15 | goblin shaman (`shaman` 5) | **necromancer** (5) |
| 16 | orc + orc captain (`orc` 5 + `captain` 5) | **death knight** (10 — combined weight) |
| 17 | goblin assassin (`assassin` 5) | **phantom** (5) — also replaces him in crates/urns |
| 18 | stone golem (`stone-golem` 8) | **steel golem** (8 — inherits the stone golem's full weight; **nests roll it too** from f14) |

### Necromancer summons

Every **10 s** the necromancer raises a **skeleton** beside itself — up to **3 living summons** per caster; summons are tagged `owner` and leash to the caster's home, a dead summon frees its slot. They fight, die and pay XP like any other skeleton.

### XP

**Flat per-type amount** — the bare number in the **XP formula** column (the old `N + floor×M` scaling was removed 2026-12-18; undead values were scaled proportionately to their same-day stat buffs). `enemyXp(type)` returns the constant; XP is stored per-enemy as `e.xp` at spawn, kill rewards use `e.xp || t.xp || 0` (the static `xp:` in `ETYPES` is a fallback only). `sync_enemies.py` reads the column (bare number = flat, `N + floor×M` still accepted). Gold drops are percentage-of-XP, so they scale automatically.

## Attack speed

Attack cycle = **windup → hit lands → cooldown**. Windup = the table's `windup (s)` column (`ETYPES[key].wd`, default 0.38 s fallback), cooldown = `cooldown (s)` (`atkCd`, default 1.15 s) — both synced from the table. Melee hits only land if the player is within `range + 0.55` when the windup finishes. Fresh spawn / resting at home: `atkCd = 0.5 + rng()` before the first attack; mimic ambush reveal: `atkCd = 0.3`; the wraith backs away (`speed × 0.75`) when the player crowds inside its `minRange` 3.2. (The old derived per-enemy attacks/s table was pure duplication of these two columns and was removed.)

## Enemy level & floor spawns (`genLevel`)

- Enemy count per floor: `min(4 + floor*2, 18)`. Positions: random free cells in non-start rooms, ≥9 cells from the player start.
- Mix weights (floor-gated by each type's `minFloor`): `grunt` 10 · `imp` 5 (f1–8 only — out of the mix from f9) · `archer` 5 (f≥3) · `hobgoblin` 6 (f≥4) · `orc` 5 (f≥5) · `shaman` 5 (f≥6) · `captain` 5 (f≥8) · `assassin` 5 (f≥9) · `wraith` 6 (f≥7) · `stone-golem` `3+min(f−minFloor,5)` (f≥10) · `hell-fiend` 5 (f≥14) · `demon` 5 (f≥18).
- **No floor scaling** — every enemy spawns at its base stats (the old per-type `scaleFor()` hp/dmg multipliers are gone). Each instead carries a **level** = its type's `minFloor` (`e.lv`, set by `spawnEnemy`; a goblin is always LV 1, a stone golem always LV 10) drawn above the HP bar as a `NAME LV n` billboard (`enemyLabelTex`, cached per type+level). Difficulty ramps via count + mix.

## Bonus / ambush spawns

- **Mimics** hide in chests (20% chance of one extra chest per floor being a mimic, gated to `fl >= 5` — floors 1–4 are mimic-free; the roll is still consumed to keep seed determinism). On reveal (`revealMimic`) it spawns at **base stats like normal spawns** (the former ×1.4 HP / ×1.15 DMG ambush bonus was removed), instantly in `chase` with `atkCd` 0.3.
- **Golem nests** in secret chambers (25% of chambers roll chest / portal / golem nest — gates in Roster replacements).
- **Orc Captain damage aura:** every enemy within **5 tiles** (the captain included) attacks for **+10%** damage — `captainAura()` takes the **max**, so multiple captains never stack; applied at attack time to the `dmg`/`dmg2`/`dmg3` parts.
- **Goblin Shaman heal pulse:** every **1 s** it heals **every enemy within 5 tiles by 10** (itself included) capped at max HP, dead enemies skipped — per-enemy `healT` timer; green spark on the patient, blue pulse ring on the shaman.

## Gold drops (on kill, from `damageEnemy`)

- **Mimic:** always drops a coin pickup worth **60–80%** of its XP reward.
- **Everyone else:** **50% chance** to drop **10–20%** of XP reward. Minimum 1 gold.

## AI (home-leash system)

- Each enemy records a **home** position (`hx/hz` — spawn spot / guarded chest / nest) and home room.
- `ENEMY_AGGRO = 15` — player closer than this wakes the enemy (idle → chase). `ENEMY_LEASH = 18` — player farther than this from home makes it give chase (chase → return; return pathing uses cached BFS flow fields toward home, `homeFields`). `ENEMY_REAGGRO = 8` — while returning, a player this close makes it turn and fight.
- Knockback on hit scales with the table's `kb resist` (stone golem 0.22 = nearly immune; imp 1.35 = flies furthest).

## Bestiary (pause menu → ENEMY STATS)

- Discovery rules (mimic/golem card gating, per-floor flags) and card layout — see `interface.md`. Cards show a dedicated 128px portrait from `enemyIcon(key)` (cached in `ENEMY_ICONS`, exported as `assets/enemy_<key>.png`); the mimic gets its own chest-with-teeth art. Cards always show **base stats** — no floor scaling, and each world enemy's level (= its type's minFloor) is visible above its HP bar.