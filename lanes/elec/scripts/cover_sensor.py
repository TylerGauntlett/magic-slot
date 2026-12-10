#!/usr/bin/env python3
"""Does every cover's reed close with its cover on and open with it off, whatever else is near it? (T-0178)

    python3 lanes/elec/scripts/cover_sensor.py            print the working; exit 1 if a sensor fails
    python3 lanes/elec/scripts/cover_sensor.py --test     the same, quietly, for CI

The cover loop (ICD-02 section 6) is one two-wire reed sensor per cover, in series. ADR-0018 Amendment 1 showed that
a reed beside a holding magnet pair can never open, because the fixed half of the pair stays when the cover goes.
So each cover carries a third, *sensing* magnet over its own reed, and the reed must sit where no other magnet (the
keepers, the other covers' pairs and sensing magnets, the trays, the joint contacts) can hold it closed.

Part: Littelfuse 59010-1-T-02-F, 3.0 mm x 9.0 mm, normally open, sensitivity T (10-15 AT), activate distance 4.9 mm
average with Littelfuse's 57020 actuator [verified: https://datasheet.chipsmall.com/59010-1-S-01-D/223622.pdf,
59010 datasheet rev. 09/16/16, read 2026-12-09; the same 4.9 mm "Average" in rev. 02/08/19:
https://www.mouser.com/datasheet/2/240/Littelfuse_Reed_Sensors_59010_Datasheet.pdf-934398.pdf, read 2026-12-10]. Leads
300 mm, 30 AWG PTFE. $9.629 each at 10, 345 in stock [verified: DigiKey 59010-1-T-02-F-ND, 2026-12-10]. Sensing magnet: the covers' own 6 x 3 mm N48 disc (S-041).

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
of the pocket block, Z up from the underside of the bottom bins). The constants are copied from bin_shell.py, which
needs build123d; `_check_copies()` re-reads them from its source text and fails if one has moved.
"""
import ast
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
MU0 = 4e-7 * math.pi

# --- copied from cad/parts/bin_shell.py (checked by _check_copies) --------------------------------------------
W = 216.0                    # mm a column: 3 x 72 pitch
NZ, H = 2, 100.0             # levels, level pitch
TOP = NZ * H                 # 200: top of the top bins = underside of the lids
GUIDE_Y = 229.0              # top guide rail centre (Y_BACK 241 - 2 - 10)
RAIL_BACK = 239.0            # rail's back face
RAIL_ZC = 190.0              # rail's centre and its rear slot's
RAIL_LIP = 1.8               # slot lips [assumed in bin_shell]
KEEPER_CLEAR = 0.1
MAG_D, MAG_T = 6.0, 3.0      # disc magnet, N48 [verified in bin_shell: apexmagnets.com, 2026-12-05]
SEAT_REC = 0.1               # SEAT_T 3.1 - MAG_T: a magnet sits 0.1 below its face
LID_MAG_X = (22.0, W - 22.0)
BACK_MAG_X = (36.0, W - 36.0)
TOWER, CAP = 120.0, 50.0     # end modules as drawn (ADR-0027 Amendment 1 makes the cap 82: CAP_AMENDED, swept below)
SHELL = 3.0
END_MAG = (SHELL + 4.5, (200.0, 211.0))
END_BOSS_DROP = 0.8          # END_BOSS[2]
LINTEL_Y, LINTEL_TOP = 16.0, 4.0
CONTACT_YZ = (68.5, 24.0)    # joint contact centre on a base face (y, z above the base's underside); base is 70 tall
BASE_H = 70.0
TRAY_MAG_Z = 47.0            # lanes/mech/section_check.py: the tray pair's axis above the bin's underside
CAP_AMENDED = 82.0
BR_N48 = 1.40                # T, as ADR-0018's neighbour check (T-0126) [assumed]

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
MAG_OFFSET = REED_L / 2      # mm sensing magnet's centre along the reed from its centre: over one end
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
    return (c, axis, MAG_D, MAG_T, BR_N48)


def layout(ncols=3, cap=CAP):
    """Every sensor and every magnet of a wall of `ncols` columns.

    Returns (sensors, magnets): sensors is a list of (name, reed centre, sensing magnet); magnets a list of
    (name, owner cover or None if fixed, magnet). A cover's own magnets leave with it."""
    sensors, mags = [], []
    lid_z = TOP + SEAT_REC + MAG_T / 2                                   # a lid magnet's centre: seat from the underside
    key_top_z = TOP - RAIL_LIP - KEEPER_CLEAR - SEAT_REC - MAG_T / 2     # its partner under the top slot's lips
    back_y = RAIL_BACK + SEAT_REC + MAG_T / 2                            # a back cover's boss magnet
    key_back_y = RAIL_BACK - RAIL_LIP - KEEPER_CLEAR - SEAT_REC - MAG_T / 2
    reed_z = TOP - REED_TOP_BELOW - REED_D / 2
    for c in range(ncols):
        x0 = c * W
        lid, back = f"lid{c}", f"back{c}"
        r = (x0 + LID_REED_X, LID_REED_Y, reed_z)
        sensors.append((lid, r, magnet((r[0] + MAG_OFFSET, r[1], lid_z), (0, 0, 1))))
        r = (x0 + BACK_REED_X, RAIL_BACK - BACK_REED_DEPTH, RAIL_ZC)
        sensors.append((back, r, magnet((r[0] + MAG_OFFSET, back_y, RAIL_ZC), (0, 1, 0))))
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
        sensors.append((name, r, magnet((r[0] + sgn * MAG_OFFSET, r[1], lid_z), (0, 0, 1))))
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


def _check_copies():
    """Fail if a constant copied from bin_shell.py no longer matches its source."""
    src = open(os.path.join(ROOT, "cad", "parts", "bin_shell.py")).read()
    vals = {}
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], (ast.Name, ast.Tuple)):
            try:
                v = ast.literal_eval(node.value)
            except Exception:
                continue
            tg = node.targets[0]
            if isinstance(tg, ast.Name):
                vals[tg.id] = v
            elif isinstance(v, tuple) and len(v) == len(tg.elts):
                for e, x in zip(tg.elts, v):
                    vals[e.id] = x
    want = {"RAIL_LIP": RAIL_LIP, "KEEPER_CLEAR": KEEPER_CLEAR, "MAG_D": MAG_D, "MAG_T": MAG_T, "LINTEL_Y": LINTEL_Y,
            "LINTEL_TOP": LINTEL_TOP, "CONTACT_YZ": CONTACT_YZ, "SHELL": None}
    bad = [k for k, v in want.items() if v is not None and k in vals and vals[k] != v]
    missing = [k for k, v in want.items() if v is not None and k not in vals]
    for k, v in (("SEAT_T", MAG_T + SEAT_REC), ("COVER_TOP_GAP", 1.0)):
        if vals.get(k) != v:
            bad.append(k)
    if "LID_MAG_X = (22.0, W - 22.0)" not in src or "BACK_MAG_X = (36.0, W - 36.0)" not in src:
        bad.append("LID_MAG_X/BACK_MAG_X")
    if "END_MAG = (SHELL + 4.5, (200.0, 211.0))" not in src:
        bad.append("END_MAG")
    if bad or missing:
        raise SystemExit(f"cover_sensor.py: constants copied from bin_shell.py have moved: {bad + missing}")


def main(argv):
    quiet = "--test" in argv
    _check_copies()
    cm, cn, ratio, rel = thresholds()
    if not quiet:
        print("Thresholds (dPsi between the reed's blade ends, A):")
        print(f"  close, worst case (57020 at {T_ACTIVATE[0]} mm, {ACT_BR[1]} T):  {cm:6.1f}")
        print(f"  close, easiest (57020 at {T_ACTIVATE[1]} mm, {ACT_BR[0]} T, 10 AT reed): {cn:6.1f}")
        print(f"  release ratio from the 59020 ({ACT_59020[1]} against {ACT_59020[0]} mm): {ratio:.3f}"
              f"  -> lowest release {rel:.1f} A (a field along the reed of {rel / (REED_SPAN * 1e-3) * MU0 * 1e3:.2f} mT)")
        print("\nMVP wall, three columns, cap as drawn:")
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
    cases = [(n, cap, sp) for n in (2, 3, 4) for cap in (CAP, CAP_AMENDED) for sp in (5.0, 7.0, 8.0)]
    bad = []
    for n, cap, sp in cases:
        k, _, _ = check(n, cap, sp, verbose=False)
        if not k:
            bad.append((n, cap, sp))
    if not quiet:
        print(f"\nSwept: 2, 3, 4 columns x cap 50 and 82 mm x blade span 5, 7, 8 mm: {len(cases) - len(bad)} of "
              f"{len(cases)} pass" + (f"; fail: {bad}" if bad else ""))
    if not ok or bad:
        raise SystemExit("a cover sensor would not close with its cover on, or not open with it off")
    if quiet:
        print(f"cover_sensor: {len(cases) + 1} walls, every sensor closes and opens")


if __name__ == "__main__":
    main(sys.argv[1:])
