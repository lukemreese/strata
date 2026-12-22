"""pterosaur body plan: azhdarchids, standing on folded wings like a tall stork on four limbs
(the terrestrial-stalking model of Witton & Naish 2008). Frame 2 dips the beak to the ground.

Species (taxonomy.py):
    infernodrako  Infernodrakon hastacollis (Hell Creek Fm, MT; one neck vertebra; body from its kin)

Knobs: neck, beak (lengths), crest (height). Ramps: outline, fuzz (4), belly (2), wing (3), beak (3), crest (1), eye (1).
"""

from ..core.geom import Ellipse, Loft, Model, Part, Poly, Tube, Union, turn
from ..core.plan import BodyPlan

DEFAULTS = dict(neck=22.0, beak=22.0, crest=3.6)
BASE = (-4.0, -2.0)


def side(p, phase=0, step=None):
    walk = 0 if step is None else (2.6 if step else -2.6)
    dip = 34.0 if phase else 0.0
    parts = []
    n = p["neck"]

    def nk(pt):
        return turn(pt, BASE, -dip)
    neck = [BASE, nk((-7.0, -2.0 - n * 0.4)), nk((-7.6, -2.0 - n * 0.8)), nk((-9.0, -2.0 - n))]
    hx, hy = neck[-1]
    for near in (False, True):
        s = walk if near else -walk
        z, dx, li = (3.0, 0.0, 0.0) if near else (-2.0, 4.0, -0.22)
        # hind leg
        parts.append(Part(Tube([(11.0 + dx, 4.0), (8.0 + dx - s * 0.4, 13.0), (12.0 + dx - s, 22.0)], [2.6, 1.6, 1.1]), "fuzz", z=z - 1.2,
                          light=li, inner=("fuzz", 0)))
        parts.append(Part(Tube([(12.4 + dx - s, 23.0), (7.0 + dx - s, 23.6)], [1.1, 0.8]), "wing", z=z - 1.1, light=li, inner=("wing", 0)))
        # wing limb: arm, forearm, metacarpal to the hand; the folded wing finger sweeps up and back
        el, wr, hand = (3.0 + dx, 7.0), (-5.0 + dx + s * 0.5, 9.0), (-6.5 + dx + s, 22.6)
        tip = (22.0 + dx, -10.0)
        parts.append(Part(Poly([(-2.0 + dx, 1.0), wr, (hand[0] + 1.0, hand[1] - 8), (8.0 + dx, 8.0), tip, (12.0 + dx, 0.0)]), "wing",
                          z=z - 0.6, normal=(0.1, -0.1, 0.9), light=li - 0.1, inner=("wing", 0)) if near else
                     Part(Tube([wr, (hand[0] + 2.0, hand[1] - 6)], [1.4, 1.2]), "wing", z=z - 0.6, light=li))
        parts.append(Part(Tube([(-3.0 + dx, 0.0), el, wr], [2.8, 2.0, 1.7]), "fuzz", z=z, light=li, inner=("fuzz", 0)))
        parts.append(Part(Tube([wr, hand], [1.6, 1.2]), "wing", z=z + 0.1, light=li + 0.1, inner=("wing", 0)))
        if near:  # the folded wing finger (the far one is hidden: drawn, the two crossed like scissors)
            parts.append(Part(Tube([(hand[0], hand[1] - 3.0), (8.0 + dx, 5.0), tip], [1.3, 1.2, 0.6]), "wing", z=z + 0.2,
                              light=li + 0.15, inner=("wing", 0)))
        parts.append(Part(Tube([hand, (hand[0] - 3.4, 23.6)], [1.1, 0.7]), "wing", z=z + 0.1, light=li, inner=("wing", 0)))
    parts.append(Part(Union([Ellipse(4.0, 1.0, 10.0, 6.4, 24), Ellipse(-3.0, -1.0, 6.0, 5.8)], k=0.12), "fuzz", z=0,
                      region=lambda x, y: "belly" if y > 3.6 + x * 0.35 else "fuzz"))
    parts.append(Part(Tube(neck, [4.4, 2.8, 2.4, 2.5]), "fuzz", z=0.6, inner=("fuzz", 0)))
    # head: long, toothless, low crest
    b = p["beak"]
    hd = -10.0 + dip * 1.25

    def H(u, v):
        return turn((hx + u, hy + v), (hx, hy), -hd)
    parts.append(Part(Tube([H(1.0, 0), H(-4.0, 0.4)], [3.6, 3.2]), "fuzz", z=4, inner=("fuzz", 0)))
    parts.append(Part(Poly([H(2.6, -2.0), H(1.0, -3.2 - p["crest"]), H(-4.0, -3.0 - p["crest"] * 0.7), H(-9.0, -1.6)]), "crest", z=3.9,
                      normal=(0, -0.2, 1), inner="outline"))
    parts.append(Part(Tube([H(-4.0, -0.2), H(-b * 0.55, 0.6), H(-b, 1.8)], [2.6, 1.7, 0.6]), "beak", z=4.2, inner=("beak", 0)))
    g = 9.0 if phase else 2.0
    j = turn((-b, 2.6), (-3.0, 2.0), -g)
    m = turn((-b * 0.55, 2.6), (-3.0, 2.0), -g)
    parts.append(Part(Tube([H(-3.0, 2.0), H(*m), H(*j)], [1.6, 1.2, 0.5]), "beak", z=4.1, light=-0.2, inner=("beak", 0)))

    def details(cv):
        px, py = cv.pt(*H(-2.6, -0.8))
        cv.set(px, py, "outline")
        if cv.big:
            for q in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                cv.set(px + q[0], py + q[1], "eye")
            cv.set(*cv.pt(*H(-b * 0.4, -0.2)), "outline")
    return Model(parts, p["ramps"], details)


def _front(p, away, step):
    """End-on: a narrow body between two wing limbs, the head high."""
    parts = []
    s = 1.4 if step else -1.4
    for sx in (-1, 1):
        o = s * sx
        parts.append(Part(Poly([(sx * 3, -2), (sx * 13, -7), (sx * 9, 6), (sx * 7, 11)]), "wing", z=-0.5, normal=(0, 0, 0.9), light=-0.1))
        parts.append(Part(Tube([(sx * 3, -1), (sx * 8, 5), (sx * 7, 14 + o)], [2.6, 1.7, 1.2]), "wing", z=1))
        parts.append(Part(Tube([(sx * 2.4, 5), (sx * 3, 13 - o)], [1.8, 1.1]), "fuzz", z=-1, light=-0.2))
    parts.append(Part(Ellipse(0, 1.5, 5.4, 6.6), "fuzz", z=0, region=None if away else (lambda x, y: "belly" if abs(x) < 3 and y > -1 else "fuzz")))
    parts.append(Part(Tube([(0, -2), (0, -13)], [3.2, 2.3]), "fuzz", z=0.5, inner=("fuzz", 0)))
    parts.append(Part(Ellipse(0, -15.5, 3.2, 3.2), "fuzz", z=2, inner=("fuzz", 0)))
    parts.append(Part(Poly([(-1.4, -17), (1.4, -17), (0.8, -22), (-0.8, -22)]), "crest", z=2.2 if away else 1.8, normal=(0, 0, 1)))
    if not away:
        parts.append(Part(Tube([(0, -14.6), (0, -7.0)], [2.0, 0.7]), "beak", z=3, inner=("beak", 0)))

    def details(cv):
        if not away:
            for sx in (-1, 1):
                cv.set(*cv.pt(sx * 2.4, -16.0), "outline")
    return Model(parts, p["ramps"], details)


def back(p, phase=0):
    return _front(p, True, phase)


def overworld(p, view, step):
    return _front(p, view == "north", step)


FOOTPRINT = ["................", "................", ".....#....#.....", "......#..#......", "......####......", ".......##.......",
             ".......##.......", "................", "..#.............", "...##...........", "....###.........", "..###...........",
             "....#...........", "................", "................", "................"]

PLAN = BodyPlan("pterosaur", "azhdarchid pterosaurs, standing on folded wings", side=side, back=back, overworld=overworld,
                defaults=DEFAULTS, footprint=FOOTPRINT)
