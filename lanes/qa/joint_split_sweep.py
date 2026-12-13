"""Where calibration starts to stop, for the two halves of a base joint's error (T-0230, for B-006 and TH-J2c/d).

The twin has one number a joint (`Twin.seams_mm`) and applies it the worst way: the next rack's teeth are off on a
base that sits right, so every pocket beyond sees it and joints add up along the wall (T-0177). A joint's error has
two halves that B-006 reads apart:

* **tooth spacing** `s`: the next base's teeth are off relative to that base (the twin's model as it is);
* **base gap** `g`: the next base sits off *with* its rack. Pockets on that base move with the teeth the pinion is on,
  so nothing adds up; only a pocket placed from the next rack (each column's third pocket column, T-0177) sees one
  joint's gap.

This script runs `simulation/twin/calibrate.py` on the same walls `test_calibration.py` judges (built at the assumed
errors, touch noise 0.030 mm, 24 seeds, every joint off the same way) under each model, and on the wall as drawn.
It changes nothing in the twin: the base-gap model is a replacement for `Twin.seam_shift_mm` inside this process.

    python3 lanes/qa/joint_split_sweep.py            # four columns, the table B-006 quotes
    python3 lanes/qa/joint_split_sweep.py --columns 3
"""
import argparse
import sys
from pathlib import Path

TWIN = Path(__file__).resolve().parents[2] / "simulation" / "twin"
sys.path.insert(0, str(TWIN))

import calibrate as C  # noqa: E402
import params as P  # noqa: E402
import test_calibration as TC  # noqa: E402
import twin as T  # noqa: E402

TOOTH_SHIFT = T.Twin.seam_shift_mm


def _column_of(x_mm: float) -> int:
    """Which base the cup stands over at track position `x_mm` (the same frame as `params.rack_under_pinion`)."""
    x_bin = x_mm - (P.WELL_TO_FIRST_COLUMN_MM - P.PITCH_X_MM / 2)
    return max(0, int(x_bin // P.COLUMN_WIDTH_MM))


def gap_shift(self, x_mm: float) -> float:
    """Base-gap model: the cart is off by the gaps behind the rack it is on, the pocket by the gaps behind its base."""
    k = P.rack_under_pinion(x_mm)
    m = min(_column_of(x_mm), len(self.seams_mm))
    return sum(self.seams_mm[:k]) - sum(self.seams_mm[:m])


def built(model, columns, joint):
    T.Twin.seam_shift_mm = gap_shift if model == "gap" else TOOTH_SHIFT
    worst, stops, _ = TC.judge(TC.BASE, 0.030, range(24), columns, joint)
    return len(stops), worst


def drawn(model, columns, joint):
    T.Twin.seam_shift_mm = gap_shift if model == "gap" else TOOTH_SHIFT
    t = TC.twin(wall=P.Wall(columns))
    t.seams_mm = [joint] * columns
    try:
        C.calibrate(t)
        return "finishes"
    except C.CalibrationStopped:
        return "stops"
    except T.MotionError as e:              # the wall count (ADR-0027 section 6) refuses before calibration starts
        return e.code


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--columns", type=int, default=4)
    a = ap.parse_args(argv)
    n = a.columns
    print(f"Built walls, {n} columns, 24 seeds, touch sd 0.030 mm: walls the job stops on (worst finished pocket, mm)")
    print("joint mm | tooth spacing | base gap")
    for j in (0.0, 0.10, 0.12, 0.15, 0.30, 0.35, 0.40, 0.45, 0.60, 0.90):
        row = []
        for model in ("tooth", "gap"):
            cells = [built(model, n, sign * j) for sign in ((1,) if j == 0 else (1, -1))]
            row.append(" / ".join(f"{s:2d} ({w:.2f})" for s, w in cells))
        print(f"{j:8.2f} | {row[0]:>15} | {row[1]}")
    print(f"\nWall as drawn, {n} columns, every joint the same way:")
    for j in (0.50, 0.74, 0.76, 1.50, 2.25, 2.50):
        print(f"{j:5.2f} mm: tooth spacing {drawn('tooth', n, j)}, base gap {drawn('gap', n, j)}")
    T.Twin.seam_shift_mm = TOOTH_SHIFT
    return 0


if __name__ == "__main__":
    sys.exit(main())
