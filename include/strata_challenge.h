#ifndef GUARD_STRATA_CHALLENGE_H
#define GUARD_STRATA_CHALLENGE_H

// How hard the game pushes back (OPTION > CHALLENGE). It can be changed at any time.
//   RELAXED  bosses and reviewers' animals are lower level
//   NORMAL   the game as balanced (tools/strata/balance.py)
//   STRICT   animals stop gaining EXP at the level of the current act's boss
enum StrataChallenge
{
    CHALLENGE_NORMAL, // 0: a new or old save starts here
    CHALLENGE_STRICT,
    CHALLENGE_RELAXED,
    CHALLENGE_COUNT,
};

#define CHALLENGE_RELAXED_PERCENT 88 // of a boss's or reviewer's level

u32 Challenge_GetLevelCapForStory(u32 story);
u32 Challenge_GetLevelCap(void);
u32 Challenge_ScaleFoeLevel(u32 level);

#endif // GUARD_STRATA_CHALLENGE_H
