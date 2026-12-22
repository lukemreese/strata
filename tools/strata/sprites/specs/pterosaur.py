"""Species specs for the pterosaur body plan (plans/pterosaur.py lists the keys)."""

from ..core.color import ramp

SPECS = {
    # Infernodrakon: only a long neck vertebra is known. Body, head and habits follow other azhdarchids.
    # Pycnofibre fuzz is known in pterosaurs; white with dark wings and a red crest is a guess (stork-like).
    "infernodrako": dict(
        coat="fur",
        ramps={"outline": ramp("1e1c1e"), "fuzz": ramp("77736c", "a39e94", "cbc6ba", "ece8dc"), "belly": ramp("c4beb0", "f4f0e6"),
               "wing": ramp("2c2a30", "48464e", "6c6972"), "beak": ramp("8a6a3a", "c09a54", "e4c888"), "crest": ramp("b04030"),
               "eye": ramp("e8c040")},
        front=0.94, back=1.3, icon=0.46, shiny={"fuzz": dict(deg=10, sat=2.0, val=0.7), "crest": dict(deg=180, sat=0.8, val=1.0)},
        ow=dict(size=64),
    ),
}
