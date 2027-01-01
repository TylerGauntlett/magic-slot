#!/usr/bin/env python3
"""How much filament the printed set takes, estimated from cad's meshes layer by layer (T-0469). NOT a slicer.

Superseded by T-0506: the register counts a slicer's grams (cad/sliced.json). Kept to compare, for a piece no slicer has seen.

The register needs a number of spools, and `PRINT_FILL` (printed mass / solid mass, 0.35) was a guess. Most of the big
pieces are thin walls, which print nearly solid, so this counts each piece's layers: two wall lines all round (0.87 mm),
solid skin within 1.0 mm of air above and 0.6 mm of air below, and 15 % infill in what is left. The settings are a common
0.4 mm nozzle profile and are [assumed]; so are no supports, no purge and no failed prints. It asks nothing of `--check`.

  python3 cad/build.py --no-blueprint                  (or the `print-files` artifact of a green `cad` run)
  pip install trimesh shapely networkx rtree scipy
  python3 lanes/bom/fill_estimate.py cad/out
"""
import pathlib, sys

WALL, TOP, BOTTOM, INFILL, STEP = 0.87, 1.0, 0.6, 0.15, 0.2     # mm, mm, mm, share, mm between the layers read; all [assumed]


def printed_mm3(stl, step=STEP):
    """(printed, solid) volume of one mesh, mm3, as layers of `step`."""
    import numpy as np, trimesh
    from shapely.ops import unary_union
    from shapely.geometry import Polygon
    m = trimesh.load_mesh(stl)
    zs = np.arange(m.bounds[0][2] + step / 2, m.bounds[1][2], step)
    layers = []
    for s in m.section_multiplane([0, 0, 0], [0, 0, 1], zs):
        layers.append(unary_union([p.buffer(0) for p in s.polygons_full]) if s is not None else Polygon())
    up, down = round(TOP / step), round(BOTTOM / step)
    printed = 0.0
    for i, layer in enumerate(layers):
        inner = layer.buffer(-WALL)
        for j in list(range(i - down, i)) + list(range(i + 1, i + up + 1)):
            if inner.is_empty:
                break
            inner = inner.intersection(layers[j]) if 0 <= j < len(layers) else Polygon()
        printed += (layer.area - inner.area * (1 - INFILL)) * step
    return printed, sum(l.area for l in layers) * step


def main(folder):
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    import build_bom as b
    petg = [p for p, why in b.PRINTED_LEFT_OUT.items() if why.startswith("PETG")]
    add = {p: n for p, n, _ in b.ADDON_PRINTED if p not in b.CLEAR_IN_MACHINE}
    pla = {p: b.STARTER_PRINTED.get(p, 0) + add.get(p, 0) for p in (set(b.STARTER_PRINTED) | set(add)) - set(b.CLEAR_IN_MACHINE)}
    one = {p: printed_mm3(pathlib.Path(folder) / f"{p}.stl") for p in sorted(set(pla) | set(petg))}
    for p, (a, s) in sorted(one.items(), key=lambda kv: -kv[1][0] * pla.get(kv[0], 1)):
        print(f"{p:20} x{pla.get(p, 1)}  solid {s / 1000:7.1f} cm3  printed {a / 1000:7.1f} cm3  {a / s:.2f}")
    for name, pieces, rho in (("PLA, first build", pla, 1.24), ("  of it the add-on column", add, 1.24), ("PETG", dict.fromkeys(petg, 1), 1.27)):
        a, s = (sum(one[p][k] * n for p, n in pieces.items()) / 1000 for k in (0, 1))
        print(f"{name}: solid {s * rho:.0f} g, printed {a * rho:.0f} g, share {a / s:.2f}")


if __name__ == "__main__":
    main(sys.argv[1])
