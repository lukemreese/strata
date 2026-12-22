"""Stock words and signs baked into menu art: storage, the field card, the summary and the money sign.

Letters are drawn here as bitmaps in each sheet's own label style; everything else on the sheets
stays as it was. The field card also gets the notebook colours and, in place of badges, one
emblem per finished act (src/trainer_card.c fills them).
"""

from sprites.core.image import write_indexed_png
from sprites.items.grid import read_indexed
from . import theme as T

BITS = {
    "A": ".##./#..#/#..#/####/#..#/#..#/#..#", "C": ".###/#.../#.../#.../#.../#.../.###",
    "D": "###./#..#/#..#/#..#/#..#/#..#/###.", "E": "####/#.../#.../###./#.../#.../####",
    "F": "####/#.../#.../###./#.../#.../#...", "I": "###/.#./.#./.#./.#./.#./###",
    "L": "#.../#.../#.../#.../#.../#.../####", "M": "#...#/##.##/#.#.#/#.#.#/#...#/#...#/#...#",
    "N": "#..#/##.#/##.#/#.##/#.##/#..#/#..#", "O": ".##./#..#/#..#/#..#/#..#/#..#/.##.",
    "R": "###./#..#/#..#/###./#.#./#..#/#..#", "S": ".###/#.../#.../.##./...#/...#/###.",
    "T": "#####/..#../..#../..#../..#../..#../..#..", " ": "../../../../../../..",
}


def bitmap(text, bold=False):
    """Rows of booleans, 7 high, one column between letters. bold doubles the strokes sideways."""
    rows = [[] for _ in range(7)]
    for ch in text:
        for y, r in enumerate(BITS[ch].split("/")):
            cells = [c == "#" for c in r]
            if bold:
                cells = [a or b for a, b in zip(cells + [False], [False] + cells)]
            rows[y] += cells + [False]
    return [r[:-1] for r in rows]


def stamp(rows, bits, x0, y0, color, shadow=None, shadow_at=((1, 0), (0, 1), (1, 1))):
    """color and shadow: an index, or a function of the letter row."""
    pick = lambda c, y: c(y) if callable(c) else c
    on = {(x0 + x, y0 + y): y for y, r in enumerate(bits) for x, b in enumerate(r) if b}
    if shadow is not None:
        for (x, y), r in on.items():
            for dx, dy in shadow_at:
                if (x + dx, y + dy) not in on:
                    rows[y + dy][x + dx] = pick(shadow, r)
    for (x, y), r in on.items():
        rows[y][x] = pick(color, r)


def clear(rows, x0, y0, x1, y1, c):
    for y in range(y0, y1):
        for x in range(x0, x1):
            rows[y][x] = c


def sheet(rel):
    rows, colors = T.read_stock(rel)
    return [list(r) for r in rows], colors


def save(rel, rows, colors, written):
    write_indexed_png(T.out("graphics/" + rel), rows, colors, 8)
    written.append("graphics/" + rel)


def storage(written):
    rel = "pokemon_storage/menu.png"
    rows, colors = sheet(rel)
    clear(rows, 14, 4, 68, 14, 2)                     # "PKMN DATA" -> "ANIMAL"
    bits = bitmap("ANIMAL", bold=True)
    around = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
    stamp(rows, bits, 40 - len(bits[0]) // 2, 5, lambda y: 14 if y < 3 else 10 if y < 6 else 5, 3, around)
    # The TEAM button: its tiles in tilemap order (party_menu.bin, the last two rows).
    tiles = [[0x28, 0x29, 0x2A, 0x2B, 0x2C, 0x2D, 0x2E, 0x2F, 0x66], [0x38, 0x39, 0x3A, 0x3B, 0x3C, 0x3D, 0x3E, 0x3F, 0x67]]
    face, letter, edge = 30, 24, 23
    at = lambda x, y: (tiles[y // 8][x // 8] % 16 * 8 + x % 8, tiles[y // 8][x // 8] // 16 * 8 + y % 8)
    button = [[rows[at(x, y)[1]][at(x, y)[0]] for x in range(72)] for y in range(16)]
    button = [[face if v in (letter, edge) else v for v in r] for r in button]
    bits = bitmap("TEAM")
    stamp(button, bits, 35 - len(bits[0]) // 2, 4, letter, edge)
    for y in range(16):
        for x in range(72):
            sx, sy = at(x, y)
            rows[sy][sx] = button[y][x]
    save(rel, rows, colors, written)


def summary(written):
    rel = "summary_screen/tiles.png"
    rows, colors = sheet(rel)
    clear(rows, 0, 112, 72, 120, 7)                   # "TRAINER MEMO" -> "FIELD MEMO"
    stamp(rows, bitmap("FIELD MEMO"), 2, 112, 2, 6)
    clear(rows, 72, 72, 112, 80, 39)                  # "RIBBON" -> "DIET"
    stamp(rows, bitmap("DIET"), 74, 72, 2, 6)
    save(rel, rows, colors, written)


def blob(color, *spans):
    """Emblem helper: {(x, y): color} from (y, x0, x1) spans."""
    return {(x, y): color for y, x0, x1 in spans for x in range(x0, x1 + 1)}


def disc(color, cx, cy, r):
    return {(x, y): color for x in range(16) for y in range(16) if (x - cx) ** 2 + (y - cy) ** 2 <= r * r}


# Emblem palette, then one emblem per act: what its rocks are known for.
EMBLEM = [(0, 0, 0), T.PAPER, T.PARCHMENT_SHADE, T.STONE, T.SLATE, T.INK, T.RUST, T.OCHRE, T.OCHRE_SHADE, T.MOSS,
          (128, 160, 96), (72, 108, 132), (148, 184, 200), T.CLAY, (214, 120, 60), T.UMBER]
PAGE, BONE, STONE, SLATE, INK, RUST, OCHRE, GOLD, MOSS, LEAF, DEEP, WATER, CLAY, ORANGE, UMBER = range(1, 16)


def emblems():
    out = []
    # 1 Hell Creek: a tyrannosaur tooth.
    e = blob(BONE, (2, 5, 10), (3, 5, 10), (4, 5, 10), (5, 5, 10), (6, 5, 9), (7, 5, 9), (8, 5, 8), (9, 5, 8),
             (10, 4, 7), (11, 4, 6), (12, 4, 5), (13, 4, 4))
    e.update(blob(CLAY, (2, 5, 10), (3, 5, 10), (4, 5, 10)))
    e.update(blob(STONE, (5, 9, 10), (6, 9, 9), (7, 8, 9), (8, 8, 8), (9, 7, 8), (10, 7, 7), (11, 6, 6)))
    out.append(e)
    # 2 The impact winter: a fern frond, first up through the ash.
    e = blob(SLATE, (13, 1, 14), (14, 1, 14), (12, 3, 12))
    e.update({(8, y): MOSS for y in range(2, 13)})
    for i, y in enumerate((4, 6, 8, 10)):
        for k in range(1, 3 + i):
            e[8 - k, y - (k > 2)] = e[8 + k, y - (k > 2)] = LEAF
    out.append(e)
    # 3 Corral Bluffs: a split concretion with bone inside.
    e = disc(CLAY, 7.5, 7.5, 6.4)
    e.update(disc(OCHRE, 7.5, 7.5, 4.6))
    e.update(blob(PAGE, (6, 5, 6), (7, 5, 10), (8, 5, 10), (9, 9, 10)))
    out.append(e)
    # 4 The PETM: a hot sun.
    e = disc(ORANGE, 7.5, 7.5, 4.2)
    e.update(disc(OCHRE, 7.5, 7.5, 3.0))
    for x, y in ((7, 1), (8, 1), (7, 14), (8, 14), (1, 7), (1, 8), (14, 7), (14, 8), (3, 3), (12, 3), (3, 12), (12, 12),
                 (7, 2), (8, 2), (7, 13), (8, 13), (2, 7), (2, 8), (13, 7), (13, 8)):
        e[x, y] = RUST
    out.append(e)
    # 5 Green River: a fish on a slab.
    e = blob(BONE, *[(y, 1, 14) for y in range(3, 13)])
    e.update(blob(CLAY, (5, 5, 8), (6, 4, 10), (7, 3, 11), (8, 3, 11), (9, 4, 10), (10, 5, 8),
                  (5, 12, 13), (6, 11, 12), (9, 11, 12), (10, 12, 13)))
    e[4, 7] = PAGE
    out.append(e)
    # 6 White River: a banded butte.
    e = {}
    for i, y in enumerate(range(3, 14)):
        half = 2 + i // 2
        e.update(blob((BONE, RUST, BONE, GOLD)[i // 2 % 4], (y, 7 - half, 8 + half)))
    out.append(e)
    # 7 Ashfall: a volcano and its ash.
    e = {}
    for i, y in enumerate(range(7, 14)):
        e.update(blob(UMBER, (y, 6 - i, 9 + i) if i < 6 else (y, 1, 14)))
    e.update(blob(RUST, (7, 6, 9), (8, 7, 8), (9, 7, 7)))
    e.update(blob(STONE, (2, 5, 11), (3, 4, 12), (4, 5, 11), (5, 7, 9), (6, 7, 8)))
    out.append(e)
    # 8 The Ice Age: a snowflake.
    e = {}
    for k in range(-6, 7):
        e[7 + (k > 0), 7 + k] = DEEP
        e[7 + k, 7] = DEEP
        if abs(k) < 5:
            e[7 + k, 7 + k] = e[7 + k, 7 - k] = WATER
    for x, y in ((5, 2), (9, 2), (5, 12), (9, 12), (2, 5), (2, 9), (12, 5), (12, 9)):
        e[x, y] = DEEP
    out.append(e)
    return out


def card(written):
    rel = "trainer_card/tiles.png"
    rows, colors = sheet(rel)
    clear(rows, 0, 68, 91, 76, 13)                    # "TRAINER CARD" -> "FIELD CARD"
    bits = bitmap("FIELD CARD", bold=True)
    stamp(rows, bits, 46 - len(bits[0]) // 2, 69, 15)
    clear(rows, 48, 0, 90, 8, 10)                     # "BADGES" -> "ACTS DONE"
    stamp(rows, bitmap("ACTS DONE"), 49, 0, 6)
    # The disc behind the portrait was a ball with a band and a button: plain stripes (tile 4) there.
    for t in (0x2E, 0x2F, 0x3E, 0x3F, 0x4C, 0x4E):
        for y in range(8):
            for x in range(8):
                rows[t // 16 * 8 + y][t % 16 * 8 + x] = rows[y][4 * 8 + x]
    save(rel, rows, colors, written)
    art = [[0] * 128 for _ in range(16)]
    for i, e in enumerate(emblems()):
        for (x, y), c in e.items():
            art[y][i * 16 + x] = c
    write_indexed_png(T.out("graphics/trainer_card/badges.png"), art, EMBLEM)
    written.append("graphics/trainer_card/badges.png")
    pal = T.stock_pal("trainer_card/green.pal")
    for i, c in {2: T.PAPER, 6: T.UMBER, 7: T.BARK, 8: T.CLAY, 9: T.PARCHMENT, 10: T.OCHRE, 11: T.PARCHMENT_SHADE,
                 12: T.STONE, 13: T.SAND, 28: T.SAND, 29: T.SAND_SHADE}.items():
        pal[i] = c
    T.save_pal("graphics/trainer_card/green.pal", pal, written)
    pal = T.stock_pal("trainer_card/female_bg.pal")
    pal[12], pal[13] = T.SAND, T.SAND_SHADE
    T.save_pal("graphics/trainer_card/female_bg.pal", pal, written)


DOLLAR_TALL = "..#../.####/#.#../#.#../.###./..#.#/..#.#/####./..#.."
DOLLAR_SMALL = "..#../.####/#.#../.###./..#.#/####./..#.."
# font: (glyph, left, top). The glyph replaces the stock currency sign (charmap B7) in its cell.
FONTS = {"normal": (DOLLAR_TALL, 0, 3), "narrow": (DOLLAR_TALL, 0, 3), "narrower": (DOLLAR_TALL, 0, 3),
         "short": (DOLLAR_TALL, 1, 2), "short_narrow": (DOLLAR_TALL, 1, 2), "short_narrower": (DOLLAR_TALL, 1, 2),
         "small": (DOLLAR_SMALL, 1, 4), "small_narrow": (DOLLAR_SMALL, 1, 4), "small_narrower": (DOLLAR_SMALL, 1, 4)}


def money(written):
    cx, cy = 0xB7 % 16 * 16, 0xB7 // 16 * 16
    for font, (glyph, left, top) in FONTS.items():
        rel = f"graphics/fonts/latin_{font}.png"
        rows, colors = read_indexed(T.out(rel))
        rows = [list(r) for r in rows]
        for y in range(cy, cy + 16):
            for x in range(cx, cx + 16):
                if rows[y][x]:
                    rows[y][x] = 3
        stamp(rows, [[c == "#" for c in r] for r in glyph.split("/")], cx + left, cy + top, 1, 2)
        write_indexed_png(T.out(rel), rows, colors, 8)
        written.append(rel)


def build(written):
    storage(written)
    summary(written)
    card(written)
    money(written)
