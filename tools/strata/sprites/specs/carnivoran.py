"""Species specs for the carnivoran body plan (plans/carnivoran.py; the keys are
documented in plans/canid.py, whose engine it uses). Owned by the carnivore
artist. See specs/fish.py for the common keys.

Coat colours of extinct species are reconstructions (noted per species);
black-footed ferret colours are real.
"""

from ..core.color import ramp
from ..core.derive import derive
from ..plans.carnivoran import FOOTPRINTS
from .canid import DOG_RAMPS, TEAR, socks, tail_tip, ear_tip, rings


def whole(group, ramp_):
    """Colours a whole part group (legs, ear, ...) with one ramp."""
    return dict(on=group, kind="below", line=(0.0, -99.0, 0.0), ramp=ramp_)


def head_ell(cx, cy, rx, ry, ramp_, deg=0):
    return dict(on="head", kind="ell", e=(cx, cy, rx, ry, deg), ramp=ramp_)


CAT_WHISKERS = [((-6.0, 2.6), (-11.0, 1.6)), ((-6.0, 3.2), (-11.0, 4.2))]

SPECS = {
    # Protictis, Paleocene of MT/WY (~63 Ma), ~1.5 kg, ~50 cm with tail: a
    # viverravid, one of the earliest carnivoramorphs (known mostly from teeth).
    # Described as lightly built and mongoose-like, so drawn as one: long low
    # body, short legs, small round ears, pointed muzzle, a thin tapering tail.
    # Coat speculative: grizzled grey-olive with spotted flanks, plain tail.
    "protictis": dict(
        ramps={**DOG_RAMPS, "outline": ramp("201c18"), "fur": ramp("4c443a", "706656", "978a74", "bfb298"),
               "dark": ramp("28221c", "3e352c")},
        front=0.88, back=0.9, icon=0.44,
        shiny={"fur": dict(deg=-12, sat=1.5, val=1.05), "pale": dict(deg=0, sat=0.6, val=0.92)},
        body=dict(L=22.0, top_s=-5.2, top_h=-6.4, chest=8.6, waist=7.2, hip=8.8, sag=0.3),
        leg=dict(h=5.0, fr=(2.1, 1.4, 1.1), hr=(2.4, 1.5, 1.1), digi=0.3, paw=(3.2, 1.1), thigh=0.85),
        neck=dict(r0=3.9, r1=3.2, base=(0.5, 2.8)),
        head=dict(dx=-7.5, dy=-3.0, cr=4.5, ml=5.6, md=3.4, mdrop=0.4, mtilt=5.0, jd=1.8, stop=0.2, taper=0.55),
        ear=dict(kind="round", h=2.6, w=3.4, lean=20.0),
        tail=dict(len=25.0, a0=4.0, bend=6.0, r=(2.4, 1.6, 0.7), widest=0.15),
        eye=dict(dx=-2.4, dy=-0.8, r=1.35, line=TEAR),
        marks=[dict(on="torso", kind="spots", step=(4.0, 3.0), r=0.95, above=0.6, x=(-10.0, 13.0), ramp="dark")],
        footprint=FOOTPRINTS["canid"],
        ow_end=dict(head=2.2, ear=0.8),
    ),
    # Miacis, Bridger Fm (~48 Ma), ~1.5 kg, ~60 cm with tail: a miacid, stem
    # carnivoran. Its relative Vulpavus climbed well (Heinrich & Rose 1997,
    # compared with a coati), though not every miacid did; drawn as a climber:
    # crouched on short bent limbs, broad paws, the long full tail held up.
    # Coat speculative: a forest marten's, dark chocolate with a cream bib and
    # a boldly ringed tail.
    "miacis": dict(
        ramps={**DOG_RAMPS, "outline": ramp("1a100c"), "fur": ramp("3a2018", "5a3222", "7c482e", "a0663e"),
               "pale": ramp("c49a5c", "e4c684", "f6e6b8"), "dark": ramp("1c120e", "34221a")},
        front=0.88, back=0.9, icon=0.44,
        shiny={"fur": dict(deg=10, sat=0.45, val=1.3), "dark": dict(deg=0, sat=0.6, val=1.3)},
        body=dict(L=17.5, top_s=-6.0, top_h=-8.0, chest=10.6, waist=9.0, hip=11.0, sag=0.3),
        leg=dict(h=6.4, fr=(2.7, 2.0, 1.5), hr=(3.2, 2.1, 1.5), digi=0.3, paw=(4.0, 1.4), thigh=1.0),
        neck=dict(r0=4.4, r1=3.9, base=(0.5, 3.0)),
        head=dict(dx=-6.6, dy=-5.0, cr=5.6, ml=3.8, md=4.2, mdrop=0.4, mtilt=3.0, jd=2.3, stop=0.7, taper=0.7),
        ear=dict(kind="round", h=3.8, w=4.6, lean=12.0),
        tail=dict(len=27.0, a0=62.0, bend=-26.0, r=(2.8, 4.2, 2.4), widest=0.6),
        eye=dict(dx=-2.5, dy=-0.9, r=1.4, line=TEAR),
        marks=[socks(2.5), tail_tip(0.9), rings((0.2, 0.3), (0.4, 0.5), (0.6, 0.7), (0.78, 0.84), ramp_="pale")],
        footprint=FOOTPRINTS["canid"],
        ow_end=dict(head=2.1, ear=1.2, body=0.85, hindfeet=False, face=(0.95, 0.95), snout=(0.12, 0.9, 1.1),
                    tail=[(0.3, 1.5), (1.4, 1.7), (2.0, 0.9), (2.1, -0.2), (1.8, -1.0)], tail_r=(0.26, 0.32, 0.36, 0.36, 0.26)),
    ),
    # Mustela nigripes, the black-footed ferret (living; MT), ~0.9 kg. Real
    # colours: buff-yellow body with a brown-washed back, black mask across
    # the eyes, black legs and feet, black tail tip, white muzzle, forehead and
    # throat. Very long body, short legs, long neck, flat head, small round ears.
    "mustela": dict(
        ramps={
            "outline": ramp("201814"),
            "fur": ramp("6c5638", "967c56", "bca27a", "dac6a0"),
            "pale": ramp("d0c6ae", "ebe4d2", "fbf9f2"),
            "dark": ramp("1c1614", "382c26"),
            "skin": ramp("7a3c38"),
            "white": ramp("fcfaf4"),
        },
        front=0.92, back=0.95, icon=0.46,
        shiny={"fur": dict(deg=0, sat=0.25, val=1.1), "dark": dict(deg=10, sat=1.2, val=2.6)},
        body=dict(L=27.0, top_s=-5.0, top_h=-5.5, chest=8.0, waist=7.0, hip=8.2, sag=0.0),
        leg=dict(h=4.5, fr=(2.0, 1.5, 1.2), hr=(2.3, 1.6, 1.2), digi=0.4, paw=(2.8, 1.1), thigh=0.8,
                 far=(2.5, -2.0)),
        neck=dict(r0=3.6, r1=3.2, base=(0.0, 2.2)),
        head=dict(dx=-8.0, dy=-3.6, cr=4.4, cw=1.05, ml=2.6, md=3.4, mdrop=0.5, mtilt=6.0, jd=1.7, taper=0.62),
        ear=dict(kind="round", h=2.6, w=3.2, lean=10.0, dx=1.4, dy=0.4),
        tail=dict(len=15.0, a0=8.0, bend=-6.0, r=(1.9, 2.1, 1.4), widest=0.5),
        eye=dict(dx=-2.2, dy=-0.7, r=1.3),
        marks=[whole("legs", "dark"), tail_tip(0.6),
               head_ell(-2.0, -0.4, 2.7, 1.5, "dark", -8),
               dict(on="head", kind="below", line=(0.0, 0.6, 0.0), ramp="pale"),
               dict(on="head", kind="below", line=(0.0, -9.0, 0.0), x=(-99.0, -4.6), ramp="pale"),
               dict(on="head", kind="above", line=(0.0, -1.9, 0.0), x=(-3.8, 1.0), ramp="pale"),
               dict(on="torso", kind="above", line=(0.0, -3.2, 0.0), x=(-6.0, 14.0), ramp=("fur")),
               ],
        whiskers=[((-6.0, 1.4), (-10.0, 0.6)), ((-6.0, 2.0), (-10.0, 3.0))],
        action=dict(tilt=8.0, gape=-14.0, tail=-8.0),
        teeth=dict(canine=1.2),
        fur_dashes=None, ow_end=dict(head=2.2, body=0.6, hindfeet=False, neck=0.9, mask="dark", face=(0.95, 0.85),
                    tail=[(0.3, 1.7), (1.2, 1.9), (2.0, 1.6)], tail_r=(0.2, 0.22, 0.2)),
        ow_ramps=dict(legs="dark", muzzle="pale"),
    ),
    # Hoplophoneus, Brule Fm (~32 Ma), ~50 kg: a nimravid "false sabretooth".
    # Long body, short robust legs (semi-plantigrade), long blade-like upper
    # canines guarded by a bony flange on the lower jaw, a wide gape. Coat
    # speculative: tawny-brown with faint spots for a forest-edge ambusher.
    "hoplophoneus": dict(
        ramps={
            "outline": ramp("24180f"),
            "fur": ramp("5c4028", "86603c", "aa8456", "c8a676"),
            "pale": ramp("b8a080", "dccaa6", "f2e8d2"),
            "dark": ramp("2e2016", "4c3622"),
            "skin": ramp("7a3a34"),
            "white": ramp("f6f0dc"),
            "eye": ramp("c09030"),
        },
        front=0.88, back=0.92, icon=0.44,
        shiny={"fur": dict(deg=0, sat=0.35, val=0.62), "pale": dict(deg=0, sat=0.4, val=0.7)},
        body=dict(L=24.0, top_s=-9.5, top_h=-9.0, chest=13.0, waist=10.5, hip=11.5, sag=0.6),
        leg=dict(h=8.0, fr=(3.4, 2.4, 1.9), hr=(3.4, 2.2, 1.8), digi=0.55, paw=(4.0, 1.6), thigh=1.0),
        neck=dict(r0=5.2, r1=4.6, base=(0.0, 3.4)),
        head=dict(dx=-7.0, dy=-4.5, cr=5.9, ml=2.6, md=5.2, mdrop=0.4, mtilt=6.0, jd=2.4, cheek=0.55,
                  taper=0.8),
        ear=dict(kind="round", h=3.2, w=3.6, lean=20.0, dx=1.0, dy=0.6),
        tail=dict(len=22.0, a0=55.0, bend=-10.0, r=(2.6, 2.4, 1.5), widest=0.3),
        eye=dict(dx=-2.8, dy=-1.0, r=1.45, iris="eye"),
        marks=[tail_tip(0.86),
               dict(on="torso", kind="spots", step=(4.0, 3.4), r=0.9, above=-1.0, x=(-12.0, 15.0), ramp="dark"),
               dict(on="tail", kind="rings", bands=[(0.55, 0.62), (0.7, 0.77)], ramp="dark")],
        teeth=dict(canine=0.0, sabre=(6.4, 0.3), flange=(0.2, 3.0)),
        whiskers=[((-6.2, 2.0), (-10.5, 1.0)), ((-6.2, 2.6), (-10.5, 3.6))],
        action=dict(tilt=10.0, gape=-34.0, tail=-10.0),
        footprint=FOOTPRINTS["cat"],
    ),
    # Miracinonyx trumani, Natural Trap Cave (~20 ka), ~70 kg: the "American
    # cheetah", a puma relative that converged on the cheetah build: small
    # head, short face, very long slender legs, deep chest, narrow waist, long
    # tail. Coat speculative: plain tawny like its closest relative the puma
    # (no cheetah spots or tear lines), dark tail tip and whisker patch.
    "miracinonyx": dict(
        ramps={
            "outline": ramp("26190f"),
            "fur": ramp("6a4a2e", "967048", "bc9466", "d8b88a"),
            "pale": ramp("c6b294", "e4d8c0", "f8f2e4"),
            "dark": ramp("2c2016", "4a3826"),
            "skin": ramp("8a4a40"),
            "white": ramp("f8f4e8"),
            "eye": ramp("b89236"),
        },
        front=0.84, back=0.88, icon=0.42,
        shiny={"fur": dict(deg=-6, sat=0.55, val=0.78)},
        body=dict(L=22.0, top_s=-11.0, top_h=-11.0, chest=13.0, waist=7.5, hip=10.0, sag=0.8),
        leg=dict(h=16.0, fr=(2.7, 1.8, 1.4), hr=(3.2, 1.8, 1.4), digi=1.0, paw=(3.4, 1.35), thigh=1.0,
                 far=(3.5, -3.0), knee=3.5, hock=2.5),
        neck=dict(r0=4.6, r1=3.8, base=(0.0, 3.4)),
        head=dict(dx=-7.0, dy=-4.5, cr=4.8, ml=2.4, md=4.2, mdrop=0.3, mtilt=6.0, jd=2.0, cheek=0.35,
                  taper=0.82),
        ear=dict(kind="round", h=3.0, w=3.4, lean=24.0, dx=1.2, dy=0.6),
        tail=dict(len=27.0, a0=62.0, bend=-13.0, r=(2.2, 2.0, 1.5), widest=0.3),
        eye=dict(dx=-2.4, dy=-0.9, r=1.35, iris="eye"),
        marks=[tail_tip(0.88), head_ell(-6.0, 2.6, 1.3, 1.0, "dark")],
        whiskers=[((-5.6, 2.4), (-9.6, 1.4)), ((-5.6, 3.0), (-9.6, 4.0))],
        action=dict(tilt=6.0, gape=-20.0, tail=-12.0),
        footprint=FOOTPRINTS["cat"],
    ),
    # Panthera atrox, Natural Trap Cave (~20 ka), ~350 kg: the American lion,
    # bigger than living lions, longer-legged. Plain tawny lion coat with a dark
    # tail tuft; maneless here (cave art of the related cave lion shows no mane;
    # for P. atrox it is unknown).
    "panthera": dict(
        ramps={
            "outline": ramp("24180e"),
            "fur": ramp("6c4e2e", "9a764a", "c09a68", "dcbe8c"),
            "pale": ramp("c8b694", "e4d8bc", "f6f0e0"),
            "dark": ramp("2a1e14", "4a3624"),
            "skin": ramp("8a4a40"),
            "white": ramp("f8f4e6"),
            "eye": ramp("b88a30"),
        },
        front=0.77, back=0.79, icon=0.39,
        shiny={"fur": dict(deg=4, sat=0.3, val=1.12), "dark": dict(deg=0, sat=0.6, val=1.5)},
        body=dict(L=26.0, top_s=-12.0, top_h=-11.5, chest=16.0, waist=12.5, hip=13.5, sag=1.0, chest_w=1.05),
        leg=dict(h=13.0, fr=(4.0, 2.8, 2.2), hr=(4.0, 2.5, 2.0), digi=1.0, paw=(4.6, 2.0), thigh=1.05,
                 far=(3.5, -3.0), knee=3.5),
        neck=dict(r0=6.4, r1=5.4, base=(0.0, 4.0)),
        head=dict(dx=-8.0, dy=-5.0, cr=6.6, ml=3.4, md=6.0, mdrop=0.6, mtilt=6.0, jd=2.8, cheek=0.7,
                  taper=0.85, stop=0.3),
        ear=dict(kind="round", h=3.4, w=3.8, lean=24.0, dx=1.6, dy=0.6),
        tail=dict(len=28.0, a0=62.0, bend=-10.0, r=(2.6, 2.2, 2.6), widest=0.3),
        eye=dict(dx=-2.9, dy=-1.3, r=1.4, iris="eye"),
        marks=[tail_tip(0.86), head_ell(-7.5, 3.0, 1.5, 1.1, "dark")],
        whiskers=[((-7.4, 2.8), (-12.0, 1.8)), ((-7.4, 3.4), (-12.0, 4.4))],
        action=dict(tilt=8.0, gape=-24.0, tail=-10.0),
        teeth=dict(canine=2.2),
        footprint=FOOTPRINTS["cat"],
    ),
    # Arctodus simus, Natural Trap Cave (~20 ka), ~900 kg: the giant short-faced
    # bear (Tremarctinae). Long legs, short deep body, short broad face, small
    # round ears, stub tail, plantigrade feet with long claws. Coat speculative:
    # dark brown with a pale muzzle and pale "spectacle" marks around the eyes,
    # after its living relative the spectacled bear.
    "arctodus": dict(
        ramps={
            "outline": ramp("1e140e"),
            "fur": ramp("3c2a1e", "5a4030", "7a5a42", "9c7c5c"),
            "pale": ramp("a08462", "c4aa84", "e0cca8"),
            "dark": ramp("22170f", "34241a"),
            "skin": ramp("6a3832"),
            "white": ramp("f0e8d8"),
            "claw": ramp("cfc4b0"),
        },
        front=1.1, back=1.14, icon=0.55,
        shiny={"fur": dict(deg=8, sat=1.15, val=1.45), "pale": dict(deg=0, sat=0.8, val=1.08)},
        body=dict(L=19.0, top_s=-15.0, top_h=-13.5, chest=18.0, waist=15.0, hip=16.0, sag=0.0,
                  chest_w=1.0, rump_w=1.0, hump=(2.5, 3.0, 8.0, 5.5)),
        leg=dict(h=13.0, fr=(4.4, 3.4, 2.9), hr=(4.6, 3.4, 2.8), digi=0.15, paw=(6.0, 2.0), thigh=1.0,
                 far=(3.0, -2.5), knee=2.0, hock=1.0),
        neck=dict(r0=7.0, r1=6.2, base=(-0.5, 4.5)),
        head=dict(dx=-8.0, dy=-1.5, cr=7.2, cw=1.0, ml=1.8, md=6.2, mdrop=1.0, mtilt=12.0, jd=3.0, cheek=0.8,
                  taper=0.8, stop=0.6),
        ear=dict(kind="round", h=3.6, w=4.2, lean=10.0, dx=1.8, dy=0.6),
        tail=dict(len=4.0, a0=40.0, bend=0.0, r=(2.4, 2.4, 1.6), widest=0.5),
        eye=dict(dx=-3.4, dy=-1.4, r=1.3),
        marks=[head_ell(-3.4, -1.0, 2.6, 2.0, "pale"),
               dict(on="head", kind="below", line=(0.0, 1.8, 0.0), x=(-99.0, -6.2), ramp="pale"),
               dict(on="head", kind="below", line=(0.0, -9.0, 0.0), x=(-99.0, -7.5), ramp="pale")],
        belly=(99.0, 0.0), throat=(99.0, 0.0),
        claws=True, fur_dashes=(3, 4),
        action=dict(tilt=12.0, gape=-24.0, tail=0.0),
        teeth=dict(canine=2.4),
        ow=dict(tracks="TRACKS_FOOT"),
        ow_end=dict(head=1.6, ear=1.2),
        footprint=FOOTPRINTS["plantigrade"],
    ),
    # Oxyaena, Willwood Fm (~56-52 Ma), ~20 kg: an oxyaenid ("creodont").
    # Wolverine-like: long low body, short stout plantigrade limbs, long thick
    # tail, short broad head with a deep jaw, small round ears. Coat
    # speculative: dark brown with a pale buff side band, after the wolverine.
    "oxyaena": dict(
        ramps={
            "outline": ramp("1e1610"),
            "fur": ramp("3e2c20", "5c4232", "7c5c46", "9a7a60"),
            "pale": ramp("a68c66", "c8b08a", "e2d2b0"),
            "dark": ramp("221812", "36281e"),
            "skin": ramp("6e3a34"),
            "white": ramp("f2eada"),
        },
        front=0.9, back=0.94, icon=0.45,
        shiny={"fur": dict(deg=6, sat=0.9, val=1.45), "pale": dict(deg=0, sat=0.5, val=1.1)},
        body=dict(L=22.0, top_s=-7.5, top_h=-8.0, chest=11.5, waist=9.5, hip=10.5, sag=-0.6),
        leg=dict(h=6.0, fr=(3.0, 2.2, 1.8), hr=(3.2, 2.2, 1.8), digi=0.15, paw=(4.6, 1.5), thigh=0.95,
                 knee=2.0, hock=1.0),
        neck=dict(r0=4.8, r1=4.2, base=(0.0, 3.0)),
        head=dict(dx=-7.0, dy=-3.4, cr=5.6, ml=3.0, md=4.8, mdrop=0.6, mtilt=6.0, jd=2.6, cheek=0.7, taper=0.8),
        ear=dict(kind="round", h=2.8, w=3.4, lean=16.0, dx=1.2, dy=0.8),
        tail=dict(len=22.0, a0=24.0, bend=-3.0, r=(3.0, 2.8, 1.4), widest=0.25),
        eye=dict(dx=-2.6, dy=-0.9, r=1.3),
        marks=[whole("legs", "dark"), tail_tip(0.75),
               dict(on="torso", kind="ell", e=(1.0, -3.6, 13.0, 1.8, 2), ramp="pale"),
               head_ell(-4.0, -2.0, 3.0, 1.0, "pale", -10)],
        belly=(99.0, 0.0),
        teeth=dict(canine=1.8),
        footprint=FOOTPRINTS["plantigrade"],
    ),
    # Patriofelis ferox, Bridger Fm (~48-45 Ma), ~70 kg (estimates vary): a big
    # oxyaenid, the Bridger Basin's top predator. Heavy, short-legged,
    # plantigrade, an enormous broad head with a short face, long tail. Coat
    # speculative: tawny with darker limbs and faint dorsal bands. Keep the head
    # raised and the tail thin: low-slung and thick-tailed it read as a monitor lizard.
    "patriofelis": dict(
        ramps={
            "outline": ramp("1e1814"),
            "fur": ramp("5a3f26", "84603a", "aa8352", "cba878"),
            "pale": ramp("a89a82", "cabea6", "e6dcc8"),
            "dark": ramp("26201a", "3c3228"),
            "skin": ramp("6e3a34"),
            "white": ramp("f2ecde"),
            "eye": ramp("a88a3a"),
        },
        front=0.82, back=0.84, icon=0.41,
        shiny={"fur": dict(deg=0, sat=0.3, val=0.92), "dark": dict(deg=0, sat=0.6, val=1.1)},
        body=dict(L=20.0, top_s=-10.5, top_h=-9.5, chest=13.0, waist=10.5, hip=12.0, sag=0.2),
        leg=dict(h=8.5, fr=(3.9, 2.9, 2.3), hr=(3.9, 2.8, 2.2), digi=0.2, paw=(5.2, 1.8), thigh=1.0, knee=2.2,
                 hock=1.0),
        neck=dict(r0=5.8, r1=5.2, base=(0.0, 3.6)),
        head=dict(dx=-7.0, dy=-6.0, cr=7.0, cw=1.05, ml=2.4, md=5.0, mdrop=0.8, mtilt=4.0, jd=2.6, cheek=0.8,
                  taper=0.8, stop=0.8),
        ear=dict(kind="round", h=3.8, w=4.0, lean=10.0, dx=1.4, dy=0.4),
        tail=dict(len=26.0, a0=58.0, bends=[-4.0, -8.0, -16.0, -24.0, -24.0], r=(2.0, 1.8, 1.6), widest=0.2),
        eye=dict(dx=-3.2, dy=-1.4, r=1.7, iris="eye"),
        marks=[socks(5.0), tail_tip(0.82),
               dict(on="torso", kind="stripes", period=4.2, width=1.4, x=(-4.0, 14.0), lean=0.35, above=-6.5,
                    ramp="dark")],
        action=dict(tilt=8.0, gape=-26.0, tail=-8.0),
        teeth=dict(canine=2.4),
        footprint=FOOTPRINTS["plantigrade"],
        ow_end=dict(head=2.0, body=1.0, ear=1.2, hindfeet=False, face=(1.15, 0.9), muzzle=1.35, legs=1.1,
                    tail=[(0.4, 1.3), (1.2, 1.5), (1.65, 1.1), (1.7, 0.3)], tail_r=(0.2, 0.2, 0.2, 0.2)),
    ),
    # Hyaenodon horridus, Brule Fm (~33 Ma), ~40 kg: a hyaenodont ("creodont").
    # A huge, long, narrow skull with a long muzzle and shearing teeth, a deep
    # chest, digitigrade dog-like legs, moderately long tail. Coat speculative:
    # grey with a darker saddle and faint dark stripes on the flanks.
    "hyaenodon": dict(
        ramps={
            "outline": ramp("1c1a18"),
            "fur": ramp("4a4640", "6c665c", "8e877a", "afa898"),
            "pale": ramp("aaa292", "ccc6b8", "eae6dc"),
            "dark": ramp("24221e", "3a3630"),
            "skin": ramp("6e3a36"),
            "white": ramp("f4f0e6"),
            "eye": ramp("a8862e"),
        },
        front=0.86, back=0.9, icon=0.43,
        shiny={"fur": dict(deg=30, sat=2.2, val=1.05), "pale": dict(deg=25, sat=1.6, val=1.0)},
        body=dict(L=22.0, top_s=-9.5, top_h=-8.5, chest=13.0, waist=9.5, hip=10.5, sag=0.6),
        leg=dict(h=11.0, fr=(3.0, 2.0, 1.5), hr=(3.2, 1.9, 1.5), digi=0.9, paw=(3.6, 1.4), thigh=1.0),
        neck=dict(r0=5.0, r1=4.4, base=(0.0, 3.4)),
        head=dict(dx=-7.0, dy=-4.0, cr=5.8, ml=9.4, md=4.8, mdrop=0.8, mtilt=6.0, jd=2.6, cheek=0.5, taper=0.68,
                  stop=0.2),
        ear=dict(kind="point", h=3.6, w=4.0, lean=22.0, dx=1.2, dy=0.6, inner=False),
        tail=dict(len=19.0, a0=56.0, bend=-4.0, r=(2.6, 2.4, 1.2), widest=0.25),
        eye=dict(dx=-2.6, dy=-1.2, r=1.35, iris="eye"),
        marks=[tail_tip(0.8),
               dict(on="torso", kind="above", line=(0.0, -6.8, 0.04), x=(-12.0, 14.0), ramp="dark"),
               dict(on="torso", kind="stripes", period=3.6, width=1.2, x=(-6.0, 12.0), lean=0.3, above=-4.0,
                    ramp="dark")],
        action=dict(tilt=6.0, gape=-24.0, tail=-8.0),
        teeth=dict(canine=2.4),
    ),
    # Eoconodon, Denver Fm (~65.4 Ma), ~30 kg: a triisodontine "condylarth",
    # among the first big mammalian predators after the impact. Wolf-sized but
    # heavy: robust limbs, plantigrade feet with claws, long heavy tail, a big
    # head with blunt, crushing cheek teeth and stout canines. Coat speculative:
    # warm brown with dark limbs and a dark muzzle, in a post-impact fern forest.
    "eoconodon": dict(
        ramps={
            "outline": ramp("20160f"),
            "fur": ramp("4e3626", "744f36", "98704c", "b8916a"),
            "pale": ramp("a88c6c", "c9b08e", "e4d4b8"),
            "dark": ramp("261a12", "3e2c1e"),
            "skin": ramp("72403a"),
            "white": ramp("f2eada"),
            "eye": ramp("9c7a34"),
        },
        front=0.84, back=0.86, icon=0.42,
        shiny={"fur": dict(deg=0, sat=0.2, val=0.85), "pale": dict(deg=0, sat=0.3, val=0.95)},
        body=dict(L=19.0, top_s=-11.0, top_h=-9.5, chest=13.4, waist=10.8, hip=11.8, sag=0.4),
        leg=dict(h=10.0, fr=(3.3, 2.4, 1.9), hr=(3.5, 2.4, 1.9), digi=0.3, paw=(4.8, 1.6), thigh=1.0, knee=2.4,
                 hock=1.2),
        neck=dict(r0=6.0, r1=5.2, base=(0.0, 3.4)),
        head=dict(dx=-7.6, dy=-5.6, cr=6.6, ml=4.6, md=4.8, mdrop=0.6, mtilt=6.0, jd=2.8, cheek=0.6, taper=0.74,
                  stop=0.9),
        ear=dict(kind="round", h=4.2, w=3.8, lean=10.0, dx=1.4, dy=0.4),
        tail=dict(len=22.0, a0=56.0, bend=-7.0, r=(2.8, 2.6, 1.4), widest=0.2),
        eye=dict(dx=-2.6, dy=-1.2, r=1.35, iris="eye"),
        marks=[socks(5.5), tail_tip(0.84), head_ell(-8.4, 1.4, 3.2, 2.0, "dark", 6),
               dict(on="torso", kind="above", line=(0.0, -7.4, 0.02), x=(-12.0, 14.0), ramp="dark")],
        action=dict(tilt=8.0, gape=-24.0, tail=-8.0),
        teeth=dict(canine=2.4),
        footprint=FOOTPRINTS["plantigrade"],
    ),
}

# Part 4 of the roster (the 64 species that make 151): derived from the relatives above.
SPECS.update({
    # Palaeonictis wingi, PETM (~8 kg): a small, short-faced oxyaenid. Coat a guess: rusty with a masked face.
    "palaeonictis": derive(
        SPECS["patriofelis"],
        ramps={"fur": ramp("6a3018", "984a26", "c06c3a", "dc9a64"), "pale": ramp("b8a088", "dcc8b0", "f4e8d8"), "dark": ramp("2a1812", "482a1e")},
        shiny={"fur": dict(deg=-20, sat=0.4, val=0.8)}, front=0.94, back=0.98,
        body=dict(L=18.0, chest=11.0, waist=9.0, hip=10.2, top_s=-8.4, top_h=-8.4), leg=dict(h=7.0, fr=(3.0, 2.2, 1.7), hr=(3.2, 2.2, 1.7), paw=(4.0, 1.5)),
        head=dict(cr=6.2, ml=1.8, dy=-5.0), tail=dict(len=22.0, a0=20.0, bends=[-6.0, -8.0, -8.0, -6.0, -4.0], r=(2.2, 2.8, 1.8), widest=0.5),
        marks=[socks(4.0), rings((0.4, 0.5), (0.62, 0.72), (0.84, 1.0)), head_ell(-3.0, -1.0, 3.4, 2.0, "dark", -10)],
    ),
    # Dissacus praenuntius (~14 kg): a small mesonychian on hoof-like toes, big head, long tail. Coat a guess.
    "dissacus": derive(
        SPECS["hyaenodon"],
        ramps={"fur": ramp("5c4a30", "84704a", "ab9668", "cdbb90"), "pale": ramp("bcae8c", "ddd2b4", "f4eedc"), "dark": ramp("2a2218", "463a28")},
        shiny={"fur": dict(deg=-24, sat=1.1, val=0.8)}, front=0.893, back=0.931,
        body=dict(L=20.0, chest=11.0, waist=8.6, hip=9.6), leg=dict(h=10.0, fr=(2.6, 1.7, 1.3), hr=(2.9, 1.7, 1.3), paw=(2.6, 1.6)),
        head=dict(cr=5.4, ml=7.4, md=4.6), ear=dict(kind="round", h=3.0, w=3.2, inner=True), tail=dict(len=23.0, a0=40.0, r=(2.4, 1.8, 1.0)),
        marks=[socks(3.0), dict(on="torso", kind="spots", step=(4.4, 3.2), r=1.0, above=-1.0, x=(-9.0, 13.0), ramp="pale")],
    ),
    # Mesonyx obtusidens (~40 kg): wolf-like build, long low skull with a high crest, tiny hooves. Coat a guess.
    "mesonyx": derive(
        SPECS["hyaenodon"],
        ramps={"fur": ramp("2e2a2a", "484342", "68615e", "8e8680"), "pale": ramp("8a7f74", "b0a598", "d6ccc0"), "dark": ramp("161414", "2a2626"),
               "eye": ramp("d0a040")},
        shiny={"fur": dict(deg=0, sat=1.0, val=1.5)}, front=0.86, back=0.9,
        body=dict(L=22.0, top_s=-11.0, top_h=-9.0, chest=14.0, waist=10.0, hip=11.0, hump=(2.0, 2.0, 6.0, 3.4)),
        leg=dict(h=12.5, fr=(3.0, 2.0, 1.5), hr=(3.3, 1.9, 1.5), paw=(2.8, 2.0)),
        head=dict(cr=6.4, ml=9.8, md=5.4, cheek=0.7, stop=0.0), ear=dict(kind="round", h=3.2, w=3.4, lean=16.0), tail=dict(len=22.0, r=(2.2, 1.7, 1.0)),
        marks=[socks(5.0), dict(on="torso", kind="above", line=(0.0, -8.0, 0.05), x=(-14.0, 14.0), ramp="dark"),
               head_ell(-9.0, 2.6, 3.4, 1.6, "pale")],
    ),
    # Dinictis felina (~20 kg): lighter than Hoplophoneus, longer legs, shorter sabres, small flange. Coat a guess.
    "dinictis": derive(
        SPECS["hoplophoneus"],
        ramps={"fur": ramp("7e5a2a", "a87e3e", "cca45e", "e8cc90"), "pale": ramp("ccb48c", "eadab8", "fcf4e2"), "dark": ramp("38240e", "5a3e1c")},
        shiny={"fur": dict(deg=0, sat=0.3, val=0.95)}, front=0.865, back=0.902,
        body=dict(L=21.0, chest=11.4, waist=9.0, hip=10.2, top_s=-8.6, top_h=-8.6), leg=dict(h=10.5, fr=(2.7, 1.8, 1.4), hr=(3.1, 1.8, 1.4), digi=0.8),
        head=dict(cr=5.4, ml=2.8), tail=dict(len=26.0, a0=50.0), teeth=dict(sabre=(3.8, 0.3), flange=(0.2, 1.4)),
        marks=[tail_tip(0.84), dict(on="tail", kind="rings", bands=[(0.4, 0.47), (0.56, 0.63), (0.7, 0.77)], ramp="dark"),
               dict(on="torso", kind="spots", step=(3.6, 3.0), r=0.7, above=0.4, x=(-11.0, 14.0), ramp="dark"), socks(1.6)],
    ),
    # Barbourofelis (~100 kg): bear-like build, short legs, the longest sabres and chin flanges. Coat a guess.
    "barbourofel": derive(
        SPECS["hoplophoneus"],
        ramps={"fur": ramp("4a3c34", "6c5a4c", "927c68", "b8a28a"), "pale": ramp("b0a08a", "d4c6b0", "f0e6d6"), "dark": ramp("241a16", "3e302a")},
        shiny={"fur": dict(deg=14, sat=1.7, val=1.1)}, front=0.84, back=0.88,
        body=dict(L=22.0, top_s=-12.0, top_h=-10.0, chest=16.5, waist=13.0, hip=13.5, chest_w=1.05),
        leg=dict(h=8.0, fr=(4.6, 3.2, 2.4), hr=(4.0, 2.8, 2.2), digi=0.25, paw=(5.0, 2.0)), neck=dict(r0=7.0, r1=6.0),
        head=dict(cr=6.8, ml=3.2, md=6.0, dy=-5.0, cheek=0.7), tail=dict(len=8.0, a0=60.0, r=(2.4, 2.2, 1.6)),
        teeth=dict(sabre=(9.4, 0.3), flange=(0.2, 6.0)),
        marks=[dict(on="torso", kind="stripes", period=4.6, width=1.4, x=(-6.0, 14.0), lean=0.3, above=-3.0, ramp="dark"), socks(2.0)],
    ),
    # Smilodon fatalis (~220 kg): heavy forequarters, long neck, bobtail, long sabres without flanges.
    # Coat a guess: plain lion-tan with faint spotting.
    "smilodon": derive(
        SPECS["hoplophoneus"],
        ramps={"fur": ramp("70482a", "9c6c40", "c49460", "e2bc8c"), "pale": ramp("d0b494", "eedcc0", "fff6e8"), "dark": ramp("38200f", "5c3a20")},
        shiny={"fur": dict(deg=0, sat=0.25, val=1.1)}, front=0.84, back=0.88,
        body=dict(L=22.0, top_s=-14.0, top_h=-9.5, chest=17.0, waist=11.5, hip=12.5, chest_w=1.1, hump=(1.5, 2.5, 7.0, 4.0)),
        leg=dict(h=11.0, fr=(4.8, 3.2, 2.4), hr=(3.8, 2.4, 2.0), digi=0.6, paw=(5.0, 2.0)), neck=dict(r0=7.4, r1=5.8, base=(-0.5, 4.5)),
        head=dict(dx=-9.0, dy=-4.0, cr=6.6, ml=3.8, md=5.8), tail=dict(len=8.0, a0=50.0, bend=6.0, r=(2.4, 2.4, 1.8)),
        teeth=dict(sabre=(8.6, 0.32), flange=None),
        marks=[tail_tip(0.7), dict(on="torso", kind="spots", step=(4.6, 3.8), r=0.8, above=-4.0, x=(-6.0, 14.0), ramp="dark"),
               head_ell(-7.0, 2.6, 3.0, 1.8, "pale")],
    ),
    # Gulo gulo from life (~14 kg): dark brown, a pale band along each side meeting over the tail, bushy tail, pale brow.
    "gulo": derive(
        SPECS["arctodus"],
        ramps={"fur": ramp("2c1c14", "46301f", "684a32", "8c6a4a"), "pale": ramp("a8804e", "cca870", "ecd4a0"), "dark": ramp("160e0a", "281a12")},
        shiny={"fur": dict(deg=0, sat=0.5, val=1.6)}, front=1.02, back=1.06, icon=0.52,
        body=dict(L=20.0, top_s=-9.0, top_h=-11.0, chest=12.5, waist=11.5, hip=13.0, sag=-1.0, hump=None),
        leg=dict(h=6.0, fr=(3.4, 2.6, 2.2), hr=(3.8, 2.8, 2.2), paw=(5.2, 1.7)), neck=dict(r0=5.2, r1=4.6, base=(0.0, 3.4)),
        head=dict(dx=-6.6, dy=-1.2, cr=5.4, ml=3.0, md=4.2, mdrop=0.8, mtilt=8.0, jd=2.0), ear=dict(h=2.8, w=3.4),
        tail=dict(len=15.0, a0=34.0, bend=6.0, r=(2.8, 4.2, 2.6), widest=0.55), eye=dict(dx=-2.6, dy=-0.9, r=1.2),
        marks=[head_ell(0.0, -3.6, 3.4, 1.6, "pale", -10), dict(on="torso", kind="ell", e=(6.0, -2.0, 14.0, 2.2, -8), ramp="pale"),
               whole("legs", "dark"), tail_tip(0.4)], ow_end=dict(head=1.9, ear=1.0),
    ),
    # Ursus arctos horribilis from life (~180 kg): shoulder hump, dished face, small round ears, grizzled coat, long pale claws.
    "ursus": derive(
        SPECS["arctodus"],
        ramps={"fur": ramp("4c301c", "70492a", "9a6c42", "c89c68"), "pale": ramp("b88c58", "dcb880", "f6e0b4"), "dark": ramp("24160e", "3c2618"),
               "claw": ramp("e4dcc8")},
        shiny={"fur": dict(deg=6, sat=0.7, val=1.35), "pale": dict(deg=0, sat=0.6, val=1.05)}, front=1.02, back=1.06,
        body=dict(L=21.0, top_s=-13.0, top_h=-13.5, chest=17.5, waist=16.5, hip=17.0, hump=(1.5, 0.0, 7.0, 6.0)),
        leg=dict(h=9.0, fr=(4.6, 3.8, 3.2), hr=(5.0, 3.8, 3.2)),
        head=dict(dx=-8.4, dy=1.0, cr=6.8, ml=4.6, md=4.8, mdrop=1.4, stop=1.4, mtilt=10.0),
        marks=[dict(on="torso", kind="above", line=(0.0, -13.0, 0.0), x=(-20.0, 6.0), ramp="pale"), whole("legs", "dark"),
               head_ell(-7.0, 1.4, 3.0, 2.2, "pale")], action=dict(tilt=16.0, gape=-26.0),
    ),
})
