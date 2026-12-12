# ROGUE — project info

Single-file WebGL2 first-person roguelike. **Everything lives in `rogue.html`** (no assets, no build step, ~130 KB, one inline `<script>`).

## Working rules (how this repo is managed)
- **Canonical file:** `F:\unsloth projects\rogue\rogue.html` (git repo, branch `main`). Edit THIS copy — the chat sandbox (`C:\Users\Stanislav\.unsloth\studio\sandbox\__LOCALID_6WHeWRz\rogue.html`) holds an old duplicate; ignore it. `C:\Users\Stanislav\Downloads\rogue.html` is a stale pre-XP version.
- **Commit after every round of changes** with a message describing the change. `git add rogue.html` (+ new files if any).
- `.gitignore` excludes `.unsloth-packages/`, `.unsloth_attachments/`, `.idea/` — never `git add -A` blindly (pip installs land in the project dir).
- Terminal is git-bash; safety filter allows only plain `rm <file>` with no chaining/globs — run deletes as separate bare commands.
- No node/deno on this machine. **Verification recipe:**
  1. JS syntax: `python -c` with `esprima` (`pip install esprima`; parse the single `<script>` block).
  2. Runtime/screenshot: headless Chrome at `/c/Program Files/Google/Chrome/Application/chrome.exe`:
     `"$CHROME" --headless --disable-gpu --hide-scrollbars --window-size=1280,720 --virtual-time-budget=4000 "--screenshot=F:\\unsloth projects\\rogue\\shot.png" "file:///F:/unsloth projects/rogue/test.html" 2>&1 | tail -1`
     (inject a `<script>` before `</body>` in a throwaway `test.html` to drive game state; screenshot path must be a Windows absolute path; console errors via `--enable-logging=stderr`, grep for `CONSOLE`). Delete test artifacts after.

## Player level / XP system (current design)
- **XP curve (fixed, floor-independent):** level 1→2 costs 100; `cost(l) = cost(l-1) + (l-1)*20`. Cumulative to reach level N: L2=100, L3=220, L4=380, L5=600, L6=900, L7=1300, L8=1820, L9=2480, L10=3300, L11=4300. Implemented in `xpNeed(lv)`.
- **Enemy XP = per-type formula scaled by floor** (user-specified, replaced an earlier "floor XP plan" system that guaranteed lvl 10 by floor 10 — do NOT reintroduce it):
  - Goblin (internal key `grunt`): `19 + floor`
  - Imp: `24 + floor`
  - Brute: `50 + floor*2`  ← user wrote "grunt" for this; mapped to Brute (the only type without a formula). Assumption flagged, user accepted.
  - Wraith: `40 + floor*2`
  - Golem: `100 + floor*4`
  - Mimic: `125 + floor*5`
  - Implemented in `enemyXp(type)` using global `floorNum`; stored per-enemy as `e.xp` at spawn (`spawnEnemy`); kill rewards use `e.xp||t.xp||0` in `damageEnemy`.
- **Level up:** +10 max HP, +20 HP heal, +3% damage (`player.dmgMul`), gold toast + `levelup` sfx, and **opens the power-up draft** (`openDraft`, 3 cards — power-ups are chosen on level up, not from chests). XP bar above health bar; LV badge in topbar.
- With these formulas: ~level 10 around floor 8–9, level 12 by floor 10 (regular kills only; mimics/secret golems add bonus).

## Gold system (current design)
- **Currency:** `player.gold` (counter, reset to 0 in `startGame`). Displayed in the topbar (`GOLD`, `#hGold`, updated in `updateHUD`), pause card row (under XP, gold-colored `#e8c66a`), death screen line, and RUN STATS window (`runStats.gold` = total looted this run, reset in `newRunStats`).
- **Drops (in `damageEnemy` kill branch):** based on the enemy's xp reward `e.xp`:
  - **Mimic:** ALWAYS drops a gold-coin pickup worth **60–80%** of its xp reward.
  - **All other enemies:** **50% chance** to drop **10–20%** of their xp reward.
  - Amount = `max(1, round(xpGain × (lo+rng()×(hi−lo))))`; minimum 1 gold.
- **Pickup:** `pickups.push({kind:'gold',amt,...})` next to the corpse (mimic coin offset x+0.15/z−0.25, regular x+0.2/z+0.2). Collected within 0.75 like potions/gems: `player.gold+=amt`, `runStats.gold+=amt`, gold toast `Gold +N`, `gem` sfx, gold spark burst.
- **Rendering:** spinning coin = two flat gold boxes (darker rim 0.20×0.035, brighter face 0.13×0.05) turning via `boxAt` yaw `t*2.2`; gold glow-aura sprite tint `[1.0,0.80,0.30]` (potion=red, gem=cyan).
- Gold currently has **no spending mechanic** (pure counter) — do NOT add shops/items until asked.

## Inventory / equipment system (current design)
- **8 equip slots** (`INV_SLOTS`): `helmet, armor, gloves, boots, lhand, rhand, ring, amulet`. State = `inventory` (slot → item id | null); reset in `resetInventory()` (called from `resetPlayerStats()`).
- **Item registry `ITEMS`**: `{name, slot, dmg:[min,max], atkSpd, rarity, ...bonus stats}`. Weapon fields: `dmg`+`atkSpd`. Non-weapon bonus fields: `hp/dr/crit/ls/spd/aspd/dmgPct/thorns/invuln` (additive ratios), `kb`/`dashCd` (multipliers), `shockOnHit` (hit flag). **26 items total** — Old Sword (rhand, 22–30, 1.5, common) + 25 catalog items (3 per slot, 5 rhand), see commit `c4d4230`. Items without dedicated sprites show a placeholder diamond via `itemIcon`.
- **Chest loot:** opening a chest (`openChest`) grants **gold** `round((18+floor*9)*(0.7..1.3))` + **exactly ONE drop** rolled by `rollChestDrop()`: pick one of 9 equal kinds (8 equipment slots + "skill", 1/9 each — "skill" only while undiscovered skills remain, else 8 kinds), then for item kinds roll rarity with `rollRarity(floor)` (no bias) and pick a random item of **that exact slot+rarity** (oldsword excluded); **if no item exists for that slot+rarity the whole chest is rerolled from the start** (200-iteration guard; never empty). Skill kind returns a random undiscovered skill (skills are rarity-free). Loot overlay `#lootOv` shows the drop card + `+N GOLD` (subtitle appends rarity or "A SKILL HAS BEEN FOUND"); button `TAKE THE GOLD` (item) / `TAKE THE LOOT` (skill). On take: item → **empty slot → equip immediately; occupied slot → swap prompt** (`showSwap`, overlay `#lootOv2`, "YOU ALREADY CARRY ONE", current-vs-new comparison cards, KEEP / EQUIP buttons — `showSwap` itself sets `chestOpen=paused=true` and drops pointer lock so the game is frozen behind the dialog; both buttons close it and unpause); skill → pushed into next slot + `buildSkillBar()`. `equipItem(id)` = set inventory slot + `recalcEquipment()` + re-render (defensive no-op on unknown ids).
- **Player always starts with Old Sword equipped** (`resetInventory` sets `rhand:'oldsword'`; `startGame` → `resetPlayerStats` re-equips it every run).
- **Skills are chest loot, not starting gear:** `player.skillOrder` starts **empty** (only DASH on SHIFT is always available) — reset in both the `player` literal and `resetPlayerStats()`, so learned skills persist for the whole run. Skills enter via the `skill` side of the `rollChestDrop()` kind roll (1/9): the pool mixes **learned and undiscovered** skills (undiscovered picked uniformly, so while some remain it's ~50/50 learn-new vs level-up); a known pick returns `{type:'skillup'}` instead of `'skill'`. New-skill card shows `NEW SKILL · SLOT n`, level-up card shows `SKILL → LV n · LEVEL UP · +20% EFFECT` with the next level's multiplier; either way button becomes `TAKE THE LOOT`. **Skill levels** live in `player.skillLv{}` (1 on learn, +1 per level-up drop, reset with the run); `skLvl(id)` = `skillLv[id]||1` multiplies every skill's effect: firanova/frostnova/chain damage `×skLvl`, whirlwind strike `×skLvl`, mend heal 25%×`skLvl` of max HP (uncapped, can overheal). Badges: HUD cell bottom-left `LV n` (gold, `.skl.maxlv` at LV 5), pause chip gold `LV n` corner badge + tooltip name `SKILL · LV n`, cell hover title. After all 5 are learned the skill kind keeps rolling — every skill drop is a level-up. HUD skill bar hides undiscovered slots (`.skl.empty{display:none}`); pause SKILLS block shows "NO SKILLS YET — TREASURE CHESTS HIDE THEM" until the first find; `useSkill` on an empty slot is a no-op. Skills: firanova/frostnova/mend/whirl/chain.
- **Stats flow through equipment:** `recalcEquipment()` (a) weapon part: sets `player.baseDmg` (weapon dmg min), `player.dmgAdd` (dmg max−min), `player.baseAtkSpd` (weapon atkSpd); (b) **bonus part:** sums all equipped items' bonus fields into `n` and applies them **delta-based** against `eqTot` (previous applied totals), so power-up stat changes and gear swaps coexist without clobbering: `hp`→maxhp (heals the gained amount on equip, clamps on remove), `dr/crit/ls/spd/dmgPct/thorns/invuln` additive to `dr/critBonus/lifesteal/speedMul/dmgMul/thorns/invulnBonus`, `aspd`→`atkSpdMul *= (1+o)/(1+n)` (same convention as Bladed Haste), `kb/dashCd`→`kbMul/dashCdMul` multiplied, `shockOnHit` = item OR `owned.storm` power-up. `hard=true` mode (called from `resetPlayerStats`, where other fields were just reset to baseline) only undoes the maxhp contribution, since maxhp persists across resets. Damage rolls use `baseDmg + floor(rng()*(dmgAdd+1))`; attack cd = `(1/baseAtkSpd)*atkSpdMul`. Hover tooltips (`itemTipHTML`) list all stat lines via `itemStatLines`.
- **UI:** pause card is 3 columns: THE DELVER (stats) | **EQUIPMENT** (middle) | POWER-UPS. Equipment is a **paper-doll card**: `renderEquipmentDoll()` renders an SVG person outline (`EQ_FIG`, `.eqdoll`, aspect 1:1.5) with 8 absolutely-positioned slot chips (`EQ_POS` maps slot → [left%, top%]: helmet on head, amulet chest, armor torso, lhand/rhand at hands, gloves/ring forearms, boots feet). Item names colored by `rarCol(rarity)`, empty slots dim `EMPTY`.

## Skills system (current design)
- **6 skills total:** DASH is permanent with a fixed unchangeable key **SHIFT** (existing `tryDash`); 5 slots bound to keyboard **1–5** (`Digit1–5` + `Numpad1–5` → `useSkill(slot)`) and **direct tap on the HUD icons** on touch devices (`body.touch .skl{pointer-events:auto}`, touchstart → `useSkill`/`tryDash`; the old `#tDash` round button still works).
- **Registry `SKILLS`** (id → {name, glyph, col, cd, desc, cast()}); data-driven — add new skills there and extend `player.skillOrder`. Player owns all 5 from the start:
  | slot default | id | name | cd | effect |
  |---|---|---|---|---|
  | 1 | firanova | Fire Nova | 9s | AoE r3.6 around player, (26+lv×2)×dmgMul falloff to 65%, applies burn 3s |
  | 2 | frostnova | Frost Nova | 12s | AoE r4.4, (14+lv)×dmgMul, slowT 4s |
  | 3 | mend | Mend | 18s | heal 25% max HP (+green heal number) |
  | 4 | whirl | Whirlwind | 8s | 360° r2.6 strike, 1.8× melee dmg |
  | 5 | chain | Chain Lightning | 11s | nearest enemy ≤10, arcs to ≤4 targets, (20+lv×2)×dmgMul ×0.75/jump; returns false (no CD burn) with no target |
- **State:** `player.skillOrder` = array of 5 ids (slot i → id), `player.skillCd` = {id: seconds}; both reset in `resetPlayerStats()`. CDs tick in `updatePlayer`. Cooldowns are keyed by skill id, so they follow a skill when slots are swapped.
- **Health/XP bar width:** `#hpwrap`/`#xpwrap` width = `calc(clamp(260px,32vw,620px)/var(--us))` — the `/var(--us)` cancels the UI scale, so the rendered on-screen width is exactly `clamp(260px, 32vw, 620px)`; the 260px floor keeps it readable on vertical/narrow screens (67% of a 390px-wide phone).
- **HUD:** `#skillbar` centered above the health/dash bars (bottom 76px): locked dash cell (» SHIFT, synced to dash cd) + 5 slot cells with glyph, slot number, dark cooldown fill (top-down) and `ready` glow; refreshed each frame in `updateHUD` → `updateSkillbar()`.
- **Pause menu:** `renderPlayerCard()` appends a full-width SKILLS block **below the stats/power-up columns**: locked DASH·SHIFT chip + 5 chips `[1..5] glyph name`. **Drag-n-drop** (pointer events — works with mouse AND touch) swaps a skill between slots: pointerdown on chip → ghost clone follows pointer, `elementFromPoint` highlights target (`drophl`), pointerup swaps `skillOrder` entries, re-renders card + HUD bar, `pickup` sfx. Interactions inside `.skwrap` stopPropagation so they don't bubble to `pauseOv` (which would resume the game). DnD code: `initSkillDnD/skDragStart/skDragMove/skDragEnd`.
- Title-screen controls list gained a `1–5 — skills` row.

## Vision / discovery system (current design)
- **90° vision cone:** the player sees ±45° off facing via `inPlayerVision(x,z)`: a small periphery (<1.25 cells) is always visible so the minimap arrow never sits on blank space; beyond that it is cone + reach. Reach is the **`player.vision` stat** (base `BASE_VISION=5` cells), not a hardcoded constant.
- **Discovery:** the explore scan in `updatePlayer` marks cells explored only when `inPlayerVision && losToCell` — walls block discovery (no peeking around corners). The scan box is sized from `player.vision` (`ceil(vision)+1`), so gear/power-ups extend discovery range.
- **Vision sources:** Hawkeye power-up (+1.5), Farsight power-up (+2.5), Eagle Eye Band (uncommon ring, +1), Amulet of Farsight (magic amulet, +1.5). Equipment deltas flow through `eqTot.vis` in `recalcEquipment` (floored at 4 cells); `resetPlayerStats()` restores base; pause card has a VISION row.
- **Minimap:** a translucent warm **view-cone wedge** (±45°, radius `player.vision`) is drawn under markers, and **enemy dots render only when the enemy is inside the vision cone AND has clear LOS** (`inPlayerVision(e.x,e.z) && losToCell`) — enemies outside the cone or behind a wall never show.
- **Visual fog:** render-only distance fog tied to the same stat — `uFogStart = player.vision`, `uFogEnd = player.vision + 5` cells, `smoothstep` ramp into the near-black fog colour (matches the clear colour) in the world, sprite and particle shaders. Inside the vision stat everything is clear; beyond it the world fades out. `uFogDen` stays as a per-pass multiplier (1 for world/enemies/sprites/particles, 0 for the first-person sword pass). Purely visual — cone/LOS gating above is unchanged.
- Tests: `test_vision.py` (cone geometry + no-peek invariants), `test_vision_stat.py` (stat, power-ups, gear), `test_minimap_vision.py` (cone wedge + enemy gating), `run_test.py` (loot/draft flows).

## Enemy roster (`ETYPES`, keyed)
| key | display | hp | dmg | speed | minFloor | notes |
|---|---|---|---|---|---|---|
| grunt | Goblin | 60 | 15 | 1.7 | 1 | fodder |
| imp | Imp | 38 | 10 | 2.7 | 4 | fast, fragile |
| brute | Brute | 140 | 30 | 1.1 | 3 | heavy hitter |
| wraith | Wraith | 100 | 19 | 2.35 | 4 | ranged bolts |
| golem | Golem | 280 | 46 | 0.85 | 6 | knockback-proof, drops loot |
| mimic | Mimic | 200 | 50 | 2.45 | 1 | ambushes from chests |

- Floor enemy count: `min(4 + floor*2, 18)`. Mix weights per floor: grunt 10; imp 5 (f≥4); brute 5 (f≥3); wraith 6 (f≥4); golem `3+min(f-6,5)` (f≥6).
- Floor scaling: HP ×(1+0.07(f−1)), DMG ×(1+0.05(f−1)).
- Bonus spawns: chest mimics (`revealMimic`, no ambush bonus — same floor scaling as normal spawns), secret-chamber golem nests (30% of chambers roll chest / portal / golem nest).

## Other systems (frequently referenced)
- **Power-ups:** `POWERUPS` array (24 items) — **source of truth is `powers.md`**, run `python sync_powers.py` after editing it (regenerates the array; id-set mismatch aborts). Rarities: `RARITIES` (common→legendary, floor-scaled weights, `rollRarity`). **Drafted on LEVEL UP** (`gainXp` → `openDraft`, 3 cards, overlay `#chestOv` re-used; subtitle `LEVEL N — CHOOSE YOUR POWER-UP`) — chests no longer draft power-ups. Owned counts in `owned{}`. `puIcon(id)` draws 64px pixel-art icons; `dico()` inlines stat icons `{dmg}` etc.
- **Pause menu:** card with player stats + power-ups (`renderPlayerCard()` → `#pcWrap`) ALWAYS rendered under the option buttons (FPS / ENEMY STATS / RUN STATS; the latter two + close use `openStatsWin/closeStatsWin` + `#statsWin`). **Bestiary (`showEnemyStats`) discovery rule:** Mimic card hidden until a mimic is revealed on the current floor (`mimicSeenFloor`, set in `revealMimic`); Golem card hidden below its natural `minFloor` (6) until the floor's secret-room golem nest is found (`golemNestSeenFloor`, set in `openSecretDoor` when `door.reward==='golem'`; secret doors tagged `reward:'chest'|'portal'|'golem'` at generation in `genLevel`). From floor 6 golems always show — natural spawns exist. Both flags reset per floor in `genLevel`. Pause entry points: Esc handler and touch `tPause` — both call `renderPlayerCard()`. Left-side HUD power-up list was REMOVED (user request); bottom-left `#blCorner` keeps only the stats line (`updateStats`): DMG (green final range + base in parens), DMG MULT, CRIT, SPD, ATK SPD (green APS + base in parens), ATK SPD MULT. Base attacks/sec = 1.5 via global `BASE_ATK_CD` (1/1.5 s interval); cooldown = `BASE_ATK_CD * atkSpdMul`.
- **Score REMOVED:** no score variable, topbar item, enemy score fields, kill toast value, descend/death bonuses. **Crystals restore mana instead:** gem pickup gives +20 mana (was +50 score); RUN STATS tip reads "ancient gems (+20 mana each)".
- **Mana:** `player.mana/maxmana` (start 50/50), passive regen `MANA_REGEN`=0.1/s in the main update. Blue bar `#mpwrap/#mpbar/#mptext` sits directly above the HP bar (xp bar moved to bottom:62px, skill bar to 78px). Skills have an `mp` cost (whirl 20, firanova 25, frostnova/chain 30, mend 35) — with 0.1/s regen the pool is mostly sustained by crystals (+20 mana); `useSkill` refuses + toasts when mana is short and deducts on successful cast (failed casts like chain w/o target are free). Skill cells show cost top-left (`.skm`, red + dimmed glyph when unaffordable, `.nomana`). MANA row in pause card.
- **Player stats object:** `player` = {level, xp, maxhp, hp, baseDmg (22, +8 per-hit roll), dmgMul, speedMul, atkSpdMul, critBonus, lifesteal, dr, thorns, invulnBonus, kbMul, dashCdMul, slowOnHit, shockOnHit, burnOnHit, omni, berserk, killStack, revive, reviveUsed, ...}; reset in `resetPlayerStats()`. Damage displays as green final range + base in parens (`renderPlayerCard` + `updateStats`), with a separate DMG MULT row. Base DMG 22–30, base SPD 3.0, base crit 10%, **base crit dmg 150%** (`player.critDmg`, used in melee hit as `dmg*=player.critDmg` on crit; shown as CRIT ×N% in `updateStats` and a CRIT DMG row in `renderPlayerCard`; no item/power-up modifies it yet), dash CD 4.0s.
- **Deterministic seeds:** `mulberry32(floorSeed(fl))`; `?seed=12345` URL param pins the run; seed shown in pause menu (`updateSeedLine`), click to copy.
- **Rendering:** raw WebGL2, lambert shader + up to 8 point lights + vision-scaled smoothstep fog; procedural sprite textures (`texGoblin` etc.); WebAudio sfx (`sfx()`); fight feedback = hitstop, screenshake, blood/death particle bursts, damage numbers, crosshair hit flash, kill/levelup toasts.

## User preferences / history decisions
- Accent on **nice fight feedback**; layout made **more vertical** early on; mouse look required (was broken once).
- XP requirement must NOT depend on floor number (user explicitly rejected floor-linked `floorXpNeed`).
- Walls are 2-sided quads; single-file constraint (`rogue.html` only).
- User communicates via short imperative commands, expects tables of numbers when asking about balance ("show me how many xp...").

## Commit history (newest first)
- minimap 20% bigger: `fitMap` css size = 1.2 × clamp(min(viewport dim)×0.23, 130, 260) — cap 312px, floor 156px; cell size `S` is derived from the canvas so cone wedge / dots / tests adapt automatically
- vision rework: 90° cone (±45°) replaces 360° discovery; reach = `player.vision` stat (base 6.5) raised by Hawkeye/Farsight power-ups + Eagle Eye Band/Amulet of Farsight; minimap draws the cone wedge and hides enemies outside the cone or behind walls; test suites added
- `497490c` bestiary discovery: Mimic hidden until revealed this floor; below-minFloor Golem hidden until secret-room nest found (`door.reward` tag); flags reset per floor in `genLevel`
- `062b062` run-stats/enemy-stats window now opens as a centered modal overlay (dim backdrop, z-index above pause menu; click backdrop or BACK to close) instead of in-flow below the player card
- skills removed from starting loadout (only dash remains) and re-homed to chest loot: `openChest` grants one random undiscovered skill as a loot card; skill bar hides empty slots; verified headless (empty start, 5-chest drain, no dupes, exhausted fallback, cast + no-op guards)
- chest drops reworked to **one drop per chest** via `rollChestDrop()`: kind = 1/9 each (helmet/armor/lhand/rhand/gloves/boots/ring/amulet/skill) → rarity via `rollRarity(floor)` (bias removed) → random item of that exact slot+rarity; empty slot+rarity combo rerolls the chest (200-guard, never empty). Skill kind: ~50/50 learned-vs-undiscovered pool; known pick = level-up drop
- **skill levels:** `player.skillLv{}` + `skLvl(id)`; duplicate skill from chest levels it up (+20% effect per level, applied in all 5 casts: nova/chain/whirl damage ×lv, mend 25%×lv heal); `LV n` badges on HUD cells, pause chips and tooltips; loot card shows `SKILL → LV n` and `EFFECT ×lv`; verified headless (mend heal 25→75 at LV 3, skillup flow, HUD/pause badges, 0 errors)
- equipment stats now actually apply: `recalcEquipment()` rewritten as delta-based aggregator over all 8 slots (was weapon-only); fixes "items give no stats when equipped"; verified via headless test (equip/swap/unequip, power-up coexistence, hard reset)
- `39ef021` gold system: enemies have 50% chance to drop 10–20% of their xp reward as coin pickups; mimics ALWAYS drop 60–80%; topbar/pause-card/death-screen/RUN-STATS display, spinning 3D coin pickup
- `538c837` skill glyphs bigger at a shared ~60%-of-slot proportion: pause tiles 34->38px/64px slot (+12%), HUD skillbar 19->24px/40px cell (+26%)
- `13fe285` pause-menu skill tiles: skill glyph 24px->34px (+6px top nudge to clear the key badge, stronger glow)
- `c189c6f` pause-menu skill tiles: hover highlight in skill color (per-chip `--sc` CSS var) — border glow, lighter bg, 2px lift (.12s transitions); locked dash glows cyan, no lift
- item catalog: 25 new items added to `ITEMS` (3 per slot, rhand has 5 incl. Old Sword) — NOT given to player yet (`resetInventory` unchanged). Stat schema: `dmg`/`atkSpd` weapons; additive `hp/dr/crit/ls/spd/aspd/dmgPct/thorns/invuln`; multipliers `kb`/`dashCd`; hit flag `shockOnHit`. `recalcEquipment()` still only reads weapon dmg/atkSpd — applying armor bonuses is a TODO
- tooltip stacking fix: hovered slot gets `z-index:30` (transform creates a stacking context, so the tooltip was painted under later-DOM sibling slots, e.g. amulet over the rhand tooltip); native `title` attrs removed from slots
- equipment icons: square slots (52px, aspect 1:1) show pixel-art item icons via `itemIcon(id)` (64px canvas, `ITEM_ICON` cache) instead of names; **every one of the 26 items has dedicated art** in the `ITEM_ART` map (per-id draw fn using helpers `R`/`P`/`C_`, e.g. curved purple gloomfang, radiant dawnbreaker, spiked kite shield, chainmail ring pattern, wyrm scales, ring stroke-arcs, lightning talisman); unknown ids fall back to the diamond placeholder. Hover shows custom tooltip `itemTipHTML(it)` (`.eqtip`): rarity-colored name, rarity, DMG range, ATK SPD
- `1166a14` pause-menu skill tiles: custom CSS hover tooltip (.sktip) above chip — colored name, description, SLOT/KEY + CD meta; dash tip notes SHIFT is locked; native title attrs removed
- `79b149c` pause-menu SKILLS chips are square 64px tiles (key badge top-left, glyph centered, name hidden — title tooltip shows name+desc); row is nowrap so all 6 fit on one line
- `dab1a84` equipment paper-doll: EQUIPMENT card between stats and power-ups columns; SVG person outline + slots at body positions
- (pending) inventory system: 8 equip slots + ITEMS registry; Old Sword (rhand, 22–30, 1.5 aps, common) always equipped at start; baseDmg/dmgAdd/baseAtkSpd derived from gear
- `cd97190` health+xp bar width scales with viewport: `clamp(260px,32vw,620px)` rendered px (`/var(--us)` cancels UI scale); 260px min for vertical screens
- `efcc76d` old dash CD bar removed (#dashwrap/#dashbar CSS+HTML+updateHUD line); dash CD shown only in skillbar SHIFT cell; skillbar bottom 76px→66px
- `d09d92c` skills system: dash permanent on SHIFT + 5 slots on keys 1–5/tap; HUD skill bar above health bar (cooldown overlays); pause SKILLS block below stats with drag-n-drop slot swap; title controls row
- `9a63d6a` base atk spd 1.5 attacks/sec (BASE_ATK_CD=1/1.5 replaces hardcoded 0.36 interval; card+HUD show 1.50 base)
- `cb5c67a` ATK SPD row: green attacks-per-second (base 2.78 in parens) + separate ATK SPD MULT row, card+HUD
- `6bd2ab9` base SPD 3.3->3.0, dash CD 1.1s->4.0s (movement, dash, dashbar, card+HUD displays)
- `635433c` DMG MULT back as its own row on card+HUD (below the green `DMG final (base)` row)
- `1c97a96` DMG row on card+HUD: green post-multiplier range, base range in parens (e.g. 63-77 (35-43))
- `10675ec` damage split into `player.baseDmg` × `player.dmgMul`; pause card shows BASE DMG + DMG MULT rows; HUD line shows `DMG 22–30 ×mult`
- `4eba4f6` player card always under pause buttons; drop PLAYER button/window
- `f17be9c` pause PLAYER card + remove left-side power-up list (+ .gitignore)
- `0c0f55c` XP formulas per type scaling with floor; drop floor-XP plan
- `f553fca` initial: game with XP levels, fixed curve, floor-XP plan (superseded)
