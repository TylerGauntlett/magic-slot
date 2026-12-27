"""How a jam cleared on a tray that was put back ends, over many built walls (finding T-0364):
`python3 lanes/app/tray_jam.py [walls]` (default 40, at 2, 3 and 4 columns). The service's own tests' walls; everything
behind the figures is `[assumed]`: `as_built.ASSUMED`, touch sd 0.030 mm, TH-Y3. To compare with another `pickplace.py`,
put it in place of this one."""
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "software/service"), str(ROOT / "simulation/twin")]
import test_pickplace as TP  # noqa: E402
from pickplace import Stop  # noqa: E402

walls = int(sys.argv[1]) if len(sys.argv) > 1 else 40


def end(seed, columns, dz, tray, said, did, two):
    """Three cards filed, `tray` put back `dz` off, the next card (or two) stuck in its mouth; the person does `did`, says `said`."""
    twin, m, w, feed = TP.calibrated_wall(["a", "b", "c"], columns=columns, seed=seed)
    for _ in range(3):
        m.intake(TP.A)
    TP.reseat(twin, m, tray, dz)
    if two:
        twin.force_next("double")
    twin.force_next("jam")
    try:
        m.transfer(TP.A, tray, "deliver")
        raise SystemExit("no jam")
    except Stop:
        pass
    twin.clear_jam(tray, did)
    m.jam_cleared(said)
    wrong, doubted = set(TP.catalog.diff(twin, m.db)), m.suspect
    return ", ".join([*(["wrong and not doubted"] if wrong - doubted else []), *(["right but doubted"] if doubted - wrong else [])]) or "as it is"


for name, said, did, two in (("right answer, one card", None, None, False), ("right answer, two cards", None, None, True),
                             ("wrong answer, one card", "top", "out", False), ("wrong answer, one card", "out", "top", False)):
    for dz in (-0.5, -0.45, -0.3, 0.0, 0.3, 0.45, 0.5):
        got = Counter(end(s, c, dz, t, said or a, did or a, two) for s in range(walls) for c in (2, 3, 4)
                      for t in (TP.OUTPUT, TP.REJECT) for a in (("top", "out") if said is None else (said,)))
        print(f"{name}{f' (said {said}, did {did})' if said else ''}, tray {dz:+}: {dict(got)}", flush=True)
