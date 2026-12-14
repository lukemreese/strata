#!/usr/bin/env python3
"""Generate the region map of the American West (the wall map in the Field Station).

Usage (from the repo root):  python3 tools/strata/gen_region_map.py [--preview FILE.png]

The map is drawn from lon/lat data: state lines and rivers from west_geo.py, the sites from
SITES below. The projection is linear (plate carree, slightly wide). The cursor moves in
8x8-pixel cells, so a site's marker is drawn in the middle of the cell its coordinates fall
in, and places that fall in one cell share that cell's site name (SHARES).

Writes:
  graphics/pokenav/region_map/map_west.png, .bin, .pal   the screen (8bpp tiles, affine tilemap)
  graphics/pokenav/region_map/map_west_1..8.pal          its colours for the layer of each act
  src/data/region_map/region_map_layout_west.h           which MAPSEC each cell names
  src/data/region_map/region_map_sections.json           x/y of every Strata section
  data/tilesets/secondary/lab/{tiles.png,metatiles.bin,metatile_attributes.bin}
                                                         the wall map's metatiles (WALL_*)
Run it after gen_maps.py, which adds new sections to region_map_sections.json. The game side
is REGION_MAP_WEST in src/region_map.c; the test is test/strata_region_map.c.
With --preview, also draws the 240x160 screen to FILE.png.
"""

import json
import os
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_title import write_indexed_png  # noqa: E402
from maprender import read_png, write_png  # noqa: E402
from maps import MAP_SECTIONS  # noqa: E402
import west_geo  # noqa: E402

W, H = 240, 160
# The cursor's grid (src/region_map.c): 28x15 cells, the first at tile (1, 2).
GRID_W, GRID_H, GRID_X, GRID_Y = 28, 15, 1, 2

# Projection. The origin is chosen so that cell edges run between neighbouring sites:
# lon -108.70 falls on x = 80 (Bighorn Basin | Natural Trap Cave) and lat 45.02 on y = 56
# (the Pryors | Natural Trap Cave).
X_PER_DEG, Y_PER_DEG = 9.52, 10.0


def project(lon, lat):
    return 80 + (lon + 108.70) * X_PER_DEG, 56 + (45.02 - lat) * Y_PER_DEG


# --- Sites -------------------------------------------------------------------------------
# section -> (lon, lat, main). `main` marks an act's main place (a large marker). PBDB is the
# Paleobiology Database, paleobiodb.org/data1.2/colls/single.json?id=col:N&show=loc.
SITES = {
    # Hub, Acts 1 and 2. APPROXIMATE: the camp is invented, in the Hell Creek country north of
    # Jordan. Placed at Hell Creek State Park, 47.617, -106.892:
    # https://en.wikipedia.org/wiki/Hell_Creek_State_Park (PBDB col:57914, Brownie Butte,
    # Hell Creek: 47.60, -107.00)
    "MAPSEC_STRATA_FIELD_CAMP": (-106.892, 47.617, True),
    # Jordan, Garfield County, Montana: https://en.wikipedia.org/wiki/Jordan,_Montana
    "MAPSEC_STRATA_JORDAN": (-106.910, 47.321, False),
    # Act 3. Corral Bluffs, El Paso County, Colorado: https://en.wikipedia.org/wiki/Corral_Bluffs
    # (PBDB col:14677 rounds it to 38.8, -104.8)
    "MAPSEC_STRATA_CORRAL_BLUFFS": (-104.589, 38.863, True),
    # Act 4. The Willwood Formation in the northern Bighorn Basin, Park County, Wyoming:
    # PBDB col:75868, 44.783, -108.950
    "MAPSEC_STRATA_BIGHORN": (-108.950, 44.783, True),
    # Act 5. Bridger Formation, Bridger Basin, Uinta County, Wyoming: PBDB col:176716
    # (Church Buttes), 41.20, -110.10
    "MAPSEC_STRATA_BRIDGER_SHORE": (-110.100, 41.200, True),
    # Fossil Butte National Monument (Fossil Lake), Lincoln County, Wyoming: PBDB col:206092,
    # 41.859, -110.764; https://www.nps.gov/fobu/
    "MAPSEC_STRATA_FOSSIL_LAKE": (-110.764, 41.859, False),
    # APPROXIMATE: the cliffs are invented; the Green River Formation's cliffs at the town of
    # Green River, Wyoming: https://en.wikipedia.org/wiki/Green_River,_Wyoming
    "MAPSEC_STRATA_OIL_SHALE": (-109.474, 41.506, False),
    # Act 6. Badlands National Park, South Dakota: https://en.wikipedia.org/wiki/Badlands_National_Park
    # (PBDB col:17179, Sheep Mountain: 43.71, -102.58)
    "MAPSEC_STRATA_WHITE_RIVER": (-102.500, 43.750, True),
    # Toadstool Geologic Park, Oglala National Grassland, northwest Nebraska, 42.858, -103.584:
    # https://en.wikipedia.org/wiki/Toadstool_Geologic_Park
    "MAPSEC_STRATA_TOADSTOOL": (-103.584, 42.858, False),
    # Act 7. Ashfall Fossil Beds, Antelope County, Nebraska: PBDB col:22636, 42.425, -98.158;
    # https://museum.unl.edu/ashfall/
    "MAPSEC_STRATA_ASHFALL": (-98.158, 42.425, True),
    # APPROXIMATE: the Niobrara just north of Ashfall: https://en.wikipedia.org/wiki/Niobrara_River
    # (its mouth, 42.766, -98.047)
    "MAPSEC_STRATA_NIOBRARA": (-98.047, 42.766, False),
    # Act 8. Natural Trap Cave, Big Horn County, Wyoming: PBDB col:93181, 44.983, -108.200;
    # https://www.nps.gov/bica/learn/nature/natural-trap-cave.htm
    "MAPSEC_STRATA_TRAP_CAVE": (-108.200, 44.983, True),
    # The Colby mammoth site, just east of Worland, Washakie County, WYOMING (not Colby, Kansas):
    # PBDB col:79626, 44.033, -107.867; https://wyohistory.org/node/1754
    "MAPSEC_STRATA_COLBY": (-107.867, 44.033, False),
    # APPROXIMATE: the ice edge lay "hundreds of km north of the cave" (the map's own field
    # note); here about 400 km north of it. A region, not a locality.
    "MAPSEC_STRATA_ICE_MARGIN": (-108.200, 48.600, False),
    # Epilogue. APPROXIMATE: the prairie is invented, west of Jordan, Montana.
    "MAPSEC_STRATA_PRAIRIE": (-107.900, 47.300, True),
    # Upper Missouri River Breaks National Monument, Montana, 47.783, -109.021:
    # https://en.wikipedia.org/wiki/Upper_Missouri_River_Breaks_National_Monument
    "MAPSEC_STRATA_MISSOURI_BREAKS": (-109.021, 47.783, False),
    # Pryor Mountains Wild Horse Range, Montana-Wyoming, 45.053, -108.323:
    # https://en.wikipedia.org/wiki/Pryor_Mountains_Wild_Horse_Range
    "MAPSEC_STRATA_PRYOR": (-108.323, 45.053, False),
}

# Sections with no marker of their own: the site whose cell they use. Most are habitats the rig
# builds around one locality, or invented places beside it.
SHARES = {
    "MAPSEC_STRATA_FIELD_CAMP": (
        "BADLANDS", "LINDQVIST_RANCH", "SAND_ARROYO",           # invented, beside the camp
        "LEVEE", "RIVER", "BACKSWAMP", "FERN_GLADE",            # Act 1, the Hell Creek rocks
        "ASHEN_LEVEE", "ASHEN_RIVER", "ASHEN_SWAMP", "BURROW"),  # Act 2, the same ground
    "MAPSEC_STRATA_CORRAL_BLUFFS": ("LEGUME_THICKET", "CONCRETION_BLUFFS", "FRONT_RANGE_CREEK"),
    "MAPSEC_STRATA_BIGHORN": (
        "POLECAT",       # Polecat Bench, north of Powell, in the same cell
        "WILLWOOD",
        "CLARKS_FORK"),  # Clarks Fork Basin, the same cell (PBDB col:179977: 44.85, -109.17)
    "MAPSEC_STRATA_BRIDGER_SHORE": ("BRIDGER_FOREST",),
    "MAPSEC_STRATA_WHITE_RIVER": ("GALLERY_FOREST", "BADLANDS_WALL"),
    "MAPSEC_STRATA_ASHFALL": ("SAVANNA", "WATERHOLE", "ASHFALL_ASH"),
    "MAPSEC_STRATA_TRAP_CAVE": ("ICE_AGE", "MELTWATER"),
    "MAPSEC_STRATA_PRAIRIE": ("INTERPRETIVE",),                 # invented, on the prairie
}

# --- Drawing -----------------------------------------------------------------------------
# Colour indices are positions in BG palettes 7-9 (index 0 is transparent).
PAL_BASE = 7 * 16
COLORS = {
    "far": (176, 176, 152), "far2": (184, 184, 160),                    # states off the story
    "a": (240, 224, 176), "b": (232, 208, 152), "c": (224, 216, 160),   # states on it
    "line": (136, 112, 80), "nation": (96, 72, 64),
    "river": (80, 136, 200),
    "peak": (168, 136, 96), "peak_dark": (128, 96, 72),
    "ink": (112, 80, 56),
    "dot_edge": (72, 32, 40), "dot": (216, 56, 48), "dot_light": (255, 200, 168),
    "small": (248, 168, 40),
    # the same river and peaks on states off the story: an era's colours hide both in their own land
    "river_far": (80, 136, 200), "peak_far": (168, 136, 96), "peak_dark_far": (128, 96, 72),
}
INDEX = {name: i + 1 for i, name in enumerate(COLORS)}

# The same drawing with the ground of the layer the rig holds (acts 1-8): land, off-story land.
# Only the colours change, so what is modern must go or fade: rivers and mountains take the land's
# colour and vanish (those of each era ran and stood elsewhere, and this map doesn't claim to know
# where); the state borders stay as faint lines, to find your way by. The wall text says so.
ERA_LAND = [
    ((168, 192, 128), (140, 164, 112)),   # 1 Hell Creek: lowland forest
    ((152, 146, 138), (128, 124, 118)),   # 2 the impact winter: ash
    ((184, 188, 132), (156, 162, 116)),   # 3 Corral Bluffs: ferns and new forest
    ((216, 180, 112), (188, 154, 100)),   # 4 the PETM: hot red beds
    ((144, 184, 116), (118, 156, 102)),   # 5 Green River: warm wet forest
    ((208, 200, 148), (178, 172, 130)),   # 6 White River: cooler, drier, open
    ((224, 204, 132), (192, 176, 118)),   # 7 Ashfall: savanna
    ((204, 212, 204), (176, 186, 184)),   # 8 the Ice Age: cold steppe
]


def era_colors(land, far):
    def toward(c, k):
        return tuple(round(a + (b - a) * k) for a, b in zip(c, (64, 52, 44)))
    changes = dict(a=land, b=land, c=land, river=land, peak=land, peak_dark=land, far=far, far2=far,
                   river_far=far, peak_far=far, peak_dark_far=far,
                   line=toward(land, 0.18), nation=toward(land, 0.25), ink=toward(land, 0.35))
    return {**COLORS, **changes}

# State -> (fill, a point inside it, where the middle of its two letters goes, or None).
STATES = {
    "MT": ("a", (-109.6, 46.8), (-110.6, 46.9)),
    "WY": ("b", (-107.0, 43.0), (-108.0, 41.85)),
    "CO": ("a", (-105.3, 39.8), (-103.7, 39.65)),
    "ND": ("b", (-100.5, 47.0), (-98.9, 46.9)),
    "SD": ("c", (-99.5, 44.8), (-102.2, 45.4)),
    "NE": ("b", (-99.5, 42.0), (-101.3, 41.9)),
    "KS": ("a", (-98.5, 38.6), (-98.6, 38.9)),
    "ID": ("far2", (-113.9, 43.4), None),
    "UT": ("far2", (-111.5, 39.0), None),
    "NV": ("far", (-115.5, 39.5), None),
    "AZ": ("far", (-111.5, 35.5), None),
    "NM": ("far2", (-106.5, 35.5), None),
    "OK": ("far2", (-98.0, 36.2), None),
    "MN": ("far2", (-95.0, 45.5), None),
    "IA": ("far", (-94.5, 42.0), None),
}

LETTERS = {
    "M": ("10001", "11011", "10101", "10001", "10001"), "T": ("111", "010", "010", "010", "010"),
    "W": ("10001", "10001", "10101", "11011", "10001"), "Y": ("101", "101", "010", "010", "010"),
    "C": ("011", "100", "100", "100", "011"), "O": ("010", "101", "101", "101", "010"),
    "N": ("1001", "1101", "1011", "1001", "1001"), "D": ("110", "101", "101", "101", "110"),
    "S": ("011", "100", "010", "001", "110"), "E": ("111", "100", "110", "100", "111"),
    "K": ("101", "101", "110", "101", "101"),
}

# Decoration: a peak in the 8x8 tile at each point, for the main ranges (one shared tile).
PEAKS = [
    (-113.6, 47.8), (-112.9, 46.9), (-113.0, 45.9), (-114.6, 46.9), (-112.0, 45.4),  # N Rockies
    (-114.9, 44.6), (-113.9, 44.1),                                                  # Idaho
    (-110.0, 44.0), (-109.2, 43.2), (-110.6, 43.0),                                  # Absaroka, Wind R.
    (-107.0, 44.6),                                                                  # Bighorns
    (-103.7, 44.2),                                                                  # Black Hills
    (-106.1, 40.6), (-107.0, 39.9), (-106.9, 38.8), (-107.6, 38.8), (-107.5, 37.7), (-105.6, 37.6),  # Colorado
    (-111.5, 40.5), (-110.4, 40.7),                                                  # Wasatch, Uinta
    (-105.4, 36.2),                                                                  # Sangre de Cristo
]
PEAK = ("........", "...#....", "..###...", "..##o...", ".##oo#..", ".##ooo#.", "##oooo##", "........")

DOT_MAIN = (".####...", "#rrrr#..", "#rwrr#..", "#rrrr#..", "#rrrr#..", ".####...")
DOT_SMALL = (".##.", "#yy#", "#yy#", ".##.")


def points(line):
    return [tuple(float(v) for v in p.split(",")) for p in line.split()]


def bresenham(x0, y0, x1, y1):
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy, err = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1), dx + dy
    while True:
        yield x0, y0
        if (x0, y0) == (x1, y1):
            return
        e2 = 2 * err
        if e2 >= dy:
            err, x0 = err + dy, x0 + sx
        if e2 <= dx:
            err, y0 = err + dx, y0 + sy


def line_pixels(lines, to_pixel, width, height):
    """The pixels of a list of "lon,lat lon,lat ..." polylines inside width x height."""
    out = set()
    for line in lines:
        px = [tuple(int(v // 1) for v in to_pixel(*p)) for p in points(line)]
        for a, b in zip(px, px[1:]):
            out.update(p for p in bresenham(*a, *b) if 0 <= p[0] < width and 0 <= p[1] < height)
    return out


def flood(img, walls, x, y, color):
    """4-connected fill: the one-pixel lines are closed against it."""
    stack, seen = [(x, y)], set()
    while stack:
        x, y = p = stack.pop()
        if p in seen or p in walls or not (0 <= x < W and 0 <= y < H):
            continue
        seen.add(p)
        img[y][x] = color
        stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return len(seen)


def cell(section):
    """The (column, row) of the cursor's grid that a site falls in."""
    x, y = project(*SITES[section][:2])
    cx, cy = int(x // 8) - GRID_X, int(y // 8) - GRID_Y
    if not (0 <= cx < GRID_W and 0 <= cy < GRID_H):
        sys.exit(f"gen_region_map: {section} falls outside the grid ({cx}, {cy})")
    return cx, cy


def section_cells():
    """section -> (column, row) for every Strata section, checked against maps/."""
    names = [s for s, _ in MAP_SECTIONS]
    cells, by_cell = {}, {}
    for s in SITES:
        c = cell(s)
        if c in by_cell:
            sys.exit(f"gen_region_map: {s} and {by_cell[c]} share the cell {c}: move one to SHARES")
        cells[s] = c
        by_cell[c] = s
    for site, others in SHARES.items():
        for name in others:
            s = "MAPSEC_STRATA_" + name
            if s in cells:
                sys.exit(f"gen_region_map: {s} is placed twice")
            cells[s] = cells[site]
    missing, unknown = set(names) - set(cells), set(cells) - set(names)
    if missing or unknown:
        sys.exit("gen_region_map: give these sections a place in SITES or SHARES: "
                 f"{sorted(missing)}; not in maps/: {sorted(unknown)}")
    return {s: cells[s] for s in names}


def draw():
    """The 240x160 screen as rows of colour indices (positions in COLORS)."""
    img = [[INDEX["far"]] * W for _ in range(H)]
    state = line_pixels(west_geo.STATE_LINES, project, W, H)
    nation = line_pixels(west_geo.NATION_LINES, project, W, H)
    walls = state | nation
    for name, (fill, inside, _) in STATES.items():
        x, y = project(*inside)
        size = flood(img, walls, int(x), int(y), INDEX[fill])
        if size > W * H // 5:
            sys.exit(f"gen_region_map: the lines around {name} are not closed ({size} pixels)")
    rivers = line_pixels([r for rs in west_geo.RIVERS.values() for r in rs], project, W, H)
    for color, pixels in (("line", state), ("nation", nation), ("river", rivers)):
        for x, y in pixels:
            off = color == "river" and img[y][x] in (INDEX["far"], INDEX["far2"])
            img[y][x] = INDEX["river_far" if off else color]

    def stamp(rows, x0, y0, colors):
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch in colors:
                    img[y0 + dy][x0 + dx] = INDEX[colors[ch]]

    for lon, lat in PEAKS:
        x, y = project(lon, lat)
        x, y = int(x // 8) * 8, int(y // 8) * 8
        if len({img[y + j][x + i] for j in range(8) for i in range(8)}) == 1:  # only on bare ground
            far = "_far" if img[y][x] in (INDEX["far"], INDEX["far2"]) else ""
            stamp(PEAK, x, y, {"#": "peak_dark" + far, "o": "peak" + far})
    for name, (_, _, at) in STATES.items():
        if at:
            x, y = project(*at)
            x, y = round(x / 8) * 8 - 8, int(y // 8) * 8 + 1  # on the tile grid: fewer tiles
            for ch in name:
                stamp(LETTERS[ch], x, y, {"1": "ink"})
                x += len(LETTERS[ch][0]) + 1
    for s, (_, _, main) in SITES.items():
        cx, cy = cell(s)
        x, y = (cx + GRID_X) * 8, (cy + GRID_Y) * 8
        if main:
            stamp(DOT_MAIN, x + 1, y + 1, {"#": "dot_edge", "r": "dot", "w": "dot_light"})
        else:
            stamp(DOT_SMALL, x + 2, y + 2, {"#": "dot_edge", "y": "small"})
    return img


# Tiles behind the title and name windows with their frames (sFieldRegionMapWindowTemplates in
# src/field_region_map.c): left plain, which frees tiles for the rest of the map.
WINDOWS = [(21, 0, 9, 4), (16, 16, 14, 4)]


def hidden(tx, ty):
    return any(x <= tx < x + w and y <= ty < y + h for x, y, w, h in WINDOWS)


def write_screen(img):
    """Tiles, affine tilemap (64x64, one byte per tile: at most 256 tiles, no flips), palette."""
    blank = tuple([INDEX["far"]] * 64)
    tiles, tilemap = {blank: 0}, bytearray(64 * 64)
    for ty in range(H // 8):
        for tx in range(W // 8):
            if hidden(tx, ty):
                continue
            t = tuple(img[ty * 8 + y][tx * 8 + x] for y in range(8) for x in range(8))
            tilemap[ty * 64 + tx] = tiles.setdefault(t, len(tiles) if len(tiles) < 256 else 0)
    if len(tiles) > 256:
        sys.exit(f"gen_region_map: {len(tiles)} different tiles, the tilemap holds 256")
    rows = -(-len(tiles) // 16)
    sheet = [[0] * 128 for _ in range(rows * 8)]
    for t, i in tiles.items():
        for p, v in enumerate(t):
            sheet[i // 16 * 8 + p // 8][i % 16 * 8 + p % 8] = PAL_BASE + v
    def padded(table):
        colors = [(0, 0, 0)] + list(table.values())
        return colors + [(0, 0, 0)] * (48 - len(colors))
    colors = padded(COLORS)
    base = os.path.join(ROOT, "graphics/pokenav/region_map/map_west")
    write_indexed_png(base + ".png", sheet, [(0, 0, 0)] * PAL_BASE + colors, 8)
    with open(base + ".bin", "wb") as f:
        f.write(tilemap)
    for suffix, table in [("", colors)] + [(f"_{i}", padded(era_colors(*c))) for i, c in enumerate(ERA_LAND, 1)]:
        with open(base + suffix + ".pal", "w", newline="\r\n") as f:
            f.write("JASC-PAL\n0100\n48\n" + "".join("%d %d %d\n" % c for c in table))
    return len(tiles)


def write_layout(cells):
    grid = [["MAPSEC_NONE"] * GRID_W for _ in range(GRID_H)]
    for s in SITES:
        cx, cy = cells[s]
        grid[cy][cx] = s
    with open(os.path.join(ROOT, "src/data/region_map/region_map_layout_west.h"), "w") as f:
        f.write("// DO NOT MODIFY: generated by tools/strata/gen_region_map.py\n"
                "static const mapsec_u8_t sRegionMapSections_West[MAP_HEIGHT][MAP_WIDTH] = {\n")
        f.writelines("    {" + ", ".join(row) + "},\n" for row in grid)
        f.write("};\n")

    path = os.path.join(ROOT, "src/data/region_map/region_map_sections.json")
    with open(path) as f:
        text = f.read()
    data = json.loads(text)
    for entry in data["map_sections"]:
        if entry["id"] in cells:
            entry["x"], entry["y"] = cells[entry["id"]]
            entry["width"] = entry["height"] = 1
    new = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    if new != text:  # an unchanged file keeps its date: the whole ROM depends on it
        with open(path, "w") as f:
            f.write(new)


# --- The map on the station's wall -------------------------------------------------------
# The same geography, 32x24 pixels, in the Lab tileset's palette 8, on tiles and metatiles that
# the stock tileset leaves free. maps/act0_present.py hangs it with WALL_METATILES.
LAB = "data/tilesets/secondary/lab"
WALL_FIRST_TILE = 0x80          # 16 unused tiles of the secondary tileset
WALL_METATILES = ((0x29E, 0x29F), (0x2A0, 0x2A1))
WALL_BEHIND = ((0x208, 0x208), (0x20A, 0x20A))  # the bare wall (bottom layer)
WALL_X, WALL_Y, WALL_W, WALL_H = 1, 5, 30, 20   # the sheet's frame inside the 32x32 block
WALL_DARK, WALL_WHITE, WALL_PAPER, WALL_LINE, WALL_RIVER, WALL_DOT = 1, 4, 6, 8, 14, 12


def draw_wall():
    """32x32 pixels, 0 = the wall shows through."""
    img = [[0] * 32 for _ in range(32)]
    for y in range(WALL_H):
        for x in range(WALL_W):
            edge = x in (0, WALL_W - 1) or y in (0, WALL_H - 1)
            rim = x in (1, WALL_W - 2) or y in (1, WALL_H - 2)
            img[WALL_Y + y][WALL_X + x] = WALL_DARK if edge else WALL_WHITE if rim else WALL_PAPER
    iw, ih = WALL_W - 4, WALL_H - 4

    def to_wall(lon, lat):  # Montana to Kansas
        return (lon + 116.5) * iw / 22.0, (49.6 - lat) * ih / 13.0

    main = [to_wall(*SITES[s][:2]) for s in SITES if SITES[s][2]]
    for color, pixels in (
            (WALL_LINE, line_pixels(west_geo.STATE_LINES + west_geo.NATION_LINES, to_wall, iw, ih)),
            (WALL_RIVER, line_pixels(west_geo.RIVERS["Missouri"], to_wall, iw, ih)),
            (WALL_DOT, {(int(x), int(y)) for x, y in main})):
        for x, y in pixels:
            img[WALL_Y + 2 + y][WALL_X + 2 + x] = color
    return img


def write_wall():
    img = draw_wall()
    path = os.path.join(ROOT, LAB, "tiles.png")
    _, _, rows = read_png(path)
    data = open(path, "rb").read()
    at = data.index(b"PLTE")
    size = struct.unpack(">I", data[at - 4:at])[0]
    palette = [tuple(data[at + 4 + i:at + 7 + i]) for i in range(0, size, 3)]
    for y in range(32):
        for x in range(32):
            t = WALL_FIRST_TILE + y // 8 * 4 + x // 8
            rows[t // 16 * 8 + y % 8][t % 16 * 8 + x % 8] = img[y][x]
    write_indexed_png(path, rows, palette, 4)

    with open(os.path.join(ROOT, LAB, "metatiles.bin"), "rb") as f:
        meta = list(struct.iter_unpack("<8H", f.read()))
    with open(os.path.join(ROOT, LAB, "metatile_attributes.bin"), "rb") as f:
        attrs = [a for a, in struct.iter_unpack("<H", f.read())]
    first = WALL_METATILES[0][0] - 512
    meta, attrs = meta[:first], attrs[:first]
    for my in range(2):
        for mx in range(2):
            top = [8 << 12 | 512 + WALL_FIRST_TILE + (my * 2 + j) * 4 + mx * 2 + i
                   for j in range(2) for i in range(2)]
            meta.append(tuple(meta[WALL_BEHIND[my][mx] - 512][:4]) + tuple(top))
            attrs.append(0x1000)  # covered layer: the map is behind the player
    with open(os.path.join(ROOT, LAB, "metatiles.bin"), "wb") as f:
        f.write(b"".join(struct.pack("<8H", *m) for m in meta))
    with open(os.path.join(ROOT, LAB, "metatile_attributes.bin"), "wb") as f:
        f.write(struct.pack("<%dH" % len(attrs), *attrs))


def main():
    cells = section_cells()
    img = draw()
    count = write_screen(img)
    write_layout(cells)
    write_wall()
    print(f"region map: {count} tiles of 256, {len(SITES)} sites, {len(cells)} sections")
    if len(sys.argv) == 3 and sys.argv[1] == "--preview":
        colors = [(0, 0, 0)] + list(COLORS.values())
        write_png(sys.argv[2], W, H, [[colors[v] for v in row] for row in img])


if __name__ == "__main__":
    main()
