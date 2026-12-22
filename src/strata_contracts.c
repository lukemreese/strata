#include "global.h"
#include "event_data.h"
#include "item.h"
#include "money.h"
#include "overworld.h"
#include "pokedex.h"
#include "pokemon.h"
#include "rtc.h"
#include "selection.h"
#include "strata_contracts.h"
#include "strata_web.h"
#include "wild_encounter.h"
#include "constants/maps.h"
#include "constants/strata.h"
#include "constants/vars.h"

#include "data/strata_contracts.h"

// Three bits a contract in SaveBlock3 (strataContracts*), one per row of gStrataContracts.
STATIC_ASSERT(ARRAY_COUNT(gStrataContracts) <= 32, StrataContractsFitTheirSaveBits);

static EWRAM_DATA u8 sStepCounter = 0;

u32 Contract_GetCount(void)
{
    return ARRAY_COUNT(gStrataContracts);
}

u32 Contract_CurrentAct(void)
{
    return VarGet(VAR_STRATA_STORY) / 2; // STORY_IN_ACT(act) = act * 2, and STORY_ACT_DONE one more
}

enum StrataContractStatus Contract_GetStatus(u32 id)
{
    u32 bit = 1u << id;

    if (gSaveBlock3Ptr->strataContractsFiled & bit)
        return CONTRACT_FILED;
    if (gSaveBlock3Ptr->strataContractsMet & bit)
        return CONTRACT_MET;
    if (gSaveBlock3Ptr->strataContractsTaken & bit)
        return CONTRACT_TAKEN;
    return CONTRACT_OPEN;
}

// The current act's contracts, and any met before a load and not filed yet.
bool32 Contract_IsListed(u32 id)
{
    return gStrataContracts[id].act == Contract_CurrentAct() || Contract_GetStatus(id) == CONTRACT_MET;
}

void Contract_ResetAll(void)
{
    gSaveBlock3Ptr->strataContractsTaken = 0;
    gSaveBlock3Ptr->strataContractsMet = 0;
    gSaveBlock3Ptr->strataContractsFiled = 0;
    sStepCounter = 0;
}

void Contract_Take(u32 id)
{
    const struct StrataContract *contract = &gStrataContracts[id];
    u32 tier;

    if (Contract_GetStatus(id) != CONTRACT_OPEN)
        return;
    gSaveBlock3Ptr->strataContractsTaken |= 1u << id;
    if (contract->kind == CONTRACT_WEB)
    {
        s32 web = Web_GetIndex(contract->map);
        if (web >= 0)
        {
            for (tier = 0; tier < WEB_TIER_COUNT; tier++)
                Web_Set(web, tier, contract->start[tier]);
        }
    }
}

// Pays out. FALSE (and nothing changes) if the bag has no room for the reward.
bool32 Contract_File(u32 id)
{
    const struct StrataContract *contract = &gStrataContracts[id];

    if (Contract_GetStatus(id) != CONTRACT_MET || !AddBagItem(contract->item, contract->count))
        return FALSE;
    AddMoney(&gSaveBlock1Ptr->money, contract->money);
    gSaveBlock3Ptr->strataContractsFiled |= 1u << id;
    return TRUE;
}

static void AddToWildList(struct WildListEntry *list, u32 *count, u32 species, bool32 inWater)
{
    u32 i;

    if (species == SPECIES_NONE || *count >= WILD_LIST_MAX)
        return;
    for (i = 0; i < *count; i++)
    {
        if (list[i].species == species)
            return;
    }
    list[*count].species = species;
    list[*count].inWater = inWater;
    (*count)++;
}

static u32 GetHeaderIdOfMap(u32 map)
{
    u32 i;

    for (i = 0; gWildMonHeaders[i].mapGroup != MAP_GROUP(MAP_UNDEFINED); i++)
    {
        if (gWildMonHeaders[i].mapGroup == map >> 8 && gWildMonHeaders[i].mapNum == (map & 0xFF))
            return i;
    }
    return HEADER_NONE;
}

u32 WildList_Build(u32 map, struct WildListEntry *list, bool32 landOnly)
{
    u32 i, count = 0, headerId = GetHeaderIdOfMap(map);
    const struct WildEncounterTypes *types;

    if (headerId == HEADER_NONE)
        return 0;
    types = &gWildMonHeaders[headerId].encounterTypes[GetTimeOfDayForEncounters(headerId, WILD_AREA_LAND)];
    for (i = 0; types->landMonsInfo != NULL && i < NUM_LAND_MONS_ENCOUNTER_SLOTS; i++)
        AddToWildList(list, &count, types->landMonsInfo->wildPokemon[i].species, FALSE);
    if (landOnly)
        return count;
    types = &gWildMonHeaders[headerId].encounterTypes[GetTimeOfDayForEncounters(headerId, WILD_AREA_WATER)];
    for (i = 0; types->waterMonsInfo != NULL && i < NUM_WATER_MONS_ENCOUNTER_SLOTS; i++)
        AddToWildList(list, &count, types->waterMonsInfo->wildPokemon[i].species, TRUE);
    types = &gWildMonHeaders[headerId].encounterTypes[GetTimeOfDayForEncounters(headerId, WILD_AREA_FISHING)];
    for (i = 0; types->fishingMonsInfo != NULL && i < NUM_FISHING_MONS_ENCOUNTER_SLOTS; i++)
        AddToWildList(list, &count, types->fishingMonsInfo->wildPokemon[i].species, TRUE);
    return count;
}

// How far along a contract is, and what it needs.
s32 Contract_GetProgress(u32 id, s32 *goal)
{
    const struct StrataContract *contract = &gStrataContracts[id];
    struct WildListEntry list[WILD_LIST_MAX];
    u8 pressures[PRESSURE_COUNT];
    s32 web, best = 0;
    u32 i, count;

    *goal = contract->goal;
    switch (contract->kind)
    {
    case CONTRACT_WEB:
        web = Web_GetIndex(contract->map);
        return web < 0 ? 0 : Web_Get(web, contract->target);
    case CONTRACT_PRESSURE:
        for (i = 0; i < PARTY_SIZE; i++)
        {
            struct Pokemon *mon = &gParties[B_TRAINER_PLAYER][i];
            if (!GetMonData(mon, MON_DATA_SANITY_HAS_SPECIES) || GetMonData(mon, MON_DATA_IS_EGG))
                continue;
            Selection_GetBoxMonPressures(&mon->box, pressures);
            best = max(best, pressures[contract->target]);
        }
        return best;
    case CONTRACT_SURVEY:
        count = WildList_Build(contract->map, list, TRUE);
        *goal = count;
        for (i = 0; i < count; i++)
        {
            if (GetSetPokedexFlag(SpeciesToNationalPokedexNum(list[i].species), FLAG_GET_SEEN))
                best++;
        }
        return best;
    case CONTRACT_DESCENT: // only Contract_OnDescent can meet it
    default:
        return 0;
    }
}

// Marks what has been met. TRUE if anything was, just now.
bool32 Contract_Check(void)
{
    u32 id;
    s32 goal;
    bool32 any = FALSE;

    for (id = 0; id < Contract_GetCount(); id++)
    {
        // Only while the layer is loaded: an animal or a web seen later doesn't count.
        if (Contract_GetStatus(id) != CONTRACT_TAKEN || gStrataContracts[id].act != Contract_CurrentAct()
         || gStrataContracts[id].kind == CONTRACT_DESCENT || Contract_GetProgress(id, &goal) < goal)
            continue;
        gSaveBlock3Ptr->strataContractsMet |= 1u << id;
        any = TRUE;
    }
    return any;
}

// Called by the rig for each lineage that changes (src/lineage.c).
void Contract_OnDescent(enum Species species)
{
    u32 id;

    for (id = 0; id < Contract_GetCount(); id++)
    {
        if (gStrataContracts[id].kind == CONTRACT_DESCENT && gStrataContracts[id].target == species
         && Contract_GetStatus(id) == CONTRACT_TAKEN)
            gSaveBlock3Ptr->strataContractsMet |= 1u << id;
    }
}

// TRUE on the step a contract is met: the field code then says so.
bool32 Contract_UpdateStepCounter(void)
{
    if (gSaveBlock3Ptr->strataContractsTaken == 0 || ++sStepCounter < CONTRACT_STEPS_PER_CHECK)
        return FALSE;
    sStepCounter = 0;
    return Contract_Check();
}
