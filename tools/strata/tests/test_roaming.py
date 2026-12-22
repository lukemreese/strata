"""Every wild land map has ground its animals can be met on: cover tiles, or a place in the
open-ground list (src/strata_groups.c)."""

import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [os.path.join(ROOT, "tools/strata"), os.path.join(ROOT, "tools/strata/playtest")]

import maps  # noqa: E402
import world  # noqa: E402

COVER = ("TALL_GRASS", "LONG_GRASS", "ASHGRASS", "DEEP_SAND", "CAVE", "INDOOR_ENCOUNTER", "FOOTPRINTS")


class RoamingTest(unittest.TestCase):
    def test_every_wild_map_has_ground_for_its_animals(self):
        with open(os.path.join(ROOT, "src/strata_groups.c")) as f:
            listed = set(re.findall(r"MAP_\w+", re.search(r"sOpenGroundMaps\[\] = \{(.*?)\}", f.read()).group(1)))
        bare = set()
        for m in maps.MAPS:
            if not (m.get("encounters") or {}).get("land_mons"):
                continue
            mi = world.MapInfo(m["name"])
            if sum(mi.behavior[t] in COVER for t in mi.reachable) < 20:
                bare.add(m["id"])
        self.assertEqual(bare, listed)


if __name__ == "__main__":
    unittest.main()
