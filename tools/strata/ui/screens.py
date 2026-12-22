"""TEAM, the summary, OPTION, the main menu, the welcome speech, storage and the battle text box in the
notebook palette. Only colours change: backgrounds are named here, the rest is muted towards sand
so that health, type and selection colours keep their meaning."""

import colorsys

from sprites.core.image import write_indexed_png
from . import theme as T


def luma(c):
    return (0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]) / 255


def mix(a, b, k):
    return tuple(round(x + (y - x) * k) for x, y in zip(a, b))


def mute(c, sat=0.62, warm=0.12):
    h, s, v = colorsys.rgb_to_hsv(*(x / 255 for x in c))
    return mix(tuple(round(x * 255) for x in colorsys.hsv_to_rgb(h, s * sat, v)), T.SAND, warm)


def saturated(c):
    return max(c) - min(c) > 38


def along(c, ramp):
    """The colour on a dark-to-light ramp with c's lightness."""
    pos = min(0.999, max(0.0, (luma(c) - 0.12) / 0.8)) * (len(ramp) - 1)
    return mix(ramp[int(pos)], ramp[int(pos) + 1], pos % 1)


MOSS = [(38, 62, 40), T.MOSS, (126, 152, 108), T.SAGE, (226, 234, 212)]
WOOD = [T.UMBER, T.CLAY, T.SAND, T.OCHRE, T.PARCHMENT]
DEEP = [(30, 48, 62), (58, 88, 108), (110, 144, 160), (176, 202, 208), (224, 236, 236)]
BARK = [T.INK, T.UMBER, T.BARK, T.CLAY, T.SAND]


def summary_palettes(colors):
    """tiles.png, 8 palettes: the info page in moss, skills in wood, moves in slate blue, the bars umber."""
    out = list(colors)
    for n, ramp in {0: MOSS, 1: MOSS, 2: WOOD, 3: DEEP, 4: BARK, 5: BARK}.items():
        for i in range(n * 16 + 1, n * 16 + 16):
            if saturated(colors[i]):
                out[i] = along(colors[i], ramp)
            elif n == 4 and colors[i][0] > colors[i][1] + 12:    # the pale strip beside the page dots
                out[i] = T.PARCHMENT if luma(colors[i]) > 0.85 else T.PARCHMENT_SHADE
    for i in range(96, 128):
        if saturated(colors[i]) and i % 16 not in (5, 6, 13, 14):
            out[i] = mute(colors[i])
    return out


def party_palettes(colors):
    out = list(colors)
    for n in (1, 2):                               # the ground behind the team
        for i, c in {3: T.SAND_SHADE, 4: (222, 190, 142), 5: T.SAND, 11: T.OCHRE, 12: T.CLAY}.items():
            if n == 1 or i in (3, 4, 5):
                out[n * 16 + i] = c
        out[n * 16 + 15] = T.RUST if n == 2 else T.CLAY
        out[n * 16 + 2] = T.MOSS
    for n in range(3, 11):                         # the animals' labels
        for i in range(4, 13):
            if saturated(colors[n * 16 + i]) and colors[n * 16 + i] != (255, 0, 255):
                out[n * 16 + i] = mute(colors[n * 16 + i], 0.55, 0.18)
    return out


def build(written):
    for rel, change in (("summary_screen/tiles.png", summary_palettes), ("party_menu/bg.png", party_palettes)):
        rows, colors = T.read_stock(rel) if rel.startswith("party") else T.read_indexed(T.out("graphics/" + rel))
        stock = T.read_stock(rel)[1]
        write_indexed_png(T.out("graphics/" + rel), rows, change(list(stock)), 8)
        written.append("graphics/" + rel)

    def pal(rel, change):
        T.save_pal("graphics/" + rel, change(T.stock_pal(rel)), written)

    def swap(changes):
        return lambda colors: [changes.get(i, c) for i, c in enumerate(colors)]
    box0 = {3: T.CLAY, 4: T.SAND, 6: (52, 40, 34), 8: T.UMBER, 9: T.UMBER, 11: T.BARK, 12: T.SAND, 13: T.CLAY, 14: T.BARK,
            15: (104, 82, 66)}
    box1 = {1: T.BARK, 2: T.CLAY, 3: T.SAND, 5: T.PAPER, 10: T.SAND, 11: T.UMBER}
    pal("battle_interface/textbox_0.pal", swap(box0))
    pal("battle_interface/textbox_1.pal", swap(box1))
    rows, colors = T.read_stock("battle_interface/textbox.png")
    write_indexed_png(T.out("graphics/battle_interface/textbox.png"), rows, swap(box0)(colors)[:16])
    written.append("graphics/battle_interface/textbox.png")
    pal("interface/main_menu_bg.pal", swap({0: T.SAND}))
    sky = [(26, 22, 44), (48, 34, 62), (84, 52, 72), (150, 84, 72), (214, 138, 88)]       # dusk, as on the title
    for name in ("bg0", "bg1"):
        pal(f"birch_speech/{name}.pal", lambda colors: [along(c, WOOD if i < 9 else sky) if saturated(c) else c
                                                        for i, c in enumerate(colors)])
    for name in ("buttons", "menu", "page_swap_lower", "page_swap_others", "page_swap_upper"):
        pal(f"naming_screen/{name}.pal", lambda colors: [along(c, WOOD) if i > 5 and saturated(c) and c != (0, 0, 255) else c
                                                         for i, c in enumerate(colors)])
    pal("naming_screen/keyboard.pal", swap({13: T.SAND, 14: T.PARCHMENT_SHADE, 15: T.SAGE}))
    pal("birch_speech/bg2.pal", lambda colors: [along(c, WOOD) if saturated(c) else c for c in colors])
    for name in ("party_menu", "display_menu", "scrolling_bg", "interface"):
        pal(f"pokemon_storage/{name}.pal", lambda colors: [mute(c) if saturated(c) else c for c in colors])
