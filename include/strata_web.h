#ifndef GUARD_STRATA_WEB_H
#define GUARD_STRATA_WEB_H

#include "constants/species.h"

// Living food webs: each wild map keeps a small balance between its small game, its big
// plant-eaters and its hunters. What the player catches or drives off tips it, and it finds
// its way back as they walk. See src/strata_web.c.

enum StrataWebTier
{
    WEB_SMALL_GAME,   // under 10 kg, and not a hunter
    WEB_PLANT_EATERS, // the rest
    WEB_HUNTERS,      // carnivores of 750 g and up (smaller ones hunt insects: small game)
    WEB_TIER_COUNT,
};

// How far a tier is from its usual numbers: -WEB_LIMIT (nearly gone) .. +WEB_LIMIT. 0 is balance.
#define WEB_LIMIT          4
#define WEB_CATCH_COST     2   // an animal caught is out of the web
#define WEB_DRIVE_OFF_COST 1   // one driven off comes back sooner
#define WEB_STEPS_PER_TICK 96
#define WEB_LULL          -2   // hunters at or below this: the map's shy animal shows itself
#define WEB_BOOM           2   // small game + plant-eaters at or above this: its big hunter moves in
#define WEB_VISITOR_ODDS   6   // one encounter in this many is the visitor, while the state lasts

enum StrataWebState
{
    WEB_STATE_NONE,     // no web here
    WEB_STATE_BALANCED,
    WEB_STATE_LULL,
    WEB_STATE_BOOM,
    WEB_STATE_LEAN,     // too little prey: the hunters will thin out next
    WEB_STATE_HUNTED,   // many hunters: prey keeps out of sight
    WEB_STATE_SETTLING,
    WEB_STATE_COUNT,
};

// Generated from the `web=` keys in tools/strata/maps/ (src/data/strata_webs.h).
struct StrataWeb
{
    u16 map;
    u16 lull;
    u16 boom;
};

struct WildPokemonInfo;

enum StrataWebTier Web_GetTier(enum Species species);
s32 Web_GetIndex(u32 map);
s32 Web_GetCurrentIndex(void);
s32 Web_Get(u32 index, enum StrataWebTier tier);
void Web_Set(u32 index, enum StrataWebTier tier, s32 value);
void Web_Tick(u32 index);
bool32 Web_IsBalanced(u32 index);
enum StrataWebState Web_GetState(u32 index);
enum Species Web_GetVisitor(u32 index);
u32 Web_GetSlotWeight(u32 index, enum Species species, u32 baseRate);
const u8 *Web_GetLogText(void);

void Web_UpdateStepCounter(void);
void Web_OnWildBattleEnd(enum Species species, u32 outcome);
bool32 Web_ChooseLandMon(const struct WildPokemonInfo *info, u8 *slot, enum Species *visitor);

#endif // GUARD_STRATA_WEB_H
