"""Jordan's general store: a clapboard false front in place of the stock mart.

It takes over the mart's tiles and metatiles in the General tileset (no other Strata map shows
them) and its door animation, so the map keeps its blocks. Drawn as one 64x56 picture in the
tileset's palette 1, then cut into tiles; run gen_tilesets.py afterwards (the eras copy General).
"""

import os
import struct

from sprites.core.image import write_indexed_png
from sprites.items.grid import read_indexed
from . import theme as T

W, H = 64, 56
PAL = 1
# Palette 1 roles: 1-4 white to blue-grey, 5-8 grey to ink, 9-10 glass, 11-14 tan to brick.
INK, GLASS, SHINE, TAN, CLAY, BRICK, RED = 8, 10, 9, 11, 12, 13, 14
FONT = {
    "S": [".####", "##...", "##...", ".###.", "...##", "...##", "####."],
    "T": ["######", "..##..", "..##..", "..##..", "..##..", "..##..", "..##.."],
    "O": [".###.", "##.##", "##.##", "##.##", "##.##", "##.##", ".###."],
    "R": ["####.", "##.##", "##.##", "####.", "##.#.", "##.##", "##.##"],
    "E": ["#####", "##...", "##...", "####.", "##...", "##...", "#####"],
}
# The mart's own tiles, in the order they are handed out.
SLOTS = [0x110, 0x111, 0x120, 0x121, 0x130, 0x131, 0x133, 0x134, 0x140, 0x141, 0x143, 0x144, 0x150, 0x151, 0x0C8,
         0x137, 0x138, 0x160, 0x161, 0x171, 0x170, 0x0D8, 0x0E8, 0x149, 0x14A, 0x162,
         0x14B, 0x14C, 0x14D, 0x14E, 0x14F, 0x15A]  # the last six: no metatile used them
# The building's metatiles; the first row only lends its lower half (the parapet, over the ground).
GROUND_ROW = [0x2BB, 0x2A8, 0x2A8, 0x2BC]
ROWS = [[0x030, 0x031, 0x032, 0x033], [0x038, 0x039, 0x03A, 0x03B], [0x2A9, 0x041, 0x042, 0x2AB]]


def picture(door=0):
    """door: how far it stands open, 0 (shut) to 3."""
    px = [[0] * W for _ in range(H)]

    def rect(x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px[y][x] = c
    rect(0, 2, 63, 55, INK)
    rect(1, 3, 62, 4, 1)                       # the parapet's white cap
    rect(1, 5, 62, 5, 4)
    for y in range(6, 54):                     # clapboards
        rect(1, y, 62, y, BRICK if y % 4 == 1 else CLAY if y % 4 == 2 else TAN)
    rect(14, 8, 49, 22, INK)                   # the sign
    rect(15, 9, 48, 21, 1)
    rect(15, 20, 48, 21, 3)
    x = 18
    for ch in "STORE":
        for dy, row in enumerate(FONT[ch]):
            for dx, c in enumerate(row):
                if c == "#":
                    px[11 + dy][x + dx] = RED
        x += len(FONT[ch][0]) + (0 if ch == "T" else 1)
    rect(0, 24, 63, 24, INK)                   # the awning
    for y in range(25, 31):
        for x in range(1, 63):
            px[y][x] = (RED if y < 29 else BRICK) if x % 8 < 4 else (1 if y < 29 else 3)
    for x in range(1, 63):
        px[31][x] = INK if x % 4 in (0, 3) else (BRICK if x % 8 < 4 else 3)
    rect(1, 32, 62, 32, RED)                   # its shadow
    rect(0, 24, 0, 55, INK)
    rect(63, 24, 63, 55, INK)
    for x0, x1 in ((3, 13), (34, 60)):         # the windows
        rect(x0, 34, x1, 47, INK)
        rect(x0 + 1, 35, x1 - 1, 45, GLASS)
        rect(x0 + 1, 46, x1 - 1, 46, 1)
        for x in range(x0 + 1, x1):
            if x % 8 in (4, 5):
                rect(x, 36, x, 39, SHINE)
            if x % 8 in (2, 3):
                rect(x, 38, x, 42, SHINE)
    for x in range(34, 61):                    # goods on the sill
        if 38 < x < 56:
            px[45][x] = (RED, RED, 1, 1, TAN, TAN, CLAY, CLAY)[x % 8]
            px[44][x] = (RED, RED, GLASS, GLASS, TAN, TAN, GLASS, GLASS)[x % 8]
    rect(1, 52, 62, 54, 5)                     # the stone footing
    rect(1, 52, 62, 52, 4)
    rect(0, 55, 63, 55, INK)
    rect(16, 37, 31, 55, INK)                  # the door: white frame, two leaves with glass
    rect(17, 38, 30, 54, 1)
    rect(18, 39, 29, 54, INK)
    gap = door * 2
    for side in (0, 1):
        x0, x1 = (18, 23 - gap) if side == 0 else (24 + gap, 29)
        if x1 > x0:
            rect(x0, 39, x1, 54, RED)
            rect(x0, 39, x1, 39, BRICK)
            if x1 - x0 > 2:
                rect(x0 + 1, 41, x1 - 1, 47, GLASS)
            px[49][x1 - 1 if side == 0 else x0 + 1] = TAN
    return px


def cut(px, slots):
    """Tiles (with flips) for the picture: {(col, row): tile ref}, {slot: pixels}."""
    refs, tiles, free = {}, {}, list(slots)
    for ty in range(H // 8):
        for tx in range(W // 8):
            cell = [tuple(px[ty * 8 + y][tx * 8:tx * 8 + 8]) for y in range(8)]
            for flip in (0, 0x400):
                key = tuple(r[::-1] if flip else r for r in cell)
                if key in tiles:
                    refs[tx, ty] = tiles[key] | flip
                    break
            else:
                if not free:
                    raise SystemExit("gen_ui_art: the store needs more tiles than the mart had")
                tiles[tuple(cell)] = refs[tx, ty] = free.pop(0)
            refs[tx, ty] |= PAL << 12
    return refs, {n: cell for cell, n in tiles.items()}


def patch_metatiles(rel, first, changes):
    """changes: {metatile: {index 0-7: tile ref}}"""
    path = os.path.join(T.ROOT, rel)
    data = bytearray(open(path, "rb").read())
    for mid, refs in changes.items():
        for i, ref in refs.items():
            struct.pack_into("<H", data, ((mid - first) * 8 + i) * 2, ref)
    open(path, "wb").write(data)


def build(written):
    refs, tiles = cut(picture(), SLOTS)
    rel = "data/tilesets/primary/general/tiles.png"
    rows, colors = read_indexed(T.out(rel))
    rows = [list(r) for r in rows]
    width = len(rows[0]) // 8
    for n, cell in tiles.items():
        for y in range(8):
            rows[n // width * 8 + y][n % width * 8:n % width * 8 + 8] = cell[y]
    write_indexed_png(T.out(rel), rows, colors[:16])
    general, fallarbor = {}, {}

    def put(mid, changes):
        (general if mid < 512 else fallarbor).setdefault(mid, {}).update(changes)
    for c, mid in enumerate(GROUND_ROW):       # top layer, lower half
        put(mid, {6: refs[c * 2, 0], 7: refs[c * 2 + 1, 0]})
    for r, row in enumerate(ROWS):
        for c, mid in enumerate(row):
            x, y = c * 2, r * 2 + 1
            put(mid, {0: refs[x, y], 1: refs[x + 1, y], 2: refs[x, y + 1], 3: refs[x + 1, y + 1], 4: 0, 5: 0, 6: 0, 7: 0})
    patch_metatiles("data/tilesets/primary/general/metatiles.bin", 0, general)
    patch_metatiles("data/tilesets/secondary/fallarbor/metatiles.bin", 512, fallarbor)
    anim = []
    for door in (1, 2, 3):
        anim += [row[16:32] for row in picture(door)[24:56]]
    rel_door = "graphics/door_anims/poke_mart.png"
    _, door_colors = read_indexed(T.out(rel_door))
    write_indexed_png(T.out(rel_door), anim, door_colors[:16])
    written += [rel, "data/tilesets/primary/general/metatiles.bin", "data/tilesets/secondary/fallarbor/metatiles.bin",
                rel_door]
