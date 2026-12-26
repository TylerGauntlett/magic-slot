"""The camera's flat cable is a drawn body, and a wrong route fails the build of bin00 (T-0274; was a test of a line, T-0269)."""
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
for p in (ROOT, ROOT / "cad", ROOT / "cad" / "parts", ROOT / "lanes" / "elec" / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import _camera_cable as CC  # noqa: E402
import bin_shell as B  # noqa: E402
import photo_station as PH  # noqa: E402
import pi_reach  # noqa: E402

CX, CY = B.bay_1()
AT = (CX, CY, B.CAM_SLOT)


@pytest.fixture(scope="module")
def shell():
    return B.build_shell_cam()          # runs CC.check() itself


def test_the_cable_is_one_body_from_socket_to_socket_and_short_enough(shell):
    rows = dict(CC.check(shell, *AT))
    box = CC.solid(*AT).bounding_box()
    assert box.max.Z == pytest.approx(PH.SOCKET_MID_Z + CC.T / 2) and box.min.Z == pytest.approx(CC.PI_CSI[2])
    corners = CC.route(*AT)
    taut = sum(math.dist(a, b) for a, b in zip(corners, corners[1:])) + 2 * CC.INSERT
    assert taut - 12.0 < rows["camera cable, mm used of 200"] < taut           # the bends cut the corners, by under 12 mm in all
    # the volume is the cable's length times its section, so no piece is missing or doubled
    assert CC.solid(*AT).volume == pytest.approx(CC.pieces(*AT)[1] * CC.W * CC.T, rel=0.01)


def test_the_cable_ends_where_the_pi_and_the_camera_have_their_sockets():
    assert CC.PI_CSI == pytest.approx((*pi_reach.connector(pi_reach.PI_AT, 0, pi_reach.CSI_ON_BOARD), pi_reach.SOCKET_Z))
    assert CC.INSERT == pi_reach.CSI_INSERT and CC.BEND_R == pi_reach.BEND_R_MIN and CC.LENGTH == pi_reach.CSI_CABLE
    assert CC.route(*AT)[0] == pytest.approx((CX + PH._CM.EDGE_X, CY, PH.SOCKET_MID_Z))


def test_the_slot_and_groove_of_t_0217_fail_the_build(monkeypatch):
    """T-0217 cut a slot at y 135.5 to 155.5 and an open groove under the floor, above the cart: putting either back stops
    `build_shell_cam()`, which cad/build.py runs."""
    furniture = PH.bay_furniture
    x = CX + PH.CABLE_SLOT_X
    slot = PH.box(x, x + 4.0, 135.5, 155.5, -0.5, PH.FLOOR_T + 0.01)
    groove = PH.box(x, x + 20.0, 118.0, 155.5, -0.01, PH.GROOVE_T)
    for cut in (slot, groove):
        def with_cut(*a, cut=cut, **k):
            adds, cuts = furniture(*a, **k)
            return adds, cuts + [cut]
        monkeypatch.setattr(PH, "bay_furniture", with_cut)
        with pytest.raises(AssertionError, match="cut in bay 1's floor"):
            B.build_shell_cam()


def test_the_camera_the_strips_and_the_cable_go_in_past_the_bridge(shell):
    """T-0465: with the input/output bin on, each goes straight down through the opening in front of the Z home lever's bridge. A strip is
    75 mm long and the opening 78: it goes down 5 mm forward of its seat, then slides back along its channel."""
    io = B.Pos(0, 0, B.H) * B.build_shell(io=True)
    top = B.H + B.WALL_H + 1.0
    front = CY - PH.OPEN_Y
    assert B.ZH_BRIDGE_Y[0] - front == pytest.approx(77.95)

    def way_down(name, x0, x1, y0, y1, z0):
        assert front < y0 and y1 < B.ZH_BRIDGE_Y[0], f"{name} does not pass in front of the bridge: y {y0:.2f} to {y1:.2f}"
        assert B._common(io, B.box(x0, x1, y0, y1, B.H - 1.0, top)) < 1e-6, f"{name} meets the input/output bin on its way down"
        assert z0 is None or B._common(shell, B.box(x0, x1, y0, y1, z0 + 0.01, B.H)) < 1e-6, f"{name} meets bay 1 on its way down"

    cam = (B.Pos(*PH.camera_at(CX, CY)) * PH._CM.build()).bounding_box()
    way_down("the camera", cam.min.X, cam.max.X, cam.min.Y, cam.max.Y, PH.FLOOR_T + PH.STANDOFF)
    for x, y, z in PH.strips_at(CX, CY):
        y1 = y + PH.BAY_STRIP_L
        way_down("a strip", x, x + PH.STRIP_W, y - 5.0, y1 - 5.0, z)
        assert B._common(shell, B.box(x, x + PH.STRIP_W, y - 5.0, y1, z + 0.01, z + PH.STRIP_T)) < 1e-6, "a strip cannot slide back to its seat"
    # the cable is a ribbon and is worked under the strip rail's edge by hand, bridge or no bridge: only the opening is asked here
    bbs = [b for b in (p.bounding_box() for p in CC.pieces(*AT)[0]) if b.min.Z > PH.FLOOR_T]
    way_down("the camera cable", min(b.min.X for b in bbs), max(b.max.X for b in bbs), min(b.min.Y for b in bbs), max(b.max.Y for b in bbs), None)


def test_a_wrong_route_fails_the_check(shell, monkeypatch):
    route = PH.cable_route
    x0, x1, y0, y1 = B.CAM_SLOT
    with monkeypatch.context() as m:                      # down through the floor over the cart
        m.setattr(PH, "cable_route", lambda cx, cy, s: route(cx, cy, (x0, x1, 129.0, 131.0)))
        with pytest.raises(AssertionError, match="mm3 with bin00"):
            CC.check(shell, *AT)
    with monkeypatch.context() as m:                      # the lane back at T-0269's x, where the slot no longer is
        m.setattr(PH, "CABLE_LANE_X", 16.0)
        with pytest.raises(AssertionError):
            CC.check(shell, *AT)
    with monkeypatch.context() as m:                      # no room left for the bends
        m.setattr(CC, "BEND_R", 12.0)
        with pytest.raises(AssertionError, match="no room for a"):
            CC.check(shell, *AT)
    with monkeypatch.context() as m:                      # the rail's foot not set back: the cable's edge is in it
        m.setattr(PH, "_rail_recess", lambda *a: PH.box(-9, -8, -9, -8, -9, -8))
        with pytest.raises(AssertionError, match="mm3 with bin00"):
            B.build_shell_cam()


def test_the_contacts_face_the_right_way_only_if_the_cable_is_not_curled_under():
    """RP-008146 has its contacts on opposite faces at its two ends. Curled back under the board and folded on the floor, the
    same two folds bring it to the Pi's socket the wrong way round."""
    assert CC.contacts_at_pi(CC.LEGS) == ((-1, 0, 0), 2)
    curled = [(1, 0, 0), (0, 0, -1), (-1, 0, 0), (0, -1, 0), (0, 0, -1), (0, -1, 0), (1, 0, 0), (0, 0, -1)]
    assert CC.contacts_at_pi(curled) == ((1, 0, 0), 2)
    # the legs are the drawn route's: same directions, the lean over the Pi aside
    corners = CC.route(*AT)
    for (a, b), leg in zip(zip(corners, corners[1:]), CC.LEGS):
        d = [(q - p) / math.dist(a, b) for p, q in zip(a, b)]
        assert sum(p * q for p, q in zip(d, leg)) > 0.95
