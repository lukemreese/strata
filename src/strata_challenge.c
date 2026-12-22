#include "global.h"
#include "event_data.h"
#include "strata_challenge.h"
#include "constants/pokemon.h"
#include "constants/strata.h"
#include "constants/vars.h"

// STRICT: the highest level EXP can take an animal to, by act (0 = the present-day dig, before the
// first load). An act's cap is its boss's level; tools/strata/check.py compares the two.
static const u8 sActLevelCaps[] =
{
    20, // the dig
    20, // Hell Creek
    20, // the impact winter
    25, // Corral Bluffs
    31, // the Bighorn PETM
    34, // Green River
    39, // White River
    46, // Ashfall
    52, // the Ice Age
};

u32 Challenge_GetLevelCapForStory(u32 story)
{
    u32 act = story / 2; // STORY_IN_ACT(act) = act * 2, and STORY_ACT_DONE one more

    if (act >= ARRAY_COUNT(sActLevelCaps))
        return MAX_LEVEL;
    return sActLevelCaps[act];
}

u32 Challenge_GetLevelCap(void)
{
    if (gSaveBlock2Ptr->optionsChallenge != CHALLENGE_STRICT)
        return MAX_LEVEL;
    return Challenge_GetLevelCapForStory(VarGet(VAR_STRATA_STORY));
}

// Scripted wild fights and reviewers' animals. Ordinary wild animals are never scaled.
u32 Challenge_ScaleFoeLevel(u32 level)
{
    if (gSaveBlock2Ptr->optionsChallenge != CHALLENGE_RELAXED)
        return level;
    level = level * CHALLENGE_RELAXED_PERCENT / 100;
    return level < 2 ? 2 : level;
}
