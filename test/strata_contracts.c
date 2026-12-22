#include "global.h"
#include "caps.h"
#include "event_data.h"
#include "item.h"
#include "lineage.h"
#include "pokedex.h"
#include "pokemon.h"
#include "selection.h"
#include "strata_challenge.h"
#include "strata_column.h"
#include "strata_contracts.h"
#include "strata_follow.h"
#include "strata_forecast.h"
#include "strata_web.h"
#include "string_util.h"
#include "text.h"
#include "constants/maps.h"
#include "constants/strata.h"
#include "constants/vars.h"
#include "test/test.h"

static void StartAct(u32 act)
{
    Contract_ResetAll();
    VarSet(VAR_STRATA_STORY, STORY_IN_ACT(act));
}

static u32 FindContract(u32 kind, u32 act)
{
    u32 id;
    for (id = 0; id < Contract_GetCount(); id++)
    {
        if (gStrataContracts[id].kind == kind && gStrataContracts[id].act == act)
            return id;
    }
    return id;
}

TEST("Contracts: a web contract tips the web when taken and is met at its goal")
{
    u32 id = FindContract(CONTRACT_WEB, 1), web = Web_GetIndex(MAP_STRATA_LEVEE);
    StartAct(1);
    EXPECT(Contract_IsListed(id));
    Contract_Take(id);
    EXPECT_EQ(Web_Get(web, WEB_HUNTERS), -WEB_LIMIT);
    EXPECT(!Contract_Check());
    Web_Set(web, WEB_HUNTERS, 0);
    EXPECT(Contract_Check());
    EXPECT(!Contract_Check()); // said once
    EXPECT_EQ(Contract_GetStatus(id), CONTRACT_MET);
}

TEST("Contracts: every web contract can be met by leaving the web alone or thinning its hunters")
{
    u32 id, tick, web;
    for (id = 0; id < Contract_GetCount(); id++)
    {
        const struct StrataContract *contract = &gStrataContracts[id];
        bool32 met = FALSE;
        if (contract->kind != CONTRACT_WEB)
            continue;
        StartAct(contract->act);
        Contract_Take(id);
        web = Web_GetIndex(contract->map);
        for (tick = 0; tick < 24 && !met; tick++)
        {
            if (contract->target != WEB_HUNTERS && tick < 8)
                Web_Set(web, WEB_HUNTERS, Web_Get(web, WEB_HUNTERS) - 2);
            gSaveBlock3Ptr->strataWebTicks++;
            Web_Tick(web);
            met = Contract_Check();
        }
        EXPECT(met);
    }
}

TEST("Contracts: a descent contract is met by the load, and stays listed until filed")
{
    u32 id = FindContract(CONTRACT_DESCENT, 6);
    struct Pokemon mon;
    StartAct(6);
    Contract_Take(id);
    CreateMon(&mon, SPECIES_MESOHIPPUS, 36, 0, OTID_STRUCT_PLAYER_ID);
    Selection_AddPressure(&mon, PRESSURE_FOREST, 80);
    EXPECT(Lineage_DescendMon(&mon, ERA_ASHFALL));
    VarSet(VAR_STRATA_STORY, STORY_IN_ACT(7));
    EXPECT_EQ(Contract_GetStatus(id), CONTRACT_MET);
    EXPECT(Contract_IsListed(id));
    ClearBag();
    EXPECT(Contract_File(id));
    EXPECT(CheckBagHasItem(gStrataContracts[id].item, gStrataContracts[id].count));
    EXPECT(!Contract_File(id)); // paid once
    EXPECT(!Contract_IsListed(id));
}

TEST("Contracts: a default descent doesn't meet the contract")
{
    u32 id = FindContract(CONTRACT_DESCENT, 6);
    struct Pokemon mon;
    StartAct(6);
    Contract_Take(id);
    CreateMon(&mon, SPECIES_MESOHIPPUS, 36, 0, OTID_STRUCT_PLAYER_ID);
    EXPECT(Lineage_DescendMon(&mon, ERA_ASHFALL));
    EXPECT_EQ(Contract_GetStatus(id), CONTRACT_TAKEN);
}

TEST("Contracts: a survey counts the animals seen, and a pressure the best of the TEAM")
{
    struct WildListEntry list[WILD_LIST_MAX];
    u32 i, count, survey = FindContract(CONTRACT_SURVEY, 1), pressure = FindContract(CONTRACT_PRESSURE, 2);
    s32 goal;
    StartAct(1);
    count = WildList_Build(MAP_STRATA_FERN_GLADE, list, TRUE);
    EXPECT_GT(count, 5);
    Contract_Take(survey);
    for (i = 0; i < count; i++)
    {
        EXPECT(!Contract_Check());
        GetSetPokedexFlag(SpeciesToNationalPokedexNum(list[i].species), FLAG_SET_SEEN);
    }
    EXPECT(Contract_Check());

    StartAct(2);
    ZeroPlayerPartyMons();
    CreateMon(&gParties[B_TRAINER_PLAYER][0], SPECIES_MESODMA, 12, 0, OTID_STRUCT_PLAYER_ID);
    Contract_Take(pressure);
    Selection_AddPressure(&gParties[B_TRAINER_PLAYER][0], PRESSURE_WATER, 47);
    EXPECT_EQ(Contract_GetProgress(pressure, &goal), 47);
    EXPECT(!Contract_Check());
    Selection_AddPressure(&gParties[B_TRAINER_PLAYER][0], PRESSURE_WATER, 1);
    EXPECT(Contract_Check());
}

TEST("Contracts: texts fit the notebook")
{
    u32 id;
    for (id = 0; id < Contract_GetCount(); id++)
    {
        u32 i, lines = 1;
        for (i = 0; gStrataContracts[id].brief[i] != EOS; i++)
            lines += gStrataContracts[id].brief[i] == CHAR_NEWLINE;
        EXPECT_EQ(lines, 2);
        EXPECT_LE(GetStringWidth(FONT_NARROW, gStrataContracts[id].title, 0), 180);
        EXPECT_LE(GetStringWidth(Forecast_FitFont(gStrataContracts[id].brief, 228), gStrataContracts[id].brief, 0), 228);
    }
}

TEST("Challenge: only STRICT caps levels, and only RELAXED lowers a boss")
{
    VarSet(VAR_STRATA_STORY, STORY_IN_ACT(3));
    gSaveBlock2Ptr->optionsChallenge = CHALLENGE_NORMAL;
    EXPECT_EQ(GetCurrentLevelCap(), MAX_LEVEL);
    EXPECT_EQ(Challenge_ScaleFoeLevel(25), 25);
    gSaveBlock2Ptr->optionsChallenge = CHALLENGE_STRICT;
    EXPECT_EQ(GetCurrentLevelCap(), 25);
    EXPECT_EQ(Challenge_ScaleFoeLevel(25), 25);
    VarSet(VAR_STRATA_STORY, STORY_IN_ACT(ERA_EPILOGUE));
    EXPECT_EQ(GetCurrentLevelCap(), MAX_LEVEL);
    gSaveBlock2Ptr->optionsChallenge = CHALLENGE_RELAXED;
    EXPECT_EQ(GetCurrentLevelCap(), MAX_LEVEL);
    EXPECT_EQ(Challenge_ScaleFoeLevel(25), 22);
    EXPECT_EQ(Challenge_ScaleFoeLevel(2), 2);
    gSaveBlock2Ptr->optionsChallenge = CHALLENGE_NORMAL;
}

TEST("Follower: fish stay off land, and the lead's line shows its strongest pressure")
{
    struct Pokemon mon;
    const u8 *before;
    EXPECT(!Follow_CanWalk(SPECIES_KNIGHTIA));
    EXPECT(Follow_CanWalk(SPECIES_MESODMA));
    CreateMon(&mon, SPECIES_MESOHIPPUS, 36, 0, OTID_STRUCT_PLAYER_ID);
    gSaveBlock1Ptr->location.mapGroup = MAP_GROUP(MAP_STRATA_FIELD_CAMP);
    gSaveBlock1Ptr->location.mapNum = MAP_NUM(MAP_STRATA_FIELD_CAMP);
    before = Follow_GetText(&mon);
    Selection_AddPressure(&mon, PRESSURE_FOREST, 20);
    EXPECT_NE((u32)Follow_GetText(&mon), (u32)before);
}

TEST("Column: the record loses the mammoth, the cold column keeps it, and the green one keeps the browsers")
{
    gSaveBlock3Ptr->strataColumn = COLUMN_RECORD;
    EXPECT(Lineage_IsExtinctInEra(SPECIES_MAMMUTHUS, ERA_EPILOGUE));
    EXPECT(Lineage_IsExtinctInEra(SPECIES_HYPOHIPPUS, ERA_TRAP_CAVE));
    EXPECT_EQ(Column_GetHabitatGain(PRESSURE_OPEN, ERA_ASHFALL), 1);
    gSaveBlock3Ptr->strataColumn = COLUMN_COLD;
    EXPECT(!Lineage_IsExtinctInEra(SPECIES_MAMMUTHUS, ERA_EPILOGUE));
    EXPECT(Lineage_IsExtinctInEra(SPECIES_HYPOHIPPUS, ERA_TRAP_CAVE));
    EXPECT(Lineage_IsExtinctInEra(SPECIES_TYRANNOSAUR, ERA_IMPACT_WINTER));
    EXPECT_EQ(Column_GetHabitatGain(PRESSURE_OPEN, ERA_ASHFALL), 2);
    EXPECT_EQ(Column_GetHabitatGain(PRESSURE_OPEN, ERA_GREEN_RIVER), 1);
    gSaveBlock3Ptr->strataColumn = COLUMN_GREEN;
    EXPECT(Lineage_IsExtinctInEra(SPECIES_MAMMUTHUS, ERA_EPILOGUE));
    EXPECT(!Lineage_IsExtinctInEra(SPECIES_HYPOHIPPUS, ERA_TRAP_CAVE));
    EXPECT_EQ(Column_GetHabitatGain(PRESSURE_FOREST, ERA_ASHFALL), 2);
    EXPECT_EQ(Column_GetHeat(0, ERA_ASHFALL), 1);
    EXPECT_EQ(Column_GetHeat(0, ERA_IMPACT_WINTER), 0);
    gSaveBlock3Ptr->strataColumn = COLUMN_RECORD;
}
