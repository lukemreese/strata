#ifndef GUARD_STRATA_CONTRACTS_H
#define GUARD_STRATA_CONTRACTS_H

#include "constants/species.h"
#include "constants/items.h"

// Field contracts: optional jobs, two an act, read, taken and filed in the notebook
// (START > NOTES, src/strata_notebook.c). Each one asks for planning with a system the game
// already has: the food webs, the selection pressures, or the animals of one map.
// None can be failed, but a layer's contracts close when the next layer is loaded.

enum StrataContractKind
{
    CONTRACT_WEB,      // bring a tier of `map`'s food web to `goal` (it starts out of balance)
    CONTRACT_PRESSURE, // a TEAM animal with at least `goal` of a pressure
    CONTRACT_DESCENT,  // the rig turns one of the player's lineages into `target`
    CONTRACT_SURVEY,   // every wild land animal of `map` seen
};

enum StrataContractStatus
{
    CONTRACT_OPEN,
    CONTRACT_TAKEN,
    CONTRACT_MET,
    CONTRACT_FILED,
};

struct StrataContract
{
    const u8 *title;
    const u8 *brief; // two lines
    u8 act;          // offered during this act and until the next load
    u8 kind;
    u16 target;      // CONTRACT_WEB: enum StrataWebTier; _PRESSURE: enum SelectionPressure; _DESCENT: species
    u16 map;         // _WEB, _SURVEY
    s16 goal;
    s8 start[3];     // _WEB: the web when the contract is taken, by tier
    u8 count;        // of `item`
    u16 item;
    u16 money;
};

#define CONTRACT_STEPS_PER_CHECK 16

extern const struct StrataContract gStrataContracts[];
u32 Contract_GetCount(void);
u32 Contract_CurrentAct(void);
enum StrataContractStatus Contract_GetStatus(u32 id);
bool32 Contract_IsListed(u32 id);
void Contract_Take(u32 id);
bool32 Contract_File(u32 id);
s32 Contract_GetProgress(u32 id, s32 *goal);
bool32 Contract_Check(void);
void Contract_OnDescent(enum Species species);
bool32 Contract_UpdateStepCounter(void);
void Contract_ResetAll(void);

// The wild animals of the current map, for the notebook's list and the surveys.
struct WildListEntry
{
    u16 species;
    bool8 inWater;
};
#define WILD_LIST_MAX 24
u32 WildList_Build(u32 map, struct WildListEntry *list, bool32 landOnly);

#endif // GUARD_STRATA_CONTRACTS_H
