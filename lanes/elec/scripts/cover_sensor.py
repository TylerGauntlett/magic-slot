#!/usr/bin/env python3
"""Does every cover's reed close with its cover on and open with it off, whatever else is near it? (T-0178)

    python3 lanes/elec/scripts/cover_sensor.py            print the working; exit 1 if a sensor fails
    python3 lanes/elec/scripts/cover_sensor.py --test     the same, quietly, for CI
    python3 lanes/elec/scripts/cover_sensor.py --place    a lid magnet's gap and offset against its opening lift
    python3 lanes/elec/scripts/cover_sensor.py --search   is there any place that would open by 10 mm? (about 20 s)

The cover loop (ICD-02 section 6) is one two-wire reed sensor per cover, in series. ADR-0018 Amendment 1 showed that
a reed beside a holding magnet pair can never open, because the fixed half of the pair stays when the cover goes.
So each cover carries a third, *sensing* magnet over its own reed, and the reed must sit where no other magnet (the
keepers, the other covers' pairs and sensing magnets, the trays, the joint contacts) can hold it closed.

Part: Littelfuse 59010-1-T-02-F, 3.0 mm x 9.0 mm, normally open, sensitivity T (10-15 AT), activate distance 4.9 mm
average with Littelfuse's 57020 actuator [verified: https://datasheet.chipsmall.com/59010-1-S-01-D/223622.pdf,
59010 datasheet rev. 09/16/16, read 2026-12-09; the same 4.9 mm "Average" in rev. 02/08/19:
https://www.mouser.com/datasheet/2/240/Littelfuse_Reed_Sensors_59010_Datasheet.pdf-934398.pdf, read 2026-12-10]. Leads
300 mm, 30 AWG PTFE. Read again 2026-12-13 (T-0275): pull-in 10-15 AT for option T, "the bare reed switch AT before
modification"; no drop-out AT and no release distance anywhere in the 59010's papers [verified:
https://dtsheet.com/doc/1456652/datasheet, rev. 10/23/15, and https://littelfuse.com/products/sensors/speed-sensors/
reed-sensors/59010/59010-1-t ("Magnetic Sensitivity (AT) 10 to 15", "Nominal Activate Distance (mm) 4.5"), 2026-12-13]. $9.629 each at 10, 345 in stock [verified: DigiKey 59010-1-T-02-F-ND, 2026-12-10]. Sensing magnet: the covers' own 6 x 3 mm disc (S-041, grade `GRADE`).

Model. A reed closes on the magnetic potential difference between its two ends: the ampere-turns a coil test gives
it are exactly that. So every magnet is a cylinder of surface charge +-M on its end faces (as lanes/cad/magnet_pull.py),
its scalar potential is integrated numerically at each end of the reed, and the difference dPsi (in A) is what the
reed sees. dPsi from several magnets adds; the neighbours are summed as absolute values (worst polarity).

Thresholds, from the maker's figures and nothing else (ladder rung 3: the unknown is swept):
- to close, design case: a test coil at least as long as the blade span puts at most its ampere-turns across the
  span, so a class T reed closes at dPsi <= 15 A [derived from the verified 10-15 AT]. The sensing magnet must give
  three times that with the cover at its worst.
- to close, extreme case: the dPsi of the 57020 actuator at the T class's distance. Littelfuse does not say what magnet is inside
  the 57020 (5.10 x 15.24 mm, 30 % glass-filled PBT), so its remanence is swept from 0.25 T (bonded ferrite) to 1.25 T
  (sintered NdFeB or cast AlNiCo); the sensing magnet must still beat the HIGHEST, at the older datasheet's minimum
  4.5 mm. (Only the ferrite end of the sweep agrees with the AT figures, which is evidence the extreme is pessimistic.)
- to open: release is not given for the 59010. The 59020 (same 57020 actuator, same 10-15 AT reed class T) is
  given both: activate 3.5 mm, deactivate 9.5 mm [verified: https://www.littelfuse.com/~/media/electronics/datasheets/
  reed_sensors/littelfuse_reed_sensors_59020_datasheet.pdf.pdf, rev. 07/25/25, read 2026-12-09]. Their dPsi ratio is
  taken as the 59010's release ratio [assumed], applied to the LOWEST close threshold (weakest actuator, a 10 AT reed).
  Every neighbour summed must stay under half of that.

Geometry is the wall frame (cad/parts/bin_shell.py; X along the wall from the first bin's left edge, Y from the front
of the pocket block, Z up from the underside of the bottom bins). The constants are read from bin_shell.py's source
(`read_bin_shell()`; it needs build123d to import, so its plain assignments are evaluated on their own).

How far a cover must lift before its reed opens (T-0275; T-0283, `lift_check()`). The sensing magnet is moved away along
its own axis (a lid straight up; a back cover's head pulled back, which at z 190 is a move along y) until its dPsi at
the reed, plus every other magnet's at worst polarity, falls under the reed's release: worst over the 1 mm tolerances,
over walls of 2, 3 and 4 columns and both cap widths. "Every other magnet" is the neighbours check() sums and the
cover's own holding magnets, which rise with it (T-0283: they were left out). The release is a pull-in times the 59020's
ratio. The pull-in is not known in the model's unit, so it is read two ways:
- **through the actuator** (thresholds(), close_min to close_max): what the 57020 gives at the published distance. Its low
  end rests on the magnet inside the 57020 being at least 0.25 T [assumed]; the maker does not say what it is.
- **directly** (T_AT): the class's 10 to 15 ampere-turns taken as the potential difference itself. A coil puts at most
  its ampere-turns across the blades, so this is the most the class allows a reed to need, not the least [derived].
Asserted: every reed opens at or before STATED_LIFT (ICD-02 section 6) on the first reading, at every blade span swept.
The second reading is printed, not asserted: its weakest reed opens later than STATED_LIFT. The gaps are contact physics
and the model is not bench evidence; B-002 step 43 measures them. `check_icd02.py` holds ICD-02's figures to this file.
"""
import ast
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
MU0 = 4e-7 * math.pi

# --- read from cad/parts/bin_shell.py (T-0275: no copies) --------------------------------------------------------
# bin_shell.py needs build123d to import, so its module-level assignments are evaluated on their own, in order, with
# the twin's params.py as `P`; any that needs more than that (a solid, another module) is skipped. A name this script
# needs that cannot be read stops it, naming the name.
_NEEDED = ("W", "H", "NZ", "GUIDE_Y", "RAIL_BACK", "RAIL_ZC", "RAIL_LIP", "KEEPER_CLEAR", "MAG_D", "MAG_T", "SEAT_T",
           "LID_MAG_X", "BACK_MAG_X", "TOWER", "SHELL", "END_MAG", "END_BOSS", "LINTEL_Y", "LINTEL_TOP", "CONTACT_YZ",
           "BASE_H", "LID_T")


def read_bin_shell(names=_NEEDED, path=None):
    """{name: value} for `names`, evaluated from bin_shell.py's own source."""
    sys.path.insert(0, os.path.join(ROOT, "simulation", "twin"))
    import params
    src = open(path or os.path.join(ROOT, "cad", "parts", "bin_shell.py")).read()
    ns = {"P": params, "math": math}
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign):
            try:
                exec(compile(ast.Module(body=[node], type_ignores=[]), "bin_shell.py", "exec"), ns)
            except Exception:
                continue
    missing = [n for n in names if n not in ns]
    if missing:
        raise SystemExit(f"cover_sensor.py: cannot read from bin_shell.py: {missing}")
    return {n: ns[n] for n in names}


_B = read_bin_shell()
W, H, NZ = _B["W"], _B["H"], _B["NZ"]          # 216 a column, 100 level pitch, 2 levels
TOP = NZ * H                                    # 200: top of the top bins = underside of the lids
GUIDE_Y, RAIL_BACK, RAIL_ZC = _B["GUIDE_Y"], _B["RAIL_BACK"], _B["RAIL_ZC"]   # 229, 239, 190
RAIL_LIP, KEEPER_CLEAR = _B["RAIL_LIP"], _B["KEEPER_CLEAR"]                  # 1.8 [assumed in bin_shell], 0.1
MAG_D, MAG_T = _B["MAG_D"], _B["MAG_T"]        # 6 x 3 disc (S-041) [verified in bin_shell]
SEAT_REC = round(_B["SEAT_T"] - MAG_T, 3)       # 0.1: a pair's magnet sits this far below its face
LID_MAG_X, BACK_MAG_X = _B["LID_MAG_X"], _B["BACK_MAG_X"]
TOWER, SHELL, LID_T = _B["TOWER"], _B["SHELL"], _B["LID_T"]
END_MAG = _B["END_MAG"]
END_BOSS_DROP = _B["END_BOSS"][2]
LINTEL_Y, LINTEL_TOP = _B["LINTEL_Y"], _B["LINTEL_TOP"]
CONTACT_YZ = _B["CONTACT_YZ"]                   # joint contact centre on a base face (y, z above the base's underside)
BASE_H = _B["BASE_H"]
CAPS = (50.0, 82.0)          # end cap widths swept: ADR-0016's 50 and ADR-0027 Amendment 1's 82 (bin_shell draws 82,
CAP = CAPS[1]                # read there through _rack, which needs build123d)
TRAY_MAG_Z = 47.0            # lanes/mech/section_check.py: the tray pair's axis above the bin's underside
# The magnets' grade, stated once for this file (T-0459). `magnet_grades.py` runs these checks and the hold sums for the other
# grade; cad's magnet_pull.py and mech's cover_check.py still type N48's remanence themselves.
GRADE = "N48"                # S-041 as bought
BR_RANGE = {"N48": (1.37, 1.42),   # T [verified: https://supermagnete.de/eng/data_table.php, 2026-12-28]
            "N52": (1.42, 1.48)}   # T: lowest [verified: same page, 1.42 to 1.47]; highest [verified:
                                   # https://www.first4magnets.com/us/neodymium-magnet-information/grades-of-neodymium-magnets, 1.43 to 1.48, 2026-12-28]
BR_USED = {"N48": 1.40, "N52": 1.48}   # T the checks run at: N48 as ADR-0018's neighbour check (T-0126) [assumed]; N52 at its
                             # strong end, where a reed opens latest
BR = BR_USED[GRADE]

# --- the part and its actuator, from the maker ------------------------------------------------------------------
REED_D, REED_L = 3.0, 9.0    # 59010 body [verified: 59010 datasheet, above]
REED_SPAN = 7.0              # mm between the two blade ends inside the 9 mm body [assumed]; swept 5 to 8 in sweep()
ACT_D, ACT_L = 5.10, 15.24   # 57020 actuator body [verified: both datasheets above]; magnet assumed to fill it
T_ACTIVATE = (4.5, 4.9)      # mm 59010 class T: minimum (rev. 10/23/15 copy) and average (rev. 09/16/16) [verified]
T_AT = (10.0, 15.0)          # class T pull-in AT [verified]
ACT_59020 = (3.5, 9.5)       # mm 59020 class T activate, deactivate with the 57020 [verified]
REED_SPAN_59020 = 11.0       # mm in its 15.24 mm body [assumed]
ACT_BR = (0.25, 1.25)        # T: the 57020's unknown magnet, swept [assumed range]

# --- where the reeds and sensing magnets go (this task's proposal to cad) ----------------------------------------
LID_REED_X = W - 40.0        # 176: reed centre along a bin lid's column, in a pocket on top of the top bin's lintel
LID_REED_Y = 8.0             # in the lintel (y 0 to 16), behind the clip slots (y < 2.4), in front of the beam (18.5)
REED_TOP_BELOW = 0.2         # mm the reed's top sits under the surface its cover lands on
BACK_REED_X = W / 2          # 108: reed centre in the top rail's rear slot, half way between the keepers
BACK_REED_DEPTH = RAIL_LIP + 0.1 + REED_D / 2   # 3.4 mm reed axis behind the rail's back face: a holder presses it up under the lips [assumed slot]
END_REED_IN = 8.5            # mm reed centre from the end module's outer wall's outer face (wall 3, boss 1 mm skin, half 4.5)
END_REED_Y = 4.5             # mm in a 9 mm corner boss behind the front wall (y 0 to 9); the beam never comes forward of 18.5
MAG_OFFSET = 3.0             # mm a lid's sensing magnet's centre along the reed from its centre (T-0275; was 4.5, over the
                             # end): 1.5 mm in from the end falls faster from seated to lifted and still closes at an 8 mm
                             # blade span; 2.5 does not (`cover_sensor.py --place` lists the trade)
BACK_MAG_OFFSET = REED_L / 2 # mm a back cover's: stays over the end (T-0178). Its 2.0 mm gap leaves no margin to give up:
                             # at 3.5 its worst seated dPsi falls under the extreme close threshold at an 8 mm blade span
LID_SENSE_REC = 0.9          # mm a lid's SENSING magnet's face above the lid's underside (T-0275; was SEAT_REC 0.1): a
                             # 3.9 mm blind seat in the 5 mm lid, 1.1 mm skin. The lid's gap to its reed becomes 1.1 mm,
                             # nearer the back cover's 2.0; the pairs' seats are unchanged
STATED_LIFT = 15.0           # mm a cover lifted this far opens its reed, for the actuator reading of the pull-in (ICD-02
                             # section 6; was 14, T-0275, before the other magnets counted) [derived from assumed]
MOVE_TOL = 1.0               # mm a cover may sit off along X or Y on its locating features [assumed]
GAP_TOL = 0.5                # mm a cover may sit high (dirt, a print 0.5 out) [assumed]
MARGIN_CLOSE_AT = 3.0        # own dPsi over the class's top AT, at the worst tolerance (the design case)
MARGIN_CLOSE_EXTREME = 1.0   # own dPsi over the highest close threshold of the actuator sweep (must still close)
MARGIN_OPEN = 2.0            # lowest release threshold over the summed neighbours


def _disc(R, n_r=24, n_t=48):
    r = (np.arange(n_r) + 0.5) / n_r * R
    th = (np.arange(n_t) + 0.5) / n_t * 2 * math.pi
    rr, tt = np.meshgrid(r, th, indexing="ij")
    return (rr * np.cos(tt)).ravel(), (rr * np.sin(tt)).ravel(), ((R / n_r) * rr * (2 * math.pi / n_t)).ravel()


_GRID = {}


def phi(points, centre, axis, d, t, br):
    """Magnetic scalar potential (A) at `points` (n x 3, mm) of a cylinder magnet: centre, unit axis, diameter, length."""
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    u = np.cross(axis, [1.0, 0, 0]) if abs(axis[0]) < 0.9 else np.cross(axis, [0, 1.0, 0])
    u /= np.linalg.norm(u)
    v = np.cross(axis, u)
    if d not in _GRID:
        _GRID[d] = _disc(d / 2)
    x, y, a = _GRID[d]
    m = br / MU0
    out = np.zeros(len(points))
    for s in (1, -1):
        src = np.asarray(centre, float)[None, :] + s * t / 2 * axis[None, :] + x[:, None] * u[None, :] + y[:, None] * v[None, :]
        dist = np.linalg.norm(points[:, None, :] - src[None, :, :], axis=2) * 1e-3
        out += s * m / (4 * math.pi) * np.sum(a[None, :] * 1e-6 / dist, axis=1)
    return out


def dpsi(reed_c, reed_axis, span, magnet):
    """Potential difference (A) between the reed's two blade ends from one magnet (centre, axis, d, t, br)."""
    ax = np.asarray(reed_axis, float)
    ends = np.array([np.asarray(reed_c, float) - ax * span / 2, np.asarray(reed_c, float) + ax * span / 2])
    f = phi(ends, *magnet)
    return float(f[0] - f[1])


def thresholds(span=REED_SPAN):
    """(close_max, close_min, release_ratio, release_min), all in A of dPsi."""
    def act(g, br, sp):                           # 57020 lying parallel beside the reed, g mm between their surfaces
        return abs(dpsi((0, 0, 0), (1, 0, 0), sp, ((0, 0, REED_D / 2 + g + ACT_D / 2), (1, 0, 0), ACT_D, ACT_L, br)))
    close_max = act(T_ACTIVATE[0], ACT_BR[1], span)
    close_min = act(T_ACTIVATE[1], ACT_BR[0], span) * T_AT[0] / sum(T_AT) * 2      # a 10 AT reed against the average 12.5
    ratio = act(ACT_59020[1], 1.0, REED_SPAN_59020) / act(ACT_59020[0], 1.0, REED_SPAN_59020)
    return close_max, close_min, ratio, close_min * ratio


def magnet(c, axis):
    return (c, axis, MAG_D, MAG_T, BR)


def layout(ncols=3, cap=CAP):
    """Every sensor and every magnet of a wall of `ncols` columns.

    Returns (sensors, magnets): sensors is a list of (name, reed centre, sensing magnet); magnets a list of
    (name, owner cover or None if fixed, magnet). A cover's own magnets leave with it."""
    sensors, mags = [], []
    lid_z = TOP + SEAT_REC + MAG_T / 2                                   # a lid pair magnet's centre: seat from the underside
    sense_z = TOP + LID_SENSE_REC + MAG_T / 2                            # a lid's sensing magnet's centre
    key_top_z = TOP - RAIL_LIP - KEEPER_CLEAR - SEAT_REC - MAG_T / 2     # its partner under the top slot's lips
    back_y = RAIL_BACK + SEAT_REC + MAG_T / 2                            # a back cover's boss magnet
    key_back_y = RAIL_BACK - RAIL_LIP - KEEPER_CLEAR - SEAT_REC - MAG_T / 2
    reed_z = TOP - REED_TOP_BELOW - REED_D / 2
    for c in range(ncols):
        x0 = c * W
        lid, back = f"lid{c}", f"back{c}"
        r = (x0 + LID_REED_X, LID_REED_Y, reed_z)
        sensors.append((lid, r, magnet((r[0] + MAG_OFFSET, r[1], sense_z), (0, 0, 1))))
        r = (x0 + BACK_REED_X, RAIL_BACK - BACK_REED_DEPTH, RAIL_ZC)
        sensors.append((back, r, magnet((r[0] + BACK_MAG_OFFSET, back_y, RAIL_ZC), (0, 1, 0))))
        for i, x in enumerate(LID_MAG_X):
            mags.append((f"{lid} pair {i}", lid, magnet((x0 + x, GUIDE_Y, lid_z), (0, 0, 1))))
            mags.append((f"{lid} keeper {i}", None, magnet((x0 + x, GUIDE_Y, key_top_z), (0, 0, 1))))
        for i, x in enumerate(BACK_MAG_X):
            mags.append((f"{back} pair {i}", back, magnet((x0 + x, back_y, RAIL_ZC), (0, 1, 0))))
            mags.append((f"{back} keeper {i}", None, magnet((x0 + x, key_back_y, RAIL_ZC), (0, 1, 0))))
        for i, x in enumerate((36.0, 108.0, 180.0)):                     # trays: counted in every column, IO or not
            for y in (-1.6, 1.6):
                mags.append((f"tray{c}{i}", None, magnet((x0 + x, y, H + TRAY_MAG_Z), (0, 1, 0))))
    for j in range(ncols + 1):                                            # joint contacts, one magnet a side [assumed size]
        mags.append((f"joint{j}", None, magnet((j * W, CONTACT_YZ[0], CONTACT_YZ[1] - BASE_H), (1, 0, 0))))
    for name, outer, sgn in (("tower_lid", -TOWER, 1), ("cap_lid", ncols * W + cap, -1)):
        r = (outer + sgn * END_REED_IN, END_REED_Y, reed_z)
        sensors.append((name, r, magnet((r[0] + sgn * MAG_OFFSET, r[1], sense_z), (0, 0, 1))))
        for i, y in enumerate(END_MAG[1]):
            x = outer + sgn * END_MAG[0]
            mags.append((f"{name} pair {i}", name, magnet((x, y, lid_z), (0, 0, 1))))
            wall_z = TOP - END_BOSS_DROP - SEAT_REC - MAG_T / 2
            mags.append((f"{name} wall {i}", None, magnet((x, y, wall_z), (0, 0, 1))))
    return sensors, mags


def check(ncols=3, cap=CAP, span=REED_SPAN, verbose=True):
    close_max, close_min, ratio, release_min = thresholds(span)
    sensors, mags = layout(ncols, cap)
    worst = []
    ok = True
    for name, reed, own in sensors:
        # cover on, at its worst tolerance: own sensing magnet moved, everything else adds against it
        owns = []
        for dx in (-MOVE_TOL, 0, MOVE_TOL):
            for dy in (-MOVE_TOL, 0, MOVE_TOL):
                ax = np.asarray(own[1], float)                                  # the magnet's axis is its gap direction
                side = np.array([0.0, 1.0, 0.0]) if ax[2] else np.array([0.0, 0.0, 1.0])
                c = np.asarray(own[0]) + np.array([dx, 0, 0]) + dy * side + GAP_TOL * ax
                owns.append(abs(dpsi(reed, (1, 0, 0), span, (tuple(c),) + own[1:])))
        others_all = [abs(dpsi(reed, (1, 0, 0), span, m)) for _, owner, m in mags if owner != name]
        others_sens = [abs(dpsi(reed, (1, 0, 0), span, s[2])) for s in sensors if s[0] != name]
        neighbours = sum(others_all) + sum(others_sens)
        top = sorted([(abs(dpsi(reed, (1, 0, 0), span, m)), n) for n, owner, m in mags if owner != name]
                     + [(abs(dpsi(reed, (1, 0, 0), span, s[2])), s[0] + " sensing") for s in sensors if s[0] != name])[-1]
        on = min(owns) - neighbours
        close_ok = on >= MARGIN_CLOSE_EXTREME * close_max and on >= MARGIN_CLOSE_AT * T_AT[1]
        open_ok = neighbours * MARGIN_OPEN <= release_min
        ok &= close_ok and open_ok
        worst.append((name, max(owns), min(owns), neighbours, top))
        if verbose:
            print(f"  {name:10s} own {min(owns):6.1f} to {max(owns):6.1f} A; neighbours {neighbours:6.3f} A "
                  f"(largest {top[0]:.3f} from {top[1]}); on/15 AT {on / T_AT[1]:5.1f}, on/extreme {on / close_max:4.2f}, open margin "
                  f"{release_min / max(neighbours, 1e-9):6.1f}  {'ok' if close_ok and open_ok else 'FAIL'}")
    return ok, (close_max, close_min, ratio, release_min), worst


def _own(reed, m, lift=0.0, dx=0.0, ds=0.0, span=REED_SPAN):
    """dPsi (A) at `reed` of its sensing magnet `m` moved `lift` mm along its axis, dx along x, ds across."""
    ax = np.asarray(m[1], float)
    side = np.array([0.0, 1.0, 0.0]) if ax[2] else np.array([0.0, 0.0, 1.0])
    c = np.asarray(m[0], float) + lift * ax + np.array([dx, 0.0, 0.0]) + ds * side
    return abs(dpsi(reed, (1, 0, 0), span, (tuple(c),) + tuple(m[1:])))


def _lift_where(reed, m, target, span, worst, others=None):
    """Smallest lift (mm, to 0.01) at which the magnet's dPsi, plus `others(lift)`, falls under `target`: with worst=True,
    the highest over the cover's 1 mm tolerances along and across (it opens last); else nominal. It falls with lift."""
    tol = (-MOVE_TOL, 0.0, MOVE_TOL) if worst else (0.0,)
    f = lambda lift: max(_own(reed, m, lift, a, b, span) for a in tol for b in tol) + (others(lift) if others else 0.0)
    lo, hi = 0.0, 0.5
    while f(hi) >= target:
        lo, hi = hi, hi + 0.5
        if hi > 60:
            return float("inf")
    if f(lo) < target:
        return lo
    while hi - lo > 0.01:
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) >= target else (lo, mid)
    return round(hi, 2)


def lift_cases(span):
    """{kind of cover: (reed, sensing magnet, fixed, pairs)}: the worst `fixed` (A, every magnet that stays when this cover
    goes, summed at worst polarity) over 2, 3 and 4 columns and both caps, and the cover's own holding magnets."""
    out = {}
    for ncols in (2, 3, 4):
        for cap in CAPS:
            sensors, mags = layout(ncols, cap)
            for name, reed, m in sensors:
                stay = [x for _, owner, x in mags if owner != name] + [s[2] for s in sensors if s[0] != name]
                fixed = sum(abs(dpsi(reed, (1, 0, 0), span, x)) for x in stay)
                kind = name.rstrip("0123456789")
                if kind not in out or fixed > out[kind][2]:
                    out[kind] = (reed, m, fixed, [x for _, owner, x in mags if owner == name])
    return out


def _others(case, span):
    """lift -> dPsi (A) of every magnet but the sensing one: the fixed ones, and the cover's own pairs risen with it."""
    reed, m, fixed, pairs = case
    return lambda lift: fixed + sum(_own(reed, x, lift, span=span) for x in pairs)


def lift_check(span=REED_SPAN, verbose=True):
    """Per kind of cover: the lift at which the reed closes again coming down (nominal, its own magnet alone) and opens
    going up (worst, every other magnet against it), for each reading of the pull-in. Returns (ok, rows, need10): rows
    is [(kind, {reading: (pull-in A, closes mm, opens mm)})]; ok if every opening lift on the actuator reading is at most
    STATED_LIFT; need10 the lowest pull-in (A) at which every reed opens within 10 mm."""
    close_max, close_min, ratio, _ = thresholds(span)
    pulls = {"actuator, weakest": close_min, "actuator, strongest": close_max,
             "direct, 10 AT": T_AT[0], "direct, 15 AT": T_AT[1]}
    tol = (-MOVE_TOL, 0.0, MOVE_TOL)
    rows, ok, need10 = [], True, 0.0
    for kind, case in lift_cases(span).items():
        reed, m = case[:2]
        others = _others(case, span)
        row = {k: (c, _lift_where(reed, m, c, span, False), _lift_where(reed, m, c * ratio, span, True, others))
               for k, c in pulls.items()}
        ok &= all(v[2] <= STATED_LIFT for k, v in row.items() if k.startswith("actuator"))
        at10 = max(_own(reed, m, 10.0, a, b, span) for a in tol for b in tol) + others(10.0)
        need10 = max(need10, at10 / ratio)        # it opens by 10 mm once its release, ratio x pull-in, exceeds this
        rows.append((kind, row))
        if verbose:
            print(f"  {kind} (other magnets {others(STATED_LIFT):.2f} A at {STATED_LIFT:.0f} mm; 10 mm needs a pull-in >= {at10 / ratio:.1f} A)")
            for k, (c, cl, op) in row.items():
                print(f"    {k:20s} pull-in {c:5.1f} A: closes at {cl:5.2f}, opens at {op:5.2f} mm")
    return ok, rows, need10


def bench_gap(lift):
    """{kind: mm} the widest gap (reed top to magnet face) at which one reed and its magnet alone on a bench, as B-002 step 43
    measures them, may still open if a cover lifted `lift` is to open it in the machine: the gap where the magnet alone
    gives what every magnet together gives there at the worst tolerance. Lowest over blade spans 5, 7 and 8 mm."""
    tol, out = (-MOVE_TOL, 0.0, MOVE_TOL), {}
    for span in (5.0, 7.0, 8.0):
        for kind, case in lift_cases(span).items():
            reed, m = case[:2]
            seated = abs(np.dot(np.subtract(m[0], reed), m[1])) - REED_D / 2 - MAG_T / 2
            there = max(_own(reed, m, lift, a, b, span) for a in tol for b in tol) + _others(case, span)(lift)
            gap = float(seated + _lift_where(reed, m, there, span, False))
            out[kind] = min(out.get(kind, gap), gap)
    return out


def lift_summary():
    """The figures ICD-02 section 6 states, over blade spans 5, 7 and 8 mm."""
    spans = {sp: lift_check(sp, verbose=False) for sp in (5.0, 7.0, 8.0)}
    opens = lambda key, pick: pick(row[key][2] for _, rows, _ in spans.values() for _, row in rows)
    closes = [row["actuator, weakest"][1] for _, row in spans[REED_SPAN][1]]
    pulls = spans[REED_SPAN][1][0][1]
    return {"ok": all(k for k, _, _ in spans.values()), "stated": STATED_LIFT,
            "worst": opens("actuator, weakest", max), "pull_min": pulls["actuator, weakest"][0],
            "pull_max": pulls["actuator, strongest"][0], "closes": (min(closes), max(closes)),
            "direct10": (opens("direct, 10 AT", min), opens("direct, 10 AT", max)),
            "direct15": (opens("direct, 15 AT", min), opens("direct, 15 AT", max)),
            "need10": spans[REED_SPAN][2]}


def place_search():
    """The sensing magnet's place along the reed and the lid's gap that open soonest at the weakest pull-in and still
    close seated at the worst stack-up as firmly as the back cover does (its worst seated dPsi, as T-0178 placed it)."""
    close_max, close_min, ratio, _ = thresholds()
    reed = (0.0, 0.0, 0.0)
    back_worst = 145.0                                   # A, the back cover's worst seated own field (check(), T-0178)
    out = []
    for gap in (0.3, 0.7, 1.1, 1.5):                     # mm reed top to magnet face; 1.5 leaves a 0.7 mm skin
        for off in (2.5, 3.0, 3.5, 4.0, 4.5, 5.0):
            m = magnet((off, 0.0, REED_D / 2 + gap + MAG_T / 2), (0, 0, 1))
            seat = min(_own(reed, m, GAP_TOL, a, b) for a in (-1, 0, 1) for b in (-1, 0, 1))
            out.append((_lift_where(reed, m, close_min * ratio, REED_SPAN, True), gap, off, seat))
    print("lift to open at the weakest pull-in (mm), lid gap (mm), offset along the reed (mm), worst seated dPsi (A):")
    for row in sorted(out):
        print("  %5.1f  %4.1f  %4.1f  %6.1f %s" % (row + ("" if row[3] >= back_worst else "(below the back cover's)",)))


def no_place_search():
    """Is there any place for the S-041 disc that both closes the strongest reed seated and opens the weakest by 10 mm? (T-0283:
    T-0275 answered it in a scratch search that was not kept.) Per blade span, the place whose smaller ratio is best:
    seated / needs = its worst seated dPsi over close_max, 10 mm / allows = the weakest reed's release over its worst dPsi
    lifted 10 mm. Both must reach 1. The neighbours are left out, which favours finding a place."""
    reed, tol = (0.0, 0.0, 0.0), (-MOVE_TOL, 0.0, MOVE_TOL)
    print("best place at each blade span (both ratios must reach 1 for 10 mm to be claimed):")
    for span in (5.0, 7.0, 8.0):
        close_max, _, _, release_min = thresholds(span)
        best = (0.0,)
        for gap in np.arange(0.3, 5.01, 0.4):              # mm reed top to magnet face, seated
            for along in np.arange(0.0, 9.01, 0.5):        # mm along the reed from its centre
                for across in (0.0, 1.0, 2.0, 3.0, 4.0, 6.0):
                    m = magnet((along, across, REED_D / 2 + gap + MAG_T / 2), (0, 0, 1))
                    seat = min(_own(reed, m, GAP_TOL, a, b, span) for a in tol for b in tol) / close_max
                    open10 = release_min / max(_own(reed, m, 10.0, a, b, span) for a in tol for b in tol)
                    best = max(best, (min(seat, open10), seat, open10, gap, along, across))
        print("  span %.0f: %.2f (seated %.2f, 10 mm %.2f) at gap %.1f, %.1f along, %.1f across" % ((span,) + best))


def main(argv):
    quiet = "--test" in argv
    if "--search" in argv:
        no_place_search()
        return
    if "--place" in argv:
        place_search()
        return
    cm, cn, ratio, rel = thresholds()
    if not quiet:
        print("Thresholds (dPsi between the reed's blade ends, A):")
        print(f"  close, worst case (57020 at {T_ACTIVATE[0]} mm, {ACT_BR[1]} T):  {cm:6.1f}")
        print(f"  close, easiest (57020 at {T_ACTIVATE[1]} mm, {ACT_BR[0]} T, 10 AT reed): {cn:6.1f}")
        print(f"  release ratio from the 59020 ({ACT_59020[1]} against {ACT_59020[0]} mm): {ratio:.3f}"
              f"  -> lowest release {rel:.1f} A (a field along the reed of {rel / (REED_SPAN * 1e-3) * MU0 * 1e3:.2f} mT)")
        print(f"\nMVP wall, three columns, cap as drawn ({CAP:.0f} mm), cover seated:")
    ok, _, _ = check(3, CAP, REED_SPAN, verbose=not quiet)
    if not quiet:
        reed = (BACK_REED_X, RAIL_BACK - BACK_REED_DEPTH, RAIL_ZC)
        keeper = magnet((BACK_REED_X + REED_L / 2 + 10.0, RAIL_BACK - 5.4, RAIL_ZC), (0, 1, 0))
        lid_over = magnet((BACK_REED_X + MAG_OFFSET, GUIDE_Y, TOP + SEAT_REC + MAG_T / 2), (0, 0, 1))
        print("\nWhy not nearer (counter-examples, both must fail the open test):")
        for what, m in (("a keeper 10 mm beyond the reed's end", keeper),
                        ("the lid's sensing magnet in the rail's top slot over the back-cover reed", lid_over)):
            d = abs(dpsi(reed, (1, 0, 0), REED_SPAN, m))
            print(f"  {what}: {d:.1f} A against the lowest release {rel:.1f} A -> "
                  f"{'held closed: FAILS' if d * MARGIN_OPEN > rel else 'opens'}")
        print(f"\nAnything else near a reed (a motor's stray field, the Earth's 0.05 mT) must stay under "
              f"{rel / MARGIN_OPEN / (REED_SPAN * 1e-3) * MU0 * 1e3:.2f} mT along it.")
    cases = [(n, cap, sp) for n in (2, 3, 4) for cap in CAPS for sp in (5.0, 7.0, 8.0)]
    bad = []
    for n, cap, sp in cases:
        k, _, _ = check(n, cap, sp, verbose=False)
        if not k:
            bad.append((n, cap, sp))
    if not quiet:
        print(f"\nSwept: 2, 3, 4 columns x cap 50 and 82 mm x blade span 5, 7, 8 mm: {len(cases) - len(bad)} of "
              f"{len(cases)} pass" + (f"; fail: {bad}" if bad else ""))
    if not quiet:
        print(f"\nLifting a cover (T-0275, T-0283): lift from seated at which the reed closes coming down (nominal) and opens"
              f" going up (worst over 1 mm along and across, every other magnet against it), blade span {REED_SPAN:.0f} mm:")
        lift_check(REED_SPAN)
    L = lift_summary()
    if not quiet:
        print(f"  Over blade spans 5 to 8 mm, read through the actuator (magnet of at least {ACT_BR[0]} T [assumed]): every reed "
              f"opens by {L['worst']:.2f} mm, against the stated {STATED_LIFT:.0f} mm (ICD-02 section 6).\n"
              f"  Read directly as 10 to 15 A: opens at {L['direct10'][0]:.1f} to {L['direct10'][1]:.1f} mm (10 A), "
              f"{L['direct15'][0]:.1f} to {L['direct15'][1]:.1f} mm (15 A): the stated lift does not cover that reading.\n"
              f"  Within 10 mm only if the pull-in is at least {L['need10']:.1f} A (span 7).")
    if not quiet:
        for lift in (STATED_LIFT, 10.0):
            print(f"  On the bench (one reed, its magnet, B-002 step 43) a lift of {lift:.0f} mm holds if the opening gap is at most "
                  + ", ".join(f"{g:.1f} mm ({k})" for k, g in bench_gap(lift).items() if k in ("lid", "back")) + ".")
    if not ok or bad:
        raise SystemExit("a cover sensor would not close with its cover on, or not open with it off")
    if not L["ok"]:
        raise SystemExit(f"a cover lifted {STATED_LIFT} mm would not open its reed at the weakest pull-in")
    if quiet:
        print(f"cover_sensor: {len(cases) + 1} walls, every sensor closes and opens; every reed opens by "
              f"{L['worst']:.2f} mm of lift (stated {STATED_LIFT:.1f}; up to {L['direct10'][1]:.1f} if the class's 10 AT is read directly)")


if __name__ == "__main__":
    main(sys.argv[1:])
