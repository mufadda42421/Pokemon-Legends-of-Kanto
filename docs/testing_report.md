# POKEMON LEGENDS OF KANTO - Testing Report

## Automated checks

`python3 tools/verify_game.py` (read-only static checks):

- Species constants: 417 names, 412 slots. No duplicate species_info entries.
  Every numeric species slot has a gSpeciesInfo entry.
- Learnsets: 412 level-up tables. Every move exists in `moves.h`, every level
  is 1-100, every table has `LEVEL_UP_END` and at least one move.
- TM/HM learnsets: every referenced machine exists in `items.h`; starter
  slots have TM/HM entries.
- Evolutions: every target species and item exists; levels are 1-100;
  Chimchar/Monferno and Sobble/Drizzle evolutions are present.
- Trainer parties: 639 party blocks and 1,641 trainer Pokemon. Every species,
  move and held item exists. Party size is 1-6. Levels are 1-100.
  Uses the game's own placeholder (`DUMMY_TRAINER`) entries were skipped.
- Starter logic: the three ball scripts set the expected player and rival
  species and rival ball IDs. The three rival lab parties contain the
  expected rival species.
- Pokemon graphics: every species has front.png, back.png, icon.png,
  footprint.png, normal.pal and shiny.pal in its graphics folder.
  Front/back/palette/shiny tables have entries for the starter slots.
- Cries: over 300 cry WAV files exist; the six starter cry files are valid
  RIFF WAV files.
- Maps: all 425 map folders have map.json, header.inc, events.inc and
  scripts.inc. Every map.json parses. Every map ID, layout, music track and
  map section exists. Every layout has its border.bin and map.bin.
  Every warp targets a real map and a valid warp index (1,294 warps).
  Every map connection targets a real map and is reciprocal, except the
  known original FireRed exceptions (Saffron City gate connections to
  Routes 5-8, and the unused Prototype_SeviiIsle maps).

`python3 tools/check_rom.py`:

- File size is 16,777,216 bytes.
- Header title is `POKEMON LOK`, game code `BPRE`, maker `01`.
- Nintendo logo bytes match the standard GBA logo.
- Header complement checksum is correct (0xA8).
- Save library string `FLASH1M_V103` is present.
- Entry point is an ARM branch instruction.

## Build checks

- Phase 1 baseline built the untouched ROM and matched the official SHA1
  `41cb23d8dccc8ebd7c649cd8fbb58eeace6e2fdc`.
- Every phase built with `make -j2` and exit status 0.
- Final clean rebuild (after removing `build/firered`, `pokefirered.elf` and
  `pokefirered.gba`) finished with exit status 0 and produced a ROM with
  the same SHA1 as the incremental build:
  `142333622da5cee3bdf0cfed9836cd53969b74a4`.
- Memory usage at link time: EWRAM 99.58%, IWRAM 91.02%, ROM 45.90%.

## Story redevelopment check

- The new introduction text and the Pallet lab Professor Brock text were
  checked for line width: all edited lines are 36 characters or less.
- `make -j2` after the edits exited 0.
- `tools/verify_game.py` passed (ALL CHECKS PASSED).
- `tools/check_rom.py` passed (ROM CHECKS PASSED).
- The changed intro and lab scenes were not seen in an emulator.

## Not tested

- Emulator gameplay (startup, starter selection in game, battles, map
  transitions, save/load, audio, post-game) could not be run because
  mGBA/VBA-M are not available in this environment.
- Real GBA hardware behavior and flash save behavior were not tested.
- Text line widths were checked for the edited dialogue files (all new
  lines are 36 characters or less). Some original FireRed lines are longer.
