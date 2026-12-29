"""The outside of the head, for what a calibration touch meets besides the cup's lip (T-0516).

`Built.surface` (`as_built.py`) knows the lip alone. The head as cad draws it (`cad/parts/pick_head.py`) also has, near the
lip's height: the two peel posts, the legs that carry them, the spring's tube, and the cage. The first three hang on the
**plunger**: whichever lands first pushes it up and trips the cup's switch, and the job takes that height for the lip's. The
**cage** hangs from the carriage: where it lands first nothing trips, and the lift drives it onto the wall.

`DRAWN` below is cad's figures as `from_cad()` reads them out of cad's files (their text: build123d is not needed). It is kept
here because the Pi and the browser's playground carry the twin without `cad/`. Never edit it by hand:

    python3 simulation/twin/head.py            compare it with cad; exit 1 when cad has moved
    python3 simulation/twin/head.py --write    write cad's figures into this file

`test_calibration.py` makes the same comparison. Simplified: boxes, and the domes and slants of the posts in slices along their
middle lines, so a post's flank can land a few tenths of a mm later here than in the solids. Not contact physics: a part that
lands on a slope trips the switch as on a flat `[assumed]`.
"""
from __future__ import annotations

import ast
import math
import sys
from pathlib import Path

# written by --write: cad's names and figures, mm, in pick_head.py's frame (z over the relaxed lip, +y toward the corridor)
DRAWN = {
    'SETBACKS': (2.0, 2.5, 3.0),
    'POST_SPACING': 34.0,
    'POST_TIP_R': 3.0,
    'POST_OUT': 2.0,
    'LEG_SPACING': 30.0,
    'LEG': 7.0,
    'LEG_Z0': 9.0,
    'SPRING_XY': (-16.5, -12.0),
    'SPRING_BORE': 3.5,
    'TUBE_WALL': 1.45,
    'TUBE_Z0': 5.6857,
    'CAGE_HALF': 19.5,
    'LIP_Z': (26.0, 27.5),
    'TRIP': 1.0,
}
# end of what --write writes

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


def parts(d: dict) -> list[tuple]:
    """What hangs on the plunger: (name, x0, x1, y0, y1, lowest z over the relaxed lip), the cup's axis at 0, in the MOTION
    frame: ICD-01 section 1's Y runs against the head frame's y. The posts are the fitted pair, the middle set-back."""
    r, tip, back = d["POST_TIP_R"], d["POST_SPACING"] / 2, d["SETBACKS"][1]
    leg, foot, out = d["LEG"] / 2, d["LEG_Z0"], d["POST_OUT"]
    tube, (sx, sy) = d["SPRING_BORE"] / 2 + d["TUBE_WALL"], d["SPRING_XY"]
    got = [("spring tube", sx - tube, sx + tube, -sy - tube, -sy + tube, d["TUBE_Z0"])]
    for side in (-1, 1):
        x, xt = side * d["LEG_SPACING"] / 2, side * tip
        got.append(("leg", x - leg, x + leg, -leg, leg, foot))
        for i in range(-6, 7):                                  # the dome, along x and along y
            u = i * r / 6
            z = back + r - math.sqrt(r * r - u * u)
            got += [("post", xt + u, xt + u, 0.0, 0.0, z), ("post", xt, xt, u, u, z)]
        for i in range(1, 5):                                   # the slant from the dome in to the leg: its underside
            q = xt - side * (r + out * i / 4)
            got.append(("post", q, q, 0.0, 0.0, foot - out + out * i / 4))
    return got


def cage(d: dict) -> tuple:
    """The cage's footprint and its underside over the relaxed lip while nothing has tripped (its lip, `LIP_Z`)."""
    h = d["CAGE_HALF"]
    return ("cage", -h, h, -h, h, d["LIP_Z"][0])


PLUNGER, CAGE, TRIP_MM = parts(DRAWN), cage(DRAWN), DRAWN["TRIP"]


def main() -> int:
    drawn = from_cad()
    if "--write" in sys.argv:
        me = Path(__file__)
        text = me.read_text()
        a, b = text.index("\nDRAWN = ") + 1, text.index("# end of what --write writes")
        me.write_text(text[:a] + "DRAWN = {\n" + "".join(f"    {k!r}: {v!r},\n" for k, v in drawn.items()) + "}\n" + text[b:])
        return 0
    apart = {k: (DRAWN.get(k), v) for k, v in drawn.items() if DRAWN.get(k) != v}
    print("the twin's head is cad's" if not apart else f"cad has moved (here, cad's): {apart}\nrun: python3 simulation/twin/head.py --write")
    return 1 if apart else 0


if __name__ == "__main__":
    sys.exit(main())
