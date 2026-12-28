"""Every position on the page is typed once (ADR-0023 OP-5, read by its Amendment 2; T-0110, T-0475). Standard library only.

A part of `demo/components.json` that names cad's box (`cad.ref`) takes its place from cad (`build.py place_from_cad()`). What it may
say of its own is how it sits *in* that box: `at` (a fraction of the box), `flush` (its side against the box's), `offset_mm`; a run says
the same of each point in cad's room. A coordinate of the wall frame beside a cad reference is the same position typed a second time:
two numbers that can disagree. `typed_twice()` lists them. `build.py --check` fails on any, and `meta/order_point.py` reads OP-5 from it.
"""


def typed_twice(components: dict, same_part: dict) -> list:
    """One line per place typed beside cad's. `components` is demo/components.json, `same_part` the table of that name in demo/blueprint.json."""
    out = []
    entries = {e["id"]: e for e in components["components"] + components["paths"]}
    for iid, ids in same_part.items():
        for cid in ids:
            if cid in entries and not (entries[cid].get("cad") or {}).get("ref"):
                out.append(f"{cid}: is cad's {iid}, but has no cad reference, so its place is its own")
    for e in entries.values():
        ref = (e.get("cad") or {}).get("ref")
        if not ref:
            continue                                    # nothing in cad's manifest or envelopes to repeat
        if "points_mm" in e:
            first, last = e["cad"].get("points", [0, len(e["points_mm"]) - 1])
            own = [i for i, p in enumerate(e["points_mm"]) if first <= i <= last and not isinstance(p, dict)]
            if own:
                out.append(f"{e['id']}: points {own} are typed in the wall frame, but lie in cad's {ref}: say where in it")
        elif e.get("position_mm") is not None:
            out.append(f"{e['id']}: states position_mm {e['position_mm']}, but its place is cad's {ref}: delete the line or change cad")
    return out
