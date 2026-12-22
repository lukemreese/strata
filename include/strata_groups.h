#ifndef GUARD_STRATA_GROUPS_H
#define GUARD_STRATA_GROUPS_H

#include "gba/types.h"
#include "constants/species.h"

// Herds and packs: some wild animals are met two at a time and fight as a group, until one of
// them is driven off or caught. Which, and on what evidence: `group=` in
// tools/strata/roster/evidence.py. See docs/strata_design.md 7.15.
enum StrataGroupKind
{
    GROUP_NONE,
    GROUP_HERD, // closes ranks: takes less damage while both stand
    GROUP_PACK, // flanks: hits harder while both stand
};

enum StrataGroupBasis
{
    GROUP_STRONG,  // living, or found dead together
    GROUP_DEBATED, // met in groups less often
};

struct StrataGroup
{
    u16 species;
    u8 kind;
    u8 basis;
};

#define GROUP_ODDS_STRONG    40 // percent of meetings that are with a group
#define GROUP_ODDS_DEBATED   15
#define GROUP_YOUNGER_LEVELS 3  // the second animal is this much lower

const struct StrataGroup *Group_Get(enum Species species);
bool32 Group_TryStartBattle(void);
void Group_OnBattleEnd(void);
enum StrataGroupKind Group_GetActiveKind(void);
enum StrataGroupKind Group_GetBattlerKind(u32 battler);

// Open ground: a wild map with no cover to walk through, where the animals are simply out in view.
bool32 Roam_IsOpenGround(void);

#endif // GUARD_STRATA_GROUPS_H
