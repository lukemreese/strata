# Strata skills

The rules every agent follows, whatever its model, are in `AGENTS.md` at the repo root (short,
imperative, written so a small local model can follow it). Skills hold the detail per task.

Claude Code skills capturing how to work on Strata. They're canonical here, in the repo. The
Windows workspace (`C:\Projects\pokemon-custom`) mirrors them in `.claude/skills/` so they load in
sessions started there. After editing, sync with:

```bash
rsync -a --delete ~/projects/strata/.claude/skills/ /mnt/c/Projects/pokemon-custom/.claude/skills/
```

When a task teaches something non-obvious (a trap, a working recipe, a check that would have
caught a bug), add it to the matching skill or create a new one. Keep each skill short and
actionable.

| Skill | Use for |
|---|---|
| `strata-shell` | Running commands in the WSL repo from Windows; pushing |
| `strata-build-test` | Generators, build, tests and their pitfalls, debug ROM |
| `strata-maps` | Maps, scripts, act content, flags, object graphics |
| `strata-species-art` | Roster, lineages, sprites, item (capsule) art, no-stock-Pokémon rule |
| `strata-text` | Vocabulary (no "Pokémon" in player text) and changing stock strings against the tests and width checks |
| `strata-autotest` | Scripted headless playtests (preferred): playtest ROM, scenarios, DSL, results |
| `strata-playtest` | Manual mGBA GUI testing, debug menu, crash hunting |
| `strata-parallel-agents` | Splitting work across subagents and merging it |
| `strata-local-model` | The desktop GPU: sprite blind-ID, fact-check worklist, screenshot triage, what a weak model may do |

**Local Qwen backlog:** small, test-verifiable tasks can be handed to the owner's local Qwen model, which runs
unattended and opens draft PRs labelled `qwen` + `do-not-merge`. Write a grounded `docs/tasks/qwen-NN-*.md` brief
(facts quoted with sources) per `docs/tasks/QWEN.md`. Never merge a draft or `do-not-merge` PR without reviewing it.
