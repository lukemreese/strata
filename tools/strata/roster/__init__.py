"""Strata species roster: the single source of truth for every Strata species.

Run tools/strata/gen_species.py after editing to regenerate the C data.

Every species is a real, fossil-documented (or living) animal. Fields:
  name      In-game name, max 12 chars. Genus where it fits, else the informal
            anglicized form (Tyrannosaurus -> Tyrannosaur), else the genus cut
            at a morpheme boundary. `genus` always holds the full name.
  genus     Full scientific name shown in the Codex.
  site      Fossil occurrence used for the game (formation / locality).
  age       Approximate age of that occurrence.
  mass      Body mass in kg. Drives the base stat total (see gen_species.py).
  length    Body length in m (stored as the dex "height").
  mass_est  True when no published estimate exists and the mass is our own
            estimate from size comparisons. Shown as such in the Codex.
  focal     True for the starter lineages (every species a starter can descend
            into). Adds a flat +40 to the base stat total: a game concession so
            the lineage the player carries stays usable (gen_species.py).
  weights   Relative stat split {hp, atk, def, spa, spd, spe}, from anatomy:
            atk = bite/weapon, def = armour/shell, spe = locomotion,
            spa = senses/brain, spd = hardiness, hp = bulk.
  first_era Required. The first era (ERA_* name without the prefix, e.g.
            "WHITE_RIVER") in which the species exists in the game: as a wild
            species, or as the descendant a lineage turns into at that era's load.
            test/strata_region.c fails if a map of an earlier era has it wild, and
            test/lineage.c fails if a descent produces it before this era.
  last_era  Optional. The last era in which it may appear WILD, for stand-ins
            whose lineage lives on (in stasis) past the genus' real range, e.g.
            Gallinuloides (~52 Ma) carried to the Ice Age. Default: no limit
            beyond its extinction (src/data/lineages.h).
  diet      "HERBIVORE" (default), "OMNIVORE" or "CARNIVORE" (vertebrate prey,
            fish or insects make up most of the diet). Only animal eaters gain
            MEAT pressure from knockouts. Generated into src/data/strata_diets.h.
  types     Ecological types; see docs/strata_design.md §7.6.
  borrow    Stock Pokémon whose sprites/cry are used as placeholders.
  notes     Caveats for the Codex: stand-ins, debated placements.

=============================================================================
ORDER RULE: NEW SPECIES ARE ALWAYS APPENDED AT THE END OF THE GLOBAL LIST.
=============================================================================
A species' position in SPECIES is its species ID and its National Dex number (the
index of its seen/caught save flags; the player never sees it), and every generated
splice (species.h, pokedex.h, cries) follows it. The number the player sees is the
Codex number, derived by gen_species.py: first_era, then position in this list. The
list is
the concatenation of the modules in PARTS, in that order. The existing modules
hold the species that already exist, grouped by act, but their order is frozen:
do not insert, remove or reorder species in them (editing a species' fields in
place is fine). A new species belongs in PART4 (roster/part4.py, appended at the
end), even when it belongs to an early act; its `site`/`age`/`first_era` fields
say where it lives, not its position in the file. If several agents add species
in parallel, give each their own file (part4.py, part5.py, ...) and append it to
PARTS below, so they never touch the same file; land them in a fixed order.

Modules:
  starters.py           the dog, bird and snapping-turtle starter lines
  act1_2_hell_creek.py  Hell Creek (Act 1) and impact-winter survivors (Act 2)
  act3_corral_bluffs.py ... act8_ice_age.py, epilogue.py   Cenozoic acts, present day
  part3.py, part4.py    new species, append-only (add to part4.py)
"""

from . import (
    starters, act1_2_hell_creek, act3_corral_bluffs, act4_bighorn, act5_green_river,
    act6_white_river, act7_ashfall, act8_ice_age, epilogue, part3, part4,
)

# Do not reorder. Append new parts at the END.
PARTS = [
    starters, act1_2_hell_creek, act3_corral_bluffs, act4_bighorn, act5_green_river,
    act6_white_river, act7_ashfall, act8_ice_age, epilogue,
    part3,
    part4,
]

SPECIES = [sp for part in PARTS for sp in part.SPECIES]
