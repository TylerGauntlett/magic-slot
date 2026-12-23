"""How intake ends when the feed tray was put back higher or lower than it was calibrated (finding T-0346), and what the
ending costs in the twin's seconds. Uses the service's own tests' walls: `python3 lanes/app/feed_end.py [walls]` (default 40,
at each of 2, 3 and 4 columns). Everything behind the figures is `[assumed]`: `as_built.ASSUMED`, touch sd 0.030 mm, TH-Y3."""
import statistics
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "software/service"), str(ROOT / "simulation/twin")]
import test_pickplace as TP  # noqa: E402
from pickplace import Stop  # noqa: E402

walls = int(sys.argv[1]) if len(sys.argv) > 1 else 40


def end(seed, columns, dz, missed=0.0):
    """Two cards loaded on a tray `dz` off: how intake stops, what is left on it, and the last (empty) cycle's seconds."""
    twin, m, w, tray = TP.calibrated_wall([], columns=columns, seed=seed)
    TP.reseat(twin, m, tray, dz)
    twin.load(tray, ["b", "a"])
    for _ in range(5):
        before = twin.clock_s
        try:
            m.intake(TP.A)
        except Stop as stop:
            wrong = " +doubt" if TP.doubts(m) else ""
            return f"{stop.kind}, {len(twin.pockets[tray].stack)} left{wrong}", twin.clock_s - before


def empty_reading(seed, columns):
    twin, m, w, tray = TP.calibrated_wall([], columns=columns, seed=seed)
    return [m._probe(tray) for _ in range(5)]


for dz in (-0.6, -0.5, -0.45, -0.3, 0.0, 0.3, 0.45, 0.5, 0.6):
    got = [end(s, c, dz) for c in (2, 3, 4) for s in range(walls)]
    print(f"feed tray {dz:+}: {dict(Counter(g[0] for g in got))}, last cycle {statistics.mean(g[1] for g in got):.1f} s")
reads = [r for c in (2, 3, 4) for s in range(walls) for r in empty_reading(s, c)]
print(f"an empty tray seated as calibrated reads {min(reads):+.3f} to {max(reads):+.3f} mm, sd {statistics.pstdev(reads):.3f}")
