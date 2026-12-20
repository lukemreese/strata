# Strata v1.0

Strata is a GBA game about carrying animal lineages up the rock column of the North American
West, from the last days of the dinosaurs 66 million years ago to the Montana prairie today.
The player is a field paleontologist. Every animal is a real, fossil-documented genus, and the
game says so where the record is thin.

This page is the release note for the `v1.0` tag: what is in it, how to get it, how it was
checked, and what it leaves out on purpose.

## Get it

- **Play:** build it at the `v1.0` tag (below), or take the `pokeemerald-release.gba` artifact
  of a green CI run on the `strata` branch. Any GBA emulator runs it; it is tested on mGBA.
- **Build:** the toolchain in [INSTALL.md](../INSTALL.md), then `make -j$(nproc) release`
  (asserts off) or `make -j$(nproc)` (`pokeemerald.gba`).
- A new game starts in the truck at Hell Creek.

## What is in it

- **Nine acts, one per layer**, each loaded by the STRATA rig at the Field Station:

  | Act | Layer | Age |
  |---|---|---|
  | 1 | Hell Creek Formation | 66.04 Ma |
  | 2 | Tullock Formation, the impact winter | 66.04 Ma, a year on |
  | 3 | Denver Formation, Corral Bluffs | 65.7-65.4 Ma |
  | 4 | Willwood Formation, the PETM | 56 Ma |
  | 5 | Green River Formation | 50 Ma |
  | 6 | Brule Formation, White River | 32 Ma |
  | 7 | Ashfall | 11.9 Ma |
  | 8 | Natural Trap Cave | 20,000 years ago |
  | 9 | Today | |

- **87 animals**, each with its own generated battle sprites, walking views, icon and cry.
  None of the stock creatures, sprites or cries remain.
- **Lineages**: at each load your TEAM's lineages descend, branch or die out, according to the
  record and the pressures you put them under: forest or open ground, water, plant or meat
  diet, and heat. The rig's
  forecast shows what a load will do before you commit to it.
- **The Codex**: every species' EVIDENCE page (what the reconstruction rests on, and what is
  inferred), its LINEAGE page and its cry.
- **The present-day story**: ten interludes about a fossil that might be sold out of the
  ground. A peer review waits at the end of each act (eight visiting researchers, Theo, and Dr.
  Halvorsen last), and the credits roll up the column.
- **51 maps**, from the camp and the town of Jordan to each act's reconstruction, with their
  own tiles, people, field notes and signs.

## How it was checked

Each item below was run on the commit the tag points at.

- `python3 tools/strata/check.py`: all passed (tooling tests, art, maps, generator drift).
- `make check`: 5623 passed, 0 failed, 18 known failing, 9 expected failing, 421 to do (6071
  in all). The known- and expected-failing tests are stock expansion tests.
- The scripted playtests (`tools/strata/playtest/run.py`): every scenario passes: 23/23 in
  `all`, and the 9 it leaves out. `first_twenty` plays a new game to the end of act 1 with no debug
  help.
- Balance: the three starter runs (`starter_run_mammal`, `_bird` and `_turtle`) and
  `tools/strata/balance.py --playtest`. Each line wins all 30 bosses, set pieces and peer
  reviews. The one loss is the act 1 Tyrannosaurus, a survival fight that is meant to be fled.
- Stock content: 1050 screenshots of every screen and map a player can reach, sorted by a local
  vision model and the flagged ones read by hand. No stock words, emblems, hero or creatures
  are left.
- Science: every High and Medium fact-check row in [the outline](strata_outline.md), section 5,
  is sourced or written as a hedge in the game text.

## Left out on purpose

- **Field moves out in the field.** Dig, Surf and Waterfall don't work outside battle: every
  Strata map blocks escaping, and no badges exist. Trying one gives the message "That move
  isn't used out in the field."
- **Stock content nothing links to**, kept in the source and unreachable from a new game:
  contests, the Battle Frontier, link play and trading, TV, Match Call, berry blending, the day
  care, the Safari Zone, the Hall of Fame screen and every stock Hoenn and Kanto map. The
  strata-text skill keeps the list.
- **Colours, calls and behaviour** of extinct animals are informed guesses. The game says so
  (the rig's rule 5, and "Inferred:" on each EVIDENCE page).

## Open questions for the lead

These are listed in [the v1 log](strata_v1_log.md) under "Waiting on the lead". None of them
blocks the release.

## Credits

Built on RHH's [pokeemerald-expansion](https://github.com/rh-hideout/pokeemerald-expansion)
1.17.1, which is built on pret's [pokeemerald](https://github.com/pret/pokeemerald).
