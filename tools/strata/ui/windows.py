"""Text boxes: paper, warm ink and wooden frames for every window in the game.

Only colours change. The standard text colours (1-9: paper, ink, shadow, red, green, blue and their
light partners) keep their order, so {COLOR RED} text works as before. Frame 1 is the default
frame; frames 2-20 (OPTION) only get the paper, so a window's border matches its inside.
"""

from sprites.core.image import write_indexed_png
from . import theme as T

TEXT = {1: T.PAPER, 2: (82, 68, 58), 3: (222, 210, 188), 4: (196, 52, 32), 5: (240, 196, 160),
        6: T.MOSS, 7: T.SAGE, 8: (48, 88, 132), 9: (172, 198, 212)}
FRAME1 = {1: T.INK, 2: T.UMBER, 3: T.CLAY, 4: (112, 74, 42), 5: T.SAND_SHADE, 6: T.SAND, 7: T.PARCHMENT_SHADE,
          8: T.PARCHMENT, 15: T.UMBER}
BOX = {10: T.PAPER, 11: T.PARCHMENT_SHADE, 12: T.PAPER, 13: T.SAND, 14: T.CLAY, 15: T.UMBER}


def recolor(colors, changes):
    colors = list(colors)
    for i, c in changes.items():
        colors[i] = c
    return colors


def build(written):
    def png(name, changes):
        rows, colors = T.read_stock(f"text_window/{name}.png")
        colors = [T.PAPER if min(c) > 246 else c for c in colors]
        rel = f"graphics/text_window/{name}.png"
        write_indexed_png(T.out(rel), rows, recolor(colors, changes)[:16])
        written.append(rel)
    png("1", FRAME1)
    for i in range(2, 21):
        png(str(i), {})
    png("message_box", {**TEXT, **BOX})
    png("name_box", {**TEXT, **BOX})
    png("std", TEXT)
    for i in range(1, 5):
        T.save_pal(f"graphics/text_window/text_pal{i}.pal",
                   recolor(T.stock_pal(f"text_window/text_pal{i}.pal"),
                           {**TEXT, **({10: T.PAPER} if i < 3 else {}), **({15: T.UMBER} if i == 2 else {})}), written)
    # text_pal2's 15 fills the naming screen's top banner (GetTextWindowPalette(2)): umber, not stock blue
