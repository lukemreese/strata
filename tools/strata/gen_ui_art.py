#!/usr/bin/env python3
"""Generate Strata's own look for the menu screens and the town store. Thin CLI over tools/strata/ui/.

Usage (from the repo root):
    python3 tools/strata/gen_ui_art.py              write every screen
    python3 tools/strata/gen_ui_art.py codex ...    only these
    python3 tools/strata/gen_ui_art.py --list

Reads the stock art kept in tools/strata/ui/stock/ and writes graphics/ (the store: the
General tileset, so run gen_tilesets.py after it). Then make.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ui import bag, codex, labels, screens, store, windows  # noqa: E402

SCREENS = {"bag": bag.build, "codex": codex.build, "labels": labels.build, "screens": screens.build, "store": store.build, "windows": windows.build}


def main(args):
    if "--list" in args:
        print("\n".join(SCREENS))
        return
    bad = [a for a in args if a not in SCREENS]
    if bad:
        sys.exit(f"gen_ui_art: unknown screen(s) {', '.join(bad)} (see --list)")
    written = []
    for name in args or SCREENS:
        SCREENS[name](written)
    print(f"gen_ui_art: wrote {len(written)} files")


if __name__ == "__main__":
    main(sys.argv[1:])
