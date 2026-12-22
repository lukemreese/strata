#!/usr/bin/env python3
"""Generate Strata map layouts and map headers from the package tools/strata/maps/.

Usage (from the repo root):
  python3 tools/strata/gen_maps.py [--render DIR]

Each Strata map's layout is cut from a hand-made stock map with a matching
terrain and tileset (a placeholder until Strata has its own tilesets), then
patched to remove anything man-made. Writes, for every map in the maps package:
  data/layouts/<Name>/map.bin, border.bin   (if the map has a `crop`)
  data/layouts/layouts.json                 layout entry
  data/maps/<Name>/map.json                 header, connections and events
  data/maps/map_groups.json                 membership of gMapGroup_Strata
  src/data/region_map/region_map_sections.json   MAPSEC entries
  src/data/heal_locations.json              HEAL_LOCATION entries
  src/data/wild_encounters.json             wild encounters of maps with `encounters`
  src/data/strata_map_eras.h                each map's era, habitat and light (sStrataMapInfo)
  src/data/strata_webs.h, strata_tracks.h   food webs and trackways (`web=`, `track=`)
  include/constants/strata_maps.h           arrival points
Forage spots (`forage`) become hidden-item bg events or item-ball objects, appended
after the map's own events, with temp flags (see maps/common.py).
Map scripts (data/maps/<Name>/scripts.inc) are written by hand and never touched.
With --render, also draws every generated layout to DIR/<Name>.png.
"""

import json
import os
import re
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.dirname(__file__))
from maps import (  # noqa: E402
    FORAGE_FLAGS, HABITATS, HEAL_LOCATIONS, LIGHTS, MAPS, MAP_SECTIONS, SECRET_BASE_SWAPS, forage_events, track_objects,
)
import maprender  # noqa: E402

GROUP = "gMapGroup_Strata"
SIGNPOST_METATILES = (0x003, 0x01B)   # General: the blue route sign and the wooden signpost


def path(*parts):
    return os.path.join(ROOT, *parts)


def load_json(rel):
    with open(path(rel)) as f:
        return json.load(f)


def save_json(rel, data):
    with open(path(rel), "w") as f:
        f.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def read_blocks(layout):
    w, h = layout["width"], layout["height"]
    data = open(path(layout["blockdata_filepath"]), "rb").read()
    blocks = list(struct.unpack(f"<{w * h}H", data))
    return [blocks[y * w:(y + 1) * w] for y in range(h)]


def build_layout(m, layouts_by_id):
    """Crops and patches the source layout. Returns (layout entry, rows)."""
    src = layouts_by_id[m["crop"]["from"]]
    rows = read_blocks(src)
    x0, y0, w, h = m["crop"]["rect"]
    out = [row[x0:x0 + w] for row in rows[y0:y0 + h]]
    if "pad" in m:
        # Extra columns or rows on one side, so a joined neighbour with other tilesets sees only
        # primary-tileset metatiles near the border (seams.py): at(x, y) names the block of the
        # layout `from` (same primary tileset) for each tile of the pad. Patches and events use
        # the padded map's coordinates.
        pad = m["pad"]
        source = read_blocks(layouts_by_id[pad["from"]])
        side, n = pad["side"], pad["size"]
        pw, ph = (n, h) if side in ("left", "right") else (w, n)
        extra = [[source[sy][sx] for sx, sy in (pad["at"](x, y) for x in range(pw))] for y in range(ph)]
        if side in ("left", "right"):
            out = [a + b if side == "left" else b + a for a, b in zip(extra, out)]
        else:
            out = extra + out if side == "up" else out + extra
        w, h = len(out[0]), len(out)
    for patch in m.get("patches", []):
        # Fill a rect (in the new map's coordinates) with a block. Where it comes from:
        #   like=(sx, sy)      the block of the SOURCE layout at (sx, sy): metatile,
        #                      collision and elevation (no metatile IDs hard-coded);
        #   same_as=(x, y)     the block of the map being built, at (x, y), as patched so
        #                      far (nicer than `like` when the source has a good tile nearby);
        #   metatile=0x2A3     a raw metatile ID, with `collision` (default 0, passable) and
        #                      `elevation` (default: keep each target block's elevation).
        #   tiles=[[a, b], [c, d]] with at=(x, y) instead of rect: a grid of raw metatiles
        #                      (same `collision` and `elevation` options).
        #   swap={old: new}    other metatiles for some in the rect, blocks otherwise unchanged.
        if "tiles" in patch:
            px, py = patch["at"]
            for dy, trow in enumerate(patch["tiles"]):
                for dx, tile in enumerate(trow):
                    elev = patch["elevation"] if "elevation" in patch else out[py + dy][px + dx] >> 12
                    out[py + dy][px + dx] = tile | (patch.get("collision", 0) << 10) | (elev << 12)
            continue
        px, py, pw, ph = patch["rect"]
        if "swap" in patch:  # {old: new} metatiles inside the rect, keeping collision and elevation
            for y in range(py, py + ph):
                for x in range(px, px + pw):
                    out[y][x] = patch["swap"].get(out[y][x] & 0x3FF, out[y][x] & 0x3FF) | (out[y][x] & 0xFC00)
            continue
        if "like" in patch:
            sx, sy = patch["like"]
            block = rows[sy][sx]
        elif "same_as" in patch:
            sx, sy = patch["same_as"]
            block = out[sy][sx]
        else:
            block = None
        for y in range(py, py + ph):
            for x in range(px, px + pw):
                if block is not None:
                    out[y][x] = block
                else:
                    elev = patch["elevation"] if "elevation" in patch else out[y][x] >> 12
                    out[y][x] = patch["metatile"] | (patch.get("collision", 0) << 10) | (elev << 12)
    # Metatile swaps: every block showing metatile `old` shows `new` instead, keeping its
    # collision and elevation; a (new, collision) tuple sets the collision too. The global
    # table removes Hoenn secret-base entrances, which are interactive.
    swaps = dict(SECRET_BASE_SWAPS)
    swaps.update(m.get("swap", {}))
    if swaps:
        for row in out:
            for x, block in enumerate(row):
                new = swaps.get(block & 0x3FF)
                if new is None:
                    continue
                collision = (block >> 10) & 3
                if isinstance(new, tuple):
                    new, collision = new
                row[x] = new | (collision << 10) | (block & 0xF000)
    # Stock signposts that carry no sign event are dead props: draw the ground instead,
    # copied from the first walkable neighbour.
    signs = {(e["x"], e["y"]) for e in m.get("bgs", [])}
    for y, row in enumerate(out):
        for x, block in enumerate(row):
            if (block & 0x3FF) not in SIGNPOST_METATILES or (x, y) in signs:
                continue
            around = [out[ny][nx] for ny in range(y - 1, y + 2) for nx in range(x - 1, x + 2)
                      if 0 <= ny < len(out) and 0 <= nx < len(row) and (nx, ny) != (x, y)]
            ground = [b for b in around if not (b >> 10) & 3 and (b & 0x3FF) not in SIGNPOST_METATILES]
            if ground:
                row[x] = max(ground, key=ground.count)
    name = m["name"]
    os.makedirs(path("data/layouts", name), exist_ok=True)
    with open(path("data/layouts", name, "map.bin"), "wb") as f:
        f.write(struct.pack(f"<{w * h}H", *[b for row in out for b in row]))
    with open(path(src["border_filepath"]), "rb") as f:
        border = f.read()
    with open(path("data/layouts", name, "border.bin"), "wb") as f:
        f.write(border)
    # Era variants reuse a crop with palette-variant tilesets (gen_tilesets.py).
    primary, secondary = m["crop"].get("tilesets", (src["primary_tileset"], src["secondary_tileset"]))
    entry = {
        "id": layout_id(m),
        "name": f"{name}_Layout",
        "width": w,
        "height": h,
        "primary_tileset": primary,
        "secondary_tileset": secondary,
        "border_filepath": f"data/layouts/{name}/border.bin",
        "blockdata_filepath": f"data/layouts/{name}/map.bin",
        "layout_version": "emerald",
    }
    return entry, out


def layout_id(m):
    return m.get("layout") or "LAYOUT_" + map_const(m)[len("MAP_"):]


def map_const(m):
    return m["id"]


def resolve_elevations(m, rows):
    """Coord triggers only fire when their elevation matches the tile's, so a
    trigger with elevation None takes the elevation of the block under it. Object
    events with elevation None (forage item balls) do the same."""
    for event in m.get("coords", []) + m["_forage_objects"]:
        if event["elevation"] is None:
            event["elevation"] = rows[event["y"]][event["x"]] >> 12


def prepare_forage(m):
    """Turns `forage` into events (m["_forage_bgs"], m["_forage_objects"]) and checks
    that the map's script leaves the forage flags alone."""
    m["_forage_bgs"], m["_forage_objects"] = forage_events(m)
    m["_forage_objects"] += track_objects(m)
    if not m.get("forage"):
        return
    scripts = path("data/maps", m["name"], "scripts.inc")
    if os.path.exists(scripts):
        text = open(scripts).read()
        used = sorted(f for f in FORAGE_FLAGS if re.search(rf"\b{f}\b", text))
        if used:
            sys.exit(f"{m['name']}: scripts.inc uses {', '.join(used)}, reserved for forage on this map")


def build_header(m):
    header = {
        "id": m["id"],
        "name": m["name"],
        "layout": layout_id(m),
        "music": m["music"],
        "region": "REGION_HOENN",
        "region_map_section": m["mapsec"],
        "requires_flash": False,
        "weather": m.get("weather", "WEATHER_NONE"),
        "map_type": m["map_type"],
        "allow_cycling": m["map_type"] != "MAP_TYPE_INDOOR",
        "allow_escaping": False,
        "allow_running": m["map_type"] != "MAP_TYPE_INDOOR",
        "show_map_name": m["map_type"] != "MAP_TYPE_INDOOR",
        "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
        "connections": m.get("connections") or None,
        "object_events": m.get("objects", []) + m["_forage_objects"],
        "warp_events": m.get("warps", []),
        "coord_events": m.get("coords", []),
        "bg_events": m.get("bgs", []) + m["_forage_bgs"],
    }
    return header


ENCOUNTER_RATES = {"land_mons": 20, "water_mons": 4, "rock_smash_mons": 20, "fishing_mons": 30}


def update_encounters():
    data = load_json("src/data/wild_encounters.json")
    group = next(g for g in data["wild_encounter_groups"] if g["label"] == "gWildMonHeaders")
    strata_maps = {m["id"] for m in MAPS}
    group["encounters"] = [e for e in group["encounters"] if e.get("map") not in strata_maps]
    for m in MAPS:
        if "encounters" not in m:
            continue
        entry = {"map": m["id"], "base_label": "g" + m["name"]}
        for kind, slots in m["encounters"].items():
            entry[kind] = {"encounter_rate": ENCOUNTER_RATES[kind], "mons": slots}
        group["encounters"].append(entry)
    save_json("src/data/wild_encounters.json", data)


def update_heal_locations():
    data = load_json("src/data/heal_locations.json")
    ours = {h["id"] for h in HEAL_LOCATIONS}
    data["heal_locations"] = [h for h in data["heal_locations"] if h["id"] not in ours] + HEAL_LOCATIONS
    save_json("src/data/heal_locations.json", data)


GENERATED = "// DO NOT MODIFY: generated by tools/strata/gen_maps.py from tools/strata/maps/\n"


def write_arrivals():
    """Where the rig drops the player in each act's map, for `warp` in scripts."""
    lines = [GENERATED, "#ifndef GUARD_CONSTANTS_STRATA_MAPS_H", "#define GUARD_CONSTANTS_STRATA_MAPS_H", ""]
    for m in MAPS:
        if "arrival" in m:
            name = m["id"][len("MAP_STRATA_"):]
            lines.append(f"#define STRATA_ARRIVAL_{name} {m['arrival'][0]}, {m['arrival'][1]}")
    lines += ["", "#endif // GUARD_CONSTANTS_STRATA_MAPS_H"]
    with open(path("include/constants/strata_maps.h"), "w") as f:
        f.write("\n".join(lines) + "\n")


# The popup age line of each era: shorter than the rig's layer name (Strata_GetLayerName), which is
# too wide for the 80 px popup plate. A map's own `age=` wins over these.
ERA_POPUP_AGE = {
    "ERA_HELL_CREEK": "Hell Creek, 66.04 Ma",
    "ERA_IMPACT_WINTER": "Tullock Fm, +1 yr",
    "ERA_CORRAL_BLUFFS": "Denver Fm, ~65.5 Ma",
    "ERA_BIGHORN_PETM": "Willwood Fm, 56 Ma",
    "ERA_GREEN_RIVER": "Green River, 50 Ma",
    "ERA_WHITE_RIVER": "Brule Fm, 32 Ma",
    "ERA_ASHFALL": "Ashfall, 11.9 Ma",
    "ERA_TRAP_CAVE": "Trap Cave, 20 ka",
}


def write_map_info():
    """Every Strata map's era (ERA_COUNT: none), habitat and light, for src/strata_map.c."""
    lines = [GENERATED, "// struct StrataMapInfo: include/strata_map.h",
             "static const struct StrataMapInfo sStrataMapInfo[] =", "{"]
    for m in MAPS:
        era = m.get("era", "ERA_COUNT")
        text = m.get("age") or ERA_POPUP_AGE.get(era)
        age = f'COMPOUND_STRING("{text}")' if text else "NULL"
        lines.append(f"    {{ {m['id']}, {era}, {HABITATS[m.get('habitat')]}, {LIGHTS[m.get('light', 'dns')]}, {age} }},")
    lines.append("};")
    with open(path("src/data/strata_map_eras.h"), "w") as f:
        f.write("\n".join(lines) + "\n")


def write_webs_and_tracks():
    """`web=` and `track=` for src/strata_web.c and src/strata_tracks.c. The web's index is its slot
    in the save (a food web's state is short-lived, so a changed order does no lasting harm)."""
    webs = [GENERATED, "static const struct StrataWeb sStrataWebs[] =", "{"]
    tracks = [GENERATED, "static const struct StrataTrackway sStrataTrackways[] =", "{"]
    for m in MAPS:
        if "web" in m:
            webs.append(f"    {{ {m['id']}, SPECIES_{m['web']['lull']}, SPECIES_{m['web']['boom']} }},")
        if "track" in m:
            t = m["track"]
            strides, speeds = zip(*t["gaits"])
            tracks.append(f"    {{ {m['id']}, SPECIES_{t['species']}, {t['level']}, {t['print_cm']}, {t['hip_cm']}, "
                          f"{{ {', '.join(map(str, strides))} }}, {{ {', '.join(map(str, speeds))} }} }},")
    for name, lines in (("strata_webs.h", webs), ("strata_tracks.h", tracks)):
        with open(path(f"src/data/{name}"), "w") as f:
            f.write("\n".join(lines + ["};"]) + "\n")


def emerald_object_graphics():
    """OBJ_EVENT_GFX_* ids that have graphics in this (Emerald) build.

    Entries inside `#if IS_FRLG` blocks of the pointer table are NULL here, and a
    NULL graphics info reads garbage every frame and can crash on a field reload.
    """
    src = open(path("src/data/object_events/object_event_graphics_info_pointers.h")).read()
    valid, stack = set(), []
    for line in src.splitlines():
        s = line.strip()
        if s.startswith("#if"):
            stack.append("IS_FRLG" in s)
        elif s.startswith("#else") and stack:
            stack[-1] = not stack[-1] if stack[-1] else stack[-1]
        elif s.startswith("#endif") and stack:
            stack.pop()
        else:
            m = re.match(r"\[(OBJ_EVENT_GFX_\w+)\]", s)
            if m and not any(stack):
                valid.add(m.group(1))
    return valid


def check_object_graphics(maps, strata_species):
    """Fail on object graphics that would be NULL or a stock Pokemon in the game build."""
    valid = emerald_object_graphics()
    errors = []
    for m in maps:
        for o in m.get("objects", []):
            g = o["graphics_id"]
            sp = re.fullmatch(r"OBJ_EVENT_GFX_SPECIES\((\w+)\)", g)
            if sp:
                if sp.group(1) not in strata_species:
                    errors.append(f"{m['name']}: {g} is a stock species (disabled in the game build); use a Strata species")
            elif g not in valid:
                errors.append(f"{m['name']}: {g} has no graphics in the Emerald build (FRLG-only or unknown)")
    if errors:
        sys.exit("Bad object graphics:\n  " + "\n  ".join(errors))


def strata_species_consts():
    """Names usable in OBJ_EVENT_GFX_SPECIES(): every species in tools/strata/roster."""
    sys.path.insert(0, path("tools/strata"))
    from roster import SPECIES
    return {(sp.get("const") or sp["name"]).upper() for sp in SPECIES}


def main():
    render_dir = sys.argv[sys.argv.index("--render") + 1] if "--render" in sys.argv else None

    for m in MAPS:
        prepare_forage(m)
    check_object_graphics(MAPS, strata_species_consts())
    layouts = load_json("data/layouts/layouts.json")
    by_id = {l["id"]: l for l in layouts["layouts"] if "id" in l}
    for m in MAPS:
        if "crop" not in m:
            continue
        entry, rows = build_layout(m, by_id)
        resolve_elevations(m, rows)
        if entry["id"] in by_id:
            idx = layouts["layouts"].index(by_id[entry["id"]])
            layouts["layouts"][idx] = entry
        else:
            layouts["layouts"].append(entry)
        by_id[entry["id"]] = entry
    save_json("data/layouts/layouts.json", layouts)

    groups = load_json("data/maps/map_groups.json")
    if GROUP not in groups:
        groups["group_order"].append(GROUP)
    groups[GROUP] = [m["name"] for m in MAPS]
    save_json("data/maps/map_groups.json", groups)

    for m in MAPS:
        os.makedirs(path("data/maps", m["name"]), exist_ok=True)
        save_json(f"data/maps/{m['name']}/map.json", build_header(m))
        scripts = path("data/maps", m["name"], "scripts.inc")
        if not os.path.exists(scripts):
            with open(scripts, "w") as f:
                f.write(f"{m['name']}_MapScripts::\n\t.byte 0\n")

    sections = load_json("src/data/region_map/region_map_sections.json")
    existing = {s["id"] for s in sections["map_sections"]}
    for sid, name in MAP_SECTIONS:
        if sid not in existing:
            sections["map_sections"].append({"id": sid, "name": name})
    save_json("src/data/region_map/region_map_sections.json", sections)

    update_encounters()
    update_heal_locations()
    write_arrivals()
    write_map_info()
    write_webs_and_tracks()

    if render_dir:
        os.makedirs(render_dir, exist_ok=True)
        for m in MAPS:
            if "crop" in m:
                maprender.render_map(layout_id(m), os.path.join(render_dir, f"{m['name']}.png"),
                                     show_collision="--collision" in sys.argv)
                print("rendered", m["name"])


if __name__ == "__main__":
    main()
