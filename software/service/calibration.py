"""The service's calibration job (ICD-03 section 6; ICD-04 `POST /jobs` kind `calibrate`; T-0226).

Ported from the twin's `simulation/twin/calibrate.Job` (T-0131, T-0177, T-0216), which stays the reference the sim
lane sweeps. This one is the service's: it drives the firmware through the service's motion port (`motion.Link`, so
no answer is a `LinkError` and Klipper's probe errors are the firmware's), sends `CAL_TOUCH`, `SET_LEVEL_OFFSET`,
`PARK` and `SET_POCKET_OFFSET` only, and reads nothing but the drawing (ICD-01 section 2: the wall's grid, the
trays, the station) and its own record. It never reads the twin's ground truth.

What it adds to the twin's job:

- **A set of pockets, not only the whole wall** (`run(pockets)`). The service calibrates a new or returned column's
  twelve pockets and the third pocket column of the column before it (ADR-0027 Amendment 1), and the whole wall on
  request. Each bin is fitted from the pockets measured in it this time, by the same rule as the twin's (three or
  more measured: every one takes the fit; fewer: its own reading).
- **A part run keeps the wall's *r*** (T-0323): the cup's effective radius is the head's, not the bin's, so a run on some
  pockets places them with the record's, a median of the whole wall, and leaves the record's as it is. Only when its own
  pockets' differs from the record's by more than KEEP_R_MM (the cup was changed) does it use its own, which then replaces
  the record's. A full run always measures it again.
- **ICD-03 section 6's order** (T-0210): every wall top first, then each level's travel height (`SET_LEVEL_OFFSET`),
  then floors and walls, so a low bin's floor stays inside `CAL_TOUCH`'s bound. The twin's job still sets levels last
  (proposed to sim in finding T-0210).
- **Trays measured until two readings agree** within 0.5 mm, up to four readings, and take their mean (ICD-03 section 6
  step 5, T-0210). Trays are never fitted.
- **No `HOME`, no `MEASURE_WALL`.** The twin's job sends both (T-0216); the service has counted the wall before any
  job may start (`Machine.check_columns` and `calibrate_wall` count first if it is not, or if the firmware lost
  its count: T-0242, T-0281), and homes through its own `_ready`. So the
  count is the service's homing helper's, as for every other job (judgment call, C-1017).
- **A level is never lowered by a partial run.** A partial run sees only some of a level's wall tops; it takes the
  highest of those and of every top in the record, and sends `SET_LEVEL_OFFSET` only to raise the level. A full run
  sets each level from its own tops and sends every one, changed or not (T-0323), so it repairs a firmware that lost
  its saved values whatever the record says.
- **The level record is written when a level is sent** (`on_level`, ICD-05 3.11; T-0265), not when the job ends, so
  a job that stops after `SET_LEVEL_OFFSET` leaves the service holding what the firmware holds, and a later partial
  run cannot lower it.

A pocket's last reading is judged by the twin's `check`, inherited here: over `calibrate.STILL_OFF_MM` from its bin's fit it stops
the job, and the message says where the pocket is and what to look for (T-0483).

The record (ICD-03 section 6 step 6) is returned as `calibrate.Record`; `Machine` writes it to the service's tables
(ICD-05 section 3.11).
"""
from __future__ import annotations

import math
from statistics import median

import calibrate as C   # simulation/twin/calibrate.py: the method's geometry and the bin fit (motion.py puts it on the path)
import params as P

CHECK_MM = C.CHECK_MM          # [assumed] ICD-03 section 6 b step 5: 0.5 mm, a pocket off its bin's fit; two tray readings agree
TRAY_READS = 2 + C.RETRIES     # [assumed] same: a tray is read twice, then up to twice more until two readings agree: 4 in all
KEEP_R_MM = 0.18               # [derived from assumed] ICD-03 section 6 b: a part run's own r further than this from the record's is
                               # another cup (T-0323). One bin's r is at most 0.172 mm off the wall's with the same cup; at 0.25 a
                               # cup changed by 0.3 mm left 23 of 399 bins past 0.5 mm, at 0.18 none (lanes/app/part_run_r.py)

CalibrationStopped = C.CalibrationStopped
Record = C.Record


class Job(C.Job):
    """ICD-03 section 6 through the service's motion port. `link` is `motion.Link` (or anything with the twin's
    command API and its drawing: `pockets`, `wall`, `layout`). `prior` is the service's record: `r_eff`, `tops`
    (pocket -> wall top), `level_dz` (level -> dz last sent); empty on a first calibration. `on_level(level, dz)` is
    called as soon as each `SET_LEVEL_OFFSET` has been accepted, so the service can keep it at once (ICD-05 3.11)."""

    def __init__(self, link, prior: dict | None = None, on_level=None, on_pocket=None):
        super().__init__(link)
        self.on_level = on_level
        self.on_pocket = on_pocket or (lambda done, total: None)
        prior = prior or {}
        self.prior_r = prior.get("r_eff")
        self.prior_tops: dict = dict(prior.get("tops") or {})
        self.prior_dz: dict = dict(prior.get("level_dz") or {})
        self.own_r: float | None = None        # r from this run's own pockets, whether or not it was used
        self.subset: set[int] | None = None
        self._top_now: set[int] = set()        # pockets whose wall top was touched in step 2 and not yet used

    # ---- which pockets ---------------------------------------------------------------------------------------------
    def bins(self) -> dict:
        """(column, level) -> the pockets of that bin this run measures: every pocket with a floor, or the subset."""
        out: dict = {}
        for p in self.t.pockets.values():
            if self.subset is None or p.pocket_id in self.subset:
                out.setdefault((p.column, p.level), []).append(p.pocket_id)
        return out

    def station_in(self, b) -> list[int]:
        """The photo station takes its bin's fit, but only on a run that measured its whole bin (a full run): a partial
        run that touched two pockets of that bin would move it on too little."""
        return super().station_in(b) if self.subset is None else []

    # ---- step 2's wall tops are touched before the levels are set; step 4 uses them -----------------------------------
    def walls(self, pid: int) -> dict:
        if pid in self._top_now:
            self._top_now.discard(pid)
            top = self.rec.tops[pid]
        else:                                  # a re-measure (step 5): the land again, then the rest
            top = self.land(pid)
            self.rec.tops[pid] = top
        floor = self.touch(pid, 0.0, 0.0)
        floor = None if floor is None or math.isinf(floor) else floor
        self.rec.floors[pid] = floor
        found = {(a, s): self.edge(pid, a, s, top, floor) for a in ("x", "y") for s in (-1, 1)}
        self.rec.walls[pid] = found
        return found

    def levels(self) -> dict:
        """Step 2: each level's travel height from its highest wall top against the drawing. A full run sets each level
        from this run's tops and sends them all, changed or not (T-0323: the firmware may have lost what the record says
        it holds); a partial run takes the highest of this run's and the record's, never lower than the record (or the
        drawing's 0 when there is none), and sends only a change."""
        out = {}
        for level in range(P.BLOCKS_HIGH):
            tops = [z for p, z in self.rec.tops.items() if self.t.pockets[p].level == level]
            if self.subset is not None:
                tops += [z for p, z in self.prior_tops.items() if p in self.t.pockets and self.t.pockets[p].level == level
                         and p not in self.rec.tops]
            if not tops:
                continue
            nominal = P.travel_z(level) - P.LIFT_REACH_ABOVE_LEVEL_MM + C.LAND_ABOVE_FLOOR
            dz = round(min(max(max(tops) - nominal, P.LEVEL_DZ_MIN_MM), P.LEVEL_DZ_MAX_MM), 3)
            if self.subset is None:
                out[level] = dz
                continue
            before = self.prior_dz.get(level, 0.0)              # none recorded: the firmware is at the drawing's
            if dz - before > 1e-9:
                out[level] = dz
        return out

    # ---- a tray: two readings that agree ------------------------------------------------------------------------------
    def tray(self, pid: int, first) -> tuple[float, float]:
        """`first` and up to TRAY_READS - 1 more readings, each checked as it comes: the mean of the first two that agree
        within CHECK_MM. Four readings with no two agreeing stop the job (T-0265: the last reading is checked too)."""
        reads = [first]
        while True:
            agree = [(a, b) for i, a in enumerate(reads) for b in reads[i + 1:]
                     if a is not None and b is not None and math.hypot(a[0] - b[0], a[1] - b[1]) <= CHECK_MM]
            if agree:
                a, b = agree[0]
                return (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            if len(reads) >= TRAY_READS:
                raise CalibrationStopped(pid, f"no two of {len(reads)} readings agree within {CHECK_MM} mm")
            self.rec.remeasured.append(pid)
            self.walls(pid)
            reads.append(self.centre(pid))

    # ---- the job ------------------------------------------------------------------------------------------------------
    def run(self, pockets=None) -> Record:
        """Calibrate `pockets` (None: every pocket with a floor, and the station from its bin's fit). The service has
        homed and counted the wall. Raises `CalibrationStopped` naming a pocket (step 5) or a reason; any refusal or
        Klipper error that is not a probe error is raised as it is (`MotionError`), for the state machine's recovery."""
        t = self.t
        self.subset = None if pockets is None else set(pockets)
        unknown = sorted((self.subset or set()) - set(t.pockets) - set(t.layout.station))   # a bin may name those two
        if unknown:                                             # never dropped unsaid: their column would stay uncalibrated (T-0407)
            raise CalibrationStopped(unknown[0], f"it is not on the wall as it was counted, {t.wall.columns} columns")
        bins = self.bins()
        ids = [p for b in bins.values() for p in b]
        if not ids:
            return self.rec
        for pid in ids:                                         # step 2: wall tops
            self.on_pocket(0, len(ids))
            self.rec.tops[pid] = self.land(pid)
            self._top_now.add(pid)
        for level, dz in self.levels().items():                 # then each level's travel height, before any floor
            t.set_level_offset(level, dz)
            self.rec.level_dz[level] = dz
            if self.on_level is not None:
                self.on_level(level, dz)                        # kept now: the firmware holds it from here on
        for n, pid in enumerate(ids):                           # steps 3 and 4: floor, walls
            self.on_pocket(n, len(ids))
            self.walls(pid)
        spans = {p: C.h_ref("x") - (w[("x", 1)] - w[("x", -1)]) / 2 for p, w in self.rec.walls.items()
                 if w[("x", -1)] is not None and w[("x", 1)] is not None}
        whole = [v for p, v in spans.items() if not self.split(p)]
        split = [v for p, v in spans.items() if self.split(p)]
        if whole and split and abs(median(split) - median(whole)) > C.STEP_TAKEN_MM / 2:
            spans = dict(enumerate(whole))                      # T-0216: a joint inside a pocket takes half of it off r
        self.own_r = median(spans.values()) if spans else None
        if self.own_r is not None and (self.subset is None or self.prior_r is None or abs(self.own_r - self.prior_r) > KEEP_R_MM):
            self.rec.r_eff = self.own_r                         # a full run, the first, or a cup that was changed
        elif self.prior_r is not None:
            self.rec.r_eff = self.prior_r                       # ICD-03 section 6: a part run keeps the wall's r
        else:
            raise CalibrationStopped(0, "no pocket gave both X walls and no earlier calibration gave the cup's radius")
        trays = set(t.layout.trays)
        for b, bin_ids in bins.items():                         # step 5: centres and the bin's fit
            meas = {pid: self.centre(pid) for pid in bin_ids}
            meas = self.check(b, {p: d for p, d in meas.items() if p not in trays})
            for p in bin_ids:
                if p in trays:
                    meas[p] = self.tray(p, self.centre(p))
            for p, d in meas.items():
                if d is None or max(map(abs, d)) > P.MAX_POCKET_OFFSET_MM:
                    raise CalibrationStopped(p, f"offset {d} not found or past +-{P.MAX_POCKET_OFFSET_MM} mm")
            fit = C.fit_bin(t, {p: d for p, d in meas.items() if p not in trays}, self.far)
            self.rec.measured.update(meas)
            fitted = sum(p not in trays for p in bin_ids) >= 3
            for p in bin_ids:
                self.rec.offsets[p] = fit(p) if fitted and p not in trays else meas[p]
                if max(map(abs, self.rec.offsets[p])) > P.MAX_POCKET_OFFSET_MM:
                    raise CalibrationStopped(p, f"the fitted offset {self.rec.offsets[p]} is past +-{P.MAX_POCKET_OFFSET_MM} mm")
            for p in self.station_in(b):
                self.rec.offsets[p] = fit(p)
                if max(map(abs, self.rec.offsets[p])) > P.MAX_POCKET_OFFSET_MM:
                    raise CalibrationStopped(p, f"the station's fitted offset {self.rec.offsets[p]} is past +-{P.MAX_POCKET_OFFSET_MM} mm")
        t.park()                                                # step 6
        for p, (dx, dy) in self.rec.offsets.items():
            self.rec.offsets[p] = (round(dx, 3), round(dy, 3))
            t.set_pocket_offset(p, *self.rec.offsets[p])
        return self.rec


def run(link, pockets=None, prior: dict | None = None, on_level=None, on_pocket=None) -> Record:
    """One calibration job: `pockets` (None for the whole wall) through `link`, with the service's `prior` record;
    `on_level(level, dz)` after each `SET_LEVEL_OFFSET` is accepted; `on_pocket(done, total)` before each pocket is measured,
    with the head up, and may raise to end the job there (T-0352: a cancel)."""
    return Job(link, prior, on_level, on_pocket).run(pockets)
