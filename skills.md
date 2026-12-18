# SKILLS — source of truth (data only)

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
- **Damage skills** (dmg/dmgPerLv present): per hit = `(dmg + player.level × dmgPerLv) × dmgMul × skillLv(id) × magicPower` — `magicPower` is ×1.0 for the weapon-based physical skills (`PHYS_SKILLS` = whirl/omnislash in code)
- **skillLv(id)** = skill level from duplicate drops (×1.2 per level) — `skLvl(id)` in code
- **magicPower** = player stat (baseline ×1.00, `skPow(id)` in code): multiplies magic skill damage **and healing**; displayed as `%`, hidden at baseline; no in-game source yet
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
- Slot order, HUD bar, pause-menu drag-n-drop and chest-loot flow are code behavior — see `info.md`.
- DASH (SHIFT) is a permanent built-in, not a skill — it is not in this table.
- Adding a skill = new row here + new `SKILLS` entry (glyph/col/cast) in code, then run the sync script.
- STARTING SKILL: the player begins each run with `magicbolt` (common) in slot 1 — set in `resetPlayerStats()`.