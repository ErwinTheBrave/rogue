# ROGUE — Changelog

Version updates for the game. Newest first.
`GAME_VERSION` lives at the top of the `<script>` block in `rogue.html`; bump it on every release round and add the entry here in the same commit.
Records of finished runs store the game version (`v` field in `localStorage.rogueRecords`) — see the 0.6 entry.

## [0.6] — 2026-12-14

### Added
- **Run records (RECORDS tab)** — every finished run is archived on death to `localStorage.rogueRecords` (newest first, max 50): floor, level, time, kills, gold, seed and a full `runStats` snapshot including per-enemy kill counts. New **RECORDS** tab on the title screen beside CONTROLS/SETTINGS shows one card per run (floor, level, time, kills, gold, date); clicking a card opens a detailed stats view (all runStats rows, BACK returns to the card list). (`ff80483`)
- **Cause of death** — the enemy that dealt the killing blow is stored on death and shown in three places: the death screen stats line ("… · slain by A GOLEM"), the record card ("SLAIN BY A GOLEM", vowel-aware A/AN), and the record detail view ("SLAIN BY" row). Records without a known killer fall back to "SLAIN BY THE DUNGEON". (`70775b1`)
- **Version stamp on records** — every record now stores `v: GAME_VERSION` so future versions can detect and filter/migrate incompatible record formats. Records from a different version get a small tag on the card date line (`· v0.5`, `· LEGACY` for records saved before this field existed) and a "VERSION" row in the detail view. (`8935fbe`)

### Changed
- **Slower rarity scaling** — high-tier loot grows about half as fast with depth: rare/epic/legendary odds climb more gently and common/uncommon gear stays relevant on deeper floors. On floor 10, for example, legendary drops go from ~6.4% to ~4.6% and rare from ~23% to ~16%. Early floors (1–3) are unchanged.
- **Death overlay click** — clicking the death screen now returns to the title screen instead of instantly restarting the run. (`a46fcd5`)

### Fixed
- **Pickup gating** — health potions are no longer consumed at full HP and mana gems not at full mana; they stay on the ground and can be collected later (gold is unaffected). (`7fd1a3f`)

## [0.5] — 2026-12-14
First versioned release (versioning starts here).

### Added
- `GAME_VERSION` constant shown as a `v0.5` badge on the title screen (`#titleVer`) and in the pause menu under the seed line (`#pauseVer`). (`1c24620`, `626fdee`)
