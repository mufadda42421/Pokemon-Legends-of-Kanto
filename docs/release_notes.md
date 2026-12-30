# POKEMON LEGENDS OF KANTO - Release Notes

Version: 1.0.0
Base: pret/pokefirered (English Pokemon FireRed decompilation)
Platform: Game Boy Advance
ROM: `pokefirered.gba` (16,777,216 bytes)
Header title: `POKEMON LOK`
Game code: `BPRE`

## What is in this release

### Story and characters (Legends of Kanto redevelopment)
- New opening narration: the game presents itself as a recording left by
  the late Professor Oak. It introduces the changed Kanto, Red's
  disappearance, the new Team Rocket and Antonelli.
- Professor Oak is now framed as dead in the main timeline; his portrait
  and speech are shown as a recorded message.
- Professor Brock is now the NPC in the Pallet Town laboratory (the old
  Oak lab). His starter scene dialogue says he left the Pewter Gym to
  continue Oak's research after Oak died.
- Rival, starter and early-game lab dialogue refers to Brock as the
  current professor and to Oak as the late professor.
- All new lines fit the 36-character text box width.
- Red is a story NPC in Cerulean City. He talks about Professor Oak and
  Brock, then challenges the player with Pikachu, Charizard, Blastoise
  and Venusaur.
- Antonelli is a story NPC in Viridian City. He calls himself the new
  leader of Team Rocket and challenges the player with Zubat, Ekans and
  Koffing.
- An elderly Giovanni is a story NPC in Viridian City near his old Gym.
  He talks about his son Antonelli and Brock, then offers a hard optional
  battle with Persian, Dugtrio, Nidoqueen, Nidoking and Rhydon.
- Three new trainers were added at IDs 743-745.
- The Pewter City Gym is now led by FLINT, a new rock-type Gym Leader
  (trainer ID 746). He says Brock left the Gym to run his lab in Pallet
  Town. The Gym still gives the BOULDERBADGE and TM39. The Gym guide,
  Gym sign, Gym statue, Pewter City NPCs, Route 4 badge talk, Mt. Moon
  talk, Brock fame checker entries and the museum journal were updated.
- The Pallet lab starter line "After PROF. BROCK died" was fixed to
  "After PROF. OAK died".

### Starters
- Fire starter: Chimchar -> Monferno (Lv 14) -> Infernape (Lv 36)
- Water starter: Sobble -> Drizzle (Lv 16) -> Inteleon (Lv 35)
- Grass starter: Bulbasaur -> Ivysaur (Lv 16) -> Venusaur (Lv 32)
- New front/back sprites, icons, footprints, normal palettes and cries.
- Pokedex names, categories, heights, weights, entries and text updated.
- Stats, types, abilities, egg groups, learnsets and TM/HM lists updated.
- Rival picks the type that beats the player's choice:
  Bulbasaur -> rival Chimchar, Sobble -> rival Bulbasaur,
  Chimchar -> rival Sobble.
- Nickname flow and starter scripts are unchanged.

### Story
- Professor Oak's introduction now introduces the legends of Kanto.
- Expanded rival dialogue in Oak's lab and on Route 22.
- Expanded Team Rocket dialogue in Rocket Hideout and Silph Co.
- Town and city signs carry a "legends of Kanto" theme.

### World
- All 425 maps, 120 map connections and 1,294 warps pass static checks.
- No original map layout or warp was removed.

### Battles
- All eight Gym Leaders have stronger teams with better move variety.
- Elite Four members hold items and use improved move sets.
- The Champion's team has held items, stronger moves and an upgraded
  final starter (Inteleon, Venusaur or Infernape, matching the rival's line).
- The Champion rematch teams are unchanged from FireRed.

### Presentation
- ROM header title is `POKEMON LOK`.
- Title screen logo now reads "POKeMON LEGENDS OF KANTO". It replaces the
  old "FIRERED VERSION" text and uses new tiles and a new tilemap under
  `graphics/title_screen/legends/`.
- Credits heading now reads "Pokemon Legends of Kanto Staff" instead of
  "Pokemon FireRed Version Staff".
- All other original graphics, music and sound effects are kept.

## How to build

1. Set up the toolchain as described in `INSTALL.md`. In this workspace the
   toolchain and libraries were extracted to the git-ignored `build/local`
   directory and agbcc was installed to `tools/agbcc`.
2. Run `source build/env.sh` to add the local toolchain to `PATH`.
3. Run `make -j2` from the repository root.
4. The output is `pokefirered.gba` in the repository root.

The build is reproducible: a clean rebuild (removing `build/firered`,
`pokefirered.elf` and `pokefirered.gba`) gives the same SHA1 as the
incremental build.

## Verification

See `docs/testing_report.md` for the full test report.

## Known limitations

- The ROM was NOT tested in an emulator. mGBA could not be installed in the
  build environment (no root access). Gameplay, saves, audio and rendering
  are verified by build and static checks only.
- Chimchar/Monferno/Infernape and Sobble/Drizzle/Inteleon use the old
  Treecko/Torchic species slots (277-282). Old internal symbol names
  (for example `sTreeckoLevelUpLearnset` and the `graphics/pokemon/treecko`
  folder) are kept so indexed tables stay valid. The Pokedex still shows
  the old numbers 252-257 for these slots.
- Shiny palettes for the six new starter forms are locally derived, not
  official artwork.
- Inteleon's base experience yield is capped at 255 because the field is
  an 8-bit value.
- No new maps were added. New areas need emulator testing to rule out
  softlocks, so the world phase focused on integrity checks and text.
- The player still uses the original Red/Leaf overworld and battle
  sprites. New protagonist sprites are not in this build.
- Antonelli and the elderly Giovanni use existing overworld sprites.
- The new title screen logo, Red/Antonelli/Giovanni NPCs and their
  battles, and the new Pewter Gym Leader FLINT battle were not seen in
  an emulator.
