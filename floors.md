# ROGUE — floor generation

Everything here describes the `genLevel(fl, seedOverride)` pipeline in `rogue.html`
(the `/* level gen */` section, ~line 1219). The code is the source of truth;
this doc explains it. Single-file game — no build step, one inline `<script>`.

## Grid & constants

| Name | Value | Meaning |
|---|---|---|
| `GW`, `GH` | 44 × 44 | tile grid; index = `j*GW+i` |
| `WH` | 2.2 | wall height (world units) |
| `MAXCORR` | 15 | max straight corridor run in tiles |
| grid values | `1` bedrock wall, `0` floor, `2` exit rift | written at gen, mutated when walls open |
| bedrock margin | 1 cell | `carveCell` refuses `i/j` on the outer ring (`i>0 && j>0 && i<GW-1 && j<GH-1`) |

1 tile = 1 world unit; entities live at tile-center + 0.5 offsets (`i+0.5`).

## Seeding & determinism

- `floorSeed(fl) = (imul(runSeed ^ 0x9E3779B9, 2654435761) ^ imul(fl, 0x85EBCA6B)) >>> 0` —
  each floor derives its own seed from the run seed, so the same run + floor number
  always rebuilds the identical level.
- `genLevel` sets `curFloorSeed` (or an explicit `seedOverride`, used by tests),
  re-seeds the global `rng = mulberry32(seed)`, then consumes randomness in a
  fixed order: rooms, corridors, secret chamber, torches, enemies, chests,
  trader, containers. Determinism = fixed call order; never insert an `rng()`
  call in the middle of the pipeline without expecting every downstream floor
  layout to change.
- Debug hook: `window.reproFloor(seed, fl)` — regenerates a floor and resets the
  player/field for inspection.

## Pipeline order (genLevel)

1. Reset state: `grid.fill(1)` (all bedrock), clear `explored`, `rooms`,
   `enemies`, `pickups`, `particles`, `chests`, `containers`, `projectiles`,
   `torches`, `trader`, `homeFields`, per-floor bestiary flags.
2. Rooms.
3. Corridors (<=15-tile runs).
4. Start / exit placement.
5. Secret chamber.
6. Torches.
7. Enemies.
8. Treasure chests (+ mimic, fl≥mimic minFloor).
9. Trader (every 3rd floor).
10. Breakable containers.
11. `buildWorld()` (renders geometry/VBOs) + `computeField()` (pathfinding /
    enemy home-leash fields).

## Rooms

- Up to **11 rooms**, at most **90 placement attempts**: `w,h = 4 + rng()*5`
  (4–8 tiles), position uniform inside the bedrock margin, rejected if it comes
  within **2 tiles** of any existing room (axis-aligned gap test).
- Each room carves its footprint to `0`; stored as `{x,y,w,h,cx,cy}` where
  `cx,cy` are the float center — corridors connect centers.
- **Fallback:** if fewer than 2 rooms survive, two fixed 6×6 rooms are forced in
  opposite corners and carved in a rectangular loop via `carveTo`.

## Corridors — the 15-tile rule

Rooms `k-1 -> k` (in placement order) are connected with L-shaped corridors from
center to center; axis order is a 50/50 `rng()` coin (`horizFirst`).

Carving goes through **`carveTo(x, y, tx, ty, horiz)`**, which never emits a
straight run of more than `MAXCORR=15` corridor tiles:

- `corrRunLen(i,j,horiz)` measures the straight run of open, **non-room** cells
  through `(i,j)` along an axis — rooms break the line, so a corridor never
  counts across a room it passes through.
- Before **every** cell — the target cell included, since an unchecked final
  cell is exactly what used to push runs to 13 — it checks **both axes** (a
  cell carved by the horizontal leg can still be the tail of a too-long
  vertical run).
- When continuing straight would exceed 15 on either axis, the path **jogs**:
  it bridges one/two cells perpendicular from the *last carved cell* (stays
  4-connected), then resumes along the new line. Candidates are +/-1 then +/-2
  (a +/-2 jog bridges through the intermediate column), clamped inside the
  bedrock margin; every bridge cell must itself stay within the cap, and the
  landing cell on the new line must not already sit on a too-long run (else
  the jog just oscillates); the side with the smallest total bridge-run length
  wins.
- **No valid jog side** (map edge, or every neighbour column over the cap):
  the cell is **skipped** (left as bedrock) and the leg continues — a skipped
  cell can never lengthen a run, and scans confirm room connectivity holds.
- A `stuck` counter (limit 10, reset on every straight step) bounds repeated
  jogs; when it fires on a too-long cell that cell is skipped too.
- **No realign step:** the perpendicular coordinate may sit off the target
  line by the jog amount — the next leg starts from the returned `[x,y]`, so
  the path stays 4-connected either way. (An earlier realign that stepped back
  onto the target line carved the *whole remaining leg span* unchecked and was
  the source of the 119k-violation scan — removed.)

## Start & exit

- `startPos` = center of room 0 (wherever the player spawns).
- Exit = the room center **farthest** from start (squared distance); its tile
  is set to grid value `2` (the exit rift, cyan glow pad in `buildWorld`).

## Secret chamber (60% of floors)

A 2×3 hidden chamber behind a mossy wall cell, opened with **E**
(`openSecretDoor`). Candidate doors are found **after all layout carving**, so
the check sees the final level shape:

- Wall cell with a walkable cell on one face (the access side).
- All 6 chamber cells AND the one-cell-thick bedrock shell around the chamber
  (except the door and the access cell) must be untouched bedrock — the chamber
  can never touch or open into a room, corridor or the exit rift.
- Candidates are shuffled; the first passable one is used.

Chamber cells get `secretCells=1` (masked off the minimap until opened, and
adjacent bedrock is hidden too so border passes can't leak). The mask holds
even while the player looks straight at the closed door: `drawMinimap`'s
reveal loop only lets chamber **floor** cells trigger the reveal (door + shell
walls are skipped), so a sealed room never leaks onto the map — and once
`openSecretDoor` runs it marks the whole masked blob seen (the bedrock that
stays masked keeps drawing as wall around the new floor) and unmasks the
chamber, the doorway cell itself and its four neighbours. The door cell is
marked by **moss**: `buildWorld` renders it as a moss *layer*, not a tint —
plain stone base plus `mossLayer()` clump quads standing proud of the face
(random size/tilt, per-tuft hue + normal jitter, denser at the base). Doors
get a dense coat (64 tufts/face, dark green) over ×0.72-darkened stone; the 13% "mossy" wall variant
gets a sparse one (≈29 tufts/face) over plain stone — no tint anywhere. **Reward roll:** 50% treasure chest (`secret:true`),
25% hidden rift (`secretPortals`, a secret exit), 25% golem nest (spawns a golem
 at base stats, level = the golem's minFloor — a **stone golem**, or a **steel golem**
 from floor 14 on, its own minFloor−4). **Nests need stone golem minFloor−4
 (floor 6)** — below that a rolled nest becomes a
treasure chest instead (early-floor protection; so 1–5 roll chest 75% / rift
25%). `runStats.secretsMade++`.

## Torches

Wall cells with a floor face (secret doors excluded — no sconces on them) are
candidates; shuffled; up to **14** placed, skipping candidates whose
distance-from-start is within ~5 tiles of the previously placed one's
(even spacing). Each torch gets a flicker phase `ph` and a sconce mount
position tilted by `TORCH_ANG`.

## Enemies

- Count: `min(4 + fl*2, 18)`. No stat scaling: every enemy spawns at base stats and
  carries a level (`e.lv` = its type's minFloor), shown above its HP bar as `NAME LV n`.
- Weighted mix by floor, each type gated by its own `minFloor`: grunt (always
  w10), imp (w5), archer (w5, f≥3), hobgoblin (w6, f≥4), orc (w5, f≥5),
  shaman (w5, f≥6), captain (w5, f≥8), assassin (w5, f≥9), wraith (w6, f≥7),
  stone-golem (w 3+min(fl−minFloor,5), f≥10), demon (w5, f≥18), hell-fiend (w5, f≥14).
- **Roster replacements:** from f10 skeleton takes the grunt's slot, f12 skeleton
  archer the archer's, f13 skeleton warrior the hobgoblin's, f15 necromancer the
  shaman's, f16 death knight the combined orc+captain weight, f17 phantom the
  assassin's, f18 **steel golem** the stone golem's — the replaced types stop
  spawning on those floors (`replaces` field on the ETYPES entry, filtered in
  `genLevel`).
- Spawned in rooms **1..n** (never the start room), >=9 tiles from start.
  Placement clears the enemy's **own half-width** (`free(x,z,w/2)` —
  captain 0.525, death-knight 0.525, steel-golem 0.8, stone-golem 0.75, demon 0.5,
  orc 0.5, grunt 0.425, skeleton 0.425, skeleton-archer 0.4, skeleton-warrior
  0.475, necromancer 0.4, phantom 0.4), resampling up to 60 times and relaxing to 0.5 then
  0.35 only if nothing fits, so wide bodies never spawn half-buried in rock.
  The resample consumes extra rng, so a pinned `?seed=` reproduces only from the
  fix onward; floors that need no resample are bit-identical to before.

## Treasure chests

- **2 regular chests** per floor in non-start rooms (pool = rooms[1..] when
  >1 room), **minus the exit room** — the rift's room is chest-free (mimics
  share the same pool): random open tile, not the exit tile, >=2.5 tiles from
  other non-secret chests, 30 tries; fallback = room center.
- **One chest per room** (2026-12-18, user: "2 chests should not be in the same
  room"): each chest remembers its room (`room` tag) and the placement loop
  keeps drawing rooms until an *empty* one takes the chest — the old code
  re-rolled a random room per chest and could stack both in one room (the
  2.5-distance check only spaced them within it). Verified over 600 generated
  floors: zero shared rooms.
- **20% chance** of one extra **mimic** chest (disguised, `mimic:true`), >=1.2
  tiles from existing chests and in a room of its own too — **only from the
  mimic's minFloor (floor 5)**; the roll is still consumed below that to keep
  seed determinism intact, it just never places.

## Trader

On floors divisible by 3 (`fl%3===0`): one trader in a non-start room, >=5
tiles from start, >=2 from exit, >=1.6 from chests, `free(x,z,0.45)`, 60 tries.
Stock comes from `rollTraderStock(fl)` (items findable on this floor's rarity
table). Invulnerable — lives outside `enemies[]`.

## Containers

**7** breakables per floor, 50/50 crate/urn, scattered in **any** room
(including the start room), >=0.3 clearance, >=1.2 from chests, >=0.9 from other
containers, 30 tries. Loot table lives in `breakContainer` — equal 1/4 each:
potion · gem · gold · ambush monster; the ambush is an **imp below floor 9**,
a **Goblin Assassin from floor 9** and a **Phantom from floor 17** (their own
minFloors).

## Verification recipe

- Syntax: esprima-parse the single `<script>` block (info.md recipe).
- Layout scans: headless Chrome (`window.reproFloor`) over many seeds, checking
  (a) BFS from `startPos` reaches every room center, (b) no straight open
  non-room run >15 (rooms and secret chambers excluded from the rule).
- Unit-style checks for the corridor code: chained-room carve trials asserting
  connectivity and the run cap.
- Last full run (2026-12-15, 3000 floors, cap raised 12→15): **0 run-cap
  violations, 0 disconnected floors, maxRun 15**.
