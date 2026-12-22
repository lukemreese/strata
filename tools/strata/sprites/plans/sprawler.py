"""sprawler body plan: lizards and salamanders. Long body carried low between splayed
legs, a long tail; the back and end-on overworld views look down on the animal.

Species (taxonomy.py):
    palaeosaniwa  Palaeosaniwa (Hell Creek Fm, MT, 6 kg)       big predatory lizard
    obamadon      Obamadon (Hell Creek Fm, MT, 0.05 kg)        small slim lizard
    saniwa        Saniwa (Green River / Bridger Fms, WY, 3 kg) monitor lizard
    phrynosoma    Phrynosoma hernandesi (living, 18 g)         flat horned lizard
    habrosaurus   Habrosaurus (Hell Creek Fm, MT, 6 kg)        eel-like siren, front legs only
    ambystoma     Ambystoma mavortium (living, 50 g)           barred tiger salamander

Spec keys (model px, head left, y down, ground at GROUND):
    L, r            half the hip-shoulder distance, trunk radius (r_flat squashes it from above)
    wide            trunk half-width seen from above, in r
    neck            (length, radius)
    head            (length, height, width) ; snout 0..1 how pointed ; lift px the head is raised
    tail            (length, root radius, tip radius) ; tail_up curl of the end (px) ; fin tail-fin height
    legs            thickness factor (0 = no legs) ; hind False for sirens ; toes claw ramp or None
    stance          belly clearance
    gills           feathery outer gills (sirens)
    crown           horn spikes on the head (horned lizards) ; fringe spikes along the flank
    eye             radius ; eye3 a third eye spot on the crown (Saniwa)
    bands / spots / stripe   pattern in ramp "mark": bands [(x0, x1)], spots [(x, y, r)], stripe y or None
Ramps: outline, skin (4), belly (2-3), mark (1-2), eye (1), mouth (1).
"""

import math

from ..core.geom import Ellipse, Loft, Model, Part, Poly, Tube, Union
from ..core.plan import BodyPlan

GROUND = 12.0
DEFAULTS = dict(L=10.0, r=5.0, wide=1.0, neck=(4.0, 3.6), head=(10.0, 3.4, 3.4), snout=0.5, lift=2.0,
                tail=(26.0, 3.6, 0.6), tail_up=2.0, fin=0.0, legs=1.0, hind=True, stance=2.4, gills=False,
                crown=0, fringe=False, eye=1.3, eye3=False, bands=(), spots=(), stripe=None, gape=1.0)


def _tail(p, x, y, wag):
    n, r0, r1 = p["tail"]
    pts, rad = [], []
    for i in range(7):
        t = i / 6
        drop = min(GROUND - 1.2 - y, 5.0) * math.sin(min(1.0, t * 1.5) * math.pi / 2)
        pts.append((x + n * t, y + drop - p["tail_up"] * t ** 3 * 3 + wag * math.sin(t * math.pi * 1.4) * t))
        rad.append(r0 + (r1 - r0) * t ** 0.75)
    return pts, rad


def side(p, phase=0, step=None):
    L, r = p["L"], p["r"]
    cy = GROUND - p["stance"] - r
    walk = 0 if step is None else (1 if step else -1)
    lift = p["lift"] + (2.0 if phase else 0.0)
    parts = []
    belly_y = cy + r * 0.35

    tp, tr = _tail(p, L * 1.02, cy + 0.2, 3.0 if phase else walk * 1.5)

    def under(ramp="belly", y=belly_y):
        def reg(x, yy):
            if x <= L:
                return ramp if yy > y else "skin"
            t = min(5.99, max(0.0, (x - tp[0][0]) / p["tail"][0] * 6))   # the pale underside follows the tail down
            i = int(t)
            return ramp if yy > tp[i][1] + (tp[i + 1][1] - tp[i][1]) * (t - i) + tr[i] * 0.45 else "skin"
        return reg
    if p["fin"]:
        top = [(a, b - c - p["fin"] * math.sin(math.pi * (i / 6) ** 0.8)) for i, ((a, b), c) in enumerate(zip(tp, tr))]
        bot = [(a, b + c + p["fin"] * 0.6 * math.sin(math.pi * (i / 6) ** 0.8)) for i, ((a, b), c) in enumerate(zip(tp, tr))]
        parts.append(Part(Poly(top + bot[::-1]), "skin", z=-0.6, normal=(0, -0.2, 0.9), light=-0.12, inner=("skin", 0)))
    # legs: upper limb out from the body, forearm down, foot forward
    k = p["legs"]
    if k:
        for near in (False, True):
            z, dx, li = (2.0, 0.0, 0.0) if near else (-1.5, 3.0, -0.25)
            for x0, bend, sw in ([(-L * 0.85, 1, 1)] + ([(L * 0.8, -1, -1)] if p["hind"] else [])):
                s = sw * walk * 2.2 * (1 if near else -1)
                kx = x0 + dx + bend * 3.6 * k + s * 0.5
                fx = x0 + dx + bend * 0.8 * k + s
                parts.append(Part(Tube([(x0 + dx, cy + r * 0.25), (kx, cy + r * 0.75), (fx, GROUND - 1.0)],
                                       [2.3 * k, 1.8 * k, 1.2 * k]), "skin", z=z, light=li, inner=("skin", 0)))
                parts.append(Part(Tube([(fx + 0.6, GROUND - 0.7), (fx - 3.6 * k, GROUND - 0.2)], [1.1 * k, 0.8 * k]),
                                  "skin", z=z + 0.1, light=li, inner=("skin", 0)))
    # trunk, neck and tail as one body
    nl, nr = p["neck"]
    hx, hy = -L - nl, cy - lift
    trunk = Union([Tube([(-L, cy), (0, cy - 0.4), (L, cy)], [r * 0.9, r, r * 0.86]),
                   Tube([(-L, cy), (hx, hy)], [r * 0.85, nr]), Tube(tp, tr)], k=0.10)
    parts.append(Part(trunk, "skin", z=0, region=under()))
    if p["fringe"]:
        for i in range(7):
            x = -L + i * L / 3
            parts.append(Part(Poly([(x - 1.0, belly_y), (x + 1.2, belly_y), (x + 0.8, belly_y + 2.4)]), "belly", z=0.4,
                              normal=(0, 0.2, 1), inner=("skin", 0)))
    # head
    hl, hh, _ = p["head"]
    gape = p["gape"] * (12.0 if phase else 0.0)
    sn = 1.0 - 0.6 * p["snout"]
    up = [(0, 0.35 * hh * sn), (0.35, 0.75 * hh * (0.55 + 0.45 * sn)), (0.7, hh), (1, hh * 0.8)]
    dn = [(0, 0.3 * hh * sn), (0.4, 0.55 * hh), (1, hh * 0.85)]
    x0, x1 = hx - hl + 1.5, hx + 1.5
    if gape:
        a = math.radians(gape)
        tip = (x1 - 3 - math.cos(a) * (hl - 4), hy + 0.6 + math.sin(a) * (hl - 4))
        parts.append(Part(Poly([(x0 + 1.5, hy + 0.2), (x1 - 2, hy + 0.2), tip]), "mouth", z=2.6, normal=(0, 0, 0.8)))
        parts.append(Part(Tube([(x1 - 3, hy + 1.2), tip], [1.5, 0.9]), "belly", z=2.7, inner=("skin", 0)))
        dn = [(0, 0.12 * hh), (0.6, 0.25 * hh), (1, hh * 0.8)]
    parts.append(Part(Loft(x0, x1, up, dn, mid=lambda t: hy), "skin", z=3,
                      region=under(y=hy + hh * 0.35), inner=("skin", 0)))
    for i in range(p["crown"]):
        bx = x1 - 0.6 - i * 1.9
        parts.append(Part(Poly([(bx - 1.2, hy - hh * 0.5), (bx + 1.0, hy - hh * 0.2), (bx + 3.0 - i * 0.5, hy - hh - 2.4 + i * 0.5)]),
                          "belly", z=3.2 - i * 0.05, normal=(0, -0.3, 1), light=-0.1, inner=("skin", 0)))
    if p["gills"]:
        for i, (gx, gy) in enumerate(((3.0, -5.6), (4.6, -3.4), (5.0, -0.8))):
            parts.append(Part(Tube([(x1 - 0.4, hy), (x1 - 0.4 + gx * 0.6, hy + gy * 0.8), (x1 - 0.4 + gx, hy + gy)],
                                   [1.0, 1.3, 0.6]), "gill", z=3.4 + i * 0.05, inner=("gill", 0)))

    def details(cv):
        def spot(x, y, rr, col, only="skin"):
            px, py = cv.pt(x, y)
            n = max(1, int(round(rr * cv.scale)))
            for j in range(-n, n + 1):
                for i in range(-n, n + 1):
                    if i * i + j * j <= n * n and cv.inside(px + i, py + j) and cv.idx[py + j][px + i] in cv.pal.index[only]:
                        cv.set(px + i, py + j, col)
        ramp = cv.pal.index["mark"]
        mark = lambda row: ("mark", min(len(ramp) - 1, row))  # noqa: E731
        for a, b in p["bands"]:
            for i in range(int((b - a) * 2 * cv.scale) + 1):
                x = a + i / (2 * cv.scale)
                c, low = cy, belly_y + 0.6 + (1.2 if int(a) % 2 else 0)
                if x > L:   # bars go on down the tail, which droops
                    t = min(5.99, max(0.0, (x - tp[0][0]) / p["tail"][0] * 6))
                    c = tp[int(t)][1] + (tp[int(t) + 1][1] - tp[int(t)][1]) * (t % 1)
                    low = c + tr[int(t)] * 0.4
                for j in range(int(r * 3 * cv.scale) * 2):
                    y = c - r * 1.5 + j / (2 * cv.scale)
                    if y > low:
                        continue
                    px, py = cv.pt(x + (y - cy) * 0.12, y)
                    if cv.inside(px, py) and cv.idx[py][px] in cv.pal.index["skin"]:
                        cv.set(px, py, mark(0 if y > c - r * 0.4 else 1))
        for x, y, rr in p["spots"]:
            spot(x, cy + y, rr, mark(0))
        if p["stripe"] is not None:
            for px, py in cv.pixels_on_line((x1, cy + p["stripe"] - lift * 0.4), (L + 6, cy + p["stripe"])):
                if cv.inside(px, py) and cv.idx[py][px]:
                    cv.set(px, py, mark(1))
        ex, ey = x0 + hl * 0.52, hy - hh * 0.35
        px, py = cv.pt(ex, ey)
        if cv.big:
            e = p["eye"]
            spot(ex, ey, e, "outline")
            cv.set(px - 1, py - 1, "eye")
            if e > 1.2:
                cv.set(px, py - 1, "eye")
            for a, b in zip([(x0 + 0.8, hy + hh * 0.1), (x0 + hl * 0.4, hy + hh * 0.28)],
                            [(x0 + hl * 0.4, hy + hh * 0.28), (x0 + hl * 0.72, hy + hh * 0.2)]):
                for qx, qy in cv.pixels_on_line(a, b):
                    cv.set(qx, qy, ("skin", 0))
            cv.set(*cv.pt(x0 + 1.4, hy - hh * 0.12), "outline")
            if p["eye3"]:
                for d in (0, 2.4):
                    qx, qy = cv.pt(ex + 2.0 + d, hy - hh * 0.86)
                    cv.set(qx, qy, "eye")
        else:
            cv.set(px, py, "outline")
    return Model(parts, p["ramps"], details)


def _above(p, head_up, wag=0.0, step=0):
    """Seen from above, head towards the top (head_up) or the bottom of the picture."""
    d = -1 if head_up else 1
    L, r = p["L"] * 0.72, p["r"] * p["wide"]
    k = p["legs"]
    parts = []
    n, r0, r1 = p["tail"]
    n = min(n * 0.62, 17.0)
    tp = [(wag * math.sin(i / 5 * math.pi * 1.3) * (1 + i * 0.4), -d * (L + n * i / 5)) for i in range(6)]
    tr = [max(0.6, r0 + (r1 - r0) * (i / 5) ** 0.75) for i in range(6)]
    if k:
        for sx in (-1, 1):
            for y0, fwd, on in ((L * 0.8, 1, True), (-L * 0.75, -1, p["hind"])):
                if on:
                    s = (1.8 if (sx > 0) == bool(step) else -0.6) * fwd
                    parts.append(Part(Tube([(0, d * y0), (sx * (r + 2.6 * k), d * (y0 + fwd * 0.6)),
                                            (sx * (r + 3.6 * k), d * (y0 + fwd * 3.0 + s))],
                                           [2.0 * k, 1.6 * k, 1.1 * k]), "skin", z=-1, light=-0.1))
    nl, nr = p["neck"]
    parts.append(Part(Union([Ellipse(0, 0, r, L * 1.15), Tube([(0, -d * L * 0.8)] + tp, [r * 0.7] + tr),
                             Tube([(0, d * L * 0.8), (0, d * (L + nl * 0.8))], [r * 0.75, nr])], k=0.1), "skin", z=0))
    if p["fringe"]:
        for sx in (-1, 1):
            for i in range(5):
                y = -L * 0.8 + i * L * 0.4
                parts.append(Part(Poly([(sx * r * 0.8, y - 1), (sx * r * 0.8, y + 1), (sx * (r + 2.0), y)]), "belly", z=-0.5,
                                  normal=(0, 0, 1)))
    hl, hh, hw = p["head"]
    hy = d * (L + nl * 0.8 + hl * 0.32)
    head = Union([Ellipse(0, hy, hw, hl * 0.42), Ellipse(0, hy + d * hl * 0.32, hw * (1 - 0.5 * p["snout"]), hl * 0.24)], k=0.1)
    parts.append(Part(head, "skin", z=1, inner=("skin", 0)))
    for i in range(p["crown"]):
        for sx in (-1, 1):
            a = hw * (0.35 + 0.35 * i)
            parts.append(Part(Poly([(sx * (a - 1), hy - d * 1.5), (sx * (a + 1), hy - d * 1.0), (sx * (a + 0.8), hy - d * (hl * 0.42 + 2.6 - i))]),
                              "belly", z=1.2, normal=(0, 0, 1), inner=("skin", 0)))
    if p["gills"]:
        for sx in (-1, 1):
            for i in range(3):
                parts.append(Part(Tube([(sx * hw * 0.7, hy - d * 2), (sx * (hw + 3.0), hy - d * (1 + i * 2.2))], [1.1, 0.7]),
                                  "gill", z=0.5, inner=("gill", 0)))

    def details(cv):
        ramp = cv.pal.index["mark"]
        for a, b in p["bands"]:
            for j in range(int((b - a) * 2 * cv.scale) + 1):
                y = d * -(a + j / (2 * cv.scale)) * 0.72
                for i in range(int(r * 4 * cv.scale) + 1):
                    x = -r + i / (2 * cv.scale)
                    px, py = cv.pt(x, y)
                    if cv.inside(px, py) and cv.idx[py][px] in cv.pal.index["skin"]:
                        cv.set(px, py, ("mark", min(1, len(ramp) - 1)))
        for x, y, rr in p["spots"]:
            for sx in (-1, 1):
                px, py = cv.pt(sx * r * 0.45, d * -x * 0.72)
                for q in ((0, 0), (1, 0), (0, 1), (1, 1)) if cv.big else ((0, 0),):
                    if cv.inside(px + q[0], py + q[1]) and cv.idx[py + q[1]][px + q[0]] in cv.pal.index["skin"]:
                        cv.set(px + q[0], py + q[1], ("mark", 0))
        if p["stripe"] is not None:
            for sx in (-1, 1):
                for px, py in cv.pixels_on_line((sx * r * 0.5, -L), (sx * r * 0.5, L)):
                    cv.set(px, py, ("mark", min(1, len(ramp) - 1)))
        for sx in (-1, 1):
            px, py = cv.pt(sx * hw * 0.72, hy + d * hl * 0.06)
            cv.set(px, py, "outline")
            if cv.big:
                cv.set(px, py + 1, "outline")
                cv.set(px + (1 if sx < 0 else -1), py, "eye")
    return Model(parts, p["ramps"], details)


def back(p, phase=0):
    return _above(p, True, wag=2.6 if phase else -2.2, step=phase)


def overworld(p, view, step):
    return _above(p, view == "north", wag=2.4 if step else -2.0, step=step)


FOOTPRINT = ["................", "................", "....#...#.......", ".....#..#..#....", ".#....#.#.#.....", "..##..####......",
             "....#####.......", ".....#####......", "......####......", ".......##.......", "................", "................",
             "................", "................", "................", "................"]

PLAN = BodyPlan("sprawler", "lizards and salamanders: long body, splayed legs, long tail",
                side=side, back=back, overworld=overworld, defaults=DEFAULTS, footprint=FOOTPRINT)
