# ROGUE — Changelog

Version updates for the game. Newest first.
`GAME_VERSION` lives at the top of the `<script>` block in `rogue.html`; bump it on every release round and add the entry here in the same commit.
Records of finished runs store the game version (`v` field in `localStorage.rogueRecords`) — see the 0.6 entry.

## [0.7] — 2026-12-14

### Added
- **Easy mode** — new SETTINGS toggle: enemies deal 40% less damage and move 10% slower. Scales everything the enemy would have dealt (applied before armor/block/evasion) and takes effect instantly when toggled, even mid-run. Defaults to ON on touch devices on first visit only — returning players keep their saved choice. (`229b2bc`, `41dbc08`)
- **Crates & urns** — the loose potions and gems that littered floors are gone, replaced by breakable containers: wooden crates and terracotta urns (5–9 per floor) smash in one hit and roll one drop — health potion, mana crystal, gold pouch or a bursting imp. New `smashed` counter on the death screen and record detail. (`4af7358`)
- **Unique 3D viewmodels** — every weapon and shield now has its own held 3D model shaped and colored after its icon: curved sabres, the winged golden Dawnbreaker, mossy/eclipsing greatswords, rune-glow blades, axe and hammer heads, and spiked/tower/heater shields with crown, crescent, storm-bolt, shell and dragonbone emblems. Bare hands render nothing. (`73fa220`)

### Changed
- **Item icons look like their items** — icons are no longer generic per-slot sprites: each weapon, shield, helm, armor, glove, boot, ring and amulet has hand-drawn motif art matching its name (eclipse disc, sun, ice shards, ghost-trail echo, moon, crown, skull-ribs, lion, storm bolt…), and all icons are exported to `assets/` PNGs used in the item tables. (`500bf10`, `38a5602`)
- **Slower rarity curve** — magic/rare/epic/legendary items ramp up more gradually over the floors (per-floor growth roughly halved) and common/uncommon stay relevant deeper (floor 10 legendary 6.4% → 4.6%); rarity gates unchanged. (`4ec511e`)
- **Record detail polish** — the RUN title is pinned in the header, stat rows scroll in their own gold-scrollbar area, and the BACK button is always visible without scrolling. (`859c665`, `fa1afdc`, `12e80ee`)

## [0.6] — 2026-12-14

### Added
- **Run records (RECORDS tab)** — every finished run is archived on death to `localStorage.rogueRecords` (newest first, max 50): floor, level, time, kills, gold, seed and a full `runStats` snapshot including per-enemy kill counts. New **RECORDS** tab on the title screen beside CONTROLS/SETTINGS shows one card per run (floor, level, time, kills, gold, date); clicking a card opens a detailed stats view (all runStats rows, BACK returns to the card list). (`ff80483`)
- **Cause of death** — the enemy that dealt the killing blow is stored on death and shown in three places: the death screen stats line ("… · slain by A GOLEM"), the record card ("SLAIN BY A GOLEM", vowel-aware A/AN), and the record detail view ("SLAIN BY" row). Records without a known killer fall back to "SLAIN BY THE DUNGEON". (`70775b1`)
- **Version stamp on records** — every record now stores `v: GAME_VERSION` so future versions can detect and filter/migrate incompatible record formats. Records from a different version get a small tag on the card date line (`· v0.5`, `· LEGACY` for records saved before this field existed) and a "VERSION" row in the detail view. (`8935fbe`)

### Changed
- **Death overlay click** — clicking the death screen now returns to the title screen instead of instantly restarting the run. (`a46fcd5`)

### Fixed
- **Pickup gating** — health potions are no longer consumed at full HP and mana gems not at full mana; they stay on the ground and can be collected later (gold is unaffected). (`7fd1a3f`)

## [0.5] — 2026-12-14
First versioned release (versioning starts here).

### Added
- `GAME_VERSION` constant shown as a `v0.5` badge on the title screen (`#titleVer`) and in the pause menu under the seed line (`#pauseVer`). (`1c24620`, `626fdee`)
