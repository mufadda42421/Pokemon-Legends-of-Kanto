# POKEMON LEGENDS OF KANTO - Bug Log and Known Issues

This file tracks bugs, limitations and open items found during development.

## Open items

### BUG-001 - Emulator gameplay testing not possible in this environment
- Status: Open (environment limitation)
- Details: The cloud environment has no root access. mGBA and its SDL
  dependencies cannot be installed. Gameplay was NOT emulator-tested.
- Verification done instead: clean build, ROM header inspection, static
  consistency checks (`tools/verify_game.py`) and careful source review.
- Action for release: run the ROM in mGBA / VBA-M before public release.

### BUG-002 - Starter families use the Treecko/Torchic species slots
- Status: Accepted design decision
- Details: FireRed has no free species IDs and the National Dex order must
  stay valid, so Chimchar/Monferno/Infernape and Sobble/Drizzle/Inteleon
  live in species slots 277-282 (old Treecko/Torchic lines). Aliases
  (`SPECIES_CHIMCHAR`, ...) exist in `include/constants/species.h`.
  Old symbol names (e.g. `sTreeckoLevelUpLearnset`, graphics folder
  `treecko`) are kept to avoid breaking indexed tables.
- Effect: The Pokédex still numbers these entries 252-257. Species IDs
  and Battle Tower / menu references stay consistent.

### BUG-003 - Shiny palettes for the new starters are approximated
- Status: Open (cosmetic)
- Details: Shiny palettes were derived locally, not taken from official
  artwork. Normal palettes, front/back sprites, icons and footprints are
  correct.

### BUG-004 - Inteleon base experience yield is capped
- Status: Accepted (data format limit)
- Details: `expYield` is a `u8`. Inteleon's value is capped at 255.

### BUG-005 - In-game FireRed title graphic replaced
- Status: Fixed (not seen in an emulator)
- Details: The title screen now loads a new logo under
  `graphics/title_screen/legends/` that reads "POKeMON LEGENDS OF KANTO".
  The credits staff string in `src/strings.c` also says "Pokemon Legends
  of Kanto". The ROM header title stays `POKEMON LOK` (12-character GBA
  limit). The new logo was checked as a decoded image, but not in mGBA.

### BUG-006 - No new maps were added
- Status: Open (planned, not implemented)
- Details: Phase 5 verified all existing maps, connections and warps, but
  did not add new secret areas. New maps need emulator testing of warps,
  collisions and event flags to rule out softlocks. None are included.

### BUG-007 - `make` may not relink after a `config.mk` change
- Status: Known build-system behavior
- Details: `config.mk` is not a make dependency of the ELF/ROM rules.
  After changing `config.mk` (for example the ROM title), remove
  `pokefirered.elf` and `pokefirered.gba` before running `make`.

### BUG-008 - Original protagonist over-world sprites still used
- Status: Open (planned)
- Details: The player still uses the original Red/Leaf over-world sprites
  and battle back sprite. A new protagonist sprite set was not made yet.
  New GBA pixel art needs palette and frame checks in an emulator.

### BUG-009 - Story NPCs added; Antonelli sprite is shared
- Status: Mostly fixed (cosmetic open item)
- Details: Red is now an NPC in Cerulean City, Antonelli (Team Rocket
  executive) is in Viridian City, and an elderly Giovanni is in Viridian
  City near his old Gym. Each has new dialogue and a new trainer battle
  with a new party. Antonelli uses the standard Team Rocket grunt
  overworld sprite, and Giovanni uses the original Giovanni sprite.
  No new overworld art was made for them. None of these events were
  seen in an emulator.

### BUG-010 - Pewter Gym leader replaced after Brock became professor
- Status: Fixed (not seen in an emulator)
- Details: Brock is no longer in the Pewter Gym. The Gym is now led by
  an original character, FLINT (Hiker sprite and trainer pic, trainer ID
  746). He uses a rock-type team (Geodude Lv 12, Onix Lv 14) and
  announces that Brock left the Gym to run his lab in Pallet Town. The
  badge flow is the same as before: winning sets FLAG_DEFEATED_BROCK and
  FLAG_BADGE01_GET, gives TM39, sets the running-shoes aide trigger and
  hides the Gym guide. Gym dialogue, statue, Gym sign, Gym guide, Route 4
  badge talk, Mt. Moon talk, Brock fame checker entries and the museum
  journal entry now refer to FLINT as leader and Brock as professor.
  FLAG_DEFEATED_BROCK and FLAG_GOT_TM39_FROM_BROCK keep their old names
  for save compatibility. The new leader battle and badge text were not
  seen in an emulator.

### BUG-011 - New chapters and maps are not implemented yet
- Status: Open (planned)
- Details: The new story is present in the introduction and lab text.
  The eight new chapters, new interiors and Rocket executives still need
  script, map and flag work.

## Fixed during development

- Pallet lab starter text said "After PROF. BROCK died", which
  contradicted the living Professor Brock in the same room. Fixed to
  "After PROF. OAK died".
- Title screen logo and credits title said "Pokemon FireRed Version".
  Fixed by generating `graphics/title_screen/legends/game_title_logo.*`
  and updating `src/graphics.c` and `src/strings.c`.
- Red, Antonelli and the elderly Giovanni were missing as story NPCs.
  Fixed by adding three object events, scripts, text and trainer entries
  (`TRAINER_RED_KANTO`, `TRAINER_ROCKET_EXEC_ANTONELLI`,
  `TRAINER_ELDER_GIOVANNI`, trainer IDs 743-745). `tools/verify_game.py`
  now checks these placements and the Legends of Kanto title assets.
- Pokedex text with `\n` escapes was broken by a regex replacement.
  Fixed by using a function replacement (Phase 2).
- Pokedex category names longer than ~11 characters were rejected.
  Fixed by using shorter categories (Phase 2).
- ROM header title still said `POKEMON FIRE` after changing `config.mk`.
  Fixed by deleting `pokefirered.elf` and `pokefirered.gba` to force a
  relink (Phase 7).
