"""The calibration method's sweeps: each unknown of the as-built model pushed alone, the rest at `as_built.ASSUMED`
(T-0131, T-0216). Moved out of `test_calibration.py` by T-0264 so `calibrate.py main()` (the tables of finding T-0131)
reads them without importing a test file, and with it the cad files that file reads. `test_calibration.py` judges
every row; every figure is [computed from assumed]."""
from __future__ import annotations

from dataclasses import replace

import as_built as B
import params as P

# calibration_sim.py's sweeps (main(), section 2), each one unknown pushed and the rest at ASSUMED. Two more: the cup as
# cad draws it (lip 10.4 mm) and the trays seated off their bins (TH-Y1), which ICD-03 section 6 g leaves to the job.
# T-0216 adds the rest of calibration_sim's magnitudes (review of #235: the sweep held each unknown at its first one).
# Every row here holds the bar; the two where it stops holding are pinned in `test_calibration.py`'s `LIMITS`.
BASE = replace(B.ASSUMED, tray_mm=0.0)
SWEEPS = {
    "assumed": (BASE, 0.030),
    "touch sd 0.050 (TH-H2 fail line)": (BASE, 0.050),
    "touch sd 0.060": (BASE, 0.060),
    "touch sd 0.070": (BASE, 0.070),
    "bellows give unequal +-0.3": (replace(BASE, give_diff_mm=0.3), 0.030),
    "bellows give unequal +-0.6": (replace(BASE, give_diff_mm=0.6), 0.030),
    "bellows give unequal +-0.9": (replace(BASE, give_diff_mm=0.9), 0.030),
    "bellows give 0 to 0.6": (replace(BASE, give_mm=(0.0, 0.6)), 0.030),
    "lip radius 4.0 to 6.5": (replace(BASE, lip_r=(4.0, 6.5)), 0.030),
    "the drawn cup, lip 5.2": (replace(BASE, lip_r=(P.CUP_LIP_RADIUS_MM, P.CUP_LIP_RADIUS_MM)), 0.030),
    "wall tops sd 0.8 (sagging shelf)": (replace(BASE, top_sd=0.8), 0.030),
    "slope angle sd 5 deg": (replace(BASE, angle_sd_deg=5.0), 0.030),
    "pocket print error sd 0.15": (replace(BASE, pocket_sd=0.15), 0.030),
    "bin shift +-2.0": (replace(BASE, shift_mm=2.0), 0.030),
    "bin shift +-3.5 (past the limit)": (replace(BASE, shift_mm=3.5), 0.030),
    "bin turn +-0.5 deg": (replace(BASE, turn_deg=0.5), 0.030),
    "bin turn +-1.0 deg": (replace(BASE, turn_deg=1.0), 0.030),
    "print scale +-0.5 %": (replace(BASE, scale=0.005), 0.030),
    "trays seated +-0.7 (TH-Y1)": (B.ASSUMED, 0.030),
}
