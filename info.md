# ROGUE — project info

Single-file WebGL2 first-person roguelike — everything lives in `rogue.html` (~400 KB, no build step, one inline `<script>`). The data documents below are the source of truth — **never duplicate their contents here**. `assets/` holds doc-only PNGs the game never loads (it draws its own icons in-canvas): 102 item icons `assets/<id>.png` (`python tools/export_icons.py`), 24 stat icons `assets/si_<stat>.png` (`python tools/export_stat_icons.py`), 20 bestiary portraits `assets/enemy_<key>.png` (drawn by `enemyIcon`). Helper scripts live in `tools/` (path-resolved from their own location).

**Data documents:**
- `items.md` → item catalog, bonus pools, damage/block formula + item code mechanics (`python tools/sync_items.py`)
- `enemies.md` → enemy base stats, XP, gold drops, enemy levels (`python tools/sync_enemies.py`)
- `powers.md` → power-up pool, rarities, effects + draft flow (`python tools/sync_powers.py`)
- `stats.md` → player stats catalog + damage-type rules + `makePlayer()` run-reset rule (doc-only)
- `interface.md` → HUD/overlay implementation, UI design decisions, element catalog (doc-only)
- `skills.md` → skill data table + skill mechanics (`python tools/sync_skills.py` regenerates `SKPARAMS`)
- `floors.md` → floor generation pipeline (doc-only, code is source of truth)
- `history.md` → per-change notes, newest first (unreleased changes live here, not in changelog)
- `changelog.md` → player-facing release notes, written only on explicit version-bump request

## Game version
`GAME_VERSION` constant at the top of the `<script>` block — currently **`'0.10'`** (shown as `v0.10` on title `#titleVer` and pause `#pauseVer`). Bump only when the user explicitly asks; then changelog entry + constant go in the same commit. Run records store it (`v` field).

## Working rules
- **Canonical file:** `rogue.html` (git, branch `main`) — edit THIS copy only.
- **Commit after every round of changes** with a descriptive message (+ Junie co-author trailer). **Version bumps are the only exception** — see above.
- **`changelog.md` is off-limits until the user asks to bump the version.**
- **Every release carries exactly one asset: `rogue.html`** — upload via `POST https://uploads.github.com/repos/{owner}/{repo}/releases/{id}/assets?name=rogue.html` (`application/octet-stream`; the `api.github.com` assets endpoint 404s with the stored token); attach nothing else.
- `.gitignore` excludes `.unsloth-packages/`, `.unsloth_attachments/`, `.idea/` — never `git add -A` blindly.
- Terminal is PowerShell on Windows — use PowerShell syntax (`;` chaining; no `&&`, no broad deletes).
- No node/deno. **Verification:** JS syntax via `python -c` + `esprima` (parse the single `<script>` block); runtime/screenshot via headless Chrome `--screenshot=<abs windows path>` on a throwaway `test.html` (inject a driving `<script>` before `</body>`; console errors via `--enable-logging=stderr`, grep `CONSOLE`); delete test artifacts after.

## Player level / XP
- **XP curve:** `xpNeed(l) = xpNeed(l-1) + (l-1)*20`, level 1→2 costs 100 — must NOT depend on floor number (see User preferences).
- **Enemy XP:** flat per-type constants in `enemies.md` (`enemyXp(type)`, stored as `e.xp` at spawn); gold drops are %-of-XP (rates in `enemies.md`).
- **Level up:** +10 max HP (run-scoped — baselines re-applied by `resetPlayerStats`), +20 HP heal, +3% `dmgMul`, and opens the power-up draft (`powers.md` → Draft flow).

## Gold
`player.gold` counter (topbar / pause / death / RUN STATS; `runStats.gold` = looted this run). Chest gold `round((18+floor*9)*(0.7..1.3) × luckGoldMul())`; enemy drop odds in `enemies.md`. Collected within 0.75, always (no cap). Potion/gem pickups are gated (`hp < maxhp` / `mana < maxmana`); gems give +20 mana. **Score was removed — never re-add it.**

## Inventory / equipment
- **8 equip slots** (`INV_SLOTS`): helmet, armor, gloves, boots, lhand, rhand, ring, amulet; state `inventory`, reset in `resetInventory()`. Every run starts with Old Sword equipped (`rhand:'oldsword'`).
- **Item registry shape, `mdmg` weapon-magic hit, bonus fields, `recalcEquipment` delta rules:** `items.md` → Code mechanics. Stat icons: `interface.md`.
- **Chest loot (`openChest` → `rollChestDrop()`):** gold + **exactly ONE drop** of 9 equal kinds (8 equipment slots + "skill", the latter only while skills remain undiscovered). Items: `rollRarity(floor)` picks slot+rarity, whole chest rerolled from scratch (200-iteration guard) if no item exists for that combo; skill: rarity-weighted (`skills.md` → Mechanics). Empty slot equips immediately; occupied slot → swap prompt (`showSwap`, game frozen behind the dialog). Full skill bar → replacement prompt (`skills.md`).
- **Skills are chest loot:** the run starts with Magic Bolt in slot 1; duplicate odds (`CHEST_DUP_SKILL_P`), skill levels/badges and the full-skill-bar replacement prompt all live in `skills.md` → Mechanics.

## Skills
All skill data AND mechanics live in `skills.md`. Quick facts: DASH (SHIFT) permanent, 5 slots on keys 1–5, 13-skill roster, run starts with Magic Bolt.

## Vision / discovery
- **90° cone (±45°)** off facing + reach = the `player.vision` stat (base `BASE_VISION=5` cells); a small periphery (<1.25 cells) is always visible. Discovery marks cells explored only inside cone AND LOS; scan box sized `ceil(vision)+1`.
- **Sources:** powers Hawkeye (+1), Farsight (+1.5); gear via the `vis` token (helmets/rings/amulets — `items.md`). Deltas flow through `eqTot.vis` in `recalcEquipment`; `resetPlayerStats()` restores base.
- **Minimap:** cone wedge; enemy dots only inside the cone with clear LOS. **Fog:** render-only distance fog, `uFogStart = vision`, `uFogEnd = vision + 5`.
- Tests: `test_vision.py`, `test_vision_stat.py`, `test_minimap_vision.py`, `run_test.py`.

## Enemy roster
**See `enemies.md`** — source of truth for base stats (`ETYPES`), flat XP, gold drops, enemy levels, spawn mix, roster replacements, ambush/nest spawns and AI tuning.

## Other systems
- **Damage types:** player-side rules (armor/block physical-only, chaos raw, thorns physical-only, magical always hits and never splashes, DoTs) in `stats.md` → Damage types; per-enemy damage parts and assassin poison in `enemies.md`.
- **Power-ups:** `powers.md` (pool, rarities, one-copy rule, level-up draft flow).
- **Pause menu / HUD:** `interface.md` (tabbed shell, bestiary discovery rules, paper-doll card, `--us` scaling, element catalog).
- **Geometry invariants (nothing may be inside rock):** `moveEnt` slides axis-by-axis, so an entity standing in a solid cell can never move — hence three guards: `nudgeFree` (breaks d≈0 standoffs), `inRock` rescue (snaps to `nearestOpenCell`), `computeField` BFS seeding (never an all `-1` field). Movement uses fixed r=0.3 (wide bodies still use 1-tile corridors; `contactR(e)` handles player contact distance); spawn placement clears each enemy's half-width (`floors.md`).
- **Seeds:** `mulberry32(floorSeed(fl))`; `?seed=12345` pins the run; seed shown in the pause menu (click to copy).
- **Mana:** `player.mana/maxmana` (50/50), passive regen `MANA_REGEN` 0.1/s; skills cost `mp` (`skills.md`); bar layout in `interface.md`.
- **Rendering:** raw WebGL2, lambert shader + up to 8 point lights + vision-scaled smoothstep fog; procedural textures; WebAudio sfx; fight feedback = hitstop, screenshake, particles, damage floats, toasts.

## User preferences
- Accent on **nice fight feedback**; layout made **more vertical**; mouse look required.
- XP requirement must NOT depend on floor number (user explicitly rejected floor-linked `floorXpNeed`).
- Walls are 2-sided quads; single-file constraint (`rogue.html` only).
- User communicates via short imperative commands; expects tables of numbers for balance questions.