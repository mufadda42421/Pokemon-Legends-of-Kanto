#!/usr/bin/env python3
"""Static consistency checks for POKEMON LEGENDS OF KANTO.

Checks species data, learnsets, evolutions, trainer parties, Pokemon
graphics and map warps/connections.  Prints PASS/FAIL lines and exits
non-zero on any failure.  Read-only: it does not modify any file.
"""
import os
import re
import sys
import glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
errors = []


def fail(msg):
    errors.append(msg)


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace") as f:
        return f.read()


def parse_defines(rel, pattern=r"^#define\s+(\w+)\s+(.+?)\s*(?:/.*)?$"):
    out = {}
    for line in read(rel).splitlines():
        m = re.match(pattern, line)
        if not m:
            continue
        name, val = m.group(1), m.group(2).strip()
        out[name] = val
    return out


def resolve(name, defs, depth=0):
    if depth > 8:
        return None
    val = defs.get(name)
    if val is None:
        return None
    if re.fullmatch(r"-?\d+", val):
        return int(val)
    if re.fullmatch(r"\w+", val):
        return resolve(val, defs, depth + 1)
    # simple arithmetic such as (1 << 8) is left unresolved
    return None


# ---------------------------------------------------------------- species
species_defs = parse_defines("include/constants/species.h")
num_species = resolve("NUM_SPECIES", species_defs)
if num_species is None:
    fail("cannot resolve NUM_SPECIES")
    num_species = 0
species_ids = {}
for name in species_defs:
    if not name.startswith("SPECIES_"):
        continue
    val = resolve(name, species_defs)
    if val is not None and val > 0 and val < num_species:
        species_ids[name] = val
species_by_id = {}
for name, sid in species_ids.items():
    if sid in species_by_id and name != "SPECIES_" + name[8:]:
        # aliases share the same id on purpose; only report 3+ distinct names
        pass
    species_by_id.setdefault(sid, []).append(name)

# duplicate species ids: aliases are allowed only as pure aliases (same value)
species_info = read("src/data/pokemon/species_info.h")
info_entries = re.findall(r"^\s{4}\[(SPECIES_\w+)\]\s*=\s*(?:\{|$)", species_info, re.M)
seen = set()
for s in info_entries:
    if s in seen:
        fail(f"duplicate species_info entry: {s}")
    seen.add(s)
for name, sid in species_ids.items():
    if sid == 0 or name in ("SPECIES_NONE", "SPECIES_EGG"):
        continue
    if name.startswith("SPECIES_OLD_UNOWN"):
        continue
    if name not in species_defs or not re.fullmatch(r"-?\d+", species_defs[name]):
        continue  # alias name, shares the canonical slot entry
    if name not in seen:
        fail(f"species missing from gSpeciesInfo: {name}")

# learnsets
moves_defs = parse_defines("include/constants/moves.h")
moves = {n for n in moves_defs if n.startswith("MOVE_") and resolve(n, moves_defs) is not None}
learnsets = read("src/data/pokemon/level_up_learnsets.h")
ls_blocks = re.findall(
    r"static const u16 s(\w+)LevelUpLearnset\[\]\s*=\s*\{(.*?)\};", learnsets, re.S)
if len(ls_blocks) == 0:
    fail("no learnsets parsed")
for entry in re.finditer(r"LEVEL_UP_MOVE\((\d+),\s*(\w+)\)", learnsets):
    lvl, mv = int(entry.group(1)), entry.group(2)
    if mv not in moves or resolve(mv, moves_defs) == 0:
        fail(f"invalid move in learnset: {mv}")
    if not (1 <= lvl <= 100):
        fail(f"invalid learn level {lvl} for {mv}")
for name, body in ls_blocks:
    if "LEVEL_UP_END" not in body:
        fail(f"learnset {name} missing LEVEL_UP_END")
    if not re.search(r"LEVEL_UP_MOVE", body):
        fail(f"learnset {name} has no moves")

# TM/HM learnsets
tmhm = read("src/data/pokemon/tmhm_learnsets.h")
items_defs = parse_defines("include/constants/items.h")
items = {n for n in items_defs if n.startswith("ITEM_")}
for mv in re.findall(r"TMHM\(([A-Z0-9_]+)\)", tmhm):
    if "ITEM_" + mv not in items:
        fail(f"invalid TM/HM in learnset: {mv}")
if tmhm.count("TMHM_LEARNSET") < 300:
    fail("TM/HM learnset table looks incomplete")
for slot in ("TREECKO", "GROVYLE", "SCEPTILE", "TORCHIC", "COMBUSKEN", "BLAZIKEN"):
    if f"[SPECIES_{slot}]" not in tmhm:
        fail(f"TM/HM learnset missing for starter slot {slot}")

# evolutions
evo = read("src/data/pokemon/evolution.h")
evo_methods = parse_defines("include/constants/pokemon.h")
for m in re.finditer(r"\[(SPECIES_\w+)\]\s*=\s*\{(.*?)\},", evo, re.S):
    src, body = m.group(1), m.group(2)
    if src in ("SPECIES_NONE", "SPECIES_EGG"):
        continue
    if src not in species_ids:
        fail(f"evolution source is not a species: {src}")
    for em in re.finditer(r"\{(EVO_\w+),\s*(\w+),\s*(SPECIES_\w+)\}", body):
        method, param, target = em.groups()
        if target not in species_ids or resolve(target, species_defs) == 0:
            fail(f"invalid evolution target {target} from {src}")
        if method == "EVO_LEVEL":
            if not param.isdigit() or not (1 <= int(param) <= 100):
                fail(f"invalid evolution level {param} from {src}")
        elif method == "EVO_ITEM":
            if param not in parse_defines("include/constants/items.h"):
                fail(f"invalid evolution item {param} from {src}")
        elif method not in ("EVO_TRADE", "EVO_TRADE_ITEM", "EVO_FRIENDSHIP", "EVO_BEAUTY", "EVO_SPECIAL"):
            fail(f"unknown evolution method {method} from {src}")
for slot, name in (("TREECKO", "CHIMCHAR"), ("GROVYLE", "MONFERNO"),
                    ("TORCHIC", "SOBBLE"), ("COMBUSKEN", "DRIZZLE")):
    if not re.search(r"\[SPECIES_" + slot + r"\]\s*=\s*\{\{", evo):
        fail(f"starter evolution missing for {name}")

# ------------------------------------------------------------ trainer parties
tp = read("src/data/trainer_parties.h")
party_blocks = list(re.finditer(
    r"static const struct TrainerMon\w+ (sParty_\w+)\[\]\s*=\s*\{(.*?)\n\};", tp, re.S))
if len(party_blocks) < 100:
    fail(f"too few trainer parties parsed: {len(party_blocks)}")
checked_mons = 0
for m in party_blocks:
    pname, body = m.group(1), m.group(2)
    if "DUMMY_TRAINER" in body:
        continue
    mons = body.count(".species")
    if mons == 0:
        fail(f"trainer party {pname} has no species")
    if mons > 6:
        fail(f"trainer party {pname} has {mons} mons (>6)")
    for mm in re.finditer(r"\.species\s*=\s*(SPECIES_\w+)", body):
        sp_ = mm.group(1)
        if sp_ not in species_ids or resolve(sp_, species_defs) in (0, None):
            fail(f"{pname}: invalid species {sp_}")
        checked_mons += 1
    for mm in re.finditer(r"\.lvl\s*=\s*(\d+)", body):
        lvl = int(mm.group(1))
        if not (1 <= lvl <= 100):
            fail(f"{pname}: invalid level {lvl}")
    for mm in re.finditer(r"\.heldItem\s*=\s*(\w+)", body):
        if mm.group(1) not in items:
            fail(f"{pname}: invalid held item {mm.group(1)}")
    for block in re.finditer(r"\.moves\s*=\s*\{([^}]*)\}", body):
        for mv in re.findall(r"\w+", block.group(1)):
            if mv not in moves:
                fail(f"{pname}: invalid move {mv}")

# ---------------------------------------------------------- pokemon graphics
missing_gfx = []
for name, sid in species_ids.items():
    if name in ("SPECIES_NONE", "SPECIES_EGG") or name.startswith("SPECIES_OLD_UNOWN"):
        continue
    if name in species_defs and not re.fullmatch(r"-?\d+", species_defs[name]):
        continue  # alias name, shares the canonical slot graphics
    if name.startswith("SPECIES_UNOWN_") or name == "SPECIES_UNOWN":
        continue
    short = name[len("SPECIES_"):]
    folder = short.lower()
    base = os.path.join(ROOT, "graphics/pokemon", folder)
    if folder == "castform":
        for f in ("normal/front.png", "normal/back.png", "icon.png", "footprint.png"):
            if not os.path.isfile(os.path.join(base, f)):
                missing_gfx.append(f"graphics/pokemon/{folder}/{f}")
        continue
    for f in ("front.png", "back.png", "icon.png", "footprint.png", "normal.pal", "shiny.pal"):
        if not os.path.isfile(os.path.join(base, f)):
            missing_gfx.append(f"graphics/pokemon/{folder}/{f}")
for f in missing_gfx:
    fail(f"missing Pokemon graphic: {f}")
for table, token in (("front_pic_table.h", "SPECIES_SPRITE"),
                     ("back_pic_table.h", "SPECIES_SPRITE"),
                     ("palette_table.h", "SPECIES_PAL"),
                     ("shiny_palette_table.h", "SPECIES_SHINY_PAL")):
    txt = read("src/data/pokemon_graphics/" + table)
    for name in ("TREECKO", "GROVYLE", "SCEPTILE", "TORCHIC", "COMBUSKEN", "BLAZIKEN",
                 "BULBASAUR", "IVYSAUR", "VENUSAUR"):
        if f"{token}({name}," not in txt:
            fail(f"{table}: missing {token}({name},...)")

cry_dir = os.path.join(ROOT, "sound/direct_sound_samples/cries")
cry_wavs = [f for f in os.listdir(cry_dir) if f.endswith(".wav")] if os.path.isdir(cry_dir) else []
if len(cry_wavs) < 300:
    fail(f"too few cry wav files: {len(cry_wavs)}")
for n in ("treecko", "grovyle", "sceptile", "torchic", "combusken", "blaziken"):
    p = os.path.join(cry_dir, n + ".wav")
    if not os.path.isfile(p):
        fail(f"missing cry: {n}.wav")
    else:
        with open(p, "rb") as fh:
            hdr = fh.read(4)
        if hdr != b"RIFF":
            fail(f"cry is not RIFF WAV: {n}.wav")

# --------------------------------------------------------------- maps/warps
map_groups = read("include/constants/map_groups.h")
map_consts = set(re.findall(r"#define\s+(MAP_\w+)\s+", map_groups))
map_dirs = {d for d in os.listdir(os.path.join(ROOT, "data/maps"))
            if os.path.isdir(os.path.join(ROOT, "data/maps", d))}
warp_count = 0
for inc in glob.glob(os.path.join(ROOT, "data/maps/*/events.inc")):
    mpath = os.path.basename(os.path.dirname(inc))
    txt = open(inc, encoding="utf-8", errors="replace").read()
    for mm in re.finditer(r"warp_def\s+[^,\n]+,\s*[^,\n]+,\s*[^,\n]+,\s*\d+,\s*(MAP_\w+)", txt):
        warp_count += 1
        if mm.group(1) not in map_consts:
            fail(f"{mpath}: warp targets unknown map {mm.group(1)}")
for inc in glob.glob(os.path.join(ROOT, "data/maps/*/connections.inc")):
    mpath = os.path.basename(os.path.dirname(inc))
    txt = open(inc, encoding="utf-8", errors="replace").read()
    for mm in re.finditer(r"connection\s+\w+,\s*-?\d+,\s*(MAP_\w+)", txt):
        if mm.group(1) not in map_consts:
            fail(f"{mpath}: connection targets unknown map {mm.group(1)}")
for mc in ("MAP_PALLET_TOWN", "MAP_VIRIDIAN_CITY", "MAP_PEWTER_CITY", "MAP_CERULEAN_CITY",
           "MAP_VERMILION_CITY", "MAP_CELADON_CITY", "MAP_LAVENDER_TOWN", "MAP_FUCHSIA_CITY",
           "MAP_SAFFRON_CITY", "MAP_CINNABAR_ISLAND", "MAP_INDIGO_PLATEAU_EXTERIOR"):
    if mc not in map_consts:
        fail(f"missing required map constant {mc}")

# ------------------------------------------------------------ starter logic
lab = read("data/maps/PalletTown_ProfessorOaksLab/scripts.inc")
starter_blocks = {
    "Bulbasaur": ("LOCALID_CHARMANDER_BALL", "BULBASAUR", "CHIMCHAR"),
    "Squirtle": ("LOCALID_BULBASAUR_BALL", "SOBBLE", "BULBASAUR"),
    "Charmander": ("LOCALID_SQUIRTLE_BALL", "CHIMCHAR", "SOBBLE"),
}
for ball, (rival_id, player_sp, rival_sp) in starter_blocks.items():
    m = re.search(r"PalletTown_ProfessorOaksLab_EventScript_" + ball + r"Ball::(.*?)\n\n", lab, re.S)
    if not m:
        fail(f"starter script {ball}Ball not found")
        continue
    body = m.group(1)
    if f"PLAYER_STARTER_SPECIES, SPECIES_{player_sp}" not in body:
        fail(f"starter {ball}: player species is not {player_sp}")
    if f"RIVAL_STARTER_SPECIES, SPECIES_{rival_sp}" not in body:
        fail(f"starter {ball}: rival species is not {rival_sp}")
    if f"RIVAL_STARTER_ID, {rival_id}" not in body:
        fail(f"starter {ball}: rival ball id is not {rival_id}")
# Rival battle parties must hold the rival species selected in the lab.
for short, sp_ in (("Squirtle", "SOBBLE"), ("Bulbasaur", "BULBASAUR"), ("Charmander", "CHIMCHAR")):
    m = re.search(r"sParty_RivalOaksLab" + short + r"\[\] = \{(.*?)\n\};", tp, re.S)
    if not m or f"SPECIES_{sp_}" not in m.group(1):
        fail(f"rival lab party {short} does not use {sp_}")

# ------------------------------------------------------------ world checks
import json
layouts_raw = read("data/layouts/layouts.json").strip()
layouts_data = json.loads(layouts_raw)
layout_ids = {l["id"] for l in layouts_data["layouts"] if "id" in l}
for l in layouts_data["layouts"]:
    if "id" not in l:
        continue
    for key in ("border_filepath", "blockdata_filepath"):
        if not os.path.isfile(os.path.join(ROOT, l[key])):
            fail(f"layout {l['id']}: missing file {l[key]}")
song_consts = set(re.findall(r"#define\s+(MUS_\w+)\s", read("include/constants/songs.h")))
mapsec_consts = set(re.findall(r"\b(MAPSEC_\w+)\b", read("include/constants/region_map_sections.h")))
map_jsons = {}
for d in sorted(map_dirs):
    base = os.path.join(ROOT, "data/maps", d)
    for f in ("map.json", "header.inc", "events.inc", "scripts.inc"):
        if not os.path.isfile(os.path.join(base, f)):
            fail(f"map {d}: missing {f}")
    try:
        with open(os.path.join(base, "map.json"), encoding="utf-8") as fh:
            mj = json.load(fh)
    except Exception as e:
        fail(f"map {d}: invalid map.json: {e}")
        continue
    map_jsons[d] = mj
    if mj.get("id") not in map_consts:
        fail(f"map {d}: id {mj.get('id')} not in map_groups.h")
    if mj.get("layout") not in layout_ids:
        fail(f"map {d}: unknown layout {mj.get('layout')}")
    if mj.get("music") not in song_consts:
        fail(f"map {d}: unknown music {mj.get('music')}")
    if mj.get("region_map_section") not in mapsec_consts:
        fail(f"map {d}: unknown map section {mj.get('region_map_section')}")

conn_count = 0
warp_links = 0
for d, mj in map_jsons.items():
    for c in (mj.get("connections") or []):
        conn_count += 1
        target = c.get("map")
        tdir = next((t for t, tm in map_jsons.items() if tm.get("id") == target), None)
        if tdir is None:
            fail(f"map {d}: connection to unknown map {target}")
            continue
        back = [b for b in (map_jsons[tdir].get("connections") or []) if b.get("map") == mj.get("id")]
        # Known original FireRed exceptions: Saffron City connects to
        # Route 5-8 through gate buildings (one-way map connections), and
        # the Prototype_SeviiIsle maps are unused leftovers.
        allowed_oneway = d.startswith("Prototype_") or (
            d == "SaffronCity" and target in ("MAP_ROUTE5", "MAP_ROUTE6", "MAP_ROUTE7", "MAP_ROUTE8"))
        if not back and not allowed_oneway:
            fail(f"map {d}: connection to {target} is not reciprocal")
    for w in (mj.get("warp_events") or []):
        warp_links += 1
        target = w.get("dest_map")
        if target == "MAP_DYNAMIC":
            continue
        tdir = next((t for t, tm in map_jsons.items() if tm.get("id") == target), None)
        if tdir is None:
            fail(f"map {d}: warp to unknown map {target}")
            continue
        twarps = (map_jsons[tdir].get("warp_events") or [])
        try:
            wid = int(w.get("dest_warp_id", "1"))
        except ValueError:
            fail(f"map {d}: invalid dest_warp_id {w.get('dest_warp_id')}")
            continue
        if not (0 <= wid < len(twarps)):
            fail(f"map {d}: warp {w.get('dest_warp_id')} -> {target} has only {len(twarps)} warps")
print(f"map json: {len(map_jsons)} maps, {conn_count} connections, {warp_links} warps")

# ------------------------------------------------------------ story NPCs
opp_txt = read("include/constants/opponents.h")
num_trainers = resolve("NUM_TRAINERS", parse_defines("include/constants/opponents.h"))
max_trainers = resolve("MAX_TRAINERS_COUNT", parse_defines("include/constants/opponents.h"))
if num_trainers is None or max_trainers is None or num_trainers > max_trainers:
    fail("NUM_TRAINERS is missing or larger than MAX_TRAINERS_COUNT")
trainers_txt = read("src/data/trainers.h")
story_npcs = [
    ("ViridianCity", "OBJ_EVENT_GFX_ROCKET_M", "ViridianCity_EventScript_Antonelli",
     "TRAINER_ROCKET_EXEC_ANTONELLI", "RocketExecAntonelli"),
    ("ViridianCity", "OBJ_EVENT_GFX_GIOVANNI", "ViridianCity_EventScript_ElderGiovanni",
     "TRAINER_ELDER_GIOVANNI", "ElderGiovanni"),
    ("CeruleanCity", "OBJ_EVENT_GFX_RED_NORMAL", "CeruleanCity_EventScript_Red",
     "TRAINER_RED_KANTO", "RedKanto"),
]
for mp, gfx, script, trainer, party in story_npcs:
    if f"#define {trainer} " not in opp_txt:
        fail(f"story trainer constant missing: {trainer}")
    if f"[{trainer}]" not in trainers_txt or f"sParty_{party}" not in trainers_txt:
        fail(f"trainer table entry missing: {trainer}")
    if f"sParty_{party}[]" not in tp:
        fail(f"trainer party missing: sParty_{party}")
    mj = map_jsons.get(mp)
    if not mj or not any(o.get("graphics_id") == gfx and o.get("script") == script
                         for o in mj.get("object_events", [])):
        fail(f"{mp}: story NPC {script} is not placed in map.json")
    sc = read(f"data/maps/{mp}/scripts.inc")
    if f"{script}::" not in sc:
        fail(f"{mp}: script {script} not defined")
    if f"trainerbattle_single {trainer}" not in sc:
        fail(f"{mp}: {script} does not start battle with {trainer}")

# ----------------------------------------------------- Pewter Gym leader
# Brock moved to the Pallet Town lab, so the Gym is now led by Flint.
gym_map = map_jsons.get("PewterCity_Gym", {})
gym_objs = gym_map.get("object_events", [])
if any(o.get("graphics_id") == "OBJ_EVENT_GFX_BROCK" for o in gym_objs):
    fail("PewterCity_Gym: Brock is still placed in the Gym")
if not any(o.get("graphics_id") == "OBJ_EVENT_GFX_HIKER"
           and o.get("script") == "PewterCity_Gym_EventScript_Flint"
           and o.get("x") == 6 and o.get("y") == 5 for o in gym_objs):
    fail("PewterCity_Gym: new leader Flint is not placed at (6,5)")
if "#define TRAINER_LEADER_FLINT " not in opp_txt:
    fail("Pewter gym trainer constant missing: TRAINER_LEADER_FLINT")
if "[TRAINER_LEADER_FLINT]" not in trainers_txt or "sParty_LeaderFlint" not in trainers_txt:
    fail("trainer table entry missing: TRAINER_LEADER_FLINT")
if "sParty_LeaderFlint[]" not in tp:
    fail("trainer party missing: sParty_LeaderFlint")
gym_sc = read("data/maps/PewterCity_Gym/scripts.inc")
gym_txt = read("data/maps/PewterCity_Gym/text.inc")
pewter_txt = read("data/maps/PewterCity/text.inc")
for snippet in ("PewterCity_Gym_EventScript_Flint::",
                "trainerbattle_single TRAINER_LEADER_FLINT",
                "setflag FLAG_DEFEATED_BROCK",
                "setflag FLAG_BADGE01_GET",
                "setvar VAR_MAP_SCENE_PEWTER_CITY, 1",
                "set_gym_trainers 1",
                "giveitem_msg PewterCity_Gym_Text_ReceivedTM39FromFlint, ITEM_TM39",
                "setflag FLAG_GOT_TM39_FROM_BROCK"):
    if snippet not in gym_sc:
        fail(f"PewterCity_Gym scripts: missing '{snippet}'")
if "TRAINER_LEADER_BROCK" in gym_sc or "EventScript_Brock" in gym_sc:
    fail("PewterCity_Gym scripts: still references Brock as the Gym Leader")
for bad in ("LEADER: BROCK", "from BROCK"):
    if bad in gym_txt:
        fail(f"PewterCity_Gym text: still says '{bad}'")
for need in ("LEADER: FLINT", "from FLINT"):
    if need not in gym_txt:
        fail(f"PewterCity_Gym text: missing '{need}'")
for need in ("LEADER: FLINT", "go take on FLINT", "FLINT's looking"):
    if need not in pewter_txt:
        fail(f"PewterCity text: missing '{need}'")


def check_text_width(rel):
    for lineno, line in enumerate(read(rel).splitlines(), 1):
        m = re.match(r'\s*\.string\s+"(.*)"\s*$', line)
        if not m:
            continue
        s = m.group(1).replace('\\n', '\n').replace('\\l', '\n').replace('\\p', '\n')
        for part in s.split('\n'):
            part = re.sub(r'\{[^}]*\}', '', part).replace('\\"', '"')
            if len(part) > 36:
                fail(f"{rel}:{lineno}: line is {len(part)} chars (>36): {part!r}")


for rel in ("data/maps/PewterCity_Gym/text.inc", "data/maps/PewterCity/text.inc",
            "data/maps/Route4/text.inc", "data/maps/MtMoon_1F/text.inc"):
    check_text_width(rel)

# ------------------------------------------------------------ title and naming
for rel in ("graphics/title_screen/legends/game_title_logo.png",
            "graphics/title_screen/legends/game_title_logo.bin"):
    if not os.path.isfile(os.path.join(ROOT, rel)):
        fail(f"missing title logo asset: {rel}")
gfx_c = read("src/graphics.c")
for ext in ("gbapal", "8bpp.lz", "bin.lz"):
    if f"graphics/title_screen/legends/game_title_logo.{ext}" not in gfx_c:
        fail(f"graphics.c does not use Legends of Kanto title logo {ext}")
strings_c = read("src/strings.c")
if "Pokémon Legends of Kanto\\nStaff" not in strings_c:
    fail("credits staff title does not say Legends of Kanto")
if "Pokémon FireRed Version" in strings_c:
    fail("credits still contain the FireRed title")

# ------------------------------------------------------------------- report
total_ok = not errors
print(f"species: {len(species_ids)} names, {num_species} slots")
print(f"learnsets: {len(ls_blocks)} tables")
print(f"trainer parties: {len(party_blocks)} blocks, {checked_mons} mons")
print(f"map warps checked: {warp_count}")
print(f"trainers: {num_trainers} ids, {len(story_npcs)} story NPC encounters")
print("pewter gym: leader FLINT placed, badge/TM39 flow intact")
if total_ok:
    print("ALL CHECKS PASSED")
    sys.exit(0)
print(f"FAILED: {len(errors)} issue(s)")
for e in errors[:80]:
    print(" - " + e)
if len(errors) > 80:
    print(f" ... and {len(errors) - 80} more")
sys.exit(1)
