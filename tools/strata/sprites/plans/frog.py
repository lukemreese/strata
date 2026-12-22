"""frog body plan: a sitting frog, three-quarter upright, long folded hind legs.

Species (taxonomy.py):
    scotiophryne  Scotiophryne pustulosa (Hell Creek Fm, MT, 50 g): squat, warty
    lithobates    Lithobates pipiens (living, 40 g): slim, spotted leopard frog

Knobs: fat (body depth factor), warts, spots [(x, y, r)], fold (pale ridge along the back),
sac (throat swells in frame 2), eye (radius).
Ramps: outline, skin (4), belly (3), mark (2), eye (1).
"""

import math

from ..core.geom import Ellipse, Model, Part, Tube, Union
from ..core.plan import BodyPlan

DEFAULTS = dict(fat=1.0, warts=(), spots=(), fold=False, sac=4.0, eye=2.6)


def _leg(parts, x, near, spread=0.0):
    z, li, dx = (2, 0.0, 0.0) if near else (-2, -0.25, 3.5)
    knee, ankle = (x - 9.0 + dx, 4.0), (x + 4.5 + dx + spread, 10.0)
    parts.append(Part(Tube([(x + 2 + dx, 4.5), knee], [5.4, 3.4]), "skin", z=z, light=li, inner=("skin", 0)))
    parts.append(Part(Tube([knee, ankle], [2.9, 1.7]), "skin", z=z - 0.1, light=li - 0.08, inner=("skin", 0)))
    parts.append(Part(Tube([ankle, (x - 7.0 + dx + spread, 12.4)], [1.6, 1.0]), "skin", z=z + 0.2, light=li, inner=("skin", 0)))
    for t in (0.0, 1.5):
        parts.append(Part(Tube([(x - 5.0 + dx + spread, 12.2), (x - 12.0 + dx + spread + t * 2, 12.6 - t)], [0.9, 0.7]), "skin",
                          z=z + 0.15, light=li, line=False))


def side(p, phase=0, step=None):
    f = p["fat"]
    hop = -3.0 if step else 0.0
    parts = []
    _leg(parts, 11.0, False, hop)
    body = Union([Tube([(12.0, 5.0), (2.0, -1.0), (-6.0, -4.5)], [6.4 * f, 8.6 * f, 7.2 * f]),
                  Ellipse(-12.0, -6.2, 8.0, 5.6, 8)], k=0.12)

    def region(x, y):
        return "belly" if y > 1.6 + (x + 6) * 0.34 and x < 8 else "skin"
    parts.append(Part(body, "skin", z=0, region=region))
    sac = p["sac"] if phase else 1.2
    parts.append(Part(Ellipse(-11.5, -0.6 + sac * 0.35, 5.6 + sac * 0.35, 2.0 + sac * 0.6), "belly", z=0.3, line=phase == 1,
                      inner=("belly", 0)))
    for near in (False, True):
        z, dx, li = (2.4, 0.0, 0.0) if near else (-1.6, 3.4, -0.25)
        parts.append(Part(Tube([(-6.0 + dx, 1.0), (-4.0 + dx, 6.6), (-8.5 + dx, 11.8)], [2.8, 2.0, 1.3]), "skin", z=z, light=li,
                          inner=("skin", 0)))
        for t in (0, 1, 2):
            parts.append(Part(Tube([(-8.2 + dx, 11.8), (-12.0 + dx + t * 2.4, 12.6)], [0.9, 0.6]), "skin", z=z + 0.1, light=li, line=False))
    _leg(parts, 11.0, True, hop)
    e = p["eye"]
    parts.append(Part(Ellipse(-15.6, -10.8, e * 0.8, e * 0.8), "skin", z=-0.2, light=-0.1))
    parts.append(Part(Ellipse(-11.0, -11.2, e + 0.5, e + 0.4), "skin", z=3, inner=("skin", 0)))

    def details(cv):
        def disc(x, y, r, col, only=None):
            px, py = cv.pt(x, y)
            n = max(0, int(round(r * cv.scale)))
            for j in range(-n, n + 1):
                for i in range(-n, n + 1):
                    if i * i + j * j <= n * n + 0.5 and cv.inside(px + i, py + j):
                        if only is None or cv.idx[py + j][px + i] in cv.pal.index[only]:
                            cv.set(px + i, py + j, col)
        for x, y, r in p["spots"]:
            if cv.big:
                disc(x, y, r + 0.9, ("skin", 3), "skin")
            disc(x, y, r, ("mark", 0), "skin")
        if p["fold"]:
            for px, py in cv.pixels_on_line((-9.0, -8.6), (12.0, -0.4)):
                cv.set(px, py, ("skin", 3))
        for x, y in p["warts"]:
            px, py = cv.pt(x, y)
            cv.shade(px, py, 1)
            cv.shade(px, py + 1, -1)
        if cv.big:
            disc(-11.2, -11.2, e * 0.75, "eye")
            px, py = cv.pt(-11.4, -11.2)
            for i in (-1, 0, 1):
                cv.set(px + i, py, "outline")
            cv.set(px - 1, py - 1, ("belly", 2))
            for a, b in (((-19.6, -5.4), (-13.0, -3.6)), ((-13.0, -3.6), (-6.4, -5.0))):
                for q in cv.pixels_on_line(a, b):
                    cv.set(*q, ("skin", 0))
            cv.set(*cv.pt(-18.4, -8.0), "outline")
            disc(-5.4, -6.8, 1.4, ("skin", 1), "skin")      # eardrum
        else:
            cv.set(*cv.pt(-11.2, -11.2), "outline")
    return Model(parts, p["ramps"], details)


def _above(p, head_up, step):
    d = -1 if head_up else 1
    f = p["fat"]
    parts = []
    for sx in (-1, 1):
        o = 1.6 if step else 0.0
        parts.append(Part(Tube([(sx * 4, -d * 6), (sx * (10.5 * f + o), -d * 1.5), (sx * (8.0 * f + o), -d * 10.0)], [4.0, 2.8, 1.6]),
                          "skin", z=-1, light=-0.08))
        parts.append(Part(Tube([(sx * (8.0 * f + o), -d * 10.0), (sx * (12.5 * f + o), -d * 7.0)], [1.4, 0.8]), "skin", z=-1.1, light=-0.08))
        parts.append(Part(Tube([(sx * 5, d * 4), (sx * 10.0, d * 5.5), (sx * 10.5, d * 9.0)], [2.4, 1.7, 1.0]), "skin", z=-1, light=-0.08))
    parts.append(Part(Union([Ellipse(0, -d * 1.0, 8.4 * f, 9.6), Ellipse(0, d * 7.4, 7.0, 5.6)], k=0.12), "skin", z=0))
    for sx in (-1, 1):
        parts.append(Part(Ellipse(sx * 4.8, d * 6.4, 2.4, 2.4), "skin", z=1, inner=("skin", 0)))

    def details(cv):
        for x, y, r in p["spots"]:
            for sx in (-1, 1):
                px, py = cv.pt(sx * (2.0 + (abs(y) * 0.7) % 4), -d * x * 0.6)
                n = 1 if cv.big else 0
                for j in range(n + 1):
                    for i in range(n + 1):
                        if cv.inside(px + i, py + j) and cv.idx[py + j][px + i] in cv.pal.index["skin"]:
                            cv.set(px + i, py + j, ("mark", 0))
        for i, (x, y) in enumerate(p["warts"]):
            px, py = cv.pt((i * 5) % 13 - 6, (i * 7) % 15 - 8)
            cv.shade(px, py, 1)
        for sx in (-1, 1):
            if p["fold"]:
                for q in cv.pixels_on_line((sx * 5.0, d * 3), (sx * 4.0, -d * 8)):
                    cv.set(*q, ("skin", 3))
            px, py = cv.pt(sx * 5.0, d * 6.6)
            cv.set(px, py, "outline")
            if cv.big:
                cv.set(px + 1, py, "outline")
                cv.set(px, py - d, "eye")
                cv.set(px + 1, py - d, "eye")
    return Model(parts, p["ramps"], details)


def back(p, phase=0):
    return _above(p, True, phase)


def overworld(p, view, step):
    return _above(p, view == "north", step)


FOOTPRINT = ["................", "................", "...#....#...#...", "....#...#..#....", ".#...#..#.#.....", "..#...####......",
             "...##.###.......", ".....####.......", "......##........", "................", "................", "................",
             "................", "................", "................", "................"]

PLAN = BodyPlan("frog", "frogs, sitting", side=side, back=back, overworld=overworld, defaults=DEFAULTS, footprint=FOOTPRINT)
