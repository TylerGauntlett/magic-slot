"""ICD-03 section 6's calibration, run against the twin through its commands (T-0131).

This is what a service calibration job would do (ICD-04 `POST /jobs` kind `calibrate`; proposed to `app` in finding
T-0131), written against the twin's command API only: `home`, `measure_wall`, `cal_touch`, `set_pocket_offset`, `set_level_offset`,
`park`, plus the drawing (ICD-01 section 2, `params.py`). It never reads the twin's ground truth; the tests do, to
judge it. `lanes/fw/calibration_sim.py` (T-0098) is the same method on its own model; this one runs on the twin, with
the twin's refusals, the reach's limits and the firmware's frame.

Section 6 (b) as written, with the revisions the reach and the head force (finding T-0128: no row reaches both its Y
walls, the last column does not reach its right-hand X wall; finding T-0060: the peel posts land first on the outer
side walls of the first and last columns, so the first column's left-hand wall is not touched either):

1. Wall top: one `CAL_TOUCH` on the land beside the pocket (DX = half a pitch to the right; to the left for a bin's third
   pocket column, whose right-hand land is half the next bin's: T-0516). A tray's walls are read against its floor plus its drawn depth where that is lower (`four_walls`).
2. Floor: one `CAL_TOUCH` at the drawn centre (also step e's empty floor).
3. Each wall the reach gets to: start on its top, 4.25 mm outside the drawn mid-slope (31.45 mm in X, 44.15 mm in Y), and
   step inward 1.25 mm at a time until a touch lands on the slope (T-0516; before, from mid-slope outward), take a second
   0.8 mm away, and read where the line through them is 0.5 mm under the wall top.
4. Centre on an axis = midpoint of its two walls. **Where only one wall can be touched** (every Y, and X in the first
   and last columns), centre = that wall less the half-width the cup sees, `H_ref - r_eff`: the drawing's half-width at the
   reference height less the cup's effective radius, which every pocket with both X walls measures (half their span
   against the drawing; the median of all of them). It is a property of the head, so one number serves the wall.
5. Per bin, fit the measured pockets to the drawing (shift, turn, scale); re-measure one that sits more than 0.5 mm from
   the others' fit, or past +-3.0 mm, up to twice. After the third reading the job stops and names the pocket when it has
   no centre, is past +-3.0 mm, or is still more than STILL_OFF_MM (0.8) from the others' fit (T-0483); one between 0.5 and
   0.8 mm goes into the fit as it is. **Every pocket of a bin with
   three or more measured then takes the fit's value**, not its own reading (it averages the one-wall Y reads; finding
   T-0131). Trays are their own parts: measured, never fitted. The photo station takes its bin's fit.
6. Level heights from the highest wall top on each level (`SET_LEVEL_OFFSET`), then every offset (`SET_POCKET_OFFSET`).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from statistics import median

import params as P
import twin as T

LEAD_H = P.LEAD_IN_WIDTH_MM / math.tan(math.radians(P.LEAD_IN_ANGLE_DEG))   # 4.33 [derived from assumed]
CUP_R_DRAWN = 6.5          # [verified via ADR-0002: the 13 mm pad] ICD-03 section 6 b's start points use it: mid-slope at 27.2 and 39.9 mm
STEP = P.LEAD_IN_WIDTH_MM / 2  # 1.25: half the slope's width, so a step cannot jump it (ICD-03 section 6 b)
LIP_LEAST = 4.0            # [assumed] the smallest lip a search must still meet the wall with (the drawn cup's is 5.2; sweeps.py goes down to 4.0)
OUT = P.MAX_POCKET_OFFSET_MM + CUP_R_DRAWN - P.LEAD_IN_WIDTH_MM / 2 - LIP_LEAST   # 4.25 [derived from assumed: finding T-0516] same: each wall is
                           # searched from its top inward. This much further out than mid-slope, that lip still reaches the wall of a
                           # pocket +-3.0 mm off its drawing, so no first touch goes down beside a wall
LAND_MM = 0.5              # [computed from assumed: finding T-0516] same: a touch less than this under the wall top is the land. 0.2 before: most
                           # touches of a search are on the land now, and at touch sd 0.050 to 0.070 some read as a slope
PAIR = 0.8                 # [assumed] ICD-03 section 6 b: the second touch on the slope
PAIR_OUT_MM = LAND_MM + PAIR * LEAD_H / P.LEAD_IN_WIDTH_MM   # 1.9 [derived] same: a first touch on the slope deeper than this has its second outward,
                           # where the slope is still under LAND_MM; the pair then stands round the reference height (finding T-0516)
REF_BELOW_TOP = 0.5        # [assumed] same: the wall is read where its slope is this far under the measured wall top
CHECK_MM = 0.5             # [assumed] same, step 5: a pocket this far from its bin's fit of the others is measured again
RETRIES = 2                # [assumed] same
STILL_OFF_MM = 0.8         # [computed from assumed: lanes/sim/check_last_reading.py; settled by B-002 and B-003] same: after the
                           # last reading a pocket farther than this from the others' fit stops the job (T-0483). Not CHECK_MM: a
                           # fit of the other five scatters more than the final fit, and 0.5 stops sound walls for nothing
LAND_ABOVE_FLOOR = P.POCKET_WALL_TOP_MM - P.POCKET_FLOOR_MM   # 37.8 [derived] land above an empty storage floor
TRAY_DEPTH_MM = LAND_ABOVE_FLOOR - P.TRAY_FLOOR_RISE_MM   # [derived] a tray's wall top above its own floor, which sits higher than a pocket's


def start(axis: str) -> float:
    """The lip at mid-slope on the drawing: 27.2 (X), 39.9 (Y). Section 6 b's searches start OUT further out."""
    return P.POCKET_HALF_INSIDE_MM[axis] + P.LEAD_IN_WIDTH_MM / 2 - CUP_R_DRAWN


def h_ref(axis: str) -> float:
    """The drawing's half-width at the reference height, from the centre: where the slope is REF_BELOW_TOP under the top."""
    return P.POCKET_HALF_INSIDE_MM[axis] + P.LEAD_IN_WIDTH_MM - REF_BELOW_TOP * P.LEAD_IN_WIDTH_MM / LEAD_H


def drawn_x(t, pid: int, dx: float = 0.0) -> float:
    """The track position CAL_TOUCH or GOTO_POCKET commands for a pocket's drawn centre plus `dx` (motion X)."""
    return P.WELL_TO_FIRST_COLUMN_MM + t.wall.position(pid)[0] * P.PITCH_X_MM + dx


def rack(t, pid: int, dx: float = 0.0) -> int:
    """The rack the pinion is on there, from the drawing (`params.rack_under_pinion`; ADR-0027 Amendment 1). A joint's
    error moves everything placed from the racks beyond it (finding T-0177), so the job must know which rack each of
    its readings was taken from. It knows this from the drawing alone, never from the twin's `seams_mm`."""
    return P.rack_under_pinion(drawn_x(t, pid, dx))


def place(t, pid: int) -> str:
    """Where a person finds the pocket, in the app's words (`where` in software/app/web/app.js)."""
    col, row, level = t.wall.position(pid)
    column, k = divmod(col, P.POCKET_COLS_PER_BLOCK)
    return (f"column {column + 1}, {'top' if level else 'bottom'} level, {'front' if row else 'back'} row, "
            f"the {('left-hand', 'middle', 'right-hand')[k]} pocket")


class CalibrationStopped(Exception):
    """Section 6 b step 5: a pocket still wrong after its retries. The job stops and names it."""

    def __init__(self, pocket_id: int, why: str, still_off: float | None = None):
        super().__init__(f"pocket {pocket_id}: {why}")
        self.pocket_id = pocket_id
        self.still_off = still_off      # mm from the others' fit, when the last reading was what stopped it (T-0483)


@dataclass
class Record:
    """What the job writes to the service's record (section 6 b step 6), and what it sent to the firmware."""

    tops: dict = field(default_factory=dict)        # pocket -> wall top, Z_motion
    floors: dict = field(default_factory=dict)      # pocket -> empty floor, Z_motion (step e)
    walls: dict = field(default_factory=dict)       # pocket -> {(axis, side): reference position from the drawn centre}
    measured: dict = field(default_factory=dict)    # pocket -> (dx, dy) from its own walls
    offsets: dict = field(default_factory=dict)     # pocket -> (dx, dy) sent with SET_POCKET_OFFSET
    level_dz: dict = field(default_factory=dict)    # level -> dz sent with SET_LEVEL_OFFSET
    r_eff: float = float("nan")                     # the cup's effective radius at the reference height
    touches: int = 0
    remeasured: list = field(default_factory=list)
    probe_errors: list = field(default_factory=list)   # (pocket, dx, dy) of touches that found nothing (floors past the bound)


class Job:
    def __init__(self, twin: T.Twin):
        self.t = twin
        self.rec = Record()
        self.far: dict = {}      # pocket -> X offset from its right-hand wall alone, where a joint splits its walls (T-0216)

    # ---- one touch -----------------------------------------------------------------------------------------------
    def touch(self, pid: int, dx: float, dy: float) -> float | None:
        """One CAL_TOUCH; None when the point is beyond the reach (E_BAD_PARAMETER: the job just skips it) or the probe
        failed, -inf (Klipper's "No trigger": a bin so low that its floor is past the touch's bound; ICD-03 section 3 b
        wants a HOME after it, so the job homes and reads it as "the floor, or lower")."""
        try:
            z = self.t.cal_touch(pid, dx, dy)
        except T.KlipperError:
            self.rec.probe_errors.append((pid, dx, dy))
            self.t.home()
            return -math.inf              # nothing within the bound: deeper than the floor the bound allows for
        except T.MotionError as e:
            if e.code == "E_BAD_PARAMETER":
                return None
            raise
        self.rec.touches += 1
        return z

    def land(self, pid: int) -> float:
        """The wall top: the land to the pocket's right, or to its left for a bin's third pocket column, whose right-hand land
        is shared with the next bin: there the lip rests on the higher of the two bins (T-0516). The last column's right-hand
        land is out of reach too."""
        side = -1 if self.t.wall.position(pid)[0] % P.POCKET_COLS_PER_BLOCK == P.POCKET_COLS_PER_BLOCK - 1 else 1
        z = self.touch(pid, side * P.PITCH_X_MM / 2, 0.0)
        if z is None:
            raise CalibrationStopped(pid, "no land within the reach")
        return z

    @staticmethod
    def kind(z: float, top: float, floor: float | None = None) -> str:
        """floor, slope or land. Against the pocket's own touched floor where there is one (a steep or shallow lead-in
        moves the slope's foot; the floor is 33 mm below it), else 1 mm under the drawn slope's foot."""
        if z < (floor + 1.0 if floor is not None else top - LEAD_H - 1.0):
            return "floor"
        if z > top - LAND_MM:
            return "land"
        return "slope"

    def edge(self, pid: int, axis: str, side: int, top: float, floor: float | None = None) -> float | None:
        """Where, from the drawn centre along `axis`, the lip meets this wall REF_BELOW_TOP under the wall top. None if
        the wall is out of reach or no slope was found.

        T-0516: from the wall's top inward. The first touch is OUT past mid-slope, on the land; one that is not (a pocket
        far off its drawing) goes outward until the land is met. Then inward to the first touch on the slope. Coming the
        other way, the lip passes beside the wall and the rest of the head comes down on it (finding T-0488): a post or the
        spring's tube gives a wrong height, and the cage gives none. A touch here that trips nothing is that, and ends the job."""
        def at(s):
            return self.touch(pid, s if axis == "x" else 0.0, s if axis == "y" else 0.0)

        if axis == "x" and self.post_lands(pid, side):
            return None
        s = side * (start(axis) + OUT)
        first, on_land = None, False
        for _ in range(8):
            z = at(s)
            if z is None:
                return None
            if math.isinf(z):
                raise CalibrationStopped(pid, "nothing pressed the cup's switch at its wall, where the wall itself should have: the head's body may "
                                              f"stand on it. It is in {place(self.t, pid)}. Take that column's lid off and look whether its bin sits "
                                              "in its place, and whether the cup is on the head.")
            k = self.kind(z, top, floor)
            if k == "land":
                on_land = True
            elif k == "slope":
                first = (s, z)
            elif on_land:
                return None                    # past the slope without meeting it: no try goes down beside the wall
            if on_land and first is not None:
                break
            s += -side * STEP if on_land else side * STEP
        if first is None or not on_land:
            return None
        s1, z1 = first
        s2 = s1 - side * PAIR if z1 > top - PAIR_OUT_MM else s1 + side * PAIR
        z2 = at(s2)
        if z2 is None or self.kind(z2, top, floor) != "slope":
            s2 = s1 + (s1 - s2)
            z2 = at(s2)
            if z2 is None or self.kind(z2, top, floor) != "slope":
                return None
        if abs(z2 - z1) < 1e-6:
            return None
        return s1 + (top - REF_BELOW_TOP - z1) * (s2 - s1) / (z2 - z1)

    def post_lands(self, pid: int, side: int) -> bool:
        """The head's peel posts stand on the X axis, 1 to 3 mm behind the lip (cad, finding T-0060). Touching an X wall
        with no pocket beyond it, a post meets the land before the lip reaches the lead-in: a silent wrong reading, so
        the job never touches it. Those walls are the outer side walls of the first and last pocket columns, beside the
        tower and the cap (`cad/parts/pick_head.py` scan_clearance, "x, end wall"; test_calibration.py ties them)."""
        col = self.t.wall.position(pid)[0]
        return (side < 0 and col == 0) or (side > 0 and col == self.t.wall.pocket_cols - 1)

    def walls(self, pid: int) -> dict:
        top = self.land(pid)
        self.rec.tops[pid] = top
        floor = self.touch(pid, 0.0, 0.0)
        floor = None if floor is None or math.isinf(floor) else floor
        self.rec.floors[pid] = floor
        return self.four_walls(pid, top, floor)

    def four_walls(self, pid: int, top: float, floor: float | None) -> dict:
        """Search the four walls, against the pocket's own wall top. A tray is a part of its own with other parts on every side
        the reach gets to, and it sits a little higher or lower each time it is pushed shut (TH-Y3): the land beside it shows the
        higher of the two. Its own top is its floor's touch plus the drawn depth, the two being one print (T-0516). Cards left in the
        tray raise that sum, never the land, so the lower of the two is taken."""
        if pid in self.t.layout.trays and floor is not None:
            top = min(top, floor + TRAY_DEPTH_MM)
        found = {(a, s): self.edge(pid, a, s, top, floor) for a in ("x", "y") for s in (-1, 1)}
        self.rec.walls[pid] = found
        return found

    def centre(self, pid: int) -> tuple[float, float] | None:
        """Step 4: the pocket's offset from its drawn centre, from its walls and the cup's effective radius."""
        w = self.rec.walls[pid]
        out = []
        for axis in ("x", "y"):
            a, b = w[(axis, -1)], w[(axis, 1)]
            self.far.pop(pid, None) if axis == "x" else None
            if axis == "x" and a is not None and b is not None and self.split(pid):
                # T-0216: a joint is crossed between this pocket's X walls (the second pocket of a column, finding
                # T-0177). Its centre is placed from the rack of its left-hand wall, so that wall gives its reading;
                # the midpoint would carry half the joint's error into a pocket that has none of it. The right-hand
                # wall, read from the next rack, is kept apart (`far`) for the bin's fit, which takes the joint's step.
                self.far[pid] = b - (h_ref(axis) - self.rec.r_eff)
                b = None
            if a is not None and b is not None:
                out.append((a + b) / 2)
            elif a is not None or b is not None:
                side, s = (-1, a) if a is not None else (1, b)
                out.append(s - side * (h_ref(axis) - self.rec.r_eff))
            else:
                return None
        return out[0], out[1]

    def split(self, pid: int) -> bool:
        """A joint lies between this pocket's two X walls: the touches on them are made from different racks."""
        return rack(self.t, pid, -start("x")) != rack(self.t, pid, start("x"))

    # ---- the job -------------------------------------------------------------------------------------------------
    def bins(self) -> dict:
        """(column, level) -> the grid positions of that bin that have a floor, and the station if it is there."""
        out: dict = {}
        for p in self.t.pockets.values():
            out.setdefault((p.column, p.level), []).append(p.pocket_id)
        return out

    def run(self) -> Record:
        t = self.t
        t.home()
        t.measure_wall()       # T-0216: machine.cfg holds CAL_TOUCH to the starter's two columns until the wall is counted
        bins = self.bins()
        for ids in bins.values():
            for pid in ids:
                self.walls(pid)
        spans = {p: h_ref("x") - (w[("x", 1)] - w[("x", -1)]) / 2 for p, w in self.rec.walls.items()
                 if w[("x", -1)] is not None and w[("x", 1)] is not None}
        if not spans:
            raise CalibrationStopped(0, "no pocket gave both X walls: the cup's radius is unknown")
        whole = [v for p, v in spans.items() if not self.split(p)]
        split = [v for p, v in spans.items() if self.split(p)]
        if whole and split and abs(median(split) - median(whole)) > STEP_TAKEN_MM / 2:
            spans = dict(enumerate(whole))   # T-0216: a joint between a pocket's walls takes half of it off r_eff: the
        self.rec.r_eff = median(spans.values())   # second pockets' spans are left out only when they show one
        trays = set(t.layout.trays)
        for b, ids in bins.items():
            meas = {pid: self.centre(pid) for pid in ids}
            meas = self.check(b, {p: d for p, d in meas.items() if p not in trays}) | {p: meas[p] for p in ids if p in trays}
            for p, d in meas.items():
                if d is None or max(map(abs, d)) > P.MAX_POCKET_OFFSET_MM:
                    raise CalibrationStopped(p, f"offset {d} not found or past +-{P.MAX_POCKET_OFFSET_MM} mm")
            fit = fit_bin(t, {p: d for p, d in meas.items() if p not in trays}, self.far)
            self.rec.measured.update(meas)
            fitted = sum(p not in trays for p in ids) >= 3
            for p in ids:                 # judgment call (finding T-0131): the bin's fit, not the pocket's own reading,
                self.rec.offsets[p] = fit(p) if fitted and p not in trays else meas[p]   # since Y rests on one wall
                if max(map(abs, self.rec.offsets[p])) > P.MAX_POCKET_OFFSET_MM:   # the fit can pass the limit where no reading
                    raise CalibrationStopped(p, f"the fitted offset {self.rec.offsets[p]} is past +-{P.MAX_POCKET_OFFSET_MM} mm")   # did (T-0177)
            for p in self.station_in(b):
                self.rec.offsets[p] = fit(p)
                if max(map(abs, self.rec.offsets[p])) > P.MAX_POCKET_OFFSET_MM:
                    raise CalibrationStopped(p, f"the station's fitted offset {self.rec.offsets[p]} is past +-{P.MAX_POCKET_OFFSET_MM} mm")
        # step d: each level's travel height from its highest wall top
        for level in range(P.BLOCKS_HIGH):
            tops = [z for p, z in self.rec.tops.items() if t.pockets[p].level == level]
            nominal = P.travel_z(level) - P.LIFT_REACH_ABOVE_LEVEL_MM + LAND_ABOVE_FLOOR
            dz = min(max(max(tops) - nominal, P.LEVEL_DZ_MIN_MM), P.LEVEL_DZ_MAX_MM)
            self.rec.level_dz[level] = round(dz, 3)
        t.park()
        for level, dz in self.rec.level_dz.items():
            t.set_level_offset(level, dz)
        for p, (dx, dy) in self.rec.offsets.items():
            t.set_pocket_offset(p, round(dx, 3), round(dy, 3))
        return self.rec

    def station_in(self, b) -> list[int]:
        return [s for s in self.t.layout.station[:1]
                if (self.t.wall.position(s)[0] // P.POCKET_COLS_PER_BLOCK, self.t.wall.position(s)[2]) == b]

    def check(self, b, meas: dict) -> dict:
        """Step 5: re-measure a pocket whose walls were not found, whose offset is past the limit, or (four or more
        measured) that sits more than CHECK_MM from the fit of the others; up to RETRIES + 1 passes. Then the last readings
        are judged once more (T-0483): a pocket still more than STILL_OFF_MM from the others' fit stops the job, which names
        the farthest. One with no centre or past the limit is left to `run`, which stops on it by name."""
        for _ in range(RETRIES + 1):
            lost, off = self.astray(meas)
            bad = lost + [p for p, mm in off.items() if mm > CHECK_MM]
            if not bad:
                return meas
            for p in bad:
                self.rec.remeasured.append(p)
                self.walls(p)
                meas[p] = self.centre(p)
        lost, off = self.astray(meas)
        if not lost and off:
            p = max(off, key=off.get)
            if off[p] > STILL_OFF_MM:
                raise CalibrationStopped(p, f"after the last reading it is still {off[p]:.2f} mm from where the rest of its bin puts it "
                                            f"({STILL_OFF_MM} mm is allowed). It is in {place(self.t, p)}. Take that column's lid off "
                                            "and look at the sloped mouth of the pocket: a card or a tool across it, a blob of "
                                            "plastic, or damage.", still_off=off[p])
        return meas

    def astray(self, meas: dict) -> tuple[list, dict]:
        """The pockets with no centre or past the offset limit; and, with four or more others good, how far each good one
        is from the fit of the other good ones (mm)."""
        lost = [p for p, d in meas.items() if d is None or max(map(abs, d)) > P.MAX_POCKET_OFFSET_MM]
        good = {p: d for p, d in meas.items() if p not in lost}
        if len(good) < 4:
            return lost, {}
        off = {}
        for p, (dx, dy) in good.items():
            fx, fy = fit_bin(self.t, {q: d for q, d in good.items() if q != p}, self.far)(p)
            off[p] = math.hypot(dx - fx, dy - fy)
        return lost, off


def _lstsq(rows: list, b: list) -> list:
    """Least squares for any number of unknowns by the normal equations (the sim twin job installs no numpy)."""
    n = len(rows[0])
    m = [[sum(r[i] * r[j] for r in rows) for j in range(n)] + [sum(r[i] * v for r, v in zip(rows, b))] for i in range(n)]
    for i in range(n):                                  # Gauss-Jordan with partial pivoting
        k = max(range(i, n), key=lambda r: abs(m[r][i]))
        m[i], m[k] = m[k], m[i]
        for r in range(n):
            if r != i:
                f = m[r][i] / m[i][i]
                m[r] = [a - f * c for a, c in zip(m[r], m[i])]
    return [m[i][n] / m[i][i] for i in range(n)]


STEP_MIN = 5    # [assumed] X readings (pocket centres and split pockets' right-hand walls) a bin needs before its fit also
                # takes a joint's step: four unknowns in X, and one spare
STEP_TAKEN_MM = 0.2   # [assumed] a fitted step smaller than this is left out (the bin is fitted as before T-0216): the
                      # extra unknown costs more than a small joint error, at print and touch noise (finding T-0216)


def fit_bin(t: T.Twin, meas: dict, far: dict | None = None, joints: bool = True):
    """Map drawn -> measured for one bin from its measured pockets: least-squares affine from three or more, a shift,
    turn and scale from two, a shift from one. Returns f(pocket_id) -> (dx, dy) for any grid position of the bin.

    T-0216: where the bin's pockets are placed from two racks (a joint is crossed inside its second pocket column,
    finding T-0177) and five or more are measured, X also takes a step: every pocket placed from the later rack is
    moved by one more unknown, the joint's error. Without it the affine fit spreads the step over the bin and leaves up
    to two thirds of it on its pockets. Y has no step: a joint is along the track. `far` (pocket -> X offset read from
    its right-hand wall alone, on the later rack: `Job.far`) adds those readings to the X fit as observations of the
    step; a pocket in `meas` that is split so is read from its left-hand wall."""
    far = {p: v for p, v in (far or {}).items() if p in meas and meas[p] is not None}

    def drawn(p):
        col, row, _ = t.wall.position(p)
        return P.WELL_TO_FIRST_COLUMN_MM + col * P.PITCH_X_MM, P.REACH_HOME_TO_REAR_ROW_MM + row * P.PITCH_Y_MM

    ids = [p for p, d in meas.items() if d is not None]
    if not ids:
        return lambda p: (0.0, 0.0)
    first = min(rack(t, p) for p in ids)
    later = [rack(t, p) > first for p in ids]
    step = joints and len(ids) >= 3 and len(ids) + len(far) >= STEP_MIN and (any(later) or far) and not all(later)
    if not step:                # too few readings for the step: a split pocket gives its midpoint, as before T-0216, so
        meas = {p: ((meas[p][0] + far[p]) / 2, meas[p][1]) if p in far else meas[p] for p in ids}   # the fit stays linear
    pts = [(*drawn(p), meas[p]) for p in ids]
    if len(pts) == 1:
        return lambda p: pts[0][2]
    if len(pts) == 2:
        (x1, y1, d1), (x2, y2, d2) = pts
        z1, z2 = complex(x1, y1), complex(x2, y2)
        a = (complex(x2 + d2[0], y2 + d2[1]) - complex(x1 + d1[0], y1 + d1[1])) / (z2 - z1)
        c = complex(x1 + d1[0], y1 + d1[1]) - a * z1

        def two(p):
            z = complex(*drawn(p))
            w = a * z + c
            return (w - z).real, (w - z).imag
        return two
    rows = [(x, y, 1.0) for x, y, _ in pts]
    cy = _lstsq(rows, [y + d[1] for _, y, d in pts])
    if step:
        xs = [r + (1.0 if k else 0.0,) for r, k in zip(rows, later)] + [(*drawn(p), 1.0, 1.0) for p in far]
        cx = _lstsq(xs, [x + d[0] for x, _, d in pts] + [drawn(p)[0] + v for p, v in far.items()])
        if abs(cx[3]) < STEP_TAKEN_MM:   # no joint error worth an unknown: the affine fit on midpoints, as before T-0216
            return fit_bin(t, meas, far, joints=False)
    else:
        cx = _lstsq(rows, [x + d[0] for x, _, d in pts]) + [0.0]

    def many(p):
        x, y = drawn(p)
        jump = cx[3] if rack(t, p) > first else 0.0
        return cx[0] * x + cx[1] * y + cx[2] + jump - x, cy[0] * x + cy[1] * y + cy[2] - y
    return many


def calibrate(twin: T.Twin) -> Record:
    """Run the whole job on `twin` (homes it first; pockets should be empty). Raises CalibrationStopped as step 5 says."""
    return Job(twin).run()


def errors(twin: T.Twin, rec: Record | None = None, offsets: dict | None = None) -> dict:
    """Ground truth, for tests: how far each pocket's centre is from where it really is (mm), keyed by pocket: every
    pocket with a floor and the photo station.

    T-0259: judged on the offsets **the twin holds** after the job (`Twin.offsets`, what `SET_POCKET_OFFSET` stored; a
    pocket the firmware holds nothing for goes to its drawn centre), not on what the job's record says it sent. So a job
    that skips `SET_POCKET_OFFSET` fails the bar itself. `rec` is kept for callers that pass it and is not read.
    `offsets` (pocket -> (dx, dy)) judges a set the twin was never told instead, for comparing methods."""
    held = twin.offsets if offsets is None else offsets
    out = {}
    for p in sorted(set(twin.pockets) | set(twin.layout.station[:1])):
        dx, dy = held.get(p, (0.0, 0.0))
        mx, my = twin.misplaced.get(p, (0.0, 0.0))
        x = P.WELL_TO_FIRST_COLUMN_MM + twin.wall.position(p)[0] * P.PITCH_X_MM + dx
        out[p] = math.hypot(dx - mx - twin.seam_shift_mm(x), dy - my)   # the cart stops short by what the joints add (T-0177)
    return out


# ---- the tables quoted in finding T-0131 ----------------------------------------------------------------------------
def main(seeds: int = 50) -> None:
    """`python3 simulation/twin/calibrate.py`: the method on `seeds` built walls per case (`sweeps.py`, T-0264)."""
    from sweeps import SWEEPS

    print(f"{'case':<36} {'runs':>4} {'stops':>5} {'median':>7} {'p95':>6} {'max':>6} {'station':>7} {'touches':>7} {'min':>5} {'no trigger':>10}")
    for case, (errors, noise) in SWEEPS.items():
        worst, station, touches, minutes, stops, missed = [], [], [], [], 0, 0
        for seed in range(seeds):
            t = T.Twin(layout=P.ENCLOSED_LAYOUT, build=errors, build_seed=seed,
                       params=P.Params(faults=P.FaultRates(), touch_noise_mm=noise, place_error_mm=0.0, seed=seed))
            try:
                rec = calibrate(t)
            except CalibrationStopped:
                stops += 1
                continue
            e = errors_of(t, rec)
            st = t.layout.station[0]
            worst.append(max(v for p, v in e.items() if p != st))
            station.append(e[st])
            missed += len(rec.probe_errors)
            touches.append(rec.touches)
            minutes.append(t.clock_s / 60)
        worst.sort()
        n = len(worst)
        print(f"{case:<36} {seeds:4d} {stops:5d} {worst[n // 2]:7.3f} {worst[int(0.95 * (n - 1))]:6.3f} {worst[-1]:6.3f} "
              f"{max(station):7.2f} {sum(touches) / n:7.0f} {sum(minutes) / n:5.1f} {missed:10d}")


errors_of = errors

if __name__ == "__main__":
    main()
