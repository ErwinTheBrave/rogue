# ROGUE — Interface (implementation, design decisions, frequently used elements)

All UI is DOM/CSS layered over the WebGL2 canvas — no framework, no external assets, no images for UI chrome (icons are inline SVG/canvas-drawn; the PNGs in `assets/` are documentation-only, see `info.md`). Everything lives in the single `<style>` block + `<body>` markup of `rogue.html`.

## Design decisions
- **Two render layers, fixed z-order:** `#gl` canvas (world) → `#dmgLayer` damage floats (z 6) → `#hud` (z 5, `pointer-events:none`) → overlays `.overlay` (z 10, `#lootOv2` z 11 so the swap prompt stacks above the shop/loot) → `#skGhost` drag ghost (z 60). Touch buttons `#touchUI`/`.tbtn` sit at z 6.
- **One UI scale variable `--us`:** `fitUI()` sets `--us = clamp(0.72, 1.6, min(innerWidth,innerHeight)/800)` on `:root` and re-runs on `resize`. Every size in CSS is either `calc(Npx*var(--us))` (fonts, padding, cells) or `transform:scale(var(--us))` (topbar, crosshair, toasts, chest prompt). **Bar widths cancel the scale**: `width:calc(clamp(260px,32vw,620px)/var(--us))` with `transform-origin` at the anchored corner, so the on-screen width is exactly `clamp(260px,32vw,620px)` on any device (260px floor keeps it readable on narrow phones — 67% of a 390px screen).
- **Minimap sizing is separate** (`fitMap()`): 20%-upscaled `min(260, max(130, minDim*0.23))` CSS px × `OPTS.mapSize` × devicePixelRatio (capped 2), `image-rendering:pixelated`.
- **Touch:** `body.touch` (set at startup on touch devices) reveals `#touchUI` (virtual joystick + ATK/DASH/E/PAUSE round buttons), shifts the map down, and makes skill cells tappable (`body.touch .skl{pointer-events:auto}`). First visit on touch defaults difficulty to EASY (`hadSavedOpts` guard).
- **Overlays pause the game:** opening any overlay drops pointer lock and freezes the sim (`chestOpen`/`paused` flags); closing re-pauses when a shop is still open (`tradeOpen` → re-pause). `showSwap`/`showSkillSwap` set `chestOpen=paused=true` themselves so the game stays frozen behind comparison dialogs.
- **Pause menu is a tabbed shell:** one `#pauseOv` with sticky header (PAUSED / seed line / version / tabs) and swappable panels — CHARACTER (`#pcWrap` player card), BESTIARY + RUN STATS (`#swPanel` window, `openStatsWin/closeStatsWin`), SETTINGS (`#settingsPanel`, persisted `OPTS` in `localStorage.rogueOpts`). `#pauseOv` is `justify-content:flex-start; overflow-y:auto`.
- **Player card columns scroll to the equipment card's height:** THE DELVER `.pc-rows` and POWER-UPS `.pw-rows` wrappers get an inline `max-height` from `fitPcScroll()` (measures `.eqcol.offsetHeight` minus chrome) — lists scroll only when taller than the middle EQUIPMENT column; skipped when `#pcWrap` is hidden.
- **Feedback vocabulary:** damage floats (`.dmgnum` + variants, `floatUp` keyframe, projected 3D→screen in `#dmgLayer`), toasts (`#toasts`, top-left under the topbar, color classes), low-HP red vignette (`#vig.low` pulse), crosshair hit flash (`#xh.hit` scale+gold), screen fade (`#fade`), hitstop/screenshake (render side).
- **Icons are code-drawn:** stat icons = inline SVG map `SI` keyed by stat (used via `dico({tok})` in power-up descriptions and prefixed on every stat line — pause rows, loot/swap/trader cards, paper-doll tip); power-up icons = `puIcon(id)` 64px pixel art; bestiary portraits = `enemyIcon` 128px. CSS sizing classes: `.card .pd .si, .lootcard .pd .si, .pc-row .si, .eqt-row .si, .bc-row .si`.
- **Rarity coloring** everywhere via `rarCol(rarity)` (common→legendary palette, also `RAR_COL`).
- **Error surface:** `window.onerror` appends to `#err` (hidden div); `#fpsEl` opt-in FPS counter.

## Frequently used elements
### HUD (`#hud`, pointer-events none)
| Element | Role |
|---|---|
| `#topbar` | pill: FLOOR / LV / KILLS / GOLD / TIME (`#hFloor` `#hLevel` `#hKills` `#hGold` `#hTime`), gold `<b>` values |
| `#skillbar` | above the bars (bottom 78px): locked dash cell + 5 slots; details in `skills.md` → Mechanics |
| `#hpwrap/#hpbar/#hptext` | HP bar (bottom 22px, red gradient); `#mpwrap` (50px, blue) and `#xpwrap` (62px, purple) stacked above it |
| `#blCorner` → `#stats` (`#stLine1`/`#stLine2`) | bottom-left stats lines (`updateStats`): always-visible DMG (green phys range + purple magic range when the weapon has magic dmg) / ATK SPD / CRIT ×mult / SPD / ARMOR / MAGIC ARMOR / EVASION; conditional SKILL CD / MAGIC PWR / ARMOR PIERCING / AOE / LUCK. The power-up list was removed from here (lives in the pause card) |
| `#map` | 152×152 minimap canvas (top-right) — cone wedge, enemy dots gated by vision+LOS, torches, doors |
| `#xh` | center crosshair dot; `.hit` = gold 2.4× flash |
| `#toasts` | toast column; `.toast` + `.gold`/`.red`/`.cyan` |
| `#vig` | full-screen red vignette; `.low` pulses at low HP |

### Floating / transient
`#dmgLayer` (z 6, `pointer-events:none`) hosts `.dmgnum` floats — default gold, `.crit` (orange 28px), `.hurt` (red), `.heal` (green), `.miss` (light-blue italic), `.magic` (purple, glow). `#chestPrompt` "PRESS E — OPEN CHEST" (bottom 23%). `#fade` for level/floor fades.

### Overlays (`.overlay`, z 10)
| Overlay | Content |
|---|---|
| `#title` | h1 + `.sub` + `#titleVer` (v0.10 line); `#titleOpts` tabs (CONTROLS / SETTINGS / RECORDS → `#titleCtrls` grid, `#settingsPanel`, `#titleRecords`); `#titleDiff` difficulty picker (`.diffb` buttons + `.dtip` hover tooltips); big pulsing `#descendBtn` |
| `#pauseOv` | see Design decisions; `#seedLine` (click-to-copy seed), `#pauseVer`, `#pauseOpts` `.ptab` tabs, `#pcWrap` (3-column player card: THE DELVER `.pc-col` / EQUIPMENT paper-doll / POWER-UPS), `#swPanel` (`#swTitle`/`#swBody` window), `#settingsPanel` (`.set-row` + `.switch` toggles + `.set-ctl` range sliders: FPS, fullscreen, map size/opacity, sensitivity, FOV), `#pauseResume` |
| `#deathOv` | `.dead` variant; `#deathStats` (`.stats` block, includes the run snapshot) + `#deathBack` |
| `#chestOv` | power-up draft: `#cards` → `.card` (rarity `.rn`, name `.pn`, icon `.pi`, desc `.pd` with `{tok}` icons) |
| `#lootOv` | chest result: `#lootSub`, `#lootBody` → `.lootcard` + gold line, TAKE ALL |
| `#lootOv2` (z 11) | swap/replace prompt: `#lootTitle2` (`YOU ALREADY CARRY ONE` / `SKILL BAR FULL`), `#lootSub2`, `#lootBody2` — comparison cards, KEEP / EQUIP or skill-slot cards |
| `#tradeOv` | trader + wizard shop: `#tradeSub`, `#tradeBody` (item/spell cards with prices, SOLD state) |
| `#riftOv` | descend confirmation: `#riftSub`, `#riftList`, `#riftStay` / `#riftGo` |

### Touch (`#touchUI`, `body.touch` only)
`#joyBase`/`#joyKnob` virtual joystick; `.tbtn` round buttons `#tAtk` (orange), `#tDash` (blue), `#tE` (gold, `.show` when near a chest/door), `#tPause`.

### Card / button primitives
`.pbtn` (framed button; `.ptab` tab variant, `.on` active), `.obtn` (+ `.gold`/`.red`), `.pc-col`/`.pc-head`/`.pc-row` (stat rows, icon-prefixed labels), `.eqdoll`/`.eqfig`/`.eqslot` (paper-doll: SVG person outline + 8 absolutely-positioned slot chips per `EQ_POS`, hover tip via `itemTipHTML`), `.skwrap` skill chips (drag-n-drop; ghost `#skGhost`), `.bc-row` bestiary rows, `.swin` scrollable window (min(700px·us, 94vw), max-height 58vh), `.blink` legacy hint.

### Pause card / bestiary specifics (moved from `info.md`)
- **Pause menu:** card with player stats + power-ups (`renderPlayerCard()` → `#pcWrap`) ALWAYS rendered under the tab row. **Bestiary (`showEnemyStats`) discovery rule:** Mimic card hidden until a mimic is revealed on the current floor (`mimicSeenFloor`, set in `revealMimic`); Golem card hidden below its natural `minFloor` (10) until the floor's secret-room golem nest is found (`golemNestSeenFloor`, set in `openSecretDoor` when `door.reward==='golem'`; secret doors tagged `reward:'chest'|'portal'|'golem'` at generation in `genLevel`). From floor 10 golems always show — natural spawns exist. Both flags reset per floor in `genLevel`. Pause entry points: Esc handler and touch `tPause` — both call `renderPlayerCard()`.
- **UI:** pause card is 3 columns: THE DELVER (stats) | **EQUIPMENT** (middle) | POWER-UPS. Equipment is a **paper-doll card**: `renderEquipmentDoll()` renders an SVG person outline (`EQ_FIG`, `.eqdoll`, aspect 1:1.5) with 8 absolutely-positioned slot chips (`EQ_POS` maps slot → [left%, top%]: helmet on head, amulet chest, armor torso, lhand/rhand at hands, gloves/ring forearms, boots feet). Item names colored by `rarCol(rarity)`, empty slots dim `EMPTY`.
- **Stat icons:** the `SI` map holds inline-SVG icons per stat (dmg, crit, spd, as, hp, ls, dr, kb, dash, vis, mana, armor, thorns, hregen, mregen, mercy, skcd, twoh) — same icons power-up descriptions use via `dico({key})`. Every pause-card stat row label is icon-prefixed (HP, MANA, DMG … MERCY; LEVEL/XP/GOLD stay iconless), and `itemStatLines()` prefixes each stat line with its icon, so loot cards, swap cards, trader cards and the paper-doll hover tip all show icons. CSS sizing: `.card .pd .si, .lootcard .pd .si, .pc-row .si, .eqt-row .si`.
- **Health/XP bar width:** `#hpwrap`/`#xpwrap` width = `calc(clamp(260px,32vw,620px)/var(--us))` — the `/var(--us)` cancels the UI scale, so the rendered on-screen width is exactly `clamp(260px, 32vw, 620px)`; the 260px floor keeps it readable on vertical/narrow screens (67% of a 390px-wide phone).
- **Version lines:** `#titleVer` (title) and `#pauseVer` (pause) both filled at startup from `GAME_VERSION` (`v` + version, tooltip "Game version …").

### Utility JS
`$(id)` shorthand; `fitUI()`/`fitMap()` (resize listeners); `OPTS` + `saveOpts()` (`localStorage.rogueOpts`); `DIFFS` (difficulty modifier sets); `openStatsWin/closeStatsWin` (bestiary/run-stats window); `fitPcScroll()` (card column scroll sync); `renderPlayerCard()`/`renderEquipmentDoll()`/`showEnemyStats()`/`itemTipHTML()` (card renderers); skill-bar code in `skills.md` → Mechanics.