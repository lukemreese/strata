"""Standing figures at battle size: 64x64 trainer front pics (and the player's), from the same
specs and palettes as the overworld sheets, on the creature rasteriser (sprites/core).

Coordinates: x = 0 is the figure's axis, negative x is where the person looks (the screen's left,
towards the player's side); y = 0 is the top of the picture and y = 62 the ground.
"""

from sprites.core.geom import Ellipse, Model, Part, Poly, Tube, clamp, curve
from sprites.core.raster import render

GROUND = 61.0


class Trunk:
    """A body lofted along y: at height y it spans cx(y) - left .. cx(y) + right."""
    def __init__(self, y0, y1, half, cx=None):
        half = [(i / (len(half) - 1), v) for i, v in enumerate(half)]   # evenly spaced along y
        self.y0, self.y1, self.half, self.cx = y0, y1, half, cx or (lambda t: 0.0)
        ts = [i / 20 for i in range(21)]
        self.bbox = (min(self.cx(t) - curve(half, t) for t in ts), y0,
                     max(self.cx(t) + curve(half, t) for t in ts), y1)

    def q(self, x, y):
        t = (y - self.y0) / (self.y1 - self.y0)
        if t < 0 or t > 1:
            return -1.0
        return 1 - ((x - self.cx(t)) / curve(self.half, t)) ** 2


class Masked:
    """A shape cut by a rule."""
    def __init__(self, shape, keep):
        self.shape, self.keep, self.bbox = shape, keep, shape.bbox

    def q(self, x, y):
        return self.shape.q(x, y) if self.keep(x, y) else -1.0


class Scaled:
    """A shape drawn `k` times its size about (cx, cy)."""
    def __init__(self, shape, k, cx, cy):
        self.shape, self.k, self.cx, self.cy = shape, k, cx, cy
        x0, y0, x1, y1 = shape.bbox
        self.bbox = (cx + (x0 - cx) * k, cy + (y0 - cy) * k, cx + (x1 - cx) * k, cy + (y1 - cy) * k)

    def q(self, x, y):
        return self.shape.q(self.cx + (x - self.cx) / self.k, self.cy + (y - self.cy) / self.k)


HEAD = 0.88     # heads are laid out about 14 px tall and drawn at this size


class Figure:
    def __init__(self, spec):
        self.spec = spec
        self.parts = []
        self.ink = []          # painters run after shading
        self.up = {"short": 4.0, "average": 1.5, "tall": 0.0}[spec.height]   # how far the upper body drops
        sh, waist, hip = {"heavy": (9.6, 9.0, 8.8), "average": (8.6, 6.4, 6.6), "slim": (7.4, 5.0, 6.4)}[spec.build]
        if spec.height == "short":
            sh -= 0.4
        self.sh, self.waist, self.hip = sh, waist, hip

    def part(self, shape, role, z, **kw):
        ramp, light = self.spec.ramp(role), kw.pop("light", 0.0)
        if isinstance(ramp, tuple):
            ramp, shift = ramp
            light += shift * 0.3
        elif ramp == "grey" and role == "hair":
            light -= 0.2          # grey hair, not white: white is ("grey", 1)
        kw.setdefault("inner", (ramp, 0) if role not in ("hair", "hat") else "outline")
        self.parts.append(Part(shape, ramp, z=z, light=light, **kw))

    # ---- body ---------------------------------------------------------------
    def legs(self):
        """Weight on the far leg (screen right); the near one steps out, knee eased, toe out."""
        s, top = self.spec, 38 + self.up
        fat = {"heavy": 1.1, "average": 0.0, "slim": -0.4}[s.build]
        knee = (top + 57) / 2 + 0.6
        far = [(3.0, top), (4.3, knee), (4.6, 57.4)]
        near = [(-2.6, top), (-5.6, knee), (-7.4, 57.6)]
        for pts, z, toe in ((far, 10, -2.2), (near, 12, -3.4)):
            self.part(Tube(pts, [4.0 + fat, 3.0 + fat * 0.8, 2.3 + fat * 0.5]), "legs", z)
            x, y = pts[-1]
            self.part(Tube([(x, y - 0.2), (x, y + 1.4)], [2.5, 2.6]), "boots", z + 1)
            self.part(Tube([(x + 1.0, 60.2), (x + toe, 60.6)], [1.8, 1.4]), "boots", z + 2, line=False)
        legs = s.ramp("legs")
        legs = legs[0] if isinstance(legs, tuple) else legs

        def folds(cv):
            for a, b in (((-7.4, knee + 0.6), (-5.0, knee + 1.6)), ((2.4, knee + 1.4), (5.0, knee + 0.4)),
                         ((-1.2, top + 3.4), (-3.6, top + 4.6)), ((-8.6, 55.0), (-6.4, 55.6)), ((3.4, 55.4), (5.6, 54.8))):
                cv.line(a, b, (legs, 0))
        self.ink.append(lambda cv: self.only(cv, folds, lambda z: z in (10, 12)))

    def torso(self):
        s, up, sh, w = self.spec, self.up, self.sh, self.waist
        y0, y1 = 18.5 + up, 40 + up
        trunk = Trunk(y0, y1, [sh * 0.40, sh * 0.84, sh * 0.93, sh * 0.86, (sh + w) / 2 - 0.2, w, (w + self.hip) / 2, self.hip])
        top = s.top
        self.part(Tube([(-0.4, 15 + up), (0, 20 + up)], [2.1, 2.6]), "skin", 20, light=-0.3)
        outer = top in ("vest", "jacket", "coat", "blazer")
        self.part(trunk, "shirt", 22)
        if outer:
            end = 51 + up if top == "coat" else 41 + up if top != "vest" else 39 + up
            half = [sh * 0.44, sh * 0.9, sh * 0.98, sh * 0.93, (sh + w) / 2 + 0.5, w + 0.9, w + 1.2, self.hip + (1.5 if top == "coat" else 0.9)]
            gap = {"vest": 2.6, "jacket": 2.1, "coat": 2.8, "blazer": 1.4}[top]

            def keep(x, y):
                t = (y - y0) / (end - y0)
                open_ = gap + (1.2 * t if top != "blazer" else 2.6 * max(0, 0.35 - t) - 1.6 * min(1, max(0, t - 0.3) * 3))
                return abs(x + 1.2) > open_
            self.part(Masked(Trunk(y0, end, half), keep), "outer", 24, light=0.10 if s.ramp("outer") == "grey" else 0)
        if top in ("waders", "overalls"):
            def bib(x, y):
                if y < 25 + up:
                    return 2.6 < abs(x + 0.8) < 5.0
                return True
            self.part(Masked(Trunk(y0, y1 + 1, [sh * 0.4, sh * 0.86, sh * 0.95, sh * .9, (sh + w) / 2 + .2, w + .5, w + .8, self.hip + .4]), bib), "outer", 24)

    def arm(self, side, elbow, hand, z):
        s, up = self.spec, self.up
        sx = side * (self.sh - 2.0)
        shoulder = (sx, 22.6 + up)
        k = (self.sh - 8.6) * 0.8 * side     # broad people carry their arms further out
        elbow, hand = (elbow[0] + k, elbow[1] + up), (hand[0] + k * 0.5, hand[1] + up)
        role = "outer" if s.top in ("jacket", "coat", "blazer") else "shirt"
        light = 0.10 if s.ramp(role) == "grey" else 0.0
        fat = 0.5 if s.build == "heavy" else -0.3 if s.build == "slim" else 0.0
        dx, dy = hand[0] - elbow[0], hand[1] - elbow[1]
        n = max(1.0, (dx * dx + dy * dy) ** 0.5)
        dx, dy = dx / n, dy / n
        wrist = (hand[0] - dx * 1.6, hand[1] - dy * 1.6)
        if s.sleeves == "short":
            mid = ((shoulder[0] * 0.45 + elbow[0] * 0.55), (shoulder[1] * 0.45 + elbow[1] * 0.55))
            self.part(Tube([shoulder, elbow, wrist], [2.3, 1.9, 1.4]), "skin", z, inner="outline")
            self.part(Tube([shoulder, mid], [3.1 + fat, 2.9 + fat]), role, z + 1, light=light)
        else:
            self.part(Tube([shoulder, elbow, wrist], [3.1 + fat, 2.5 + fat, 2.0 + fat * 0.5]), role, z, light=light, inner="outline")
            ramp = s.ramp(role)
            name = ramp[0] if isinstance(ramp, tuple) else ramp

            def crease(cv):
                cv.line((elbow[0] - side * 0.4, elbow[1] - 1.0), (elbow[0] - side * 1.8, elbow[1] + 0.2), (name, 0))
            self.ink.append(lambda cv: self.only(cv, crease, lambda q: q == z))
        # a fist: the palm, then fingers curled past it, the thumb towards the body
        self.part(Tube([(hand[0] - dx * 0.4, hand[1] - dy * 0.4), (hand[0] + dx * 1.3, hand[1] + dy * 1.3)], [1.8, 1.6]), "skin", z + 1,
                  inner="outline")
        self.part(Ellipse(hand[0] - side * 1.5, hand[1] + 0.2, 0.9, 1.3), "skin", z + 1.5, line=False)

    # ---- head ---------------------------------------------------------------
    def head(self):
        s, up = self.spec, self.up
        hy = 10.6 + up
        self.hy = hy
        first = len(self.parts)
        # A three-quarter head: a round skull behind, the face tapering to the chin towards the left.
        jaw = 5.0 if s.build == "heavy" or s.beard else 3.9 if s.build == "slim" else 4.4
        self.part(Ellipse(0.4, hy - 1.4, 6.5, 6.6), "skin", 40, flat=0.35)
        self.part(Trunk(hy - 4, hy + 7.6, [5.9, 6.0, 5.9, 5.7, jaw + 0.7, jaw - 0.5, 1.8], cx=lambda t: -0.5 - 1.3 * t), "skin", 40.5,
                  flat=0.35, line=False, shadow=False)
        self.part(Ellipse(4.9, hy + 1.0, 1.4, 2.0), "skin", 41, light=-0.1)
        getattr(self, "hair_" + s.hair_style)(hy)
        if s.hat:
            getattr(self, "hat_" + s.hat)(hy)
        if s.beard == "beard":
            self.part(Masked(Trunk(hy, hy + 9.2, [6.0, 6.2, 6.1, 5.6, 4.6, 2.6], cx=lambda t: -0.6 - 1.2 * t),
                             lambda x, y: y > hy + 3.9 + (1.0 if -4 < x < 1.0 else -2.6 if x > 3 else 0)),
                      "hair", 42, inner=(self.hair_ramp(), 0))
        elif s.beard == "goatee":
            self.part(Ellipse(-1.9, hy + 6.9, 2.4, 1.9), "hair", 42, inner=(self.hair_ramp(), 0))
        for p in self.parts[first:]:
            p.shape = Scaled(p.shape, HEAD, 0.0, hy + 8.0)

    def at(self, x, y):
        """A point of the head's layout, on the picture."""
        return x * HEAD, self.hy + 8.0 + (y - 8.0) * HEAD

    def hair_ramp(self):
        r = self.spec.ramp("hair")
        return r[0] if isinstance(r, tuple) else r

    def cap(self, hy, line, side=4.0, down=3.0, grow=0.7, z=43):
        """Hair over the skull: above `line(x)`, and behind the ear down to hy + down."""
        shape = Ellipse(0.3, hy - 1.2, 6.8 + grow, 6.9 + grow)
        self.part(Masked(shape, lambda x, y: y < hy + line(x) or (x > side and y < hy + down)), "hair", z)

    def hair_short(self, hy):
        self.cap(hy, lambda x: -3.2 + (0.9 if int(x + 20) % 3 == 0 else 0) if x < 4 else 2, grow=0.9)

    def hair_crop(self, hy):
        self.cap(hy, lambda x: -4.2 if x < 3.4 else 1.5, down=2.5, grow=0.3)

    def hair_swept(self, hy):
        self.cap(hy, lambda x: -2.6 - 0.35 * (x + 6), grow=1.1)

    def hair_bald(self, hy):
        self.cap(hy, lambda x: -99 if x < 3.6 else 3, side=3.6, down=3.6, grow=0.4)

    def hair_bun(self, hy):
        self.part(Ellipse(2.0, hy - 7.6, 3.4, 2.7), "hair", 38)
        self.cap(hy, lambda x: -3.0 - 0.28 * abs(x + 1), grow=0.6)

    def hair_lowbun(self, hy):
        self.part(Ellipse(6.6, hy + 3.5, 2.8, 2.8), "hair", 38)
        self.cap(hy, lambda x: -3.0 - 0.28 * abs(x + 1), grow=0.6)

    def hair_ponytail(self, hy):
        self.part(Tube([(5.5, hy - 5), (9.6, hy - 3.5), (10.4, hy + 3), (8.6, hy + 9)], [2.2, 2.8, 2.6, 0.8]), "hair", 38)
        self.cap(hy, lambda x: -4.2 + 0.42 * max(0, x + 3) + (0.8 if int(x + 20) % 4 == 0 else 0), grow=0.7)

    def hair_bob(self, hy):
        self.part(Trunk(hy - 5, hy + 7.4, [5, 7.4, 8.0, 8.2, 7.6], cx=lambda t: 0.8), "hair", 37)
        self.cap(hy, lambda x: -2.4 if x < 2.6 else 6, side=2.6, down=6, grow=0.9)

    def hair_braid(self, hy):
        pts = [(5.2, hy + 2), (7.2, hy + 8), (6.4, hy + 15), (5.6, hy + 21)]
        self.part(Trunk(hy - 4, hy + 6, [5, 7.2, 7.4, 6], cx=lambda t: 0.8), "hair", 37)
        self.part(Tube(pts, [2.6, 2.5, 2.2, 1.2]), "hair", 36 if self.spec.hat else 35.5)
        self.cap(hy, lambda x: -5.2 + 0.8 * abs(x + 1.4), grow=0.8, down=5)

        def plait(cv):
            for k in range(5):
                y = hy + 8 + k * 2.8
                cv.line((4.6, y - 1), (6.4, y + .4), (self.hair_ramp(), 0))
        self.ink.append(plait)

    def hair_afro(self, hy):
        shape = Ellipse(0.8, hy - 2.6, 10.0, 7.9)
        self.part(Masked(shape, lambda x, y: y < hy - 3.4 + 0.10 * (x + 1) ** 2 * 0.5 or x > 4.2), "hair", 43)
        self.part(shape, "hair", 36)
        self.curls(hy, -12, 3)

    def hair_curly(self, hy):
        shape = Ellipse(0.5, hy - 2.0, 8.6, 7.0)
        self.part(Masked(shape, lambda x, y: y < hy - 3.2 + (0.8 if int(x + 20) % 3 else 0) or x > 4.0), "hair", 43)
        self.part(Masked(shape, lambda x, y: y < hy + 2), "hair", 36)
        self.curls(hy, -10, 2)

    def curls(self, hy, top, bottom):
        idx = self.hair_ramp()

        def rule(cv):
            def curl(x, y):
                i = cv.owner[y][x]
                return i >= 0 and self.parts[i].z in (36, 43) and ((x * 3 + y * 5) % 7 == 0 or (x * 5 + y * 2) % 11 == 0)
            cv.texture(idx, curl, -1, 1)
        self.ink.insert(0, rule)

    # ---- hats ---------------------------------------------------------------
    def no_hair_above(self, y0):
        """Clips hair that a hat covers."""
        for p in self.parts:
            if p.z in (43, 36, 37) and p.ramp == self.hair_ramp():
                shape = p.shape
                p.shape = Masked(shape, lambda x, y, sh=shape: y > y0)

    def hat_cap(self, hy):
        self.no_hair_above(hy - 4)
        self.part(Masked(Ellipse(0.4, hy - 2.6, 7.6, 7.4), lambda x, y: y < hy - 2.6), "hat", 44)
        self.part(Ellipse(-5.5, hy - 2.6, 5.2, 1.7, 8), "hat", 45)

    def hat_bucket(self, hy):
        self.no_hair_above(hy - 4)
        self.part(Trunk(hy - 10, hy - 3, [5.0, 6.2, 6.8, 7.2], cx=lambda t: 0.2), "hat", 44)
        self.part(Ellipse(0, hy - 2.6, 10.0, 2.3), "hat", 45)

    def hat_brim(self, hy):
        self.no_hair_above(hy - 4)
        self.part(Trunk(hy - 10.4, hy - 3, [4.6, 6.2, 6.6, 6.9], cx=lambda t: 0.2), "hat", 44)
        self.part(Trunk(hy - 5.8, hy - 3.2, [6.8, 7.0], cx=lambda t: 0.2), "band", 44.5, inner="outline")
        self.part(Ellipse(0, hy - 2.7, 12.6, 2.4), "hat", 45)

    def hat_hardhat(self, hy):
        self.no_hair_above(hy - 4)
        self.part(Masked(Ellipse(0.3, hy - 3, 8.0, 7.8), lambda x, y: y < hy - 2.6), "hat", 44, light=0.12)
        self.part(Ellipse(-2.6, hy - 2.6, 8.2, 1.6), "hat", 45, light=0.12)
        self.ink.append(lambda cv: [cv.line(self.at(x, -9), self.at(x + 0.6, -5), ("grey", 1)) for x in (-1.6, 2.4)])

    # ---- painted details ----------------------------------------------------
    def face(self, cv):
        """Eyes, brows, nose and mouth on whole pixels, looking left: the far eye is narrower."""
        s = self.spec
        hair = self.hair_ramp()
        oy = round(self.at(0, 0.2)[1])
        near, far = 0, -5            # x of the two eyes
        for ex, w in ((near, 2), (far, 1)):
            cv.line((ex, oy), (ex, oy + 1), "outline")
            if w == 2:
                cv.line((ex + 1, oy), (ex + 1, oy + 1), ("grey", 2))
            else:
                cv.line((ex + 1, oy + 1), (ex + 1, oy + 1), ("grey", 2))
            if s.eyewear == "glasses":
                cv.line((ex - 1, oy - 1), (ex + 2, oy - 1), ("grey", 0))
                cv.line((ex - 1, oy + 2), (ex + 2, oy + 2), ("grey", 0))
                cv.line((ex + 2, oy), (ex + 2, oy + 1), ("grey", 1))
            elif not s.hat:
                cv.line((ex, oy - 2), (ex + w, oy - 2), (hair, 0))
        if s.eyewear == "glasses":
            cv.line((near + 3, oy), (near + 4, oy), ("grey", 0))
        cv.line((-3, oy + 2), (-3, oy + 2), ("skin", 0))         # the nose's shadow
        my = oy + 4
        if s.beard == "beard":
            cv.line((-3, my), (-1, my), "outline")
        else:
            cv.line((-3, my), (-1, my), ("skin", 0))
            cv.line((0, my - 1), (0, my - 1), ("skin", 0))        # the corner turns up
        if s.beard == "moustache":
            cv.line((-4, my - 1), (0, my - 1), (hair, 0))
        elif s.beard == "goatee":
            cv.line((-4, my - 1), (0, my - 1), (hair, 1))

    def clothes(self, cv):
        s, up = self.spec, self.up
        shirt, outer = s.ramp("shirt"), s.ramp("outer")
        sname = shirt[0] if isinstance(shirt, tuple) else shirt
        oname = outer[0] if isinstance(outer, tuple) else outer
        if s.belt:
            cv.line((-self.waist - 0.2, 39 + up), (self.waist, 39 + up), "outline")
            cv.line((-self.waist - 0.2, 38 + up), (self.waist, 38 + up), ("hair", 0))
            cv.line((-2.0, 38 + up), (-0.6, 38 + up), ("grey", 2))
        if s.top in ("vest", "shirt", "jacket", "coat"):
            cv.line((-1.2, 23 + up), (-1.2, 36 + up), (sname, 0))
            cv.line((-4.8, 35 + up), (-3.0, 36.4 + up), (sname, 0))
            cv.line((-3.6, 20 + up), (-1.4, 23 + up), (sname, 0))
            cv.line((1.6, 20 + up), (-0.8, 23 + up), (sname, 0))
        if s.top == "vest":
            for x0, x1 in ((-6.4, -4.4), (3.4, 6.4)):
                for y in (25, 32):
                    cv.line((x0, y + up), (x1, y + up), (oname, 0))
                    cv.line((x0, y + 4 + up), (x1, y + 4 + up), (oname, 0))
        if s.top == "coat":
            for x0, x1 in ((-7.0, -5.0), (4.4, 7.4)):
                cv.line((x0, 38 + up), (x1, 38 + up), ("grey", 0))
        if s.top == "plaid":
            def check(x, y):
                return x % 4 == 0 or y % 4 == 0
            cv.texture(sname, check, -1, 1)
        if s.top == "hoodie":
            cv.line((-3.6, 20 + up), (-1, 23 + up), (sname, 0))
            cv.line((2.6, 20 + up), (0, 23 + up), (sname, 0))
            for x in (-2.4, 0.6):
                cv.line((x, 23 + up), (x, 27 + up), ("grey", 2))
            for a, b in (((-5, 33), (4, 33)), ((-5, 33), (-6.6, 38)), ((4, 33), (5.8, 38))):
                cv.line((a[0], a[1] + up), (b[0], b[1] + up), (sname, 0))
        if s.top in ("waders", "overalls"):
            for x in (-4.4, 2.8):
                cv.line((x, 25 + up), (x + 1, 25 + up), ("grey", 2))
            cv.line((-3.6, 28 + up), (2.4, 28 + up), (oname, 0))
            cv.line((-3.6, 33 + up), (2.4, 33 + up), (oname, 0))
        if "hivis" in s.extras:
            for y in (28, 34):
                for x0, x1 in ((-7.4, -4.6), (2.8, 7.4)):
                    cv.line((x0, y + up), (x1, y + up), ("grey", 2))
        if "bandana" in s.extras:
            band = s.ramp("band")
            for k in range(4):
                cv.line((-3.8 + k * 0.8, 19 + k + up), (2.6 - k * 0.8, 19 + k + up), (band, 2 - k // 2))
        if s.pack:
            pack = s.ramp("pack")
            for x in (-6.0, 4.8):
                cv.line((x, 20 + up), (x, 31 + up), (pack, 0))
                cv.line((x + 1, 20 + up), (x + 1, 31 + up), (pack, 1))

    # ---- props: what each person holds ---------------------------------------
    def prop(self):
        s, up = self.spec, self.up
        kind = s.prop
        paint = self.parts.append

        def box(x, y, w, h, ramp, z, light=0.0, slant=0.0):
            pts = [(x + slant, y + up), (x + w + slant, y + up), (x + w, y + h + up), (x, y + h + up)]
            paint(Part(Poly(pts), ramp, z=z, normal=(-0.2, -0.3, 0.93), light=light))
        if kind == "clipboard":
            box(-7, 23.5, 10, 12.5, "grey", 35.5, 0.35)
            self.ink.append(lambda cv: [cv.line((-5, y + up), (1, y + up), ("grey", 1)) for y in (26, 28, 30, 32)])
        elif kind == "notebook":
            box(-6.5, 26.5, 9, 9, "b", 35.5)
            self.ink.append(lambda cv: cv.line((-4, 29 + up), (0, 29 + up), ("grey", 2)))
        elif kind == "capsule":
            paint(Part(Tube([(-13.5, 17 + up), (-13.5, 21 + up)], [2.6, 2.6]), "grey", z=34, light=0.15))
            self.ink.append(lambda cv: cv.line((-16, 19.5 + up), (-11, 19.5 + up), (s.ramp("shirt"), 1)))
        elif kind == "hammer":
            paint(Part(Tube([(-11.6, 19 + up), (-11.6, 37 + up)], [1.2, 1.2]), "hair", z=33))
            paint(Part(Tube([(-16.6, 20 + up), (-9.4, 18.5 + up)], [0.9, 1.9]), "grey", z=33.5))
        elif kind == "jar":
            box(-16.4, 13.5, 6, 5, "grey", 33, 0.35)
            box(-16.4, 17.5, 6, 5, "a", 33.5)
            box(-15.9, 11.5, 5, 2, "b", 34)
        elif kind == "net":
            paint(Part(Tube([(-13, 14), (-12, 58)], [1.0, 1.0]), "a", z=33))
            paint(Part(Ellipse(-13.4, 8.6, 5.4, 6.4), "grey", z=32))
            self.ink.append(lambda cv: [cv.set(x, y, ("grey", 0)) for y in range(2, 17) for x in range(12, 26)
                                        if (x + y) % 3 == 0 and cv.owner[y][x] >= 0 and cv.owner[y][x] == len(self.parts) - 1])
        elif kind == "cast":      # a plaster cast of a three-toed track
            paint(Part(Ellipse(-2.5, 30 + up, 6.4, 6.0), "grey", z=35.5, light=0.15, flat=0.25))

            def toes(cv):
                for a, b in (((-2.5, 33), (-2.5, 26.5)), ((-2.5, 32.5), (-5.4, 28.5)), ((-2.5, 32.5), (0.4, 28.5))):
                    cv.line((a[0], a[1] + up), (b[0], b[1] + up), ("grey", 0))
            self.ink.append(toes)
        elif kind == "jaw":       # a small fossil jaw with teeth
            paint(Part(Tube([(-19, 18.5 + up), (-12.5, 20 + up), (-9.6, 14.6 + up)], [1.6, 2.2, 1.7]), "grey", z=34, light=0.1))
            self.ink.append(lambda cv: [cv.line((x, 16.4 + up), (x, 17.4 + up), ("grey", 2), False) for x in (-18.5, -16.5, -14.5)])
        elif kind == "binoculars":
            for x in (-4.6, 0.2):
                paint(Part(Tube([(x, 26 + up), (x, 31.5 + up)], [1.6, 2.2]), "grey", z=35.5, light=-0.3))
            self.ink.append(lambda cv: [cv.line((a, 21 + up), (b, 26 + up), ("grey", 0)) for a, b in ((-4.5, -4.6), (3.0, 0.2))])

    ARMS = {   # (elbow, hand) of the arm on the screen's left (front), then the right (back)
        "relaxed": (((-10.6, 30), (-10.4, 37)), ((10.6, 30), (10.4, 37))),
        "hip": (((-10.6, 30), (-10.4, 37)), ((13.4, 29), (8.0, 35))),
        "hold": (((-11.4, 31), (-6.0, 34)), ((10.6, 30), (3.0, 34.5))),
        "raise": (((-12.8, 28), (-13.4, 23.5)), ((10.8, 30), (10.4, 37))),
        "pole": (((-12.6, 28), (-12.4, 25)), ((13.4, 29), (8.0, 35))),
        "pockets": (((-11.6, 31), (-5.6, 36)), ((11.6, 31), (5.0, 36))),
    }

    def build(self):
        s = self.spec
        self.legs()
        self.torso()
        front, back = self.ARMS[s.pose]
        self.arm(1, *back, 30)
        self.arm(-1, *front, 35)
        if s.pack:
            self.part(Trunk(19 + self.up, 37 + self.up, [6, 11.5, 12, 11.4, 10]), "pack", 5)
        self.head()
        if s.prop:
            self.prop()
        self.ink.append(self.face)
        self.ink.append(self.clothes)

        def details(cv):
            for paint in self.ink:
                if paint == self.clothes:
                    self.behind(cv, paint)
                else:
                    paint(cv)
        return Model(self.parts, None, details=details)

    def only(self, cv, paint, keep):
        """Paint, then restore every pixel whose part's z fails `keep`."""
        before = [row[:] for row in cv.idx]
        paint(cv)
        for y in range(cv.h):
            for x in range(cv.w):
                i = cv.owner[y][x]
                if i < 0 or not keep(self.parts[i].z):
                    cv.idx[y][x] = before[y][x]

    def behind(self, cv, paint):
        """Garment details must not run over arms, hands, hair or props: restore those pixels."""
        before = [row[:] for row in cv.idx]
        paint(cv)
        for y in range(cv.h):
            for x in range(cv.w):
                i = cv.owner[y][x]
                z = self.parts[i].z if i >= 0 else 0
                if not (20 <= z < 30 or (z >= 30 and self.spec.top == "plaid" and z < 37)):
                    cv.idx[y][x] = before[y][x]


def front(spec):
    """The 64x64 front pic as rows of palette indices."""
    return render(Figure(spec).build(), 64, 1.0, False, (34, 0), spec.palette)
