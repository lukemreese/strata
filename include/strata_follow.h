#ifndef GUARD_STRATA_FOLLOW_H
#define GUARD_STRATA_FOLLOW_H

// The lead animal walks behind the player (OW_FOLLOWERS_ENABLED). Talking to it says what it is
// getting used to, so the player can see selection pressure working without opening a menu.

bool32 Follow_CanWalk(enum Species species);
const u8 *Follow_GetText(struct Pokemon *mon);

void Strata_FollowerLook(void);

#endif // GUARD_STRATA_FOLLOW_H
