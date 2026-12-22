"""Species specs for the snake body plan (plans/snake.py lists the keys)."""

from ..core.color import ramp

SPECS = {
    # Boavus: small boa; warm brown with dark saddles, as in living rubber and rosy boas' larger kin (a guess).
    "boavus": dict(
        ramps={"outline": ramp("20140e"), "skin": ramp("5a3a24", "825636", "aa7a50", "d0a478"), "belly": ramp("b89a74", "e0c8a0"),
               "mark": ramp("2c1a12", "48291a"), "eye": ramp("d8a040"), "tongue": ramp("7a2838")},
        front=1.08, back=1.35, icon=0.5, shiny={"skin": dict(deg=60, sat=0.6, val=0.95)}, r=4.0, head=(9.5, 3.2), jaw=0.3, period=6.4, blotch=3.4,
    ),
    # Crotalus viridis from life: greenish tan, brown blotches, arrow head, rattle.
    "crotalus": dict(
        ramps={"outline": ramp("1e1c10"), "skin": ramp("5c5a36", "82804e", "a8a46e", "d0ca98"), "belly": ramp("b0a67e", "e2d8b0"),
               "mark": ramp("38301c", "60502e"), "eye": ramp("d8b048"), "tongue": ramp("2a1a20")},
        front=1.05, back=1.35, icon=0.5, shiny={"skin": dict(deg=-28, sat=1.1, val=1.0)}, r=3.7, head=(9.0, 3.4), jaw=1.6, rattle=True,
        period=5.0, blotch=2.8,
    ),
}
