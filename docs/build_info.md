# POKEMON LEGENDS OF KANTO - Build Information

## Toolchain used in this workspace

- Host: Linux cloud workspace (x86_64)
- Compiler: `tools/agbcc/bin/agbcc` built from the repository's agbcc source
- Cross tools: `binutils-arm-none-eabi` 2.42 (local copy in `build/local`)
- Host libraries (local copy in `build/local`): libpng, zlib, libzstd
- Build command: `source build/env.sh && make -j2`

`build/local` and `tools/agbcc` are ignored by Git. They are build
dependencies and are not part of the source commit. See `INSTALL.md` for
the upstream setup instructions and `docs/release_notes.md` for the
workspace specific steps.

## Output

- File: `pokefirered.gba` (ignored by Git)
- Size: 16,777,216 bytes
- SHA1: `142333622da5cee3bdf0cfed9836cd53969b74a4`
- Header title: `POKEMON LOK`
- Game code: `BPRE`
- Maker code: `01`
- Revision: 0
- Save type: Flash 1M (`FLASH1M_V103` library string present)

## Source control

- Branch: `freebuff/b8a8ffd8805790005734532a`
- Phase commits:
  1. Baseline verified (upstream tree)
  2. `9f0cab2d0` Replace starter lines with Chimchar and Sobble families
  3. `1ff2693e1` Add static game consistency checker and bug log
  4. `4cd207e0e` Expand story dialogue for Kanto legends, rival and Team Rocket
  5. `dfffcd645` Verify world maps, warps and connections; add Kanto legends sign text
  6. `b72ef3160` Improve Gym Leader, Elite Four and Champion teams
  7. `2eb7e2c6a` Set ROM header title to POKEMON LOK

## Reproducing the ROM

```
source build/env.sh
rm -rf build/firered pokefirered.elf pokefirered.gba
make -j2
python3 tools/verify_game.py
python3 tools/check_rom.py
```

The resulting SHA1 must match the value above.
