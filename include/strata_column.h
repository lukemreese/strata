#ifndef GUARD_STRATA_COLUMN_H
#define GUARD_STRATA_COLUMN_H

#include "constants/strata.h"

// Reading a second column: after the ending, the rig can start the climb again in a column whose
// later climate went another way. A labelled what-if, not the record (docs/strata_design.md 7.16).
// Which column it is: SaveBlock3 strataColumn, COLUMN_* in constants/strata.h.

u32 Column_Get(void);
bool32 Column_SparesInEra(enum Species species, enum StrataEra era);
u32 Column_GetHabitatGain(enum SelectionPressure habitat, enum StrataEra era);
u32 Column_GetHeat(u32 heat, enum StrataEra era);
bool32 Column_InitNewGame(void);

void Strata_StartColumn(void);
void Strata_GetColumn(void);

#endif // GUARD_STRATA_COLUMN_H
