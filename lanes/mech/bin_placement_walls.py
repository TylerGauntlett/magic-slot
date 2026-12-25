"""Walls drawn at random from the joint's own terms (bin_placement.py), calibrated by the twin's job (T-0247).

Every term is uniform within its range; the rest of the wall is built at the twin's assumed errors, touch noise 0.030 mm. It prints
how many walls the job stops on, a pocket being past SET_POCKET_OFFSET's 3.0 mm, and the worst pocket after calibration.
[computed from assumed]. Kept apart from bin_placement.py, which section_check.py runs and which must not need the twin's job.

    python3 lanes/mech/bin_placement_walls.py [walls]     (200; exit 1 if over 2 % of three-column walls stop at TH-J2d's spacing)
"""
import math
import random
import sys
from dataclasses import replace

import bin_placement as BP  # puts simulation/twin on the path
import calibrate as C
import sweeps
import twin as T


def random_walls(walls, columns, tooth=BP.TOOTH_S):
    """Walls drawn at random (every term uniform within its range), calibrated by the twin's job: how many stop, the worst pocket."""
    stops, worst = 0, []
    for seed in range(walls):
        t = T.Twin(layout=BP.P.ENCLOSED_LAYOUT, wall=BP.P.Wall(columns), build=replace(sweeps.BASE, shift_mm=0.0, turn_deg=0.0), build_seed=seed,
                   params=BP.P.Params(faults=BP.P.FaultRates(), touch_noise_mm=0.030, place_error_mm=0.0, seed=seed))
        r = random.Random(10_000 + seed)
        u = lambda terms: sum(r.uniform(-v, v) for _, v, *_ in terms)       # noqa: E731
        zero = (u(BP.ALSO_X), u(BP.ALSO_Y))
        at = {}
        for c in range(columns):
            x = y = th = 0.0
            for lv in range(BP.P.BLOCKS_HIGH):
                x, y, th = x + u(BP.STEP[lv]["x"]), y + u(BP.STEP[lv]["y"]), th + math.radians(u(BP.STEP[lv]["turn"]))
                at[(c, lv)] = (x, y, th)
        for pid, (mx, my) in list(t.misplaced.items()):
            col, row, lv = t.wall.position(pid)
            x, y, th = at[(col // BP.P.POCKET_COLS_PER_BLOCK, lv)]
            # motion y runs from the rear row to the front one: the turn's y part changes sign, which a symmetric draw does not see
            arm = BP.ROWS_Y[1 - row] - BP.TONGUE_Y
            t.misplaced[pid] = (mx + zero[0] + x + th * arm, my + zero[1] + y + th * BP.COLS_X[col % BP.P.POCKET_COLS_PER_BLOCK])
        t.seams_mm = [r.uniform(-tooth, tooth) for _ in range(columns)]
        try:
            C.calibrate(t)
        except C.CalibrationStopped:
            stops += 1
            continue
        worst.append(max(v for p, v in C.errors(t).items() if p != t.layout.station[0]))
    return stops, max(worst, default=float("nan"))


def main():
    walls, ok = int(sys.argv[1]) if len(sys.argv) > 1 else 200, True
    for n in (2, 3, 4):
        for s in (BP.TOOTH_S, 0.45):
            stops, worst = random_walls(walls, n, s)
            print(f"{walls} random walls, {n} columns, tooth spacing within {s:.2f}: {stops} stop; worst pocket after calibration {worst:.2f} mm")
            if n == 3 and s == BP.TOOTH_S:
                ok = stops <= 0.02 * walls
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
