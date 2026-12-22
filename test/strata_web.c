#include "global.h"
#include "battle.h"
#include "event_data.h"
#include "lineage.h"
#include "strata_fossils.h"
#include "strata_map.h"
#include "strata_story.h"
#include "strata_tracks.h"
#include "strata_web.h"
#include "text.h"
#include "wild_encounter.h"
#include "constants/map_groups.h"
#include "constants/strata.h"
#include "test/test.h"

// Food webs (src/strata_web.c) and trackways (src/strata_tracks.c).

#include "../src/data/strata_species_eras.h"
#include "../src/data/strata_tracks.h"
#include "../src/data/strata_webs.h"

static void GoTo(u32 map)
{
    gSaveBlock1Ptr->location.mapGroup = MAP_GROUP(map);
    gSaveBlock1Ptr->location.mapNum = MAP_NUM(map);
}

static void ResetWebs(void)
{
    memset(gSaveBlock3Ptr->strataWebs, 0, sizeof(gSaveBlock3Ptr->strataWebs));
    gSaveBlock3Ptr->strataWebSteps = 0;
    gSaveBlock3Ptr->strataWebTicks = 0;
}

static bool32 IsAliveIn(enum Species species, enum StrataEra era)
{
    u32 i;
    if (sStrataSpeciesEras[species].firstEra > era || sStrataSpeciesEras[species].lastWildEra < era)
        return FALSE;
    for (i = 0; i <= era; i++)
    {
        if (Lineage_IsExtinctInEra(species, i))
            return FALSE;
    }
    return TRUE;
}

static const struct WildPokemonInfo *LandInfo(u32 map)
{
    u32 i;
    for (i = 0; gWildMonHeaders[i].mapGroup != MAP_GROUP(MAP_UNDEFINED); i++)
    {
        if (gWildMonHeaders[i].mapGroup == MAP_GROUP(map) && gWildMonHeaders[i].mapNum == MAP_NUM(map))
            return gWildMonHeaders[i].encounterTypes[0].landMonsInfo;
    }
    return NULL;
}

TEST("Every food web is on a map with land encounters, and its visitors live in its era")
{
    u32 i;
    for (i = 0; i < ARRAY_COUNT(sStrataWebs); i++)
    {
        const struct StrataMapInfo *map = Strata_GetMapInfo(sStrataWebs[i].map);
        EXPECT(map != NULL);
        EXPECT(LandInfo(sStrataWebs[i].map) != NULL);
        EXPECT(IsAliveIn(sStrataWebs[i].lull, map->era));
        EXPECT(IsAliveIn(sStrataWebs[i].boom, map->era));
        EXPECT_EQ(Web_GetTier(sStrataWebs[i].boom), WEB_HUNTERS);
    }
}

TEST("No food web in the impact winter or under the ash")
{
    u32 i;
    for (i = 0; i < ARRAY_COUNT(sStrataWebs); i++)
    {
        const struct StrataMapInfo *map = Strata_GetMapInfo(sStrataWebs[i].map);
        EXPECT_NE(map->era, ERA_IMPACT_WINTER);
        EXPECT_NE(map->light, STRATA_LIGHT_ASH);
    }
}

TEST("Food web tiers follow diet and mass")
{
    EXPECT_EQ(Web_GetTier(SPECIES_MESODMA), WEB_SMALL_GAME);
    EXPECT_EQ(Web_GetTier(SPECIES_LEPTICTIS), WEB_SMALL_GAME); // an insect-eater of 500 g
    EXPECT_EQ(Web_GetTier(SPECIES_TRICERATOPS), WEB_PLANT_EATERS);
    EXPECT_EQ(Web_GetTier(SPECIES_BISON), WEB_PLANT_EATERS);
    EXPECT_EQ(Web_GetTier(SPECIES_SMILODON), WEB_HUNTERS);
    EXPECT_EQ(Web_GetTier(SPECIES_HESPEROCYON), WEB_HUNTERS);
}

TEST("Catching an animal tips the web twice as far as driving it off, and running does nothing")
{
    s32 index = Web_GetIndex(MAP_STRATA_LEVEE);
    ASSUME(index >= 0);
    ResetWebs();
    GoTo(MAP_STRATA_LEVEE);
    Web_OnWildBattleEnd(SPECIES_ACHERORAPTOR, B_OUTCOME_RAN);
    EXPECT(Web_IsBalanced(index));
    Web_OnWildBattleEnd(SPECIES_ACHERORAPTOR, B_OUTCOME_WON);
    EXPECT_EQ(Web_Get(index, WEB_HUNTERS), -WEB_DRIVE_OFF_COST);
    Web_OnWildBattleEnd(SPECIES_ACHERORAPTOR, B_OUTCOME_CAUGHT);
    EXPECT_EQ(Web_Get(index, WEB_HUNTERS), -WEB_DRIVE_OFF_COST - WEB_CATCH_COST);
    // A fish is not part of the land web.
    Web_OnWildBattleEnd(SPECIES_LEPISOSTEUS, B_OUTCOME_CAUGHT);
    EXPECT_EQ(Web_Get(index, WEB_SMALL_GAME), 0);
    EXPECT_EQ(Web_Get(index, WEB_HUNTERS), -WEB_DRIVE_OFF_COST - WEB_CATCH_COST);
    ResetWebs();
}

TEST("Fewer hunters: the shy animal shows, prey builds up, a big hunter moves in, then balance")
{
    s32 index = Web_GetIndex(MAP_STRATA_LEVEE);
    bool32 sawBoom = FALSE;
    u32 i;
    ResetWebs();
    Web_Set(index, WEB_HUNTERS, -WEB_LIMIT);
    EXPECT_EQ(Web_GetState(index), WEB_STATE_LULL);
    EXPECT_EQ(Web_GetVisitor(index), SPECIES_ORNITHOMIMUS);
    for (i = 0; i < 24 * WEB_STEPS_PER_TICK; i++)
    {
        Web_UpdateStepCounter();
        if (Web_GetState(index) == WEB_STATE_BOOM)
        {
            sawBoom = TRUE;
            EXPECT_EQ(Web_GetVisitor(index), SPECIES_DAKOTARAPTOR);
        }
    }
    EXPECT(sawBoom);
    EXPECT(Web_IsBalanced(index));
}

TEST("Every food web settles from any state")
{
    s32 small, big, hunters;
    s32 index = Web_GetIndex(MAP_STRATA_LEVEE);
    u32 i;
    for (small = -WEB_LIMIT; small <= WEB_LIMIT; small += 2)
    {
        for (big = -WEB_LIMIT; big <= WEB_LIMIT; big += 2)
        {
            for (hunters = -WEB_LIMIT; hunters <= WEB_LIMIT; hunters++)
            {
                ResetWebs();
                Web_Set(index, WEB_SMALL_GAME, small);
                Web_Set(index, WEB_PLANT_EATERS, big);
                Web_Set(index, WEB_HUNTERS, hunters);
                for (i = 0; i < 40; i++)
                {
                    gSaveBlock3Ptr->strataWebTicks++;
                    Web_Tick(index);
                }
                EXPECT(Web_IsBalanced(index));
            }
        }
    }
    ResetWebs();
}

TEST("Taking the prey thins the hunters")
{
    s32 index = Web_GetIndex(MAP_STRATA_LEVEE);
    u32 i;
    s32 lowest = 0;
    ResetWebs();
    Web_Set(index, WEB_SMALL_GAME, -WEB_LIMIT);
    Web_Set(index, WEB_PLANT_EATERS, -WEB_LIMIT);
    EXPECT_EQ(Web_GetState(index), WEB_STATE_LEAN);
    for (i = 0; i < 6 * WEB_STEPS_PER_TICK; i++)
    {
        Web_UpdateStepCounter();
        lowest = min(lowest, Web_Get(index, WEB_HUNTERS));
    }
    EXPECT_LT(lowest, 0);
    ResetWebs();
}

TEST("A thinned tier turns up less often but never disappears")
{
    s32 index = Web_GetIndex(MAP_STRATA_LEVEE);
    const struct WildPokemonInfo *info = LandInfo(MAP_STRATA_LEVEE);
    enum Species visitor;
    u32 i, hunters = 0, visitors = 0;
    u8 slot;

    ResetWebs();
    GoTo(MAP_STRATA_LEVEE);
    EXPECT(!Web_ChooseLandMon(info, &slot, &visitor)); // balance: the table as written
    Web_Set(index, WEB_HUNTERS, -WEB_LIMIT);
    EXPECT_EQ(Web_GetSlotWeight(index, SPECIES_ACHERORAPTOR, 5), 5);
    EXPECT_EQ(Web_GetSlotWeight(index, SPECIES_MESODMA, 5), 5 * (WEB_LIMIT + 1));
    for (i = 0; i < 600; i++)
    {
        EXPECT(Web_ChooseLandMon(info, &slot, &visitor));
        if (visitor != SPECIES_NONE)
        {
            EXPECT_EQ(visitor, SPECIES_ORNITHOMIMUS);
            visitors++;
            continue;
        }
        EXPECT_LT(slot, NUM_LAND_MONS_ENCOUNTER_SLOTS);
        if (Web_GetTier(info->wildPokemon[slot].species) == WEB_HUNTERS)
            hunters++;
    }
    EXPECT_GT(visitors, 600 / WEB_VISITOR_ODDS / 2);
    EXPECT_LT(visitors, 600 / WEB_VISITOR_ODDS * 2);
    EXPECT_GT(hunters, 0);
    ResetWebs();
}

TEST("Every food web line fits the field log")
{
    static const s8 sStates[][WEB_TIER_COUNT] =
    {
        { 0, 0, 0 }, { 0, 0, -3 }, { 2, 2, 0 }, { -2, -2, 0 }, { 0, 0, 3 }, { 1, 0, 0 },
    };
    u32 i, tier, state, seen = 0;
    s32 index = Web_GetIndex(MAP_STRATA_LEVEE);
    GoTo(MAP_STRATA_LEVEE);
    for (i = 0; i < ARRAY_COUNT(sStates); i++)
    {
        for (tier = 0; tier < WEB_TIER_COUNT; tier++)
            Web_Set(index, tier, sStates[i][tier]);
        state = Web_GetState(index);
        seen |= 1 << state;
        EXPECT(Web_GetLogText() != NULL);
        EXPECT_LE(GetStringWidth(FONT_NORMAL, Web_GetLogText(), 0), STORY_LOG_WIDTH_PX);
    }
    EXPECT_EQ(seen, (1 << WEB_STATE_COUNT) - 2); // every state but NONE
    ResetWebs();
    GoTo(MAP_STRATA_LEVEE_WINTER);
    EXPECT(Web_GetLogText() == NULL);
}

TEST("Fossil slots past the save flags are kept in SaveBlock3")
{
    s32 slot = Fossil_GetSlot(SPECIES_SMILODON);
    EXPECT_GE(slot, STRATA_FOSSIL_FLAG_COUNT);
    Fossil_ClearAll();
    EXPECT(!Fossil_Has(SPECIES_SMILODON));
    Fossil_Set(SPECIES_SMILODON);
    EXPECT(Fossil_Has(SPECIES_SMILODON));
    EXPECT(!Fossil_Has(SPECIES_MEGALONYX));
    EXPECT_EQ(Fossil_Count(), 1);
    EXPECT(!FlagGet(FLAG_STRATA_GENTLE_DEEP_TIME));
    Fossil_ClearAll();
    EXPECT_EQ(Fossil_Count(), 0);
}

TEST("Every trackway's maker lives in its era, and its gaits get longer and faster")
{
    u32 i, gait;
    for (i = 0; i < ARRAY_COUNT(sStrataTrackways); i++)
    {
        const struct StrataTrackway *track = &sStrataTrackways[i];
        EXPECT(Tracks_GetForMap(track->map) != NULL);
        EXPECT_EQ(Tracks_GetForMap(track->map)->species, track->species);
        EXPECT(IsAliveIn(track->species, Strata_GetMapInfo(track->map)->era));
        for (gait = GAIT_WALK + 1; gait < GAIT_COUNT; gait++)
        {
            EXPECT_GT(track->strideCm[gait], track->strideCm[gait - 1]);
            EXPECT_GT(track->speedKmh[gait], track->speedKmh[gait - 1]);
        }
    }
}

TEST("The approach that suits the gait finds the animal; the others lose it")
{
    u32 gait, approach;
    GoTo(MAP_STRATA_FERN_GLADE);
    for (gait = 0; gait < GAIT_COUNT; gait++)
    {
        for (approach = 0; approach < GAIT_COUNT; approach++)
        {
            VarSet(VAR_TEMP_D, gait + 1);
            gSpecialVar_0x8004 = approach;
            Strata_TracksApproach();
            EXPECT_EQ(gSpecialVar_0x8005, gait);
            EXPECT_EQ(gSpecialVar_Result, approach == gait);
            if (approach == gait)
                EXPECT_EQ(GetMonData(&gParties[B_TRAINER_OPPONENT_A][0], MON_DATA_SPECIES), SPECIES_TOROSAURUS);
        }
    }
    VarSet(VAR_TEMP_D, 0);
}
