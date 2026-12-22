#include "global.h"
#include "pokedex.h"
#include "pokemon_storage_system.h"
#include "test/test.h"

// If you would like to ensure save compatibility, update the values below with those for your hack. You can find these through the debug menu.
// Please note that this simple check is not 100% foolproof, but should be able to catch most unintended shifts.
#define T_SAVEBLOCK1_SIZE 15604 // Strata: dexSeen/dexCaught hold 151 species past the stock ones
#define T_SAVEBLOCK2_SIZE 3884
#define T_SAVEBLOCK3_SIZE 180 // Strata: fossil slots, food webs, contracts, the column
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

TEST("Seen and caught flags keep to their own species")
{
    static const u16 sEdges[] = { 1, 8, 9, NATIONAL_DEX_COUNT };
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
