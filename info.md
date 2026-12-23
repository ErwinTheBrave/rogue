# ROGUE — project info

Single-file WebGL2 first-person roguelike. **Everything lives in `rogue.html`** (no build step, ~400 KB, one inline `<script>`). The only files on disk are the data documents below plus `assets/` — 102 exported 64px transparent PNGs of the in-game item icons (`assets/<id>.png`), 24 stat icons (`assets/si_<stat>.png`, `python tools/export_stat_icons.py`) plus twenty 128px bestiary portraits (`assets/enemy_<key>.png`, drawn by `enemyIcon`), referenced by the item/enemy tables for display only; the game itself draws icons in-canvas and never loads these. Regenerate after any sprite change: `python tools/export_icons.py`. Helper scripts (sync/export/verify) live in `tools/` — run them from the repo root or anywhere: they resolve their paths from their own location.

**Data documents — source of truth, never duplicate their contents here:**
- `items.md` → item catalog, per-item-type bonus pools, damage/block formula + item code mechanics (`python tools/sync_items.py`)
- `enemies.md` → enemy base stats, XP formulas, gold drops, enemy levels (`python tools/sync_enemies.py`)
- `powers.md` → power-up draft pool, rarities, effects + draft flow (`python tools/sync_powers.py`)
- `stats.md` → player stats catalog: keys, short names (icons), types, baselines, exact mechanics, sources (item tokens + powers), damage-type rules, `makePlayer()` run-reset rule — doc-only, no sync script yet
- `interface.md` → HUD/overlay implementation, UI design decisions (`--us` scaling, z-order, touch, feedback vocabulary) and catalog of frequently used elements — doc-only
- `floors.md` → floor generation explained: genLevel pipeline order, seeding/determinism, room placement, the ≤15-tile corridor rule (jogs + skip), secret chamber, torch/enemy/chest/trader/container placement — doc-only, code is the source of truth
- `skills.md` → skill data table (names, descriptions, cooldowns, mana costs, dmg/heal params, level formulas) + skill mechanics (`python tools/sync_skills.py` regenerates the `SKPARAMS` block)
- `changelog.md` → player-facing release notes, written only on explicit user version-bump request

## Game version
- **`GAME_VERSION`** constant at the top of the `<script>` block — currently **`'0.10'`** (versioning starts at 0.5). Shown on the title screen as a dim `v0.10` line under the subtitle (`#titleVer`) and in the pause menu under the seed line (`#pauseVer`) — both filled at startup from the constant. Bump the constant on every release round. Since 0.6 every run record also stores it (`v` field) so future incompatible record formats can be detected.

## Working rules (how this repo is managed)
- **Canonical file:** `rogue.html` (git repo, branch `main`). Edit THIS copy.
- **Commit after every round of changes** with a message describing the change. `git add rogue.html` (+ new files if any). **Version bumps are the only exception**: update the version (`GAME_VERSION` + `changelog.md` entry) only when the user explicitly asks.
- **`changelog.md` is OFF-LIMITS until the user says to bump the version**: do NOT add changelog entries for individual changes, and do not touch `GAME_VERSION` — only when the user explicitly asks to up the version (then write the release entry + bump `GAME_VERSION` in the same commit, per changelog.md's header rule).
- **Every release carries exactly one asset: `rogue.html`** — the single-file game is the whole product; upload it to the GitHub release (`POST https://uploads.github.com/repos/{owner}/{repo}/releases/{id}/assets?name=rogue.html`, `Content-Type: application/octet-stream`; the `api.github.com` assets endpoint 404s with the stored OAuth token, `uploads.github.com` works) and attach nothing else.
- `.gitignore` excludes `.unsloth-packages/`, `.unsloth_attachments/`, `.idea/` — never `git add -A` blindly (pip installs land in the project dir).
- Terminal is PowerShell on Windows — use PowerShell syntax (`;` chaining; no `&&`, no broad `rm -rf` sweeps).
- No node/deno on this machine. **Verification recipe:**
  1. JS syntax: `python -c` with `esprima` (`pip install esprima`; parse the single `<script>` block).
  2. Runtime/screenshot: headless Chrome:
     `"$CHROME" --headless --disable-gpu --hide-scrollbars --window-size=1280,720 --virtual-time-budget=4000 "--screenshot=<project directory>\\shot.png" "file:///<project directory>/test.html" 2>&1 | tail -1`
     (inject a `<script>` before `</body>` in a throwaway `test.html` to drive game state; screenshot path must be a Windows absolute path; console errors via `--enable-logging=stderr`, grep for `CONSOLE`). Delete test artifacts after.

## Player level / XP system (current design)
- **XP curve:** level 1→2 costs 100; `cost(l) = cost(l-1) + (l-1)*20`. Cumulative to reach level N: L2=100, L3=220, L4=380, L5=600, L6=900, L7=1300, L8=1820, L9=2480, L10=3300, L11=4300. Implemented in `xpNeed(lv)`.
- **Enemy XP = flat per-type constant** (no floor scaling — the XP column of the base-stats table in `enemies.md` holds bare numbers): `enemyXp(type)` returns the constant; stored per-enemy as `e.xp` at spawn (`spawnEnemy`); kill rewards use `e.xp||t.xp||0` in `damageEnemy`. Gold drops are %-of-XP, so they scale down automatically.
- **Level up:** +10 max HP (run-scoped — `BASE_MAXHP=100`/`BASE_MAXMANA=50` are re-applied by `resetPlayerStats`, so level-up / power-up / gear HP never leaks into the next run), +20 HP heal, +3% damage (`player.dmgMul`), gold toast + `levelup` sfx, and **opens the power-up draft** (`openDraft`, 3 cards — drafted on level up, not from chests; see `powers.md`). XP bar above health bar; LV badge in topbar.

## Gold system (current design)
- **Currency:** `player.gold` (counter, reset to 0 in `startGame`). Displayed in the topbar (`GOLD`, `#hGold`, updated in `updateHUD`), pause card row (under XP, gold-colored `#e8c66a`), death screen line, and RUN STATS window (`runStats.gold` = total looted this run, reset in `newRunStats`).
- **Drops (in `damageEnemy` kill branch):** odds and percentages are documented in the **Gold drops** section of `enemies.md`; amount = `max(1, round(xpGain × pct))`, minimum 1 gold.
- **Pickup:** `pickups.push({kind:'gold',amt,...})` next to the corpse (mimic coin offset x+0.15/z−0.25, regular x+0.2/z+0.2). Collected within 0.75 like potions/gems: `player.gold+=amt`, `runStats.gold+=amt`, gold toast `Gold +N`, `gem` sfx, gold spark burst.
- **Rendering:** spinning coin = two flat gold boxes (darker rim 0.20×0.035, brighter face 0.13×0.05) turning via `boxAt` yaw `t*2.2`; gold glow-aura sprite tint `[1.0,0.80,0.30]` (potion=red, gem=cyan).

## Inventory / equipment system (current design)
- **8 equip slots** (`INV_SLOTS`): `helmet, armor, gloves, boots, lhand, rhand, ring, amulet`. State = `inventory` (slot → item id | null); reset in `resetInventory()` (called from `resetPlayerStats()`).
- **Item registry `ITEMS`** — catalog, bonus pools and two-handed rules in `items.md` (source of truth); code mechanics (registry shape, `mdmg` weapon-magic hit, bonus fields, `recalcEquipment` delta rules) in `items.md` → **Code mechanics**.
- **Chest loot:** opening a chest (`openChest`) grants **gold** `round((18+floor*9)*(0.7..1.3) × luckGoldMul())` + **exactly ONE drop** rolled by `rollChestDrop()`: pick one of 9 equal kinds (8 equipment slots + "skill", 1/9 each — "skill" only while undiscovered skills remain, else 8 kinds), then for item kinds roll rarity with `rollRarity(floor)` (no bias) and pick a random item of **that exact slot+rarity** (oldsword excluded); **if no item exists for that slot+rarity the whole chest is rerolled from the start** (200-iteration guard; never empty). Skill kind is **rarity-weighted** — see `skills.md` → **Mechanics** (Chest skill drops). Loot overlay `#lootOv` shows the drop card + `+N GOLD` (subtitle appends rarity or "A SKILL HAS BEEN FOUND"); button `TAKE ALL` (both item and skill drops). On take: item → **empty slot → equip immediately; occupied slot → swap prompt** (`showSwap`, overlay `#lootOv2`, "YOU ALREADY CARRY ONE", current-vs-new comparison cards, KEEP / EQUIP buttons — `showSwap` itself sets `chestOpen=paused=true` and drops pointer lock so the game is frozen behind the dialog; both buttons close it and unpause); skill → pushed into next slot + `buildSkillBar()`. `equipItem(id)` = set inventory slot + `recalcEquipment()` + re-render (defensive no-op on unknown ids).
- **Player always starts with Old Sword equipped** (`resetInventory` sets `rhand:'oldsword'`; `startGame` → `resetPlayerStats` re-equips it every run).
- **Skills are chest loot, with one starting skill:** Magic Bolt (`magicbolt`) is learned at run start in slot 1 — the full flow (duplicate odds `CHEST_DUP_SKILL_P`, skill levels + badges, loot cards) lives in `skills.md` → **Mechanics**.
- **Stats flow through equipment:** `recalcEquipment()` — weapon part + delta-based bonus application — see `items.md` → **Code mechanics**.
- **Stat icons:** inline-SVG `SI` map, icon-prefixed stat lines everywhere — see `interface.md`.
- **Full skill bar → replacement prompt, never a lost drop** (chest + wizard paths, charge-only-on-replace) — see `skills.md` → **Mechanics**.
- **UI:** pause card is 3 columns (THE DELVER | EQUIPMENT paper-doll | POWER-UPS) — see `interface.md`.

## Skills system (current design)
- **All skill data AND mechanics live in `skills.md`** (source of truth + Mechanics section): the 13-skill roster with per-tier rarities, the `SKILLS`/`SKPARAMS` registry split, `skStatNums` effect lines, skill levels/badges, the HUD skill bar (bottom 78px) and pause-menu drag-n-drop, the `skillCdMul` and `magicPower` stats, chest skill drops (`CHEST_DUP_SKILL_P`) and the full-skill-bar replacement prompt (chest + wizard paths). Quick facts: DASH (SHIFT) is permanent, 5 slots on keys 1–5, the run starts with Magic Bolt learned.

## Vision / discovery system (current design)
- **90° vision cone:** the player sees ±45° off facing via `inPlayerVision(x,z)`: a small periphery (<1.25 cells) is always visible so the minimap arrow never sits on blank space; beyond that it is cone + reach. Reach is the **`player.vision` stat** (base `BASE_VISION=5` cells), not a hardcoded constant.
- **Discovery:** the explore scan in `updatePlayer` marks cells explored only when `inPlayerVision && losToCell` — walls block discovery (no peeking around corners). The scan box is sized from `player.vision` (`ceil(vision)+1`), so gear/power-ups extend discovery range.
- **Vision sources:** Hawkeye power-up (+1.5), Farsight power-up (+2.5), Eagle Eye Band (uncommon ring, +1), Amulet of Farsight (magic amulet, +1.5). Equipment deltas flow through `eqTot.vis` in `recalcEquipment` (floored at 4 cells); `resetPlayerStats()` restores base; pause card has a VISION row.
- **Minimap:** a translucent warm **view-cone wedge** (±45°, radius `player.vision`) is drawn under markers, and **enemy dots render only when the enemy is inside the vision cone AND has clear LOS** (`inPlayerVision(e.x,e.z) && losToCell`) — enemies outside the cone or behind a wall never show.
- **Visual fog:** render-only distance fog tied to the same stat — `uFogStart = player.vision`, `uFogEnd = player.vision + 5` cells, `smoothstep` ramp into the near-black fog colour (matches the clear colour) in the world, sprite and particle shaders. Inside the vision stat everything is clear; beyond it the world fades out. `uFogDen` stays as a per-pass multiplier (1 for world/enemies/sprites/particles, 0 for the first-person sword pass). Purely visual — cone/LOS gating above is unchanged.
- Tests: `test_vision.py` (cone geometry + no-peek invariants), `test_vision_stat.py` (stat, power-ups, gear), `test_minimap_vision.py` (cone wedge + enemy gating), `run_test.py` (loot/draft flows).

## Enemy roster
**See `enemies.md`** — source of truth for base stats (`ETYPES`), flat XP rewards, gold drops, enemy levels (type minFloor), spawn mix, ambush/nest spawns and the home-leash AI tuning; `python tools/sync_enemies.py` pushes stat/XP edits into `rogue.html`.

## Other systems (frequently referenced)
- **Evasion stat:** `player.evasion` — full mechanic, sources, UI and test in `stats.md` (Defensive stats).
- **Damage types (`772e73c`):** physical / magical / chaos — player-side rules (armor/block physical-only, chaos raw, thorns physical-only, magical always hits, magical never splashes, DoT rules) in `stats.md` → **Damage types**; per-enemy damage parts (`dmg`/`dmg2`/`dmg3`, wraith/shaman/demon/hell-fiend/mimic mixes, assassin poison) in `enemies.md` → **Damage types** / **Poison**.
- **Power-ups:** pool (35 items), rarities, effects, the one-copy rule and the draft flow (level-up drafts via `gainXp` → `openDraft`, 3 cards, `#chestOv`) all live in `powers.md` (source of truth).
- **Pause menu:** tabbed shell (`#pauseOv` — CHARACTER / BESTIARY / RUN STATS / SETTINGS), bestiary discovery rules (mimic/golem cards) and player-card column scrolling — see `interface.md`.
- **Score REMOVED:** no score variable, topbar item, enemy score fields, kill toast value, descend/death bonuses. **Crystals restore mana instead:** gem pickup gives +20 mana (was +50 score); RUN STATS tip reads "ancient gems (+20 mana each)".
- **Pickup gating:** a potion is consumed only when `player.hp < player.maxhp` and a gem only when `player.mana < player.maxmana` — otherwise the `continue` in the pickup loop leaves it on the ground (no sfx/spark/stat increment); walking back after taking damage / casting a skill still collects it. Gold is always collected (no cap).
- **Mana:** `player.mana/maxmana` (start 50/50), passive regen `MANA_REGEN`=0.1/s in the main update. Blue bar `#mpwrap/#mpbar/#mptext` sits directly above the HP bar (xp bar moved to bottom:62px, skill bar to 78px). Skills have an `mp` cost (per-skill values in `skills.md`) — with 0.1/s regen the pool is mostly sustained by crystals (+20 mana); `useSkill` refuses + toasts when mana is short and deducts on successful cast (failed casts like chain w/o target are free). Skill cells show cost top-left (`.skm`, red + dimmed glyph when unaffordable, `.nomana`). MANA row in pause card.
- **Player stats object:** full catalog (keys, baselines, mechanics, sources, icon registry) in `stats.md`; the run-reset rule (**add new stats to `makePlayer()` only, never to a reset list**; never hold a reference to the `player` object — restart replaces it) is documented there too.
- **Geometry invariants (nothing may be inside rock):** `free(x,z,r)` is a circle-vs-cell test and `moveEnt` slides axis-by-axis, so **an entity standing in a solid cell can never move again** (every candidate fails) — hence the three guards: (a) `nudgeFree(e,r,step)` breaks d≈0 standoffs by stepping out in the first of 8 directions that is actually free (the old raw `+=0.05` teleports could bury the player/enemy); (b) `inRock(e)` rescue in `updatePlayer`/`updateEnemies` snaps anything found in a solid cell to `nearestOpenCell` (player, enemy); (c) `computeField()` seeds its BFS from `nearestOpenCell` when the player's cell is solid instead of returning an all `-1` field (which made every enemy beeline into walls). Spawn placement clears each enemy's own half-width (see `floors.md`). Note: movement keeps a **fixed r=0.3** for everyone so wide bodies can still use 1-tile corridors — a golem (w=1.5) therefore still *visually* overlaps walls in tight corridors; `contactR(e)` handles player contact distance separately.
- **Deterministic seeds:** `mulberry32(floorSeed(fl))`; `?seed=12345` URL param pins the run; seed shown in pause menu (`updateSeedLine`), click to copy.
- **Rendering:** raw WebGL2, lambert shader + up to 8 point lights + vision-scaled smoothstep fog; procedural sprite textures (`texGoblin` etc.); WebAudio sfx (`sfx()`); fight feedback = hitstop, screenshake, blood/death particle bursts, damage numbers, crosshair hit flash, kill/levelup toasts.

## User preferences / history decisions
- Accent on **nice fight feedback**; layout made **more vertical** early on; mouse look required (was broken once).
- XP requirement must NOT depend on floor number (user explicitly rejected floor-linked `floorXpNeed`).
- Walls are 2-sided quads; single-file constraint (`rogue.html` only).
- User communicates via short imperative commands, expects tables of numbers when asking about balance ("show me how many xp...").
