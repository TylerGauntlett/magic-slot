"""How far a joined bin may sit from its drawn place: x, y, z and turn, from the joint as drawn (T-0247).

ICD-01 section 6's row "Bin placement" quotes this script. fw's calibration takes up to +-3.0 mm at a pocket
(`SET_POCKET_OFFSET`, `_CC.max_offset`) and assumed a bin placed within +-2.5 mm and +-0.3 degrees (T-0210); this says what the
drawn joint gives instead:

  a bin on what is under it   two tongues along its front wall in grooves with FIT each side (y, turn) and 0.5 mm at each end
                              (x); it stands on its faces (z). Nothing holds the bottom bin but these and its weight.
  an upper bin                the same, and three wedge clips, which close the room along x at the front. They sit in one line along
                              the front wall, so the turn is the tongues'.
  a base                      two tapered pins, faces together, a latch (B-006: the base gap g and the tooth spacing s)

The tongues are at the front and the rear row is 147 mm behind them: the turn, not the shift, is what moves the rear row.

Worst case and root-sum-square; then walls drawn at random from the same terms, calibrated by the twin's job. Nothing is
measured: B-003 measures the fit, B-006 g and s; the joined bin itself is first seen by the first calibration's offsets.

    python3 lanes/mech/bin_placement.py [--walls 200]     (exit 1 if a bin alone can put a pocket past the 3.0 mm, if the ICD's row
                                                          differs, or if more than 2 % of random three-column walls stop)
"""
import argparse
import ast
import math
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "simulation" / "twin"))
import params as P  # noqa: E402

BIN_SHELL = ROOT / "cad" / "parts" / "bin_shell.py"
ICD = ROOT / "docs" / "interfaces" / "ICD-01-mechanical.md"


def drawn(name):
    """A top-level literal of cad/parts/bin_shell.py, read without importing it (it needs build123d)."""
    for node in ast.parse(BIN_SHELL.read_text()).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", None) == name:
            return ast.literal_eval(node.value)
    raise SystemExit(f"{name} is no longer a literal in {BIN_SHELL.name}")


FIT = drawn("FIT")                            # 0.2 mm a side, tongue in groove [assumed] B-003 measures it
TONGUES = drawn("FRONT_TONGUE_X")             # ((60, 84), (132, 156)) along the front wall [derived: bin_shell.py]
END_ROOM = float(re.search(r"_run\(ax, a - ([\d.]+), b \+ \1, mid", BIN_SHELL.read_text()).group(1))   # 0.5 mm at a tongue's ends [derived: _grooves()]
TONGUE_Y = -1.5                               # the tongues' line, the middle of the front wall [derived: BIN_FRONT_RUNS]
SPAN = TONGUES[1][1] - TONGUES[0][0]          # 96 mm from the first tongue's outer end to the second's
PLACE = 0.10                                  # mm a printed feature sits off its place in its piece, each of the two [assumed]
PIECE_Z, SEAT_Z = 0.10, 0.10                  # mm a piece's height; a seat between two [assumed] lift_tolerance.py STACK; B-003
FOOT_Z = 0.10                                 # mm step between two bases' feet [assumed] lift_tolerance.py STACK_SHELF; B-006 TH-J2e 0.20
SCALE = 0.002                                 # print scale [assumed] TH-C1
RAIL_FIT = 0.2                                # mm a base's saddle ribs in the track rail's slot, a side [assumed] bin_shell SEAT_RIB_W
MAX_OFFSET = P.MAX_POCKET_OFFSET_MM             # 3.0 mm [derived: machine.cfg _CC.max_offset]

ROWS_Y = (P.FRONT_ROW_Y_BIN_MM, P.REAR_ROW_Y_BIN_MM)      # 48.5, 145.5
COLS_X = tuple(x - sum(sum(t) for t in TONGUES) / 4 for x in (36.0, 108.0, 180.0))   # -72, 0, 72 from the tongues' middle
CENTRE_Y = sum(ROWS_Y) / 2                                # 97

TURN = math.degrees(math.asin(2 * FIT / SPAN))            # one bin on its tongues: a bar SPAN long with FIT each side


def rss(vs):
    return math.sqrt(sum(v * v for v in vs))


# What each level's bin adds to the one under it: x at the tongues' line, y, turn. The bottom bin stands on a base.
STEP = {
    0: {"x": [("the tongues' end room", END_ROOM), ("tongue and groove off their places", 2 * PLACE)],
        "y": [("tongue in groove", FIT), ("tongue and groove off their places", 2 * PLACE), ("the base on the track rail", RAIL_FIT)],
        "turn": [("the tongues' fit over their span", TURN)]},
    1: {"x": [("the clips' slots off their places (the wedges take the room)", 2 * PLACE)],
        "y": [("tongue in groove", FIT), ("tongue and groove off their places", 2 * PLACE)],
        "turn": [("the tongues' fit over their span", TURN)]},
}
# What else spends the same +-3.0 mm at a pocket, along x and y (not the bin's placement)
ALSO_X = [("X home's trip about its place", 0.35, "[derived from assumed] ICD-01 section 6"),
          ("the gap at the tower's joint, and at the next rack's", 2 * 0.30, "[assumed] TH-J2c, B-006")]
ALSO_Y = [("Y home's zero about its place", 0.5, "[derived from assumed] ICD-01 section 5")]
TOOTH_S = 0.10                                            # mm a joint, TH-J2d [assumed]; adds up along the wall; ADR-0027 allows 0.45


def placement(level):
    """(x at the bin's centre, y, turn in degrees, worst pocket x, worst pocket y), worst case, and the last two root-sum-square."""
    xs = [v for lv in range(level + 1) for _, v in STEP[lv]["x"]]
    ys = [v for lv in range(level + 1) for _, v in STEP[lv]["y"]]
    ts = [math.radians(v) for lv in range(level + 1) for _, v in STEP[lv]["turn"]]
    arm = ROWS_Y[1] - TONGUE_Y
    px = xs + [arm * t for t in ts] + [COLS_X[2] * SCALE]
    py = ys + [COLS_X[2] * t for t in ts] + [arm * SCALE]
    return (sum(xs) + (CENTRE_Y - TONGUE_Y) * sum(ts), sum(ys), math.degrees(sum(ts)), sum(px), sum(py), rss(px), rss(py))


def height(level):
    """(a level's wall top against its own base's foot, two neighbours' against each other), worst case."""
    one = (level + 2) * PIECE_Z + (level + 1) * SEAT_Z
    return one, 2 * one + FOOT_Z


def random_walls(walls, columns, tooth=TOOTH_S):
    """Walls drawn at random (every term uniform within its range), calibrated by the twin's job: how many stop, the worst pocket."""
    import calibrate as C
    import sweeps
    import twin as T
    from dataclasses import replace
    stops, worst = 0, []
    for seed in range(walls):
        t = T.Twin(layout=P.ENCLOSED_LAYOUT, wall=P.Wall(columns), build=replace(sweeps.BASE, shift_mm=0.0, turn_deg=0.0), build_seed=seed,
                   params=P.Params(faults=P.FaultRates(), touch_noise_mm=0.030, place_error_mm=0.0, seed=seed))
        r = random.Random(10_000 + seed)
        u = lambda terms: sum(r.uniform(-v, v) for _, v, *_ in terms)       # noqa: E731
        zero = (u(ALSO_X), u(ALSO_Y))
        at = {}
        for c in range(columns):
            x = y = th = 0.0
            for lv in range(P.BLOCKS_HIGH):
                x, y, th = x + u(STEP[lv]["x"]), y + u(STEP[lv]["y"]), th + math.radians(u(STEP[lv]["turn"]))
                at[(c, lv)] = (x, y, th)
        for pid, (mx, my) in list(t.misplaced.items()):
            col, row, lv = t.wall.position(pid)
            x, y, th = at[(col // P.POCKET_COLS_PER_BLOCK, lv)]
            # motion y runs from the rear row to the front one: the turn's y part changes sign, which a symmetric draw does not see
            arm = ROWS_Y[1 - row] - TONGUE_Y
            t.misplaced[pid] = (mx + zero[0] + x + th * arm, my + zero[1] + y + th * COLS_X[col % P.POCKET_COLS_PER_BLOCK])
        t.seams_mm = [r.uniform(-tooth, tooth) for _ in range(columns)]
        try:
            C.calibrate(t)
        except C.CalibrationStopped:
            stops += 1
            continue
        worst.append(max(v for p, v in C.errors(t).items() if p != t.layout.station[0]))
    return stops, max(worst, default=float("nan"))


def icd_row(rows):
    """The figures ICD-01 states, against these."""
    line = next((ln for ln in ICD.read_text().splitlines() if ln.startswith("| Bin placement")), "")
    want = [f"±{v:.1f}" for lv in (0, 1) for v in rows[lv][:2]] + [f"±{rows[lv][2]:.2f}°" for lv in (0, 1)] + \
           [f"±{height(lv)[0]:.1f}" for lv in (0, 1)] + [f"{rows[1][3]:.1f}", f"{rows[1][4]:.1f}"]
    return [w for w in want if w not in line]


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("--walls", type=int, default=0, help="also calibrate this many random walls a width")
    o = a.parse_args(argv)
    ok = True
    print(f"A bin on its tongues: +-{TURN:.2f} deg ({FIT} mm a side over {SPAN:.0f} mm); every term [assumed] unless derived from the drawing")
    rows = {}
    for lv in (0, 1):
        rows[lv] = cx, cy, turn, px, py, rx, ry = placement(lv)
        z1, z2 = height(lv)
        for axis in ("x", "y", "turn"):
            for name, v in STEP[lv][axis]:
                print(f"  level {lv} {axis:<4} +-{v:.2f}  {name}")
        good = max(px, py) <= MAX_OFFSET
        ok &= good
        print(f"level {lv}: centre x +-{cx:.2f}, y +-{cy:.2f} mm, turn +-{turn:.2f} deg; wall tops +-{z1:.2f} over the base's foot, "
              f"two neighbours within {z2:.2f}")
        print(f"         worst pocket (rear row, end column): x {px:.2f}, y {py:.2f} mm worst case; {rx:.2f}, {ry:.2f} root-sum-square; "
              f"against {MAX_OFFSET:g}: {'ok' if good else 'FAIL'}")
    print("The same 3.0 mm also takes, along x: " + "; ".join(f"{v:.2f} {n} {t}" for n, v, t in ALSO_X) +
          "; along y: " + "; ".join(f"{v:.2f} {n} {t}" for n, v, t in ALSO_Y))
    for n in (2, 3, 4):
        for s in (TOOTH_S, 0.45):
            x = rows[1][3] + sum(v for _, v, _ in ALSO_X) + n * s
            r = rss([rows[1][5]] + [0.35, 0.30, 0.30] + [s] * n)
            print(f"  {n} columns, tooth spacing {s:.2f} a joint: x {x:.2f} worst case, {r:.2f} root-sum-square"
                  + ("" if x <= MAX_OFFSET else f"  (over {MAX_OFFSET:g} worst case: the calibration then stops and names the pocket)"))
    if o.walls:
        for n in (2, 3, 4):
            for s in (TOOTH_S, 0.45):
                stops, worst = random_walls(o.walls, n, s)
                print(f"  {o.walls} random walls, {n} columns, tooth spacing within {s:.2f}: {stops} stop; worst pocket after calibration {worst:.2f} mm")
                if n == 3 and s == TOOTH_S:
                    ok &= stops <= 0.02 * o.walls
    missing = icd_row(rows)
    print(f"ICD-01 section 6, row 'Bin placement': {'agrees' if not missing else 'does not state ' + ', '.join(missing)}")
    return 0 if ok and not missing else 1


if __name__ == "__main__":
    sys.exit(main())
