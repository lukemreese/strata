"""Hill-climb a species' sprite proportions against a local vision model.

The score is the probability that the model, shown the battle front, picks the right
animal from a short multiple-choice list (the right name, the wrong names it gave in the
last blind `sprites` run, and plan-mates). Options are rotated so the right one sits in
every position, and the probabilities come from the model's first-token log-probabilities,
so the score moves smoothly with the art instead of jumping between grades.

What may change: numeric knobs of the spec and its plan defaults, each within +-25 % of
its current value (`--range`), or within explicit bounds (`--knob name=lo:hi`). Colours,
spot patterns and scales are never touched: they are sourced choices or presentation.
Nothing is written into `specs/`; the report proposes a spec patch for a person to judge.

The climb optimises against this model and these options, so the result is checked with
a question it was never scored on: the open blind prompt from `sprites`. A climb that
raises the score but not the blind answer has learnt the test, not the animal.
"""

import json
import os
import random

from sprites import SPECIES_PLAN, TAXONOMY, roster, species as load_species
from sprites.core.build import Species, render_battle, render_overworld
from sprites.core.paths import write_png
from sprites.core.preview import blit, canvas

from . import sprites as blind
from .client import LocalModelError, read_bytes

LETTERS = "ABCDE"
# Knobs that are presentation, not anatomy: never climbed.
FIXED = {"front", "back", "icon", "ow", "shiny", "ramps", "spots", "eye_k", "footprint", "model"}
# The name a lay viewer would give, where the keyword tables' first word is too broad.
# Check it before a long climb: the fallback for a small_mammal plan is "mouse", whatever its size.
LABEL = {
    "heliobatis": "stingray", "lepisosteus": "gar (a fish)", "antilocapra": "pronghorn",
    "gastornis": "large flightless bird", "presbyornis": "duck",
    "cimolestes": "shrew", "loxolophus": "raccoon", "carsioptych": "pig", "hyopsodus": "weasel",
    "purgatorius": "tree shrew", "teilhardina": "tarsier", "omomys": "tarsier",
    "hesperocyon": "fox", "hyrachyus": "tapir",
}
# Anatomy a climb must keep, per species: (expression over the params, what it protects).
# Write one whenever a +-25 % box would let a proportion turn into another animal's.
RULES = {
    "heliobatis": [("disc_w >= disc_l * 1.05", "the disc is a little wider than long (Carvalho et al. 2004)"),
                   ("tail >= disc_l * 1.6", "a long whip tail")],
}
FILLER = ["dog", "lizard", "bird", "fish", "rodent", "horse", "turtle", "bear"]

PROMPT = ("This is a small pixel-art sprite of one real animal, enlarged. It may be living or extinct.\n"
          "Which of these is it?\n{options}\nAnswer with the letter only.")


def label(folder):
    return LABEL.get(folder) or blind.accept(folder)[0]


def decoys(folder, last=None, n=4):
    """Wrong answers worth beating: what the model said last time, then plan-mates' names
    (so the climb can't win by looking like a sibling), then fillers."""
    keys = blind.accept(folder)
    out = []

    def add(name):
        name = name.strip().lower()
        if name and not blind.matches(name, keys) and name not in out and len(out) < n:
            out.append(name)

    for g in (last or {}).get("guesses", []):
        add(g)
    plan = SPECIES_PLAN[folder]
    for other in TAXONOMY[plan][1]:
        if other != folder:
            add(label(other))
    for f in FILLER:
        add(f)
    return out


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def knobs(params, explicit=None, frac=0.25):
    """{path: (lo, hi, is_int)}. Paths reach into dicts one level down and into flat
    tuples or lists of numbers: "tail", "spine[1]", "head.ml", "leg.fr[0]"."""
    out = {}

    def add(name, x):
        if x:
            a, b = x * (1 - frac), x * (1 + frac)
            out[name] = (min(a, b), max(a, b), isinstance(x, int))

    def walk(prefix, v, depth):
        if _num(v):
            add(prefix, v)
        elif isinstance(v, (tuple, list)) and v and all(_num(x) for x in v):
            for i, x in enumerate(v):
                add(f"{prefix}[{i}]", x)
        elif isinstance(v, dict) and depth == 0:
            for k, x in v.items():
                walk(f"{prefix}.{k}", x, 1)

    for k, v in params.items():
        if k not in FIXED:
            walk(k, v, 0)
    for name, (lo, hi) in (explicit or {}).items():
        out[name] = (lo, hi, False)
    return out


def broken(folder, params):
    """The rules `params` break, as their descriptions."""
    out = []
    for expr, why in RULES.get(folder, []):
        names = {k: v for k, v in params.items() if isinstance(v, (int, float, tuple, dict))}
        if not eval(expr, {"__builtins__": {}}, names):  # noqa: S307 (expressions are ours, above)
            out.append(why)
    return out


def _path(name):
    """"leg.fr[0]" -> ("leg", "fr", 0); "tail" -> ("tail", None, None)."""
    idx = None
    if name.endswith("]"):
        name, i = name[:-1].split("[")
        idx = int(i)
    key, _, sub = name.partition(".")
    return key, sub or None, idx


def get(params, name):
    key, sub, idx = _path(name)
    v = params[key]
    if sub:
        v = v[sub]
    return v if idx is None else v[idx]


def put(spec, params, name, value):
    """A copy of `spec` with knob `name` set. A dict or tuple knob is rebuilt from the
    spec's value, else from the plan defaults in `params`, so other entries are kept."""
    key, sub, idx = _path(name)
    spec = dict(spec)
    base = spec[key] if key in spec else params[key]
    if sub:
        inner = dict(params.get(key) or {}, **(base or {})) if isinstance(base, dict) else dict(base)
        leaf = inner[sub]
        if idx is not None:
            t = list(leaf)
            t[idx] = value
            leaf = type(inner[sub])(t)
        else:
            leaf = value
        inner[sub] = leaf
        spec[key] = inner
    elif idx is not None:
        t = list(base)
        t[idx] = value
        spec[key] = type(base)(t)
    else:
        spec[key] = value
    return spec


def render(folder, spec, path, scale=blind.SCALE):
    """Front frame 0 of `spec`, drawn as `sprites` draws it for the model. Returns PNG bytes."""
    base = load_species(folder)
    sp = Species(folder, base.plan, spec, base.mass)
    pal = sp.palette
    front, _, _ = render_battle(sp, pal)
    render_overworld(sp, pal)  # every view must still fit its frame, or gen_sprite would refuse it
    img = canvas(64 * scale, 64 * scale, blind.BACKDROP)
    blit(img, front[0], pal.colors, 0, 0, scale)
    write_png(path, len(img[0]), len(img), img)
    return read_bytes(path)


def score(client, png, right, wrong):
    """Mean probability of the right answer over len(options) rotations."""
    names = [right] + wrong
    total = 0.0
    for r in range(len(names)):
        order = names[r:] + names[:r]
        letters = LETTERS[:len(order)]
        options = "\n".join(f"{L}) {n}" for L, n in zip(letters, order))
        probs = client.option_probs(PROMPT.format(options=options), letters, images=[png])
        total += probs[letters[order.index(right)]]
    return total / len(names)


def blind_check(client, png, folder):
    a = client.ask_json(blind.PROMPT, blind.SCHEMA, images=[png], max_tokens=400)
    return {"guesses": a["guesses"], "sees": a["sees"], "grade": blind.grade(a["guesses"], blind.accept(folder))}


def climb(client, folder, out, steps=60, frac=0.25, explicit=None, only=None, seed=1, last=None,
          wrong=None, log=print):
    base = load_species(folder)
    spec0 = dict(base.spec)
    params0 = base.p
    space = knobs(params0, explicit, frac)
    if only:
        missing = [k for k in only if k not in space]
        if missing:
            raise SystemExit(f"climb: {folder} has no climbable knob {', '.join(missing)} "
                             f"(have: {', '.join(space)})")
        space = {k: space[k] for k in only}
    if not space:
        raise SystemExit(f"climb: {folder} has no numeric knobs to climb")
    right = label(folder)
    wrong = wrong or decoys(folder, last)
    d = os.path.join(out, "climb", folder)
    os.makedirs(d, exist_ok=True)
    rng = random.Random(seed)

    def evaluate(spec, tag):
        try:
            png = render(folder, spec, os.path.join(d, tag + ".png"))
        except (SystemExit, Exception) as e:  # the art left its canvas: not a candidate
            return None, None, str(e)
        return png, score(client, png, right, wrong), None

    png0, s0, err = evaluate(spec0, "before")
    if err:
        raise SystemExit(f"climb: {folder} does not render: {err}")
    if broken(folder, params0):
        raise SystemExit(f"climb: {folder}'s current spec already breaks: {'; '.join(broken(folder, params0))}")
    best_spec, best, best_png = spec0, s0, png0
    trace = [{"step": 0, "score": s0, "accepted": True}]
    log(f"{folder}: right={right!r} wrong={wrong} score {s0:.3f}; knobs {', '.join(space)}")
    for step in range(1, steps + 1):
        params = Species(folder, base.plan, best_spec, base.mass).p
        name = rng.choice(sorted(space))
        lo, hi, is_int = space[name]
        cur = get(params, name)
        new = min(hi, max(lo, cur + rng.gauss(0, (hi - lo) / 4)))
        if is_int:
            new = int(round(new))
        else:
            new = round(new, 2)
        if new == cur:
            continue
        cand = put(best_spec, params, name, new)
        rules = broken(folder, Species(folder, base.plan, cand, base.mass).p)
        if rules:
            trace.append({"step": step, "knob": name, "from": cur, "to": new, "score": None,
                          "accepted": False, "error": "breaks: " + "; ".join(rules)})
            log(f"  [{step}/{steps}] {name} {cur} -> {new}: breaks {rules[0]}")
            continue
        png, s, err = evaluate(cand, "candidate")
        ok = s is not None and s > best + 0.005  # ignore noise-level gains
        trace.append({"step": step, "knob": name, "from": cur, "to": new, "score": s, "accepted": ok,
                      **({"error": err[:200]} if err else {})})
        if ok:
            best_spec, best, best_png = cand, s, png
            with open(os.path.join(d, "best.png"), "wb") as f:
                f.write(png)
        log(f"  [{step}/{steps}] {name} {cur} -> {new}: "
            f"{'error' if s is None else f'{s:.3f}'}{'  kept' if ok else ''}")
    if best_spec is spec0:
        with open(os.path.join(d, "best.png"), "wb") as f:
            f.write(png0)
    holdout = {}
    for k, png in (("before", png0), ("after", best_png)):
        try:
            holdout[k] = blind_check(client, png, folder)
        except LocalModelError as e:
            holdout[k] = {"grade": "error", "guesses": [], "sees": str(e)[:200]}
    changed = {k: (get(params0, k), get(Species(folder, base.plan, best_spec, base.mass).p, k))
               for k in space}
    changed = {k: v for k, v in changed.items() if v[0] != v[1]}
    result = {"folder": folder, "plan": SPECIES_PLAN[folder], "right": right, "wrong": wrong,
              "before": s0, "after": best, "changed": changed, "holdout": holdout, "trace": trace,
              "patch": {k: best_spec[k] for k in best_spec if best_spec[k] != spec0.get(k)}}
    with open(os.path.join(d, "climb.json"), "w") as f:
        json.dump(result, f, indent=1, default=str)
    return result


def report(results, model):
    lines = ["# Sprite climb", "",
             f"Model: `{model}`. Score: probability of picking the right animal from the options, "
             "averaged over rotations. **Holdout** is the open blind question from `sprites`, never "
             "scored during the climb: trust a climb only when it improves too.", "",
             "Nothing here is applied. Open `climb/<folder>/before.png` and `best.png`, and copy a patch "
             "into `tools/strata/sprites/specs/<plan>.py` only if the animal is still right.", ""]
    for r in results:
        h = r["holdout"]
        lines += [f"## {r['folder']} ({r['plan']})", "",
                  f"Options: **{r['right']}** vs {', '.join(r['wrong'])}. "
                  f"Score {r['before']:.3f} -> **{r['after']:.3f}**.", ""]
        for k in ("before", "after"):
            lines.append(f"- holdout {k}: `{h[k]['grade']}` ({', '.join(h[k]['guesses'])}): {h[k]['sees']}")
        lines.append("")
        if r["changed"]:
            lines += ["| Knob | Was | Climbed to |", "|---|---|---|"]
            lines += [f"| `{k}` | {a} | {b} |" for k, (a, b) in r["changed"].items()]
            lines += ["", "Spec patch:", "", "```python",
                      ", ".join(f"{k}={v!r}" for k, v in r["patch"].items()), "```"]
        else:
            lines.append("No change beat the start.")
        lines.append("")
    return "\n".join(lines)


def last_blind(out):
    """Last `sprites` run's rows by folder, if there is one."""
    path = os.path.join(out, "sprites.json")
    if not os.path.exists(path):
        return {}
    with open(path) as f:
        return {r["folder"]: r for r in json.load(f).get("rows", [])}


def misses(out):
    return [f for f, r in last_blind(out).items() if r.get("grade") == "miss"]


__all__ = ["climb", "report", "score", "decoys", "knobs", "label", "last_blind", "misses", "roster"]
