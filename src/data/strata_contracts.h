// The field contracts. Hand-written. Append only: a contract's row is its bit in the save.
// tools/strata/tests/test_contracts.py checks acts, maps and that each descent is possible.

#define WEB_START(small, big, hunters) { [WEB_SMALL_GAME] = small, [WEB_PLANT_EATERS] = big, [WEB_HUNTERS] = hunters }

const struct StrataContract gStrataContracts[] =
{
    // Hell Creek
    {
        .title = COMPOUND_STRING("Bring back the hunters"),
        .brief = COMPOUND_STRING("The Levee's hunters are nearly gone. Leave its\nprey alone and let it thicken until they return."),
        .act = 1, .kind = CONTRACT_WEB, .target = WEB_HUNTERS, .map = MAP_STRATA_LEVEE, .goal = 0,
        .start = WEB_START(0, 0, -4), .item = ITEM_GREAT_BALL, .count = 4, .money = 500,
    },
    {
        .title = COMPOUND_STRING("Who lives in the glade?"),
        .brief = COMPOUND_STRING("See every wild land animal of the Fern Glade,\nthe rare ones too."),
        .act = 1, .kind = CONTRACT_SURVEY, .map = MAP_STRATA_FERN_GLADE,
        .item = ITEM_SUPER_POTION, .count = 3, .money = 600,
    },
    // The impact winter
    {
        .title = COMPOUND_STRING("Living off the river"),
        .brief = COMPOUND_STRING("Rivers may have fed animals through the dark.\nShow it: a TEAM animal with WATER 48."),
        .act = 2, .kind = CONTRACT_PRESSURE, .target = PRESSURE_WATER, .goal = 48,
        .item = ITEM_NET_BALL, .count = 4, .money = 800,
    },
    {
        .title = COMPOUND_STRING("A plant-eater from the ashes"),
        .brief = COMPOUND_STRING("Feed a Protungulat plants (64), then load\nCorral Bluffs. We want to see an Ectoconus."),
        .act = 2, .kind = CONTRACT_DESCENT, .target = SPECIES_ECTOCONUS, .goal = 1,
        .item = ITEM_REVIVE, .count = 2, .money = 1000,
    },
    // Corral Bluffs
    {
        .title = COMPOUND_STRING("Too many hunters"),
        .brief = COMPOUND_STRING("The Concretion Bluffs are hunted bare. Drive\nhunters off until big plant-eaters are common."),
        .act = 3, .kind = CONTRACT_WEB, .target = WEB_PLANT_EATERS, .map = MAP_STRATA_CONCRETION_BLUFFS, .goal = 1,
        .start = WEB_START(-3, -3, 4), .item = ITEM_GREAT_BALL, .count = 5, .money = 1000,
    },
    {
        .title = COMPOUND_STRING("The giant bird"),
        .brief = COMPOUND_STRING("Feed an Asteriornis plants (64), then load the\nBighorn layer. We want to see a Gastornis."),
        .act = 3, .kind = CONTRACT_DESCENT, .target = SPECIES_GASTORNIS, .goal = 1,
        .item = ITEM_REVIVE, .count = 2, .money = 1200,
    },
    // The Bighorn PETM
    {
        .title = COMPOUND_STRING("Hot-house animal"),
        .brief = COMPOUND_STRING("This is a hot world. Show us an animal\nused to it: a TEAM animal with HEAT 96."),
        .act = 4, .kind = CONTRACT_PRESSURE, .target = PRESSURE_HEAT, .goal = 96,
        .item = ITEM_HYPER_POTION, .count = 2, .money = 1200,
    },
    {
        .title = COMPOUND_STRING("Small lives in the swamp"),
        .brief = COMPOUND_STRING("Small game has crashed in the Willwood Swamp.\nBring it back above its usual numbers."),
        .act = 4, .kind = CONTRACT_WEB, .target = WEB_SMALL_GAME, .map = MAP_STRATA_WILLWOOD_SWAMP, .goal = 1,
        .start = WEB_START(-4, 0, 2), .item = ITEM_NET_BALL, .count = 5, .money = 1500,
    },
    // Green River
    {
        .title = COMPOUND_STRING("Under the canopy"),
        .brief = COMPOUND_STRING("Closed forest reaches the lake here. Show us a\nTEAM animal at home in it: FOREST 64."),
        .act = 5, .kind = CONTRACT_PRESSURE, .target = PRESSURE_FOREST, .goal = 64,
        .item = ITEM_HYPER_POTION, .count = 3, .money = 1500,
    },
    {
        .title = COMPOUND_STRING("The shore survey"),
        .brief = COMPOUND_STRING("See every wild land animal on the shore\nof Fossil Lake."),
        .act = 5, .kind = CONTRACT_SURVEY, .map = MAP_STRATA_FOSSIL_LAKE,
        .item = ITEM_ULTRA_BALL, .count = 4, .money = 1500,
    },
    // White River
    {
        .title = COMPOUND_STRING("A browser through the drying"),
        .brief = COMPOUND_STRING("Grass is spreading. Keep a Mesohippus in the\nforest (64), then load Ashfall: a Hypohippus."),
        .act = 6, .kind = CONTRACT_DESCENT, .target = SPECIES_HYPOHIPPUS, .goal = 1,
        .item = ITEM_MAX_REVIVE, .count = 1, .money = 2000,
    },
    {
        .title = COMPOUND_STRING("Empty badlands"),
        .brief = COMPOUND_STRING("Toadstool is short of everything. Give it time,\ntake nothing, and bring its hunters back."),
        .act = 6, .kind = CONTRACT_WEB, .target = WEB_HUNTERS, .map = MAP_STRATA_TOADSTOOL, .goal = 0,
        .start = WEB_START(-2, -2, -4), .item = ITEM_ULTRA_BALL, .count = 4, .money = 2000,
    },
    // Ashfall
    {
        .title = COMPOUND_STRING("The small fox"),
        .brief = COMPOUND_STRING("Keep a Leptocyon in the open (96), then load\nthe Ice Age. We want to see a Vulpes."),
        .act = 7, .kind = CONTRACT_DESCENT, .target = SPECIES_VULPES, .goal = 1,
        .item = ITEM_MAX_REVIVE, .count = 1, .money = 2500,
    },
    {
        .title = COMPOUND_STRING("Room for the grazers"),
        .brief = COMPOUND_STRING("Hunters have cleared the Niobrara. Drive them\noff until big plant-eaters are common again."),
        .act = 7, .kind = CONTRACT_WEB, .target = WEB_PLANT_EATERS, .map = MAP_STRATA_NIOBRARA, .goal = 1,
        .start = WEB_START(0, -4, 4), .item = ITEM_ULTRA_BALL, .count = 5, .money = 2500,
    },
    // The Ice Age
    {
        .title = COMPOUND_STRING("Fit for the open cold"),
        .brief = COMPOUND_STRING("No trees, no shelter. Show us a TEAM animal\nused to it: OPEN 64."),
        .act = 8, .kind = CONTRACT_PRESSURE, .target = PRESSURE_OPEN, .goal = 64,
        .item = ITEM_MAX_POTION, .count = 3, .money = 3000,
    },
    {
        .title = COMPOUND_STRING("Last of the giants"),
        .brief = COMPOUND_STRING("See every wild land animal of the Ice Age\nSteppe while they are still here."),
        .act = 8, .kind = CONTRACT_SURVEY, .map = MAP_STRATA_STEPPE,
        .item = ITEM_ULTRA_BALL, .count = 6, .money = 3000,
    },
    // Today
    {
        .title = COMPOUND_STRING("Small game on the prairie"),
        .brief = COMPOUND_STRING("Small animals are scarce on the prairie. Bring\nthem back above their usual numbers."),
        .act = 9, .kind = CONTRACT_WEB, .target = WEB_SMALL_GAME, .map = MAP_STRATA_PRAIRIE, .goal = 1,
        .start = WEB_START(-4, 0, 2), .item = ITEM_ULTRA_BALL, .count = 5, .money = 3000,
    },
    {
        .title = COMPOUND_STRING("What is left"),
        .brief = COMPOUND_STRING("See every wild land animal of the Missouri\nBreaks. This one is for the record of today."),
        .act = 9, .kind = CONTRACT_SURVEY, .map = MAP_STRATA_MISSOURI_BREAKS,
        .item = ITEM_FULL_RESTORE, .count = 2, .money = 4000,
    },
};
