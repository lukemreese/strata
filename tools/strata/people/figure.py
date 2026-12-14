"""Overworld figures, drawn pixel by pixel in palette roles.

A figure is 23 rows tall (head 9, torso 7, legs 7) and 10 wide, with 1 px of automatic outline
outside that: adults, not children with big heads. Parts are small letter grids stamped from
back to front; garments are rules over the torso and leg areas. Light comes from the upper left.

`draw(spec, view, pose, w)` returns rows of palette indices. Views: S, N, W (east is W mirrored
by the engine). Poses: see POSES.
"""

from sprites.core.geom import clamp

# letters of the stamps: ramp role and level (role "hair" etc. resolved through the spec)
LETTERS = {
    "o": ("outline", 0),
    "1": ("skin", 0), "2": ("skin", 1), "3": ("skin", 2),
    "h": ("hair", 0), "H": ("hair", 1), "u": ("hair", -1),
    "c": ("hat", 0), "C": ("hat", 1), "L": ("hat", 2),
    "n": ("band", 0), "N": ("band", 1),
    "e": ("outline", 0),
    "w": ("grey", 1), "W": ("grey", 2), "g": ("grey", 0),
    "t": ("legs", 0), "T": ("legs", 1), "Y": ("legs", 2),
    "b": ("boots", 0), "B": ("boots", 1),
    "p": ("pack", 0), "P": ("pack", 1), "Q": ("pack", 2),
}

# ---------------------------------------------------------------------------
# heads: 10 wide, rows 0-8 (hats may start at row -3)
# ---------------------------------------------------------------------------
HEAD = {
    "S": ["..333322..",
          ".33333322.",
          "3333333322",
          "3333333322",
          "3333333322",
          "33e33e3322".replace("33e33e3322", "333e33e322"),
          "233e33e321",
          ".23333321.",
          "..122211.."],
    "W": ["...333322.",
          "..33333322",
          ".333333332",
          ".333333332",
          ".333333322",
          ".3e3333122",
          "33e3333222",
          ".333333221",
          "..222211.."],
}
HEAD["N"] = ["..222211..", ".22222211.", "2222222211", "2222222211", "2222222211",
             "2222222211", "1222222211", ".12222211.", "..111111.."]

# hair styles: {view: (x, y, rows)}, stamped over the head; `behind` is stamped before the torso
# is drawn in N view order (after it), e.g. a braid hanging down the back.
HAIR = {
    "short": {
        "S": (0, -1, ["..HHHHHh..", ".HHHHHHHh.", "HHHHHHHHhh", "HHHHhHHHhh", "Hh.....hhh"[:10], "H........h"]),
        "W": (0, -1, ["...HHHHh..", "..HHHHHHh.", ".HHHHHHHhh", ".HHHHHHHhh", "...hHHHHhh", ".....HHHhh", "......hHhh",
                      "......hhh."]),
        "N": (0, -1, ["..HHHHHh..", ".HHHHHHHh.", "HHHHHHHHhh", "HHHHHHHHhh", "HHHHHHHHhh", "HHHHHHHhhh", "HHHHHHHhhh",
                      ".hHHHHhhh.", "..hhhhhh.."]),
    },
    "crop": {
        "S": (0, 0, ["..HHHHhh..", ".HHHHHHhh.", "HHhhhhhhhh", "h........h", "h........h"]),
        "W": (0, 0, ["...HHHhh..", "..HHHHHhh.", "..hHHHHHhh", "....hHHhhh", ".....hHhhh", "......hhhh"]),
        "N": (0, 0, ["..HHHHhh..", ".HHHHHHhh.", "HHHHHHHHhh", "HHHHHHHhhh", "HHHHHHHhhh", "hHHHHHhhhh", ".hhhhhhhh."]),
    },
    "swept": {
        "S": (0, -1, ["...HHHHh..", ".HHHHHHHh.", "HHHHHHHHHh", "HHhHHHHHhh", "Hh...hhhhh", "h........h"]),
        "W": (0, -1, ["..HHHHHh..", ".HHHHHHHh.", "HHHHHHHHhh", ".hHHHHHHhh", "....hHHHhh", ".....HHHhh", "......hhhh",
                      ".......hh."]),
        "N": (0, -1, ["..HHHHHh..", ".HHHHHHHh.", "HHHHHHHHhh", "HHHHHHHHhh", "HHHHHHHhhh", "HHHHHHHhhh", "hHHHHHhhhh",
                      ".hhhhhhhh."]),
    },
    "bald": {
        "S": (0, 4, ["h........h", "H........h", "h........h"]),
        "W": (0, 4, [".......Hhh", "......HHhh", "......hHhh", ".......hh."]),
        "N": (0, 4, ["HHHHHHHhhh", "HHHHHHHhhh", "hHHHHHhhhh", ".hhhhhhhh."]),
    },
    "bun": {
        "S": (0, -4, ["....HHh...", "...HHHhh..", "....ooo...", "..HHHHHh..", ".HHHHHHHh.", "HHHHhHHHhh", "HHh...hHhh", "Hh......hh",
                      "h........h"]),
        "W": (0, -1, ["...HHHHh..", "..HHHHHHhoHH", ".HHHHHHHhoHHhh", ".HHHHHHHhohhh", "...hHHHHhh", ".....HHHhh", "......hhhh"]),
        "N": (0, -4, ["....HHh...", "...HHHhh..", "...HHhhh..", "..Hoooooh.", ".HHHHHHHh.", "HHHHHHHHhh", "HHHHHHHHhh", "HHHHHHHHhh",
                      "hHHHHHHhhh", "hhHHHHhhhh", ".hhhhhhhh."]),
    },
    "lowbun": {
        "S": (0, -1, ["..HHHHHh..", ".HHHHhHHh.", "HHHHh.hHhh", "HHh....hhh", "Hh......hh", "h........h"]),
        "W": (0, -1, ["...HHHHh..", "..HHHHHHh.", ".HHHHHHHhh", "..hHHHHHhh", "....hHHHhh", ".....HHHHhHH", "......hHhhHHh",
                      ".......hhhHhh", "..........hh"]),
        "N": (0, -1, ["..HHHHHh..", ".HHHHHHHh.", "HHHHHHHHhh", "HHHHHHHHhh", "HHHHHHHHhh", "HHhhhhhHhh", "HhHHHHhhhh",
                      ".hHHHHhhh.", "..HHhhh...", "...hhh...."]),
    },
    "ponytail": {
        "S": (0, -1, ["..HHHHHh..", ".HHHHHHHh.", "HHHHHHHHhh", "HHhHhHHHhh", "Hh......hh", "H........h", "H........h"]),
        "W": (0, -1, ["...HHHHh..", "..HHHHHHhHH", ".HHHHHHHhHHHh", "..HHHHHHhhHHh", "...hHHHHhhHHh", ".....HHHh.HHh",
                      "......hhh.HHh", "..........Hhh", "..........hh"]),
        "N": (0, -1, ["..HHHHHh..", ".HHHHHHHh.", "HHHHHHHHhh", "HHHhHhHHhh", "HHHHHHhHhh", "HHhHHHhHhh", "hHhHHHhhhh",
                      ".hhHHHhhh.", "...HHHh...", "...HHhh...", "...hHh....", "....h....."]),
    },
    "bob": {
        "S": (0, -1, ["..HHHHHh..", ".HHHHHHHh.", "HHHHHHHHhh", "HHHHHHHHhh", "HHhhhhhhhh", "Hh......hh", "HH......hh",
                      "HHh....hhh", "hh......hh"]),
        "W": (0, -1, ["...HHHHh..", "..HHHHHHh.", ".HHHHHHHhh", ".HHHHHHHHhh", ".hhHHHHHHhh", "....HHHHHhh", "....HHHHHhh",
                      "....hHHHhhh", ".....hhhhh."]),
        "N": (0, -1, ["..HHHHHh..", ".HHHHHHHh.", "HHHHHHHHhh", "HHHHHHHHhh", "HHHHHHHHhh", "HHHHHHHhhh", "HHHHHHHhhh",
                      "HHHHHHhhhh", "hhHhHhhhhh", ".h.hhh.hh."]),
    },
    "braid": {
        "S": (0, -1, ["..HHHHHh..", ".HHHhHHHh.", "HHHh.hHHhh", "HHh...hHhh", "Hh......hh", "H........h", "H........h",
                      "h.......Hh", "........HH", "........hH", "........HH", "........hH", "........hh"]),
        "W": (0, -1, ["...HHHHh..", "..HHHHHHh.", ".HHHHHHHhh", "..hHHHHHhh", "....HHHHhh", ".....HHHHhh", "......HHHhh",
                      ".......hHHh", "........Hhh", "........HHh", "........hHh", "........HHh", ".........h"]),
        "N": (0, -1, ["..HHHHHh..", ".HHHHHHHh.", "HHHHhHHHhh", "HHHHhHHHhh", "HHHHHHHHhh", "HHHHHHHhhh", "hHHHHHHhhh",
                      ".hhHHHhhh.", "...hHHh...", "...HHhh...", "...hHHh...", "...HHhh...", "...hHHh...", "....hh...."]),
    },
    "afro": {
        "S": (-1, -3, ["...HHHHHh...", ".HHHHHHHHhh.", ".HHHhHHhHHhh", "HHHHHHHHHHhh", "HHhHHHhHHhhh", "HHHhhhhhHhhh", "Hhh......hhh",
                       "HH........hh", "hh........hh", ".h........h."]),
        "W": (-1, -3, ["....HHHHHh..", "..HHHHHHHhh.", ".HHhHHHhHHhh", ".HHHHHHHHHhh", ".HHHHhHHHhHhh", "..hhHHHHHHhhh", ".....hHHhHhhh",
                       "......HHHhhh", ".......hHhh.", "........hh.."]),
        "N": (-1, -3, ["...HHHHHh...", ".HHHHHHHHhh.", ".HHHhHHhHHhh", "HHHHHHHHHHhh", "HHhHHHhHHhhh", "HHHHHHHHHhhh", "HHHhHHHhHhhh",
                       "HHHHHHHHhhhh", "hHHhHHhhhhh.", ".hhhhhhhhh..", "..hhhhhh...."]),
    },
    "curly": {
        "S": (-1, -2, ["...HhHHhH...", ".HHHHHhHHhh.", ".HhHHHHHhHhh", "HHHHhHhHHHhh", "HhHh....hhhh", "HHh......hHh", "hHh......hhh",
                       ".hh......hh."]),
        "W": (-1, -2, ["....HhHHh...", "..HHHHhHHhh.", ".HhHHHHHhHhh", "..HHhHHhHHhhh", "...hHhHHHhHhh", "......HhHHhhh", "......hHHhhh",
                       ".......hhhh."]),
        "N": (-1, -2, ["...HhHHhH...", ".HHHHHhHHhh.", ".HhHHHHHhHhh", "HHHHhHhHHHhh", "HhHHHHHHhHhh", "HHHhHHhHHhhh", "hHHHHHHhHhhh",
                       ".hHhHHhhhhh.", "..hhhhhhhh.."]),
    },
}

# hats sit over the hair (whose rows above the brim are clipped: `clip` = first row hair may use)
HATS = {
    "cap": {"clip": 2,
            "S": (0, -2, ["...LLCC...", "..LLCCCCc.", ".LLCCCCCcc", ".LCCCCCCcc", ".cCCCCCCc.", "..cccccc.."]),
            "W": (-2, -2, [".....LLCCc..", "....LLCCCCc.", "...LLCCCCCcc", "...LCCCCCCcc", ".CCCCCccccc.", ".cccc......."]),
            "N": (0, -2, ["...LLCC...", "..LLCCCCc.", ".LLCCCCCcc", ".LCCCCCCcc", ".CCC..Cccc", "..Cccccc.."])},
    "brim": {"clip": 2,   # wide-brimmed field hat
             "S": (-2, -2, ["....LLCCCc....", "...LLCCCCcc...", "...LCCCCCcc...", "...nNNNNNnn...", ".LLCCCCCCCCcc.", "cccccccccccccc"]),
             "W": (-2, -2, ["....LLCCCc....", "...LLCCCCcc...", "...LCCCCCcc...", "...nNNNNNnn...", "LLCCCCCCCCCcc.", ".ccccccccccccc"]),
             "N": (-2, -2, ["....LLCCCc....", "...LLCCCCcc...", "...LCCCCCcc...", "...nNNNNNnn...", ".LLCCCCCCCCcc.", "cccccccccccccc"])},
    "cowboy": {"clip": 2,
               "S": (-2, -3, ["....LCcCCc....", "...LLCcCCcc...", "...LLCCCCcc...", "...LCCCCCcc...", "L..nnnnnnnn..c", "CLLCCCCCCCCccc",
                              ".cCCCccccCcc.."]),
               "W": (-2, -3, [".....LCCCc....", "...LLCCCCCc...", "...LLCCCCcc...", "...LCCCCCcc...", "...nnnnnnnn..c", "LLLCCCCCCCCccc",
                              ".cccccccccccc."]),
               "N": (-2, -3, ["....LCcCCc....", "...LLCcCCcc...", "...LLCCCCcc...", "...LCCCCCcc...", "L..nnnnnnnn..c", "CLLCCCCCCCCccc",
                              ".cCCCccccCcc.."])},
    "bucket": {"clip": 2,
               "S": (-1, -2, ["...LLCCCc...", "..LLCCCCCc..", "..LCCCCCcc..", "..LCCCCCcc..", ".LCCCCCCCcc.", "LCCccccccccc"]),
               "W": (-1, -2, ["...LLCCCc...", "..LLCCCCCc..", "..LCCCCCcc..", "..LCCCCCcc..", ".LCCCCCCCcc.", "LCCccccccccc"]),
               "N": (-1, -2, ["...LLCCCc...", "..LLCCCCCc..", "..LCCCCCcc..", "..LCCCCCcc..", ".LCCCCCCCcc.", "LCCccccccccc"])},
    "hardhat": {"clip": 2,
                "S": (-1, -3, ["....LLCC....", "...LLCCCc...", "..LLLCCCcc..", ".LLCLCCcCcc.", ".LLCLCCcCcc.", ".cCCCCCCCcc.", "..cccccccc.."]),
                "W": (-1, -3, ["....LLCC....", "...LLCCCc...", "..LLCCCCcc..", ".LLCCLCCCcc.", ".LCCCLCCCcc.", "LCCCCCCCCcc.", "cccc........"]),
                "N": (-1, -3, ["....LLCC....", "...LLCCCc...", "..LLLCCCcc..", ".LLCLCCcCcc.", ".LLCLCCcCcc.", ".cCCCCCCCcc.", "..cccccccc.."])},
}

# facial hair and eyewear over the S and W faces
FACE = {
    "beard": {"S": (0, 5, ["h........h", "Hh......hh", ".HHuuuuhh.", "..HHHHhh.."]), "W": (0, 5, ["......hh..", "......Hh..", ".uuHHHhh..", ".HHHHhh..."])},
    "goatee": {"S": (0, 7, ["...uHHu...", "...HHHh..."]), "W": (0, 7, [".uHH......", "..HHh....."])},
    "moustache": {"S": (0, 7, ["...HHHH...", "..Hu..uH.."]), "W": (0, 7, [".HHH......", "...h......"])},
    "glasses": {"S": (0, 5, [".gWegWeg..", "..We.We..."]), "W": (0, 5, [".Weggg....", ".We......."])},
    "shades": {"S": (0, 5, [".ogooogo..", "..oo..oo.."]), "W": (0, 5, [".goooo....", ".oo......."])},
}


class Grid:
    def __init__(self, w, h, spec, pal, ox, oy):
        self.w, self.h, self.spec, self.pal, self.ox, self.oy = w, h, spec, pal, ox, oy
        self.px = [[0] * w for _ in range(h)]
        self.clip_y = None   # nothing is drawn at or below this canvas row

    def color(self, role, lvl):
        name = self.spec.ramp(role)
        shift = 0
        if isinstance(name, tuple):   # ("grey", -1): the ramp, darkened or lightened
            name, shift = name
        n = len(self.pal.index[name])
        if n == 2 and role != "hair":       # two-tone ramps: the light step repeats
            lvl = (0, 1, 1)[lvl]
        return self.pal.index[name][clamp(lvl + shift, 0, n - 1)]

    def put(self, x, y, role, lvl=1):
        x, y = x + self.ox, y + self.oy
        if 0 <= x < self.w and 0 <= y < self.h and (self.clip_y is None or y < self.clip_y):
            self.px[y][x] = self.color(role, lvl)

    def stamp(self, x, y, rows, clip=None):
        for dy, row in enumerate(rows):
            if clip is not None and y + dy < clip:
                continue
            for dx, ch in enumerate(row):
                if ch != ".":
                    self.put(x + dx, y + dy, *LETTERS[ch])

    def outline(self):
        o = self.pal.get("outline")
        add = []
        for y in range(self.h):
            for x in range(self.w):
                if self.px[y][x] or (self.clip_y is not None and y >= self.clip_y):
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    qx, qy = x + dx, y + dy
                    if 0 <= qx < self.w and 0 <= qy < self.h and self.px[qy][qx]:
                        add.append((x, y))
                        break
        for x, y in add:
            self.px[y][x] = o


# ---------------------------------------------------------------------------
# poses: dy = whole-body drop, head = (dx, dy) extra, legs = key in LEGS, arms = key
# ---------------------------------------------------------------------------
POSES = {
    "stand": dict(dy=0, legs="stand", arms="down"),
    "step1": dict(dy=1, legs="step1", arms="swing1"),
    "step2": dict(dy=1, legs="step2", arms="swing2"),
    "run0": dict(dy=1, legs="pass", arms="bent0", lean=1),
    "run1": dict(dy=2, legs="run1", arms="bent1", lean=1),
    "run2": dict(dy=2, legs="run2", arms="bent2", lean=1),
    "reach": dict(dy=0, legs="stand", arms="reach"),
    "cast": dict(dy=0, legs="stand", arms="cast"),
    "hold": dict(dy=0, legs="stand", arms="hold"),
}

# legs start at row 16. x is in head columns (0-9).
LEGS = {
    "S": {
        "stand": (1, ["YTTTTTTt", "YTTttTTt", "YTT..TTt", "YTT..TTt", "YTt..Ttt", "BBb..BBb", "BBb..BBb"]),
        "step1": (1, ["YTTTTTTt", "YTTttTTt", "YTT.tTTt", "YTT.tTt.", "YTt.BBb.", "BBb.....", "BBb....."]),
        "pass": (1, ["YTTTTTTt", "YTTttTTt", "YTT..TTt", "YTT..Ttt", "BBb..BBb", "BBb..BBb"]),
        "run1": (1, ["YTTTTTTt", "YTTttTTt", "YTT.tTTt", "YTt.BBb.", "BBb.bb..", "BBb....."]),
    },
    "W": {
        "stand": (2, [".YTTTt", ".YTTTt", ".YTTt.", ".YTTt.", ".YTTt.", ".BBBb.", "BBBBb."]),
        "step1": (0, ["..YTTTTt.", "..YTTTTt.", ".YTTtttt.", ".YTT.ttt.", "YTt...tttb", "BBb....bbb", "BBBb...bb."]),
        "step2": (0, ["..YTTTTt.", "..tYTTTTt.", ".tttYTTt.", ".ttt.YTTt", "ttt...YTTb", "bbb....BBb", "bbbb...BB."]),
        "pass": (1, ["..YTTTt.", "..YTTTt.", "..YTTttt", "..YTt.tbb", "..YTt..b.", ".BBBb....", "BBBBb...."]),
        "run1": (-1, ["...YTTTTt..", "..YTTTTTt..", ".YTTttttt..", "YTTt...tttbb", "BBt.....ttbb", "BBB........"]),
        "run2": (-1, ["...YTTTTt..", "..ttTTTTTt..", ".tttt.YTTt..", "ttt....YTTBB", "bbt.....TTBB", "bbb........"]),
    },
}


def mirror(x, rows):
    """Mirrors a leg stamp about the body's centre and swaps its light and dark sides."""
    swap = str.maketrans("YtBb", "tYBb")
    w = max(len(r) for r in rows)
    out = []
    for r in rows:
        r = r.ljust(w, ".")[::-1]
        out.append(r.translate(swap).replace("bBB", "BBb").replace("bb.", "bb."))
    return 10 - x - w, out


LEGS["S"]["step2"] = mirror(*LEGS["S"]["step1"])
LEGS["S"]["run2"] = mirror(*LEGS["S"]["run1"])
LEGS["N"] = LEGS["S"]


def draw_legs(g, spec, view, key):
    x, rows = LEGS[view][key]
    style = spec.bottom
    heavy = spec.build == "heavy"
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch == ".":
                continue
            role, lvl = LETTERS[ch]
            if style == "shorts" and role == "legs" and dy >= 3:
                role = "skin"
            g.put(x + dx, 16 + dy, role, lvl)
    if heavy:
        for dy in (0, 1):
            if view == "W":
                g.put(2, 16 + dy, "legs", 2)
                g.put(8, 16 + dy, "legs", 0)
            else:
                g.put(0, 16 + dy, "legs", 2)
                g.put(9, 16 + dy, "legs", 0)
    if style == "waders":
        pass
    if style == "skirt":
        rows_n = 4
        for dy in range(rows_n):
            a, b = (1, 9) if view != "W" else (2, 8)
            a, b = a - (dy > 1), b + (dy > 1)
            for xx in range(a, b):
                g.put(xx, 16 + dy, "legs", 2 if xx <= a + 1 else 0 if xx >= b - 2 else 1)


# ---------------------------------------------------------------------------
# torso: rows 9-15
# ---------------------------------------------------------------------------
def span(spec, view):
    """(first, last) torso column without the arms."""
    if view == "W":
        return (2, 8) if spec.build == "heavy" else (3, 7)
    return (1, 8) if spec.build == "heavy" else (2, 7)


def level(x, a, b):
    return 2 if x == a else 0 if x == b else 1


def draw_torso(g, spec, view):
    a, b = span(spec, view)
    top = spec.top
    outer = top in ("vest", "jacket", "coat", "blazer", "apron", "waders", "overalls")
    role = "outer" if outer else "shirt"
    for y in range(9, 16):
        for x in range(a, b + 1):
            g.put(x, y, role, level(x, a, b) if y > 9 else 2)
    mid = (4, 5)
    if view == "S":
        if top in ("vest", "jacket", "coat"):       # open front: shirt shows in the middle
            for y in range(9, 16):
                g.put(4, y, "shirt", 2)
                g.put(5, y, "shirt", 1)
                g.put(6 if y > 10 else 5, y, role, 0)
        elif top == "blazer":
            for y in range(9, 13):
                for x in range(4 if y > 10 else 3, 6 if y > 10 else 7):
                    g.put(x, y, "grey", 2)
            for y in range(9, 14):
                g.put(5 if y < 13 else 4, y, "band", 1)
            for y in range(13, 16):
                g.put(5, y, role, 0)
        elif top in ("apron", "waders", "overalls"):
            for x in range(a, b + 1):               # bib: shirt at the shoulders, straps over it
                g.put(x, 9, "shirt", 2 if x < b else 1)
                g.put(x, 10, "shirt", 1)
            for y in (9, 10):
                g.put(a + 1, y, role, 1)
                g.put(b - 1, y, role, 0)
            if top == "apron":
                for y in range(11, 16):
                    g.put(a, y, "shirt", 1)
                    g.put(b, y, "shirt", 0)
                g.put(mid[0], 13, role, 0)
                g.put(mid[1], 13, role, 0)
            else:
                g.put(a + 1, 11, "grey", 2)
                g.put(b - 1, 11, "grey", 2)
        else:
            g.put(4, 9, "shirt", 0)                 # collar and buttons
            g.put(5, 9, "shirt", 0)
            if top == "shirt":
                for y in (11, 13):
                    g.put(5, y, "shirt", 0)
            if top == "plaid":
                for y in range(10, 16):
                    for x in range(a, b + 1):
                        if y % 3 == 0 or x % 3 == 0:
                            g.put(x, y, "shirt", 0 if y % 3 == 0 and x % 3 == 0 else 2)
            if top == "hoodie":
                for x in (3, 4, 5, 6):
                    g.put(x, 9, "shirt", 0)
                g.put(4, 11, "grey", 2)
                g.put(5, 11, "grey", 2)
                for x in range(3, 7):
                    g.put(x, 14, "shirt", 0)
    elif view == "N":
        if top in ("apron", "waders", "overalls"):
            for y in range(9, 16 if top == "apron" else 13):
                for x in range(a, b + 1):
                    g.put(x, y, "shirt", level(x, a, b))
            for y in range(9, 14):
                g.put(3 if y < 12 else 4, y, role, 1)
                g.put(6 if y < 12 else 5, y, role, 0)
            if top == "apron":
                for x in range(a, b + 1):
                    g.put(x, 14, role, 1)
        if top == "hoodie":
            for x in (3, 4, 5, 6):
                g.put(x, 10, "shirt", 0)
        if top == "plaid":
            for y in range(10, 16):
                for x in range(a, b + 1):
                    if y % 3 == 0 or x % 3 == 0:
                        g.put(x, y, "shirt", 0 if y % 3 == 0 and x % 3 == 0 else 2)
        if top == "blazer":
            g.put(5, 14, role, 0)
            g.put(5, 15, role, 0)
    else:   # W
        if top in ("vest", "jacket", "coat", "blazer"):
            for y in range(9, 16):
                g.put(a, y, "shirt" if top != "blazer" else "grey", 2)
        elif top in ("apron", "waders", "overalls"):
            for y in (9, 10):
                for x in range(a, b + 1):
                    g.put(x, y, "shirt", level(x, a, b))
                g.put(a + 1, y, role, 1)
            for y in range(11, 16):
                for x in range(a + 2 if top == "apron" else b, b + 1):
                    g.put(x, y, "shirt", level(x, a, b))
        elif top == "plaid":
            for y in range(10, 16):
                for x in range(a, b + 1):
                    if y % 3 == 0 or x % 3 == 0:
                        g.put(x, y, "shirt", 0 if y % 3 == 0 and x % 3 == 0 else 2)
    if spec.belt:
        for x in range(a, b + 1):
            g.put(x, 15, "boots", 0)
        if view == "S":
            g.put(5 if spec.build == "heavy" else 4, 15, "grey", 2)


def draw_coat_tail(g, spec, view):
    """The skirt of a long coat (lab coat) or apron, over the legs."""
    a, b = span(spec, view)
    if spec.top == "coat":
        for y in range(16, 20):
            for x in range(a - 1, b + 2):
                if view == "S" and x in (4, 5) and y > 16:
                    continue
                g.put(x, y, "outer", 2 if x <= a else 0 if x >= b else 1)
            if view == "S":
                g.put(6, y, "outer", 0)
    elif spec.top == "apron" and view != "N":
        for y in range(16, 19):
            for x in range(a + (view == "S"), b + (1 if view == "S" else -1) - (view == "S")):
                g.put(x, y, "outer", 1 if y < 18 else 0)


def sleeve(spec, lvl, row, short):
    """Role and level of the sleeve at arm row `row` (0 = shoulder)."""
    if short and row >= 2:
        return "skin", lvl
    return ("outer" if spec.top in ("jacket", "coat", "blazer") else "shirt"), lvl


def arm(g, spec, pts, shade, w=2):
    """An arm as a list of (x, y) tops of `w` px wide rows, shoulder first; the last is the hand."""
    short = spec.sleeves == "short"
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        for k in range(w):
            lvl = {"L": (2, 1), "R": (1, 0), "F": (0, 0), "M": (2, 1)}[shade][min(k, 1)]
            if w == 3:
                lvl = (2, 1, 0)[k]
            if i >= n - 2:
                g.put(x + k, y, "glove" if spec.gloves else "skin", max(lvl, 1) if shade != "F" else 1)
            else:
                g.put(x + k, y, *sleeve(spec, lvl, i, short))


def draw_arms(g, spec, view, key, layer):
    """layer 0: the far arm in W view (behind the torso); 1: the near arms."""
    a, b = span(spec, view)
    if view in "SN":
        if layer == 0:
            return
        lx, rx = a - 2, b + 1
        down = [(lx, y) for y in range(10, 17)]
        rdown = [(rx, y) for y in range(10, 17)]
        fwd_l = [(lx, 10), (lx, 11), (lx, 12), (lx + (view == "S"), 13), (lx + (view == "S"), 14)]
        fwd_r = [(rx, 10), (rx, 11), (rx, 12), (rx - (view == "S"), 13), (rx - (view == "S"), 14)]
        back_l, back_r = down[:-1], rdown[:-1]
        bent_l = [(lx, 10), (lx, 11), (lx, 12), (lx + 1, 12), (lx + 1, 11)] if view == "S" else [(lx, 10), (lx, 11), (lx, 12), (lx, 13)]
        bent_r = [(rx, 10), (rx, 11), (rx, 12), (rx - 1, 12), (rx - 1, 11)] if view == "S" else [(rx, 10), (rx, 11), (rx, 12), (rx, 13)]
        low_l, low_r = [(lx, y) for y in range(10, 15)], [(rx, y) for y in range(10, 15)]
        left, right = {
            "down": (down, rdown), "swing1": (back_l, fwd_r), "swing2": (fwd_l, back_r),
            "bent0": (low_l, low_r), "bent1": (low_l, bent_r), "bent2": (bent_l, low_r),
            "reach": (down, [(rx, 10), (rx, 9), (rx, 8), (rx, 7), (rx, 6)]),
            "cast": ([(lx, 10), (lx, 11), (lx + 1, 12), (lx + 2, 13), (lx + 3, 13)], [(rx, 10), (rx, 11), (rx - 1, 12), (rx - 2, 13), (rx - 3, 13)]),
            "hold": ([(lx, 10), (lx, 11), (lx + 1, 12), (lx + 2, 13), (lx + 3, 13)], [(rx, 10), (rx, 11), (rx - 1, 12), (rx - 2, 13), (rx - 3, 13)]),
        }[key]
        arm(g, spec, left, "L")
        arm(g, spec, right, "R")
        return
    c = a + 1 + (spec.build == "heavy")
    near = {
        "down": [(c + 1, y) for y in range(10, 17)],
        "swing1": [(c + 1, 10), (c + 1, 11), (c + 2, 12), (c + 3, 13), (c + 3, 14), (c + 4, 15)],
        "swing2": [(c + 1, 10), (c + 1, 11), (c, 12), (c - 1, 13), (c - 2, 14), (c - 2, 15)],
        "bent0": [(c + 1, 10), (c + 1, 11), (c + 1, 12), (c, 13), (c - 1, 13)],
        "bent1": [(c + 1, 10), (c + 2, 11), (c + 3, 12), (c + 3, 13), (c + 2, 14)],
        "bent2": [(c, 10), (c, 11), (c - 1, 12), (c - 2, 12), (c - 3, 11)],
        "reach": [(c, 10), (c - 1, 10), (c - 2, 10), (c - 3, 9), (c - 4, 9)],
        "cast": [(c + 1, 10), (c + 1, 11), (c, 12), (c - 1, 12), (c - 2, 12), (c - 3, 12)],
        "hold": [(c + 1, 10), (c + 1, 11), (c, 12), (c - 1, 13), (c - 2, 13), (c - 3, 13)],
    }[key]
    far = {
        "swing1": [(a, 12), (a - 1, 13), (a - 2, 14), (a - 2, 15)],
        "swing2": [(b, 12), (b, 13), (b + 1, 14), (b + 1, 15)],
        "bent1": [(a - 1, 12), (a - 2, 12), (a - 3, 11), (a - 3, 11)],
        "bent2": [(b, 12), (b + 1, 13), (b, 14)],
        "cast": [(a - 1, 12), (a - 2, 12), (a - 3, 11)],
        "hold": [(a - 1, 13), (a - 2, 13), (a - 3, 12)],
    }.get(key)
    if layer == 0:
        if far:
            arm(g, spec, far, "F")
        return
    arm(g, spec, near, "M")
    # a dark edge so the near arm reads against the torso
    edge = "outer" if spec.top in ("vest", "jacket", "coat", "blazer", "apron", "waders", "overalls") else "shirt"
    if key == "down":
        for x, y in near[1:-2]:
            g.put(x + 2, y, edge, 0)


def draw_pack(g, spec, view, behind):
    if not spec.pack:
        return
    a, b = span(spec, view)
    if view == "S" and not behind:
        for y in range(9, 13):
            g.put(a, y, "pack", 1)
            g.put(b, y, "pack", 0)
    elif view == "N" and not behind:
        g.stamp(1, 9, [".QQPPPp.", "QPPPPPPp", "QPPPPPPp", "QPppppPp", "QPPPPPPp", "QPPPPPpp", ".pppppp."])
    elif view == "W" and behind:
        g.stamp(b, 9, ["QPp.", "PPPp", "PPPp", "PppP", "PPPp", "PPpp", "ppp."])
    elif view == "W":
        g.put(a + 1, 9, "pack", 1)
        g.put(a + 1, 10, "pack", 0)


def draw_extras(g, spec, view):
    a, _ = span(spec, view)
    for item in spec.extras:
        if item == "badge" and view == "S":
            g.put(6, 11, "band", 2)
        elif item == "binoculars" and view == "S":
            g.stamp(3, 9, ["g..g", ".gg.", "oggo", "o..o"])
        elif item == "binoculars" and view == "W":
            g.stamp(a - 1, 11, ["gg", "oo"])
        elif item == "camera" and view == "S":
            g.stamp(3, 9, ["g..g", ".gg.", "oooo", "oWgo"])
        elif item == "camera" and view == "W":
            g.stamp(a - 1, 11, ["oo", "Wo"])
        elif item == "bandana":
            if view == "S":
                for x in range(3, 7):
                    g.put(x, 9, "band", 1 if x < 6 else 0)
                g.put(4, 10, "band", 1)
                g.put(5, 10, "band", 0)
            elif view == "W":
                for x in range(a, a + 4):
                    g.put(x, 9, "band", 1)
            else:
                for x in range(3, 7):
                    g.put(x, 9, "band", 1 if x < 6 else 0)
        elif item == "braces":                       # suspenders
            if view == "W":
                for y in range(9, 15):
                    g.put(a + 1, y, "band", 0)
            else:
                for y in range(9, 15):
                    g.put(3, y, "band", 0)
                    g.put(6, y, "band", 0)
        elif item == "hivis" and view in "SN":       # reflective bands
            for x in range(a, 10 - a):
                if view == "N" or x not in (4, 5):
                    g.put(x, 13, "grey", 2)


def draw_head(g, spec, view, dx, dy):
    ox, oy = g.ox, g.oy
    g.ox, g.oy = ox + dx, oy + dy
    hat = HATS.get(spec.hat)
    clip = hat["clip"] if hat else None
    g.stamp(0, 0, HEAD[view], clip)
    if view in FACE["beard"] and spec.beard:
        fx, fy, rows = FACE[spec.beard][view]
        g.stamp(fx, fy, rows)
    if spec.hair_style:
        hx, hy, rows = HAIR[spec.hair_style][view]
        if hat and spec.hair_style == "afro":
            clip = max(clip, 3)
        g.stamp(hx, hy, rows, clip)
    if view != "N" and spec.eyewear:
        fx, fy, rows = FACE[spec.eyewear][view]
        g.stamp(fx, fy, rows)
    if hat:
        hx, hy, rows = hat[view]
        g.stamp(hx, hy, rows)
    g.ox, g.oy = ox, oy


def draw(spec, view, pose, w=16, waterline=None, extra=None):
    """One frame. `waterline`: body row (from the top of the head) below which nothing is drawn."""
    p = POSES[pose]
    h = {"short": -1, "tall": 1}.get(spec.height, 0)   # taller and shorter: longer or shorter legs
    g = Grid(w, 32, spec, spec.palette, w // 2 - 5, 8 + p["dy"])
    g.lift = h
    base = g.oy
    if waterline is not None:
        g.clip_y = base + waterline
    # legs stand on the ground whatever the height; the upper body moves
    up = -h
    draw_legs(g, spec, view, p["legs"])
    if h > 0:       # one more row of leg under the hips: redraw the hips one row up
        g.oy = base - 1
        x, rows = LEGS[view][p["legs"]]
        g.stamp(x, 16, rows[:2])
    g.oy = base + up
    lean = p.get("lean", 0)
    if view == "W":
        g.ox -= lean
    draw_pack(g, spec, view, True)
    draw_arms(g, spec, view, p["arms"], 0)
    draw_torso(g, spec, view)
    draw_coat_tail(g, spec, view)
    if view == "N":
        draw_arms(g, spec, view, p["arms"], 1)
        draw_pack(g, spec, view, False)
        draw_extras(g, spec, view)
        draw_head(g, spec, view, 0, lean)
    else:
        draw_pack(g, spec, view, False)
        draw_extras(g, spec, view)
        draw_head(g, spec, view, -lean if view == "W" else 0, lean if view != "W" else 0)
        draw_arms(g, spec, view, p["arms"], 1)
    if extra:
        extra(g)
    g.outline()
    return g.px


WALK = [("S", "stand"), ("N", "stand"), ("W", "stand"), ("S", "step1"), ("S", "step2"),
        ("N", "step1"), ("N", "step2"), ("W", "step1"), ("W", "step2")]
RUN = [("S", "run0"), ("N", "run0"), ("W", "run0"), ("S", "run1"), ("S", "run2"),
       ("N", "run1"), ("N", "run2"), ("W", "run1"), ("W", "run2")]


def sheet(spec, frames):
    """Frames side by side."""
    pics = [draw(spec, v, p) for v, p in frames]
    return [sum((pic[y] for pic in pics), []) for y in range(32)]
