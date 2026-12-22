#include "global.h"
#include "battle.h"
#include "overworld.h"
#include "random.h"
#include "selection.h"
#include "strata_codex.h"
#include "strata_web.h"
#include "wild_encounter.h"
#include "constants/battle.h"
#include "constants/maps.h"
#include "constants/strata.h"

// Living food webs. A deliberately small model of a trophic cascade:
//   fewer hunters -> more prey -> (later) more hunters -> back towards balance
//   less prey -> fewer hunters
// Three numbers per map, saved in SaveBlock3 (all zero = balance = the encounter table as
// written, so a map nobody has touched, and an old save, behave exactly as before).
// The impact winter and the ash fall have no webs: there the web itself has come apart.

#include "data/strata_webs.h"

STATIC_ASSERT(ARRAY_COUNT(sStrataWebs) <= STRATA_WEB_SAVE_COUNT, StrataWebsFitTheSave);

#define SMALL_GAME_MAX_GRAMS 10000
#define HUNTER_MIN_GRAMS     750

enum StrataWebTier Web_GetTier(enum Species species)
{
    u32 grams = Strata_GetSpeciesMassGrams(species);

    if (Selection_GetSpeciesDiet(species) == DIET_CARNIVORE && grams >= HUNTER_MIN_GRAMS)
        return WEB_HUNTERS;
    return grams < SMALL_GAME_MAX_GRAMS ? WEB_SMALL_GAME : WEB_PLANT_EATERS;
}

s32 Web_GetIndex(u32 map)
{
    u32 i;
    for (i = 0; i < ARRAY_COUNT(sStrataWebs); i++)
    {
        if (sStrataWebs[i].map == map)
            return i;
    }
    return -1;
}

s32 Web_GetCurrentIndex(void)
{
    return Web_GetIndex((gSaveBlock1Ptr->location.mapGroup << 8) | gSaveBlock1Ptr->location.mapNum);
}

s32 Web_Get(u32 index, enum StrataWebTier tier)
{
    return gSaveBlock3Ptr->strataWebs[index][tier];
}

void Web_Set(u32 index, enum StrataWebTier tier, s32 value)
{
    gSaveBlock3Ptr->strataWebs[index][tier] = min(max(value, -WEB_LIMIT), WEB_LIMIT);
}

bool32 Web_IsBalanced(u32 index)
{
    u32 tier;
    for (tier = 0; tier < WEB_TIER_COUNT; tier++)
    {
        if (Web_Get(index, tier) != 0)
            return FALSE;
    }
    return TRUE;
}

static s32 StepTowards(s32 value, s32 target)
{
    return value + (value < target) - (value > target);
}

// One tick: prey answers the hunters at once, hunters answer the prey half as fast (they
// breed slower), and both settle on 0.
void Web_Tick(u32 index)
{
    s32 small = Web_Get(index, WEB_SMALL_GAME);
    s32 big = Web_Get(index, WEB_PLANT_EATERS);
    s32 hunters = Web_Get(index, WEB_HUNTERS);

    Web_Set(index, WEB_SMALL_GAME, StepTowards(small, -hunters / 2));
    Web_Set(index, WEB_PLANT_EATERS, StepTowards(big, -hunters / 2));
    if (gSaveBlock3Ptr->strataWebTicks & 1)
        Web_Set(index, WEB_HUNTERS, StepTowards(hunters, (small + big) / 2));
}

// Every web moves on together, wherever the player is walking.
void Web_UpdateStepCounter(void)
{
    u32 i;

    if (++gSaveBlock3Ptr->strataWebSteps < WEB_STEPS_PER_TICK)
        return;
    gSaveBlock3Ptr->strataWebSteps = 0;
    gSaveBlock3Ptr->strataWebTicks++;
    for (i = 0; i < ARRAY_COUNT(sStrataWebs); i++)
    {
        if (!Web_IsBalanced(i))
            Web_Tick(i);
    }
}

enum StrataWebState Web_GetState(u32 index)
{
    s32 small = Web_Get(index, WEB_SMALL_GAME);
    s32 big = Web_Get(index, WEB_PLANT_EATERS);
    s32 hunters = Web_Get(index, WEB_HUNTERS);

    // The lull first: a big hunter only moves in once the resident hunters are on their way back.
    if (hunters <= WEB_LULL)
        return WEB_STATE_LULL;
    if (small + big >= WEB_BOOM)
        return WEB_STATE_BOOM;
    if (small + big <= -WEB_BOOM)
        return WEB_STATE_LEAN;
    if (hunters >= -WEB_LULL)
        return WEB_STATE_HUNTED;
    return Web_IsBalanced(index) ? WEB_STATE_BALANCED : WEB_STATE_SETTLING;
}

// The rare animal this state brings out, or SPECIES_NONE.
enum Species Web_GetVisitor(u32 index)
{
    switch (Web_GetState(index))
    {
    case WEB_STATE_LULL:
        return sStrataWebs[index].lull;
    case WEB_STATE_BOOM:
        return sStrataWebs[index].boom;
    default:
        return SPECIES_NONE;
    }
}

// An animal leaves the web. Only the animals of the map's own land table count.
static bool32 IsLandMonOfCurrentMap(enum Species species)
{
    u32 i, headerId = GetCurrentMapWildMonHeaderId();
    const struct WildPokemonInfo *info;

    if (headerId == HEADER_NONE)
        return FALSE;
    info = gWildMonHeaders[headerId].encounterTypes[GetTimeOfDayForEncounters(headerId, WILD_AREA_LAND)].landMonsInfo;
    if (info == NULL)
        return FALSE;
    for (i = 0; i < NUM_LAND_MONS_ENCOUNTER_SLOTS; i++)
    {
        if (info->wildPokemon[i].species == species)
            return TRUE;
    }
    return FALSE;
}

void Web_OnWildBattleEnd(enum Species species, u32 outcome)
{
    s32 index = Web_GetCurrentIndex();
    enum StrataWebTier tier;
    u32 cost;

    if (outcome == B_OUTCOME_CAUGHT)
        cost = WEB_CATCH_COST;
    else if (outcome == B_OUTCOME_WON)
        cost = WEB_DRIVE_OFF_COST;
    else
        return;
    if (index < 0 || (!IsLandMonOfCurrentMap(species)
     && species != sStrataWebs[index].lull && species != sStrataWebs[index].boom))
        return;
    tier = Web_GetTier(species);
    Web_Set(index, tier, Web_Get(index, tier) - cost);
}

// ---- encounters -----------------------------------------------------------------------------

// From a fifth of the usual rate (nearly gone) to nearly twice it. Never zero, so no animal can
// be hunted out of a map for good.
u32 Web_GetSlotWeight(u32 index, enum Species species, u32 baseRate)
{
    return baseRate * (WEB_LIMIT + 1 + Web_Get(index, Web_GetTier(species)));
}

// Picks a land encounter by the state of the map's web. FALSE: no web, or a balanced one (use
// the stock slot rates). Otherwise either *visitor is a species, or *slot is a table slot.
bool32 Web_ChooseLandMon(const struct WildPokemonInfo *info, u8 *slot, enum Species *visitor)
{
    s32 index = Web_GetCurrentIndex();
    u32 i, roll, total = 0;

    *visitor = SPECIES_NONE;
    if (index < 0 || Web_IsBalanced(index))
        return FALSE;

    *visitor = Web_GetVisitor(index);
    if (*visitor != SPECIES_NONE && Random() % WEB_VISITOR_ODDS == 0)
        return TRUE;
    *visitor = SPECIES_NONE;

    for (i = 0; i < NUM_LAND_MONS_ENCOUNTER_SLOTS; i++)
        total += Web_GetSlotWeight(index, info->wildPokemon[i].species, GetLandMonSlotRate(i));
    roll = Random() % total;
    for (i = 0; i < NUM_LAND_MONS_ENCOUNTER_SLOTS - 1; i++)
    {
        u32 weight = Web_GetSlotWeight(index, info->wildPokemon[i].species, GetLandMonSlotRate(i));
        if (roll < weight)
            break;
        roll -= weight;
    }
    *slot = i;
    return TRUE;
}

// ---- the field log --------------------------------------------------------------------------

static const u8 *const sWebLogTexts[WEB_STATE_COUNT] =
{
    [WEB_STATE_NONE]     = NULL,
    [WEB_STATE_BALANCED] = COMPOUND_STRING("The land is in balance.\nWhat you take will tip it."),
    [WEB_STATE_LULL]     = COMPOUND_STRING("Hunters are thin here.\nShy animals come out."),
    [WEB_STATE_BOOM]     = COMPOUND_STRING("Prey is thick here.\nA big hunter moves in."),
    [WEB_STATE_LEAN]     = COMPOUND_STRING("Prey is scarce here.\nHunters will thin out."),
    [WEB_STATE_HUNTED]   = COMPOUND_STRING("Many hunters about.\nPrey stays out of sight."),
    [WEB_STATE_SETTLING] = COMPOUND_STRING("The land is settling\nback into balance."),
};

// Two lines for the start menu's field log about the map the player is on, or NULL.
const u8 *Web_GetLogText(void)
{
    s32 index = Web_GetCurrentIndex();
    return index < 0 ? NULL : sWebLogTexts[Web_GetState(index)];
}
