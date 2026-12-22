# SKILLS — source of truth (data + mechanics)

This table defines every castable skill's tunable data: **rarity, name, description,
cooldown, mana cost, and the dmg/heal numbers**. After editing run:

```
python tools/sync_skills.py
```

The script regenerates the `SKPARAMS` block in `rogue.html` (between
`SKPARAMS-START` / `SKPARAMS-END` markers) from the table below and aborts
without writing if the id set no longer matches the `SKILLS` registry in code
or a row is malformed. Glyphs/colors and the cast logic itself live in code —
only the numbers below are doc-driven.

## Formula contract
- **rarity** uses the power-up tiers: common / uncommon / magic / rare / epic / legendary — shown on tiles, tooltips and loot cards; chest skill drops roll rarity first (`rollRarity`) then pick an unknown skill of it
- **Damage skills** (dmg/dmgPerLv present): per hit = `(dmg + player.level × dmgPerLv) × skillLv(id) × magicPower` — the 10 magic skills scale **ONLY** with magicPower, never with dmgMul. **Mult skills** (whirl/omnislash — `PHYS_SKILLS` in code): melee roll × `mult` × `dmgMul` × skillLv(id)
- **skillLv(id)** = skill level from duplicate drops (×1.2 per level) — `skLvl(id)` in code
- **magicPower** = player stat (baseline ×1.00, `skPow(id)` in code): multiplies magic skill damage **and healing**; displayed as `%`, hidden at baseline; sources: **Arcane Tome** power-up (+25%) and gear via the `mpow` bonus field (items.md magic-power pool)
- **r / range / arcRange** = radii in cells; **falloff** = damage lost at edge of radius; **burn/slow** = status seconds applied
- **healPct** (mend, soulharvest): heal = `round(maxhp × healPct [× n souls for soulharvest] × skillLv(id) × magicPower)`
- **mult** (whirl): melee damage multiplier
- **jumpFalloff / maxTargets** (chain): per-jump damage multiplier / max arc targets
- A cast that finds no target must return `false` (refuses without burning cd/mana) — chain does this in code

## Skills
| id | rarity | name | description | cd | mp | effect params (JS) |
|---|---|---|---|---|---|---|
| `magicbolt` | common | MAGIC BOLT | Hurl a arcane bolt at the nearest enemy (needs a target) | 3 | 8 | `{dmg:12,dmgPerLv:2,range:12}` |
| `mend` | common | MEND | Restore 10% of max HP | 18 | 35 | `{healPct:0.1}` |
| `firanova` | uncommon | FIRE NOVA | Burst of flame around you — damage + burn | 9 | 25 | `{r:3.6,dmg:26,dmgPerLv:2,falloff:0.35,burn:3}` |
| `whirl` | uncommon | WHIRLWIND | 360° strike — 1.8× melee damage all around | 8 | 20 | `{r:2.6,mult:1.8}` |
| `twinfang` | uncommon | TWIN FANG | Two spectral fangs strike the two nearest enemies (needs a target) | 7 | 22 | `{dmg:16,dmgPerLv:2,range:9,maxTargets:2}` |
| `frostnova` | magic | FROST NOVA | Chill everything nearby — heavy slow + light damage | 12 | 30 | `{r:4.4,dmg:14,dmgPerLv:1,slow:4}` |
| `chain` | magic | CHAIN LIGHTNING | Arc between up to 4 enemies (needs a target) | 11 | 30 | `{dmg:20,dmgPerLv:2,range:10,maxTargets:4,arcRange:5,jumpFalloff:0.75}` |
| `impale` | rare | IMPALE | Spike a piercing line of earth in front of you (needs a target) | 10 | 30 | `{len:8,width:1.2,dmg:30,dmgPerLv:3}` |
| `soulharvest` | rare | SOUL HARVEST | Reap nearby souls — damage + heal 2% max HP per soul | 14 | 40 | `{r:3.2,dmg:22,dmgPerLv:2,healPct:0.02}` |
| `blizzard` | epic | BLIZZARD | Howling blizzard — heavy slow + damage in a wide radius | 16 | 45 | `{r:5,dmg:18,dmgPerLv:2,slow:6}` |
| `timewarp` | epic | TIME WARP | Warp time around you — everything nearby crawls | 20 | 50 | `{r:10,slow:5,dmg:10,dmgPerLv:1}` |
| `meteor` | legendary | METEOR | Call a meteor — massive AoE damage + burn | 25 | 60 | `{r:6,dmg:70,dmgPerLv:5,falloff:0.4,burn:4}` |
| `omnislash` | legendary | OMNISLASH | Whirl of blades — 3× melee damage to everything around you | 22 | 55 | `{r:3.5,mult:3.0}` |

## Notes
- DASH (SHIFT) is a permanent built-in, not a skill — it is not in this table.
- Adding a skill = new row here + new `SKILLS` entry (glyph/col/cast) in code, then run the sync script.
- STARTING SKILL: the player begins each run with `magicbolt` (common) in slot 1 — set in `resetPlayerStats()`.

## Mechanics (moved from `info.md` — no duplication there)
- **6 skills total:** DASH is permanent with a fixed unchangeable key **SHIFT** (existing `tryDash`); 5 slots bound to keyboard **1–5** (`Digit1–5` + `Numpad1–5` → `useSkill(slot)`) and **direct tap on the HUD icons** on touch devices (`body.touch .skl{pointer-events:auto}`, touchstart → `useSkill`/`tryDash`; the old `#tDash` round button still works). The title-screen controls list has a `1–5 — skills` row.
- **State:** `player.skillOrder` = array of 5 ids (slot i → id), `player.skillCd` = {id: seconds}; both reset in `resetPlayerStats()`. CDs tick in `updatePlayer`. Cooldowns are keyed by skill id, so they follow a skill when slots are swapped.
- **Registry split:** `SKILLS` (in code, id → {glyph, col, cast()}) holds visuals + cast logic only; **`SKPARAMS`** (generated block between `SKPARAMS-START/END` markers) holds all tunable data — rarity, name, desc, cd, mp and dmg/heal params. Casts read params via `SKPARAMS.<id>`; UI reads name/desc/cd/mp from `SKPARAMS`. `sync_skills.py` emits rarity as **`rar:`** — *not* `r:`, which several skills already use as their radius param (duplicate-key clobber).
- **Numeric effect line — `skStatNums(id)`:** shared by chest loot cards, wizard shop spell cards and pause chip tooltips (`.tk-nums` row): `DMG n +m/LV` (per-lv part greyed), `DMG ×mult` (whirl/omnislash), `HEAL n%` (+`/SOUL` when the skill also has dmg — soulharvest), `BURN n s`, `SLOW n s`, `LEN n × W n` (impale), `RADIUS n`, `TARGETS n`, `RANGE n` — falloff/arc params deliberately hidden. **`skStatNums(id,true)`** (pause tooltips only, `792a9b9`) resolves the numbers at the current player state instead: spell `DMG` = (base+level×per-lv)×**`skPow(id)`**×skLvl (`skPow` = `player.magicPower`, **not** dmgMul — fixed `155873d` after the tooltip showed magic skills scaling with DMG MULT; the casts were always correct, only the display), physical mult skills = avg melee roll (`baseDmg+dmgAdd/2`)×mult×dmgMul×skLvl with a greyed `/HIT` suffix (dmgMul is right here — they are physical), heals = max-HP points ×skPow (`/SOUL` for soulharvest); the formula-style `EFFECT ×N` meta span was replaced by `LV n`.
- **Skill levels:** live in `player.skillLv{}` (1 on learn, +1 per level-up drop, reset with the run); `skLvl(id)` = `skillLv[id]||1` multiplies every skill's effect. Badges: HUD cell bottom-left `LV n` (gold, `.skl.maxlv` at LV 5), pause chip gold `LV n` corner badge + tooltip name `SKILL · LV n`, cell hover title.
- **Rarity display:** rarity dot bottom-left of pause chips (`.skrdot`, tier color), `RARITY TIER` span in chip tooltips, tier prefix on chest loot cards (`COMMON · NEW SKILL · SLOT n`), `[TIER]` in the HUD cell hover title.
- **HUD skill bar:** `#skillbar` centered above the health/dash bars (bottom 78px): locked dash cell (» SHIFT, synced to dash cd) + 5 slot cells with glyph, slot number, mp cost top-left (`.skm`, red + dimmed glyph when unaffordable, `.nomana`), dark cooldown fill (top-down) and `ready` glow; undiscovered slots hidden (`.skl.empty{display:none}`); refreshed each frame in `updateHUD` → `updateSkillbar()`.
- **Pause menu SKILLS block:** `renderPlayerCard()` appends a full-width block **below the stats/power-up columns**: locked DASH·SHIFT chip + 5 chips `[1..5] glyph name`. **Drag-n-drop** (pointer events — works with mouse AND touch) swaps a skill between slots: pointerdown on chip → ghost clone follows pointer, `elementFromPoint` highlights target (`drophl`), pointerup swaps `skillOrder` entries, re-renders card + HUD bar, `pickup` sfx. Interactions inside `.skwrap` stopPropagation so they don't bubble to `pauseOv` (which would resume the game). DnD code: `initSkillDnD/skDragStart/skDragMove/skDragEnd`. Chip tooltip carries a `.tk-nums` row (`MP n · ` + `skStatNums`) between desc and the SLOT/RARITY/CD/EFFECT meta.
- **Skill CD reduction stat:** `player.skillCdMul` (baseline ×1.00, lower = shorter cooldowns; reset in `resetPlayerStats()`). Casts store the **effective** cd `SKPARAMS.cd × skillCdMul`, and the skillbar overlay divides by the same value, so reduced cds drain proportionally faster. Source: **Chrono Sigil** power-up (rare, ×0.80). UI: pause card `SKILL CD ×n.nn` row (always), skill-cell hover title + pause chip CD meta show effective seconds, bottom-left HUD gets a `SKILL CD ×n.nn` line only while ≠ 1.00. Test: `test/test_skillcd_stat.py`.
- **Magic power stat:** `player.magicPower` (baseline ×1.00, reset in `resetPlayerStats()`) — multiplies the damage **and healing** of magic skills: every magic cast applies `skPow(id)` (`player.magicPower` for all skills except the weapon-based physical `whirl`/`omnislash`), covering mend's heal and soulharvest's per-soul heal; burn/slow **durations** unaffected. `player.dmgMul` (a weapon stat) was removed from all 10 magic-skill damage formulas (2026-12-18, user: "magic skills should not be scaled by damage mult, only by magic power"); the physical `whirl`/`omnislash` and weapon swings still scale with `dmgMul`. UI: pause card `MAGIC PWR ±n%` row (blue spellbook icon) and the bottom-left HUD `MAGIC PWR ±n%` line, both only while ≠ ×1.00 — the HUD DMG row additionally appends a purple `+magic` range **only when the weapon has magic damage** (`wMd × magicPower`; absent at run start, 2026-12-17). Test: `test/test_magicpower_stat.py` (`dmgMulNoMagic`: identical magicbolt damage at dmgMul 1 vs 2; `whirlScalesWithDmgMul`: 45→90 at ×1→×2).
- **Chest skill drops:** the `skill` side of `rollChestDrop()`'s kind roll (1/9): a duplicate roll is only **35%** likely (`CHEST_DUP_SKILL_P`): with some skills still undiscovered, skill drops are 65% learn-new / 35% level-up of a random known skill; when all 5 are known every drop is a level-up; a known pick returns `{type:'skillup'}` instead of `'skill'`. New-skill card shows `NEW SKILL · SLOT n`, level-up card shows `SKILL → LV n · LEVEL UP · +20% EFFECT` with the next level's multiplier; either way button is `TAKE ALL`. Both cards list `CD n s · n MP` plus a numeric effect line from `skStatNums()`. After all 5 are learned the skill kind keeps rolling — every skill drop is a level-up. `useSkill` on an empty slot is a no-op.
- **Full skill bar → replacement prompt, never a lost drop:** when all 5 slots are learned and a NEW skill arrives (chest `TAKE ALL` with a `skill` drop, or wizard buy of an unknown spell), `showSkillSwap(newId, buy?)` opens — the `#lootOv2` overlay reused with its title swapped to `SKILL BAR FULL` (the `<h1>` carries the `#lootTitle2` id; `showSwap` resets it to `YOU ALREADY CARRY ONE`): a wrapping row of 5 cards for the owned skills (glyph, name, tier · LV · SLOT, `skStatNums` line, `REPLACE WITH <NEW>` footer) — clicking one puts the new skill in that slot at LV 1 (`skillCd` reset, `buildSkillBar`+`refreshSkillbar`, toast), `KEEP ALL FIVE` discards the drop. Chest path: the TAKE ALL handler routes to it (free, no `buy` context); the full-bar loot card reads `SKILL BAR FULL · REPLACES A KNOWN SKILL` instead of `NEW SKILL · SLOT 6`. Wizard path (`buyTraderItem` → `showSkillSwap(newId, buy={i,price})`, 2026-12-18, user: "do the same for skills"): the prompt opens FIRST and nothing is charged — the gold is deducted only when a replacement card is clicked (the stock spell is marked sold then, `runStats.trades` counted, shop re-rendered behind the prompt), and `KEEP ALL FIVE` sends the spell back to the shop untouched (never marked sold), mirroring KEEP on a same-slot buy. The shop stays visible behind it (`tradeOpen` → re-pause). A known spell still just levels up (charged immediately); a free slot still learns directly. Tests: `test/test_skill_swap.py`, `test/test_trader_swap_buy.py`.