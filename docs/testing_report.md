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
- Trainer parties: 643 party blocks and 1,655 trainer Pokemon. Every species,
  move and held item exists. Party size is 1-6. Levels are 1-100.
  Uses the game's own placeholder (`DUMMY_TRAINER`) entries were skipped.
- Story NPCs: Red (Cerulean City), Antonelli and elderly Giovanni
  (Viridian City) are placed in `map.json`, have scripts, and start
  battles with trainer IDs 743-745. `NUM_TRAINERS` is 747 (limit 768).
- Pewter Gym: Brock is removed from the Gym map, and FLINT
  (`OBJ_EVENT_GFX_HIKER`) is placed at (6,5) with trainer ID 746 and party
  `sParty_LeaderFlint`. The Gym script starts the FLINT battle, sets
  `FLAG_DEFEATED_BROCK` and `FLAG_BADGE01_GET`, gives TM39 (flag
  `FLAG_GOT_TM39_FROM_BROCK`), sets the running-shoes aid trigger and
  `set_gym_trainers 1`. Gym text says "LEADER: FLINT" and not
  "LEADER: BROCK". Edited text lines in the Gym, Pewter City, Route 4
  and Mt. Moon files are 36 visible characters or less.
- Title and naming: the Legends of Kanto title logo PNG and tilemap exist,
  `src/graphics.c` points to them for all three title logo assets, and
  the credits staff string says "Pokemon Legends of Kanto".
  `Pokemon FireRed Version` is gone from `src/strings.c`.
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
- An earlier clean rebuild (after removing `build/firered`,
  `pokefirered.elf` and `pokefirered.gba`) finished with exit status 0
  and produced a ROM with the same SHA1 as the incremental build:
  `142333622da5cee3bdf0cfed9836cd53969b74a4`.
- Incremental build after adding the title logo and story NPCs: exit
  status 0, SHA1 `d22a049f0e721ce215992160b62418268afc38a7`. A clean
  rebuild was not repeated after this change.
- Incremental build after the Pewter Gym leader change: exit status 0,
  SHA1 `8cb91a3ef24c26b105e7010b9fc89e5136ae171b`. Memory usage:
  EWRAM 99.58%, IWRAM 91.02%, ROM 45.90%. A clean rebuild was not
  repeated after this change.
- Memory usage at link time: EWRAM 99.58%, IWRAM 91.02%, ROM 45.90%.
- Title logo check: the generated tile sheet has 192 tiles and the
  tilemap uses indexes 0-166. The decoded image was viewed and reads
  "POKeMON LEGENDS OF KANTO".

## Story redevelopment check

- The new introduction text and the Pallet lab Professor Brock text were
  checked for line width: all edited lines are 36 characters or less.
- `make -j2` after the edits exited 0.
- `tools/verify_game.py` passed (ALL CHECKS PASSED).
- `tools/check_rom.py` passed (ROM CHECKS PASSED).
- The changed intro and lab scenes were not seen in an emulator.
- The new title screen logo and the Red/Antonelli/Giovanni NPC battles
  were not seen in an emulator. Map positions were checked against the
  map collision data, not by walking to them in game.
- The new Pewter Gym Leader FLINT, his battle, the badge/TM39 reward and
  the changed Gym text were checked by build and static checks only, not
  in an emulator.

## Not tested

- Emulator gameplay (startup, starter selection in game, battles, map
  transitions, save/load, audio, post-game) could not be run because
  mGBA/VBA-M are not available in this environment.
- Real GBA hardware behavior and flash save behavior were not tested.
- Text line widths were checked for the edited dialogue files (all new
  lines are 36 characters or less). Some original FireRed lines are longer.
