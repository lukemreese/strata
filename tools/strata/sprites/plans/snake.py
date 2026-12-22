"""snake body plan: a coiled snake with its head raised out of the coil.

Species (taxonomy.py):
    boavus    Boavus (Green River Fm, WY, 1 kg): small boa, blunt head, dark saddles
    crotalus  Crotalus viridis (living, 0.5 kg): prairie rattlesnake, broad arrow head, blotches, rattle

Knobs: r (body radius), head (length, height), jaw (cheek width of the arrow head), rattle,
period (blotch spacing along the body), tongue.
Ramps: outline, skin (4), belly (2), mark (2), eye (1), tongue (1).
The coil is one long path; blotches are painted by distance along it.
"""

import math

from ..core.geom import Ellipse, Loft, Model, Part, Tube
from ..core.plan import BodyPlan

DEFAULTS = dict(r=3.6, head=(9.0, 3.2), jaw=1.0, rattle=False, period=5.2, blotch=2.6)


def _ring(cx, cy, rx, ry, a0, a1, n):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def _paint(cv, p, runs):
    """Blotches along each run of points (dark, with a darker edge), skipping hidden stretches."""
    ramp = cv.pal.index["skin"]
    for pts, rad, idx in runs:
        d = 0.0
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            seg = math.hypot(bx - ax, by - ay)
            n = max(1, int(seg * 2 * cv.scale))
            for i in range(n):
                t = i / n
                s = (d + seg * t) % p["period"]
                if s < p["blotch"]:
                    x, y = ax + (bx - ax) * t, ay + (by - ay) * t - rad * 0.45
                    # saddles: widest in the middle, and only over the top of the coil
                    m = rad * 0.6 * cv.scale * math.sin(math.pi * min(1.0, s / p["blotch"])) ** 0.6 if cv.big else 0
                    m = int(m + 0.5)
                    for j in range(-m, m + 1):
                        px, py = cv.pt(x, y)
                        if cv.inside(px, py + j) and cv.idx[py + j][px] in ramp and cv.owner[py + j][px] in idx:
                            cv.set(px, py + j, ("mark", 0 if s < 0.8 or s > p["blotch"] - 0.8 or abs(j) == m else 1))
            d += seg


def side(p, phase=0, step=None):
    r = p["r"]
    sway = 1.2 if step else 0.0
    strike = -4.0 if phase else 0.0
    parts, runs = [], []

    def add(pts, k, z, light=0.0):
        parts.append(Part(Tube(pts, [r * k] * len(pts)), "skin", z=z, light=light, inner=("skin", 0)))
        runs.append((pts, r * k, {len(parts) - 1}))
    add(_ring(2, 7.0, 15.5, 4.6, 180, 360, 12), 1.0, -2, -0.22)
    add(_ring(2, 7.6, 15.5, 4.6, 0, 180, 12), 1.0, 2)
    add(_ring(2.5, 1.8, 10.6, 3.4, 180, 360, 10), 0.98, -1, -0.15)
    add(_ring(2.5, 2.4, 10.6, 3.4, 0, 180, 10), 0.98, 3)
    neck = [(9.0, -1.6), (8.4, -5.6), (3.0, -7.4), (-2.6, -8.4), (-6.6 + strike * 0.5 + sway, -12.4), (-9.0 + strike + sway, -16.0)]
    add(neck, 0.84, 3.4)
    if p["rattle"]:
        up = -1.5 if phase else 0.0
        parts.append(Part(Tube([(15.0, 4.0), (19.4, -1.0), (20.4 + up, -6.6)], [2.2, 1.6, 1.3]), "skin", z=-2.2, inner=("skin", 0)))
        for i in range(4):
            parts.append(Part(Ellipse(20.4 + up * (1 + i * 0.5) + i * 0.15, -8.2 - i * 1.7, 1.7 - i * 0.18, 1.1), "belly", z=-2.1 + i * 0.01,
                              inner=("skin", 0)))
    else:
        parts.append(Part(Tube([(16.0, 9.5), (21.0, 11.4), (25.0, 11.0)], [2.4, 1.5, 0.7]), "skin", z=1.5, inner=("skin", 0)))
    hl, hh = p["head"]
    hx, hy = -8.0 + strike + sway, -17.0
    up_ = [(0, hh * 0.45), (0.4, hh * 0.8), (0.75, hh), (1, hh * 0.7)]
    dn = [(0, hh * 0.35), (0.5, hh * 0.6), (0.8, hh * 0.6 + p["jaw"]), (1, hh * 0.5)]
    parts.append(Part(Loft(hx - hl, hx + 2.0, up_, dn, mid=lambda t: hy + (1 - t) * 0.8), "skin", z=4,
                      region=lambda x, y: "belly" if y > hy + hh * 0.42 else "skin", inner=("skin", 0)))

    def details(cv):
        _paint(cv, p, runs)
        ex, ey = hx - hl * 0.42, hy - hh * 0.3
        px, py = cv.pt(ex, ey)
        cv.set(px, py, "outline")
        if cv.big:
            cv.set(px, py + 1, "outline")
            cv.set(px - 1, py, "eye")
            cv.set(px + 1, py, "eye")
            for q in cv.pixels_on_line((hx - hl + 0.8, hy + 1.6), (hx - 1.0, hy + 1.2)):
                cv.set(*q, ("skin", 0))
            for q in cv.pixels_on_line((ex + 1.6, ey + 0.8), (hx + 1.0, hy + 0.8)):
                cv.set(*q, ("mark", 0))

    def post(cv):
        if cv.big and phase:
            tip = (hx - hl - 0.4, hy + 1.2)
            for a, b in ((tip, (tip[0] - 4, tip[1] + 0.8)), ((tip[0] - 4, tip[1] + 0.8), (tip[0] - 6.4, tip[1] - 0.8)),
                         ((tip[0] - 4, tip[1] + 0.8), (tip[0] - 6.0, tip[1] + 2.4))):
                for px, py in cv.pixels_on_line(a, b):
                    cv.set(px, py, "tongue", only_opaque=False)
    return Model(parts, p["ramps"], details, post)


def _above(p, head_up, step):
    d = -1 if head_up else 1
    r = p["r"]
    s = 1.0 if step else -1.0
    pts = [(s * 6.5 * math.sin(i / 10 * math.pi * 2.4) * (0.45 + i / 18), d * (9.0 - i * 2.3)) for i in range(11)]
    rad = [r * (0.8 if i < 1 else 1.0 if i < 7 else 1.0 - (i - 6) * 0.17) for i in range(11)]
    parts = [Part(Tube(pts, rad), "skin", z=0)]
    hl, hh = p["head"]
    hx, hy = pts[0][0], pts[0][1] + d * hl * 0.4
    parts.append(Part(Ellipse(hx, hy, hh * 0.8 + p["jaw"], hl * 0.5), "skin", z=1, inner=("skin", 0)))

    def details(cv):
        _paint(cv, p, [(pts[1:], r, {0})])
        for sx in (-1, 1):
            cv.set(*cv.pt(hx + sx * hh * 0.7, hy + d * 0.8), "outline")
    return Model(parts, p["ramps"], details)


def back(p, phase=0):
    return _above(p, True, phase)


def overworld(p, view, step):
    return _above(p, view == "north", step)


PLAN = BodyPlan("snake", "snakes, coiled: boas and rattlesnakes", side=side, back=back, overworld=overworld,
                defaults=DEFAULTS, footprint=None, tracks="TRACKS_SLITHER")
