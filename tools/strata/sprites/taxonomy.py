"""Which body plan draws each roster species: the one table.

Keys are art folder names (graphics/pokemon/strata/<folder>, the roster name
lower-cased). Every roster species must appear exactly once; gen_sprite.py
checks this against tools/strata/roster on every run. Moving a species to
another plan means moving its spec to that plan's spec file too.

Each plan has plans/<plan>.py (the template) and specs/<plan>.py (the species
data). An artist agent owns both files of its plans and nothing else.
"""

# plan: (what it covers, [species folders])
PLANS = {
    "fish": ("ray-finned fish, side view: clupeids, gars",
             ["knightia", "lepisosteus",
               "diplomystus"]),
    "ray": ("stingrays, seen from above / banking",
            ["heliobatis",
               "myledaphus"]),
    "small_mammal": ("generalised small quadrupeds: multituberculates, cimolestids, stagodontids, "
                     "condylarths, periptychids",
                     ["mesodma", "cimolestes", "didelphodon", "loxolophus", "carsioptych", "taeniolabis", "hyopsodus",
               "procerberus", "protungulat", "ectoconus", "catopsalis", "palaeanodon", "stylinodon", "leptictis", "megalonyx"]),
    "rodent_lagomorph": ("rodents and rabbits: gnawing incisors, big hind feet, squirrels, prairie dogs",
                         ["ischyromys", "paramys", "palaeolagus", "douglassciur", "cynomys",
               "eutypomys", "ceratogaulus", "castoroides", "castor", "lepus"]),
    "primate": ("arboreal primates and plesiadapiforms: grasping hands, long tails, big eyes",
                ["purgatorius", "teilhardina", "notharctus", "omomys",
               "cantius"]),
    "bat": ("bats: wing membranes, perched or in flight",
            ["onychonycter",
               "icaronycter"]),
    "canid": ("dogs and foxes (the dog starter lines)",
              ["hesperocyon", "leptocyon", "epicyon", "aenocyon", "canis", "vulpes",
               "lupus"]),
    "carnivoran": ("cats, bears, mustelids, miacids/viverravids, creodonts (oxyaenids, hyaenodonts), triisodonts",
                   ["protictis", "miacis", "mustela", "hoplophoneus", "miracinonyx", "panthera", "arctodus",
                    "oxyaena", "patriofelis", "hyaenodon", "eoconodon",
               "palaeonictis", "dissacus", "mesonyx", "dinictis", "barbourofel", "smilodon", "gulo", "ursus"]),
    "equid": ("horses, from dawn horses to Equus: toe count, muzzle length and mane change along the line",
              ["sifrhippus", "eohippus", "mesohippus", "protohippus", "hypohippus", "cormohippari", "equus",
               "orohippus"]),
    "ungulate": ("slender even-toed ungulates: early artiodactyls, ruminants, pronghorns, camels, oreodonts, sheep",
                 ["diacodexis", "leptomeryx", "cosoryx", "antilocapra", "poebrothere", "procamelus", "camelops",
                  "merycoidodon", "ovis",
               "phenacodus", "synthetocera", "aepycamelus", "odocoileus"]),
    "hoofed_giant": ("heavy-bodied large herbivores/omnivores: pantodonts, uintatheres, entelodonts, bovines",
                     ["coryphodon", "uintatherium", "archaeothere", "bison", "bootherium"]),
    "rhino_brontothere": ("rhinocerotoids (hornless and horned) and brontotheres",
                          ["hyrachyus", "subhyracodon", "teleoceras", "aphelops",
               "homogalax", "palaeosyops", "megacerops", "protapirus", "metamynodon", "tapirus"]),
    "proboscidean": ("mammoths and mastodons: trunk, tusks, domed head",
                     ["mammuthus",
               "gomphothere", "mammut"]),
    "bird_ground": ("ground fowl and terror-bird-sized galloanserans: galliforms, Gastornis",
                    ["asteriornis", "gallinuloid", "meleagris", "centrocercus", "gastornis",
               "bathornis"]),
    "bird_flying": ("small flying/perching birds, wings folded or spread: enantiornithines",
                    ["avisaurus",
               "limnofregata", "aquila"]),
    "crane_raptor": ("long-legged waders and raptorial birds: cranes, presbyornithid ducks, vultures",
                     ["presbyornis", "balearica", "anchigyps",
               "brodavis"]),
    "theropod": ("bipedal theropods: tyrannosaurs, dromaeosaurs (feathered), oviraptorosaurs",
                 ["tyrannosaur", "acheroraptor", "anzu",
               "ornithomimus", "nanotyrannus", "dakotaraptor", "trierarchunc", "pectinodon"]),
    "ornithischian": ("ceratopsians, hadrosaurs, ankylosaurs, pachycephalosaurs, small ornithopods",
                      ["triceratops", "edmontosaur", "ankylosaurus", "pachycephalo", "thescelosaur",
               "torosaurus", "leptoceratop", "denversaurus"]),
    "croc_champsosaur": ("low-slung aquatic reptiles: crocodylians, choristoderes",
                         ["champsosaur", "borealosuch"]),
    "turtle": ("turtles and tortoises: snappers, the tortoise Stylemys",
               ["emarginachel", "protochelyd", "chelydra", "stylemys", "macrochelys",
               "axestemys", "hesperotest"]),
    "sprawler": ("lizards and salamanders: long body, splayed legs, long tail",
                 ["palaeosaniwa", "obamadon", "saniwa", "phrynosoma", "habrosaurus", "ambystoma"]),
    "frog": ("frogs, sitting",
             ["scotiophryne", "lithobates"]),
    "snake": ("snakes, coiled: boas and rattlesnakes",
              ["boavus", "crotalus"]),
    "pterosaur": ("azhdarchid pterosaurs, standing on folded wings",
                  ["infernodrako"]),
}

# Suggested artist lanes (one agent each), balanced by species count and shared
# anatomy. The lead may regroup; ownership is per plan.
LANES = [
    ["canid", "carnivoran"],
    ["equid", "ungulate"],
    ["hoofed_giant", "rhino_brontothere", "proboscidean"],
    ["small_mammal", "rodent_lagomorph", "primate", "bat"],
    ["theropod", "ornithischian"],
    ["bird_ground", "bird_flying", "crane_raptor"],
    ["fish", "ray", "croc_champsosaur", "turtle"],
    ["sprawler", "frog", "snake", "pterosaur"],
]

SPECIES_PLAN = {folder: plan for plan, (_, folders) in PLANS.items() for folder in folders}
