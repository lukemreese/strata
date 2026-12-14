"""The bag screen: a canvas field pack (one frame per pocket) on sandstone.

The frames follow src/item_menu_icons.c: closed, then the open pocket for items (left side),
key items (the lid), capsules (front), techniques (right side) and forage (right top).
"""

from sprites.core.color import Palette, ramp
from sprites.core.geom import Ellipse, Model, Part, Tube
from sprites.core.image import bbox, write_indexed_png
from sprites.core.raster import render
from sprites.plans.canid import Facet
from . import theme as T

RAMPS = dict(outline=ramp("2a1e16"), canvas=ramp("6e5a34", "94794a", "b49a64", "d0ba86"),
             leather=ramp("5a3420", "85502e", "ac7444"), roll=ramp("3c5a3a", "587c50", "80a26e"),
             steel=ramp("7a7c80", "d0d4d4"), dark=ramp("1c1410"))


def box(x0, y0, x1, y1, cut=2.0):
    """A rectangle with its corners cut off."""
    return Facet([(x0 + cut, y0), (x1 - cut, y0), (x1, y0 + cut), (x1, y1 - cut),
                  (x1 - cut, y1), (x0 + cut, y1), (x0, y1 - cut), (x0, y0 + cut)])


def strap(a, b, r=1.3, z=6.0):
    return Part(Tube([a, b], [r, r]), "leather", z=z)


def pack(open_pocket):
    lid = open_pocket == "lid"
    parts = [
        # the rolled tarp, strapped on top (it swings back with the lid)
        Part(Tube([(-16, -25), (16, -25)], [4.6, 4.6]), "roll", z=1.0 if lid else 4.5),
        strap((-9, -29.4), (-9, -20.6), 1.2, 1.1 if lid else 4.8), strap((9, -29.4), (9, -20.6), 1.2, 1.1 if lid else 4.8),
        Part(box(-18, -20, 18, 27, 5), "canvas", z=2.0, flat=0.35),             # the body
        Part(box(-24, -1, -15, 22, 3), "canvas", z=1.6, flat=0.4, light=-0.1),  # side pockets
        Part(box(15, 4, 24, 22, 3), "canvas", z=1.6, flat=0.4, light=-0.1),
        Part(box(15, -13, 22, 2, 2.6), "canvas", z=1.5, flat=0.4, light=-0.1),
        Part(box(-11, 6, 11, 23, 3), "canvas", z=3.0, flat=0.35, light=0.05),   # the front pocket
        # the rock hammer in its loop on the left
        Part(Tube([(-20.5, -9), (-19.5, 15)], [1.3, 1.5]), "leather", z=5.0),
        Part(Facet([(-27, -12.4), (-24, -14.4), (-14.8, -14.0), (-14.8, -9.8), (-24, -10.4)]), "steel", z=5.2),
        Part(Tube([(-23.0, 6), (-17.0, 6)], [1.1, 1.1]), "leather", z=5.4),
    ]
    if lid:
        parts += [Part(box(-17, -40 + 12, 17, -15, 5), "canvas", z=1.8, flat=0.35, light=-0.12),
                  Part(Ellipse(0, -14.5, 15.5, 5.2), "dark", z=3.2),
                  Part(Ellipse(-5, -15.6, 4.6, 3.4, -20), "steel", z=3.4), Part(Ellipse(5.4, -15.0, 5.0, 2.8, 12), "roll", z=3.4),
                  Part(box(-18, -12, 18, -6, 2), "canvas", z=3.6, flat=0.35, light=0.08)]
    else:
        parts += [Part(box(-19, -22, 19, 1, 5), "canvas", z=4.0, flat=0.35, light=0.08),
                  strap((-9, -20), (-9, 5)), strap((9, -20), (9, 5)),
                  Part(box(-11.4, 1.4, -6.6, 6.0, 1), "steel", z=6.4), Part(box(6.6, 1.4, 11.4, 6.0, 1), "steel", z=6.4)]
    if open_pocket == "front":
        parts += [Part(Ellipse(0, 9, 9.6, 3.0), "dark", z=5.6), Part(Facet([(-11, 10), (11, 10), (12.5, 17), (-12.5, 17)]), "canvas", z=5.8, light=0.15)]
    else:
        parts += [Part(box(-11.6, 5, 11.6, 12, 2.4), "canvas", z=5.6, flat=0.35, light=0.14), Part(Ellipse(0, 12, 1.5, 1.5), "steel", z=6.4)]
    flaps = {"left": (-25, -2, -14.5), "right": (14.5, 3, 25), "top": (14.5, -14, 23)}
    for name, (x0, y, x1) in flaps.items():
        if name == open_pocket:
            out = -1 if x0 < 0 else 1
            edge = x0 if out < 0 else x1
            parts += [Part(Ellipse((x0 + x1) / 2, y + 2.4, 4.8, 2.6), "dark", z=5.9),
                      Part(Facet([(edge - out * 2, y - 1), (edge + out * 4.4, y - 5.6), (edge + out * 5.4, y - 2.0), (edge - out * 1, y + 3.4)]),
                           "canvas", z=6.0, light=0.15)]
        else:
            parts.append(Part(box(x0, y, x1, y + 5, 1.6), "canvas", z=1.7 if name != "left" else 4.2, flat=0.35, light=0.1))

    def details(cv):
        for x in range(-9, 10, 2):                       # stitching
            cv.set(*cv.pt(x, 20.5), ("canvas", 1))
        if not lid:
            for x in list(range(-17, -11, 2)) + list(range(-6, 7, 2)) + list(range(12, 18, 2)):
                cv.set(*cv.pt(x, -1.5), ("canvas", 1))
    return Model(parts, RAMPS, details)


FRAMES = [None, "left", "lid", "front", "right", "top"]
GROUND = {6: T.UMBER, 7: T.CLAY, 8: T.BARK, 9: T.PAPER, 10: T.PARCHMENT, 11: T.RUST, 12: T.SAND, 13: T.SAND_SHADE, 14: T.STONE,
          25: T.PARCHMENT, 26: T.PAPER, 28: T.SAND, 29: T.SAND_SHADE}


def build(written):
    pal = Palette(RAMPS)
    rows = []
    for pocket in FRAMES:
        frame = render(pack(pocket), 64, 1.0, False, (32, 34), pal)
        x0, y0, x1, y1 = bbox(frame)
        if min(x0, y0) < 0 or max(x1, y1) > 63:
            raise SystemExit(f"gen_ui_art: the pack ({pocket}) leaves its frame")
        rows += frame
    colors = list(pal.colors) + [(0, 0, 0)] * (16 - len(pal.colors))
    if len(colors) > 16:
        raise SystemExit("gen_ui_art: the pack has too many colours")
    for who in ("male", "female"):
        rel = f"graphics/bag/bag_{who}.png"
        write_indexed_png(T.out(rel), rows, colors)
        written.append(rel)
        colors2 = T.stock_pal(f"bag/menu_{who}.pal")
        for i, c in GROUND.items():
            colors2[i] = c
        T.save_pal(f"graphics/bag/menu_{who}.pal", colors2, written)
    T.save_pal("graphics/bag/bag.pal", colors, written)
