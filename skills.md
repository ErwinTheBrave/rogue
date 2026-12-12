# SKILLS — source of truth (data only)

This table defines every castable skill's tunable data: **name, description,
cooldown, mana cost, and the dmg/heal numbers**. After editing run:

```
python sync_skills.py
```

The script regenerates the `SKPARAMS` block in `rogue.html` (between
`SKPARAMS-START` / `SKPARAMS-END` markers) from the table below and aborts
without writing if the id set no longer matches the `SKILLS` registry in code
or a row is malformed. Glyphs/colors and the cast logic itself live in code —
only the numbers below are doc-driven.

## Formula contract
- **Damage skills** (dmg/dmgPerLv present): per hit = `(dmg + player.level × dmgPerLv) × dmgMul × skillLv(id)`
- **skillLv(id)** = skill level from duplicate drops (×1.2 per level) — `skLvl(id)` in code
- **r / range / arcRange** = radii in cells; **falloff** = damage lost at edge of radius; **burn/slow** = status seconds applied
- **healPct** (mend): heal = `round(maxhp × healPct × skillLv(id))`
- **mult** (whirl): melee damage multiplier
- **jumpFalloff / maxTargets** (chain): per-jump damage multiplier / max arc targets
- A cast that finds no target must return `false` (refuses without burning cd/mana) — chain does this in code

## Skills
| id | name | description | cd | mp | effect params (JS) |
|---|---|---|---|---|---|
| `firanova` | FIRE NOVA | Burst of flame around you — damage + burn | 9 | 25 | `{r:3.6,dmg:26,dmgPerLv:2,falloff:0.35,burn:3}` |
| `frostnova` | FROST NOVA | Chill everything nearby — heavy slow + light damage | 12 | 30 | `{r:4.4,dmg:14,dmgPerLv:1,slow:4}` |
| `mend` | MEND | Restore 25% of max HP | 18 | 35 | `{healPct:0.25}` |
| `whirl` | WHIRLWIND | 360° strike — 1.8× melee damage all around | 8 | 20 | `{r:2.6,mult:1.8}` |
| `chain` | CHAIN LIGHTNING | Arc between up to 4 enemies (needs a target) | 11 | 30 | `{dmg:20,dmgPerLv:2,range:10,maxTargets:4,arcRange:5,jumpFalloff:0.75}` |

## Notes
- Slot order, HUD bar, pause-menu drag-n-drop and chest-loot flow are code behavior — see `info.md`.
- DASH (SHIFT) is a permanent built-in, not a skill — it is not in this table.
- Adding a skill = new row here + new `SKILLS` entry (glyph/col/cast) in code, then add the id to a `player.skillOrder` slot.