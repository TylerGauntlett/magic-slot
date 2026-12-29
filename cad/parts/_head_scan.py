"""Where the calibration brings the pick head down, and whether the cup's lip lands first there (T-0517). Not a machine part.

`pick_head.scan_clearance()` asks about the lip ON a lead-in and nothing else; the fault T-0488 found was a try that comes down
beside one. This runs the calibration job itself on the twin, with the head's solids to answer each touch.

    python3 cad/parts/_head_scan.py        the clearance at every place, about 20 s; the check is cad/tests/test_head_scan.py

In a file of its own because it needs the twin and the job: `pick_head.py` is imported by checks that need neither.
"""
import math
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parents[1] / "simulation" / "twin"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import pick_head as H   # noqa: E402
import as_built as B   # noqa: E402
import calibrate as C   # noqa: E402  the job (ICD-03 section 6 b)
import params as P   # noqa: E402
import twin as T   # noqa: E402

SCAN_BAR = 1.0             # mm the lip must land before anything else: the least set-back B-002 allows a post (SETBACKS' range) [assumed design value]


def _stands(under, ux, uy, cells, cell=H.SCAN_CELL):
    """The lip's height over the bin's underside when the first point of `under` meets the wall, the cup at (ux, uy) from the
    pocket's centre. `cells`: the pockets round it as the twin has them (`as_built.Built._cells`)."""
    lo = -(H.HALF + 2.0) + cell * np.arange(len(under))
    top, wide, best = P.POCKET_WALL_TOP_MM, P.LEAD_IN_WIDTH_MM, -math.inf
    for x0, x1, y0, y1, cx, cy, walls, dz, inside in cells:
        h, over, cut = [], [], []
        for axis, a, b, c, u in (("x", x0, x1, cx, ux), ("y", y0, y1, cy, uy)):
            left, right = lo + u, lo + u + cell
            in_ = (right > a) & (left < b)
            left, right = np.maximum(left[in_], a) - c, np.minimum(right[in_], b) - c
            z = np.full(len(left), -np.inf)
            free = np.ones(len(left), bool)
            for side, far, near in ((-1, -left, -right), (1, right, left)):
                w = walls[(axis, side)]
                foot = w.edge - wide
                z = np.where(far > foot, np.maximum(z, top - w.height * np.maximum(0.0, w.edge - far) / wide), z)
                free &= near < foot
            h.append(z), over.append(free), cut.append(in_)
        if not (cut[0].any() and cut[1].any()):
            continue
        ground = np.maximum(h[0][:, None], h[1][None, :])
        ground = np.where(over[0][:, None] & over[1][None, :], np.maximum(ground, inside), ground) + dz
        best = max(best, float((ground - under[np.ix_(cut[0], cut[1])]).max()))
    return best


def calibration_scan(job=None, built_walls=2, drawn_only=False, cell=H.SCAN_CELL):
    """Bring the drawn head down at every place the calibration goes, and say what lands first and by how much.

    The places are the job's: `simulation/twin/calibrate.Job` (ICD-03 section 6 b; the service's job inherits its searches) is run on
    the twin, and only what a touch meets is answered from here, by `pick_head.py`'s solids instead of the twin's boxes. So a change of
    the search, of the pocket or of the head all move this result. `job`: another job class, for a test. `drawn_only`: only the wall
    and the cup exactly as drawn (seconds), for a test that expects a fault.

    The walls: every pocket of the level that holds the trays, all pockets as drawn and all 3.0 mm off (the most the job accepts)
    toward each corner, with the drawn cup's lip and the least one the search is made for, the pocket itself and its neighbours each
    empty and full; then `built_walls` whole runs on walls built with the twin's assumed errors, where neighbours stand apart.

    Returns the places and the list of what stopped a run (empty for a sound job). The places: {(touch, row, lands on): [worst clearance in mm, how many, where]}. `touch`: "centre", "wall top", or the wall searched
    ("x-", "x+", "y-", "y+", motion frame); `lands on`: "land", "slope", "floor" or "pile", what is under the LIP there. The
    clearance is how much higher the lip still is when the next part of the head would land, the cage and the plate counted TRIP
    lower (the switch must have tripped by then). Negative: that part lands first. The cup's own body, 1.3 mm outside its lip, is
    rubber and is left out."""
    job = job or C.Job
    hung = H.underside([(H.plunger(), 0.0), (H.both_posts(min(H.SETBACKS)), 0.0), (H.bought_parts()["fitting"], 0.0)], cell)   # the lowest post of the three
    body = H.underside([(H.cage(), 0.0), (H.mount(), 0.0)], cell)
    out, stopped = {}, []

    def watched(t):
        """The twin `t`, its touches answered by the solids and noted in `out`."""
        plain = t.cal_touch

        def meets(pid, ux, uy, inside, around):
            h, slope = t.built.surface(pid, ux, uy, inside)
            lip_on = "slope" if slope else "land" if h > P.POCKET_WALL_TOP_MM - 1e-6 else "floor" if inside == t.pockets[pid].floor_mm else "pile"
            cells, r = t.built._cells(pid, inside, around), t.built.lip_r
            beyond = [c for c in cells if c[4:6] != (0.0, 0.0)]                 # the lip over a pocket next door, as the twin has it
            h = max(h, B._highest(ux - r, ux + r, uy, uy, beyond), B._highest(ux, ux, uy - r, uy + r, beyond))
            on_plunger, on_cage = _stands(hung, ux, uy, cells, cell), _stands(body, ux, uy, cells, cell)
            t.scan = lip_on, min(h - on_plunger, h - H.TRIP - on_cage), (pid, round(ux, 2), round(uy, 2), round(r, 2))
            if on_cage > h - H.TRIP:
                return on_cage, "cage"
            return (on_plunger, "plunger") if on_plunger > h else (h, "slope" if slope else "lip")

        def cal_touch(pid, dx, dy):
            t.scan = None
            try:
                return plain(pid, dx, dy)
            finally:
                if t.scan:                                                      # not refused
                    name = ("centre" if not dx and not dy else "wall top" if abs(dx) == P.PITCH_X_MM / 2 else
                            ("x" if dx else "y") + ("+" if dx + dy > 0 else "-"))
                    lip_on, clear, at = t.scan
                    row = out.setdefault((name, "front" if t.pockets[pid].row else "rear", lip_on), [math.inf, 0, None])
                    row[1] += 1
                    if clear < row[0]:
                        row[0], row[2] = clear, at
        t.built.meets, t.cal_touch = meets, cal_touch
        t.home(), t.measure_wall()
        return t

    def twin(errors, seed=0):
        return T.Twin(layout=P.ENCLOSED_LAYOUT, build=errors, build_seed=seed,
                      params=P.Params(faults=P.FaultRates(), touch_noise_mm=0.0, place_error_mm=0.0, seed=seed))
    m = P.MAX_POCKET_OFFSET_MM - 0.01          # on the limit itself the least lip's edge stands exactly on the foot of the slope: neither on nor beside it
    t = watched(twin(B.BuildErrors()))
    level = t.pockets[t.layout.trays[0]].level
    ids = [p for p, q in t.pockets.items() if q.level == level]
    for r in (H.CUP_LIP_D / 2,) if drawn_only else (H.CUP_LIP_D / 2, C.LIP_LEAST):
        t.built.lip_r = r
        for off in ((0.0, 0.0),) if drawn_only else ((0.0, 0.0), (m, m), (m, -m), (-m, m), (-m, -m)):
            t.misplaced = {p: off for p in range(1, t.wall.positions + 1)}
            for own in (0, P.POCKET_CAPACITY):
                for near in (0, P.POCKET_CAPACITY):
                    for p in ids:
                        for q in ids:
                            t.pockets[q].stack[:] = ["card"] * (own if q == p else near)
                        try:
                            job(t).walls(p)
                        except C.CalibrationStopped as e:
                            stopped.append(str(e))
    for seed in range(0 if drawn_only else built_walls):
        for cards in (0, P.POCKET_CAPACITY):
            t = watched(twin(replace(B.ASSUMED, lip_r=(H.CUP_LIP_D / 2,) * 2), seed))
            for q in t.pockets.values():
                q.stack[:] = ["card"] * cards
            try:
                job(t).run()
            except C.CalibrationStopped as e:
                stopped.append(str(e))
    return out, stopped


if __name__ == "__main__":
    places, stops = calibration_scan()
    for (touch, row, lip_on), (clear, n, at) in sorted(places.items()):
        print(f"{row} row, {touch}, lip on the {lip_on}: {clear:.2f} mm at worst of {n} (pocket, x, y, lip radius: {at})")
    print(f"runs stopped: {len(stops)}", *stops[:5], sep="\n  ")
