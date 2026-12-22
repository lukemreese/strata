#include "global.h"
#include "event_data.h"
#include "main.h"
#include "new_game.h"
#include "overworld.h"
#include "strata_column.h"
#include "constants/maps.h"
#include "constants/species.h"
#include "constants/strata.h"

// The columns part ways at White River, where the record itself turns cooler and drier.
#define COLUMN_SPLIT_ERA ERA_WHITE_RIVER

static EWRAM_DATA u8 sPendingColumn = COLUMN_RECORD; // set for the one new game that starts it

// Lineages the record loses that this column keeps. Only the losses usually tied to the climate
// or cover the column changes; in both cases the real causes are argued over, and the text says so.
struct ColumnSurvivor
{
    u16 species;
    u8 column;
    u8 era;
};

static const struct ColumnSurvivor sSurvivors[] =
{
    // Cold and dry: the mammoth steppe never breaks up.
    { SPECIES_MAMMUTHUS,  COLUMN_COLD, ERA_EPILOGUE },
    { SPECIES_CAMELOPS,   COLUMN_COLD, ERA_EPILOGUE },
    { SPECIES_BOOTHERIUM, COLUMN_COLD, ERA_EPILOGUE },
    { SPECIES_PANTHERA,   COLUMN_COLD, ERA_EPILOGUE },
    { SPECIES_AENOCYON,   COLUMN_COLD, ERA_EPILOGUE },
    // Wet and green: woodland never gives way to open grass, and its browsers stay.
    { SPECIES_HYPOHIPPUS,  COLUMN_GREEN, ERA_TRAP_CAVE },
    { SPECIES_AEPYCAMELUS, COLUMN_GREEN, ERA_TRAP_CAVE },
    { SPECIES_TAPIRUS,     COLUMN_GREEN, ERA_TRAP_CAVE },
    { SPECIES_GOMPHOTHERE, COLUMN_GREEN, ERA_TRAP_CAVE },
    { SPECIES_MAMMUT,      COLUMN_GREEN, ERA_EPILOGUE },
    { SPECIES_CASTOROIDES, COLUMN_GREEN, ERA_EPILOGUE },
};

u32 Column_Get(void)
{
    return gSaveBlock3Ptr->strataColumn;
}

bool32 Column_SparesInEra(enum Species species, enum StrataEra era)
{
    u32 i;

    if (Column_Get() == COLUMN_RECORD)
        return FALSE;
    for (i = 0; i < ARRAY_COUNT(sSurvivors); i++)
    {
        if (sSurvivors[i].species == species && sSurvivors[i].era == era && sSurvivors[i].column == Column_Get())
            return TRUE;
    }
    return FALSE;
}

// Points a selection tick gives for the ground the player is on.
u32 Column_GetHabitatGain(enum SelectionPressure habitat, enum StrataEra era)
{
    if (era < COLUMN_SPLIT_ERA)
        return 1;
    switch (Column_Get())
    {
    case COLUMN_COLD:
        return habitat == PRESSURE_OPEN ? 2 : 1;
    case COLUMN_GREEN:
        return habitat == PRESSURE_FOREST || habitat == PRESSURE_WATER ? 2 : 1;
    default:
        return 1;
    }
}

u32 Column_GetHeat(u32 heat, enum StrataEra era)
{
    if (Column_Get() == COLUMN_GREEN && era >= COLUMN_SPLIT_ERA && era < ERA_COUNT)
        return heat + 1;
    return heat;
}

// special Strata_GetColumn. Output: VAR_RESULT = COLUMN_*.
void Strata_GetColumn(void)
{
    gSpecialVar_Result = Column_Get();
}

// special Strata_StartColumn. Input: VAR_0x8004 = the column. The script fades to black first.
void Strata_StartColumn(void)
{
    sPendingColumn = gSpecialVar_0x8004;
    CleanupOverworldWindowsAndTilemaps();
    gMain.state = 0;
    SetMainCallback2(CB2_NewGame);
}

// Called by CB2_NewGame. A second climb is a new game that keeps the Codex, the player and their
// options, skips the drive in, and starts at the Field Station (whose intro runs at story 0).
// Returns FALSE for an ordinary new game.
bool32 Column_InitNewGame(void)
{
    u8 seen[NUM_DEX_FLAG_BYTES], caught[NUM_DEX_FLAG_BYTES];
    u32 column = sPendingColumn;

    sPendingColumn = COLUMN_RECORD;
    if (column == COLUMN_RECORD)
    {
        NewGameInitData();
        return FALSE;
    }
    memcpy(seen, gSaveBlock1Ptr->dexSeen, sizeof(seen));
    memcpy(caught, gSaveBlock1Ptr->dexCaught, sizeof(caught));
    NewGameInitData();
    memcpy(gSaveBlock1Ptr->dexSeen, seen, sizeof(seen));
    memcpy(gSaveBlock1Ptr->dexCaught, caught, sizeof(caught));
    gSaveBlock3Ptr->strataColumn = column;
    SetWarpDestination(MAP_GROUP(MAP_STRATA_FIELD_STATION), MAP_NUM(MAP_STRATA_FIELD_STATION), WARP_ID_NONE, 6, 11);
    WarpIntoMap();
    return TRUE;
}
