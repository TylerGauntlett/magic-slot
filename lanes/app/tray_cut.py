"""How a cut just after a card lands on a tray that was put back ends, over many built walls (finding T-0347):
`python3 lanes/app/tray_cut.py [walls]` (default 40, at 2, 3 and 4 columns). The service's own tests' walls; everything
behind the figures is `[assumed]`: `as_built.ASSUMED`, touch sd 0.030 mm, TH-Y3."""
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "software/service"), str(ROOT / "simulation/twin")]
import test_pickplace as TP  # noqa: E402
from pickplace import Machine  # noqa: E402

walls = int(sys.argv[1]) if len(sys.argv) > 1 else 40


def end(seed, columns, dz, tray, point, where):
    """One card filed and taken to `tray`, which was put back `dz` off; the power goes at `point`; the service starts."""
    twin, m, w, feed = TP.calibrated_wall(["a", "b"], columns=columns, seed=seed)
    m.intake(TP.A), m.intake(TP.A)
    TP.reseat(twin, m, tray, dz)
    if point == "source touch":
        TP.cut_in_the_source_touch(twin, m, lambda: TP.cut(twin))
    else:
        TP.cut_at(m, twin, point, where)
    try:
        m.transfer(TP.A, tray, "deliver")
        return "no source touch"
    except TP.PowerCut:
        pass
    m2 = Machine(twin, m.db)
    right = TP.catalog.diff(twin, m2.db) == {}
    return f"{m2.state}{', doubted' if TP.doubts(m2) else ''}{'' if right else ', catalog wrong'}"


for point, where in (("released", "here"), ("source touch", "here"), ("carrying", "corridor")):
    for dz in (-0.5, -0.45, -0.3, 0.0, 0.3, 0.45, 0.5):
        got = Counter(end(s, c, dz, t, point, where) for s in range(walls) for c in (2, 3, 4) for t in (TP.OUTPUT, TP.REJECT))
        print(f"cut at {point} ({where}), tray {dz:+}: {dict(got)}", flush=True)
