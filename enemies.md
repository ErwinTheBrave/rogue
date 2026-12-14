# ROGUE — Enemy Reference

**This file is the source of truth for enemy base stats and XP rewards.**
After editing the base-stats table, run `python sync_enemies.py` —
it rewrites the matching fields in the `ETYPES` registry and the `enemyXp()` formulas in
`rogue.html` (code-only fields like textures, colors, AI flags, tips are kept
as-is; prose sections are documentation, not synced).

## Base stats (`ETYPES`)

| key | display | HP | DMG | armor | evasion | speed | attack range | minFloor | XP formula | size (w×h) | kb resist | notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `grunt` | Goblin | **60** | **15** | 2 | 0 | 2.5 | 1.25 | 1 | `19 + floor` | 0.85×0.95 | 1.0 | Common fodder — dangerous in numbers |
| `imp` | Imp | **38** | **10** | 0 | 0 | 3.5 | 1.05 | 4 | `24 + floor` | 0.60×0.66 | 1.35 | Tiny, fragile, painfully fast |
| `brute` | Brute | **140** | **30** | 6 | 0 | 2 | 1.55 | 3 | `50 + floor×2` | 1.00×1.35 | 0.55 | Heavy hitter, long slow windup (`wd` 0.46) |
| `wraith` | Wraith | **100** | **19** | 0 | 0.4 | 2.8 | 7.5 (min 3.2) | 4 | `40 + floor×2` | 0.72×0.95 | 1.1 | Ranged: spectral bolts, projSpeed 4.3, hovers 0.34, alpha 0.92, keeps its distance; 40% evasion |
| `golem` | Golem | **280** | **46** | 12 | 0 | 1.75 | 1.85 | 6 | `100 + floor×4` | 1.50×1.60 | 0.22 | Knockback-proof juggernaut (`wd` 0.60), drops loot |
| `mimic` | Mimic | **200** | **50** | 4 | 0 | 3.2 | 1.45 | 1 | `125 + floor×5` | 0.90×0.85 | 0.55 | A chest that bites — fast, brutal, guards real loot |

### Armor

Same curve as the player's armor: damage **taken** × `0.95^armor` per hit (each point removes 5% of the
remaining damage, rounded, minimum 1). Applied in `damageEnemy` before HP subtraction, so the floating
damage number and thorns reflection reflect the mitigated damage. Armor does **not** scale with floor
depth, and the bestiary only shows the ARMOR row for enemies with armor > 0 (Goblin ×0.90 · Brute
×0.77 · Mimic ×0.81 · Golem ×0.54; Imp and Wraith have none — the wraith is incorporeal).

### Evasion

`eva` (fraction, 0–1) is the chance an incoming attack **misses entirely**: `damageEnemy` rolls
`rng() < eva` first — on a miss there is no damage, no armor roll, no knockback, no wake-up, no flash,
just a blue italic MISS float and the dodge sfx. It gates **every** `damageEnemy` call (melee, skill
AoEs, phoenix burst, thorns reflect); the burn DoT subtracts HP directly in the enemy update and is
unaffected. Only the **Wraith** has it: `eva: 0.4` (40%). Bestiary shows an EVASION row when `eva > 0`.

### XP

Each enemy's reward scales with floor depth per the **XP formula** column above (implemented in
`enemyXp(type)` using the global `floorNum`; `sync_enemies.py` reads the column and rewrites the
matching `enemyXp` case). XP is stored per-enemy as `e.xp` at spawn; kill rewards use
`e.xp || t.xp || 0` — the static `xp:` numbers still inside `ETYPES` are only a safety fallback and
are no longer synced from this doc.

Buff applied 2026-12-12 (old → new): Goblin 42/11→60/15 · Imp 26/7→38/10 · Brute 95/22→140/30 ·
Wraith 70/14→100/19 · Golem 190/34→280/46 · Mimic 120/26→200/50 (first buffed to 170/35,
then set to 200/50 and its ambush bonus removed). Roughly **+45% HP, +36% DMG** per type.

## Attack speed

Attack cycle = **windup (`wd`, seconds) → hit lands → cooldown (`atkCd`)** before the next windup can start.
Windup comes from `ETYPES[key].wd` (**default 0.38 s** fallback); the post-hit cooldown comes from
`ETYPES[key].atkCd` (**default 1.15 s** fallback) — every type now sets both explicitly.
Melee hits only land if the player is within `range + 0.55` when the windup finishes.

| enemy | windup `wd` (s) | cooldown (s) | full cycle (s) | attacks / s |
|---|---|---|---|---|
| Goblin | 0.4 | 0.8 | 1.2 | ~0.83 |
| Imp | 0.3 | 0.7 | 1.0 | 1.00 |
| Brute | 0.45 | 1.0 | 1.45 | ~0.69 |
| Wraith | 0.5 | 1.5 | 2.0 | 0.50 |
| Golem | 0.60 | 1.15 | 1.75 | ~0.57 |
| Mimic | 0.2 | 1.0 | 1.2 | ~0.83 |

Other timing values:
- Fresh spawn / resting at home: `atkCd = 0.5 + rng()` before the first attack.
- Mimic ambush reveal: `atkCd = 0.3` — its first bite comes almost instantly.
- The wraith backs away (`speed × 0.75`) when the player crowds inside its `minRange` 3.2.

(`wd` and `atkCd` are code-only fields — `sync_enemies.py` does not rewrite them; edit them in `ETYPES` directly
and keep this table in sync by hand.)

## Per-floor scaling (`genLevel`)

- Enemy count per floor: `min(4 + floor*2, 18)`.
- Mix weights (floor-gated): `grunt` 10 · `imp` 5 (f≥4) · `brute` 5 (f≥3) · `wraith` 6 (f≥4) · `golem` `3+min(f−6,5)` (f≥6).
- HP multiplier: `1 + 0.07×(floor−1)` · DMG multiplier: `1 + 0.05×(floor−1)`.
- Spawn positions: random free cells in non-start rooms, ≥9 cells from the player start.

## Bonus / ambush spawns

- **Mimics** hide in chests (20% chance of one extra chest per floor is a mimic). On reveal (`revealMimic`) it spawns with the **same floor scaling as normal spawns** (HP ×(1+0.07(f−1)), DMG ×(1+0.05(f−1)) — the former ×1.4 HP / ×1.15 DMG ambush bonus was removed), instantly in `chase` state with no windup grace (`atkCd` 0.3) — it ambushed you.
- **Golem nests** in secret chambers (30% of chambers roll chest / portal / golem nest).

## Gold drops (on kill, from `damageEnemy`)

- **Mimic:** always drops a coin pickup worth **60–80%** of its XP reward.
- **Everyone else:** **50% chance** to drop **10–20%** of XP reward. Minimum 1 gold.

## AI (home-leash system)

- Each enemy records a **home** position (`hx/hz`, spawn spot / guarded chest / nest) and home room.
- `ENEMY_AGGRO = 15` — player closer than this wakes the enemy (idle → chase).
- `ENEMY_LEASH = 18` — player farther than this from home makes it give chase (chase → return); return pathing uses cached BFS flow fields toward home (`homeFields`).
- `ENEMY_REAGGRO = 8` — while returning, a player this close makes it turn and fight.
- Knockback on hit scales with `ETYPES[key].kb` (golem 0.22 = nearly immune; imp 1.35 = flies furthest).

## Bestiary (pause menu → ENEMY STATS)

- Mimic card hidden until a mimic is revealed on the current floor (`mimicSeenFloor`).
- Golem card hidden below minFloor 6 until the floor's secret golem nest is found (`golemNestSeenFloor`); from floor 6 always shown.
- Both flags reset per floor in `genLevel`.
