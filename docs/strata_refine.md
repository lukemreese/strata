# Strata: refinement backlog

The game works from start to credits. This list is what stands between that and a game that looks
and reads as its own. `docs/strata_outline.md` is the plan of record; this file is the work queue.

## How to work through it

1. Take the first open item, top to bottom. One item, one commit (big items may take several).
2. Follow `AGENTS.md` and the matching skill. The "Proof" of each item must be run or looked at,
   and what it showed goes in the commit message.
3. Before each commit: `check.py` prints "check: all passed", `make` builds, `make check` has 0
   FAILED, and the scenarios the item touches pass. Look at the screenshots: the tests can't see art.
4. Mark it `[x]` with the commit's subject line. If it can't be done without a decision from a
   person, a fact that can't be sourced, or a change to saves, roster order or lineages, mark it
   `[~]` with the reason in one line and move on. Never mark `[x]` for something not verified.
5. A new problem found on the way becomes a new item in the right section, not a detour. Only
   things a player would notice; at most 10 new items in all.

## 1. Looks broken or breaks our own rules

- [x] **R1 Garbled map borders.** 7 of the 32 joined borders connect maps with different secondary
  tilesets, so the neighbour draws as broken tiles: BridgerForest/OilShale, FossilLake/LakeForest,
  FrontRangeCreek/PalmForest, LegumeThicket/PalmForest, Jordan/LindqvistRanch,
  MissouriBreaks/Prairie, Prairie/Pryor. Share a tileset, hide the seam, or use a warp.
  Proof: a new `mapcheck.py` rule that fails on any visible mismatch and passes on all maps; the
  `act_tour` border shots of those maps.
  Done: "R1: no more garbled tiles at map borders"
- [x] **R2 The Codex list still says "POKéDEX"** and has a ball emblem (art, not text).
  Proof: `codex_pages` shot 002.
  Done: "R2, R5: the Codex is a field notebook, not the stock green screen"
- [x] **R3 Jordan's store has a Poké Ball and MART sign**, and the shop interior is the stock one.
  Give the town its own storefront. Proof: `act_tour` shots of Jordan and the store.
  Done: "R3: Jordan has its own general store, not a blue mart with a ball sign"
- [x] **R4 Sweep for other leftovers.** Look at one shot of every screen and map a player can reach
  (menus, summary, PC, shop, naming, save, options, battle, every map) for stock emblems, stock
  words and wrong tiles; fix them or add them here. Proof: list of screens checked in the commit.
  Done: "R4: stock words and signs gone from storage, the field card, the summary and money"

## 2. Screens that still look like the stock game

- [x] **R5 Codex frame**: list, info, EVIDENCE, LINEAGE and CRY pages in one Strata look.
  Proof: `codex_pages`.
  Done: "R2, R5: the Codex is a field notebook, not the stock green screen"
- [x] **R6 Rig screens**: forecast and pressure chart match the Codex look. Proof:
  `forecast_smoke`, `pressure_chart_smoke`.
  Done: "R6: the rig's forecast and lineage chart match the Codex, and so does every text box"
- [x] **R7 Bag screen**: a field pack in place of the stock bag, and its own background. Proof: `bag_icons`.
  Done: "R7, R8: a canvas field pack for a bag, and field-clinic medicine icons"
- [x] **R8 Medicine icons** (potions, antidote and the other things the camp store sells). Proof: a
  bag shot of each.
  Done: "R7, R8: a canvas field pack for a bag, and field-clinic medicine icons"
- [x] **R9 Title screen**: the logo sits on plain black; draw a rock column behind it. Proof:
  `new_game_smoke` shot 001.
  Done: "R9: the title stands on a rock column"
- [x] **R10 West map colours per era** (outline A7): the wall map recoloured for each act's world.
  Present-day borders and rivers must not be passed off as ancient ones. Proof: `region_map` per era.
  Done: "R10: the wall map takes the colours of the layer the rig holds"

- [x] **R18 TEAM, summary, options and battle boxes keep stock colours** (found in R6): give them the
  notebook palette. Proof: `menu_screens` and `battle_smoke`.
  Done: "R18: TEAM, summary, options, naming, welcome and battle boxes in the notebook palette"
- [x] **R19 The field card's portrait stood on a ball** (found landing R4): a band and a button across
  the disc. Proof: `menu_screens` shot 006.
  Done: "R19: the disc behind the field card portrait is no longer a ball"
- [x] **R20 The naming screen's top banner stayed stock blue** (found in R14). Proof: `new_game_smoke`
  shot 010.
  Done: "R20: the naming screen's banner is umber, not stock blue"

## 3. Animals and people

- [x] **R11 Miacis, Hesperocyon and Protictis look alike.** Make each tellable at 1x from sourced
  differences. Proof: the three side by side, and a blind look by someone not told the names.
  Done: "R11: Protictis, Miacis and Hesperocyon are three different animals"
- [x] **R12 Overworld front and back views.** Check all 87 at 1x for barrels and lookalikes (Omomys
  reads as a bear) and fix the worst ten. Proof: before and after sheet.
  Done: "R12: ten small mammals no longer share one teddy-bear walking view"
- [x] **R13 The field-move pose, region-map head and warp arrow** have not been seen in game. Proof:
  a scenario that shows each, for both players.
  Done: "R13: the warp arrow and wall-map head seen for both players; field moves say so in Strata words"
  The field-move pose is unreachable: no Strata map allows escaping (Dig) and there are no badges
  (Surf, Waterfall), so it never plays.
- [x] **R14 Player screens that still show the stock hero**: find which ones a player can reach,
  then redraw those and make the rest unreachable. Proof: the list, and a shot of each redrawn one.
  Done: "R14: every player picture a player can reach is Strata's own"
  Reachable, all from `graphics/strata_people/player_*`: intro and naming (new_game_smoke), field
  card (menu_screens), battle back pic (people_battles, battle_smoke), walk, run, fish, wade
  (player_gear), wall-map head (field_views). Stock and unreachable: bikes (never given), underwater
  (no Dive), watering (no pail), secret-base decorating, the FRLG VS Seeker, link-only R/S pics.

## 4. Writing and feel

- [x] **R15 Text read-through.** Read every box in `new_game_smoke`, `story_interludes` and the camp
  and town scripts as a player would: stock phrasing, repeated lines, speakers who sound alike,
  unclear next steps. No new fossil facts. Proof: before and after lines in the commit.
  Done: "R15: the text read-through: repeats, a wrong number, a muddled line, one spelling"
- [x] **R16 First 20 minutes.** Play it as a script from new game to the first boss with no debug
  help; note each place the next step is unclear and fix it. Proof: that scenario passes.
  Done: scenario `first_twenty` (new game, Dale's stakes, the rig, Hell Creek, the tyrant; 9 game
  minutes, walked with `travel()`). Found: running from the tyrant could fail at Lv 5, which
  broke its "Fight, or run" promise and whited out a new player (now always works, tested in
  `test/strata_bosses.c`); Dale's last line didn't say where to go next (now "the rig's waiting
  for you back at the station"). Every other step is told: Halvorsen names Dale and the rig, and
  the field log names the river.
- [x] **R17 Balance recheck**: run `starter_runs` and `balance.py`; fix any fight a fair team loses
  most of the time. Proof: the report.
  Done 2026-12-19 (after R16): every line wins all 30 of its bosses, set pieces and peer
  reviews; the one loss per line is the act 1 tyrant, the survival fight its text says can't be
  won (running from it now always works, R16). Nothing needed fixing. Mean TEAM HP left: mammal
  58 %, bird 67 %, turtle 66 %. TOO EASY flags (over 80 % left) logged for the lead in
  `docs/strata_v1_log.md`; making them harder is a difficulty call, not a fairness fix.

## Done

- Dr. Halvorsen's opening line, the Purgatorius walking views, Presbyornis's colours, and own icons
  for the forage, waders and fishing kits ("Refine: ..." commit, 2026-12-13).
