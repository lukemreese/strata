# Strata: rules for every agent

Strata is a GBA game built on pokeemerald-expansion. The player is a field paleontologist who
carries animal lineages up the rock column of the North American West, 66 million years ago to
today. Every animal is real. The science has to be right, and uncertainty has to be stated.

This file is short on purpose. Read all of it before any change. Details live in the skills
(`.claude/skills/<name>/SKILL.md`) and the docs (`docs/strata_design.md`, `docs/strata_outline.md`,
`docs/strata_art.md`). Read the skill for your task before you start.

## Never

1. Never edit a generated file by hand. Edit its source and rerun the generator (table below).
2. Never insert, remove or reorder species in `tools/strata/roster/`. New species are appended
   to the last part file. Order is the species ID, and generated tables follow it.
3. Never write "Pokémon", "Poké Ball" or a stock creature name in text the player can see.
   Strata's words are animal, specimen, lineage, reconstruction, Codex, capsule, TEAM.
4. Never use stock sprites or cries for a creature. All creature art and sound is generated
   by this repo's scripts.
5. Never state a fact about the fossil record that you have not checked against a source.
   If you can't check it, write it as a question for the lead and leave the game text alone.
6. Never run a generator while `make` or `make check` is running in the same worktree.
7. Never skip, disable or loosen a test to make it pass.
8. Claude sessions may push any branch, `strata` included, without asking, once the checks under
   "Done means" pass, and may merge their own work without approval. When GitHub Actions can't
   run, the local run of those checks is the gate. Every other agent pushes only when asked. No agent force-pushes, moves a
   tag, or deletes a branch or worktree it didn't create unless the person asked for it.

Old saves do not need to keep working (the lead, 2026-12-21). Change save data when it makes the
code simpler, update the sizes in `test/save.c`, and say in `CHANGELOG.md` that saves break.

## The loop

```bash
# 1. edit a SOURCE (right column below), never the output
# 2. regenerate, in this order (run only the ones whose source you touched, or all):
python3 tools/strata/gen_sprite.py --all
python3 tools/strata/gen_cry.py
python3 tools/strata/gen_species.py
python3 tools/strata/gen_ui_art.py
python3 tools/strata/gen_tilesets.py
python3 tools/strata/gen_people.py
python3 tools/strata/gen_maps.py
python3 tools/strata/gen_region_map.py
# 3. check without a build (2 min; --fast for 10 s without the drift check):
python3 tools/strata/check.py
# 4. build and test the ROM:
make -j8
make check -j8        # required: 0 FAILED. 19 KNOWN_FAILING and 9 EXPECT_FAILING are stock.
# 5. in-game behaviour: scripted playtest (strata-autotest skill)
make -j8 playtest && python3 tools/strata/playtest/run.py all --quiet
```

| To change | Edit this source | Generator |
|---|---|---|
| A species' stats, moves, Codex text, mass, age | `tools/strata/roster/*.py` | `gen_species.py` (mass also changes the sprite size and cry: run all) |
| A creature's sprite | `tools/strata/sprites/specs/<plan>.py`, `plans/<plan>.py` | `gen_sprite.py` then `gen_species.py` |
| A cry | `tools/strata/cries/specs.py` | `gen_cry.py` then `gen_species.py` |
| A person: overworld sprite, trainer pic, the player | `tools/strata/people/cast.py` (who wears what), `figure.py`, `portrait.py`, `palettes.py` | `gen_people.py` (then `gen_maps.py` if a map uses a new person) |
| A map's layout, encounters, signs, objects, food web (`web=`), trackway (`track=`) | `tools/strata/maps/<act>.py` | `gen_maps.py` |
| The region map: a site's coordinates, the drawing, the wall map | `tools/strata/gen_region_map.py` (`SITES`, `SHARES`), `west_geo.py` | `gen_region_map.py` |
| What a sign or person says, a boss level | `data/maps/Strata*/scripts.inc` (hand-written) | none |
| Era colours and ground cover | `tools/strata/gen_tilesets.py`, `gen_era_tiles.py` | `gen_tilesets.py` |
| Menu screens (Codex) and the town store | `tools/strata/ui/*.py` (stock originals in `ui/stock/`) | `gen_ui_art.py`, then `gen_tilesets.py` |
| The title screen | `tools/strata/gen_title.py` | itself |
| Game rules (lineages, pressures, rig) | `src/lineage.c`, `src/selection.c`, `src/strata_*.c` (food webs `strata_web.c`, trackways `strata_tracks.c`), `src/data/lineages.h` | none |

Generated, do not edit: `graphics/pokemon/strata/`, `sound/direct_sound_samples/cries/strata_*`,
`src/data/strata_*.h` and the Strata splices in species, pokedex and cry tables,
`graphics/pokenav/region_map/map_west.*`, `src/data/region_map/region_map_layout_west.h`,
`graphics/pokedex/` files listed by `gen_ui_art.py`, `graphics/strata_people/`, `src/data/**/strata_people_*.h` and the `STRATA PEOPLE` splices,
`data/layouts/Strata*`, `data/maps/Strata*/map.json`, `include/constants/strata_maps.h`,
`src/data/wild_encounters.json`.

## Done means

- `python3 tools/strata/check.py` prints `check: all passed`.
- `make check` prints 0 FAILED.
- `git status` shows only files you meant to change, plus their regenerated outputs.
- Your reply lists: what changed, what you did not finish, anything you could not verify, the
  test counts, the commit hash. Say "not verified" when it is not verified.

## Stop and ask when

- A test fails and the fix is not in a file you were told to edit.
- The task needs a fact you can't source, or a change to roster order or lineages.
- A command in this file fails twice the same way.

Report what you ran and what it printed. Do not work around it.

## Local models (the desktop GPU)

A local model sorts and flags; it does not decide and it does not write shipped text.
`python3 tools/strata/local_model.py doctor`, then the strata-local-model skill.
