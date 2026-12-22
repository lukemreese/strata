#include "global.h"
#include "battle.h"
#include "battle_util.h"
#include "event_data.h"
#include "pokemon.h"
#include "strata_groups.h"
#include "constants/maps.h"
#include "test/test.h"

TEST("Groups: a player with one animal never meets a group, and an animal that lives alone never brings one")
{
    u32 i;
    ZeroPlayerPartyMons();
    CreateMon(&gParties[B_TRAINER_PLAYER][0], SPECIES_CANIS, 50, 0, OTID_STRUCT_PLAYER_ID);
    CreateMon(&gParties[B_TRAINER_OPPONENT_A][0], SPECIES_BISON, 50, 0, OTID_STRUCT_PLAYER_ID);
    for (i = 0; i < 50; i++)
        EXPECT(!Group_TryStartBattle());
    CreateMon(&gParties[B_TRAINER_PLAYER][1], SPECIES_CANIS, 50, 0, OTID_STRUCT_PLAYER_ID);
    CreateMon(&gParties[B_TRAINER_OPPONENT_A][0], SPECIES_GULO, 50, 0, OTID_STRUCT_PLAYER_ID);
    for (i = 0; i < 50; i++)
        EXPECT(!Group_TryStartBattle());
    EXPECT_EQ(Group_GetActiveKind(), GROUP_NONE);
}

TEST("Groups: living wolves hunt in packs, and dire wolves are marked as debated")
{
    EXPECT_EQ(Group_Get(SPECIES_LUPUS)->kind, GROUP_PACK);
    EXPECT_EQ(Group_Get(SPECIES_LUPUS)->basis, GROUP_STRONG);
    EXPECT_EQ(Group_Get(SPECIES_AENOCYON)->basis, GROUP_DEBATED);
    EXPECT_EQ(Group_Get(SPECIES_TELEOCERAS)->kind, GROUP_HERD);
    EXPECT_EQ((u32)Group_Get(SPECIES_GULO), 0);
}

TEST("Roaming: open badlands count as wild ground, a town doesn't")
{
    gSaveBlock1Ptr->location.mapGroup = MAP_GROUP(MAP_STRATA_RED_BEDS);
    gSaveBlock1Ptr->location.mapNum = MAP_NUM(MAP_STRATA_RED_BEDS);
    EXPECT(Roam_IsOpenGround());
    gSaveBlock1Ptr->location.mapGroup = MAP_GROUP(MAP_STRATA_JORDAN);
    gSaveBlock1Ptr->location.mapNum = MAP_NUM(MAP_STRATA_JORDAN);
    EXPECT(!Roam_IsOpenGround());
}
