#!/usr/bin/env python3
"""Draw Strata's people (the cast, the visiting researchers, townsfolk and the player) and
register them in the game. Thin CLI over tools/strata/people/.

Usage (from the repo root):
    python3 tools/strata/gen_people.py               write every graphic and C table
    python3 tools/strata/gen_people.py --contact DIR also write review sheets to DIR

Who wears what: tools/strata/people/cast.py. Deterministic; a file that would not change is
not rewritten. Run it before gen_maps.py (maps refer to OBJ_EVENT_GFX_STRATA_*), then make.
See docs/strata_art.md, "People".
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from people import build  # noqa: E402


def main(args):
    contact = None
    if "--contact" in args:
        i = args.index("--contact")
        if i + 1 >= len(args):
            sys.exit("gen_people: --contact needs a folder")
        contact = args[i + 1]
        del args[i:i + 2]
    if args:
        sys.exit(f"gen_people: unknown argument {args[0]}")
    build.build_overworld()
    build.build_trainers()
    build.build_player()
    print(f"gen_people: {len(build.CAST)} people, {len(build.people_palettes())} shared palettes")
    if contact:
        build.contact_sheets(contact)


if __name__ == "__main__":
    main(sys.argv[1:])
