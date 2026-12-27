"""How often a correct job doubts a tray when each seating draws its own height (T-0368), over the service's own tests' walls:
`python3 lanes/sim/tray_seats.py [walls]` (default 40 at each of 2, 3 and 4 columns). `lanes/app/tray_floor.py` asks the same
with every seating at one height; here the calibration itself may also have found the tray at another seat than its first.
[computed from assumed]: `as_built.ASSUMED`, touch sd 0.030 mm, TH-Y3."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "software/service"), str(ROOT / "simulation/twin")]
import test_pickplace as TP  # noqa: E402
from pickplace import Stop  # noqa: E402

walls = int(sys.argv[1]) if len(sys.argv) > 1 else 40


def seat(twin, m, tray):
    """Out and in again, the height drawn by the twin."""
    twin.pull_tray(tray)
    m.tray_opened(tray)
    twin.push_tray(tray)
    m.tray_closed(tray)


def job(seed, columns, z, again):
    """Four cards filed, then two rounds: retrieved and reject tray put back, a card to each, put back, both cards filed.
    `again`: every tray was taken out and put back once before the wall was calibrated. Returns (doubted, stopped)."""
    errors = TP._replace(TP.BUILT, tray_z_mm=z)
    twin, m, w, feed = TP.by_column(columns, ["a", "b", "c", "d"], noise=0.030, build=errors, seed=seed)
    if again:
        for tray in (m.input, m.output, m.reject):
            twin.pull_tray(tray), twin.push_tray(tray)
    m.calibrate_wall()
    try:
        for _ in range(4):
            m.intake(TP.A)
        for _ in range(2):
            for tray in (m.output, m.reject):
                seat(twin, m, tray)
            m.transfer(TP.A, m.output, "deliver")
            m.transfer(TP.A, m.reject, "reject")
            for tray in (m.output, m.reject):
                seat(twin, m, tray)
            for tray in list(m.tray_items):               # it reads lower than it was: were cards taken? (T-0342)
                m.tray_answered("put_back", tray)
            m.transfer(m.reject, TP.B)
            m.transfer(m.output, TP.B)
            m.transfer(TP.B, TP.A)
            m.transfer(TP.B, TP.A)
    except Stop as stop:
        return bool(TP.doubts(m)), stop.kind
    return bool(TP.doubts(m)), None


for again in (False, True):
    for z in (0.0, 0.2, 0.3, 0.4, 0.5):
        got = [job(s, c, z, again) for c in (2, 3, 4) for s in range(walls)]
        stops = sorted({k for _, k in got if k})
        print(f"{'calibrated on a later seating' if again else 'calibrated on the first seating'}, seats within +-{z}: "
              f"{sum(d for d, _ in got)} of {len(got)} walls with a doubt, {sum(k is not None for _, k in got)} stopped {stops}", flush=True)
