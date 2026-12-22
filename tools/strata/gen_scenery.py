#!/usr/bin/env python3
"""Battle scenery: a landscape on the horizon behind every outdoor battle, one per layer.

The stock backgrounds are two platforms on a flat striped field. This module turns such a
background into a place: a 256x48 strip (sky, distance, trees; it wraps, so the intro's slide
is seamless) in tile rows 0-5, and ground instead of stripes from row 6 down. The platforms
stay, with the environment's own colours and plants.

gen_tilesets.py calls compose() for every art set and outdoor environment. Look at the scenes:

    python3 tools/strata/gen_scenery.py --preview DIR      (writes DIR/scenery.png)

What each scene rests on (details in docs/strata_art.md, "Battle scenery"):
  hell_creek     warm, wet lowland forest of broadleaf trees, conifers and palms along big
                 meandering rivers; no mountains in view and no badlands (those are recent)
  impact_winter  the same forest standing dead under a dark sky
  corral_bluffs  palm-rich forest below the young Front Range
  petm           red-banded floodplain soils, palms and broadleaf trees, the Bighorns behind
  green_river    a great lake with forested shores and mountains across it
  oligocene      open woodland: scattered trees over sparse grass, wide pale sky
  miocene        savanna: grass to the horizon, scattered trees along a river
  ashfall        the same savanna under falling volcanic ash, trees stripped
  ice_age        cold steppe below snowy mountains with glaciers
  late_glacial   the same mountains, most of the ice gone, conifers returning
  prairie        today: banded badlands buttes, shortgrass prairie, fair-weather cumulus
How far a mountain front stood from a given site, and every colour, is an artist's choice.

Palette: the scenery takes BG bank 1 (the player's platform is redrawn in bank 0, which has the
same colours in all but name); bank 0 slots 12-15 become the ground. Bank 2 (the entry
animation) is untouched. Tiles: 96 stock + at most 192 scenery + a few of ground (limit 640).
"""
import math
import os
import random
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from maprender import ROOT, read_pal, read_png, write_png  # noqa: E402

W, H = 256, 48          # the strip; W is one screen, so both halves of the 512-px map match
BANK_MAIN, BANK_SCENE = 2, 3   # BG palettes of banks 0 and 1
MAX_TILES = 640         # BG char block 2 up to the tilemap at screen block 26


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# scene -> (roles in order: up to 13 colours, ground base, ground line, ground marks x2)
# Roles: s0..s3 sky (top to horizon), c cloud, f0 f1 far range (shade, lit), w snow or highlight,
# m0 m1 middle distance, t0 t1 t2 near trees (dark to lit), k trunk, r river or lake.
SCENES = {
    "hell_creek": (dict(s0="a8d4e8", s1="c0e2ec", s2="d8eeea", c="f4faf4", f0="a4c8b8", f1="b4d4bc",
                        m0="7cac8c", m1="94c094", t0="4c7c5c", t1="649868", t2="88b474", k="6c6050", r="b8dce4"),
                   ("d4e2b8", "c4d6a4", "aac488", "98b478")),
    "impact_winter": (dict(s0="4c4a58", s1="5c5862", s2="706868", c="847870", f0="5c5860", f1="66606a",
                           m0="504c56", m1="5a545e", t0="34323c", t1="423e48", t2="504a50", k="2c2a34", r="6c7080"),
                      ("8c8684", "7e7878", "706a6a", "9c9692")),
    "corral_bluffs": (dict(s0="9cccec", s1="b8dcf0", s2="d4ecee", c="f8fcf8", f0="90a4c0", f1="acbcd0", w="d0dce4",
                           m0="84b088", m1="9cc490", t0="4c8450", t1="68a058", t2="90c068", k="74604c"),
                      ("e4dcb4", "d8cc9c", "c0b480", "a8b070")),
    "petm": (dict(s0="ecc49c", s1="f4d4ac", s2="f8e4c0", c="fcf0d8", f0="c09c98", f1="d0b0a4",
                  m0="c88468", m1="dca080", w="ecc8a8", t0="78804c", t1="949c58", t2="b4b86c", k="84583c"),
             ("ecc49c", "e0b088", "cc9470", "b0a068")),
    "green_river": (dict(s0="98d0f0", s1="b4e0f4", s2="d4f0f4", c="fcfcfc", f0="98acc4", f1="b0c4d0",
                         m0="78a884", m1="90bc90", t0="488458", t1="609c60", t2="84b870", k="70604c", r="8cc4e4"),
                    ("d8e4b4", "c8d8a0", "acc484", "94b074")),
    "oligocene": (dict(s0="b0d4e8", s1="cce2e4", s2="e8ecd8", c="f8f8ec", f0="b4bca8", f1="c4c8b0",
                       m0="b4b888", m1="c4c494", t0="748050", t1="909860", t2="b0b474", k="746048"),
                  ("e8e0b0", "dcd09c", "c8b880", "b0b078")),
    "miocene": (dict(s0="98c8ec", s1="b8daf0", s2="dcecec", c="fcfcf4", f0="b8c0a4", f1="c8ccac",
                     m0="ccbc78", m1="dccc88", t0="6c7c48", t1="889858", t2="a8b46c", k="705c44", r="a0cce4"),
                ("ecdc9c", "e0cc88", "ccb46c", "b8ac68")),
    "ashfall": (dict(s0="8c8c94", s1="9c9a9e", s2="b0aca8", c="c0bcb8", f0="989498", f1="a4a0a0",
                     m0="b4b0ac", m1="c4c0ba", t0="605a58", t1="787070", t2="908884", k="544e4c", w="dcd8d2"),
                ("ccc8c2", "bebab4", "aaa49e", "dedad4")),
    "ice_age": (dict(s0="a4c4e4", s1="bcd4ec", s2="d8e6f0", c="f4f8fc", f0="8ca0c0", f1="a4b8d0", w="f0f6fc",
                     m0="a0b0b4", m1="b4c4c4", t0="607c7c", t1="789490", t2="94aca4", k="64605c", r="c4dcec"),
                ("dce4e4", "ccd8dc", "b4c4c4", "a8b8a8")),
    "late_glacial": (dict(s0="a0cce8", s1="bcdcec", s2="dcecec", c="f8fcfc", f0="94a4b4", f1="acbac0", w="ecf2f4",
                          m0="9ca88c", m1="b0ba98", t0="54745c", t1="6c8c68", t2="8ca87c", k="645c50", r="b0d0e0"),
                     ("d8d8b0", "caca9c", "b0b080", "a0a878")),
    "prairie": (dict(s0="88c0ec", s1="acd6f4", s2="d4eaf0", c="fcfcfc", f0="b4b0b8", f1="c8c0bc",
                     m0="b09078", m1="ccb090", w="e4d0ac", t0="8c7060", t1="7c8c58", t2="9ca868", k="d8b89c"),
                ("e0d8a4", "d4c88e", "bcb074", "a4a868")),
}


class Strip:
    """A wrapping W x H canvas of role names, with a palette order."""
    def __init__(self, name):
        self.name = name
        self.roles = list(SCENES[name][0]) + ["g", "h"]     # g ground base, h ground line
        self.px = [["s0"] * W for _ in range(H)]
        self.rng = random.Random(f"scenery-{name}")

    def set(self, x, y, role):
        if 0 <= y < H:
            self.px[y][x % W] = role

    def hline(self, x0, x1, y, role):
        for x in range(round(x0), round(x1) + 1):
            self.set(x, y, role)

    def noise(self, periods, seed):
        """A smooth function of x that wraps at W, about -1..1."""
        r = random.Random(f"{self.name}-{seed}")
        waves = [(n, r.random() * math.tau, r.uniform(0.6, 1.0) / (i + 1) ** 0.7) for i, n in enumerate(periods)]
        total = sum(a for _, _, a in waves)
        return lambda x: sum(a * math.sin(math.tau * n * x / W + p) for n, p, a in waves) / total

    # --- sky -----------------------------------------------------------------------------

    def sky(self, bands=("s0", "s1", "s2"), bottom=40):
        """Flat bands, each boundary softened by two rows of pixel pattern."""
        step = bottom / len(bands)
        for y in range(H):
            k = min(len(bands) - 1, int(y / step))
            for x in range(W):
                self.px[y][x] = bands[k]
            edge = (k + 1) * step
            if k + 1 < len(bands) and y == int(edge) - 2:
                for x in range(0, W, 4):
                    self.px[y][x + 1] = bands[k + 1]
            if k + 1 < len(bands) and y == int(edge) - 1:
                for x in range(0, W, 2):
                    self.px[y][x] = bands[k + 1]

    def cumulus(self, x, y, w, body="c", under="s2"):
        """A flat-based fair-weather cloud, w px wide."""
        n = max(3, w // 7)
        lumps = [(x - w / 2 + w * (i + 0.5) / n, self.rng.uniform(0.55, 1.0) * w / 6 * (1 - 0.8 * abs((i + 0.5) / n - 0.5)))
                 for i in range(n)]
        for cx, r in lumps:
            for dy in range(int(r * 1.4) + 1):
                half = r * 1.5 * math.sqrt(max(0, 1 - (dy / (r * 1.4)) ** 2))
                self.hline(cx - half, cx + half, y - dy, body)
        self.hline(x - w / 2 + 2, x + w / 2 - 2, y + 1, under)

    def streaks(self, y0, y1, n, role, length=(14, 40)):
        for _ in range(n):
            x, y, ln = self.rng.randrange(W), self.rng.randrange(y0, y1), self.rng.randint(*length)
            self.hline(x, x + ln, y, role)
            self.hline(x + ln // 4, x + ln * 3 // 4, y + 1, role)

    # --- land ----------------------------------------------------------------------------

    def fill(self, top, role, bottom=H):
        for x in range(W):
            for y in range(max(0, round(top(x))), bottom):
                self.set(x, y, role)

    def range_(self, base, height, peaks, shade, lit, snow=None, snowline=0.45, seed="range"):
        """Mountains: overlapping peaks lit from the upper left, ridges broken by spurs."""
        r = random.Random(f"{self.name}-{seed}")
        tops = [(i * W / peaks + r.uniform(-0.3, 0.3) * W / peaks, height * r.uniform(0.6, 1.0)) for i in range(peaks)]
        jag = self.noise((17, 29, 41), seed + "j")
        width = W / peaks * 1.1
        order = sorted(tops, key=lambda p: p[1])
        for cx, h in order:
            for dx in range(-int(width), int(width) + 1):
                x = cx + dx
                y_top = base - h * (1 - abs(dx) / width) + 1.5 * jag(x)
                spur = 2.2 * jag(x * 2 + 40)
                for y in range(max(0, round(y_top)), round(base) + 1):
                    depth = y - y_top
                    on_lit = dx + spur + depth * 0.45 * math.sin(depth * 0.7 + cx) < 0
                    role = lit if on_lit else shade
                    if snow and y < base - h * (1 - snowline) + 2.5 * jag(x * 3) and (on_lit or depth < 2):
                        role = snow
                    self.set(int(x), y, role)

    def treeline(self, base, height, dark, lit, periods=(5, 11, 23, 47), seed="tl"):
        """A distant forest edge: a bumpy silhouette with lit crowns."""
        n = self.noise(periods, seed)
        for x in range(W):
            top = base - height * (0.72 + 0.28 * n(x)) - (1 if (x * 7 + round(n(x) * 9)) % 5 < 2 else 0)
            for y in range(round(top), round(base) + 1):
                self.set(x, y, lit if y - top < 2 and n(x + 2) < n(x) + 0.12 else dark)

    def buttes(self, base, n, height, shade, lit, bands, seed="butte"):
        """Badlands buttes: flat caps, gullied slopes, level beds that match from one to the next."""
        r = random.Random(f"{self.name}-{seed}")
        gully = self.noise((37, 53, 71), seed)
        for i in range(n):
            cx, h = (i + r.uniform(0.2, 0.8)) * W / n, height * r.uniform(0.55, 1.0)
            cap = r.uniform(5, 13)
            for dy in range(int(h) + 1):
                half = cap + (dy / h) ** 1.4 * h * 0.95 + (gully(cx + dy) if dy > 2 else 0)
                y = base - h + dy
                for x in range(round(cx - half), round(cx + half) + 1):
                    g = gully(x * 1.0) + (x - cx) / half * 0.9
                    role = lit if g < 0.25 else shade
                    level = round(base - y)
                    if level in bands:
                        role = bands[level]
                    if dy < 2:
                        role = lit if x < cx + half * 0.6 else shade
                    self.set(x, round(y), role)

    # --- plants --------------------------------------------------------------------------

    def crown(self, x, y, rx, ry, roles=("t0", "t1", "t2")):
        """A leafy crown: clumps, dark below, lit from the upper left."""
        r = self.rng
        lumps = [(0, 0, 0.75)] + [(math.cos(a) * 0.55, math.sin(a) * 0.5, r.uniform(0.38, 0.52))
                                  for a in [r.uniform(0, 1) + i * math.tau / 6 for i in range(6)]]
        for py in range(math.floor(y - ry * 1.2), math.ceil(y + ry * 1.2) + 1):
            for px in range(math.floor(x - rx * 1.2), math.ceil(x + rx * 1.2) + 1):
                u, v = (px + 0.5 - x) / rx, (py + 0.5 - y) / ry
                best = None
                for lx, ly, lr in lumps:
                    d = math.hypot(u - lx, v - ly) / lr
                    if d <= 1 and (best is None or d < best[0]):
                        best = (d, u - lx, v - ly, lr)
                if best:
                    light = -(best[1] * 0.6 + best[2]) / best[3] * 0.6 - v * 0.55
                    self.set(px, py, roles[2] if light > 0.42 else roles[1] if light > -0.18 else roles[0])

    def broadleaf(self, x, ground, h, roles=("t0", "t1", "t2")):
        for y in range(round(ground - h * 0.45), ground + 1):
            self.set(x, y, "k")
        self.crown(x, ground - h * 0.62, h * 0.42, h * 0.38, roles)

    def conifer(self, x, ground, h, roles=("t0", "t1", "t2"), width=0.24):
        """A narrow conifer: stepped tiers."""
        self.set(x, ground, "k")
        for dy in range(h):
            tier = (dy % 4) / 4
            half = (dy / h * width * h) * (0.72 + 0.45 * tier) + 0.3
            for px in range(round(x - half), round(x + half) + 1):
                role = roles[1] if px <= x else roles[0]
                if px < x - half * 0.3 and dy % 4 == 3:
                    role = roles[2]
                self.set(px, ground - h + dy, role)

    def palm(self, x, ground, h, roles=("t0", "t1", "t2")):
        lean = self.rng.choice((-1, 1)) * self.rng.uniform(0, 2.5)
        for dy in range(h):
            self.set(round(x + lean * (dy / h) ** 2), ground - dy, "k")
        cx, cy = x + lean, ground - h
        for a, ln in ((-170, 6), (-140, 6.5), (-105, 5), (-75, 5), (-40, 6.5), (-10, 6), (25, 4.5), (155, 4.5)):
            ln *= h / 15 * 0.55 + 0.45
            for i in range(int(ln * 2) + 1):
                t = i / 2
                px = cx + math.cos(math.radians(a)) * t
                py = cy + math.sin(math.radians(a)) * t * 0.8 + t * t * 0.09
                role = roles[2] if a < -90 else roles[1] if a < 0 else roles[0]
                self.set(round(px), round(py), role)
                if i > 2 and i % 2 == 0:
                    self.set(round(px), round(py) + 1, roles[0] if role != roles[0] else roles[1])

    def flat_tree(self, x, ground, h, roles=("t0", "t1", "t2")):
        """An open-country tree: forked trunk, wide low crown."""
        for dy in range(round(h * 0.6)):
            self.set(x + (0 if dy < h * 0.3 else 1), ground - dy, "k")
            if dy >= h * 0.35:
                self.set(x - round((dy - h * 0.3) * 0.7), ground - dy, "k")
        self.crown(x, ground - h * 0.72, h * 0.62, h * 0.26, roles)
        self.crown(x - h * 0.3, ground - h * 0.6, h * 0.3, h * 0.17, roles)

    def snag(self, x, ground, h, role="k"):
        """A dead standing tree."""
        for dy in range(h):
            self.set(x, ground - dy, role)
            if dy < h * 0.4:
                self.set(x + 1, ground - dy, role)
        for k in range(self.rng.randint(3, 5)):
            y, d = ground - round(h * self.rng.uniform(0.4, 0.95)), self.rng.choice((-1, 1))
            for i in range(1, self.rng.randint(3, max(4, h // 4))):
                self.set(x + d * i, y - (i * 2) // 3, role)

    def shrub(self, x, ground, r, roles=("t0", "t1", "t2")):
        self.crown(x, ground - r * 0.55, r, r * 0.65, roles)

    # --- water and ground ----------------------------------------------------------------

    def water(self, y0, y1, role="r", glint="c"):
        for y in range(y0, y1):
            self.hline(0, W - 1, y, role)
        for _ in range((y1 - y0) * 9):
            x, y = self.rng.randrange(W), self.rng.randrange(y0, y1)
            self.hline(x, x + self.rng.randint(2, 9), y, glint)

    def ground(self, y0):
        """Ground from row y0 down to the strip's edge, where the flat ground goes on."""
        edge = self.noise((9, 21, 33), "ground")
        self.fill(lambda x: y0 + 0.8 * edge(x), "g")
        for _ in range(26):
            x, y = self.rng.randrange(W), self.rng.randrange(y0 + 2, H - 1) if y0 + 2 < H - 1 else H - 1
            self.hline(x, x + self.rng.randint(3, 12), y, "h")

    def scatter(self, n, draw, jitter=0.4):
        """Calls draw(x) at n roughly even places."""
        for i in range(n):
            draw(round((i + 0.5 + self.rng.uniform(-jitter, jitter)) * W / n))


# --- the scenes ----------------------------------------------------------------------------


def hell_creek(s):
    s.sky(bottom=30)
    for x, y, w in ((40, 11, 46), (128, 7, 34), (205, 13, 52)):
        s.cumulus(x, y, w)
    s.treeline(33, 9, "f0", "f1", seed="far")
    s.treeline(37, 8, "m0", "m1", (3, 9, 19, 37), seed="mid")
    s.water(38, 42)
    s.ground(42)
    r = s.rng
    s.scatter(9, lambda x: s.conifer(x, 42, r.randint(17, 25)))
    s.scatter(10, lambda x: s.broadleaf(x, 43, r.randint(14, 20)))
    s.scatter(5, lambda x: s.palm(x, 44, r.randint(13, 18)))
    s.scatter(15, lambda x: s.shrub(x, 45, r.randint(3, 5)))


def impact_winter(s):
    s.sky(bottom=36)
    s.streaks(2, 26, 26, "s1")
    s.streaks(8, 28, 14, "c", (10, 26))
    s.treeline(37, 7, "f0", "f1", (7, 19, 43, 61))
    s.fill(lambda x: 38, "m0")
    s.ground(42)
    r = s.rng
    s.scatter(16, lambda x: s.snag(x, 41, r.randint(10, 18), "t1"))
    s.scatter(13, lambda x: s.snag(x, 44, r.randint(17, 29), "t0"))
    for _ in range(9):                      # fallen trunks
        x, y = r.randrange(W), r.randrange(43, 47)
        s.hline(x, x + r.randint(9, 20), y, "t0")


def corral_bluffs(s):
    s.sky(bottom=34)
    for x, y, w in ((70, 9, 44), (190, 6, 36)):
        s.cumulus(x, y, w)
    s.range_(36, 25, 6, "f0", "f1", "w", 0.3)
    s.treeline(39, 7, "m0", "m1")
    s.ground(42)
    r = s.rng
    s.scatter(7, lambda x: s.broadleaf(x, 42, r.randint(13, 19)))
    s.scatter(13, lambda x: s.palm(x, 43, r.randint(13, 21)))
    s.scatter(13, lambda x: s.shrub(x, 45, r.randint(3, 5)))


def petm(s):
    s.sky(bottom=34)
    s.streaks(5, 18, 9, "c", (24, 60))
    s.range_(35, 17, 5, "f0", "f1")
    low = s.noise((3, 7, 13), "beds")
    for k, role in enumerate(("m1", "w", "m0", "m1", "m0")):    # colour-banded floodplain soils in low bluffs
        s.fill(lambda x, k=k: 34 + 2.2 * low(x) + k * 1.7, role)
    s.ground(42)
    r = s.rng
    s.scatter(6, lambda x: s.broadleaf(x, 43, r.randint(12, 17)))
    s.scatter(8, lambda x: s.palm(x, 44, r.randint(13, 19)))
    s.scatter(12, lambda x: s.shrub(x, 45, r.randint(2, 4)))


def green_river(s):
    s.sky(bottom=30)
    for x, y, w in ((30, 8, 40), (110, 12, 50), (210, 7, 44)):
        s.cumulus(x, y, w)
    s.range_(29, 15, 7, "f0", "f1")
    s.treeline(31, 4, "m0", "m1")
    s.water(32, 42)
    s.ground(43)
    r = s.rng
    s.scatter(4, lambda x: s.broadleaf(x + 14, 44, r.randint(15, 21)))
    s.scatter(4, lambda x: s.palm(x, 45, r.randint(17, 25)))
    s.scatter(4, lambda x: s.palm(x + 7, 45, r.randint(12, 17)))
    s.scatter(12, lambda x: s.shrub(x, 46, r.randint(3, 4)))


def oligocene(s):
    s.sky(bottom=34)
    s.streaks(6, 20, 10, "c", (20, 56))
    hill = s.noise((2, 5, 9), "hills")
    s.fill(lambda x: 33 + 2.5 * hill(x), "f0")
    s.fill(lambda x: 35 + 1.6 * hill(x + 70), "f1")
    s.treeline(38, 3, "m0", "m1", (13, 29, 51))
    s.ground(39)
    r = s.rng
    s.scatter(9, lambda x: s.broadleaf(x, 40, r.randint(8, 12)))
    s.scatter(6, lambda x: s.flat_tree(x, 43, r.randint(15, 22)))
    s.scatter(12, lambda x: s.shrub(x, 45, r.randint(2, 4)))


def miocene(s):
    s.sky(bottom=34)
    for x, y, w in ((20, 10, 38), (92, 14, 30), (160, 8, 50), (232, 13, 26)):
        s.cumulus(x, y, w)
    swell = s.noise((2, 3, 7), "swell")
    s.fill(lambda x: 34 + 1.6 * swell(x), "f1")
    s.fill(lambda x: 36 + 1.2 * swell(x + 90), "m1")
    s.water(38, 40)
    s.fill(lambda x: 40, "m0")
    s.ground(41)
    r = s.rng
    s.scatter(12, lambda x: s.shrub(x, 38, r.randint(3, 4)))
    s.scatter(5, lambda x: s.flat_tree(x, 43, r.randint(16, 23)))


def ashfall(s):
    s.sky(bottom=36)
    s.streaks(1, 24, 22, "s1", (20, 50))
    swell = s.noise((2, 3, 7), "swell")
    s.fill(lambda x: 34 + 1.6 * swell(x), "f1")
    s.fill(lambda x: 37 + 1.4 * swell(x + 90), "m0")
    s.fill(lambda x: 39 + 1.4 * swell(x + 30), "m1")
    s.ground(42)
    r = s.rng
    s.scatter(8, lambda x: s.snag(x, 39, r.randint(6, 10), "t1"))
    s.scatter(5, lambda x: s.snag(x, 44, r.randint(15, 22), "t0"))
    for _ in range(110):                    # falling ash
        s.set(r.randrange(W), r.randrange(H - 6), "w")


def ice_age(s):
    s.sky(bottom=34)
    s.streaks(4, 14, 8, "c", (24, 60))
    s.range_(38, 31, 5, "f0", "f1", "w", 0.75)
    foot = s.noise((3, 7, 15), "foot")
    s.fill(lambda x: 37 + 1.5 * foot(x), "m0")
    s.fill(lambda x: 39 + 1.2 * foot(x + 50), "m1")
    s.ground(42)
    r = s.rng
    for _ in range(34):                     # snow patches on the steppe
        x, y = r.randrange(W), r.randrange(38, 47)
        s.hline(x, x + r.randint(3, 13), y, "w")
    s.scatter(16, lambda x: s.shrub(x, 45, r.randint(2, 3)))


def late_glacial(s):
    s.sky(bottom=34)
    for x, y, w in ((60, 8, 40), (180, 11, 34)):
        s.cumulus(x, y, w)
    s.range_(38, 27, 5, "f0", "f1", "w", 0.32)
    foot = s.noise((3, 7, 15), "foot")
    s.fill(lambda x: 37 + 1.5 * foot(x), "m0")
    s.fill(lambda x: 39 + 1.2 * foot(x + 50), "m1")
    s.ground(42)
    r = s.rng
    s.scatter(22, lambda x: s.conifer(x, 40, r.randint(6, 10)))
    s.scatter(9, lambda x: s.conifer(x, 44, r.randint(13, 20)))
    s.scatter(12, lambda x: s.shrub(x, 46, r.randint(2, 3)))


def prairie(s):
    s.sky(bottom=34)
    for x, y, w in ((24, 12, 48), (100, 7, 38), (170, 14, 56), (238, 8, 28)):
        s.cumulus(x, y, w)
    s.buttes(37, 7, 9, "f0", "f1", {}, "far")
    s.buttes(41, 5, 19, "m0", "m1", {3: "t0", 6: "k", 9: "t0", 10: "w", 13: "k", 15: "t0"}, "near")
    s.ground(41)
    r = s.rng
    s.scatter(17, lambda x: s.shrub(x, 44, r.randint(2, 4), ("t1", "t1", "t2")))


DRAW = {f.__name__: f for f in (hell_creek, impact_winter, corral_bluffs, petm, green_river, oligocene, miocene,
                                ashfall, ice_age, late_glacial, prairie)}
_cache = {}


def strip(name):
    if name not in _cache:
        s = Strip(name)
        DRAW[name](s)
        _cache[name] = s
    return _cache[name]


# --- composing a background ------------------------------------------------------------------

WATER_ENVS = ("water", "pond_water")


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def compose(envdir, tiles, colors, scene):
    """(tile rows [128 px wide], 48 colours, 2048 map entries) of environment `envdir` with
    `scene` behind it. tiles: the environment's 128x128 index rows; colors: its 48 colours."""
    s = strip(scene)
    colors = list(colors)
    ground = [rgb(c) for c in SCENES[scene][1]]
    if envdir in WATER_ENVS:   # open water: the environment's own pale blues
        ground = [colors[6], colors[4], colors[7], mix(colors[6], (255, 255, 255), 0.45)]
    data = open(os.path.join(ROOT, "graphics/battle_environment",
                             "building" if envdir == "plain" else envdir, "map.bin"), "rb").read()
    entries = list(struct.unpack("<2048H", data))

    # 1. the platforms, on ground instead of stripes, both in bank 0
    rows = [list(r) for r in tiles]
    used = {(e & 0x3FF): e >> 12 for e in entries}
    near = {}
    for i in range(1, 16):
        near[i] = min(range(1, 12), key=lambda j: sum((a - b) ** 2 for a, b in zip(colors[16 + i], colors[j])))
    outside = _outside(rows)
    for y in range(96):
        for x in range(128):
            v = rows[y][x]
            if (x, y) in outside:
                rows[y][x] = 15
            elif used.get(y // 8 * 16 + x // 8) == BANK_SCENE:
                rows[y][x] = near.get(v, 0)
    sheet = [tuple(rows[t // 16 * 8 + j][t % 16 * 8 + i] for j in range(8) for i in range(8)) for t in range(96)]
    base, line, mark, mark2 = 15, 14, 13, 12
    for slot, c in zip((base, line, mark, mark2), ground):
        colors[slot] = c

    # 2. the scenery strip, tiles shared where they repeat
    seen = {}

    def tile(px):
        if px not in seen:
            seen[px] = len(sheet)
            sheet.append(px)
        return seen[px]

    slot = {role: i + 1 for i, role in enumerate(s.roles)}
    scene_pal = [(0, 0, 0)] + [rgb(c) for c in SCENES[scene][0].values()] + ground[:2]
    colors[16:32] = scene_pal + [(0, 0, 0)] * (16 - len(scene_pal))
    band = [[tile(tuple(slot[s.px[ty * 8 + j][tx * 8 + i]] for j in range(8) for i in range(8))) | BANK_SCENE << 12
             for tx in range(32)] for ty in range(6)]

    # 3. ground below it: sparse strokes, wider towards the viewer
    rng = random.Random(f"ground-{scene}-{envdir}")
    plain = tile((base,) * 64)
    variants = []
    for k in range(18):
        px = [base] * 64
        if envdir in WATER_ENVS or k % 3 == 0:
            y, x0, ln = rng.randrange(1, 7), rng.randrange(0, 4), rng.randint(3, 4)
            for i in range(ln):
                px[y * 8 + x0 + i] = line if k % 2 else mark2 if envdir in WATER_ENVS else line
        else:                           # a tuft or a pebble with its shadow
            x, y = rng.randrange(1, 6), rng.randrange(2, 6)
            for dx, dy, c in ((0, 0, mark), (1, -1, mark), (-1, -1, mark2), (0, 1, line), (1, 1, line)):
                if 0 <= x + dx < 8 and 0 <= y + dy < 8:
                    px[(y + dy) * 8 + x + dx] = c
        variants.append(tile(tuple(px)))
    out = list(entries)
    for screen in (0, 1024):
        for ty in range(6):
            for tx in range(32):
                out[screen + ty * 32 + tx] = band[ty][tx]
        for ty in range(6, 14):
            for tx in range(32):
                e = entries[screen + ty * 32 + tx]
                if (e & 0x3FF) >= 0x60:
                    t = rng.choice(variants) if rng.random() < 0.36 else plain
                    out[screen + ty * 32 + tx] = t | BANK_MAIN << 12
                else:
                    out[screen + ty * 32 + tx] = (e & 0xFFF) | BANK_MAIN << 12
        for ty in (30, 31):            # above the top edge when the screen shakes
            for tx in range(32):
                out[screen + ty * 32 + tx] = band[0][tx]
    if len(sheet) > MAX_TILES:
        sys.exit(f"gen_scenery: {scene}/{envdir}: {len(sheet)} tiles (max {MAX_TILES})")
    while len(sheet) % 16:
        sheet.append((0,) * 64)
    img = [[sheet[ty * 16 + x // 8][j * 8 + x % 8] for x in range(128)] for ty in range(len(sheet) // 16) for j in range(8)]
    return img, colors, out


def _outside(rows):
    """Pixels of the two platform drawings (tile rows 0-3 and 4-5) that are the striped field."""
    out = set()
    for y0, y1 in ((0, 32), (32, 48)):
        todo = [(x, y) for y in range(y0, y1) for x in (0, 127)] + [(x, y) for x in range(128) for y in
                                                                    ((y0, y1 - 1) if y0 == 0 else (y0,))]
        while todo:
            x, y = todo.pop()
            if (x, y) in out or not (0 <= x < 128 and y0 <= y < y1) or rows[y][x] not in (0, 1, 11, 12, 13, 14, 15):
                continue
            if rows[y][x] == 1 and y % 4:      # a highlight of the platform, not a stripe
                continue
            out.add((x, y))
            todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return out


def render(img, colors, entries, rows=14, cols=30):
    """RGB rows of the visible part, for previews."""
    out = [[None] * (cols * 8) for _ in range(rows * 8)]
    for ty in range(rows):
        for tx in range(cols):
            e = entries[ty * 32 + tx]
            t, bank = e & 0x3FF, (e >> 12) - 2
            for j in range(8):
                for i in range(8):
                    out[ty * 8 + j][tx * 8 + i] = colors[bank * 16 + img[t // 16 * 8 + j][t % 16 * 8 + i]]
    return out


def main():
    if len(sys.argv) != 3 or sys.argv[1] != "--preview":
        sys.exit("usage: gen_scenery.py --preview DIR   (the files are written by gen_tilesets.py)")
    envs = ("tall_grass", "water")
    panels = []
    for name in SCENES:
        row = []
        for env in envs:
            d = os.path.join(ROOT, "graphics/battle_environment", env)
            _, _, idx = read_png(os.path.join(d, "tiles.png"))
            img, col, ent = compose(env, idx, read_pal(os.path.join(d, "palette.pal")), name)
            row.append(render(img, col, ent))
        panels += [sum((r[y] + [(255, 255, 255)] * 4 for r in row), []) for y in range(112)]
        panels += [[(255, 255, 255)] * len(panels[0])] * 4
    os.makedirs(sys.argv[2], exist_ok=True)
    out = os.path.join(sys.argv[2], "scenery.png")
    big = [[p for p in row for _ in (0, 1)] for row in panels for _ in (0, 1)]
    write_png(out, len(big[0]), len(big), big)
    print("wrote", out)


if __name__ == "__main__":
    main()
