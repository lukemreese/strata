# Strata v1.0: work log

The goal, as set on 2026-12-19: v1.0 is tagged and pushed once all of these hold.
- Every item in `docs/strata_refine.md` is `[x]`, or `[~]` with a reason.
- `starter_run_mammal`, `_bird` and `_turtle` pass, and `balance.py` shows no unfair fight.
- Screenshots show nothing stock on any screen or map a player can reach.
- Every High and Medium row in section 5 of `docs/strata_outline.md` is sourced or hedged.
- All checks are green and every playtest scenario passes.
- `docs/strata_release.md` and a CHANGELOG entry exist.

Newest entries at the top. Each entry says what was done, how it was checked, and what's next.
Items blocked on a decision by the lead are listed under "Waiting on the lead".

## Waiting on the lead

- **GitHub Actions is off for this repository.** CI has not run since 2026-12-16. Starting it by
  hand (2026-12-21) answers "Actions has been disabled for this repository" (HTTP 422), although
  the API's permissions page says it is enabled. The block is on GitHub's side: look at
  Settings > Actions, and for a notice on the account. Until then every push rests on local
  runs. The `v1.0` tag's commit lacks one line in `docs/SUMMARY.md`; moving the tag needs a
  force-push, so it was left.

## Log

### 2026-12-21 (save data simplified)
- Old saves need not load any more (the lead), so the dex flags are whole again in SaveBlock1 and every
  fossil slot is in SaveBlock3. Flags 0x493..0x4D2 are free.
- check.py all passed; make check 5685 passed, 0 failed, 19 known failing, 9 expected failing, 419 to
  do, 6132 total; 35 scenario runs, all passed.

### 2026-12-21 (151 animals, food webs, trackways)
- 64 species (`roster/part4.py`), living food webs on 30 maps, trackways on 8 (design doc 7.10-7.12).
- Balance: smaller act 4 animals gave less EXP, so TEAMs met Coryphodon at 27, not 28, one level short
  of Sifrhippus' Magical Leaf, and lost 3 of 3. It is now learned at 25: 9 wins in 9.
- Local gate (GitHub Actions is disabled): check.py all passed; make check 5686 passed, 0 failed, 19
  known failing, 9 expected failing, 419 to do, 6133 total; 36 scenario runs, all passed.
- Not verified: loading a real v1.0 save (the layout is tested, not a file); how the cries sound.

### 2026-12-21 (art, balance, expansion 1.17.3)
- Decided by the lead: Halvorsen is "she"; the easy fights may be harder.
- Merged pokeemerald-expansion 1.17.3. Its AI fix (stat-lowering moves were overrated in single
  battles) made Halvorsen's final review much harder: 15 wins in 42 tries, against 35 in 42 on
  the build before it, with the same data. Her TEAM is two levels lower (42-48): 30 wins in 45.
- Easy fights: Champsosaur 19, Taeniolabis 23, Coryphodon 31 (calf 26), Hyaenodon 38, Epicyon 46.
  Levels did little for Coryphodon and Epicyon, which have a x4 weakness, so Coryphodon also
  gets +1 Sp. Def and Epicyon +1 Defense: 36 wins in 36, with 54-80 % of the TEAM's HP left.
  Every other fight was sampled 3 times per starter; each starter wins each one at least twice,
  apart from the act 1 tyrannosaur (0 of 9), which is meant to be run from.
- Art: a landscape behind every outdoor battle, and all 87 animals redrawn with blended bodies
  and coats (docs/strata_art.md).
- CI has a playtest job; it has not run on GitHub yet (see above).
- Green run: check.py all passed; make check 5672 passed, 0 failed, 19 known failing (one new,
  from upstream), 9 expected failing, 419 to do, 6119 total; 31 scenario runs, all passed.

### 2026-12-20 (release)
- Release build from clean (`make tidyrelease && make release`): `pokeemerald-release.gba`
  built. check.py all passed on the release commit. Tagged `v1.0` and pushed it with `strata`.
- Every part of the goal is done: refine items all [x]; starter runs and balance show no unfair
  fight; the stock sweep is clean; section 5 High/Medium rows sourced or hedged; check.py all
  passed, make check 0 failed, every scenario passes; `docs/strata_release.md` and
  `CHANGELOG.md` exist. Open questions for the lead are listed above; none blocks the release.

### 2026-12-20 (stock sweep)
- Pushed R15-R17 (`e329b01c81`).
- Sweep by screenshot, read by hand: every menu screen (TEAM, summary, card, options, save, PC,
  store), wild, boss and peer-review battles, the Codex pages, Fossil Case, forecast, pressure
  chart, wall map, ending and grass battles. Found the PC's "in your party" (and six more
  "party" lines) and two "Trainer" battle lines a peer review can show; fixed in `835589f73a`
  after a green run (check all passed; make check 5623 passed, 0 failed; 23/23 and 9/9).
  "DEBUG" in the start menu is the playtest ROM only (`STRATA_PLAYTEST`); release builds have
  no debug menus.
- The local model's triage (`local_model.py shots`) of all 1050 shots of the run: 85 flagged,
  8 unanswered. Searched its transcribed text and descriptions for stock words: the only real
  hit was the PC's "party" (already fixed); "Pokémon-style" and "trainer" were its own words,
  and its "Poke Ball" on the Savanna had no text on screen. Opened every flag that could be
  real: the "???" are sign sprites, the "magenta patches" door mats, the white cells the wall
  map's cell highlight, "TESTER" the harness's player name, DEBUG the playtest ROM; "cut-off"
  lines are page breaks with the continue arrow. Read the 8 unanswered shots by hand: clean.
  Sweep result: no stock words, emblems, hero or creatures left on a reachable screen or map.

### 2026-12-19 (R15-R17)
- R15 text read-through (`d14cc58c2d`) and R16 first twenty minutes (`64e8d63ddd`). R16's new
  scenario `first_twenty` found that the act 1 tyrant could not always be fled, against its own
  text; fixed in `TryRunFromBattle` with a test. Dale now points back to the rig.
- R17: `starter_run_mammal`, `_bird`, `_turtle` all pass; `balance.py --playtest` on each: 30/30
  fights won per line, the only loss the act 1 tyrant (a survival fight, fled in play). No
  unfair fight. TOO EASY flags under "Waiting on the lead".
- Green run on these commits: check.py all passed; make check 5623 passed, 0 failed, 18 known
  failing, 9 expected failing, 421 to do, 6071 total; playtests 23/23 (`all`) and 9/9 (the
  rest, with `first_twenty`); starter runs 3/3.
- Drafted `docs/strata_release.md` and a root `CHANGELOG.md` (upstream removed theirs, which
  left `docs/CHANGELOG.md` including a missing file).

### 2026-12-19 (later)
- Pushed R12, R19 (`5583e50779`), then R13, R14, R20 (`fc80dd6f09`) after green runs:
  check.py all passed; make check 5622 passed, 0 failed; 31/31 scenarios incl. the ones `all` skips.
- R13: new scenario `field_views`. The field-move pose can't play in Strata; the stock "BADGE"
  message for Surf/Waterfall is replaced. R14: every reachable player picture is Strata's.
  R20 (new): naming screen banner recoloured.
- R15 committed locally (`d14cc58c2d`); tested with R16 before pushing.
- Section 5 of the outline: every High/Medium row is closed with a source or hedged (H5 and M3
  hedged in game text; M11's binder text matches PRPA 2009).

### 2026-12-19
- Landed R4, R6–R11 and R18 from `refs/gate/next`: fast-forwarded and pushed `c7f894e20d`.
  Checked first: check.py all passed, make check 5622 passed / 0 failed, playtests 26/26.
- R12 (ten small mammals' walking views) and R19 (the ball behind the field card portrait) are
  being tested.

## Status

| Part of the goal | State |
|---|---|
| Refine backlog | R1–R20 all done |
| Starter runs and balance | done: no unfair fight (R17) |
| Stock sweep by screenshot | done 2026-12-20: clean after `835589f73a` |
| Section 5 fact-check rows | reviewed: all High/Medium closed or hedged |
| Release doc, changelog, tag | done: `v1.0` tagged and pushed |
