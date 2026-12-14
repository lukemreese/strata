"""The Codex screens: list, info, EVIDENCE, LINEAGE, CRY and search (src/pokedex.c).

Same layout as stock, so the C code and its windows are untouched. New: the palettes, the CODEX
plate and menu lines, sandstone bedding for the striped ground, and a stratigraphic column where
the list had a big spinning ball (its sprite is blanked). The LINEAGE text colours in
src/pokedex.c (sCodexColors) name palette indices: keep BASE's roles.
"""

import struct

from sprites.core.image import write_indexed_png
from . import theme as T

# BG palette row 0; the index roles are fixed by the art and by src/pokedex.c.
BASE = [(123, 131, 0), T.PAPER, T.PARCHMENT, T.PARCHMENT_SHADE, T.STONE, T.SLATE, T.UMBER, T.BARK, T.INK, T.PAPER,
        T.LEDGER, T.RUST, T.SAND, T.SAND_SHADE, T.MOSS, (20, 14, 10)]
RED = (176, 56, 40)
# Rows 1-5: highlight variants of row 0 (stock keeps the same roles: 2/5 the bar's slots, 4 the
# selected slot, 3 the description box's border).
ROWS = [{}, {2: RED}, {2: RED, 12: T.PARCHMENT, 13: T.SLATE}, {2: T.OCHRE, 3: T.OCHRE_SHADE, 4: T.CLAY},
        {2: RED, 11: T.RUST, 12: T.SAGE, 13: T.SAGE_SHADE}, {2: RED, 12: T.PARCHMENT, 13: T.SAGE_SHADE}]

FREE = [7, 37, 53, 94, 107, 189]  # tiles no tilemap uses
LETTERS = {
    "C": [".XXXXXXXXXX.", "XXXX....XXXX", "XXXX........", "XXXX........", "XXXX....XXXX", ".XXXXXXXXXX."],
    "O": [".XXXXXXXXXX.", "XXXX....XXXX", "XXXX....XXXX", "XXXX....XXXX", "XXXX....XXXX", ".XXXXXXXXXX."],
    "D": ["XXXXXXXXXXX.", "XXXX....XXXX", "XXXX....XXXX", "XXXX....XXXX", "XXXX....XXXX", "XXXXXXXXXXX."],
    "E": ["XXXXXXXXXXX.", "XXXX........", "XXXXXXXXXX..", "XXXX........", "XXXX........", "XXXXXXXXXXX."],
    "X": ["XXXX....XXXX", ".XXXX..XXXX.", "...XXXXXX...", "...XXXXXX...", ".XXXX..XXXX.", "XXXX....XXXX"],
}


def palettes(written):
    colors = []
    for over in ROWS:
        row = list(BASE)
        for i, c in over.items():
            row[i] = c
        colors += row
    T.save_pal("graphics/pokedex/bg_hoenn.pal", colors, written)
    T.save_pal("graphics/pokedex/bg_national.pal", colors, written)
    # Search results: the same page on mossy ground, so the two lists can be told apart.
    results = [T.SAGE if i % 16 == 12 and i < 32 else (166, 186, 148) if i % 16 == 13 and i < 32 else c
               for i, c in enumerate(colors)]
    T.save_pal("graphics/pokedex/search_results_bg.pal", results, written)
    search = T.stock_pal("pokedex/search_menu.pal")
    dark, dim = (58, 46, 40), (74, 42, 32)
    for row, over in enumerate([
            {2: T.PARCHMENT_SHADE, 3: T.PAPER, 4: T.PAPER, 5: T.SLATE, 6: T.UMBER, 7: T.CLAY, 8: T.OCHRE, 9: T.BARK,
             10: T.OCHRE_SHADE, 11: T.RUST, 12: T.SAND, 13: T.SAND_SHADE, 14: RED},
            {2: T.PARCHMENT_SHADE, 3: T.PAPER, 4: T.PAPER, 5: T.SLATE, 6: T.UMBER, 7: T.CLAY, 8: T.BARK, 9: dark,
             10: T.CLAY, 11: dim, 12: T.SAND, 13: T.SAND_SHADE},
            {2: T.STONE, 3: T.STONE, 4: T.STONE, 5: T.SLATE, 6: T.UMBER, 7: T.CLAY, 8: dark, 9: dark, 10: dim, 11: dark,
             12: T.SAND, 13: T.SAND_SHADE, 14: RED},
            {2: T.STONE, 3: T.STONE, 4: T.STONE, 5: T.SLATE, 6: T.UMBER, 7: T.CLAY, 8: dark, 9: dark, 10: dim, 11: dark,
             12: T.SAND, 13: T.SAND_SHADE}]):
        for i, c in over.items():
            search[row * 16 + i] = c
    T.save_pal("graphics/pokedex/search_menu.pal", search, written)


def restripe(px):
    """Stock's green stripes (colours 12 and 13, two rows each) become thin bedding lines. Only in
    tiles where they are stripes: each row holds one of the two. Labels use 12 or 13 as a fill."""
    for ty in range(16):
        for tx in range(16):
            cells = [[px[ty * 8 + y][tx * 8 + x] for x in range(8)] for y in range(8)]
            rows = [{c for c in r if c in (12, 13)} for r in cells]
            used = set().union(*rows)
            if used != {12, 13} or any(len(r) > 1 for r in rows):
                continue
            for y in range(8):
                for x in range(8):
                    if cells[y][x] in (12, 13):
                        px[ty * 8 + y][tx * 8 + x] = 13 if T.bedding(y) else 12


def plate(px):
    for y in range(9, 15):
        for x in range(8, 112):
            px[y][x] = 1
    x = 24
    for ch in "CODEX":
        for dy, row in enumerate(LETTERS[ch]):
            for dx, c in enumerate(row):
                if c == "X":
                    px[9 + dy][x + dx] = 15
        x += 15


def menu_lines(px):
    """BACK TO CODEX and CLOSE CODEX from the stock letters (6 px cells)."""
    for y0, cells, at in ((96, (12, 33, 66, 72, 78), 42), (112, (0, 12, 57, 63, 69), 33)):
        for y in range(y0, y0 + 16):
            row = px[y]
            word = [row[c:c + 6] for c in cells]
            for k, cell in enumerate(word):
                row[at + k * 6:at + k * 6 + 6] = cell
            for x in range(at + 30, 88):
                row[x] = 13


def column():
    """A measured section, 16 px wide and 128 tall, young rocks on top: ash, channel sand, red beds,
    shale, the thin dark boundary clay, then mudstone with a lignite seam."""
    px = [[0] * 16 for _ in range(128)]
    wave = [0, 0, 1, 1, 1, 0, 0, 0, 0, -1, -1, -1, 0, 0, 0, 0]
    beds = [(0, 4, 3), (16, 12, 13), (40, 11, 7), (64, 5, 6), (86, 8, 8), (90, 6, 5), (112, 7, 8)]
    for y in range(128):
        for x in range(16):
            for top, fill, mark in beds:
                if y >= top + (wave[x] if top else 0):
                    f, m, t = fill, mark, top
            v = y % 8
            dots = (x * 5 + (y % 8) * 3) % 16 == 0
            if t == 0:
                c = m if dots and v % 2 else f                     # ash: specks
            elif t == 16:
                c = m if (x + v * 2) % 16 in (0, 1, 2, 3) and v in (2, 3, 4) else f   # cross-bedded sand
            elif t == 40:
                c = m if v == 5 and x not in (6, 7) else f          # red beds: parted by soil lines
            elif t == 64:
                c = m if v in (2, 6) else f                         # shale: fine laminae
            elif t == 90:
                c = m if dots and v not in (0, 7) else f            # mudstone
            else:
                c = m if t == 112 and v == 3 and x % 8 > 2 else f
            px[y][x] = c
    for x in range(16):   # bed tops catch the light
        for top, c in ((16, 2), (40, 12), (64, 4), (112, 5)):
            px[top + wave[x]][x] = c
    return px


def list_screen(px):
    """Puts the column in the list's left margin (tile columns 0-6, rows 2-17)."""
    data = list(struct.unpack("<%dH" % (32 * 20), open(T.stock("pokedex/list.bin"), "rb").read()))
    area = [(tx, ty) for ty in range(2, 18) for tx in range(7)]
    slots = sorted({data[ty * 32 + tx] & 0x3FF for tx, ty in area} - {1, 6}) + FREE
    col, tiles = column(), {}
    for tx, ty in area:
        cell = tuple(tuple(col[(ty - 2) * 8 + y][(tx % 2) * 8 + x] for x in range(8)) for y in range(8))
        if cell not in tiles:
            if len(tiles) >= len(slots):
                raise SystemExit("gen_ui_art: the Codex column needs more tiles than it has")
            tiles[cell] = slots[len(tiles)]
        data[ty * 32 + tx] = tiles[cell]
    for cell, n in tiles.items():
        for y in range(8):
            for x in range(8):
                px[n // 16 * 8 + y][n % 16 * 8 + x] = cell[y][x]
    return data


def cry(written):
    """The CRY page: an ink-on-dark trace (colours 8-15 fade the line) and a parchment meter."""
    rows, _ = T.read_stock("pokedex/cry_screen_bg.png")
    fade = [tuple(round(a + (b - a) * k / 7) for a, b in zip(T.CLAY, T.PAPER)) for k in range(8)]
    write_indexed_png(T.out("graphics/pokedex/cry_screen_bg.png"), rows,
                      [(0, 0, 0), T.UMBER, (76, 62, 54)] + [(0, 0, 0)] * 5 + fade)
    rows, colors = T.read_stock("pokedex/cry_meter.png")
    colors = list(colors[:16])
    for i, c in {1: T.RUST, 2: T.INK, 4: (214, 130, 96), 6: T.SLATE, 8: T.SLATE, 9: T.STONE, 10: T.PARCHMENT_SHADE,
                 11: T.STONE, 12: T.PARCHMENT_SHADE, 13: T.PARCHMENT, 14: T.PARCHMENT, 15: T.PAPER}.items():
        colors[i] = c
    write_indexed_png(T.out("graphics/pokedex/cry_meter.png"), rows, colors)
    rows, _ = T.read_stock("pokedex/cry_meter_needle.png")
    write_indexed_png(T.out("graphics/pokedex/cry_meter_needle.png"), rows,
                      [(0, 0, 0), T.RUST, (206, 120, 90), (226, 176, 150), T.PAPER] + [(0, 0, 0)] * 11)
    written += [f"graphics/pokedex/{n}.png" for n in ("cry_screen_bg", "cry_meter", "cry_meter_needle")]


def build(written):
    palettes(written)
    cry(written)
    px, colors = T.read_stock("pokedex/menu.png")
    px = [list(r) for r in px]
    restripe(px)
    plate(px)
    menu_lines(px)
    data = list_screen(px)
    write_indexed_png(T.out("graphics/pokedex/menu.png"), px, BASE)
    with open(T.out("graphics/pokedex/list.bin"), "wb") as f:
        f.write(struct.pack("<%dH" % len(data), *data))
    sprites, _ = T.read_stock("pokedex/interface.png")
    sprites = [[0 if c == 12 else c for c in r] for r in sprites]   # the ball's spinning band
    write_indexed_png(T.out("graphics/pokedex/interface.png"), sprites, BASE)
    written += ["graphics/pokedex/menu.png", "graphics/pokedex/list.bin", "graphics/pokedex/interface.png"]
