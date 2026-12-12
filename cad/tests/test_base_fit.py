"""What stands in the bases (T-0183): the seats drawn in `bin_shell.base_fit()` hold the parts where T-0089's layout
(`lanes/mech/base_layout.py`) and `demo/components.json` put them, and keep out of what they must keep out of.

The layout script is mech's; it is run here, not changed. Seven of the eight bought parts stand exactly where it says.
The eighth, the regulator, is the Mean Well DDR-15G-5 ADR-0019 chose after T-0089 sized an unchosen 25 mm box; it is
checked here against the layout's own keep-outs and every other part's keep-clear box instead.
"""
import json
import runpy
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "parts"))
import bin_shell as B  # noqa: E402

LAYOUT = ROOT / "lanes" / "mech" / "base_layout.py"
COMPONENTS = {c["id"]: c for c in json.loads((ROOT / "demo" / "components.json").read_text())["components"]}
# demo id -> base_layout.py name
SAME_PLACE = {"pump": "pump", "valve": "valve", "tee": "tee", "board": "control board", "pi": "Raspberry Pi 4",
              "dc-jack": "24 V jack"}
OFFSET = {"pi": (0.0, B.BASE_H), "board": (B.W, B.BASE_H), "tower": (-B.TOWER, B.BASE_H)}   # bin x of the piece's x = 0; z shift


@pytest.fixture(scope="module")
def layout():
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        return runpy.run_path(str(LAYOUT))


@pytest.fixture(scope="module")
def pieces():
    return {w: B.build_base_fit(w) for w in ("pi", "board", "tower")}


def _box(c):
    (x, y, z), (sx, sy, sz) = c["position_mm"], c["size_mm"]
    return (x - sx / 2, x + sx / 2, y - sy / 2, y + sy / 2, z - sz / 2, z + sz / 2)


def _in_piece(which, x, y, z):
    """Bin frame to the piece's frame."""
    ox, oz = OFFSET[which]
    return x - ox, y, z + oz


def test_the_layout_script_still_passes():
    run = subprocess.run([sys.executable, str(LAYOUT)], capture_output=True, text=True)
    assert run.returncode == 0, run.stdout[-2000:] + run.stderr[-2000:]
    assert "base layout passed" in run.stdout


@pytest.mark.parametrize("cid", sorted(SAME_PLACE))
def test_a_part_stands_where_the_layout_puts_it(layout, cid):
    body = layout["bodies"][SAME_PLACE[cid]]
    assert all(abs(a - b) < 1e-6 for a, b in zip(_box(COMPONENTS[cid]), body)), f"{cid}: {_box(COMPONENTS[cid])} against {body}"


def test_the_sensor_stands_at_its_place_on_two_bosses(layout):
    s, body = _box(COMPONENTS["vacuum-sensor"]), layout["bodies"]["vacuum sensor"]
    assert abs((s[0] + s[1]) / 2 - (body[0] + body[1]) / 2) < 1e-6 and abs((s[2] + s[3]) / 2 - (body[2] + body[3]) / 2) < 1e-6
    assert abs(s[4] - (B.DECK_TOP - B.BASE_H + B.SENSOR_BOSS[1])) < 1e-6          # on the bosses' tops
    grown = layout["clear"]["vacuum sensor"]                                       # the SparkFun board fits the layout's room
    assert s[0] >= grown[0] - 0.3 and s[1] <= grown[1] + 0.3 and s[2] >= grown[2] - 0.3 and s[3] <= grown[3] + 0.3


def test_the_regulator_keeps_out_of_everything_the_layout_keeps_clear(layout):
    reg = _box(COMPONENTS["regulator"])
    x0, x1, y0, y1 = B.REG_BODY
    assert [round(v, 6) for v in reg[:4]] == [x0, x1, y0, y1]
    assert abs(reg[4] - (B.SHELL + B.REG_FEET - B.BASE_H)) < 1e-6
    grow = (10.0, 10.0, 0.5, 1.0, 2.0, 5.0)                                        # terminals at its x ends; air (RK-11)
    clear = (reg[0] - grow[0], reg[1] + grow[1], reg[2] - grow[2], reg[3] + grow[3], reg[4] - grow[4], reg[5] + grow[5])
    keep = dict(layout["KEEP"])
    sx0, sx1, sy0, sy1 = B.PI_SHELF                                               # the shelf as drawn (y from 64, not 60)
    keep["Pi shelf, base 1"] = (sx0, sx1, sy0, sy1, B.DECK_TOP - B.DECK_T - B.BASE_H, B.DECK_TOP - B.BASE_H)
    hits = {k: layout["overlap"](clear, kb) for k, kb in keep.items()}
    hits.update({n: layout["overlap"](clear, c) for n, c in layout["clear"].items() if n != "light regulator"})
    assert max(hits.values()) == 0.0, {k: v for k, v in hits.items() if v}
    lo, hi = layout["BASES"]["base 1"]
    assert lo <= clear[0] and clear[1] <= hi and clear[2] >= 0.0 and clear[5] <= layout["LIMIT_TOP"]


def test_the_pi_and_the_board_sit_on_their_standoffs(pieces):
    pi = _box(COMPONENTS["pi"])
    assert abs(pi[4] - (B.DECK_TOP + B.PI_STANDOFF[1] - B.BASE_H)) < 1e-6
    for x, y in B.PI_HOLES:
        assert pi[0] + 3.0 < x < pi[1] - 3.0 and pi[2] + 3.0 < y < pi[3] - 3.0
        probe = B.box(x - 2.5, x - 1.5, y - 0.5, y + 0.5, B.DECK_TOP + 0.5, B.DECK_TOP + 1.5)   # in the boss, beside the pilot
        assert B._vol(pieces["pi"] & probe) > 0.9, f"no standoff under the Pi's hole at ({x}, {y})"
    board, tray = _box(COMPONENTS["board"]), B.build_board_tray()
    x0, _, y0, _ = B.TRAY_RECT
    assert abs(board[4] - (B.SHELL + B.BOARD_UNDER - B.BASE_H)) < 1e-6           # 7 mm over the PLA floor (RK-11)
    assert abs(tray.bounding_box().max.Z - B.BOARD_UNDER) < 1e-6
    for hx, hy in B.BOARD_HOLES:
        x, y = B.BOARD_AT[0] + hx, B.BOARD_AT[1] + hy
        assert board[0] < x < board[1] and board[2] < y < board[3]
        ring = B.box(x - x0 + 1.6, x - x0 + 3.2, y - y0 - 0.3, y - y0 + 0.3, B.BOARD_UNDER - 1.0, B.BOARD_UNDER - 0.1)
        assert B._vol(tray & ring) > 0.4, f"no standoff under the board's hole at ({x}, {y})"


def test_the_deck_parts_stand_on_the_deck_and_the_pump_on_its_feet(pieces):
    for cid in ("valve", "tee"):
        assert abs(_box(COMPONENTS[cid])[4] - (B.DECK_TOP - B.BASE_H)) < 1e-6
    pump = _box(COMPONENTS["pump"])
    assert abs(pump[4] - (-B.BASE_H + B.SHELL + 5.0)) < 1e-6                     # 5 mm rubber feet [assumed]
    for x, y in B.PUMP_FEET:
        assert pump[0] < x < pump[1] and pump[2] < y < pump[3]
    for (bx0, bx1), (by0, by1) in B.STRAPS:                                         # a strap slot each side, through the deck
        for x in (bx0 - B.STRAP_SLOT[2] - B.STRAP_SLOT[0] / 2, bx1 + B.STRAP_SLOT[2] + B.STRAP_SLOT[0] / 2):
            probe = B.box(x - 0.5, x + 0.5, (by0 + by1) / 2 - 0.5, (by0 + by1) / 2 + 0.5, B.DECK_TOP - B.DECK_T, B.DECK_TOP)
            assert B._vol(pieces["board"] & (B.Pos(-B.W, 0, 0) * probe)) < 1e-6


def test_nothing_is_added_in_the_joint_reserve_or_the_trough():
    for which, (lo, hi) in (("pi", B.DECK_X), ("board", B.DECK_X)):
        add, _ = B.base_fit(which)
        for a in add:
            b = a.bounding_box()
            assert lo - 1e-6 <= b.min.X and b.max.X <= hi + 1e-6, f"{which}: a seat stands in the joint reserve"
            assert b.max.Y <= B.TROUGH_Y0 + 1e-6, f"{which}: a seat stands in the trough"
    add, _ = B.base_fit("tower")
    assert all(a.bounding_box().max.X <= B.TOWER - B.SHELL - B.FIT_RESERVE + 1e-6 for a in add)
    assert all(a.bounding_box().max.Y <= B.TROUGH_Y0 for a in add)


def test_the_loop_room_and_the_bases_share_no_volume(pieces):
    room = B.box(-70.4, 425.0, B.LOOP_LANES_Y[0], 153.0, B.SHELL - B.BASE_H, B.LOOP_TOP - 1.0 - B.BASE_H)
    for which in pieces:
        ox, oz = OFFSET[which]
        placed = B.Pos(ox, 0, -oz) * pieces[which]
        assert B._vol(placed & room) < 1e-3, f"the {which} base stands in the loop's room"
    plain = B.Pos(B.W, 0, -B.BASE_H) * B.build_base()                            # undrawn, it would block the loop
    assert B._vol(plain & room) > 100.0


def test_the_jack_grommet_knockout_and_x_home_groove_are_in_the_tower_base(pieces):
    t, jack = pieces["tower"], COMPONENTS["dc-jack"]
    y, z, d = B.JACK
    assert (y, z - B.BASE_H) == (jack["position_mm"][1], jack["position_mm"][2])
    hole = B.box(0, B.SHELL, y - 1, y + 1, z - 1, z + 1)
    assert B._vol(t & hole) < 1e-6, "no hole for the jack"
    ky, kz, kd, skin = B.KNOCKOUT
    assert B._vol(t & B.box(0, skin, ky - 1, ky + 1, kz - 1, kz + 1)) > 1.0          # the skin stays
    assert B._vol(t & B.box(skin + 0.1, B.SHELL, ky - 1, ky + 1, kz - 1, kz + 1)) < 1e-6
    c0, c1, deep, ys = B.XHOME
    groove = B.box(c0 + 0.5, c1 - 0.5, 1.0, ys, B.SHELL - deep + 0.2, B.SHELL - 0.2)
    assert B._vol(t & groove) < 1e-6, "the X home groove is not open along the outer wall"
    sx = B.TOWER + B.XHOME_SWITCH_X
    assert B._vol(t & B.box(c1, sx, ys - 1.0, ys + 1.0, B.SHELL - deep + 0.2, B.SHELL - 0.2)) < 1e-6
    assert B._vol(t & B.box(c0, c1, 0.0, ys + 1.5, B.SHELL + 0.01, B.BASE_H)) == pytest.approx(
        B._vol(B.build_base(B.TOWER, end="tower") & B.box(c0, c1, 0.0, ys + 1.5, B.SHELL + 0.01, B.BASE_H)), abs=1e-3), \
        "something stands over the groove that the plain tower base does not have"


def test_the_camera_cable_reaches_the_slot_in_front_of_y_128():
    """T-0217, T-0269: the cable leaves the camera's socket (RP-008153: on the board's back, +x edge), drops beside the
    board onto bay 1's floor and runs forward ON TOP of it to CAM_SLOT, in front of y 128 (ADR-0013 Amendments 1 and 2),
    and goes down there into the base. The cart plate passes 2 mm under bin00 behind y 133.45, so bay 1's floor behind
    y 128 must be whole: no slot, no groove. The route to the Pi's socket fits the camera's 150 mm (ICD-02)."""
    import math
    import photo_station as PH
    import retriever_envelope as RE
    sock = (64.0, 81.5, -28.0)
    cx, cy = B.bay_1()
    x0, x1, y0, y1 = B.CAM_SLOT
    cart_front = min(v[2] for v in RE.CART.values())
    assert y1 < 128.0 < cart_front and cx - PH.OPEN_X < x0 and x1 <= cx + PH.BAY_RAIL_IN and cy - PH.OPEN_Y < y0
    shell = B.build_shell_cam()
    assert B._vol(shell & B.box(x0 + 0.5, x1 - 0.5, y0 + 0.2, y1 - 0.2, 0, B.FLOOR)) < 1e-6        # the slot is open
    # Bay 1's floor from y 128 to the bay's back wall is whole: its full volume, to a part in a million.
    behind = B.box(cx - PH.OPEN_X + 0.1, cx + PH.OPEN_X - 0.1, 128.0, cy + PH.OPEN_Y - 0.1, 0, B.FLOOR)
    full = (2 * PH.OPEN_X - 0.2) * (cy + PH.OPEN_Y - 0.1 - 128.0) * B.FLOOR
    assert B._vol(shell & behind) == pytest.approx(full, rel=1e-6), "something is cut in or under bay 1's floor behind y 128"
    # ... and so is the floor between the slot and y 128, and in front of the slot
    for ya, yb in ((y1 + 0.1, 128.0), (cy - PH.OPEN_Y + 0.1, y0 - 0.1)):
        v = (2 * PH.OPEN_X - 0.2) * (yb - ya) * B.FLOOR
        assert B._vol(shell & B.box(cx - PH.OPEN_X + 0.1, cx + PH.OPEN_X - 0.1, ya, yb, 0, B.FLOOR)) == pytest.approx(v, rel=1e-6)
    # The route as drawn, checked (the same check runs in build_shell_cam): on the floor top until the slot
    rows = PH.cable_route_checks(cx, cy, B.CAM_SLOT, cart_front)
    pts = PH.cable_route(cx, cy, B.CAM_SLOT)
    assert all(z >= B.FLOOR - 1e-9 for _, y, z in pts if y > y1)
    # A route put back under the floor behind y 128 fails the check
    bad = list(pts)
    bad[3] = (bad[3][0], bad[3][1], 0.75)
    bad[4] = (bad[4][0], bad[4][1], 0.75)
    orig = PH.cable_route
    try:
        PH.cable_route = lambda *a: bad
        with pytest.raises(AssertionError):
            PH.cable_route_checks(cx, cy, B.CAM_SLOT, cart_front)
    finally:
        PH.cable_route = orig
    # the guide rib stands on the floor top along the lane, and the lane is empty of everything else
    rx = cx + PH.BAY_CABLE_X[0]
    assert B._vol(shell & B.box(rx - PH.BAY_RIB[0] + 0.1, rx - 0.1, y1 + 1, cy, B.FLOOR + 0.1, B.FLOOR + PH.BAY_RIB[1] - 0.1)) > 0
    assert B._vol(shell & B.box(rx + 0.1, cx + PH.BAY_CABLE_X[1] - 0.1, y1, cy + 10, B.FLOOR + 0.01, PH.SOCKET_MID_Z - 2.0)) < 1e-6
    route = sum(math.dist(a, b) for a, b in zip(pts, pts[1:])) + 16.0 + 1.45 * math.dist(pts[-1], sock)
    assert route < 150.0, route
    assert x1 - x0 >= 16.0 + 2 * 3.0                                               # the 16 mm cable and two leads
    assert rows[0][1] < 60.0
