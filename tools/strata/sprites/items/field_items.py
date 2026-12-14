"""Strata bag icons drawn with the creature rasteriser (core/raster.py): the seven forage
foods, the waders and the three fishing kits. 24x24, one palette each.

Each entry of ICONS is (ramps, parts, details): model coordinates are icon pixels with the
origin at the centre, so x and y run from -12 to 12 and art must stay inside +-11.
"""

import math

from ..core.color import Palette, ramp
from ..core.geom import Ellipse, Model, Part, Tube
from ..core.image import bbox, write_indexed_png, write_pal
from ..core.raster import render
from ..plans.canid import Facet

GREEN = ramp("2f5a2c", "4c8a3a", "82b850")
WOOD = ramp("5a3c26", "8a6038", "b88a54")


def fern_frond():
    stem = [(-7.5, 10.0), (-4.5, 4.0), (-2.5, -2.0), (0.0, -6.5), (4.5, -8.5), (7.6, -5.6), (6.2, -2.2), (3.6, -3.4)]
    parts = [Part(Tube(stem, [1.3, 1.2, 1.2, 1.3, 1.5, 1.5, 1.3, 1.1]), "green", z=2)]
    for t, (x, y) in enumerate([(-6.0, 7.0), (-4.4, 3.4), (-3.0, 0.0), (-1.6, -3.4)]):
        n = 6.2 - t * 0.9
        parts.append(Part(Ellipse(x - n * 0.5, y - 1.6, n * 0.55, 1.5, 28), "leaf", z=1))
        parts.append(Part(Ellipse(x + n * 0.6, y + 0.6, n * 0.55, 1.5, 12), "leaf", z=1))
    return dict(outline=ramp("16301a"), green=ramp("5c7a2a", "93b23e", "c6d868"), leaf=GREEN), parts, None


def palm_fruit():
    parts = [Part(Tube([(0.0, -10.0), (-0.6, -6.0), (-3.6, -2.0)], [1.2, 1.1, 1.0]), "wood", z=0),
             Part(Tube([(-0.4, -7.0), (4.0, -3.0)], [1.1, 1.0]), "wood", z=0),
             Part(Ellipse(4.8, 2.0, 4.8, 5.8, -14), "fruit", z=1),
             Part(Ellipse(-4.0, 3.6, 5.6, 6.6, 12), "fruit", z=2),
             Part(Ellipse(-3.4, -2.2, 3.0, 1.6, 8), "wood", z=3), Part(Ellipse(4.4, -3.0, 2.6, 1.4, -8), "wood", z=3)]

    def details(cv):
        for x in (-6.0, -3.6, -1.2):  # husk fibres
            cv.line((x, 2.0), (x * 0.9, 7.0), ("fruit", 1))
    return dict(outline=ramp("2c1810"), wood=WOOD, fruit=ramp("7a3420", "b0562c", "d88a44", "f0c078")), parts, details


def legume_pod():
    pts = [(-9.0, 6.4), (-5.0, 5.4), (0.0, 2.4), (4.6, -2.0), (7.8, -7.0)]
    parts = [Part(Tube(pts, [1.2, 3.3, 3.7, 3.4, 1.2]), "green", z=1),
             Part(Tube([(7.4, -6.4), (9.4, -9.6)], [1.1, 0.9]), "wood", z=0)]
    for x, y in ((-5.0, 5.2), (-0.8, 2.8), (3.2, -0.8)):
        parts.append(Part(Ellipse(x, y, 1.9, 1.7, -35), "bean", z=2))
    return dict(outline=ramp("1c2c14"), green=GREEN, bean=ramp("7c9a3c", "b4cc60", "e0ec9c"), wood=WOOD), parts, None


def seed_head():
    parts = [Part(Tube([(-6.0, 10.4), (-2.6, 4.0), (0.0, -1.0)], [0.9, 0.9, 0.9]), "stalk", z=0),
             Part(Tube([(-5.0, 8.0), (-8.6, 2.0), (-9.0, -2.0)], [1.2, 1.3, 0.6]), "stalk", z=0)]
    for k in range(5):
        x, y = -0.4 + k * 1.15, 0.6 - k * 2.1
        parts.append(Part(Ellipse(x - 2.5, y - 1.2, 2.6, 1.5, 68), "seed", z=2 + k * 0.1))
        parts.append(Part(Ellipse(x + 2.5, y + 0.4, 2.6, 1.5, -20 - 48), "seed", z=2 + k * 0.1))
    parts.append(Part(Ellipse(5.4, -9.0, 1.5, 2.2, 22), "seed", z=3))
    return dict(outline=ramp("35240f"), stalk=ramp("6a7030", "9ca048"), seed=ramp("9a6a24", "cc9a3c", "f0d078")), parts, None


def browse():
    parts = [Part(Tube([(-8.6, 9.6), (-2.0, 2.6), (3.0, -3.0), (6.8, -8.0)], [1.5, 1.3, 1.1, 0.8]), "wood", z=0),
             Part(Tube([(-2.0, 2.6), (-5.4, -4.0)], [1.1, 0.8]), "wood", z=0)]
    for x, y, a in ((-6.4, -6.6, 70), (-1.6, -3.4, 60), (-8.0, -0.6, 20), (4.4, 2.4, 20), (7.4, -2.4, 5), (2.6, -8.0, 75),
                    (0.8, 7.2, 35)):
        parts.append(Part(Ellipse(x, y, 3.7, 2.2, a), "leaf", z=1 + x * 0.01))

    return dict(outline=ramp("18301c"), leaf=GREEN, wood=WOOD), parts, None


def larvae():
    """One fat beetle grub curled in a C, head tucked at the lower right (two read as a shrimp)."""
    def at(deg, r=6.0):
        a = math.radians(deg)
        return r * math.cos(a), r * 0.95 * math.sin(a)
    parts = []
    for k in range(8):  # tail (upper right) round the back to the head
        x, y = at(-38 - k * 31)
        r = (2.9, 3.6, 4.0, 4.1, 4.0, 3.9, 3.6, 3.2)[k]
        parts.append(Part(Ellipse(x, y, r, r), "grub", z=k * 0.1, inner=("grub", 0)))
    for deg in (-196, -226, -252):  # three short legs inside the curl
        parts.append(Part(Tube([at(deg, 3.0), at(deg - 8, 0.4)], [0.9, 0.6]), "head", z=2))
    parts.append(Part(Ellipse(*at(-284, 6.4), 3.0, 2.8), "head", z=3))
    return dict(outline=ramp("3a2618"), grub=ramp("b08a5c", "dcc294", "f6ecd0"), head=ramp("7c3c1c", "b8662c")), parts, None


def carrion():
    parts = [Part(Tube([(-9.0, 5.8), (8.2, -5.6)], [1.6, 1.6]), "bone", z=1),
             Part(Ellipse(-9.0, 4.2, 1.8, 1.8), "bone", z=1.1), Part(Ellipse(-7.8, 7.4, 1.9, 1.9), "bone", z=1.1),
             Part(Ellipse(7.4, -7.6, 1.9, 1.9), "bone", z=1.1), Part(Ellipse(9.0, -4.8, 1.8, 1.8), "bone", z=1.1),
             Part(Ellipse(0.4, 0.4, 6.4, 5.2, -34), "meat", z=2), Part(Ellipse(2.8, 4.0, 3.2, 3.2, 10), "meat", z=1.9),
             Part(Ellipse(-1.4, -1.6, 2.6, 1.2, -34), "fat", z=3, line=False)]
    return dict(outline=ramp("2c1414"), bone=ramp("a89878", "dccfae", "f8f2dc"), meat=ramp("6c2224", "a03a34", "cc6450"),
                fat=ramp("e0a894")), parts, None


def waders():
    parts = [Part(Tube([(-3.4, -5.0), (-4.2, -10.2)], [0.9, 0.8]), "strap", z=0),
             Part(Tube([(3.4, -5.0), (4.2, -10.2)], [0.9, 0.8]), "strap", z=0),
             Part(Facet([(-5.6, -7.0), (5.6, -7.0), (6.2, 1.6), (-6.2, 1.6)]), "cloth", z=1),
             Part(Tube([(-3.4, 0.6), (-3.8, 7.6)], [2.9, 2.2]), "cloth", z=1.2),
             Part(Tube([(3.4, 0.6), (3.8, 7.6)], [2.9, 2.2]), "cloth", z=1.2),
             Part(Ellipse(-5.0, 9.0, 4.0, 2.0), "boot", z=2), Part(Ellipse(5.0, 9.0, 4.0, 2.0), "boot", z=2),
             Part(Facet([(-2.6, -4.6), (2.6, -4.6), (2.6, -1.6), (-2.6, -1.6)]), "strap", z=3)]
    return dict(outline=ramp("1c2420"), cloth=ramp("46583c", "6c8254", "98ac74"), strap=ramp("7c6238", "b8965a"),
                boot=ramp("2e2c30", "54525a")), parts, None


def fishing_kit(case, trim, reel, fish):
    """A rod laid across a tackle box; better kits have a brighter box, a bigger reel and a lure."""
    def make():
        parts = [Part(Tube([(-10.0, 3.0), (9.6, -10.0)], [1.2, 0.7]), "rod", z=3),
                 Part(Tube([(-10.2, 3.2), (-6.0, 0.4)], [1.6, 1.5]), "grip", z=3.2),
                 Part(Ellipse(-3.6, 1.0, reel, reel), "metal", z=3.4),
                 Part(Facet([(-8.6, 1.6), (8.6, 1.6), (8.6, 4.8), (-8.6, 4.8)]), "case", z=2, light=0.2),
                 Part(Facet([(-8.6, 4.6), (8.6, 4.6), (8.6, 10.0), (-8.6, 10.0)]), "case", z=2.1),
                 Part(Facet([(-1.6, 3.6), (1.6, 3.6), (1.6, 6.6), (-1.6, 6.6)]), "metal", z=2.5)]
        if fish:
            parts += [Part(Ellipse(7.4, -2.2, 1.5, 2.4), "lure", z=3)]

        def details(cv):
            cv.line((9.0, -9.0), (7.6, -4.0 if fish else 1.0), ("metal", 1), only_opaque=False)
        return dict(outline=ramp("20201e"), rod=WOOD, grip=ramp("6a2c20"), metal=ramp("7c8890", "d4dce0"),
                    case=ramp(*case), lure=ramp(*trim)), parts, details
    return make


GLASS = ramp("4c6c70", "88b0b0", "d2e6e0")


def bottle(width, label, stripes):
    """A stoppered field-clinic bottle; stronger medicine has a wider bottle and more label stripes."""
    def make():
        w = width
        parts = [Part(Tube([(0, -10.0), (0, -7.4)], [1.9, 1.9]), "cork", z=3),
                 Part(Tube([(0, -6.4), (0, -4.4)], [2.5, 2.5]), "glass", z=2),
                 Part(Facet([(-w + 2, -4.4), (w - 2, -4.4), (w, -1.6), (w, 9.0), (w - 1.4, 10.4), (-w + 1.4, 10.4), (-w, 9.0), (-w, -1.6)]),
                      "glass", z=1, flat=0.3),
                 Part(Facet([(-w + 0.2, 0.2), (w - 0.2, 0.2), (w - 0.2, 7.4), (-w + 0.2, 7.4)]), "paper", z=2.4, flat=0.2)]

        def details(cv):
            for k in range(stripes):
                cv.line((-w + 2, 2.6 + k * 2), (w - 2.4, 2.6 + k * 2), ("mark", 0))
        return dict(outline=ramp("1e2a2c"), glass=GLASS, cork=ramp("7a5230", "b08450"), paper=ramp("d8c8a0", "f4ead0"),
                    mark=ramp(label)), parts, details
    return make


def vial():
    """Antivenom: a rubber-capped vial and its syringe."""
    parts = [Part(Facet([(-8.6, -3.6), (-1.4, -3.6), (-1.4, 9.4), (-2.4, 10.4), (-7.6, 10.4), (-8.6, 9.4)]), "glass", z=2, flat=0.3),
             Part(Facet([(-8.0, -7.6), (-2.0, -7.6), (-2.0, -3.6), (-8.0, -3.6)]), "cap", z=3),
             Part(Facet([(-8.2, 2.0), (-1.8, 2.0), (-1.8, 9.6), (-8.2, 9.6)]), "serum", z=2.2, flat=0.3),
             Part(Tube([(3.4, 5.0), (7.2, -4.2)], [2.1, 2.1]), "glass", z=4),
             Part(Tube([(7.6, -5.4), (9.2, -9.2)], [0.8, 0.8]), "steel", z=3.6),
             Part(Tube([(7.4, -10.0), (10.2, -8.8)], [0.8, 0.8]), "steel", z=3.8)]

    def details(cv):
        cv.line((2.4, 7.2), (1.0, 10.4), ("steel", 1), only_opaque=False)
    return dict(outline=ramp("1e2a2c"), glass=GLASS, cap=ramp("8c3424", "c4583c"), serum=ramp("b08c28", "e4c85c"),
                steel=ramp("74787c", "d4d8d8")), parts, details


def salve():
    """A flat tin of salve, its lid leaning behind it."""
    parts = [Part(Ellipse(3.4, -4.2, 6.6, 5.6, -16), "tin", z=1), Part(Ellipse(3.4, -4.2, 4.2, 3.4, -16), "mark", z=1.4, line=False),
             Part(Ellipse(-1.0, 6.6, 9.4, 4.2), "tin", z=2), Part(Ellipse(-1.0, 3.8, 9.4, 3.8), "tin", z=2.4, light=0.2),
             Part(Ellipse(-1.0, 3.6, 7.6, 2.7), "salve", z=3), Part(Ellipse(0.8, 2.6, 2.8, 1.4, 10), "salve", z=3.2, line=False, light=0.3)]
    return dict(outline=ramp("2a241c"), tin=ramp("6a6e70", "a0a6a6", "dce0dc"), mark=ramp("c08a2c", "e8c060"),
                salve=ramp("b8a46c", "e8dcae", "fbf6dc")), parts, None


def smelling_salts():
    """A small blue bottle of smelling salts, uncorked."""
    parts = [Part(Tube([(-3.4, -5.0), (-3.4, -3.4)], [2.2, 2.2]), "blue", z=2), Part(Ellipse(-3.4, -5.8, 3.0, 1.2), "blue", z=2.4, light=0.3),
             Part(Facet([(-6.4, -2.4), (-0.4, -2.4), (2.4, 1.4), (2.4, 9.0), (1.0, 10.4), (-7.8, 10.4), (-9.2, 9.0), (-9.2, 1.4)]), "blue", z=1),
             Part(Facet([(-7.6, 3.0), (0.8, 3.0), (0.8, 7.8), (-7.6, 7.8)]), "paper", z=2.2, flat=0.2),
             Part(Tube([(6.4, 9.2), (9.2, 7.6)], [2.0, 1.7]), "cork", z=3)]

    def details(cv):
        for pts in ([(-1.4, -7.4), (0.4, -8.8), (-0.4, -10.6)], [(1.6, -6.0), (4.0, -7.2), (3.6, -9.4), (5.6, -10.6)]):
            cv.polyline(pts, ("paper", 1), only_opaque=False)
    return dict(outline=ramp("141c34"), blue=ramp("243c78", "3c64a8", "84b0dc"), paper=ramp("d8c8a0", "f4ead0"),
                cork=ramp("7a5230", "b08450")), parts, details


ICONS = {
    "potion": bottle(5.4, "a8482c", 1), "super_potion": bottle(6.8, "2c5c94", 2), "hyper_potion": bottle(8.4, "3c6c38", 3),
    "antidote": vial, "paralyze_heal": salve, "awakening": smelling_salts,
    "fern_frond": fern_frond, "palm_fruit": palm_fruit, "legume_pod": legume_pod, "seed_head": seed_head,
    "browse": browse, "larvae": larvae, "carrion": carrion, "waders": waders,
    "fishing_kit": fishing_kit(("4c5040", "72785c", "9ca080"), ("b83c2c",), 1.9, False),
    "good_fishing_kit": fishing_kit(("24506c", "38789c", "6cacc8"), ("b83c2c", "ec7444"), 2.3, True),
    "super_fishing_kit": fishing_kit(("7c2a24", "b04434", "dc7c58"), ("b88a24", "f4d060"), 2.7, True),
}


def build(written, path):
    for name, make in ICONS.items():
        ramps, parts, details = make()
        pal = Palette(ramps)
        rows = render(Model(parts, ramps, details), 24, 1.0, False, (12, 12), pal)
        x0, y0, x1, y1 = bbox(rows)
        if len(pal.colors) > 16 or min(x0, y0) < 0 or max(x1, y1) > 23:
            raise SystemExit(f"gen_item_art: {name}: too many colours or off the icon")
        colors = list(pal.colors) + [(0, 0, 0)] * (16 - len(pal.colors))
        png, plt = f"graphics/items/icons/strata_{name}.png", f"graphics/items/icon_palettes/strata_{name}.pal"
        write_indexed_png(path(png), rows, colors)
        write_pal(path(plt), colors)
        written += [png, plt]
