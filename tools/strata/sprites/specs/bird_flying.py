"""Species specs for the bird_flying body plan (plans/bird_flying.py, built on the
shared bird template in plans/bird_ground.py). See specs/fish.py for the common keys."""

from ..core.color import ramp
from ..core.derive import derive

SPECS = {
    # Avisaurus archibaldi, Hell Creek Fm (~66 Ma): an enantiornithine ("opposite
    # bird") known only from its tarsometatarsus; avisaurids were among the largest
    # enantiornithines (mass estimated ~1 kg). The rest follows better-known
    # enantiornithines: a toothed snout, clawed fingers on the wing, a pygostyle
    # with a short feather fan, strong grasping (perching) feet. Plumage is a
    # reconstruction: melanosome studies of enantiornithines found dark and grey
    # tones, so dark grey-brown above with a buff breast; the pale wing bar is a
    # guess. Shown perched on a branch (tree-dwellers vanished with the forests at
    # the K-Pg). Frame 2: wings raised with a gape. Shiny: a paler grey population.
    "avisaurus": dict(
        ramps={
            "outline": ramp("1e1a18"),
            "body": ramp("3a3430", "5a524a", "7e746a", "a29888"),
            "belly": ramp("a8946e", "ccb890", "e8dcbc"),
            "wing": ramp("2c2622", "4a423a", "6c6256"),
            "beak": ramp("2a2624", "565048"),
            "wood": ramp("5e4a36", "86704e"),
        },
        front=1.0, back=1.0, icon=0.44,
        shiny={"body": dict(deg=0, sat=0.4, val=1.3), "wing": dict(deg=0, sat=0.4, val=1.45)},
        leg_ramp="beak",
        body=[(3.0, 1.0, 10.0, 7.0, 35), (-2.0, -2.0, 7.0, 6.5, 0)],
        regions=[dict(ramp="belly", below=(-1.0, -0.6), on="body"),
                 dict(ramp="belly", ellipse=(-9.0, -9.5, 3.4, 2.6), on="head")],
        neck=dict(pts=[(-3.0, -6.0), (-6.0, -11.0)], radii=[4.6, 3.6]),
        head=[(-7.5, -13.5, 4.6, 4.0, 0)],
        beak=dict(upper=dict(pts=[(-11.0, -14.0), (-15.0, -13.4), (-17.8, -12.7)], radii=[1.6, 1.0, 0.5]),
                  lower=dict(pts=[(-11.0, -12.3), (-16.8, -12.1)], radii=[1.1, 0.5]),
                  hinge=(-11.0, -12.6)),
        eye=((-8.0, -14.6), 1.5, 0.9), eye_hi=("belly", 2), eye_ring=("body", 3),
        spread=dict(root=(0.0, -4.0), far=(3.0, -3.5),
                    poly=[(-1.0, -5.0), (6.0, -14.0), (12.0, -17.0), (22.0, -18.5), (20.0, -15.5), (21.5, -13.5),
                          (18.0, -12.0), (19.0, -9.5), (15.0, -8.5), (15.5, -6.0), (11.0, -5.0), (10.0, -1.0),
                          (5.0, 1.0)],
                    coverts=(5.0, -7.5, 6.0, 4.0, -28),
                    claw=dict(pts=[(6.0, -14.0), (4.4, -15.8), (3.4, -15.4)], radii=[0.7, 0.5, 0.35])),
        feather_lines=[[(8.0, -12.0), (18.0, -14.5)], [(8.0, -9.5), (16.5, -10.5)], [(7.0, -6.5), (13.0, -6.5)]],
        tail=[[(8.0, 5.0), (17.0, 14.0), (13.5, 17.5), (6.0, 9.0)]],
        tail_root=(7.0, 6.0),
        legs=[
            dict(near=False, swing=-1, hip=(5.0, 6.0), ankle=(8.0, 10.5), foot=(6.0, 14.5),
                 toes=[(2.5, 15.5), (3.2, 17.0)], hallux=(9.0, 16.0), tibia_r=(3.0, 1.4), tarsus_r=(0.9, 0.8),
                 toe_r=0.6, tibia_ramp="body"),
            dict(near=True, swing=1, hip=(2.0, 6.0), ankle=(5.0, 10.5), foot=(3.0, 14.5),
                 toes=[(-0.5, 15.5), (0.2, 17.0)], hallux=(6.0, 16.0), tibia_r=(3.2, 1.5), tarsus_r=(0.95, 0.85),
                 toe_r=0.65, tibia_ramp="body"),
        ],
        perch=dict(pts=[(-16.0, 16.4), (4.0, 15.9), (24.0, 16.8)], radii=[1.8, 2.0, 1.6], ramp="wood"),
        wing_lift=30, gape=22, neck_pivot=(-3.0, -6.0),
        scallops=dict(ramps=("body",), rows=3, period=4, shift=2),
        marks=[
            dict(pts=[(-13.0, -12.9)], color=("belly", 2), on="head", phase=1),   # teeth, seen when it gapes
            dict(pts=[(-15.0, -12.6)], color=("belly", 2), on="head", phase=1),
            dict(pts=[(1.5, -8.0), (6.0, -11.2), (9.5, -12.0)], color=("belly", 1), on="wing"),  # pale wing bar
            dict(pts=[(-12.0, -15.6), (-9.0, -17.0), (-5.0, -16.4)], color=("body", 3), on="head"),  # pale brow
            dict(pts=[(-15.4, -13.9)], color="outline", on="head"),      # nostril
        ],
        ow=dict(tracks="TRACKS_NONE", length=22),
    ),
}

# Part 4 of the roster (the 64 species that make 151): derived from the relatives above.
_CLIFF = {"wood": ramp("7e6248", "a88a66")}
SPECS.update({
    # Limnofregata: a small frigatebird; long wings, forked tail, long hooked bill. Colour a guess after frigatebirds and gulls.
    "limnofregata": derive(
        SPECS["avisaurus"],
        ramps={"body": ramp("22262e", "3a404c", "58606e", "808a98"), "belly": ramp("b4b8bc", "dce0e2", "fafcfc"), "wing": ramp("181a20", "2c3038", "464c58"),
               "beak": ramp("6a6460", "a8a098"), **_CLIFF},
        shiny={"body": dict(deg=0, sat=0.3, val=1.9), "wing": dict(deg=0, sat=0.3, val=1.8)}, front=0.94, back=0.94,
        beak=dict(upper=dict(pts=[(-11.0, -14.0), (-17.0, -13.4), (-21.0, -12.8), (-21.6, -10.8)], radii=[1.6, 1.0, 0.9, 0.4]),
                  lower=dict(pts=[(-11.0, -12.2), (-19.4, -11.8)], radii=[1.1, 0.5]), hinge=(-11.0, -12.6)),
        spread=dict(root=(0.0, -4.0), far=(3.0, -3.5), poly=[(-1.0, -5.0), (3.0, -15.0), (9.0, -21.0), (20.0, -27.0), (30.0, -29.0), (24.0, -23.0), (19.0, -17.0),
                                                              (15.0, -11.0), (11.0, -5.0), (5.0, 1.0)], coverts=(5.0, -9.0, 5.0, 3.6, -48), claw=None),
        feather_lines=[[(10.0, -18.0), (24.0, -26.0)], [(9.0, -12.0), (18.0, -19.0)]],
        tail=[[(8.0, 4.0), (22.0, 13.0), (15.0, 12.0), (16.0, 19.0), (6.0, 9.0)]], marks=[dict(pts=[(-15.0, -13.9)], color="outline", on="head")],
    ),
    # Aquila chrysaetos from life: dark brown, golden nape, yellow cere and feet, hooked bill, broad fingered wings.
    "aquila": derive(
        SPECS["avisaurus"],
        ramps={"body": ramp("2e1c10", "4c301c", "704a2c", "9c7046"), "belly": ramp("a8702a", "d49a44", "f2c878"), "wing": ramp("22150c", "3a2516", "5a3c24"),
               "beak": ramp("2a2828", "e8b838"), **_CLIFF},
        shiny={"body": dict(deg=0, sat=0.5, val=1.5), "wing": dict(deg=0, sat=0.4, val=1.6)}, front=0.92, back=0.92,
        body=[(3.0, 1.0, 11.0, 8.4, 40), (-2.0, -2.0, 8.0, 7.6, 0)], head=[(-7.5, -13.5, 5.0, 4.4, 0)],
        beak=dict(upper=dict(pts=[(-11.0, -14.2), (-14.4, -14.0), (-16.4, -12.4), (-16.2, -10.2)], radii=[2.2, 1.8, 1.2, 0.4]),
                  lower=dict(pts=[(-11.0, -11.8), (-14.0, -11.4)], radii=[1.1, 0.5]), hinge=(-11.0, -12.4)),
        regions=[dict(ramp="belly", ellipse=(-3.4, -12.4, 3.6, 4.6), on="head")], eye_hi=("belly", 2), eye_ring=("body", 3),
        spread=dict(root=(0.0, -4.0), far=(3.0, -3.5), poly=[(-1.0, -5.0), (3.0, -15.0), (8.0, -21.0), (18.0, -27.0), (19.0, -23.4), (24.0, -24.0), (22.4, -19.6), (27.0, -18.4),
                                                              (23.0, -14.6), (26.0, -11.6), (20.0, -9.0), (12.0, -2.0), (5.0, 1.0)], coverts=(6.0, -9.0, 7.0, 4.8, -44), claw=None),
        feather_lines=[[(8.0, -17.0), (17.0, -24.0)], [(9.0, -13.0), (21.0, -20.0)], [(9.0, -9.0), (21.0, -14.0)]],
        legs=[dict(near=False, swing=-1, hip=(5.0, 6.0), ankle=(7.0, 11.0), foot=(5.0, 14.5), toes=[(1.0, 15.5), (2.0, 17.0)], hallux=(8.4, 16.0), tibia_r=(4.2, 2.4), tarsus_r=(1.3, 1.1), toe_r=0.9, tibia_ramp="body"),
              dict(near=True, swing=1, hip=(2.0, 6.0), ankle=(4.0, 11.0), foot=(2.0, 14.5), toes=[(-2.0, 15.5), (-1.0, 17.0)], hallux=(5.4, 16.0), tibia_r=(4.6, 2.6), tarsus_r=(1.4, 1.2), toe_r=0.95, tibia_ramp="body")],
        leg_ramp="belly", marks=[dict(pts=[(-11.4, -14.8), (-11.8, -13.4)], color=("belly", 1), on="head")],
    ),
})
