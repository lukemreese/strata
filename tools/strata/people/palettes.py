"""Palettes for people. Object palettes are scarce (16 slots for the player, everyone in view,
their reflections, field effects and weather), so people share a few of them. Every palette has
the same ramps in the same order, darkest first:

    outline 1 | skin 3 | hair 2 | grey 3 (charcoal, light grey, white) | a 3 | b 3

A person's spec says which ramp each garment uses, so two people on one palette need not look
alike. Trainer pics use the person's overworld palette too.
"""

from sprites.core.color import Palette, ramp

SKIN = {
    "fair": ramp("b87858", "e8b088", "f8d8b0"),
    "rosy": ramp("b87060", "eca890", "fcd4bc"),
    "weathered": ramp("985838", "cc8c60", "e8b488"),
    "tan": ramp("8c5430", "c08450", "dcac78"),
    "brown": ramp("6c3c24", "a06840", "c48c5c"),
    "dark": ramp("48281c", "7c4c34", "a06c48"),
}
HAIR = {
    "brown": ramp("4c3020", "805434"),
    "straw": ramp("a06828", "dca850"),
    "ginger": ramp("8c401c", "c8703c"),
    "umber": ramp("402c24", "705040"),
    "black": ramp("28242c", "4c4450"),
    "auburn": ramp("5c2c20", "944c30"),
}
GREY = ramp("505460", "a4a8b0", "f0f0e8")
CLOTH = {
    "khaki": ramp("80683c", "b09860", "d8c48c"),
    "denim": ramp("304468", "4c6c98", "7c9cc0"),
    "red": ramp("802c30", "b84840", "dc7c64"),
    "teal": ramp("1c5c5c", "34908c", "6cc0b0"),
    "olive": ramp("44502c", "6c7c40", "9cac64"),
    "rust": ramp("9c4418", "d47028", "f0a050"),
    "canvas": ramp("5c4830", "8c704c", "b89c70"),
    "sand": ramp("947848", "c4a870", "e4d0a0"),
    "green": ramp("24482c", "407048", "6ca068"),
    "mustard": ramp("906018", "cc9830", "ecc868"),
    "plum": ramp("4c2c58", "7c4c88", "ac80b0"),
    "slate": ramp("38485c", "5c7088", "90a4b4"),
}


def palette(skin, hair, a, b):
    return Palette({"outline": ramp("281c20"), "skin": SKIN[skin], "hair": HAIR[hair], "grey": GREY,
                    "a": CLOTH[a], "b": CLOTH[b]})


# name -> (C name, palette). The last two belong to the player.
PALETTES = {
    "prairie": palette("fair", "brown", "khaki", "denim"),
    "barn": palette("rosy", "straw", "red", "denim"),
    "marsh": palette("rosy", "ginger", "olive", "teal"),
    "quarry": palette("weathered", "umber", "rust", "canvas"),
    "sage": palette("tan", "black", "sand", "green"),
    "dusk": palette("dark", "black", "teal", "mustard"),
    "berry": palette("brown", "black", "plum", "slate"),
    "player_m": palette("tan", "umber", "teal", "sand"),
    "player_f": palette("fair", "auburn", "red", "sand"),
}
