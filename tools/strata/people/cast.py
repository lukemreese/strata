"""Who Strata's people are and what they wear. One entry per person: the overworld sheet and the
trainer pic are both drawn from it. Roles map to the palette's ramps (palettes.py).

Vary age, build, skin, hair and clothes the way a real field crew and a small county seat do;
dress people for their job, never as a joke or a type.
"""

from .palettes import PALETTES

DEFAULTS = dict(hair_style="short", hair="hair", hat=None, hat_ramp="a", band="grey", beard=None, eyewear=None,
                top="shirt", shirt="a", outer="b", legs="b", boots="hair", bottom="trousers", sleeves="long",
                build="average", height="average", pack=None, belt=False, gloves=False, extras=(),
                pal="prairie", trainer=False, pose="relaxed", prop=None, who="")


class Person:
    def __init__(self, key, **spec):
        unknown = set(spec) - set(DEFAULTS)
        if unknown:
            raise SystemExit(f"gen_people: {key}: unknown fields {sorted(unknown)}")
        self.key = key
        for k, v in {**DEFAULTS, **spec}.items():
            setattr(self, k, v)
        self.palette = PALETTES[self.pal]

    def ramp(self, role):
        return {"outline": "outline", "skin": "skin", "grey": "grey", "hair": self.hair, "hat": self.hat_ramp,
                "band": self.band, "shirt": self.shirt, "outer": self.outer, "legs": self.legs,
                "boots": self.boots, "pack": self.pack or "hair", "glove": "grey"}[role]


CAST = [Person(key, **spec) for key, spec in [
    # ---- the crew -----------------------------------------------------------
    ("halvorsen", dict(build="slim", who="Dr. Halvorsen, station director, near retirement", pal="prairie", hair="grey", hair_style="bun",
                       eyewear="glasses", top="vest", shirt="b", outer="a", legs="a", belt=True, height="average", trainer=True, pose="hold", prop="clipboard")),
    ("theo", dict(build="slim", who="Theo Okafor, PhD student", pal="dusk", hair_style="crop", eyewear="glasses", top="hoodie", shirt="a",
                  legs=("grey", -1), boots="b", height="tall", trainer=True, pose="pockets")),
    ("josie", dict(build="slim", who="Josie Lindqvist, undergrad", pal="barn", hair_style="ponytail", top="plaid", shirt="a", legs="b",
                   boots=("grey", -1), height="short", trainer=True, pose="raise", prop="capsule")),
    ("dale", dict(who="Dale Brekke, crew chief and preparator", pal="quarry", hair_style="short", hat="cap", hat_ramp="a", beard="beard",
                  top="jacket", shirt="grey", outer="b", legs="b", build="heavy")),
    ("bea", dict(who="Bea Lindqvist, rancher", pal="prairie", hair=("grey", 1), hair_style="lowbun", hat="cowboy", hat_ramp="a", band="hair",
                 top="shirt", shirt="b", legs="hair", belt=True, height="short")),
    ("kessler", dict(who="Wade Kessler, fossil dealer", pal="quarry", hair_style="swept", top="blazer", outer=("grey", -1), band="a",
                     legs="b", height="tall")),
    ("ortiz", dict(who="Ranger Lucia Ortiz, BLM", pal="sage", hair_style="lowbun", hat="cap", hat_ramp="b", top="shirt", shirt="a",
                   legs="b", belt=True, band="grey", extras=("badge",))),
    ("marge", dict(who="Marge, quartermaster", pal="barn", hair=("grey", 1), hair_style="curly", top="apron", shirt="a", outer="b",
                   legs=("grey", -1), boots=("grey", -1), build="heavy", height="short")),
    ("wren", dict(who="Wren, station tech", pal="berry", hair_style="bob", top="overalls", shirt="grey", outer="b", legs="b",
                  height="short")),
    # ---- visiting researchers -----------------------------------------------
    ("arlo", dict(who="Arlo, ornithologist", pal="marsh", hair_style="short", hat="bucket", hat_ramp="a", beard="goatee", top="vest",
                  shirt="grey", outer="a", legs=("grey", -1), boots=("grey", -1), extras=("binoculars",), trainer=True, pose="hold", prop="binoculars")),
    ("priya", dict(build="slim", who="Priya, palynologist", pal="berry", hair_style="braid", top="jacket", shirt="grey", outer="a", legs="b",
                   trainer=True, pose="raise", prop="jar")),
    ("tomas", dict(who="Tomas, mammalogist", pal="sage", hair_style="short", beard="moustache", top="vest", shirt="a", outer="b",
                   legs="hair", boots="a", trainer=True, pose="raise", prop="jaw")),
    ("ingrid", dict(build="slim", who="Ingrid, isotope geochemist", pal="barn", hair_style="crop", top="coat", shirt="a", outer="grey",
                    legs="b", boots=("grey", -1), height="tall", trainer=True, pose="hold", prop="notebook")),
    ("keola", dict(who="Keola, ichthyologist", pal="sage", hair_style="curly", top="waders", shirt="grey", outer="b", legs="b",
                   boots=("b", -1), height="tall", sleeves="short", trainer=True, pose="pole", prop="net")),
    ("oskar", dict(who="Oskar, ichnologist", pal="quarry", hair=("grey", 1), hair_style="bald", beard="beard", top="jacket", shirt="b",
                   outer="a", legs="hair", pack="b", trainer=True, pose="hold", prop="cast")),
    ("hollis", dict(who="Hollis, volcanologist", pal="quarry", hair_style="crop", hat="hardhat", hat_ramp="grey", top="vest",
                    shirt="grey", outer="a", legs="b", height="tall", extras=("hivis",), trainer=True, pose="raise", prop="hammer")),
    ("asha", dict(build="slim", who="Asha, Quaternary ecologist", pal="dusk", hair_style="afro", top="jacket", shirt="grey", outer="b", legs="a",
                  boots="hair", trainer=True, pose="hip")),
    # ---- Jordan and the ranch -----------------------------------------------
    ("rancher", dict(who="a rancher in town", pal="prairie", hair=("grey", 1), hair_style="crop", hat="cowboy", hat_ramp="hair", band="a",
                     beard="moustache", top="jacket", shirt="a", outer="b", legs="b")),
    ("local", dict(who="a Jordan resident", pal="marsh", hair_style="bob", top="shirt", shirt="b", legs="a", boots=("grey", -1), bottom="skirt")),
    ("clerk", dict(who="the general store's clerk", pal="sage", hair_style="short", top="apron", shirt="grey", outer="b", legs="hair")),
    ("shopper", dict(who="a customer", pal="dusk", hair_style="crop", hat="cap", hat_ramp="b", top="plaid", shirt="a", legs=("grey", -1),
                     boots=("grey", -1), build="heavy")),
    ("cafe_owner", dict(who="the cafe's owner", pal="marsh", hair_style="ponytail", top="apron", shirt="a", outer="grey",
                        legs=("grey", -1), boots=("grey", -1))),
    ("oldtimer", dict(who="an old-timer at the cafe", pal="prairie", hair=("grey", 1), hair_style="bald", beard="moustache", top="shirt",
                      shirt="grey", legs="b", band="hair", extras=("braces",), height="short")),
    ("tourist", dict(who="a fossil tourist", pal="quarry", hair_style="short", hat="brim", hat_ramp="b", band="a", top="tee", shirt="a",
                     legs="b", bottom="shorts", sleeves="short", extras=("camera",))),
    ("hand", dict(who="one of Kessler's crew", pal="quarry", hair_style="short", hat="cap", hat_ramp=("grey", -1), eyewear="shades",
                  top="jacket", shirt="a", outer=("grey", -1), legs="b", build="heavy", height="tall")),
    ("docent", dict(who="the Interpretive Center's docent", pal="berry", hair=("grey", 1), hair_style="bob", eyewear="glasses", top="blazer",
                    outer="a", band="b", legs="b")),
    ("student", dict(who="a visiting student", pal="marsh", hair_style="curly", top="hoodie", shirt="a", legs="b", pack="b",
                     boots=("grey", -1), height="short")),
]]

PLAYERS = [Person(key, **spec) for key, spec in [
    ("player_m", dict(who="the player", pal="player_m", hair_style="short", hat="brim", hat_ramp="b", band="a", top="vest", shirt="a",
                      outer="b", legs=("grey", -1), pack="b", extras=("bandana",))),
    ("player_f", dict(build="slim", who="the player", pal="player_f", hair_style="braid", hat="brim", hat_ramp="b", band="a", top="vest", shirt="a",
                      outer="b", legs=("grey", -1), pack="b", extras=("bandana",))),
]]
