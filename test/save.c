#include "global.h"
#include "pokedex.h"
#include "pokemon_storage_system.h"
#include "test/test.h"

// If you would like to ensure save compatibility, update the values below with those for your hack. You can find these through the debug menu.
// Please note that this simple check is not 100% foolproof, but should be able to catch most unintended shifts.
#define T_SAVEBLOCK1_SIZE 15588 // Strata: +29 Pokedex entries, then +4 bytes of dexSeen/dexCaught for C1's 17 species
#define T_SAVEBLOCK2_SIZE 3884
// SaveBlock3 only ever grows at its end: what is there keeps its place, and older saves hold 0 in
// the new bytes (the save sectors are zeroed before writing). Strata: 4, then +184 for fossil slots
// 64-127, food webs and the dex flags past SaveBlock1's.
#define T_SAVEBLOCK3_SIZE 188
#define T_POKEMONSTORAGE_SIZE 34144

TEST("SaveBlock1 is backwards compatible")
{
    EXPECT_EQ(sizeof(struct SaveBlock1), T_SAVEBLOCK1_SIZE);
}

TEST("SaveBlock2 is backwards compatible")
{
    EXPECT_EQ(sizeof(struct SaveBlock2), T_SAVEBLOCK2_SIZE);
}

TEST("SaveBlock3 is backwards compatible")
{
    EXPECT_EQ(sizeof(struct SaveBlock3), T_SAVEBLOCK3_SIZE);
}

TEST("SaveBlock3 keeps its older fields in place")
{
    EXPECT_EQ(offsetof(struct SaveBlock3, dexNavChain), 0);
}

TEST("Seen and caught flags work on both sides of the SaveBlock1 limit")
{
    static const u16 sEdges[] = { NUM_DEX_FLAG_BYTES_SAVEBLOCK1 * 8, NUM_DEX_FLAG_BYTES_SAVEBLOCK1 * 8 + 1, NATIONAL_DEX_COUNT };
    u32 i, j;
    for (i = 0; i < ARRAY_COUNT(sEdges); i++)
    {
        ClearPokedexFlags();
        GetSetPokedexFlag(sEdges[i], FLAG_SET_CAUGHT);
        for (j = 1; j <= NATIONAL_DEX_COUNT; j++)
        {
            EXPECT_EQ(GetSetPokedexFlag(j, FLAG_GET_CAUGHT), j == sEdges[i]);
            EXPECT(!GetSetPokedexFlag(j, FLAG_GET_SEEN));
        }
    }
    ClearPokedexFlags();
}

TEST("PokemonStorage is backwards compatible")
{
    EXPECT_EQ(sizeof(struct PokemonStorage), T_POKEMONSTORAGE_SIZE);
}

#undef T_SAVEBLOCK1_SIZE
#undef T_SAVEBLOCK2_SIZE
#undef T_SAVEBLOCK3_SIZE
#undef T_POKEMONSTORAGE_SIZE
