#include "global.h"
#include "overworld.h"
#include "region_map.h"
#include "strata_map.h"
#include "string_util.h"
#include "strings.h"
#include "text.h"
#include "test/test.h"
#include "constants/map_groups.h"
#include "constants/region_map_sections.h"
#include "constants/strata.h"
#include "../src/data/strata_map_eras.h"

// The region map of the West (tools/strata/gen_region_map.py, REGION_MAP_WEST in
// src/region_map.c), opened from the wall map in the Field Station.

#define NAME_WINDOW_WIDTH (12 * 8)  // WIN_MAPSEC_NAME in src/field_region_map.c
#define TITLE_WINDOW_WIDTH (7 * 8)  // WIN_TITLE
#define CURSOR_X_MIN 1              // MAPCURSOR_X_MIN, MAPCURSOR_Y_MIN in src/region_map.c
#define CURSOR_Y_MIN 2

extern const u8 StrataFieldStation_Text_WallMap[];

static u32 SectionOfMap(u32 map)
{
    return Overworld_GetMapHeaderByGroupAndId(MAP_GROUP(map), MAP_NUM(map))->regionMapSectionId;
}

// The section named by the cell that a section's player icon stands on.
static u32 LabelOfSection(u32 section)
{
    gMapHeader.regionMapSectionId = MAPSEC_STRATA_FIELD_CAMP;
    return GetRegionMapSecIdAt(gRegionMapEntries[section].x + CURSOR_X_MIN, gRegionMapEntries[section].y + CURSOR_Y_MIN);
}

TEST("Region map: every Strata map stands on a named cell of the West")
{
    u32 i, section, label;
    u32 map = 0;

    for (i = 0; i < ARRAY_COUNT(sStrataMapInfo); i++)
        PARAMETRIZE { map = sStrataMapInfo[i].map; }

    section = SectionOfMap(map);
    EXPECT_EQ(GetRegionMapType(section), REGION_MAP_WEST);
    label = LabelOfSection(section);
    EXPECT_NE(label, MAPSEC_NONE);
    EXPECT_EQ(GetRegionMapType(label), REGION_MAP_WEST);
}

TEST("Region map: every act has a marker, and only Acts 1 and 2 share the camp's")
{
    u32 i, section, era = 0;
    bool32 own = FALSE, marked = FALSE;

    for (i = ERA_HELL_CREEK; i <= ERA_EPILOGUE; i++)
        PARAMETRIZE { era = i; }

    for (i = 0; i < ARRAY_COUNT(sStrataMapInfo); i++)
    {
        if (sStrataMapInfo[i].era != era)
            continue;
        section = SectionOfMap(sStrataMapInfo[i].map);
        if (LabelOfSection(section) != MAPSEC_NONE)
            marked = TRUE;
        if (LabelOfSection(section) == section)
            own = TRUE;
    }
    EXPECT(marked);
    EXPECT_EQ(own, era != ERA_HELL_CREEK && era != ERA_IMPACT_WINTER);
}

TEST("Region map: every name fits its buffer and the name window")
{
    u32 section = 0, i;

    for (i = MAPSEC_STRATA_FIELD_CAMP; i < MAPSEC_NONE; i++)
        PARAMETRIZE { section = i; }

    const u8 *name = gRegionMapEntries[section].name;
    struct RegionMap *map = NULL;
    EXPECT_LT(StringLength(name), sizeof(map->mapSecName));
    EXPECT_LE(GetStringWidth(GetFontIdToFit(name, FONT_NORMAL, 0, NAME_WINDOW_WIDTH), name, 0), NAME_WINDOW_WIDTH);
    // The names the cursor shows are set in the normal font.
    if (LabelOfSection(section) == section)
        EXPECT_LE(GetStringWidth(FONT_NORMAL, name, 0), NAME_WINDOW_WIDTH);
}

TEST("Region map: the station's wall map shows the Hell Creek camp")
{
    u32 section = SectionOfMap(MAP_STRATA_FIELD_STATION);

    EXPECT_EQ(section, MAPSEC_STRATA_FIELD_CAMP);
    EXPECT_EQ(LabelOfSection(section), MAPSEC_STRATA_FIELD_CAMP);
    EXPECT_LE(GetStringWidth(FONT_NORMAL, gText_Hoenn, 0), TITLE_WINDOW_WIDTH);
    EXPECT_LE(GetStringWidth(FONT_NORMAL, StrataFieldStation_Text_WallMap, 0), 208);
}
