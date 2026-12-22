#include "global.h"
#include "battle.h"
#include "battle_setup.h"
#include "battle_util.h"
#include "event_data.h"
#include "overworld.h"
#include "ow_abilities.h"
#include "pokemon.h"
#include "random.h"
#include "strata_groups.h"
#include "constants/maps.h"
#include "constants/pokemon.h"

#include "data/strata_groups.h"

// Wild maps whose reachable ground has no cover tiles; tools/strata/tests/test_roaming.py finds them.
static const u16 sOpenGroundMaps[] = { MAP_STRATA_RED_BEDS, MAP_STRATA_MELTWATER, MAP_STRATA_MISSOURI_BREAKS };

static EWRAM_DATA u8 sActiveKind = GROUP_NONE; // the current wild battle's group

const struct StrataGroup *Group_Get(enum Species species)
{
    u32 i;

    for (i = 0; i < ARRAY_COUNT(sStrataGroups); i++)
    {
        if (sStrataGroups[i].species == species)
            return &sStrataGroups[i];
    }
    return NULL;
}

// The wild animal about to be fought is in the first enemy slot. Its kind may keep company:
// then a younger one stands beside it and this starts the double battle. A player with one
// animal fit to fight never meets a group.
bool32 Group_TryStartBattle(void)
{
    struct Pokemon *first = &gParties[B_TRAINER_OPPONENT_A][0];
    enum Species species = GetMonData(first, MON_DATA_SPECIES);
    const struct StrataGroup *group = Group_Get(species);
    u32 level = GetMonData(first, MON_DATA_LEVEL);

    sActiveKind = GROUP_NONE;
    if (group == NULL || GetMonsStateToDoubles() != PLAYER_HAS_TWO_USABLE_MONS)
        return FALSE;
    if (Random() % 100 >= (group->basis == GROUP_STRONG ? GROUP_ODDS_STRONG : GROUP_ODDS_DEBATED))
        return FALSE;

    level = level > GROUP_YOUNGER_LEVELS + 2 ? level - GROUP_YOUNGER_LEVELS : 2;
    CreateMonWithIVs(&gParties[B_TRAINER_OPPONENT_A][1], species, level,
        GetMonPersonality(species, GetSynchronizedGender(WILDMON_ORIGIN, species), NATURE_RANDOM, RANDOM_UNOWN_LETTER),
        OTID_STRUCT_PLAYER_ID, USE_RANDOM_IVS);
    GiveMonInitialMoveset(&gParties[B_TRAINER_OPPONENT_A][1]);
    sActiveKind = group->kind;
    BattleSetup_StartDoubleWildBattle();
    return TRUE;
}

void Group_OnBattleEnd(void)
{
    sActiveKind = GROUP_NONE;
}

enum StrataGroupKind Group_GetActiveKind(void)
{
    return sActiveKind;
}

// What a battler gains from its group now: nothing once its companion is gone.
enum StrataGroupKind Group_GetBattlerKind(u32 battler)
{
    if (sActiveKind == GROUP_NONE || IsOnPlayerSide(battler) || !IsBattlerAlive(battler ^ BIT_FLANK))
        return GROUP_NONE;
    return sActiveKind;
}

bool32 Roam_IsOpenGround(void)
{
    u32 i;
    u32 map = (gSaveBlock1Ptr->location.mapGroup << 8) | gSaveBlock1Ptr->location.mapNum;

    for (i = 0; i < ARRAY_COUNT(sOpenGroundMaps); i++)
    {
        if (sOpenGroundMaps[i] == map)
            return TRUE;
    }
    return FALSE;
}
