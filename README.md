# ROGUE

**A first-person roguelike in a single HTML file.** Raw WebGL2, no engine, no build step, no external assets — every texture is drawn procedurally, every sound is synthesized with WebAudio, and the whole game is one `rogue.html` you can open straight from disk.

> A WEBGL2 DESCENT · NO ASSETS · NO MERCY

<p align="center">
  <img src="screens/title.png" width="49%" alt="Title screen with controls and difficulty picker">
  <img src="screens/gameplay.png" width="49%" alt="First-person view: goblins in a torch-lit corridor">
  <img src="screens/pause.png" width="70%" alt="Pause menu: character sheet, paper-doll equipment, power-ups and skill bar">
</p>

---

## Play it

1. Download or clone this repo.
2. Open `rogue.html` in any modern browser with **WebGL2** (Chrome, Edge, Firefox, Safari 15+).
3. Pick a difficulty, hit **DESCEND**.

No install, no server, no dependencies — it is a static file. Keyboard + mouse recommended; touch controls (on-screen dash/interact buttons, tappable skill icons) kick in automatically on touch devices, where EASY is the default difficulty.

### Controls

| Input | Action |
|---|---|
| `WASD` | Move |
| `MOUSE` | Look |
| `LMB` | Attack (hold to keep swinging) |
| `SHIFT` | Dash |
| `1`–`5` | Cast skills (tap the HUD icons on touch) |
| `E` | Open chests, containers and secret doors |
| `ESC` | Pause — character sheet, bestiary, run stats, settings |
| `RIFT` | Step into the cyan light to descend |

### Difficulty

| Tier | Modifiers |
|---|---|
| EASY | −40% enemy damage · −10% enemy speed · −2 armor |
| NORMAL | Standard stats |
| HARD | +20% enemy damage · +5% enemy speed · +2 armor |
| EXTREME | +50% enemy damage · +15% enemy speed · +5 armor |

---

## What's in it

- **Endless procedurally generated floors** — 44×44 tile grids, room + corridor layout with a 15-tile straight-run cap, torches, secret chambers, chests, breakable crates and urns, and an exit rift. Runs are fully **deterministic from a seed** (`?seed=12345` pins one; the seed is shown in the pause menu and click-to-copy).
- **Twenty enemy types** with distinct AI, armor, evasion and magic armor — goblins, imps, goblin archers, armored hobgoblins, goblin shamans, orcs, orc captains (with a non-stacking +10% damage aura), a chaos-wielding **demon**, poison-stacking **goblin assassins**, and a full **undead roster** — skeletons, skeleton archers, skeleton warriors, a summoning **necromancer**, **death knights** and evasive **phantoms** — which progressively **replace** their goblin/orc counterparts from floor 10 on, plus wraiths, **stone golems**, **steel golems** (the latter replacing stone golems from floor 18 in the roster and rolling in golem nests from floor 14), point-blank-loving **hell fiends** and chest-disguising **mimics**. Every enemy carries a **level** (its type's minimum floor) shown above its HP bar; deeper floors throw bigger, nastier mixes instead of stat-scaled enemies. A bestiary in the pause menu reveals entries as you meet them.
- **Leveling and power-ups** — XP from kills opens a 3-card **draft** on every level up, drawn from a pool of 30 power-ups across six rarity tiers. Epic and legendary powers are one-copy.
- **102 items over 8 equipment slots** (helmet, armor, gloves, boots, off-hand, main hand, ring, amulet) in six rarities, including **two-handed weapons** that stow your shield — and a paper-doll character sheet with per-stat hover tooltips.
- **13 skills** across five slots — learned from chest loot, each with its own rarity, mana cost, cooldown and up to level 5. Drag chips around in the pause menu to rebind slots.
- **Damage types** — physical, magical and chaos. Armor mitigates physical only, flat block and thorns are physical-only, magical spells always land, and both sides have evasion.
- **Deep stat model** — damage, crit and crit damage, attack speed, lifesteal, damage reduction, thorns, invulnerability, knockback, movement and vision speed, splash, evasion, armor piercing, magic armor, luck, health/mana regen and more, all fed by gear and power-ups through one delta-based recalculation.
- **A 90° vision cone with real discovery** — walls block sight, the minimap only shows enemies with clear line of sight, and render fog scales with your vision stat.
- **Merchants** — a hooded **trader** on every third floor and a spell merchant on floors 4, 7, 10, …, both selling gear and skills for gold.
- **Run records** — the last 50 finished runs are stored locally with floor, level, kills, gold and time.
- **Fight feedback** — hitstop, screen shake, blood and death particle bursts, floating damage numbers, hit flashes and toasts.

---

## Repository layout

| Path | What it is |
|---|---|
| `rogue.html` | **The entire game.** ~330 KB, one inline `<script>`, no build step. |
| `items.md` | Source of truth for the item catalog, bonus pools and the damage/block formula. |
| `enemies.md` | Source of truth for enemy base stats, XP formulas, gold drops and AI tuning. |
| `powers.md` | Source of truth for the power-up draft pool. |
| `skills.md` | Source of truth for skill data: rarity, cooldowns, mana costs, per-level numbers. |
| `stats.md` | Catalog of every player stat: key, icon, baseline, mechanic and sources. |
| `floors.md` | Explains the `genLevel` pipeline: seeding, rooms, corridors, secret chamber, placement. |
| `history.md` | Per-change notes, newest first (unreleased work lives here). |
| `changelog.md` | Player-facing release notes, written only on a version bump. |
| `info.md` | Project brief and working rules — read this first. |
| `tools/` | Helper scripts: `sync_items.py`, `sync_enemies.py`, `sync_powers.py`, `sync_skills.py` push the markdown tables into `rogue.html`; `verify_items.py` is a headless sanity pass over the item/equipment system; `export_icons.py`, `export_stat_icons.py`, `shot_icons.py` re-render `assets/` from the in-code sprite/icon functions. |
| `test/` | Headless Playwright tests (`run_test.py` plus one file per system). |
| `assets/` | Exported PNGs of item icons, bestiary portraits and stat icons — **documentation only**, the game draws its own icons in-canvas. |
| `screens/` | Screenshots used by this README. |

---

## Data-driven workflow

The markdown tables are the source of truth; the code is generated from them. Edit the doc, then run the matching script — each one validates its input and **aborts without writing** on a mismatch.

```bash
python tools/sync_items.py      # items.md     -> item bonus/weapon tables in rogue.html
python tools/sync_enemies.py    # enemies.md   -> ETYPES stats and enemyXp() formulas
python tools/sync_powers.py     # powers.md    -> POWERUPS array
python tools/sync_skills.py     # skills.md    -> SKPARAMS block
python tools/export_icons.py    # sprites      -> assets/*.png (run after any sprite change)
```

`stats.md` and `floors.md` are documentation only — update them by hand alongside the code.

### Testing

Tests drive the real game in a headless browser and assert on live state, so they catch logic and UI regressions rather than just syntax:

```bash
pip install playwright esprima
python -m playwright install chromium
python test/run_test.py            # loot, draft, inventory flows
python test/test_vision.py         # vision cone + discovery invariants
python test/test_luck_stat.py      # ...one file per system
```

---

## Conventions

- `rogue.html` is the only file the game reads. **No build step, no bundler, no external libraries.**
- Commit after every round of changes with a message describing the change.
- Unreleased changes go in `history.md`; `changelog.md` and `GAME_VERSION` are only touched when a version is bumped.
- A run gets a fresh player object from `makePlayer()` — add new stats there, never to a reset list.

---

**Version 0.8** — see [changelog.md](changelog.md) for release notes and [history.md](history.md) for the full change history.
