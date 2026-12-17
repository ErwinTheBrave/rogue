# ROGUE — Changelog

Version updates for the game. Newest first.
`GAME_VERSION` lives at the top of the `<script>` block in `rogue.html`; bump it on every release round and add the entry here in the same commit.
Records of finished runs store the game version (`v` field in `localStorage.rogueRecords`) — see the 0.6 entry.

## [0.9] — 2026-12-17

### Added
- **Magic damage for weapons** — three two-handed weapons now also roll bonus **magic damage** on top of their physical hit (Dawnbreaker 12–15, Skyfall 7–10, Worldbreaker 20–35; `items.md` "N-M magic dmg", synced into `ITEMS.mdmg`). Every landed swing fires a separate magical hit: no crits, always lands (magical rule), enemy **magic armor** mitigates it, scales **only** with **magic power** (dmg mult does not touch it), never splashes. The pause/HUD DMG row appends a purple `+12–15 magic` tail while a magic-damage weapon is equipped; damage numbers for magical hits render purple (`.dmgnum.magic`). (`0.9`, this commit)
- **MAGIC PWR stat (magicPower)** — new player stat: % boost to the damage and healing of magic skills and weapon magic hits (whirl/omnislash skill multipliers exempt); % row/HUD hidden at the ×1.00 baseline; granted by ring/amulet gear (magic power pool) and dedicated spellbook icon `SI.book`. (`cb96240`, `68f7bf1`)
- **MAGIC ARMOR stat (marmor)** — player stat mitigating magical damage taken with the same ×0.95/pt curve as armor (armor stays physical-only); enemies have their own per-type `marmor` (`enemies.md`), bestiary/pause/HUD rows appear while above zero. (`0.9` round)

## [0.8] — 2026-12-15

### Added
- **Luck stat** — new player stat: luck shifts item rarity rolls toward better tiers on deeper floors and boosts **every** gold source by 5% per point — enemy coin drops, chest gold and crate/urn bursts alike. Shows on the pause card and HUD while above zero; gear (rings, amulets) and new power-ups grant it. (`c8dd7bb`, `c238ad8`, `441fc77`, `ce0a0fe`)
- **Splash (aoe) stat** — hits can now splash a portion of their raw damage to all enemies within 2 cells of the target (each splashed enemy rolls its own evasion/armor). Granted by weapons (Claymore 15%, Skyfall 25%, Dawnbreaker 40%, Eclipse Reaver 35%) and the Storm Brand power; HUD/pause rows appear while above zero. (`b5f32e0`, `6858aa6`, `f0c852a`)
- **New power-ups** — Lucky Shamrock (+1 luck) and Fortune Coin (+3 luck); Evasive Cloak (+5% evasion), Umbral Shroud (+10%) and Ghost Walk (+15% evasion and +15% move speed). (`7fc9f9a`, `eb30101`)
- **Item flavor text** — all 102 items now have a description, shown as an italic quote line at the top of every tooltip and loot card. (`f07de8c`)
- **Stat hover hints** — every stat line (HUD, pause card, tag chips) explains itself on hover via a new gold-bordered hint panel styled like the rest of the game UI. (`a912497`, `33b4d6c`)

### Changed
- **Single-target melee** — a swing now damages only the closest enemy in its arc instead of everything in range; lifesteal and on-hit procs apply to that one target. Crates and AOE skills are unaffected. (`3c18d60`)
- **Epic & legendary power-ups are one-copy** — once drawn and owned, they no longer appear in later level-up drafts (rarities below epic keep stacking). (`5e5e4c7`)
- **Power rebalance** — a dozen powers tuned (Whetted Edge, Traveler Boots, Boiled Leather, Fleet Foot, Iron Will, Hawkeye, Bladed Haste, Adrenaline, Juggernaut, Farsight, Vampire Lord, Wind Dancer, Chrono Sigil, Retaliation Spines, Dragonfang); Berserker God trades damage for attack speed (60%→50% dmg, +25% as); Reaper Pact's critical damage bonus corrected to match its description (+50%). (`411eacb`, `40a66f6`)
- **Storm Brand reworked** — the shock-on-hit mechanic is gone from the game entirely; Storm Brand is now a pure +20% splash power, and the old hidden shock bonus on gear (Talisman of Storms, Thunderfists, Pendant of Ruin) is removed. (`efee6fd`, `cc55d9e`)
- **Armor & skill CDs read as percentages** — armor shows its damage reduction ("5 (−23% dmg)"), skill-cooldown gear shows the reduction ("−20%") instead of raw multipliers. (`8e6c588`, `f2f5f67`)
- **Armor tooltips simplified** — item tooltips show a plain "N armor" without the damage-formula parenthetical. (`537cca5`)
- **Amulets can roll vision** — the amulet pool gained the vision stat; Amulet of Farsight now +1 vision and Star of the First Age +2 (replacing its dash-cooldown roll). (`1f88dc4`)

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
