#ifndef GUARD_STRATA_TRACKS_H
#define GUARD_STRATA_TRACKS_H

#include "constants/species.h"

// Trackways: a line of prints in one map of most acts. Reading them gives the maker's size,
// then its gait and speed, then a choice of approach. See src/strata_tracks.c.

enum StrataGait
{
    GAIT_WALK,  // at ease
    GAIT_TROT,  // on its way somewhere
    GAIT_RUN,   // frightened, or hunting
    GAIT_COUNT,
};

// The approach menu's rows. Each suits one gait, in the same order.
#define TRACK_APPROACH_WAIT   GAIT_WALK
#define TRACK_APPROACH_AHEAD  GAIT_TROT
#define TRACK_APPROACH_TRAIL  GAIT_RUN

// Generated from the `track=` keys in tools/strata/maps/ (src/data/strata_webs.h's sibling,
// src/data/strata_tracks.h). Strides and speeds come from gen_maps.py (Alexander 1976).
struct StrataTrackway
{
    u16 map;
    u16 species;
    u8 level;
    u16 printCm;
    u16 hipCm;
    u16 strideCm[GAIT_COUNT];
    u8 speedKmh[GAIT_COUNT];
};

const struct StrataTrackway *Tracks_GetForMap(u32 map);
bool32 Tracks_ApproachWorks(enum StrataGait gait, u32 approach);

void Strata_TracksRead(void);
void Strata_TracksApproach(void);
void Strata_TracksClear(void);

#endif // GUARD_STRATA_TRACKS_H
