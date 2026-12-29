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

## Fixed during development

- Pokedex text with `\n` escapes was broken by a regex replacement.
  Fixed by using a function replacement (Phase 2).
- Pokedex category names longer than ~11 characters were rejected.
  Fixed by using shorter categories (Phase 2).
