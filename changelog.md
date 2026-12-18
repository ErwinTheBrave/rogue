# ROGUE — Changelog

Version updates for the game. Newest first.
`GAME_VERSION` lives at the top of the `<script>` block in `rogue.html`; bump it on every release round and add the entry here in the same commit.
Records of finished runs store the game version (`v` field in `localStorage.rogueRecords`) — see the 0.6 entry.

## [0.10] — 2026-12-18

### Added
- **Enemy roster expanded to twenty types** — Goblin Archer (physical ranged), Hobgoblin (armored melee), Goblin Shaman (magic ranged + heal pulse), Orc Captain (melee, +10% damage aura that never stacks), Goblin Assassin (poison), Demon (physical + chaos), Hell Fiend (pure chaos, fires at any range, +50% damage within 3 tiles), and a full undead roster: Skeleton, Skeleton Archer, Skeleton Warrior, Necromancer (summons skeletons), Death Knight and Phantom. The old Golem is now the **Stone Golem** and the new **Steel Golem** takes its place from floor 18, nests included. Every type has a 128px bestiary portrait, 3D body, minimap dot and tuned spawn weights.
- **Enemy levels** — every enemy carries the level of its type's minimum floor (a goblin is always LV 1, a steel golem always LV 18) and shows a `NAME LV n` label above its HP bar.
- **Chaos damage gets sources** — the Demon and Hell Fiend deal chaos damage, which neither armor nor magic armor touches and thorns never reflects.
- **Five new power-ups** — Gale Stride, Deadeye Eye and Iron Ward (the first epic trio powers, up to 3 stats each), Arcane Tome (the first magic-power source, +25%) and Sundering Tip (+3 armor piercing).
- **Records remember your build** — every archived run now snapshots your stats, equipment, skills and power-ups at the moment of death; the record detail view gained FINAL STATS AT DEATH / EQUIPMENT / SKILLS / POWER-UPS sections (skill and dash cooldown included).
- **Full skill bar → replace prompt** — a new skill found with all 5 slots learned offers a SKILL BAR FULL card: click one owned skill to replace it at LV 1, or KEEP ALL FIVE to discard the drop.

### Changed
- **No more floor scaling for enemies** — every enemy spawns at its base stats; difficulty ramps via count and spawn mix instead. Spawn gates now follow each type's minimum floor (mimics from floor 5, golems from 10).
- **Flat XP rewards** — each enemy type pays a fixed XP amount (goblin 25, demon 330, …) that no longer grows with depth; gold drops follow automatically since they're a percentage of XP. Undead and late-game types rebuffed and re-XP'd proportionately.
- **Magic skills scale only with magic power** — the damage multiplier no longer touches any of the 10 magic skills (physical whirl/omnislash and weapon swings still scale with it), and the splash stat no longer affects magic hits at all.
- **Shops charge only after you commit** — buying a trader item into an occupied slot, or a wizard spell with a full skill bar, opens the swap prompt first: gold is spent and the stock marked sold only when you pick the replacement; backing out returns the item/spell to the shop untouched.
- **Soulfeast reworked** — moved to legendary, now +1% damage per kill (was epic +2%); Iron Ward buffed to +5 block / +50 max HP; thorns descriptions no longer borrow the block icon.
- **Secret chamber golem gate** — nest golems appear from golem minFloor − 4 (floor 6); below that a rolled nest becomes a treasure chest.

### Fixed
- **Two chests never share a room** — chest and mimic placement now guarantees each gets its own room (verified over 600 generated floors: zero shared rooms).
- **Secret rooms stay off the minimap** — glancing at a closed secret door no longer flood-reveals the whole chamber; the reveal waits until the door is opened.
- **Bestiary tooltips** no longer stick on screen when moving away through a row's child elements.
- **No-min-range casters can attack** — the ranged AI's distance gate no longer blocks enemies without a minimum range (the Hell Fiend fires at any distance).

## [0.9] — 2026-12-17

### Added
- **Difficulty selection** — Easy mode is gone, replaced by a title-screen picker: EASY / NORMAL / HARD / EXTREME with hover tooltips; each run's modifiers (enemy damage, enemy speed, enemy armor) freeze at run start; touch devices default to EASY. (`ade7595`)
- **Wizard, the spell merchant** — shows up on floors 4, 7, 10, … and sells 3 spells by floor rarity, with the trader's haggle and sale mechanics; buying a known spell levels it up. Blue-robed 3D model with staff and a minimap dot. (`9afac6c`)
- **Damage types** — every hit is physical (weapons, most enemies, whirl/omnislash), magical (spells, wraith bolts) or chaos (reserved); armor mitigates physical only, on both sides. (`772e73c`)
- **MAGIC ARMOR stat (marmor)** — player and enemy stat mitigating magical damage with the same ×0.95/pt curve as armor; enemies carry their own per-type values instead of mirroring armor; bestiary/pause/HUD rows appear while above zero. (`fe95010`, `036f3fb`)
- **MAGIC PWR stat (magicPower)** — boosts the damage and healing of magic skills and weapon magic hits; % row/HUD hidden at the ×1.00 baseline; dedicated spellbook icon on cards and HUD. (`cb96240`, `68f7bf1`)
- **Weapon magic damage** — Dawnbreaker, Skyfall and Worldbreaker roll a bonus magical hit on top of the physical one: no crits, never misses, mitigated by magic armor, scales only with magic power, never splashes. (`4eb5f81`)
- **Skill rarities** — the 13 skills now roll rarity like gear (2+ per power-up tier, including the new magicbolt/twinfang/impale/soulharvest/blizzard/timewarp/meteor/omnislash); rarity shows on chest tiles, tooltips and loot cards; magic bolt is the starting skill. (`364ae7c`)
- **Bestiary portraits** — every enemy type has its own 128px bust (the mimic finally gets a chest-with-teeth face instead of the goblin sprite), exported to `assets/`. (`8c561b0`)
- **Pickup magnet** — potions, gems and gold drift to the player within 2.2 tiles when takeable. (`a4247a3`)

### Changed
- **Corridors capped at 15 tiles** — no straight run longer than 15 (was uncapped); 3000-floor scans report zero violations and zero disconnected floors. (`8f4c3a3`, `194bf90`, `b416726`)
- **Secret chamber rewards 50/25/25** — treasure chest / hidden rift / golem nest; floors 1–2 never roll a nest (it becomes a chest). (`b068794`, `49a53f8`)
- **Enemy scaling is per-type** — hp/dmg multipliers key off each type's minimum floor (imps now join from floor 1); floors 1–2 stay mimic- and golem-free. (`b9c5370`, `1a6e47b`, `b93bb8b`)
- **Attack animations re-rigged and cycled in order** — left swing, right swing, top chop, thrust; slashes sweep the whole screen and mirror exactly; the chop is a wide-plane overhead cut; the thrust is a straight-ahead lunge. (`cb45985`, `7086b68`, `1f66c9b`, `be387fb`, `17dc275`, `85fe4e4`)
- **Skills always hit** — enemy evasion no longer rolls against skill damage (weapon attacks and thorns still can be dodged; physical skills stay dodgeable). (`25c080b`, `c02d0e9`)
- **Block and thorns are physical-only** — magical hits skip the flat damage reduction and never spike back through thorns. (`c0c4b70`)
- **Mimic bite splits damage** — 60 physical + 40 magical per bite; armor, block and thorns apply per part. (`08b48e4`)
- **HUD core rows always visible** — DMG (green range + purple magic range), ATK SPD, CRIT, SPD, ARMOR/MAGIC ARMOR, EVASION; the multiplier rows folded in. (`29044aa`, `819d189`, `7adce36`)
- **Skill numbers everywhere** — chest cards, wizard shop and pause tooltips show DMG + per-level, heal %, radii, ranges and targets. (`54a830c`)
- **Prices retabled by rarity** — 150/250/400/600/850/1200 across traders and the wizard. (`148d7b2`)
- **Trader stock fits your slots** — every stock guarantees at least one item you can actually equip. (`fa141d9`)
- **Moss is a layer, not a tint** — secret-door and mossy walls grow moss tufts standing proud of the stone instead of recoloring the face green. (`dfe60ff`, `61afdf3`)

### Fixed
- **Chests never spawn in the exit room** — the shared chest pool filters out the exit room (2000-floor scan: 0 in 4961 chests). (`f868407`)
- **Max HP/mana reset between runs** — no phantom heals or stale equipment bonuses carried over. (`4cfcbe5`)
- **Wall-stuck spawns** — enemies clear their own half-width at spawn; golems are no longer buried in walls. (`b6ff2a3`)
- **Player stats can't leak between runs** — the player is built by a factory now, so a missed reset is impossible. (`fa542e2`)
- **Axe viewmodels face the enemy** — axe heads rebuilt along the blade direction instead of at the player. (`df76ec5`, `7196502`)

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
