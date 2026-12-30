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

### BUG-005 - In-game "FIRE" title graphic is unchanged
- Status: Open (cosmetic, not changed on purpose)
- Details: The ROM header title is `POKEMON LOK`, and all story text uses
  the "Legends of Kanto" theme. The title screen tilemap still shows the
  original FireRed graphic. Changing tilemaps without emulator testing is
  risky, so it was left untouched.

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

### BUG-009 - Red, Giovanni and Antonelli are not placed as story NPCs yet
- Status: Open (planned)
- Details: The new opening text introduces Red and Antonelli, but no new
  map events or battle scripts exist for them yet. Giovanni still uses
  his original sprite.

### BUG-010 - Brock is still the Pewter Gym Leader in the Gym script
- Status: Open (planned)
- Details: Brock's lab NPC was switched to the Brock sprite, but the
  Pewter City Gym script still runs the original Gym battle and badge
  flow. The Gym role must be redesigned later.

### BUG-011 - New chapters and maps are not implemented yet
- Status: Open (planned)
- Details: The new story is present in the introduction and lab text.
  The eight new chapters, new interiors and Rocket executives still need
  script, map and flag work.

## Fixed during development

- Pokedex text with `\n` escapes was broken by a regex replacement.
  Fixed by using a function replacement (Phase 2).
- Pokedex category names longer than ~11 characters were rejected.
  Fixed by using shorter categories (Phase 2).
- ROM header title still said `POKEMON FIRE` after changing `config.mk`.
  Fixed by deleting `pokefirered.elf` and `pokefirered.gba` to force a
  relink (Phase 7).
