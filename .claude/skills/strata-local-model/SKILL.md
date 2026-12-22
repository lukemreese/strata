---
name: strata-local-model
description: Using the local model on the desktop GPU (RTX 4090) for Strata — server setup and model choice, the doctor check, blind sprite identification, the fact-check worklist, playtest screenshot triage, one-off questions, and what may and may not be handed to a weaker model or a local coding agent. Use when reviewing many sprites, screenshots or texts, or when delegating work to a local model.
---

# Local model (tools/strata/local_model.py)

A 24 GB card runs a ~30B multimodal model for free. That is far below a frontier model at
judgement and far above it at price, so it gets the jobs that are wide and shallow: look at 151
sprites, read 300 texts, scan 200 screenshots, and say which few deserve a careful look.

**The rule: it sorts and flags; it never decides.** Nothing it writes ships. Nothing it says about
the fossil record is evidence. Every report it makes is a reading order.

## Setup (once)

Any OpenAI-compatible server works: Ollama (`:11434/v1`, the default), llama.cpp `llama-server`
(`:8080/v1`), LM Studio (`:1234/v1`), vLLM (`:8000/v1`).

```bash
export STRATA_LLM_URL=http://localhost:11434/v1   # default
export STRATA_LLM_MODEL=<text model name>          # unset = the server's only model
export STRATA_VLM_MODEL=<vision model name>        # unset = STRATA_LLM_MODEL
python3 tools/strata/local_model.py doctor         # must print two "ok" lines
```

- **Model.** One multimodal model for both jobs keeps it loaded and avoids swaps. On 24 GB pick the
  largest vision-capable model whose 4-bit quant leaves ~3 GB free for context (a Qwen3-VL-class
  30B or the current Qwen ~27B multimodal; Gemma's ~27B is the usual alternative). Model names
  change every few months: check the hub, pull one, and let `doctor` be the judge. If `doctor`
  fails the image line, the model or its server build has no vision.
- **Repo in WSL, server on Windows.** `localhost` reaches Windows from WSL only with mirrored
  networking (`[wsl2] networkingMode=mirrored` in `%UserProfile%\.wslconfig`, then `wsl --shutdown`).
  Otherwise bind the server to all interfaces (Ollama: `OLLAMA_HOST=0.0.0.0`) and use the host
  address: `export STRATA_LLM_URL=http://$(ip route show default | awk '{print $3}'):11434/v1`.
- **Context.** Ollama's default context window is small. For `ask --file` on long files raise it
  (`OLLAMA_CONTEXT_LENGTH=16384`, or a Modelfile `PARAMETER num_ctx`), or the file is silently cut.
- A cloud session can't reach the desktop. Run these on the desktop and commit or paste the report.

## Commands

All write to `build/local_model/` (`--out` to change). Answers are cached on disk by request
(`.cache/strata-local`), so a rerun asks only about what changed. Changing the model or a prompt
invalidates the cache by itself.

| Command | Does | Read the result as |
|---|---|---|
| `doctor` | Server up, models served, JSON and image probes | Go / no-go |
| `sprites [species...] [--plan P]` | Shows each front sprite, unnamed, and asks "what animal is this?"; grades the guesses against keywords per body plan (`top1`, `top3`, `miss`) | The order to look at sprites. `sprites.md` lists misses first |
| `claims [--source codex\|maps\|all] [--no-model] [--only X]` | Mechanical pass: superlatives with no hedge. Model pass: every text split into single claims with kind, hedged or not, guessed risk | The order to fact-check. `--no-model` needs no server |
| `shots DIR` | Describes each playtest screenshot and flags cut-off text, garbled tiles, wrong colours, placeholders | Which screenshots to open |
| `ask "q" [--image PNG] [--file F]` | One free-form answer | A cheap first read, never a source |
| `climb <species...> \| --misses [--steps N] [--only k1,k2] [--knob k=lo:hi]` | Hill-climbs a sprite's numeric spec knobs (+-25 % each) to raise the probability the model picks the right animal from a short list; checks the result with the blind question | A proposed spec patch in `climb.md`. Applies nothing |

Typical runs:

```bash
python3 tools/strata/local_model.py sprites --plan equid          # after changing the horse template
python3 tools/strata/local_model.py claims --only Hypohippus      # after editing one Codex entry
python3 tools/strata/playtest/run.py all --quiet --out build/harness
python3 tools/strata/local_model.py shots build/harness
```

## Reading the reports

- **Sprites.** A `miss` is one of three things: the sprite doesn't read; the model doesn't know the
  animal; the keyword list is too narrow. Open `build/local_model/sprites/<folder>.png` (exactly
  what the model saw) and decide. Widen `SPECIES_ACCEPT` in `tools/strata/localmodel/sprites.py`
  only for a name a lay viewer could fairly give; never to make a number go up. Track the count
  per plan over time: a template change that turns three `top1` into `miss` is a regression signal
  even when each sprite looks fine alone. Guesses within a plan that are all the same word
  ("deer" for every ungulate) mean the species are not distinct at 1x.
- **Claims.** The model's `risk` is a guess. Verify against PBDB or the paper, then record the
  outcome in `docs/strata_outline.md` section 5 as before. A claim marked low risk is unverified,
  not confirmed.
- **Shots.** The harness (`result.json`) owns crashes and state; this owns what a still image
  shows. Vision models misread small pixel fonts: confirm a `text_cut_off` flag by opening the PNG.

## Climbing a sprite (`climb`)

- **Score.** Multiple choice: the right name (`LABEL` in `localmodel/climb.py`, else the first
  keyword) against the wrong guesses from the last `sprites` run, plan-mates' names and fillers.
  The options rotate so the right one takes every letter; the probability comes from first-token
  log-probabilities with reasoning off (`Client.option_probs`, `reasoning_effort: "none"`), so a
  one-pixel change moves it. About 1 s per call, 5 calls per step.
- **Check the target first.** With no `LABEL` the target is the plan's first keyword, so every
  `small_mammal` climbs towards "mouse", a 25 kg one too. Add a `LABEL` before a long run, and read
  the first log line (`right=... wrong=...`) of each species.
- **What moves.** Numeric spec and plan-default knobs, +-25 % (`--range`). Never ramps, spots,
  scales, `ow`, `shiny`. Anatomy the box could break goes in `RULES` (Heliobatis: disc wider than
  long). Add a rule whenever a climb proposes a different animal's proportions.
- **Every view.** A candidate is drawn in all views first; one that overflows a frame (a slimmer
  body rescales the overworld, and taller horns then poke out of 32 px) is never scored.
- **Trust.** `holdout` re-asks the open blind question on the before and best images. A score gain
  with no holdout gain has learnt the options, not the animal. A person still judges `best.png`.
- **Its limit.** Knobs tune proportions; they don't fix a template. Most blind-test misses so far
  were colour and texture cues, found by scoring hand-made variants with the same `climb.score`:
  - texture reads as a coat: 13 dark spots on a stingray disc made it a hedgehog (0.19 -> 0.47
    with 6 spots and a flatter, more head-on view)
  - colour reads as anatomy: tan paired fins on an olive gar read as legs; three dark spots on its
    round tail read as a face (0.30 -> 0.64; 0.73 and blind `top1` "gar" once the paired fins were
    small). A forked tail scored higher still (0.84) and was refused: gars have a rounded tail
  - one strong cue wins: a dark neck mane made the pronghorn a horse (0.23 -> 0.44 without it;
    0.70 with longer, thinner horns and a forward prong)
  - a big biped needs a feather cue: grey legs, dotted `scallops` and a round wing lump made
    Gastornis a T-rex; legs in their own colour, `shag()` strokes and a pointed wing made it a
    moa (blind miss -> `top1`). Slimmer legs or a longer neck pull it towards an ostrich: refused
- Scoring a variant by hand: render with `climb.render(folder, spec, path)` and call
  `climb.score(client, png, climb.label(folder), climb.decoys(folder, last))`.

## Prefer redraws judged by Sonnet over `climb`

Eight overnight climbs (150 steps each, 2026-12-11) were all rejected: the images barely changed
while the score rose (*Purgatorius* 0.35 -> 0.84), so the climb had learnt pixel noise. What worked
on the same animals, in three rounds:

1. Sonnet (a read-only subagent) names the sprites blind: files copied to `01.png`... in shuffled
   order, a few known-good sprites mixed in, nothing else readable. Ask for the file name, three
   guesses, the colours and pose (it can skip an image and shift its numbering) and the odd feature.
   About half of the local model's misses were the local model's own.
2. Redraw the real misses by hand with big spec changes, not +-25 %: head height, muzzle length, ear
   shape, back line, tail. A shared low, long, thick-tailed pose reads as a lizard or a fox.
3. Look at before/after yourself, check the spec's comment for lineage marks that must stay, then
   ask a *fresh* Sonnet. Check all views and the shiny: its recolour multiplies the new coat.

## Making a weak model reliable (how these tools are built; do the same in new ones)

1. One narrow question per call, about one item. No multi-step instructions.
2. The answer is JSON with a schema; enums instead of free text wherever a grade is needed.
   `Client.ask_json` validates and re-asks with the error; an item that still fails is marked
   `error` in the report, never guessed.
3. Grade with code, not with the model: the model says what it sees, a keyword table decides.
4. Blind where possible: don't tell it the expected answer and then ask if it agrees.
5. Say what normal looks like ("a dark or grey scene is normal"), or everything gets flagged.
6. Temperature 0, cached, so two runs agree and a diff of two reports means something.
7. Every report states what it can't tell you.

Add a new batch job as `tools/strata/localmodel/<job>.py` (prompt, schema, `review`, `report`), a
subcommand in `local_model.py`, and a test with the fake server in `tools/strata/tests/`.

## A local model as a coding agent

Possible with any agent CLI that speaks the OpenAI API, but hold it to task cards. It works from
`AGENTS.md` (written for it), in its own worktree (strata-parallel-agents skill), and the lead
reviews the diff before any merge.

| Hand it | Why it is safe |
|---|---|
| Proportion and colour tweaks in one `sprites/specs/<plan>.py` | One file, instant render, `sprites` regrades it |
| New `.txt` playtest scenarios in the DSL | Runs or it doesn't; the harness reports |
| Widening keyword tables, test data, doc tables | Mechanical, covered by unit tests |
| First drafts of *questions* for the fact-check | Questions can't be wrong the way answers can |

Never hand it: C code, `lineages.h`, roster order or stats, Codex or field-note wording, merges,
or anything where "it compiles" is the only check. A task card states the one file it may edit,
the exact command that proves it worked, and the stop conditions from `AGENTS.md`.
