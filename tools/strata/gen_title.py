#!/usr/bin/env python3
"""Generate Strata's title screen art in place of Emerald's.

Usage (from the repo root):  python3 tools/strata/gen_title.py

Redraws graphics/title_screen/ assets in their original sizes and formats, so
src/title_screen.c needs no changes:
  pokemon_logo.png / .pal   "STRATA" logo, letters filled with rock-layer bands
  emerald_version.png       "DEEP TIME" banner (was "EMERALD VERSION")
  press_start.png           keeps PRESS START, blanks the copyright line
  rayquaza.png / .bin       the rock column behind the logo (BG palette 13, in pokemon_logo.pal)
  clouds.png                blanked
The logo's tilemap (pokemon_logo.bin) maps tile row*32+col, so it is unchanged.
"""

import os
import struct
import sys
import zlib

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.dirname(__file__))
from maprender import read_png  # noqa: E402

TITLE = os.path.join(ROOT, "graphics/title_screen")

FONT_5X7 = {
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    " ": ["00000"] * 7,
}


def read_palette(path):
    data = open(path, "rb").read()
    pos = 8
    while pos < len(data):
        length, ctype = struct.unpack(">I4s", data[pos:pos + 8])
        if ctype == b"PLTE":
            raw = data[pos + 8:pos + 8 + length]
            return [tuple(raw[i:i + 3]) for i in range(0, len(raw), 3)]
        pos += 12 + length
    sys.exit(f"{path} has no palette")


def write_indexed_png(path, rows, palette, depth):
    width, height = len(rows[0]), len(rows)
    per_byte = 8 // depth
    raw = bytearray()
    for row in rows:
        raw.append(0)
        for x in range(0, width, per_byte):
            byte = 0
            for i in range(per_byte):
                byte |= (row[x + i] & ((1 << depth) - 1)) << (8 - depth * (i + 1))
            raw.append(byte)

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)

    plte = b"".join(bytes(c) for c in palette)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        f.write(chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, depth, 3, 0, 0, 0)))
        f.write(chunk(b"PLTE", plte))
        f.write(chunk(b"IDAT", zlib.compress(bytes(raw), 9)))
        f.write(chunk(b"IEND", b""))


def text_mask(text, scale, gap):
    """Returns a 2D list of booleans for `text` drawn in the 5x7 font."""
    width = len(text) * 5 * scale + (len(text) - 1) * gap
    mask = [[False] * width for _ in range(7 * scale)]
    for i, ch in enumerate(text):
        ox = i * (5 * scale + gap)
        for gy, line in enumerate(FONT_5X7[ch]):
            for gx, bit in enumerate(line):
                if bit == "1":
                    for y in range(scale):
                        for x in range(scale):
                            mask[gy * scale + y][ox + gx * scale + x] = True
    return mask


def stamp(canvas, mask, ox, oy, fill, outline, shadow=None):
    """Draws mask at (ox, oy) with a 1px outline and optional 2px drop shadow.
    `fill(x, y)` gives the palette index for a filled pixel (mask coords)."""
    h, w = len(mask), len(mask[0])

    def on(x, y):
        return 0 <= y < h and 0 <= x < w and mask[y][x]

    if shadow is not None:
        for y in range(-1, h + 1):
            for x in range(-1, w + 1):
                if any(on(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                    canvas[oy + y + 2][ox + x + 2] = shadow
    for y in range(-1, h + 1):
        for x in range(-1, w + 1):
            if on(x, y):
                canvas[oy + y][ox + x] = fill(x, y)
            elif any(on(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                canvas[oy + y][ox + x] = outline


# Logo palette (BG palette 0, 8bpp logo). Index 0 is the title screen backdrop.
LOGO_COLORS = [
    (32, 24, 56),     # 0 backdrop: dusk sky
    (40, 24, 16),     # 1 outline
    (200, 150, 64),   # 2 ochre
    (236, 220, 170),  # 3 cream sandstone
    (248, 244, 232),  # 4 pale boundary clay
    (176, 96, 56),    # 5 rust mudstone
    (210, 170, 110),  # 6 tan siltstone
    (150, 140, 130),  # 7 grey shale
    (120, 64, 48),    # 8 dark red-brown
    (16, 12, 28),     # 9 shadow
]

# Rock bands down the letters, (first row, palette index); the thin pale line
# is the K-Pg boundary clay.
BANDS = [(0, 2), (6, 3), (10, 4), (12, 5), (18, 6), (23, 7), (27, 8), (31, 5)]

# title_screen.c scrolls the logo BG 29 px right (BG2X = -29), and the screen is
# 240 px wide, so content is centered at image x = 120 - 29.
LOGO_SCREEN_SHIFT = 29


def band_color(y):
    color = BANDS[0][1]
    for start, idx in BANDS:
        if y >= start:
            color = idx
    return color


def make_logo():
    w, h = 256, 64
    canvas = [[0] * w for _ in range(h)]
    mask = text_mask("STRATA", 5, 5)
    ox = (240 - len(mask[0])) // 2 - LOGO_SCREEN_SHIFT
    # Keep clear of tile (0,0), which the tilemap uses for empty space.
    stamp(canvas, mask, ox, 16, lambda x, y: band_color(y), 1, shadow=9)
    assert all(canvas[y][x] == 0 for y in range(8) for x in range(8))

    pal_path = os.path.join(TITLE, "pokemon_logo.pal")
    lines = open(pal_path).read().split("\n")
    count = int(lines[2])
    colors = [tuple(int(v) for v in lines[3 + i].split()) for i in range(count)]
    colors[:len(LOGO_COLORS)] = LOGO_COLORS
    colors[208:224] = COLUMN
    with open(pal_path, "w", newline="\r\n") as f:
        f.write("JASC-PAL\n0100\n%d\n" % count)
        f.write("".join("%d %d %d\n" % c for c in colors))
    palette = (colors + [(0, 0, 0)] * 256)[:256]
    write_indexed_png(os.path.join(TITLE, "pokemon_logo.png"), canvas, palette, 8)


def make_banner():
    w, h = 128, 32
    canvas = [[0] * w for _ in range(h)]
    mask = text_mask("DEEP TIME", 2, 2)
    ox = (w - len(mask[0])) // 2
    stamp(canvas, mask, ox, 9, lambda x, y: 3 if y < 6 else 2, 1)
    palette = [(255, 0, 255), (32, 20, 40), (240, 176, 72), (255, 236, 168)]
    palette = (palette + [(0, 0, 0)] * 256)[:256]
    write_indexed_png(os.path.join(TITLE, "emerald_version.png"), canvas, palette, 8)


# The rock column: the game's layers in their order, oldest at the bottom, under a dusk sky.
# A diagram, not a real section: no one cliff shows all of them, and thicknesses are not to scale.
COLUMN = [
    (0, 0, 0), (20, 16, 36), (44, 32, 60), (84, 52, 72), (238, 232, 212), (176, 160, 128), (206, 202, 194),
    (224, 196, 160), (206, 160, 124), (170, 152, 96), (132, 112, 64), (140, 58, 42), (104, 40, 32), (150, 108, 64),
    (88, 78, 70), (60, 52, 48),
]
# (name, thickness, main colour, band colour, band rows)
LAYERS = [
    ("ice age gravel", 8, 5, 13, (6, 7)),
    ("Ashfall ash", 8, 6, 5, (7,)),
    ("White River", 13, 7, 8, (2, 3, 6, 7, 10, 11)),
    ("Green River", 11, 9, 10, (1, 3, 5, 7, 9)),
    ("Bighorn red beds", 16, 11, 12, (3, 4, 5, 10, 11, 12)),
    ("Corral Bluffs", 11, 13, 5, (5,)),
    ("boundary clay", 2, 4, 15, (1,)),
    ("Hell Creek", 40, 14, 15, (5, 6, 7, 15, 16, 24, 25, 26)),
]
SURFACE_TOP = 58
TOOTH = ["..44..", ".4444.", ".4444.", ".4445.", ".4455.", "..445.", "..45..", "..45..", "..5..."]
FISH = ["...FFFF....F", "..FFFFFF..FF", ".F4FFFFFFFF.", "..FFFFFF..FF", "...FFFF....F"]
BONE = ["44......44", "444444444.", "444444444.", "44......44"]


def make_column():
    import math
    w, h = 240, 160
    px = [[0] * w for _ in range(h)]
    for y in range(h):                       # dusk, dithered from night to ember at the horizon
        level = 1 + min(2.0, max(0, y - 14) / 30)
        for x in range(w):
            px[y][x] = int(level) + (1 if level % 1 > (0.25, 0.75, 0.625, 0.375)[(x % 2) + (y % 2) * 2] else 0)
    for x, y in ((14, 9), (37, 24), (61, 6), (92, 14), (131, 5), (158, 12), (187, 7), (203, 21), (226, 11), (231, 33), (9, 36)):
        px[y][x] = 4

    def surface(x):                          # two buttes at the sides, a low saddle in the middle
        left = max(0.0, min(1.0, (62 - x) / 12))
        right = max(0.0, min(1.0, (x - 186) / 14))
        rise = max(left * (1 - 0.5 * (x < 9)), right)
        return 84 - round(26 * rise) + round(1.6 * math.sin(x / 9.0))

    for x in range(w):
        dip = round(1.5 * math.sin(x / 38.0) + (x - 120) / 80)
        y = SURFACE_TOP + dip
        for _, thick, main, band, rows in LAYERS:
            for k in range(thick):
                if surface(x) <= y < h:
                    wobble = k + (1 if math.sin(x / 13.0 + thick) > 0.6 else 0)
                    px[y][x] = band if wobble in rows else main
                    if y == surface(x) and main != 4:
                        px[y][x] = 4
                y += 1
        while y < h:
            px[y][x] = 14
            y += 1
    # concretions at Corral Bluffs, sandstone lenses in the Hell Creek
    for cx, cy, rx, ry, c in ((34, 117, 3, 1, 5), (96, 121, 3, 1, 5), (171, 117, 3, 1, 5), (60, 149, 22, 2, 5), (186, 156, 26, 2, 5)):
        for yy in range(cy - ry, cy + ry + 1):
            for xx in range(cx - rx, cx + rx + 1):
                if ((xx - cx) / (rx + 0.3)) ** 2 + ((yy - cy) / (ry + 0.3)) ** 2 <= 1:
                    px[yy][xx] = c
    for art, ox, oy in ((FISH, 34, 92), (FISH, 196, 94), (TOOTH, 24, 142), (BONE, 120, 143)):
        for yy, row in enumerate(art):
            for xx, ch in enumerate(row):
                if ch != ".":
                    px[oy + yy][ox + xx] = 15 if ch == "F" else int(ch, 16)
    return px


def write_column():
    px = make_column()
    tiles, grid = {}, [0] * 1024
    blank = tuple([(0,) * 8] * 8)
    tiles[blank] = 0
    for ty in range(20):
        for tx in range(30):
            cell = tuple(tuple(px[ty * 8 + y][tx * 8:tx * 8 + 8]) for y in range(8))
            if cell not in tiles:
                tiles[cell] = len(tiles)
            grid[ty * 32 + tx] = tiles[cell] | 13 << 12
    if len(tiles) > 512:
        sys.exit(f"gen_title: the rock column needs {len(tiles)} tiles (max 512)")
    count = (len(tiles) + 15) // 16 * 16
    cells = list(tiles) + [blank] * (count - len(tiles))
    rows = [sum((list(cells[r * 16 + c][y]) for c in range(16)), []) for r in range(count // 16) for y in range(8)]
    write_indexed_png(os.path.join(TITLE, "rayquaza.png"), rows, COLUMN, 4)
    with open(os.path.join(TITLE, "rayquaza.bin"), "wb") as f:
        f.write(struct.pack("<1024H", *grid))
    print(f"rock column: {len(tiles)} tiles of 512")


def blank_copyright():
    path = os.path.join(TITLE, "press_start.png")
    palette = read_palette(path)
    _, _, rows = read_png(path)
    for y in range(8, len(rows)):  # row 0-7 is PRESS START, below is the copyright
        rows[y] = [0] * len(rows[y])
    write_indexed_png(path, rows, palette, 4)


def blank(name):
    path = os.path.join(TITLE, name)
    palette = read_palette(path)
    _, _, rows = read_png(path)
    write_indexed_png(path, [[0] * len(r) for r in rows], palette, 4)


if __name__ == "__main__":
    make_logo()
    make_banner()
    blank_copyright()
    write_column()
    blank("clouds.png")
    print("title screen art written")
