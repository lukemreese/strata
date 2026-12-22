"""Species specs for the frog body plan (plans/frog.py lists the keys)."""

from ..core.color import ramp

SPECS = {
    # Squat, with pebbled skin like the pebbled bone of its skull; mud brown is a guess.
    "scotiophryne": dict(
        ramps={"outline": ramp("1c1a12"), "skin": ramp("4a4028", "6c5e3a", "94824e", "bca874"), "belly": ramp("a89a72", "ccc09a", "ece4c6"),
               "mark": ramp("30281a", "524630"), "eye": ramp("c8823a")},
        front=1.15, back=1.5, icon=0.52, shiny={"skin": dict(deg=24, sat=1.2, val=0.95)}, fat=1.08,
        warts=[(-4, -9), (0, -7), (4, -6), (8, -3), (12, 0), (-1, -3), (3, -2), (7, 1), (-7, -7), (10, -6), (15, 3), (5, -9)],
        spots=[(2, -5.5, 1.2), (9, -1.5, 1.2)],
    ),
    # Lithobates pipiens from life: green, dark spots with pale rims, a pale ridge down each side.
    "lithobates": dict(
        ramps={"outline": ramp("121c10"), "skin": ramp("2e5a2a", "46803a", "6ca84c", "a4d078"), "belly": ramp("b4bc90", "dce0bc", "f8f8e8"),
               "mark": ramp("2a3018", "4a5228"), "eye": ramp("e0b440")},
        front=1.15, back=1.5, icon=0.52, shiny={"skin": dict(deg=-45, sat=0.8, val=0.92)}, fat=0.92, fold=True,
        spots=[(-2, -9.4, 1.2), (4, -7.4, 1.2), (10, -3.4, 1.2), (0, -3.4, 1.4), (6, -1.0, 1.4), (6, 5.0, 1.2), (11, 4.4, 1.2), (12, 9.0, 0.8)],
    ),
}
