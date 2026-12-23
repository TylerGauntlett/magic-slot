"""How often a correct job on a calibrated built wall doubts a tray, and how the feed tray ends after it was put back
(finding T-0339). Uses the service's own tests' walls: `python3 lanes/app/tray_floor.py [walls]` (default 40, at 2, 3
and 4 columns). Everything behind the figures is `[assumed]`: `as_built.ASSUMED`, touch sd 0.030 mm, TH-Y3."""
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "software/service"), str(ROOT / "simulation/twin")]
import test_pickplace as TP  # noqa: E402
from pickplace import Stop  # noqa: E402

walls = int(sys.argv[1]) if len(sys.argv) > 1 else 40


def job(seed, columns, dz):
    """Four cards filed, one retrieved, one rejected and brought back, the trays taken out and seated `dz` off, twice."""
    twin, m, w, feed = TP.calibrated_wall(["a", "b", "c", "d"], columns=columns, seed=seed)
    try:
        for _ in range(4):
            m.intake(TP.A)
        for sign in (1, -1):
            for tray in (m.output, m.reject):
                TP.reseat(twin, m, tray, sign * dz)
            m.transfer(TP.A, m.output, "deliver")
            m.transfer(TP.A, m.reject, "reject")
            for tray in (m.output, m.reject):
                TP.reseat(twin, m, tray, sign * dz)
            m.transfer(m.reject, TP.B)
            m.transfer(m.output, TP.B)
            m.transfer(TP.B, TP.A)
            m.transfer(TP.B, TP.A)
    except Stop:
        pass
    return bool(TP.doubts(m))


def feed_end(seed, dz):
    twin, m, w, feed = TP.calibrated_wall(["a", "b"], columns=2, seed=seed)
    TP.reseat(twin, m, m.input, dz)
    try:
        for _ in range(3):
            m.intake(TP.A)
    except Stop as stop:
        return f"{stop.kind}, {len(twin.pockets[feed].stack)} left"


for dz in (0.0, 0.2, 0.3, 0.4, 0.45, 0.5):
    bad = {c: sum(job(s, c, dz) for s in range(walls)) for c in (2, 3, 4)}
    print(f"seat +-{dz}: walls of {walls} with a doubt, by columns: {bad}")
for dz in (-0.5, -0.3, -0.1, 0.0, 0.1, 0.3, 0.5):
    print(f"feed tray {dz:+}: {dict(Counter(feed_end(s, dz) for s in range(walls)))}")
