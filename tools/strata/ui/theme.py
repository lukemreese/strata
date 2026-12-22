"""Shared colours and file helpers for Strata's screens (tools/strata/gen_ui_art.py).

The look: a field notebook. Parchment pages, sandstone ground with thin bedding lines, dark
umber frames, rust for buttons, sage for what is selected.

Screens that keep the stock layout are redrawn from the stock files kept in ui/stock/, so the
generator gives the same result however often it runs.
"""

import os

from sprites.core.image import write_pal as _write_pal
from sprites.core.paths import ROOT, read_pal
from sprites.items.grid import read_indexed

STOCK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stock")

PAPER = (255, 250, 236)
PARCHMENT = (236, 224, 198)
PARCHMENT_SHADE = (208, 190, 158)
STONE = (168, 148, 118)
SLATE = (106, 90, 80)
UMBER = (62, 50, 44)
BARK = (84, 54, 36)
INK = (30, 20, 16)
LEDGER = (242, 220, 160)
RUST = (184, 72, 44)
SAND = (204, 166, 114)
SAND_SHADE = (184, 144, 94)
MOSS = (66, 108, 58)
SAGE = (190, 208, 172)
SAGE_SHADE = (88, 124, 84)
OCHRE = (232, 200, 120)
OCHRE_SHADE = (200, 154, 80)
CLAY = (150, 96, 44)


def stock(rel):
    return os.path.join(STOCK, rel)


def out(rel):
    return os.path.join(ROOT, rel)


def read_stock(rel):
    """(rows of palette indices, colours) of a stock PNG."""
    return read_indexed(stock(rel))


def stock_pal(rel):
    return list(read_pal(stock(rel)))


def save_pal(rel, colors, written):
    _write_pal(out(rel), colors)
    written.append(rel)


def bedding(y):
    """The ground behind every page: sandstone with one thin bedding line per tile."""
    return y % 8 == 2
