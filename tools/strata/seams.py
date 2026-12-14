#!/usr/bin/env python3
"""Joined map borders whose neighbour draws as broken tiles.

The game holds one secondary tileset at a time: the current map's. A connected map with another
secondary tileset shows its own metatiles (512 and up) with the wrong art until the player
crosses. This finds every such metatile the player can get on screen from a tile they can stand
on (or wade to), from either side. mapcheck.py runs it.

Usage: python3 tools/strata/seams.py [--draw DIR]
    --draw writes one picture per bad border and side: the map as the game shows it from that
    side (wrong tiles framed red).
"""

import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maprender  # noqa: E402

ROOT = maprender.ROOT
VIEW_X, VIEW_UP, VIEW_DOWN = 7, 5, 5  # metatiles on screen around the player
PRIMARY = maprender.NUM_METATILES_IN_PRIMARY


class Map:
    cache = {}

    def __init__(self, name):
        self.name = name
        self.json = json.load(open(os.path.join(ROOT, f"data/maps/{name}/map.json")))
        layouts = json.load(open(os.path.join(ROOT, "data/layouts/layouts.json")))["layouts"]
        la = self.layout = next(x for x in layouts if x.get("id") == self.json["layout"])
        self.w, self.h = la["width"], la["height"]
        self.blocks = struct.unpack(f"<{self.w * self.h}H",
                                    open(os.path.join(ROOT, la["blockdata_filepath"]), "rb").read())
        self.tilesets = la["primary_tileset"], la["secondary_tileset"]
        self.pair = maprender.TilesetPair(*(maprender.tileset_dir_from_symbol(t) for t in self.tilesets))

    @classmethod
    def get(cls, name):
        if name not in cls.cache:
            cls.cache[name] = cls(name)
        return cls.cache[name]

    def metatile(self, x, y):
        return self.blocks[y * self.w + x] & 0x3FF

    def free(self, x, y):
        return not (self.blocks[y * self.w + x] >> 10) & 3


def strata_maps():
    return sorted(d for d in os.listdir(os.path.join(ROOT, "data/maps")) if d.startswith("Strata"))


def origin(m, n, c):
    """Where the neighbour's (0, 0) lies in this map's coordinates."""
    off = int(c["offset"])
    return {"up": (off, -n.h), "down": (off, m.h), "left": (-n.w, off), "right": (m.w, off)}[c["direction"]]


def bad_tiles(m, n, c):
    """The neighbour's tiles that draw wrong on screen while the player is on m: {(x, y)} in n."""
    if m.tilesets == n.tilesets:
        return set()
    ox, oy = origin(m, n, c)
    wrong = {}

    def differs(mid):
        if mid not in wrong:
            wrong[mid] = m.pair.render(mid) != n.pair.render(mid)
        return wrong[mid]
    bad = {(x, y) for y in range(n.h) for x in range(n.w)
           if -VIEW_X <= ox + x < m.w + VIEW_X and -VIEW_UP <= oy + y < m.h + VIEW_DOWN and differs(n.metatile(x, y))}
    return {(x, y) for x, y in bad
            if any(m.free(px, py) for py in range(max(0, oy + y - VIEW_DOWN), min(m.h, oy + y + VIEW_UP + 1))
                   for px in range(max(0, ox + x - VIEW_X), min(m.w, ox + x + VIEW_X + 1)))}


def borders():
    """(map, neighbour, connection) for every connection between Strata maps."""
    ids = {Map.get(n).json["id"]: n for n in strata_maps()}
    for name in strata_maps():
        m = Map.get(name)
        for c in m.json["connections"] or []:
            if c["map"] in ids:
                yield m, Map.get(ids[c["map"]]), c


def check():
    ok = True
    for m, n, c in borders():
        bad = bad_tiles(m, n, c)
        if bad:
            ok = False
            xs, ys = [x for x, _ in bad], [y for _, y in bad]
            print(f"{m.name}: {len(bad)} tiles of {n.name} ({min(xs)}-{max(xs)}, {min(ys)}-{max(ys)}) draw broken "
                  f"across the {c['direction']} edge (different tilesets)")
    return ok


def draw(m, n, c, path, bad=None):
    """The border as the game shows it from m, with a strip of each map."""
    bad = bad_tiles(m, n, c) if bad is None else bad
    ox, oy = origin(m, n, c)
    x0, y0 = max(min(0, ox), -9), max(min(0, oy), -8)
    x1, y1 = min(max(m.w, ox + n.w), m.w + 9), min(max(m.h, oy + n.h), m.h + 8)
    if c["direction"] in ("up", "down"):
        x0, x1 = max(0, ox - 9), min(m.w, ox + n.w + 9)
        y0, y1 = (y0, 9) if c["direction"] == "up" else (m.h - 9, y1)
    else:
        y0, y1 = max(0, oy - 8), min(m.h, oy + n.h + 8)
        x0, x1 = (x0, 10) if c["direction"] == "left" else (m.w - 10, x1)
    img = [[(0, 0, 0)] * ((x1 - x0) * 16) for _ in range((y1 - y0) * 16)]
    for y in range(y0, y1):
        for x in range(x0, x1):
            inside = 0 <= x < m.w and 0 <= y < m.h
            nx, ny = x - ox, y - oy
            if inside:
                mid, red = m.metatile(x, y), False
            elif 0 <= nx < n.w and 0 <= ny < n.h:
                mid, red = n.metatile(nx, ny), (nx, ny) in bad
            else:
                continue
            px = m.pair.render(mid)
            for dy in range(16):
                for dx in range(16):
                    edge = red and (dx in (0, 15) or dy in (0, 15))
                    img[(y - y0) * 16 + dy][(x - x0) * 16 + dx] = (255, 0, 0) if edge else px[dy][dx]
    maprender.write_png(path, len(img[0]), len(img), img)


if __name__ == "__main__":
    if "--draw" in sys.argv:
        out = sys.argv[sys.argv.index("--draw") + 1]
        os.makedirs(out, exist_ok=True)
        for a, b, conn in borders():
            if a.tilesets != b.tilesets:
                draw(a, b, conn, os.path.join(out, f"{a.name[6:]}_{conn['direction']}_{b.name[6:]}.png"))
    sys.exit(0 if check() else 1)
