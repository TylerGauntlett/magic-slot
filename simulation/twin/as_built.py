"""The wall as built, not as drawn (T-0131; ICD-03 section 6).

The twin's pockets used to be exactly where ICD-01 draws them, so nothing tested calibration. This module gives the
twin the ground truth a real machine has and its firmware does not know:

- every bin **shifted, turned and scaled** on its shelf (print scale per axis), each pocket with its own print error;
- each level **higher or lower** than drawn, and each bin's wall tops a little off its level (`bin_dz`);
- a **30-degree lead-in** on all four walls of every pocket (finding T-0057), each wall with its own slope angle, its
  own top-edge error and its own "give" (how much lower the cup's switch trips on a slope than on the flat);
- the cup's real **lip radius**, which the drawing does not know either;
- each **tray**, a separate part, seated a little off its bin (TH-Y1), and, with `tray_z_mm`, higher or lower each time a
  person pushes it shut (TH-Y3, T-0368).

`BuildErrors()` is the drawing (every error zero): a twin built from it touches exactly what it touched before T-0131.
`ASSUMED` is the range `lanes/fw/calibration_sim.py` sweeps (finding T-0098), all `[assumed]` until B-002, B-003 and
B-005 report (ICD-03 section 6 d). `Built.surface` is what the cup's lip meets at a point of its pocket, and
`Built.meets` what the whole head does (`head.py`: posts, legs, spring tube, cage), over this pocket and the ones round it
(T-0516): the one place the lead-ins are modelled, read by `Twin.cal_touch`.

Ground truth only: the service never reads anything here; it learns it all through `CAL_TOUCH`.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, field

import head as H
import params as P

AXES = ("x", "y")
SIDES = (-1, 1)


@dataclass(frozen=True)
class BuildErrors:
    """How far the built wall is from the drawing. Each field is the half-range of a uniform draw (`_mm`, `_deg`,
    `scale`) or a standard deviation (`_sd`). Zero everywhere: the drawing. `ASSUMED` below is calibration_sim's."""

    shift_mm: float = 0.0          # bin placement on its shelf, each axis, uniform +-
    turn_deg: float = 0.0          # bin turned on its shelf, uniform +-
    scale: float = 0.0             # print scale, each axis of each bin independently, uniform +- (0.002 = TH-C1's 0.2 %)
    pocket_sd: float = 0.0         # each pocket's own print error (its centre), sd
    wall_sd: float = 0.0           # each wall's top-edge print error, sd
    angle_sd_deg: float = 0.0      # each lead-in's slope angle about 30 deg, sd
    level_mm: float = 0.0          # each level's height against the drawing, uniform +- (clipped to SET_LEVEL_OFFSET's range)
    top_sd: float = 0.0            # each bin's wall tops against its level, sd (print, shelf, sag)
    lip_r: tuple = (P.CUP_LIP_RADIUS_MM, P.CUP_LIP_RADIUS_MM)   # the cup lip's real radius, uniform between
    give_mm: tuple = (0.0, 0.0)    # how much lower the switch trips on a slope than on the flat, uniform between
    give_diff_mm: float = 0.0      # how unequal that give is between the walls of one pocket, uniform +-
    tray_mm: float = 0.0           # each tray seated off its bin, each axis, uniform +- (TH-Y1)
    tray_z_mm: float = 0.0         # each tray's height at every seating after the first, against the first, uniform +- (TH-Y3; T-0368)


# The unknowns at the ranges lanes/fw/calibration_sim.py sweeps (finding T-0098), [assumed] every one. Level heights
# and the tray seat are this module's: level +-0.8 mm [assumed: inside SET_LEVEL_OFFSET's -2.0 to +0.9, ICD-03 section
# 5]; trays +-0.7 mm [assumed: TH-Y1, lanes/qa/thresholds.md].
ASSUMED = BuildErrors(shift_mm=2.5, turn_deg=0.3, scale=0.002, pocket_sd=0.05, wall_sd=0.05, angle_sd_deg=2.0,
                      level_mm=0.8, top_sd=0.3, lip_r=(5.5, 6.5), give_mm=(0.0, 0.3), give_diff_mm=0.1, tray_mm=0.7)
# T-0368: not in ASSUMED, so every wall built from it before stays as it was: `replace(ASSUMED, tray_z_mm=TRAY_Z_MM)`.
TRAY_Z_MM = 0.5                    # [assumed: TH-Y3, lanes/qa/thresholds.md; B-002 step 23 measures it, "within +-0.5 mm of the first"]


@dataclass(frozen=True)
class Slope:
    """One wall's lead-in as built. `edge` is where its top edge is, from the pocket's true centre along the wall's
    axis (positive); the slope runs `P.LEAD_IN_WIDTH_MM` inward from there, falling `height` mm."""

    edge: float
    height: float
    give: float


@dataclass
class Built:
    """Ground truth of one built wall: where each grid position really is and what its walls are like."""

    errors: BuildErrors = field(default_factory=BuildErrors)
    lip_r: float = P.CUP_LIP_RADIUS_MM
    misplaced: dict = field(default_factory=dict)   # pocket_id -> (dx, dy): true centre against the drawing, motion frame
    walls: dict = field(default_factory=dict)       # pocket_id -> {(axis, side): Slope}
    bin_dz: dict = field(default_factory=dict)      # (column, level) -> mm the whole bin (floor and wall tops) sits above its drawing
    level_dz: dict = field(default_factory=dict)    # level -> mm: the level's own part of bin_dz (what SET_LEVEL_OFFSET corrects)
    tray_dz: dict = field(default_factory=dict)     # tray's pocket_id -> mm it sits above its first seating (0 until `seat_tray`)
    seats: random.Random = field(default_factory=lambda: random.Random("0 seats"), repr=False, compare=False)   # the seatings' own
                                                    # random stream: a wall and its touches draw the same numbers with it or without

    def seat_tray(self, pocket_id: int, dz: float | None = None) -> float:
        """A tray is pushed shut: how high it sits now, against its first seating (T-0368). Drawn anew each time within
        +-`errors.tray_z_mm`; `dz` sets it instead, for a test that needs one height (it may lie outside the range)."""
        if dz is None:
            dz = self.seats.uniform(-self.errors.tray_z_mm, self.errors.tray_z_mm) if self.errors.tray_z_mm else 0.0
        self.tray_dz[pocket_id] = dz
        return dz

    def slopes(self, pocket_id: int) -> dict:
        return self.walls.get(pocket_id) or _exact_walls()

    def surface(self, pocket_id: int, ux: float, uy: float, floor_mm: float) -> tuple[float, bool]:
        """What the cup's lip meets with the cup's axis at (`ux`, `uy`) from the pocket's TRUE centre: its height above
        the bin's underside as the drawing has it (add `bin_dz` for the real one), and whether it is a slope (where the
        switch trips `give` lower). `floor_mm` is what lies inside the pocket under the cup (floor, stack, lodged card).

        The lip is a circle of radius `lip_r`. Along each axis, on each side, `q` is how far its outermost point reaches
        past the foot of that wall's slope: 0 or less, the slope is not under the lip; past the slope's width, the lip
        rests on the land (the wall top). The highest of these and the floor is what the cup stops on (calibration_sim's
        model, finding T-0098)."""
        top = P.POCKET_WALL_TOP_MM
        h, give, slope = floor_mm, 0.0, False
        for axis, off in (("x", ux), ("y", uy)):
            for side in SIDES:
                w = self.slopes(pocket_id)[(axis, side)]
                q = side * off + self.lip_r - (w.edge - P.LEAD_IN_WIDTH_MM)
                if q <= 0:
                    continue
                z = top if q >= P.LEAD_IN_WIDTH_MM else top - w.height + w.height * q / P.LEAD_IN_WIDTH_MM
                if z > h:
                    h, slope = z, q < P.LEAD_IN_WIDTH_MM
                    give = w.give if slope else 0.0
        return h - give, slope

    def meets(self, pocket_id: int, ux: float, uy: float, floor_mm: float, around: dict) -> tuple[float, str]:
        """What the WHOLE head meets as it comes down there (T-0516): (the lip's height over this bin's underside when it
        happens, what landed). `surface` is asked first; then every part of `head.py` is laid over this pocket and the eight
        round it, each where it really is, and so is the lip over the pockets beyond this one (a higher bin next door).

        * the lip, or a part of the plunger: the switch trips, and the height is what the job is told, whichever it was;
        * `cage`: it hangs from the carriage, so where it lands before the plunger has risen `H.TRIP_MM` nothing trips. The
          height is the lip's when the cage stands on the wall.

        `around`: (i, j) -> (pocket_id, cx, cy, dz, inside) for each pocket `i` columns and `j` rows away: its true centre from
        this one's, how much higher its bin sits, and what lies in it over its own bin's underside. No entry: no pocket, the
        land goes on (cad's `scan_clearance` takes an end wall so)."""
        h, slope = self.surface(pocket_id, ux, uy, floor_mm)
        what = "slope" if slope else "lip"
        cells = self._cells(pocket_id, floor_mm, around)
        beyond = [c for c in cells if c[4:6] != (0.0, 0.0)]
        r = self.lip_r
        tallest = max(max(P.POCKET_WALL_TOP_MM, c[8]) + c[7] for c in cells)       # nothing stands higher: skip what is over it
        for name, x0, x1, y0, y1, z in (("lip", -r, r, 0.0, 0.0, 0.0), ("lip", 0.0, 0.0, -r, r, 0.0), *H.PLUNGER):
            if tallest - z <= h:
                continue
            land = _highest(ux + x0, ux + x1, uy + y0, uy + y1, beyond if name == "lip" else cells) - z
            if land > h + 1e-9:
                h, what = land, name
        name, x0, x1, y0, y1, z = H.CAGE
        stands = _highest(ux + x0, ux + x1, uy + y0, uy + y1, cells) - z
        return (stands, name) if stands > h - H.TRIP_MM + 1e-9 else (h, what)

    def _cells(self, pocket_id: int, floor_mm: float, around: dict) -> list[tuple]:
        """This pocket and the ones round it as (x0, x1, y0, y1, cx, cy, walls, dz, inside): each reaches half way to the next,
        but never over the top edge of this pocket's own wall."""
        own = self.slopes(pocket_id)
        lim = {}
        for axis, k in (("x", 0), ("y", 1)):
            for side in SIDES:
                n = around.get((side, 0) if axis == "x" else (0, side))
                lim[axis, side] = side * math.inf if n is None else side * max(side * n[1 + k] / 2, own[(axis, side)].edge)
        span = {a: {-1: (-math.inf, lim[a, -1]), 0: (lim[a, -1], lim[a, 1]), 1: (lim[a, 1], math.inf)} for a in AXES}
        out = [(*span["x"][0], *span["y"][0], 0.0, 0.0, own, 0.0, floor_mm)]
        for (i, j), (pid, cx, cy, dz, inside) in around.items():
            out.append((*span["x"][i], *span["y"][j], cx, cy, self.slopes(pid), dz, inside))
        return out


def _highest(x0: float, x1: float, y0: float, y1: float, cells: list) -> float:
    """The highest thing under a flat box: land, slope, or what lies in a pocket it reaches over. -inf where nothing is."""
    best = -math.inf
    for cx0, cx1, cy0, cy1, cx, cy, walls, dz, inside in cells:
        a, b, c, d = max(x0, cx0), min(x1, cx1), max(y0, cy0), min(y1, cy1)
        if a > b or c > d:
            continue
        z, over = -math.inf, True
        for axis, lo, hi in (("x", a - cx, b - cx), ("y", c - cy, d - cy)):
            for side, far, near in ((-1, -lo, -hi), (1, hi, lo)):
                w = walls[(axis, side)]
                foot = w.edge - P.LEAD_IN_WIDTH_MM
                if far > foot:                                   # it reaches past the slope's foot on this side
                    z = max(z, P.POCKET_WALL_TOP_MM - w.height * max(0.0, w.edge - far) / P.LEAD_IN_WIDTH_MM)
                over = over and near < foot                      # some of it is still inside the pocket
        best = max(best, (max(z, inside) if over else z) + dz)
    return best


def _exact_walls() -> dict:
    """The drawing's four walls: top edges at half the inside width plus the lead-in, 30-degree slopes, no give."""
    h = P.LEAD_IN_WIDTH_MM / math.tan(math.radians(P.LEAD_IN_ANGLE_DEG))
    return {(axis, side): Slope(P.POCKET_HALF_INSIDE_MM[axis] + P.LEAD_IN_WIDTH_MM, h, 0.0) for axis in AXES for side in SIDES}


def bin_centre(wall: P.Wall, column: int) -> tuple[float, float]:
    """Motion-frame (x, y) of the centre of the bin in `column` (any level): its middle pocket column, between the rows."""
    return (P.WELL_TO_FIRST_COLUMN_MM + (column * P.POCKET_COLS_PER_BLOCK + 1) * P.PITCH_X_MM,
            P.REACH_HOME_TO_REAR_ROW_MM + P.PITCH_Y_MM / 2)


def build(wall: P.Wall, trays: tuple, errors: BuildErrors, seed: int = 0) -> Built:
    """A wall built with `errors`, drawn from `seed`. Every grid position of `wall` gets a true centre and four walls
    (the station's too: its bin's fit gives the station, ICD-03 section 6 a, row j). `trays` are pocket ids of this wall."""
    rng = random.Random(seed)
    e = errors
    b = Built(errors=e, lip_r=rng.uniform(*e.lip_r), seats=random.Random(f"{seed} seats"))
    for level in range(P.BLOCKS_HIGH):
        dz = rng.uniform(-e.level_mm, e.level_mm)
        b.level_dz[level] = min(max(dz, P.LEVEL_DZ_MIN_MM), P.LEVEL_DZ_MAX_MM)
    bins = {}
    for column in range(wall.columns):
        for level in range(P.BLOCKS_HIGH):
            b.bin_dz[(column, level)] = b.level_dz[level] + rng.gauss(0, e.top_sd) if e.top_sd else b.level_dz[level]
            bins[(column, level)] = (rng.uniform(-e.shift_mm, e.shift_mm), rng.uniform(-e.shift_mm, e.shift_mm),
                                     math.radians(rng.uniform(-e.turn_deg, e.turn_deg)),
                                     1 + rng.uniform(-e.scale, e.scale), 1 + rng.uniform(-e.scale, e.scale))
    exact = _exact_walls()
    # Drawn in the order of the places (level, then row, then along the wall), not of the ids: a seed gives the same wall
    # however it is numbered, and the walls of before T-0177 (numbered in this order) are the walls of after it
    for col, row, level in sorted((wall.position(i) for i in range(1, wall.positions + 1)), key=lambda c: (c[2], c[1], c[0])):
        pid = wall.pocket_id(col, row, level)
        column = col // P.POCKET_COLS_PER_BLOCK
        x = P.WELL_TO_FIRST_COLUMN_MM + col * P.PITCH_X_MM
        y = P.REACH_HOME_TO_REAR_ROW_MM + row * P.PITCH_Y_MM
        bx, by = bin_centre(wall, column)
        tx, ty, th, sx, sy = bins[(column, level)]
        lx, ly = (x - bx) * sx, (y - by) * sy
        cx = bx + tx + lx * math.cos(th) - ly * math.sin(th) + (rng.gauss(0, e.pocket_sd) if e.pocket_sd else 0.0)
        cy = by + ty + lx * math.sin(th) + ly * math.cos(th) + (rng.gauss(0, e.pocket_sd) if e.pocket_sd else 0.0)
        if pid in trays and e.tray_mm:
            cx += rng.uniform(-e.tray_mm, e.tray_mm)
            cy += rng.uniform(-e.tray_mm, e.tray_mm)
        b.misplaced[pid] = (cx - x, cy - y)
        base_give = rng.uniform(*e.give_mm)
        walls = {}
        for axis in AXES:
            s = sx if axis == "x" else sy
            for side in SIDES:
                ang = math.radians(P.LEAD_IN_ANGLE_DEG + (rng.gauss(0, e.angle_sd_deg) if e.angle_sd_deg else 0.0))
                give = base_give + (rng.uniform(-e.give_diff_mm, e.give_diff_mm) / 2 if e.give_diff_mm else 0.0)
                walls[(axis, side)] = Slope(edge=exact[(axis, side)].edge * s + (rng.gauss(0, e.wall_sd) if e.wall_sd else 0.0),
                                            height=P.LEAD_IN_WIDTH_MM / math.tan(ang), give=max(0.0, give))
        b.walls[pid] = walls
    return b
