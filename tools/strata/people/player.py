"""The player's extra graphics: running, wading, fishing and field-move sheets, the ripple ring
that replaces the stock surfing creature, and the battle back pic. Same specs as everyone else
(cast.PLAYERS), so it is the same person in all of them.
"""

from sprites.core.geom import Ellipse, Model, Part, Tube
from sprites.core.image import crop
from sprites.core.raster import render

from . import figure, portrait

WATERLINE = 27     # canvas row at which a wading player disappears


def hcat(pics):
    return [sum((pic[y] for pic in pics), []) for y in range(len(pics[0]))]


def shift(pic, dx, dy):
    return crop(pic, -dx, -dy, len(pic[0]), len(pic))


def walk_run(spec):
    """18 frames of 16x32: the walking sheet, then the running sheet."""
    return hcat([figure.draw(spec, v, p) for v, p in figure.WALK + figure.RUN])


def wade(pic, spec, line=WATERLINE):
    """Cuts a figure off at canvas row `line` and draws the ripple in front of the body there."""
    foam, light = spec.palette.index["grey"][2], spec.palette.index["grey"][1]
    for y in range(line, 32):
        pic[y] = [0] * 32
    row = [x for x, v in enumerate(pic[line - 1]) if v]
    x0, x1 = min(row) - 2, max(row) + 2
    for x in range(max(0, x0), min(31, x1) + 1):
        pic[line][x] = foam if x0 + 2 <= x <= x1 - 2 else light
        if x0 + 4 <= x <= x1 - 4 and x % 3:
            pic[line + 1][x] = light
    return pic


def surfing(spec):
    """6 frames of 32x32: per view, wading to the waist, then the hop in or out of the water."""
    out = []
    for view in "SNW":
        out += [wade(shift(figure.draw(spec, view, "stand", 32), 0, 5), spec), figure.draw(spec, view, "step1", 32)]
    return hcat(out)


def ripple_ring(spec):
    """3 frames (S, N, W) of 32x32, drawn under the wading player 8 px lower than their sprite."""
    foam, light = spec.palette.index["grey"][2], spec.palette.index["grey"][1]
    cy = WATERLINE - 8
    pics = []
    for rx in (12.5, 12.5, 11.0):
        pic = [[0] * 32 for _ in range(32)]
        for rad, ry, color, gap in ((rx, 4.6, light, 5), (rx - 3.5, 2.8, foam, 0)):
            for y in range(32):
                for x in range(32):
                    d = ((x - 15.5) / rad) ** 2 + ((y - cy) / ry) ** 2
                    if 0.74 <= d <= 1.12 and not (gap and (x + 2 * y) % gap == 0):
                        pic[y][x] = color
        pics.append(pic)
    return hcat(pics)


def rod(pic, spec, a, b, under=False):
    """A rod from the grip `a` to the tip `b`, with a pale line hanging from the tip."""
    dark, light = spec.palette.index["hair"]
    n = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
    for i in range(n + 1):
        x = round(a[0] + (b[0] - a[0]) * i / n)
        y = round(a[1] + (b[1] - a[1]) * i / n)
        if 0 <= x < 32 and 0 <= y < 32 and not (under and pic[y][x]):
            pic[y][x] = dark if i < n * 0.6 else light


def fishing(spec):
    """24 frames of 32x32: 12 on the bank, then the same 12 waist-deep. Each 12: W, N, S, four
    each (rod back, up, cast, out). The engine draws W frames 1-3 eight px further west and S
    frames 2-3 eight px lower (AlignFishingAnimationFrames in src/fishing.c), and uses the second
    12 while wading (SetPlayerAvatarFishing)."""
    poses = [("W", "reach", 0, 0, (11, 16), (24, 3)), ("W", "cast", 8, 0, (17, 19), (14, 3)),
             ("W", "cast", 8, 0, (17, 19), (5, 7)), ("W", "hold", 8, 0, (17, 20), (1, 14)),
             ("N", "cast", 0, 0, (21, 16), (28, 4)), ("N", "cast", 0, 0, (20, 18), (24, 1)),
             ("N", "cast", 0, 0, (20, 18), (22, 0)), ("N", "cast", 0, 0, (20, 18), (21, 2)),
             ("S", "reach", 0, 0, (21, 14), (27, 1)), ("S", "cast", 0, 0, (17, 21), (21, 8)),
             ("S", "cast", 0, -8, (16, 13), (14, 27)), ("S", "hold", 0, -8, (16, 13), (15, 31))]
    out = []
    for drop in (0, 5):
        for view, pose, dx, dy, grip, tip in poses:
            pic = shift(figure.draw(spec, view, pose, 32), dx, dy + drop)
            if drop:
                wade(pic, spec, WATERLINE + dy)
            rod(pic, spec, (grip[0], grip[1] + drop), (tip[0], min(31, tip[1] + drop)), under=view == "N")
            out.append(pic)
    return hcat(out)


def field_move(spec):
    """5 frames of 32x32 facing south: ready, then a capsule held up."""
    out = []
    for pose in ("stand", "hold", "hold", "reach", "reach"):
        pic = figure.draw(spec, "S", pose, 32)
        if pose == "reach":
            grey, o = spec.palette.index["grey"], spec.palette.index["outline"][0]
            for y, row in enumerate(("oooo", "oWwo", "oggo", "oWwo", "oooo")):
                for x, ch in enumerate(row):
                    pic[7 + y][18 + x] = {"o": o, "W": grey[2], "w": grey[1], "g": grey[0]}[ch]
        out.append(pic)
    return hcat(out)


def region_icon(spec):
    """16x16: the head for the region map."""
    return crop(figure.draw(spec, "S", "stand"), 0, 5, 16, 16)


# ---------------------------------------------------------------------------
# battle back pic: the player from behind, waist up, 4 frames of 64x64
# ---------------------------------------------------------------------------
# (lean, (elbow, hand) of the throwing arm, (elbow, hand) of the other arm, capsule in hand).
# The throw plays 0, 1, 2, 0, 3 (sAnimCmd_Hoenn); 3 is also the resting pose.
BACK_FRAMES = [
    (-1, ((21, 51), (26, 45)), ((-17, 55), (-15, 65)), False),
    (-3, ((20, 48), (25, 38)), ((-17, 54), (-13, 65)), True),
    (-5, ((19, 38), (22, 27)), ((-19, 52), (-22, 62)), True),
    (0, ((17, 55), (16, 66)), ((-17, 55), (-16, 66)), False),
]


def back_model(spec, lean, throw, other, capsule):
    """Coordinates: x = 0 is the spine, y the picture's rows; the player looks up and right."""
    fig = portrait.Figure(spec)
    part = fig.part
    hx, hy = 2.0 + lean, 27.0

    def arm(side, pts, z):
        elbow, hand = pts
        shoulder = (side * 12.5 + lean * 0.5, 45)
        part(Tube([shoulder, elbow, hand], [5.2, 4.4, 3.6]), "shirt", z, inner="outline")
        part(Ellipse(hand[0], hand[1], 4.0, 3.8), "skin", z + 1, inner="outline")

    trunk = portrait.Trunk(38, 66, [7, 13.5, 14.5, 13.6, 12.6, 12.4], cx=lambda t: lean * 0.5 * (1 - t))
    part(trunk, "outer", 20)
    arm(-1, other, 18)
    arm(1, throw, 19)
    if capsule:
        cx, cy = throw[1]
        part(Tube([(cx, cy - 7), (cx, cy - 2)], [3.6, 3.6]), "grey", 18.5, light=0.15)
    # pack, with a lid, a pocket and the bedroll under it
    part(portrait.Trunk(43, 63, [8.5, 10.4, 10.8, 10.6, 10], cx=lambda t: 0.5 + lean * 0.4 * (1 - t)), "pack", 26, inner="outline")
    part(portrait.Trunk(42, 49, [8.4, 10.8, 10.2], cx=lambda t: 0.5 + lean * 0.4), "pack", 27, light=0.1)
    part(Tube([(-9, 62), (10, 62)], [3.4, 3.4]), "band", 28, inner="outline")
    # head from behind, turned a little to the right: cheek and ear show
    part(Tube([(hx, 34), (0.5 * lean, 42)], [5.0, 5.6]), "skin", 22, light=-0.15)
    part(Ellipse(hx + 1.6, hy + 2, 10.0, 10.6), "skin", 30, flat=0.35)
    part(portrait.Masked(Ellipse(hx - 0.6, hy + 1, 11.0, 11.4), lambda x, y: x < hx + 6.4 - 0.10 * max(0, y - hy) ** 1.5), "hair", 31)
    part(Ellipse(hx + 6.0, hy + 4, 2.0, 2.8), "skin", 32)
    if spec.hair_style == "braid":
        part(Tube([(hx - 2, 36), (hx - 3.4, 45), (hx - 2.4, 54), (hx - 3, 59)], [4.6, 4.0, 3.4, 1.4]), "hair", 33)
    part(portrait.Trunk(hy - 15, hy - 3, [7, 9.8, 10.8, 11.2], cx=lambda t: hx + 0.4), "hat", 40)
    part(portrait.Trunk(hy - 7.4, hy - 3, [11, 11.4], cx=lambda t: hx + 0.4), "band", 41, inner="outline")
    part(Ellipse(hx + 0.4, hy - 2, 19.0, 4.2, -4), "hat", 42)
    part(Tube([(hx - 5, 41), (hx + 5, 41)], [2.6, 2.6]), "band", 24)

    def details(cv):
        pack = spec.ramp("pack")
        x0 = 0.5 + lean * 0.4
        cv.line((x0 - 5, 54), (x0 + 5, 54), (pack, 0))
        cv.line((x0 - 5, 54), (x0 - 5, 58), (pack, 0))
        cv.line((x0 + 5, 54), (x0 + 5, 58), (pack, 0))
        cv.line((x0, 47), (x0, 51), ("grey", 0))
        for x in (-5, 6):                                   # bedroll straps
            cv.line((x, 59), (x, 65), ("hair", 0))
        cv.line((hx + 9.4, hy + 1.4), (hx + 9.4, hy + 3), "outline")   # the corner of an eye
        if spec.hair_style == "braid":
            for k in range(5):
                y = 39 + k * 4
                cv.line((hx - 6, y), (hx - 3, y + 2), ("hair", 0))
                cv.line((hx - 3, y + 2), (hx - 0.4, y), ("hair", 0))
        else:
            for x in (-6, -2, 2):
                cv.line((hx + x, hy + 8), (hx + x - 1, hy + 11), ("hair", 0))
        if capsule:
            cx, cy = throw[1]
            cv.line((cx - 4, cy - 6), (cx + 3, cy - 6), ("grey", 0))
    return Model(fig.parts, None, details=details)


def back(spec):
    """4 frames stacked: 64x256."""
    rows = []
    for frame in BACK_FRAMES:
        rows += render(back_model(spec, *frame), 64, 1.0, False, (31, 0), spec.palette)
    return rows
