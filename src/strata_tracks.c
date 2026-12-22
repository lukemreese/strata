#include "global.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "random.h"
#include "script_pokemon_util.h"
#include "strata_tracks.h"
#include "string_util.h"
#include "constants/event_objects.h"
#include "constants/items.h"
#include "constants/map_groups.h"
#include "constants/vars.h"

// Trackways. The three prints of a trail are objects sharing FLAG_TEMP_C, so a trail comes back
// on the next visit; its gait is rolled on the first print read and kept in VAR_TEMP_D (gait + 1).
// Nothing is saved. Scripts: data/scripts/strata_tracks.inc.

#include "data/strata_tracks.h"

const struct StrataTrackway *Tracks_GetForMap(u32 map)
{
    u32 i;
    for (i = 0; i < ARRAY_COUNT(sStrataTrackways); i++)
    {
        if (sStrataTrackways[i].map == map)
            return &sStrataTrackways[i];
    }
    return NULL;
}

static const struct StrataTrackway *GetCurrent(void)
{
    return Tracks_GetForMap((gSaveBlock1Ptr->location.mapGroup << 8) | gSaveBlock1Ptr->location.mapNum);
}

bool32 Tracks_ApproachWorks(enum StrataGait gait, u32 approach)
{
    return approach == gait;
}

static enum StrataGait GetGait(void)
{
    if (VarGet(VAR_TEMP_D) == 0)
        VarSet(VAR_TEMP_D, 1 + Random() % GAIT_COUNT);
    return VarGet(VAR_TEMP_D) - 1;
}

// "45 cm" or "2.4 m"
static void BufferLength(u8 *dest, u32 cm)
{
    if (cm < 100)
    {
        dest = ConvertIntToDecimalStringN(dest, cm, STR_CONV_MODE_LEFT_ALIGN, 2);
        StringCopy(dest, COMPOUND_STRING(" cm"));
        return;
    }
    cm = (cm + 5) / 10;
    dest = ConvertIntToDecimalStringN(dest, cm / 10, STR_CONV_MODE_LEFT_ALIGN, 2);
    dest = StringCopy(dest, COMPOUND_STRING("."));
    dest = ConvertIntToDecimalStringN(dest, cm % 10, STR_CONV_MODE_LEFT_ALIGN, 1);
    StringCopy(dest, COMPOUND_STRING(" m"));
}

// special Strata_TracksRead
// Input:  VAR_0x8004 = 0: size (STR_VAR_1 print, STR_VAR_2 hip height)
//                      1: gait (STR_VAR_1 stride, STR_VAR_2 speed in km/h)
// Output: VAR_RESULT = the gait (enum StrataGait)
void Strata_TracksRead(void)
{
    const struct StrataTrackway *track = GetCurrent();
    enum StrataGait gait;

    gSpecialVar_Result = 0;
    if (track == NULL)
        return;
    gait = GetGait();
    if (gSpecialVar_0x8004 == 0)
    {
        BufferLength(gStringVar1, track->printCm);
        BufferLength(gStringVar2, track->hipCm);
    }
    else
    {
        BufferLength(gStringVar1, track->strideCm[gait]);
        ConvertIntToDecimalStringN(gStringVar2, track->speedKmh[gait], STR_CONV_MODE_LEFT_ALIGN, 2);
    }
    gSpecialVar_Result = gait;
}

// special Strata_TracksApproach
// Input:  VAR_0x8004 = the approach chosen (TRACK_APPROACH_*)
// Output: VAR_RESULT = TRUE if it suits the gait: the animal is ready as the scripted wild
//         battle (dowildbattle), and STR_VAR_1 is its name
//         VAR_0x8005 = the gait
void Strata_TracksApproach(void)
{
    const struct StrataTrackway *track = GetCurrent();

    gSpecialVar_Result = FALSE;
    if (track == NULL)
        return;
    gSpecialVar_0x8005 = GetGait();
    if (!Tracks_ApproachWorks(gSpecialVar_0x8005, gSpecialVar_0x8004))
        return;
    CreateScriptedWildMon(track->species, track->level, ITEM_NONE);
    StringCopy(gStringVar1, GetSpeciesName(track->species));
    gSpecialVar_Result = TRUE;
}

// special Strata_TracksClear
// Takes the trail's prints off the map (their scripts are Strata_EventScript_Track1..3).
void Strata_TracksClear(void)
{
    u32 i;
    for (i = 0; i < OBJECT_EVENTS_COUNT; i++)
    {
        if (gObjectEvents[i].active && gObjectEvents[i].graphicsId == OBJ_EVENT_GFX_STRATA_TRACKS)
            RemoveObjectEvent(&gObjectEvents[i]);
    }
}
