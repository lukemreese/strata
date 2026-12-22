"""Species specs for the sprawler body plan (plans/sprawler.py lists the keys). Colours of the
extinct species are guesses in the range of living monitors, small lizards and sirens; the
horned lizard and the tiger salamander are coloured from life."""

from ..core.color import ramp

_EYE = {"eye": ramp("d8a83a"), "mouth": ramp("b06058")}

SPECS = {
    # Heavy-headed and robust, a monitor or gila-monster relative (Balsai 2001); dull olive with dark bands.
    "palaeosaniwa": dict(
        ramps={"outline": ramp("1c1a12"), "skin": ramp("3c3c26", "5c5c38", "82804e", "aaa66c"),
               "belly": ramp("a49a6c", "cec494"), "mark": ramp("26261a", "3a3a26"), **_EYE},
        front=1.0, back=1.3, icon=0.48, shiny={"skin": dict(deg=-22, sat=1.1, val=1.02)},
        L=11.0, r=5.8, neck=(5.0, 4.4), head=(12.5, 4.4, 4.4), snout=0.45, lift=3.5, tail=(20.0, 4.2, 0.8), legs=1.25, stance=3.0,
        bands=[(-8, -6), (-3, -1), (2, 4), (7, 9), (13, 15)],
    ),
    # Slim insect-eater; green with a pale stripe, like many small sun-loving lizards.
    "obamadon": dict(
        ramps={"outline": ramp("16200f"), "skin": ramp("2e5228", "467a38", "6aa24c", "98c86c"),
               "belly": ramp("b8bc84", "e2e2b4"), "mark": ramp("24341c", "d8dc9a"), **_EYE},
        front=1.05, back=1.4, icon=0.5, shiny={"skin": dict(deg=70, sat=0.9, val=1.0)},
        L=9.0, r=3.8, neck=(3.6, 3.0), head=(9.0, 3.2, 3.0), snout=0.6, lift=3.5, tail=(25.0, 2.8, 0.5), tail_up=3.0, legs=0.85,
        stance=2.8, eye=1.4, stripe=-1.6,
    ),
    # Saniwa ensidens: long-necked monitor; the two eye spots on the crown are the pineal and parapineal eyes.
    "saniwa": dict(
        ramps={"outline": ramp("1e1a10"), "skin": ramp("4a4022", "6e6032", "988650", "c2ae76"),
               "belly": ramp("b4a676", "ded2a4"), "mark": ramp("2c2616", "e2cf86"), **_EYE},
        front=1.0, back=1.3, icon=0.48, shiny={"skin": dict(deg=50, sat=0.7, val=0.92)},
        L=10.0, r=4.6, neck=(7.5, 3.4), head=(11.0, 3.5, 3.4), snout=0.7, lift=6.0, tail=(22.0, 3.4, 0.6), legs=1.05, stance=3.0,
        eye3=True, spots=[(-7, -2.6, 0.9), (-3, -0.8, 0.9), (1, -2.8, 0.9), (5, -1.0, 0.9), (9, -2.4, 0.9), (14, 0.4, 0.8)],
    ),
    # Phrynosoma hernandesi: flat, round, short-tailed, with a crown of short horns and a flank fringe.
    "phrynosoma": dict(
        ramps={"outline": ramp("2a1c12"), "skin": ramp("6a4e36", "927050", "b8946e", "dabb94"),
               "belly": ramp("d0bc9c", "f0e4cc"), "mark": ramp("3e2a1c", "5c4028"), **_EYE},
        front=1.35, back=1.5, icon=0.62, shiny={"skin": dict(deg=-14, sat=1.3, val=0.96)},
        L=8.0, r=6.4, wide=1.35, neck=(1.6, 4.6), head=(7.6, 4.6, 4.6), snout=0.1, lift=0.6, tail=(9.0, 3.4, 0.7), tail_up=0.0,
        legs=1.0, stance=0.8, crown=3, fringe=True, eye=1.4, gape=0.6,
        spots=[(-5, -3.4, 1.5), (0, -3.8, 1.7), (5, -3.2, 1.5), (-3, 0.0, 1.0), (3, 0.0, 1.0)],
    ),
    # Habrosaurus: a siren 1.6 m long. Eel body, small front legs, no hind legs, feathery gills.
    "habrosaurus": dict(
        coat=None,
        ramps={"outline": ramp("141a18"), "skin": ramp("2c3a34", "465a4e", "667e6c", "8ea690"),
               "belly": ramp("8a9478", "b8c09c"), "mark": ramp("1e2824", "a8b070"), "gill": ramp("7a2c34", "c05a58"),
               "eye": ramp("d8c878"), "mouth": ramp("b06a68")},
        front=1.0, back=1.35, icon=0.48, shiny={"skin": dict(deg=150, sat=0.7, val=1.1)},
        L=14.0, r=5.0, neck=(4.0, 4.4), head=(9.5, 4.0, 4.4), snout=0.1, lift=1.0, tail=(20.0, 4.6, 0.8), tail_up=2.0, fin=2.4,
        legs=0.7, hind=False, stance=0.6, gills=True, eye=0.9,
        spots=[(-10, -2, 0.6), (-5, -3, 0.6), (0, -1, 0.6), (5, -3, 0.6), (10, -1.6, 0.6), (16, -0.6, 0.6)],
    ),
    # Ambystoma mavortium: black with bold yellow bars; broad head, small eyes.
    "ambystoma": dict(
        coat=None,
        ramps={"outline": ramp("12120e"), "skin": ramp("1e2018", "2e3024", "444634", "626450"),
               "belly": ramp("6a6a4c", "8e8c62"), "mark": ramp("c49a28", "ecca4a"), "eye": ramp("e8d890"), "mouth": ramp("c07a70")},
        front=1.05, back=1.4, icon=0.5, shiny={"mark": dict(deg=-30, sat=1.0, val=1.0)},
        L=10.5, r=5.2, neck=(2.6, 4.4), head=(9.6, 4.4, 5.0), snout=0.0, lift=1.2, tail=(20.0, 4.2, 0.9), tail_up=0.6, legs=1.05,
        stance=1.4, eye=1.2, gape=0.8, bands=[(-9, -7), (-5, -2.6), (0, 2), (4, 6.4), (9, 11), (14, 16), (19, 21)],
    ),
}
