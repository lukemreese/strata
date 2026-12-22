"""derive(base, **changes): a new species spec from a relative's. Dicts merge key by key (so
`body=dict(L=20)` keeps the other body numbers); every other value, lists included, is
replaced. The base spec is never modified."""

import copy


def _merge(out, changes, top=False):
    for k, v in changes.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict) and not (top and k == "shiny"):
            _merge(out[k], v)
        else:
            out[k] = v
    return out


def derive(base, /, **changes):
    return _merge(copy.deepcopy(base), changes, top=True)
