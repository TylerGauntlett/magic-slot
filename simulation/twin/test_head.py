"""The twin's head is cad's (T-0516): `head.DRAWN` against the figures in cad's files.

    python3 -m pytest simulation/twin/test_head.py          fails when cad has moved
    python3 simulation/twin/test_head.py --write            write cad's figures into head.py
"""
import ast
import sys
from pathlib import Path

import head

NAMES = ("SETBACKS", "POST_SPACING", "POST_TIP_R", "POST_OUT", "LEG_SPACING", "LEG", "LEG_Z0", "SPRING_XY", "SPRING_BORE",
         "TUBE_WALL", "TUBE_Z0", "CAGE_HALF", "LIP_Z", "TRIP")


def from_cad() -> dict:
    """`NAMES` worked out from the assignments of `pick_head.py` and the files it takes figures from."""
    root = Path(__file__).resolve().parents[2]
    files = {"": root / "cad" / "parts" / "pick_head.py", "R": root / "cad" / "parts" / "retriever_envelope.py",
             "s016": root / "cad" / "bought" / "s016.py", "P": root / "simulation" / "twin" / "params.py"}
    found: dict = {}

    def assigned(module: str) -> dict:
        if module not in found:
            found[module] = {}
            for node in ast.parse(files[module].read_text()).body:
                if isinstance(node, ast.Assign):
                    for to in node.targets:
                        names, values = ([to], [node.value]) if isinstance(to, ast.Name) else (
                            (to.elts, node.value.elts) if isinstance(to, ast.Tuple) and isinstance(node.value, ast.Tuple) else ((), ()))
                        found[module].update((n.id, v) for n, v in zip(names, values) if isinstance(n, ast.Name))
        return found[module]

    def value(e, module: str):
        if isinstance(e, ast.Constant):
            return e.value
        if isinstance(e, ast.Tuple):
            return tuple(value(v, module) for v in e.elts)
        if isinstance(e, ast.Name):
            return value(assigned(module)[e.id], module)
        if isinstance(e, ast.Attribute):
            return value(assigned(e.value.id)[e.attr], e.value.id)
        if isinstance(e, ast.Subscript):
            return value(e.value, module)[value(e.slice, module)]
        if isinstance(e, ast.UnaryOp) and isinstance(e.op, ast.USub):
            return -value(e.operand, module)
        if isinstance(e, ast.BinOp):
            a, b = value(e.left, module), value(e.right, module)
            return {ast.Add: lambda: a + b, ast.Sub: lambda: a - b, ast.Mult: lambda: a * b, ast.Div: lambda: a / b}[type(e.op)]()
        raise ValueError(f"head.py cannot work out {ast.unparse(e)!r}: teach `from_cad` or simplify cad's line")

    def rounded(v):
        return tuple(map(rounded, v)) if isinstance(v, tuple) else round(float(v), 4)
    return {n: rounded(value(ast.Name(n), "")) for n in NAMES}


def test_the_twins_head_is_cads():
    assert from_cad() == head.DRAWN, "cad's head has moved: python3 simulation/twin/test_head.py --write"


def test_the_parts_stand_where_cad_draws_them():
    """In the motion frame, y turned round: the tube on the +y side; the posts' tips behind the lip by the fitted set-back."""
    by = {}
    for name, x0, x1, y0, y1, z in head.PLUNGER:
        by.setdefault(name, []).append((x0, x1, y0, y1, z))
    (tube,), d = by["spring tube"], head.DRAWN
    assert tube[2] > 0 > tube[0] and tube[4] == d["TUBE_Z0"] and len(by["leg"]) == 2
    assert min(p[4] for p in by["post"]) == d["SETBACKS"][1] and max(p[1] for p in by["post"]) == d["POST_SPACING"] / 2 + d["POST_TIP_R"]
    assert min(p[-1] for p in head.PLUNGER) > 0 and head.CAGE[-1] > max(p[-1] for p in head.PLUNGER)


def write() -> None:
    me = Path(head.__file__)
    text = me.read_text()
    a, b = text.index("\nDRAWN = ") + 1, text.index("# end of what --write writes")
    me.write_text(text[:a] + "DRAWN = {\n" + "".join(f"    {k!r}: {v!r},\n" for k, v in from_cad().items()) + "}\n" + text[b:])


if __name__ == "__main__":
    write() if "--write" in sys.argv else sys.exit(from_cad() != head.DRAWN)
