"""The field contracts and the STRICT level caps, against the maps, lineages and bosses."""

import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, "tools/strata"))

import balance  # noqa: E402
import maps  # noqa: E402

ERAS = ["ERA_PRESENT_DIG", "ERA_HELL_CREEK", "ERA_IMPACT_WINTER", "ERA_CORRAL_BLUFFS", "ERA_BIGHORN_PETM",
        "ERA_GREEN_RIVER", "ERA_WHITE_RIVER", "ERA_ASHFALL", "ERA_TRAP_CAVE", "ERA_EPILOGUE"]


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return f.read()


def contracts():
    text = read("src/data/strata_contracts.h")
    out = []
    for block in re.findall(r"^    \{\n(.*?)^    \},", text, re.S | re.M):
        out.append({k: re.search(r"\.%s = ([\w-]+)" % k, block).group(1) if re.search(r"\.%s = " % k, block) else None
                    for k in ("act", "kind", "target", "map", "goal")})
    return out


class ContractsTest(unittest.TestCase):
    def test_two_an_act(self):
        acts = [int(c["act"]) for c in contracts()]
        self.assertEqual(acts, sorted(acts))
        for act in range(1, 10):
            self.assertEqual(acts.count(act), 2, act)

    def test_maps_belong_to_the_act(self):
        by_const = {"MAP_" + re.sub(r"(?<!^)(?=[A-Z])", "_", m["name"]).upper(): m for m in maps.MAPS}
        for c in contracts():
            if c["map"] is None:
                continue
            m = by_const[c["map"]]
            self.assertEqual(m["era"], ERAS[int(c["act"])], c)
            if c["kind"] == "CONTRACT_WEB":
                self.assertTrue(m.get("web"), c)

    def test_descents_happen_at_the_next_load(self):
        text = read("src/data/lineages.h")
        table = re.findall(r"\{ SPECIES_\w+,\s+(ERA_\w+),\s+(sDescent_\w+) \}", text)
        for c in contracts():
            if c["kind"] != "CONTRACT_DESCENT":
                continue
            era = ERAS[int(c["act"]) + 1]
            bodies = [re.search(name + r"\[\] =\n\{(.*?)\n\};", text, re.S).group(1) for e, name in table if e == era]
            self.assertTrue(any(re.search(r"BRANCH\(%s," % c["target"], b) for b in bodies), c)


class LevelCapsTest(unittest.TestCase):
    def test_cap_is_never_under_a_boss(self):
        """STRICT stops EXP at the act's cap: every act's boss must be within reach."""
        body = re.search(r"sActLevelCaps\[\] =\n\{(.*?)\};", read("src/strata_challenge.c"), re.S).group(1)
        caps = [int(n) for n in re.findall(r"^\s+(\d+),", body, re.M)]
        bosses = balance.read_bosses()
        self.assertEqual(len(caps), 9)
        self.assertEqual(caps, sorted(caps))
        for act in range(1, 9):
            top = max(lv for _, fights in bosses[ERAS[act]] for _, lv in fights)
            self.assertGreaterEqual(caps[act], top, ERAS[act])
            self.assertLessEqual(caps[act], top + 1, ERAS[act])


if __name__ == "__main__":
    unittest.main()
