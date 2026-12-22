#include "global.h"
#include "bg.h"
#include "event_data.h"
#include "gpu_regs.h"
#include "item.h"
#include "main.h"
#include "malloc.h"
#include "menu.h"
#include "menu_helpers.h"
#include "overworld.h"
#include "palette.h"
#include "pokedex.h"
#include "region_map.h"
#include "scanline_effect.h"
#include "sound.h"
#include "sprite.h"
#include "strata_column.h"
#include "strata_contracts.h"
#include "strata_forecast.h"
#include "strata_notebook.h"
#include "strata_web.h"
#include "string_util.h"
#include "task.h"
#include "text.h"
#include "window.h"
#include "constants/rgb.h"
#include "constants/songs.h"

// The field notebook (START > NOTES), two pages turned with Left/Right:
//   SEEN HERE   the wild animals of this map: names once seen, a filled box once in the Codex,
//               a gap for each one still to find, and how the food web stands
//   CONTRACTS   the act's field contracts (src/strata_contracts.c); A takes or files one

enum { PAGE_SEEN, PAGE_CONTRACTS, PAGE_COUNT };

enum
{
    COLOR_BG = 1, // 1-5 follow the standard text palette
    COLOR_TEXT,
    COLOR_SHADOW,
    COLOR_RED,
    COLOR_LIGHT_RED,
    COLOR_WATER,
    COLOR_FAINT,
    COLOR_CURSOR,
    COLOR_DONE,
    COLOR_RULE,
    COLOR_BAND = 13,
    COLOR_WHITE,
};

static const u16 sNotebookPalette[16] =
{
    [COLOR_BG]        = RGB(31, 30, 26),
    [COLOR_TEXT]      = RGB(7, 6, 5),
    [COLOR_SHADOW]    = RGB(24, 22, 17),
    [COLOR_RED]       = RGB(25, 4, 4),
    [COLOR_LIGHT_RED] = RGB(30, 20, 18),
    [COLOR_WATER]     = RGB(4, 11, 23),
    [COLOR_FAINT]     = RGB(18, 17, 14),
    [COLOR_CURSOR]    = RGB(29, 25, 15),
    [COLOR_DONE]      = RGB(5, 15, 7),
    [COLOR_RULE]      = RGB(25, 23, 18),
    [COLOR_BAND]      = RGB(9, 7, 4),
    [COLOR_WHITE]     = RGB(31, 31, 31),
};

static const u8 sColorsText[]   = { COLOR_BG, COLOR_TEXT, COLOR_SHADOW };
static const u8 sColorsWater[]  = { COLOR_BG, COLOR_WATER, COLOR_SHADOW };
static const u8 sColorsFaint[]  = { COLOR_BG, COLOR_FAINT, COLOR_SHADOW };
static const u8 sColorsDone[]   = { COLOR_BG, COLOR_DONE, COLOR_SHADOW };
static const u8 sColorsBand[]   = { COLOR_BAND, COLOR_WHITE, COLOR_TEXT };
static const u8 sColorsCursor[] = { COLOR_CURSOR, COLOR_TEXT, COLOR_SHADOW };

#define BAND_HEIGHT    18
#define LIST_TOP       22
#define LIST_ROWS      8
#define LIST_ROW_H     13
#define LIST_COL_W     78
#define FOOT_TOP       144
#define SEEN_FOOT_TOP  130 // two lines
#define ROW_H          16
#define MAX_LISTED     4
#define DETAIL_TOP     (LIST_TOP + MAX_LISTED * ROW_H + 2)
#define TEXT_SIZE      96

struct Notebook
{
    void (*exitCallback)(void);
    u8 page;
    u8 cursor;
    u8 listed[MAX_LISTED];
    u8 listedCount;
    bool8 bagFull;
    u8 tilemap[BG_SCREEN_SIZE] ALIGNED(4);
};

static EWRAM_DATA struct Notebook *sNotebook = NULL;
static EWRAM_DATA u8 sLastPage = 0; // the page the player left it on

static const struct BgTemplate sBgTemplates[] =
{
    { .bg = 0, .charBaseIndex = 0, .mapBaseIndex = 31, .screenSize = 0, .paletteMode = 0, .priority = 0, .baseTile = 0 },
};

static const struct WindowTemplate sWindowTemplates[] =
{
    { .bg = 0, .tilemapLeft = 0, .tilemapTop = 0, .width = DISPLAY_TILE_WIDTH, .height = DISPLAY_TILE_HEIGHT, .paletteNum = 15, .baseBlock = 1 },
    DUMMY_WIN_TEMPLATE,
};

static const u8 *const sTierNames[WEB_TIER_COUNT] =
{
    [WEB_SMALL_GAME]   = COMPOUND_STRING("Small game: "),
    [WEB_PLANT_EATERS] = COMPOUND_STRING("Plant-eaters: "),
    [WEB_HUNTERS]      = COMPOUND_STRING("Hunters: "),
};

static void CB2_InitNotebook(void);
static void Task_Notebook(u8 taskId);
static void Task_NotebookExit(u8 taskId);

static void Print(const u8 *str, u32 x, u32 y, const u8 *colors, u32 width)
{
    AddTextPrinterParameterized3(0, Forecast_FitFont(str, width), x, y, colors, TEXT_SKIP_DRAW, str);
}

// Each line of `str` 13 pixels under the last, in the widest font it fits.
static void PrintLines(const u8 *str, u32 x, u32 y, u32 width)
{
    u8 buffer[TEXT_SIZE];
    u32 i, start = 0;

    for (i = 0; ; i++)
    {
        if (str[i] != CHAR_NEWLINE && str[i] != EOS)
            continue;
        memcpy(buffer, &str[start], i - start);
        buffer[i - start] = EOS;
        Print(buffer, x, y, sColorsText, width);
        y += 13;
        start = i + 1;
        if (str[i] == EOS)
            return;
    }
}

static u8 *AppendInt(u8 *dest, s32 value, bool32 sign)
{
    if (value < 0)
        dest = StringCopy(dest, COMPOUND_STRING("-"));
    else if (sign && value > 0)
        dest = StringCopy(dest, COMPOUND_STRING("+"));
    return ConvertIntToDecimalStringN(dest, abs(value), STR_CONV_MODE_LEFT_ALIGN, 5);
}

static void DrawBand(const u8 *title, const u8 *right)
{
    FillWindowPixelRect(0, PIXEL_FILL(COLOR_BAND), 0, 0, DISPLAY_WIDTH, BAND_HEIGHT);
    Print(title, 6, 1, sColorsBand, 150);
    Print(right, DISPLAY_WIDTH - 6 - GetStringWidth(FONT_NARROW, right, 0), 1, sColorsBand, GetStringWidth(FONT_NARROW, right, 0));
}

static void DrawSeenPage(void)
{
    struct WildListEntry list[WILD_LIST_MAX];
    u32 map = (gSaveBlock1Ptr->location.mapGroup << 8) | gSaveBlock1Ptr->location.mapNum;
    u32 i, seen = 0, count = WildList_Build(map, list, FALSE);
    const u8 *web = Web_GetLogText();
    u8 buffer[TEXT_SIZE], *end;

    for (i = 0; i < count; i++)
    {
        u32 dex = SpeciesToNationalPokedexNum(list[i].species);
        bool32 isSeen = GetSetPokedexFlag(dex, FLAG_GET_SEEN);
        u32 x = 4 + (i / LIST_ROWS) * LIST_COL_W, y = LIST_TOP + (i % LIST_ROWS) * LIST_ROW_H;

        // A box: filled once the animal is in the Codex.
        FillWindowPixelRect(0, PIXEL_FILL(isSeen ? COLOR_TEXT : COLOR_FAINT), x, y + 4, 7, 7);
        if (!GetSetPokedexFlag(dex, FLAG_GET_CAUGHT))
            FillWindowPixelRect(0, PIXEL_FILL(COLOR_BG), x + 1, y + 5, 5, 5);
        if (isSeen)
        {
            seen++;
            Print(GetSpeciesName(list[i].species), x + 10, y, list[i].inWater ? sColorsWater : sColorsText, LIST_COL_W - 12);
        }
        else
        {
            Print(list[i].inWater ? COMPOUND_STRING("? in water") : COMPOUND_STRING("? on land"), x + 10, y, sColorsFaint, LIST_COL_W - 12);
        }
    }

    GetMapNameGeneric(buffer, gMapHeader.regionMapSectionId);
    end = AppendInt(gStringVar4, seen, FALSE);
    end = StringCopy(end, COMPOUND_STRING("/"));
    end = AppendInt(end, count, FALSE);
    StringCopy(end, COMPOUND_STRING(" seen"));
    DrawBand(buffer, count == 0 ? COMPOUND_STRING("SEEN HERE") : gStringVar4);
    if (count == 0)
        Print(COMPOUND_STRING("No wild animals live here."), 8, LIST_TOP + 4, sColorsText, DISPLAY_WIDTH - 16);

    FillWindowPixelRect(0, PIXEL_FILL(COLOR_RULE), 0, SEEN_FOOT_TOP - 1, DISPLAY_WIDTH, 1);
    if (web != NULL)
        PrintLines(web, 6, SEEN_FOOT_TOP, 164);
    Print(COMPOUND_STRING("CONTRACTS {RIGHT_ARROW}"), 174, FOOT_TOP, sColorsText, 64);
}

static void DrawContractDetail(u32 id)
{
    const struct StrataContract *contract = &gStrataContracts[id];
    enum StrataContractStatus status = Contract_GetStatus(id);
    u8 buffer[TEXT_SIZE], *end;
    u32 y = DETAIL_TOP;
    s32 now, goal;

    FillWindowPixelRect(0, PIXEL_FILL(COLOR_RULE), 0, y - 2, DISPLAY_WIDTH, 1);
    PrintLines(contract->brief, 6, y, DISPLAY_WIDTH - 12);

    end = StringCopy(buffer, COMPOUND_STRING("Pays: "));
    end = AppendInt(end, contract->count, FALSE);
    end = StringCopy(end, COMPOUND_STRING(" "));
    end = CopyItemNameHandlePlural(contract->item, end, contract->count);
    end = StringCopy(end, COMPOUND_STRING(" and ¥"));
    AppendInt(end, contract->money, FALSE);
    Print(buffer, 6, y + 27, sColorsText, DISPLAY_WIDTH - 12);

    if (status == CONTRACT_TAKEN)
    {
        now = Contract_GetProgress(id, &goal);
        switch (contract->kind)
        {
        case CONTRACT_WEB:
            end = StringCopy(buffer, sTierNames[contract->target]);
            end = AppendInt(end, now, TRUE);
            end = StringCopy(end, COMPOUND_STRING(" now, "));
            end = AppendInt(end, goal, TRUE);
            StringCopy(end, COMPOUND_STRING(" needed"));
            break;
        case CONTRACT_DESCENT:
            StringCopy(buffer, COMPOUND_STRING("Decided at the next load. See TEAM > LINEAGE."));
            break;
        default:
            end = AppendInt(StringCopy(buffer, COMPOUND_STRING("So far: ")), now, FALSE);
            AppendInt(StringCopy(end, COMPOUND_STRING(" of ")), goal, FALSE);
            break;
        }
        Print(buffer, 6, y + 40, sColorsDone, DISPLAY_WIDTH - 12);
    }
}

static void DrawContractsPage(void)
{
    static const u8 *const sStatusTexts[] =
    {
        [CONTRACT_OPEN]  = COMPOUND_STRING("open"),
        [CONTRACT_TAKEN] = COMPOUND_STRING("taken"),
        [CONTRACT_MET]   = COMPOUND_STRING("DONE"),
        [CONTRACT_FILED] = COMPOUND_STRING("filed"),
    };
    const u8 *hint = NULL;
    u32 i, filed = 0;
    u8 buffer[16], *end;

    for (i = 0; i < Contract_GetCount(); i++)
        filed += Contract_GetStatus(i) == CONTRACT_FILED;
    end = AppendInt(buffer, filed, FALSE);
    StringCopy(end, COMPOUND_STRING(" filed"));
    DrawBand(Column_Get() == COLUMN_COLD ? COMPOUND_STRING("CONTRACTS, cold column")
           : Column_Get() == COLUMN_GREEN ? COMPOUND_STRING("CONTRACTS, green column")
           : COMPOUND_STRING("FIELD CONTRACTS"), buffer);

    sNotebook->listedCount = 0;
    for (i = 0; i < Contract_GetCount() && sNotebook->listedCount < MAX_LISTED; i++)
    {
        if (Contract_IsListed(i))
            sNotebook->listed[sNotebook->listedCount++] = i;
    }
    if (sNotebook->cursor >= sNotebook->listedCount)
        sNotebook->cursor = 0;

    for (i = 0; i < sNotebook->listedCount; i++)
    {
        enum StrataContractStatus status = Contract_GetStatus(sNotebook->listed[i]);
        const u8 *colors = status == CONTRACT_FILED ? sColorsFaint : status == CONTRACT_MET ? sColorsDone : sColorsText;
        u32 y = LIST_TOP + i * ROW_H;

        if (i == sNotebook->cursor)
        {
            FillWindowPixelRect(0, PIXEL_FILL(COLOR_CURSOR), 2, y, DISPLAY_WIDTH - 4, ROW_H - 1);
            colors = sColorsCursor;
        }
        Print(gStrataContracts[sNotebook->listed[i]].title, 8, y, colors, 180);
        Print(sStatusTexts[status], 200, y, colors, 36);
    }

    if (sNotebook->listedCount == 0)
    {
        Print(COMPOUND_STRING("No contracts yet. They come with each layer."), 8, LIST_TOP + 4, sColorsText, DISPLAY_WIDTH - 16);
    }
    else
    {
        u32 id = sNotebook->listed[sNotebook->cursor];
        DrawContractDetail(id);
        if (sNotebook->bagFull)
            hint = COMPOUND_STRING("No room in the BAG for the pay.");
        else if (Contract_GetStatus(id) == CONTRACT_OPEN)
            hint = COMPOUND_STRING("{A_BUTTON} Take it");
        else if (Contract_GetStatus(id) == CONTRACT_MET)
            hint = COMPOUND_STRING("{A_BUTTON} File it");
    }
    FillWindowPixelRect(0, PIXEL_FILL(COLOR_RULE), 0, FOOT_TOP - 2, DISPLAY_WIDTH, 1);
    if (hint != NULL)
        Print(hint, 6, FOOT_TOP, sColorsText, 170);
    Print(COMPOUND_STRING("{LEFT_ARROW} SEEN HERE"), 176, FOOT_TOP, sColorsText, 62);
}

static void DrawPage(void)
{
    FillWindowPixelBuffer(0, PIXEL_FILL(COLOR_BG));
    if (sNotebook->page == PAGE_SEEN)
        DrawSeenPage();
    else
        DrawContractsPage();
    PutWindowTilemap(0);
    CopyWindowToVram(0, COPYWIN_FULL);
}

void ShowStrataNotebook(void (*exitCallback)(void))
{
    sNotebook = AllocZeroed(sizeof(*sNotebook));
    if (sNotebook == NULL)
    {
        SetMainCallback2(exitCallback);
        return;
    }
    Contract_Check();
    sNotebook->exitCallback = exitCallback;
    sNotebook->page = sLastPage;
    gMain.state = 0;
    SetMainCallback2(CB2_InitNotebook);
}

void CB2_OpenStrataNotebook(void)
{
    ShowStrataNotebook(CB2_ReturnToFieldWithOpenMenu);
}

static void CB2_Notebook(void)
{
    RunTasks();
    AnimateSprites();
    BuildOamBuffer();
    DoScheduledBgTilemapCopiesToVram();
    UpdatePaletteFade();
}

static void VBlankCB_Notebook(void)
{
    LoadOam();
    ProcessSpriteCopyRequests();
    TransferPlttBuffer();
}

static void CB2_InitNotebook(void)
{
    switch (gMain.state)
    {
    case 0:
        SetVBlankHBlankCallbacksToNull();
        ClearScheduledBgCopiesToVram();
        ScanlineEffect_Stop();
        ResetVramOamAndBgCntRegs();
        ResetAllBgsCoordinates();
        ResetPaletteFade();
        ResetSpriteData();
        FreeAllSpritePalettes();
        ResetTasks();
        gMain.state++;
        break;
    case 1:
        ResetBgsAndClearDma3BusyFlags(0);
        InitBgsFromTemplates(0, sBgTemplates, ARRAY_COUNT(sBgTemplates));
        SetBgTilemapBuffer(0, sNotebook->tilemap);
        InitWindows(sWindowTemplates);
        DeactivateAllTextPrinters();
        LoadPalette(sNotebookPalette, BG_PLTT_ID(15), PLTT_SIZE_4BPP);
        LoadPalette(&sNotebookPalette[COLOR_BG], BG_PLTT_ID(0), PLTT_SIZEOF(1));
        gMain.state++;
        break;
    case 2:
        DrawPage();
        ScheduleBgCopyTilemapToVram(0);
        gMain.state++;
        break;
    case 3:
        SetGpuReg(REG_OFFSET_DISPCNT, DISPCNT_MODE_0 | DISPCNT_OBJ_1D_MAP);
        ShowBg(0);
        BeginNormalPaletteFade(PALETTES_ALL, 0, 16, 0, RGB_BLACK);
        SetVBlankCallback(VBlankCB_Notebook);
        CreateTask(Task_Notebook, 0);
        SetMainCallback2(CB2_Notebook);
        break;
    }
}

static void Task_Notebook(u8 taskId)
{
    u32 id;

    if (gPaletteFade.active)
        return;
    if (JOY_NEW(B_BUTTON))
    {
        PlaySE(SE_SELECT);
        BeginNormalPaletteFade(PALETTES_ALL, 0, 0, 16, RGB_BLACK);
        gTasks[taskId].func = Task_NotebookExit;
        return;
    }
    if (JOY_NEW(DPAD_LEFT | DPAD_RIGHT))
    {
        PlaySE(SE_SELECT);
        sNotebook->page = sLastPage = (sNotebook->page + 1) % PAGE_COUNT;
        sNotebook->bagFull = FALSE;
        DrawPage();
        return;
    }
    if (sNotebook->page != PAGE_CONTRACTS || sNotebook->listedCount == 0)
        return;
    if (JOY_REPEAT(DPAD_UP | DPAD_DOWN))
    {
        PlaySE(SE_SELECT);
        sNotebook->cursor = (sNotebook->cursor + (JOY_REPEAT(DPAD_DOWN) ? 1 : sNotebook->listedCount - 1)) % sNotebook->listedCount;
        sNotebook->bagFull = FALSE;
        DrawPage();
    }
    else if (JOY_NEW(A_BUTTON))
    {
        id = sNotebook->listed[sNotebook->cursor];
        switch (Contract_GetStatus(id))
        {
        case CONTRACT_OPEN:
            PlaySE(SE_SUCCESS);
            Contract_Take(id);
            Contract_Check(); // it may be met already (a survey, a pressure)
            break;
        case CONTRACT_MET:
            sNotebook->bagFull = !Contract_File(id);
            PlaySE(sNotebook->bagFull ? SE_FAILURE : SE_SHOP);
            break;
        default:
            return;
        }
        DrawPage();
    }
}

static void Task_NotebookExit(u8 taskId)
{
    void (*exitCallback)(void);

    if (gPaletteFade.active)
        return;
    exitCallback = sNotebook->exitCallback;
    FreeAllWindowBuffers();
    FREE_AND_SET_NULL(sNotebook);
    DestroyTask(taskId);
    SetMainCallback2(exitCallback);
}
