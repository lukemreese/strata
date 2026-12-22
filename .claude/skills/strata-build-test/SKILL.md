---
name: strata-build-test
description: Building, regenerating and testing Strata (pokeemerald-expansion) — generator order, the test suite and its pitfalls, and the debug-ROM recipe. Use whenever you change Strata code, data or generators.
---

# Build, generate, test

Run everything from `~/projects/strata` (see the strata-shell skill for how).

## Generators (single sources of truth; never hand-edit their output)

| Source | Generator | Writes |
|---|---|---|
| `tools/strata/sprites/` (body plans + species specs) | `gen_sprite.py` | `graphics/pokemon/strata/<name>/` art + `CUSTOM` (run before `gen_species.py`) |
| `tools/strata/cries/specs.py` (call program per species) | `gen_cry.py` | `sound/direct_sound_samples/cries/strata_<folder>.wav` + `strata_cries.txt` (run before `gen_species.py`) |
| `tools/strata/roster/` (species, per act; new species append to `part3.py`) | `gen_species.py` | species/pokedex/cries splices, `strata_families.h` (incl. `OVERWORLD` for own art), `strata_pokemon.h`, `strata_diets.h`, `strata_species_eras.h`, the Codex order splice in `constants/pokedex.h`, `strata_codex.h` (exact mass/length), `strata_pokedex_orders.h` (Codex sort orders) |
| `tools/strata/gen_title.py` (logo, banner, the rock column: `LAYERS`) | itself | `graphics/title_screen/` |
| `tools/strata/gen_ui_art.py` (`ui/codex.py`, `ui/store.py`, colours in `ui/theme.py`; reads stock copies in `ui/stock/`, so it is repeatable) | itself | `graphics/pokedex/` art, the General tileset's store tiles and metatiles, `poke_mart.png` door |
| `tools/strata/gen_tilesets.py` (era tileset variants; ground-cover art from `gen_era_tiles.py`) | itself | tileset palettes and own `tiles.png` (Acts 1-5), `strata_headers.h`, `strata_era_art.h`, era battle backgrounds and grass overlays |
| `tools/strata/people/` (cast, figures, portraits) | `gen_people.py` | `graphics/strata_people/`, `strata_people_*.h`, the `STRATA PEOPLE` splices (object graphics, palettes, trainer pics); before `gen_maps.py` |
| `tools/strata/maps/` (per-act modules) | `gen_maps.py` | layouts, `map.json`s, `map_groups.json`, encounters, `strata_maps.h`, `strata_map_eras.h`, heal locations, `event_scripts.s` includes |
| `tools/strata/gen_region_map.py` (`SITES`, `SHARES`; lines in `west_geo.py`) | itself | the region map: `map_west.*`, `region_map_layout_west.h`, the x/y in `region_map_sections.json`, the wall-map metatiles in the Lab tileset |

Order: `gen_species.py`, `gen_ui_art.py`, `gen_tilesets.py`, `gen_people.py`, `gen_maps.py`, `gen_region_map.py`. Then `python3 tools/strata/mapcheck.py`
(every trigger, sign, forage spot and edge reachable on foot) and `balance.py` (per-act stat report,
the EXP model of a normal player's level, and with `--playtest <out>` the headless starter runs).
After a merge, rerun them all; a clean tree afterwards means generated files are consistent.

`python3 tools/strata/check.py` does all of that in one command (unit tests of the tooling, own-art
check, mapcheck, `docs`: every page under `docs/` listed in `docs/SUMMARY.md`, and `drift`: every
generator rerun, tree must stay clean); `--fast` skips drift.
CI runs it. A roster edit that changes `mass` also changes that species' overworld sprite and cry
(both scale with mass), so rerun `gen_sprite.py` and `gen_cry.py` too, not just `gen_species.py`:
five species shipped stale for that reason before `drift` existed.

## Build and test

- `make -j16` builds `pokeemerald.gba` (use `-j6`..`-j8` when other agents build too).
- `make check -j16` runs ~6000 tests. Required: **0 FAILED**. 19 KNOWN_FAILING, 9 EXPECT_FAILING
  and one "Tests resume after CRASH" are stock. Filter with `TESTS='<name prefix>'`.
- Strata tests: `test/lineage*.c`, `test/selection.c`, `test/strata_*.c`.
- `test/strata_forecast.c` compares the rig forecast with the real load for generated teams. If
  you change `Lineage_AdvanceToEra` (order of descent, extinction, floor, refill), change
  `Forecast_Lineage`/`Forecast_Rig` in `src/strata_forecast.c` the same way.

## Test pitfalls (each cost real time once)

- `PARAMETRIZE` inside a loop must be reached on every pass. Never `continue` before it; skip
  cases with an early `return` after the loop instead (a skipped PARAMETRIZE silently runs cases
  on map 0, Petalburg City).
- `CreateMon` in this expansion makes a bare mon (no moves, stats not calculated). Use
  `CreateRandomMon` or give moves and call `CalculateMonStats` yourself.
- `test/save.c` asserts the SaveBlock1 size. Adding dex entries or save fields changes it; confirm
  the cause, then update the constant.
- The test build enables every stock generation (`include/config/test.h`); the game build disables
  them. Anything that depends on stock species (e.g. their overworld sprites) can pass tests and
  still break the game.
- Inline test scripts can't see C enums; set vars from C.
- Battle tests use their own `gTrainers` (`test/battle/trainer_control.party`), so the real Strata trainers are
  read by including the generated `../src/data/trainers_strata.h` into a local array (`test/strata_review.c`).
  `EXPECT_*` can't take a bit-field (`Trainer.partySize`, `.battleType`): copy it to a `u32` first.
- Level numbers are pinned in tests: `test/strata_review.c` (every peer-review trainer's level
  range and some prizes), `test/strata_forecast.c` (the Ashfall floor 38, the impact-winter refill
  10), and `peer_review_smoke` (Arlo's prize). Change them together with
  `src/data/trainers_strata.party` / `sEraLevelFloor`, then rerun `balance.py` and the starter runs
  (strata-autotest). Boss and set-piece levels live in the hand-written
  `data/maps/<Map>/scripts.inc` (`setwildbattle`), not in the map modules.
- Lineage resilience (F7) raises IVs in `Lineage_AdvanceToEra` and recalculates party stats; a
  test that checks stats after a load must compare against a fresh `CalculateMonStats`, not the
  pre-load IVs (`test/lineage_resilience.c`).
- `assertf` shows the crash screen ("PRESS START TO CONTINUE") in the normal and playtest
  builds and is a no-op only in `make release`. An assert seen in the playtest ROM is one a
  player of `pokeemerald.gba` sees too.
- Never run a generator while `make`/`make check` is running in the same worktree: it rewrites
  headers mid-build (even with identical content the timestamps change) and can poison the run.

## Debug ROM for playtesting

`make -j8 playtest` builds `pokeemerald-playtest.gba/.elf` in its own object dir with the debug
start-menu entry, the no-collision/no-encounter flags and the scripted-test hooks (strata-autotest
skill), without touching configs or the normal build. The manual recipe below still works.

Temporarily set three configs, build, keep the ROM and ELF, then restore with `git checkout`:

```bash
sed -i 's/#define DEBUG_OVERWORLD_IN_MENU *FALSE/#define DEBUG_OVERWORLD_IN_MENU TRUE/' include/config/debug.h
sed -i 's/#define OW_FLAG_NO_COLLISION        0/#define OW_FLAG_NO_COLLISION        FLAG_UNUSED_0x020/' include/config/overworld.h
sed -i 's/#define WE_FLAG_NO_ENCOUNTER        0/#define WE_FLAG_NO_ENCOUNTER        FLAG_UNUSED_0x021/' include/config/wild_encounter.h
make -j16 && cp pokeemerald.gba ~/strata-debug.gba && cp pokeemerald.elf ~/strata-debug.elf
git checkout include/config/debug.h include/config/overworld.h include/config/wild_encounter.h
make -j16   # rebuild the release ROM
```

Keep the ELF: crash addresses from the emulator map to functions with
`arm-none-eabi-addr2line -f -e ~/strata-debug.elf 0x08xxxxxx`. Never commit the debug configs.
